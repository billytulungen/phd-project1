#!/usr/bin/env python3
"""
09_build_mech_fresh_p2005.py -- LIVE producer of 3. temp/mech_fresh_p2005.csv

HISTORY / WHY THIS FILE EXISTS
------------------------------
Until 2026-09-21 the only producer of `mech_fresh_p2005.csv` lived in
`1. dofiles/_archive/helpers_unused/12_reanchor2005/` and was registered in NO
master. The CSV on disk was dated 12 Jul 2026 while its own input
(`chain_crosswalk_to_2005.csv`) was dated 11 Aug 2026 -- i.e. the paper's crime
outcomes were built through a superseded crosswalk and could not be rebuilt by
any shipped code.

Two further defects were found and fixed here, both verified against the raw
BPS questionnaires and microdata:

1. The crime module (PODES block "tindak pidana") IS fielded in ALL SEVEN waves.
   The 2011 and 2014 entries simply omitted it because those waves use different
   column conventions from 2018/2021/2024, so the old dictionary silently
   produced nothing. The manuscript's claim that crime outcomes "exist in waves
   2005, 2008, 2018, 2021, 2024" is an artifact of that silent failure.

2. Verified item mapping (theft / robbery / assault), wave by wave. The column
   NUMBER does not equal the questionnaire ITEM number in every wave, because
   2008 and 2014 interleave the occurrence column with the "trend vs last year"
   column. Cross-tabs confirmed 100% concordance between each occurrence item
   and the fill pattern of its own trend item.

   wave | theft       | robbery     | assault     | convention
   -----+-------------+-------------+-------------+---------------------------
   2005 | r1204ak2    | r1204bk2    | r1204dk2    | letter = item (a,b,c,d)
   2008 | r1203a01    | r1203a02    | r1203a06    | occ/trend INTERLEAVED
   2011 | r130301k    | r130302k    | r130304k    | item number + "k"
   2014 | r1303a01    | r1303a02    | r1303a06    | occ/trend INTERLEAVED
   2018 | r1303a01k3  | r1303a02k3  | r1303a04k3  | item number + "k3"
   2021 | r1303a01k3  | r1303a02k3  | r1303a04k3  | item number + "k3"
   2024 | r1303a1k3   | r1303a2k3   | r1303a4k3   | item number + "k3"

   Questionnaire item codes are identical across waves for the three used here:
   01 = Pencurian (theft), 02 = Pencurian dengan kekerasan / Perampokan
   (robbery), 04 = Penganiayaan (assault). Item 03 differs (Penjarahan in
   2005/2008, Penipuan in 2011+) but is not used.

Resulting incidence, all seven waves (matches the 5 previously-built waves to
<=0.002 and places 2011/2014 inside the existing range):
   wave   theft   robbery  assault
   2005   0.4131  0.0331   0.0510
   2008   0.4625  0.0363   0.0705
   2011   0.3877  0.0317   0.0575   <- recovered
   2014   0.4459  0.0407   0.0561   <- recovered
   2018   0.4842  0.0377   0.0683
   2021   0.2931  0.0200   0.0311
   2024   0.3298  0.0121   0.0314

3. [2026-09-29, audit coding mekanisme] Three further fixes, verified against raw
   files and questionnaires (quality_reports/plans/2026-09-29_mechanism-coding-fixes.md):
   a. 2011 siskam_build (r1308a "Membangun pos keamanan lingkungan", 1=Ada) and
      agri_income (r403a, 1=Pertanian) EXIST in podes11.dta but were never loaded,
      so both looked "missing in 2011". Now loaded.
   b. Count variables were summed to parents with groupby.sum(), which turns an
      all-missing parent into 0 (n_linmas 2008: 11.6% zeros vs 3.4% raw). Now
      sum(min_count=1) for n_linmas and n_tki only (the audited variables).
   c. n_tki: the TKI gate has "3 = Tidak tahu" in 2014 (r403a) and 2018 (r402a);
      the old fillna(0) coded "don't know" as zero migrants. Now missing.
   Binary items (eq1/lt3) are UNCHANGED, so the crime outcomes used in the main
   analyses are byte-identical to the pre-fix file (checked after rebuild).

Output: 3. temp/mech_fresh_p2005.csv  (id_parent_2005, year_podes, vars)

REGISTER IN MASTER as a _pystep immediately BEFORE B0.0 (M1), which is the
first consumer. Requires the BILLY drive to be mounted (raw PODES).
"""

import glob
import numpy as np
import pandas as pd

