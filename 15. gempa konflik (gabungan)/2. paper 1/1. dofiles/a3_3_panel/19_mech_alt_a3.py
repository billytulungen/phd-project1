"""19_mech_alt_a3.py (2026-10-06)
Inputs for three further channel tests (69_poly_a3_mech_alt.do).

(1) Electoral cycle. pilk_w = 1 if the unit's district held a district-head election (pilkada bupati / wali kota)
    in the 12 months before the wave's enumeration (the PODES conflict recall window). The district is that of the
    unit's 2014 member villages (2014 code = `did` of 18_pilkada_schedule.py); before a child district existed, the
    elections of its parent (the district holding the unit's 2005 code) apply. Re-runs count as elections.
    Enumeration starts: April 2011 and 2014, June 2021, May otherwise (as the cohort cutoffs in the do-files).
(2) Shared fate. share_same = share of touching units whose first MMI >= VI shaking is within 31 days of the unit's
    own first strong shaking (the same event); missing for never-shaken units and units without touching neighbours.
(3) Inter-village cooperation. coop = village reports cooperation with other villages in the reference year
    (PODES 2018 R1406a "tahun 2018", 2021 R1404a "tahun 2020", 2024 R1405a "tahun 2023"; 1 = ada, 2 = tidak ada;
    kelurahan are not asked, code 0 in 2024 -> missing). Unit value = max over member villages; missing if any member
    is missing.

Input : 4. cleandata/pilkada_district_schedule.csv, crosswalk_trace2005_a3.csv, mmi_event_native_a3.csv,
        peta_satuan_a3.gpkg, panel_poly2005_a3.dta; 00. input/PODES (2018, 2021, 2024)
Output: 4. cleandata/mech_alt_poly2005_a3.dta (id_parent_2005, wave_num, pilk_w, coop) and
        4. cleandata/shared_fate_unit_a3.csv (unit_id2005, share_same, n_touch_known)
"""
import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = ROOT / "4. cleandata"
WAVES = {2005: 2, 2008: 3, 2011: 4, 2014: 5, 2018: 6, 2021: 7, 2024: 8}
ENUM = {w: pd.Timestamp(w, 4 if w in (2011, 2014) else 6 if w == 2021 else 5, 1) for w in WAVES}

panel = set(pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005.unique())
C = pd.read_csv(CD / "crosswalk_trace2005_a3.csv", dtype=str)

# ── (1) electoral cycle ─────────────────────────────────────────────────────
E = pd.read_csv(CD / "pilkada_district_schedule.csv")
E["d"] = pd.to_datetime(E.election_date)
E["d"] = E.d.fillna(pd.to_datetime(E.year.astype(str) + "-07-01"))   # year-only elections: mid-year
E["established"] = pd.to_datetime(E.established)
c14 = C[C.wave == "2014"].assign(did=lambda x: x.id_raw.str.zfill(10).str[:4].astype(int))
u2d = c14.groupby("unit_id2005").did.agg(lambda s: s.mode().iloc[0])
log.info(f"units mapped to a 2014 district: {u2d.size:,} of {len(panel):,} panel units "
         f"({u2d.index.isin(list(panel)).sum():,} in panel)")
own = {k: list(g.d) for k, g in E.groupby("did")}
est = E.drop_duplicates("did").set_index("did").established
par = E.drop_duplicates("did").set_index("did").bps_2005
dset = set(E.did)
rows = []
for u, did in u2d.items():
    if u not in panel or did not in dset:
        continue
    dates = list(own[did])
    p = int(par[did])
    if p != did and p in dset and pd.notna(est[did]):
        dates += [d for d in own[p] if d < est[did]]      # parent's elections before the split
    for w, wn in WAVES.items():
        lo, hi = ENUM[w] - pd.DateOffset(months=12), ENUM[w]
        rows.append((u, wn, int(any(lo <= d < hi for d in dates))))
PW = pd.DataFrame(rows, columns=["id_parent_2005", "wave_num", "pilk_w"])
log.info("share of units with a pilkada in the recall window, by wave: "
         + str(PW.groupby("wave_num").pilk_w.mean().round(3).to_dict()))

