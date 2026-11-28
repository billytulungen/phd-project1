"""Describe the last two pre-earthquake PODES outcomes in the frozen q22 pairs."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "5. output/tables/q22"
pairs = pd.read_csv(OUT / "q22_pasangan_1banding1.csv", dtype={"unit_terpapar": str, "unit_pembanding": str})
waves = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
pre = pd.read_parquet(ROOT / "4. cleandata/d01_panel_satuan_v3.parquet",
                      columns=["unit_id", "wave", "conf_any"], filters=[("wave", "<=", int(pairs.pra.max()))])
pre.unit_id = pre.unit_id.astype(str)
panel = pre.pivot(index="unit_id", columns="wave", values="conf_any")
out = []
for (episode, radius, pre_wave), g in pairs.groupby(["episode", "radius_km", "pra"]):
    prior = waves[waves.index(pre_wave) - 1]
    t = panel.reindex(g.unit_terpapar)[[prior, pre_wave]].to_numpy() * 100
    c = panel.reindex(g.unit_pembanding)[[prior, pre_wave]].to_numpy() * 100
    avail = ~(pd.isna(t).any(axis=1) | pd.isna(c).any(axis=1))
    t, c = t[avail], c[avail]
    if len(t):
        out.append(dict(episode=episode, radius_km=radius, pra_awal=prior, pra_akhir=pre_wave,
                        pasangan=len(g), pasangan_teramati=len(t), awal_terpapar=t[:, 0].mean(),
                        awal_pembanding=c[:, 0].mean(), akhir_terpapar=t[:, 1].mean(), akhir_pembanding=c[:, 1].mean(),
                        selisih_perubahan_pra_pp=((t[:, 1]-t[:, 0])-(c[:, 1]-c[:, 0])).mean()))
out = pd.DataFrame(out)
assert (out.pra_awal < out.pra_akhir).all()
out.to_csv(OUT / "q22b_pratren_deskriptif.csv", index=False)
print(out.round(2).to_string(index=False))
