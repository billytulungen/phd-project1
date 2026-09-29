#!/usr/bin/env python3
"""
09_build_mech_mobilization.py — mobilization-capacity mechanism panel from
RAW PODES wave files (channel 2: contact / coordination / monitoring-evasion
inputs of collective violence).

Cross-wave audit verified from raw value distributions (2026-07-08):

  rd_pass_any   1=main road passable by 4(+)-wheel vehicles (any time)
                2005 r901b2==1 | 2008 r901b2==1 | 2011 r1002c in 1-3 |
                2014-2024 r1001b2 in 1-3   (missing = no land road; 2024
                stray code 0 -> missing)
  rd_pass_allyr 1=passable year-round without exception (code 1 of 4-cat)
                2011-2024 only (2005/2008 item is binary -> not defined)
  signal_strong 1=strong cell signal in most of the village
                2005 r911==1 | 2008 r910==1 | 2011 r1007b==2 | 2014 r1005b==2
                (2011/2014 coding REVERSED: 1=weak 2=strong 0=none, verified
                by value distributions + 2014 layout) | 2018-2024 r1005c in 1-2
  signal_none   1=no cell signal
                2005 r911==3 | 2008 r910==3 | 2011 r1007b==0 | 2014 r1005b==0 |
                2018-2024 r1005c==4
  light_street  1=any street lighting on the main village road
                2005-2014 r502a==1 | 2018 r502a in 1-2 | 2021/2024 r502b in 1-2
                (2018 redesign 2-cat -> 3-cat: level break, FE absorb levels)

Waves map to id_parent_2003 via 3. temp/chain_crosswalk_to_2003.csv (wave_id);
collapse binary -> max (panel convention). Missing stays missing (no 0-fill).
Output: 3. temp/mech_mobilization_nb2005.csv
"""
import glob

import numpy as np
import pandas as pd

B = "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp"


def _num(s):
    return pd.to_numeric(s, errors="coerce")

def eq(v):
    def f(s):
        x = _num(s)
        return pd.Series(np.where(x.isna(), np.nan, (x == v).astype(float)), index=s.index)
    return f

def isin(vals, na_vals=()):
    def f(s):
        x = _num(s)
        out = np.where(x.isna(), np.nan, x.isin(vals).astype(float))
        for nv in na_vals:
            out = np.where(x == nv, np.nan, out)
        return pd.Series(out, index=s.index)
    return f