# ── (2) shared fate ─────────────────────────────────────────────────────────
ev = pd.read_csv(CD / "mmi_event_native_a3.csv", dtype={"unit_id2005": str})
ev["unit_id2005"] = ev.unit_id2005.str.zfill(10)
first = pd.to_datetime(ev[ev.mmi_mean_event >= 6].event_date).groupby(ev.unit_id2005).min()
U = gpd.read_file(CD / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(6933)
U["geometry"] = U.geometry.buffer(0)
t = gpd.sjoin(U, U, predicate="intersects", how="inner")
t = t[t.unit_id2005_left != t.unit_id2005_right][["unit_id2005_left", "unit_id2005_right"]]
t["own"] = t.unit_id2005_left.map(first)
t["nb"] = t.unit_id2005_right.map(first)
t = t[t.own.notna()]
t["same"] = ((t.nb - t.own).abs().dt.days <= 31).astype(float)
SF = t.groupby("unit_id2005_left").agg(share_same=("same", "mean"), n_touch_known=("same", "size")).reset_index()
SF = SF.rename(columns={"unit_id2005_left": "unit_id2005"})
SF.to_csv(CD / "shared_fate_unit_a3.csv", index=False)
log.info(f"shared fate: {len(SF):,} shaken units with touching neighbours; share_same mean "
         f"{SF.share_same.mean():.3f}, share of units with all neighbours shaken by the same event "
         f"{(SF.share_same == 1).mean():.3f}")

# ── (3) inter-village cooperation ───────────────────────────────────────────
B = ROOT / "00. input" / "PODES"
SRC = {2018: ([B / "PODES 2018" / "podes18.dta"], "r1406a"),
       2021: (sorted((B / "PODES 2021").glob("podes21_desa_*.dta")), "r1404a"),
       2024: (sorted((B / "PODES 2024").glob("podes2024_desa_*.dta")), "r1405a")}
KEY = ["r101", "r102", "r103", "r104"]
parts = []
for y, (files, v) in SRC.items():
    for f in files:
        with pd.io.stata.StataReader(f) as r:
            h = {c.lower(): c for c in r.variable_labels()}
        if v in h and all(k in h for k in KEY):
            d = pd.read_stata(f, columns=[h[k] for k in KEY] + [h[v]], convert_categoricals=False)
            d.columns = [c.lower() for c in d.columns]
            clean = lambda s: s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
            d["k"] = (clean(d.r101).str.zfill(2) + clean(d.r102).str.zfill(2) + clean(d.r103).str.zfill(3)
                      + clean(d.r104).str.zfill(3))
            x = pd.to_numeric(d[v], errors="coerce")
            d["coop"] = np.where(x == 1, 1.0, np.where(x == 2, 0.0, np.nan))
            parts.append(d[["k", "coop"]].assign(wave=str(y)))
            log.info(f"{y} {f.name}: {v} cooperation share {d.coop.mean():.3f}, missing {d.coop.isna().mean():.3f}")
            break
K = pd.concat(parts)
m = C[C.wave.isin(["2018", "2021", "2024"])].assign(k=lambda x: x.id_raw.str.zfill(10))
m = m.merge(K, on=["wave", "k"], how="left")
g = m.groupby(["unit_id2005", "wave"])
CO = g.coop.max().mask(m.coop.isna().groupby([m.unit_id2005, m.wave]).any()).reset_index()
CO["wave_num"] = CO.wave.astype(int).map(WAVES)
CO = CO.rename(columns={"unit_id2005": "id_parent_2005"})[["id_parent_2005", "wave_num", "coop"]]
log.info("cooperation (unit) by wave: " + str(CO[CO.id_parent_2005.isin(list(panel))].groupby("wave_num").coop
                                              .agg(["mean", lambda s: s.isna().mean()]).round(3).to_dict()))

OUT = PW.merge(CO, on=["id_parent_2005", "wave_num"], how="left")
assert not OUT.duplicated(["id_parent_2005", "wave_num"]).any()
op = CD / "mech_alt_poly2005_a3.dta"
OUT.to_stata(op, write_index=False, version=118)
log.info(f"saved {op}: {len(OUT):,} unit-waves, {OUT.id_parent_2005.nunique():,} units")
