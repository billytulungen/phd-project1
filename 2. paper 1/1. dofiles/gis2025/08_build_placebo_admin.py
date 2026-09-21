#!/usr/bin/env python3
"""
08_build_placebo_admin.py — NEUTRAL village-administration placebo outcomes
from RAW PODES wave files, for the reporting-artifact falsification test.

Logic: the communal-conflict outcome is self-reported by the village head
(kades) on the PODES form. If the negative conflict effect were a post-quake
reporting artifact (kades shading answers), OTHER items on the SAME form filed
by the SAME reporter should also shift. Village-head demographics (age, sex)
are administrative facts with no plausible earthquake channel at the village
level over the estimation horizon -> valid placebo outcomes.

Variables (field-year availability; 2011 EXCLUDED: apparatus-block coding in
the desa file could not be verified against the nagari-based layout):
  kades_age     age of village head (years)         2005,2008,2014,2018,2021,2024
  kades_female  1 = village head is female          2005,2008,2014,2018,2021,2024

Raw sources (verified against layouts + value distributions 2026-07-07):
  2005 r1301ak3 (umur), r1301ak4 (jenis kelamin 1=L 2=P)
  2008 r1401a_3, r1401a_4
  2014 r1601a_0 (umur; layout R1601A_K3), r1601a_1 (sex; layout R1601A_K4)
       [dta names truncated to 8 chars]
  2018 r1701ak3, r1701ak4
  2021 r1601ak3, r1601ak4 (part file podes21_desa_4.dta)
  2024 r1601a_k3, r1601a_k4 (part file podes2024_desa_04.dta)

Aggregation to id_parent_2003: MEAN across child villages (split-robust; a
max/sum rule would mechanically load on pemekaran). Age cleaned to [17,100].
Output: 3. temp/placebo_admin_nb2005.csv
"""
import glob
import numpy as np
import pandas as pd

import os
# Akar proyek: hormati PROJECT_ROOT bila diset (replikasi), jika tidak jalur penulis.
_ROOT = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1")
B = f"{_ROOT}/00. rawdata/PODES"
T = f"{_ROOT}/3. temp"

def age(s):
    x = pd.to_numeric(s, errors="coerce")
    return x.where((x >= 17) & (x <= 100))

def female(s):
    x = pd.to_numeric(s, errors="coerce")
    return np.where(x == 2, 1.0, np.where(x == 1, 0.0, np.nan))

WAVES = {
 2005: dict(files=[f"{B}/PODES 2005/podes05.dta"], key="id",
   vars={"kades_age": ("r1301ak3", age), "kades_female": ("r1301ak4", female)}),
 2008: dict(files=[f"{B}/PODES 2008/podes08.dta"], key="prop+kab+kec+desa",
   vars={"kades_age": ("r1401a_3", age), "kades_female": ("r1401a_4", female)}),
 2014: dict(files=[f"{B}/PODES 2014/podes14.dta"], key="r101+r102+r103+r104",
   vars={"kades_age": ("r1601a_0", age), "kades_female": ("r1601a_1", female)}),
 2018: dict(files=[f"{B}/PODES 2018/podes18.dta"], key="r101+r102+r103+r104",
   vars={"kades_age": ("r1701ak3", age), "kades_female": ("r1701ak4", female)}),
 2021: dict(files=sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")), key="r101+r102+r103+r104",
   vars={"kades_age": ("r1601ak3", age), "kades_female": ("r1601ak4", female)}),
 2024: dict(files=sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")), key="r101+r102+r103+r104",
   vars={"kades_age": ("r1601a_k3", age), "kades_female": ("r1601a_k4", female)}),
}

def get_cols(path):
    with pd.io.stata.StataReader(path) as r:
        return {c.lower(): c for c in r.variable_labels().keys()}

def build_key(df, spec):
    if "+" in spec:
        parts = spec.split("+")
        k = ""
        pads = [2, 2, 3, 3]
        for p, z in zip(parts, pads):
            k = k + df[p].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(z)
        return k
    return df[spec].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)

cw = pd.read_csv(f"{T}/chain_crosswalk_to_2003.csv", dtype=str)
frames = []
for year, w in WAVES.items():
    need = sorted({c for c, _ in w["vars"].values()})
    keycols = w["key"].split("+") if "+" in w["key"] else [w["key"]]
    dfs = []
    for f in w["files"]:
        have = get_cols(f)
        take_vars = [have[c] for c in need if c in have]
        take_keys = [have[c] for c in keycols if c in have]
        if not take_vars:
            continue
        if len(take_keys) < len(keycols):
            print(f"[{year}] WARN {f.split('/')[-1]}: missing key cols, skipped"); continue
        d = pd.read_stata(f, columns=take_keys + take_vars, convert_categoricals=False)
        d.columns = [c.lower() for c in d.columns]
        d["wave_id"] = build_key(d, w["key"])
        dfs.append(d.drop(columns=[c for c in d.columns if c in keycols]))
    if not dfs:
        print(f"[{year}] NO DATA"); continue
    m = dfs[0]
    for d in dfs[1:]:
        m = m.merge(d, on="wave_id", how="outer", suffixes=("", "_dup"))
        m = m[[c for c in m.columns if not c.endswith("_dup")]]
    out = pd.DataFrame({"wave_id": m["wave_id"]})
    for name, (col, tf) in w["vars"].items():
        if col in m.columns:
            out[name] = tf(m[col])
    out["year_podes"] = year
    cwy = cw[cw.year_podes == str(year)][["wave_id", "id_parent_2003"]]
    out = out.merge(cwy, on="wave_id", how="inner")
    print(f"[{year}] rows={len(m):,} matched->parent={len(out):,}  "
          f"age_mean={out['kades_age'].mean():.1f}  female_share={out['kades_female'].mean():.4f}")
    frames.append(out.drop(columns=["wave_id"]))

allw = pd.concat(frames, ignore_index=True)
pan = allw.groupby(["id_parent_2003", "year_podes"], as_index=False).agg(
    kades_age=("kades_age", "mean"), kades_female=("kades_female", "mean"))
pan.to_csv(f"{T}/placebo_admin_nb2005.csv", index=False)
print(f"\n[save] {T}/placebo_admin_nb2005.csv rows={len(pan):,}")
print(pan.groupby("year_podes").agg(n=("id_parent_2003", "count"),
      age=("kades_age", "mean"), female=("kades_female", "mean")).round(3).to_string())
