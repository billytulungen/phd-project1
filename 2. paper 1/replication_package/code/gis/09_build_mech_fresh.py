#!/usr/bin/env python3
"""
09_build_mech_fresh.py — fresh PODES mechanism panel from RAW wave files.
Built from a full cross-wave questionnaire audit (labels: raw dta 2005/2008,
layout xlsx 2011-2024; 2011 codes sanity-checked by value distributions because
its labels come from the nagari layout).

Variables (field-year availability):
  gotong_any    1=gotong-royong practice exists      2005,2011,2014,2018,2021,2024
  gotong_high   1=most residents participate          2018,2021,2024 (3-cat item)
  siskam_build  1=village built/maintains poskamling  2005,2008,2014,2018,2021,2024
  n_linmas      # linmas/hansip members               all 7
  n_masjid      # mosques                             all 7
  n_worship     masjid+gereja(K/Kat)+pura             all 7
  n_tki         # residents working abroad (TKI)      all 7
  crime_theft   1=any theft in past year              2005,2008,2018,2021,2024
  agri_income   1=main income source = agriculture    2005,2008,2014,2018,2021,2024

Waves map to id_parent_2003 via 3. temp/chain_crosswalk_to_2003.csv (wave_id);
collapse binary->max, counts->sum. Output: 3. temp/mech_fresh_nb2005.csv
"""
import os
import glob
import numpy as np
import pandas as pd

B = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1") + "/00. rawdata/PODES"
T = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1") + "/3. temp"

# per wave: list of files; key spec; var extraction spec
# spec entries: out_name -> (list of raw cols, transform)
def eq1(s):   return (pd.to_numeric(s, errors="coerce") == 1).astype(float)
def lt3(s):   return (pd.to_numeric(s, errors="coerce") < 3).astype(float)
def cnt(s):   return pd.to_numeric(s, errors="coerce")