WAVES = {
 2005: dict(files=[f"{B}/PODES 2005/podes05.dta"], key="id",
   vars={"rd_pass_any": (["r901b2"], eq(1)),
         "signal_strong": (["r911"], eq(1)), "signal_none": (["r911"], eq(3)),
         "light_street": (["r502a"], eq(1))}),
 2008: dict(files=[f"{B}/PODES 2008/podes08.dta"], key="prop+kab+kec+desa",
   vars={"rd_pass_any": (["r901b2"], eq(1)),
         "signal_strong": (["r910"], eq(1)), "signal_none": (["r910"], eq(3)),
         "light_street": (["r502a"], eq(1))}),
 2011: dict(files=[f"{B}/PODES 2011/podes11.dta"], key="iddesa",
   vars={"rd_pass_any": (["r1002c"], isin([1, 2, 3])),
         "rd_pass_allyr": (["r1002c"], eq(1)),
         "signal_strong": (["r1007b"], eq(2)), "signal_none": (["r1007b"], eq(0)),
         "light_street": (["r502a"], eq(1))}),
 2014: dict(files=[f"{B}/PODES 2014/podes14.dta"], key="r101+r102+r103+r104",
   vars={"rd_pass_any": (["r1001b2"], isin([1, 2, 3])),
         "rd_pass_allyr": (["r1001b2"], eq(1)),
         "signal_strong": (["r1005b"], eq(2)), "signal_none": (["r1005b"], eq(0)),
         "light_street": (["r502a"], eq(1))}),
 2018: dict(files=[f"{B}/PODES 2018/podes18.dta"], key="r101+r102+r103+r104",
   vars={"rd_pass_any": (["r1001b2"], isin([1, 2, 3])),
         "rd_pass_allyr": (["r1001b2"], eq(1)),
         "signal_strong": (["r1005c"], isin([1, 2])), "signal_none": (["r1005c"], eq(4)),
         "light_street": (["r502a"], isin([1, 2]))}),
 2021: dict(files=sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")),
   key="r101+r102+r103+r104",
   vars={"rd_pass_any": (["r1001b2"], isin([1, 2, 3], na_vals=[0])),
         "rd_pass_allyr": (["r1001b2"], eq(1)),
         "signal_strong": (["r1005c"], isin([1, 2])), "signal_none": (["r1005c"], eq(4)),
         "light_street": (["r502b"], isin([1, 2]))}),
 2024: dict(files=sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")),
   key="r101+r102+r103+r104",
   vars={"rd_pass_any": (["r1001b2"], isin([1, 2, 3], na_vals=[0])),
         "rd_pass_allyr": (["r1001b2"], eq(1)),
         "signal_strong": (["r1005c"], isin([1, 2])), "signal_none": (["r1005c"], eq(4)),
         "light_street": (["r502b"], isin([1, 2]))}),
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
raw_frames = []   # [2026-09-29] baris desa mentah, untuk keluaran berkunci induk 2005
for year, w in WAVES.items():
    need = sorted({c for cols, _ in w["vars"].values() for c in cols})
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
    out = pd.DataFrame({"wave_id": m["wave_id"]})
    for name, (cols, tf) in w["vars"].items():
        cols = [c for c in cols if c in m.columns]
        if not cols:
            continue
        out[name] = tf(m[cols[0]])
    out["year_podes"] = year
    raw_frames.append(out.copy())
    cwy = cw[cw.year_podes == str(year)][["wave_id", "id_parent_2003"]]
    out = out.merge(cwy, on="wave_id", how="inner")
    print(f"[{year}] rows={len(m):,} matched->parent={len(out):,}")
    frames.append(out.drop(columns=["wave_id"]))

allw = pd.concat(frames, ignore_index=True)
bins = ["rd_pass_any", "rd_pass_allyr", "signal_strong", "signal_none", "light_street"]
agg = {b: "max" for b in bins if b in allw}
pan = allw.groupby(["id_parent_2003", "year_podes"], as_index=False).agg(agg)
pan.to_csv(f"{T}/mech_mobilization_nb2005.csv", index=False)
print(f"\n[save] {T}/mech_mobilization_nb2005.csv rows={len(pan):,}")
print(pan.groupby("year_podes")[bins].mean().round(3).to_string())
print("\nnonmissing shares by wave:")
print(pan.groupby("year_podes")[bins].apply(lambda d: d.notna().mean()).round(3).to_string())

# ── [2026-09-29] keluaran kedua: dikunci pada induk 2005 ─────────────────────────
# Audit coding: B5.7 (09_mech_mobilization_nb2005.do) menggabungkan berkas berkunci
# induk 2003 di atas ke panel podes_mmi_native_b2005.dta, yang kolom id_parent_2003-nya
# berisi kode 2005 -> 17,1% baris tak berpasangan dan 841 kode berpotensi salah desa.
# Berkas ini membangun indikator yang sama langsung ke induk 2005 lewat
# chain_crosswalk_to_2005 (maks per induk, konvensi panel). Keluaran lama tidak diubah.
cw5 = pd.read_csv(f"{T}/chain_crosswalk_to_2005.csv", dtype=str)
raw = pd.concat(raw_frames, ignore_index=True)
raw["year_podes"] = raw["year_podes"].astype(str)
raw = raw.merge(cw5[["wave_id", "year_podes", "id_parent_2005"]].drop_duplicates(), on=["wave_id", "year_podes"], how="inner")
print(f"\n[p2005] baris desa mentah terpetakan ke induk 2005: {len(raw):,}")
raw["year_podes"] = raw["year_podes"].astype(int)
pan5 = raw.groupby(["id_parent_2005", "year_podes"], as_index=False).agg({b: "max" for b in bins if b in raw})
pan5.to_csv(f"{T}/mech_mobilization_p2005.csv", index=False)
print(f"[save] {T}/mech_mobilization_p2005.csv rows={len(pan5):,}")
print(pan5.groupby("year_podes")[bins].mean().round(3).to_string())
