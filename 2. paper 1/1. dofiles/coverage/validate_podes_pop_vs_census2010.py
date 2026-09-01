"""Validasi ukuran populasi PODES terhadap Sensus Penduduk 2010 tingkat desa.

Keberatan yang wajar: hitungan populasi PODES adalah laporan kepala desa, bukan
enumerasi, sehingga first stage depopulasi (48_depopulation_firststage) bisa
teratenuasi oleh galat pengukuran. Sensus adalah tolok ukurnya. Skrip ini
membandingkan keduanya pada titik waktu terdekat: sensus 2010 lawan PODES 2011.

Sumber sensus: 3. temp/census2010_village_pop.csv (dari build_census2010_village_pop.py)
"""
import pandas as pd, numpy as np
R = "/Users/billytulungen/PhD Project/2. paper 1"
cen = pd.read_csv(f"{R}/3. temp/census2010_village_pop.csv", dtype={"id_desa_2010": str})
pan = pd.read_stata(f"{R}/4. cleandata/analysis_panel_nb2005.dta",
                    columns=["id_parent_2003", "year_podes", "pop", "in_sample"])
pan = pan[(pan.in_sample == 1) & (pan.year_podes == 2011)].copy()
pan["id"] = pan.id_parent_2003.astype(str).str.strip().str.zfill(10)
m = pan.merge(cen, left_on="id", right_on="id_desa_2010", how="left")
d = m[m.pop_census2010.notna() & (m["pop"] > 0) & (m.pop_census2010 > 0)].copy()
d["lp"], d["lc"] = np.log(d["pop"]), np.log(d.pop_census2010)
X = np.column_stack([np.ones(len(d)), d.lc.values]); y = d.lp.values
b, *_ = np.linalg.lstsq(X, y, rcond=None)
res = y - X @ b
se = np.sqrt((res @ res / (len(y) - 2)) * np.linalg.inv(X.T @ X)[1, 1])
rat = d["pop"] / d.pop_census2010
print(f"villages matched      : {len(d):,} of {len(m):,} ({100*len(d)/len(m):.1f} pct)")
print(f"correlation, levels   : {d['pop'].corr(d.pop_census2010):.4f}")
print(f"correlation, logs     : {d.lp.corr(d.lc):.4f}")
print(f"ratio PODES/census    : median {rat.median():.3f}  p10 {rat.quantile(.1):.3f}  p90 {rat.quantile(.9):.3f}")
print(f"log-log slope         : {b[1]:.4f} (SE {se:.4f}), R2 {1-res.var()/y.var():.4f}")
