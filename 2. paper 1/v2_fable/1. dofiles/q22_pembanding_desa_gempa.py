"""Screen real PODES units for local earthquake comparisons without reading conflict outcomes."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "4. cleandata"
OUT = ROOT / "5. output/tables/q22"
OUT.mkdir(parents=True, exist_ok=True)

episodes = pd.read_parquet(CLEAN / "d01_episode_v3.parquet")
episodes = episodes.loc[episodes.utama & episodes.main_date.ge("2011-01-01")]
exposure = pd.read_parquet(CLEAN / "d01_satuan_episode_v3.parquet",
                           columns=["unit_id", "ep", "mmi", "adm1", "band", "keep_act", "samep"])
location = pd.read_parquet(CLEAN / "d01_satuan_atribut_v3.parquet",
                           columns=["unit_id", "lat", "lon", "geo_src"])
links = pd.read_parquet(CLEAN / "crosswalk_cassidy_v3.parquet",
                        columns=["unit_id", "wave", "code", "has_podes"])
links = links.loc[links.wave.eq(2011) & links.has_podes, ["unit_id", "code"]]
hazard = pd.read_parquet(CLEAN / "q12b_hazard_pu2010_desa.parquet", columns=["code2011", "hz2_kelas"])
member = links.merge(hazard, left_on="code", right_on="code2011", how="left", validate="m:1")
# Same PU source, harmonized onto the episodic CAS26-R unit IDs.
unit_hazard = (member.dropna(subset="hz2_kelas").groupby("unit_id").hz2_kelas
               .agg(lambda classes: classes.mode().iloc[-1]).rename("kelas_pu2010"))
traits = pd.read_parquet(CLEAN / "d01_panel_satuan_v3.parquet", columns=["wave", "unit_id", "pop", "coastal"])
baseline_pop = traits.loc[traits.wave.eq(2011), ["unit_id", "pop"]]
names = pd.read_parquet(ROOT.parent / "4. cleandata/podes_keys.parquet", columns=["wave", "code", "name"])
names = names.loc[names.wave.eq(2011), ["code", "name"]].drop_duplicates("code")
unit_names = (links.merge(names, on="code", how="left", validate="m:1").sort_values("code")
              .assign(name=lambda f: f.name.fillna(""))
              .groupby("unit_id").agg(kode_2011=("code", " | ".join), nama_2011=("name", " | ".join)))
assert not exposure.duplicated(["ep", "unit_id"]).any()
assert not traits.duplicated(["wave", "unit_id"]).any()

summaries = []
pairs = []
unique_pairs = []
for episode in episodes.itertuples():
    rows = exposure.loc[exposure.ep.eq(episode.ep) & exposure.keep_act & exposure.band.isin(["T", "C"])]
    rows = rows.loc[rows.band.eq("T") | rows.samep]
    assert rows.band.eq("T").sum() == episode.n_T and rows.band.eq("C").sum() == episode.n_C
    rows = (rows.merge(location, on="unit_id", validate="m:1")
            .join(unit_hazard, on="unit_id").merge(baseline_pop, on="unit_id", validate="m:1")
            .merge(traits.loc[traits.wave.eq(episode.pra), ["unit_id", "coastal"]], on="unit_id", validate="m:1"))
    rows = rows.loc[rows["pop"].gt(0)].dropna(subset=["lat", "lon", "kelas_pu2010", "coastal"]).copy()
    # Majority coastal status at the last pre-episode PODES. Coordinates only rank compatible candidates.
    rows["status_pesisir"] = rows.coastal.ge(0.5)
    rows["logpop"] = np.log(rows["pop"])
    lon, lat = np.radians(rows.lon), np.radians(rows.lat)
    rows["sphere_x"] = np.cos(lat) * np.cos(lon)
    rows["sphere_y"] = np.cos(lat) * np.sin(lon)
    rows["sphere_z"] = np.sin(lat)
    eligible = []
    calipers = (25, 50, 100)
    assigned = {radius: [] for radius in calipers}
    for _, cell in rows.groupby(["adm1", "kelas_pu2010", "status_pesisir"]):
        treated = cell.loc[cell.band.eq("T")].sort_values("unit_id")
        control = cell.loc[cell.band.eq("C")].sort_values("unit_id")
        if treated.empty or control.empty:
            continue
        coords = ["sphere_x", "sphere_y", "sphere_z"]
        chord = cdist(treated[coords], control[coords])
        distance = 2 * 6371.0088 * np.arcsin(np.clip(chord / 2, 0, 1))
        ratio = np.abs(treated.logpop.to_numpy()[:, None] - control.logpop.to_numpy())
        distance[ratio > np.log(2)] = np.inf
        pos = distance.argmin(axis=1)
        best = distance[np.arange(len(treated)), pos]
        def row(t, c, km):
            return dict(ep=episode.ep, episode=episode.label, pra=episode.pra, pasca=episode.sesudah,
                        unit_terpapar=t.unit_id, unit_pembanding=c.unit_id, provinsi=t.adm1,
                        kelas_pu2010=int(t.kelas_pu2010), pesisir=bool(t.status_pesisir),
                        mmi_terpapar=t.mmi, mmi_pembanding=c.mmi,
                        penduduk_2011_terpapar=t.pop, penduduk_2011_pembanding=c.pop, jarak_km=km)

        treated_units = list(treated.itertuples())
        control_units = list(control.itertuples())
        for i in np.flatnonzero(best <= max(calipers)):
            eligible.append(row(treated_units[i], control_units[pos[i]], best[i]))
        for radius in calipers:
            # Maximize the number of distinct pairs before minimizing total distance.
            penalty = (len(treated) + 1) * radius
            cost = np.column_stack((np.where(distance <= radius, distance, 2 * penalty),
                                    np.full((len(treated), len(treated)), penalty)))
            left, right = linear_sum_assignment(cost)
            for i, j in zip(left, right):
                if j < len(control) and distance[i, j] <= radius:
                    assigned[radius].append(dict(radius_km=radius, **row(treated_units[i], control_units[j], distance[i, j])))
    pairs.extend(eligible)
    for radius in calipers:
        kept = [p for p in eligible if p["jarak_km"] <= radius]
        unique_pairs.extend(assigned[radius])
        donors = pd.Series([p["unit_pembanding"] for p in kept], dtype=str).value_counts()
        summaries.append(dict(ep=episode.ep, episode=episode.label, pra=episode.pra, pasca=episode.sesudah,
                              covid_pasca=episode.covid_sesudah, radius_km=radius, terpapar_awal=episode.n_T,
                              pembanding_awal=episode.n_C, terpapar_data_lengkap=int(rows.band.eq("T").sum()),
                              pembanding_data_lengkap=int(rows.band.eq("C").sum()),
                              terpapar_berpasangan=len(kept), pembanding_unik=len(donors),
                              pembanding_efektif=len(kept)**2 / (donors**2).sum() if len(donors) else 0,
                              pasangan_tanpa_pengulangan=len(assigned[radius])))

for data, file, extra_keys in [
    (pairs, "q22_pasangan_kandidat.csv", []),
    (unique_pairs, "q22_pasangan_1banding1.csv", ["radius_km"]),
]:
    matches = pd.DataFrame(data)
    keys = ["ep", *extra_keys]
    assert not matches.duplicated([*keys, "unit_terpapar"]).any()
    if extra_keys:
        assert not matches.duplicated([*keys, "unit_pembanding"]).any()
        assert matches.jarak_km.le(matches.radius_km).all()
    assert matches.mmi_terpapar.ge(7).all() and matches.mmi_pembanding.between(4, 6, inclusive="left").all()
    assert (matches.penduduk_2011_terpapar / matches.penduduk_2011_pembanding).between(0.5, 2).all()
    for column, suffix in [("unit_terpapar", "_terpapar"), ("unit_pembanding", "_pembanding")]:
        matches = matches.join(unit_names.add_suffix(suffix), on=column, validate="m:1")
    matches.sort_values([*keys, "unit_terpapar"]).to_csv(OUT / file, index=False)
summary = pd.DataFrame(summaries)
summary.to_csv(OUT / "q22_cakupan.csv", index=False)
print(summary.to_string(index=False))