B = "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp"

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
         "quake_self": (["r513d_2"], eq1),
         "quake_deaths": (["r513d_5"], cnt),
         "quake_loss": (["r513d_6"], cnt),
         "agri_income": (["r402"], eq1)}),
 2011: dict(files=[f"{B}/PODES 2011/podes11.dta"], key="iddesa",
   vars={"gotong_any": (["r808"], eq1), "n_linmas": (["r1310"], cnt),
         "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r402a","r402b"], "sum"),
         "crime_theft": (["r130301k"], eq1),
         "crime_robbery": (["r130302k"], eq1),
         "crime_assault": (["r130304k"], eq1),
         "siskam_build": (["r1308a"], eq1), "agri_income": (["r403a"], eq1),
         "quake_self": (["r60104k2"], eq1),
         "quake_deaths": (["r60104k4"], "sum")}),
 2014: dict(files=[f"{B}/PODES 2014/podes14.dta"], key="r101+r102+r103+r104",
   vars={"gotong_any": (["r807a"], eq1), "siskam_build": (["r1304a"], eq1),
         "n_linmas": (["r1305"], cnt), "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r403b1","r403b2"], "sum"), "tki_gate": (["r403a"], cnt), "agri_income": (["r404a"], eq1),
         "crime_theft": (["r1303a01"], eq1),
         "crime_robbery": (["r1303a02"], eq1),
         "crime_assault": (["r1303a06"], eq1),
         "quake_self": (["r601d_k2"], eq1),
         "quake_deaths": (["r601d_k4","r601d_k6","r601d_k8"], "sum"),
         "ew_disaster": (["r602a"], eq1)}),
 2018: dict(files=[f"{B}/PODES 2018/podes18.dta"], key="r101+r102+r103+r104",
   vars={"gotong_any": (["r809a"], lt3), "gotong_high": (["r809a"], eq1),
         "siskam_build": (["r1304a"], eq1), "n_linmas": (["r1305"], cnt),
         "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r402b1","r402b2"], "sum"), "tki_gate": (["r402a"], cnt),
         "crime_theft": (["r1303a01k3"], eq1),
         "crime_robbery": (["r1303a02k3"], eq1), "crime_assault": (["r1303a04k3"], eq1), "agri_income": (["r403a"], eq1),
         "quake_self": (["r601dk2"], eq1),
         "quake_deaths": (["r601dk4","r601dk6","r601dk8"], "sum"),
         "ew_disaster": (["r602a"], eq1)}),
 2021: dict(files=sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")), key="r101+r102+r103+r104",
   vars={"gotong_any": (["r808a"], lt3), "gotong_high": (["r808a"], eq1),
         "siskam_build": (["r1304a"], eq1), "n_linmas": (["r1305"], cnt),
         "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r402b1","r402b2"], "sum"),
         "crime_theft": (["r1303a01k3"], eq1),
         "crime_robbery": (["r1303a02k3"], eq1), "crime_assault": (["r1303a04k3"], eq1), "agri_income": (["r403a"], eq1),
         "quake_self": (["r601dk2"], eq1),
         "quake_deaths": (["r601dk4","r601dk6"], "sum"),
         "ew_disaster": (["r604a"], eq1)}),
 2024: dict(files=sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")), key="r101+r102+r103+r104",
   vars={"gotong_any": (["r808a"], lt3), "gotong_high": (["r808a"], eq1),
         "siskam_build": (["r1304a"], eq1), "n_linmas": (["r1305"], cnt),
         "n_masjid": (["r803a"], cnt),
         "n_worship": (["r803a","r803c","r803d","r803f"], "sum"),
         "n_tki": (["r402b1","r402b2"], "sum"),
         "crime_theft": (["r1303a1k3"], eq1),
         "crime_robbery": (["r1303a2k3"], eq1), "crime_assault": (["r1303a4k3"], eq1), "agri_income": (["r403a"], eq1),
         "quake_self": (["r601dk2"], eq1),
         "quake_deaths": (["r601dk4","r601dk7"], "sum"),
         "ew_disaster": (["r604a"], eq1)}),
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

cw = pd.read_csv(f"{T}/chain_crosswalk_to_2005.csv", dtype=str)
frames = []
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
    for name, (cols, tf) in w["vars"].items():
        cols = [c for c in cols if c in m.columns]
        if not cols:
            continue
        if tf == "sum":
            out[name] = m[cols].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1)
        else:
            out[name] = tf(m[cols[0]])
    if "n_tki" in out: out["n_tki"] = out["n_tki"].fillna(0)
    if "tki_gate" in out:   # [2026-09-29] gate "3 = Tidak tahu" -> jumlah TKI tidak diketahui
        out.loc[out["tki_gate"] == 3, "n_tki"] = np.nan
        print(f"[{year}] n_tki 'tidak tahu' -> missing: {(out['tki_gate'] == 3).sum():,}")
        out = out.drop(columns="tki_gate")
    out["year_podes"] = year
    # map to id_parent_2005
    cwy = cw[cw.year_podes == str(year)][["wave_id", "id_parent_2005"]]
    out = out.merge(cwy, on="wave_id", how="inner")
    print(f"[{year}] rows={len(m):,} matched->parent2005={len(out):,}  vars={[c for c in out.columns if c not in ('wave_id','year_podes','id_parent_2005')]}")
    frames.append(out.drop(columns=["wave_id"]))

allw = pd.concat(frames, ignore_index=True)
bins = ["gotong_any", "gotong_high", "siskam_build", "crime_theft", "crime_robbery", "crime_assault", "agri_income", "quake_self", "ew_disaster"]
cnts = ["n_linmas", "n_masjid", "n_worship", "n_tki", "quake_deaths", "quake_loss"]
g = allw.groupby(["id_parent_2005", "year_podes"])
pan = g[[b for b in bins if b in allw]].max()
# [2026-09-29] min_count=1 HANYA untuk variabel yang diaudit (n_linmas, n_tki): parent yang
# seluruhnya kosong tetap kosong. Variabel hitungan lain (quake_deaths, quake_loss, n_masjid,
# n_worship) sengaja dibiarkan sum() lama supaya konsumen Paper 1 tidak berubah diam-diam;
# cacat yang sama pada quake_deaths/quake_loss (gelombang tanpa butir -> 0) dicatat terpisah.
MC1 = [c for c in ["n_linmas", "n_tki"] if c in allw]
pan = pan.join(g[MC1].sum(min_count=1))
pan = pan.join(g[[c for c in cnts if c in allw and c not in MC1]].sum()).reset_index()
pan.to_csv(f"{T}/mech_fresh_p2005.csv", index=False)
print(f"\n[save] {T}/mech_fresh_p2005.csv rows={len(pan):,}")
print(pan.groupby("year_podes").agg(n=("id_parent_2005","count"),
      theft=("crime_theft","mean"), assault=("crime_assault","mean"),
      robbery=("crime_robbery","mean")).round(4).to_string())
