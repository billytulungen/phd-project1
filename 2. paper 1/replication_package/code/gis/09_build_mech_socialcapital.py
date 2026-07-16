#!/usr/bin/env python3
"""
09_build_mech_socialcapital.py — social-capital / organizational-capacity
mechanism panel from RAW PODES wave files (anti-confounder battery:
post-disaster solidarity vs mobilization-capacity collapse).

Verified from raw value distributions (2026-07-08):

  sport_any      1=any active sports activity group (kelompok kegiatan
                 olahraga) in the village. Items coded in BPS odd/even pairs
                 (1/2, 7/8): odd = ada. Waves: all 7.
                 2005 r804[a-h]k3 (8 items) | 2008 r803a_3..f_3 + r803g,r803h
                 (8) | 2011 r903[a-j]k3 (10) | 2014 r903[a-j]_k3 (10) |
                 2018-2024 r901[a-j]k3 (10; k/l ignored for comparability)
  n_sport        count of active sports groups among the wave's items
                 (item-set 8 vs 10: level break absorbed by wave FE, disclose)
  karang_taruna  1=village has at least one Karang Taruna (youth organization)
                 2018 r811b | 2021 r809b | 2024 r809b   (counts; >0)
  n_lembaga      total village community institutions: PKK + Karang taruna +
                 Lembaga adat + Kelompok tani + Lembaga pengelolaan air +
                 Pokmas. 2018 r811a-f | 2021 r809a-f | 2024 r809a-f

Waves map to id_parent_2003 via 3. temp/chain_crosswalk_to_2003.csv (wave_id);
collapse binary -> max, counts -> sum (panel convention).
Output: 3. temp/mech_socialcapital_nb2005.csv
"""
import os
import glob

import numpy as np
import pandas as pd

B = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1") + "/00. rawdata/PODES"
T = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1") + "/3. temp"


def _num(s):
    return pd.to_numeric(s, errors="coerce")


def odd_ada(df, cols):
    """BPS pair coding: odd value = ada. Returns per-item 0/1 frame (NaN kept)."""
    out = pd.DataFrame(index=df.index)
    for c in cols:
        x = _num(df[c])
        out[c] = np.where(x.isna(), np.nan, (x % 2 == 1).astype(float))
    return out


S2005 = [f"r804{l}k3" for l in "abcdefgh"]
S2008 = ["r803a_3", "r803b_3", "r803c_3", "r803d_3", "r803e_3", "r803f_3",
         "r803g", "r803h"]
S2011 = [f"r903{l}k3" for l in "abcdefghij"]
S2014 = [f"r903{l}_k3" for l in "abcdefghij"]
S2018 = [f"r901{l}k3" for l in "abcdefghij"]
L2018 = [f"r811{l}" for l in "abcdef"]
L2124 = [f"r809{l}" for l in "abcdef"]

WAVES = {
 2005: dict(files=[f"{B}/PODES 2005/podes05.dta"], key="id", sport=S2005, lemb=None),
 2008: dict(files=[f"{B}/PODES 2008/podes08.dta"], key="prop+kab+kec+desa", sport=S2008, lemb=None),
 2011: dict(files=[f"{B}/PODES 2011/podes11.dta"], key="iddesa", sport=S2011, lemb=None),
 2014: dict(files=[f"{B}/PODES 2014/podes14.dta"], key="r101+r102+r103+r104", sport=S2014, lemb=None),
 2018: dict(files=[f"{B}/PODES 2018/podes18.dta"], key="r101+r102+r103+r104", sport=S2018, lemb=L2018),
 2021: dict(files=sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")),
            key="r101+r102+r103+r104", sport=S2018, lemb=L2124),
 2024: dict(files=sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")),
            key="r101+r102+r103+r104", sport=S2018, lemb=L2124),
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
    need = list(w["sport"]) + (list(w["lemb"]) if w["lemb"] else [])
    keycols = w["key"].split("+") if "+" in w["key"] else [w["key"]]
    dfs = []
    for f in w["files"]:
        have = get_cols(f)
        take_vars = [have[c] for c in need if c in have]
        take_keys = [have[c] for c in keycols if c in have]
        if not take_vars:
            continue
        if len(take_keys) < len(keycols):
            print(f"[{year}] WARN {f.split('/')[-1]}: missing key cols, skipped")
            continue
        d = pd.read_stata(f, columns=take_keys + take_vars, convert_categoricals=False)
        d.columns = [c.lower() for c in d.columns]
        d["wave_id"] = build_key(d, w["key"])
        dfs.append(d.drop(columns=[c for c in d.columns if c in keycols]))
    if not dfs:
        print(f"[{year}] NO DATA")
        continue
    m = dfs[0]
    for d in dfs[1:]:
        m = m.merge(d, on="wave_id", how="outer", suffixes=("", "_dup"))
        m = m[[c for c in m.columns if not c.endswith("_dup")]]
    sp_cols = [c for c in w["sport"] if c in m.columns]
    missing_items = [c for c in w["sport"] if c not in m.columns]
    if missing_items:
        print(f"[{year}] WARN missing sport items: {missing_items}")
    sp = odd_ada(m, sp_cols)
    out = pd.DataFrame({"wave_id": m["wave_id"]})
    out["sport_any"] = sp.max(axis=1)
    out["n_sport"] = sp.sum(axis=1, min_count=1)
    if w["lemb"]:
        lb_cols = [c for c in w["lemb"] if c in m.columns]
        lb = m[lb_cols].apply(_num)
        # counts occasionally carry stray large values; cap at 20 per institution
        lb = lb.clip(upper=20)
        kt_col = w["lemb"][1]
        if kt_col in m.columns:
            kt = _num(m[kt_col]).clip(upper=20)
            out["karang_taruna"] = np.where(kt.isna(), np.nan, (kt > 0).astype(float))
        out["n_lembaga"] = lb.sum(axis=1, min_count=1)
    out["year_podes"] = year
    cwy = cw[cw.year_podes == str(year)][["wave_id", "id_parent_2003"]]
    out = out.merge(cwy, on="wave_id", how="inner")
    print(f"[{year}] rows={len(m):,} matched->parent={len(out):,} sport_items={len(sp_cols)}")
    frames.append(out.drop(columns=["wave_id"]))

allw = pd.concat(frames, ignore_index=True)
agg = {"sport_any": "max", "karang_taruna": "max",
       "n_sport": "sum", "n_lembaga": "sum"}
agg = {k: v for k, v in agg.items() if k in allw.columns}
pan = allw.groupby(["id_parent_2003", "year_podes"], as_index=False).agg(agg)
pan.to_csv(f"{T}/mech_socialcapital_nb2005.csv", index=False)
print(f"\n[save] {T}/mech_socialcapital_nb2005.csv rows={len(pan):,}")
cols = [c for c in ["sport_any", "n_sport", "karang_taruna", "n_lembaga"] if c in pan.columns]
print(pan.groupby("year_podes")[cols].mean().round(3).to_string())
print("\nnonmissing shares by wave:")
print(pan.groupby("year_podes")[cols].apply(lambda d: d.notna().mean()).round(3).to_string())