WAVES = {
 2005: dict(files=[f"{B}/PODES 2005/podes05.dta"], key="id",
   vars={"gotong_any": (["r707"], eq1), "siskam_build": (["r1206a"], eq1),
         "n_linmas": (["r1208"], cnt), "n_masjid": (["r703a"], cnt),
         "n_worship": (["r703a","r703c","r703d","r703e"], "sum"),
         "n_tki": (["r406b1","r406b2"], "sum"), "crime_theft": (["r1204ak2"], eq1),
         "crime_robbery": (["r1204bk2"], eq1), "crime_assault": (["r1204dk2"], eq1),
         "agri_income": (["r402"], eq1)}),
 2008: dict(files=[f"{B}/PODES 2008/podes08.dta"], key="prop+kab+kec+desa",
   vars={"siskam_build": (["r1206a"], eq1), "n_linmas": (["r1208a"], cnt),
         "n_masjid": (["r703a"], cnt),
         "n_worship": (["r703a","r703c","r703d","r703e"], "sum"),
         "n_tki": (["r404b"], cnt), "crime_theft": (["r1203a01"], eq1),
         "crime_robbery": (["r1203a02"], eq1), "crime_assault": (["r1203a06"], eq1),
         "agri_income": (["r402"], eq1)}),
 2011: dict(files=[f"{B}/PODES 2011/podes11.dta"], key="iddesa",
   vars={"gotong_any": (["r808"], eq1), "n_linmas": (["r1310"], cnt),
         "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r402a","r402b"], "sum")}),
 2014: dict(files=[f"{B}/PODES 2014/podes14.dta"], key="r101+r102+r103+r104",
   vars={"gotong_any": (["r807a"], eq1), "siskam_build": (["r1304a"], eq1),
         "n_linmas": (["r1305"], cnt), "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r403b1","r403b2"], "sum"), "agri_income": (["r404a"], eq1)}),
 2018: dict(files=[f"{B}/PODES 2018/podes18.dta"], key="r101+r102+r103+r104",
   vars={"gotong_any": (["r809a"], lt3), "gotong_high": (["r809a"], eq1),
         "siskam_build": (["r1304a"], eq1), "n_linmas": (["r1305"], cnt),
         "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r402b1","r402b2"], "sum"),
         "crime_theft": (["r1303a01k3"], eq1),
         "crime_robbery": (["r1303a02k3"], eq1), "crime_assault": (["r1303a04k3"], eq1), "agri_income": (["r403a"], eq1)}),
 2021: dict(files=sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")), key="r101+r102+r103+r104",
   vars={"gotong_any": (["r808a"], lt3), "gotong_high": (["r808a"], eq1),
         "siskam_build": (["r1304a"], eq1), "n_linmas": (["r1305"], cnt),
         "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r402b1","r402b2"], "sum"),
         "crime_theft": (["r1303a01k3"], eq1),
         "crime_robbery": (["r1303a02k3"], eq1), "crime_assault": (["r1303a04k3"], eq1), "agri_income": (["r403a"], eq1)}),
 2024: dict(files=sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")), key="r101+r102+r103+r104",
   vars={"gotong_any": (["r808a"], lt3), "gotong_high": (["r808a"], eq1),
         "siskam_build": (["r1304a"], eq1), "n_linmas": (["r1305"], cnt),
         "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r402b1","r402b2"], "sum"),
         "crime_theft": (["r1303a1k3"], eq1),
         "crime_robbery": (["r1303a2k3"], eq1), "crime_assault": (["r1303a4k3"], eq1), "agri_income": (["r403a"], eq1)}),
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
    # collect needed cols per file part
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
            print(f"[{year}] WARN {f.split('/')[-1]}: missing key cols, skipped"); continue
        d = pd.read_stata(f, columns=take_keys + take_vars, convert_categoricals=False)
        d.columns = [c.lower() for c in d.columns]
        d["wave_id"] = build_key(d, w["key"])
        dfs.append(d.drop(columns=[c for c in d.columns if c in keycols]))
    if not dfs:
        print(f"[{year}] NO DATA"); continue
    # merge parts on wave_id (each part has distinct vars)
    m = dfs[0]
    for d in dfs[1:]:
        m = m.merge(d, on="wave_id", how="outer", suffixes=("", "_dup"))
        m = m[[c for c in m.columns if not c.endswith("_dup")]]
    out = pd.DataFrame({"wave_id": m["wave_id"]})
    for name, (cols, tf) in w["vars"].items():
        cols = [c for c in cols if c in m.columns]
        if not cols:
            continue
        if tf == "sum":
            out[name] = m[cols].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1)
        else:
            out[name] = tf(m[cols[0]])
    # TKI gate: missing counts when gate says none -> 0 (2021 pattern)
    if "n_tki" in out: out["n_tki"] = out["n_tki"].fillna(0)
    out["year_podes"] = year
    # map to id_parent_2003
    cwy = cw[cw.year_podes == str(year)][["wave_id", "id_parent_2003"]]
    out = out.merge(cwy, on="wave_id", how="inner")
    print(f"[{year}] rows={len(m):,} matched->parent={len(out):,}  vars={[c for c in out.columns if c not in ('wave_id','year_podes','id_parent_2003')]}")
    frames.append(out.drop(columns=["wave_id"]))

allw = pd.concat(frames, ignore_index=True)
bins = ["gotong_any", "gotong_high", "siskam_build", "crime_theft", "crime_robbery", "crime_assault", "agri_income"]
cnts = ["n_linmas", "n_masjid", "n_worship", "n_tki"]
agg = {**{b: "max" for b in bins if b in allw}, **{c: "sum" for c in cnts if c in allw}}
pan = allw.groupby(["id_parent_2003", "year_podes"], as_index=False).agg(agg)
pan.to_csv(f"{T}/mech_fresh_nb2005.csv", index=False)
print(f"\n[save] {T}/mech_fresh_nb2005.csv rows={len(pan):,}")
print(pan.groupby("year_podes").agg(n=("id_parent_2003","count"),
      gotong=("gotong_any","mean"), siskam=("siskam_build","mean"),
      theft=("crime_theft","mean"), tki=("n_tki","mean"),
      linmas=("n_linmas","mean"), worship=("n_worship","mean"),
      agri=("agri_income","mean")).round(3).to_string())
