"""03b_raw_cov_tv_a3.py  (2026-10-06)
Time-varying versions of the 2005 pre-treatment covariates, for the csdid robustness check in 53b_poly_a3_cov_tv.do.

With panel data csdid uses only the base-period value of each covariate (csdid help: "even if covariates are
time-varying, only the base-period (earlier-period) values are used"). For post-treatment ATT(g,t) the base period
is g-1, so passing these per-wave values conditions each cohort on its characteristics in the wave before its first
strong shaking, instead of on 2005 values for every cohort.

Items (same question in every wave; codes checked in the layouts and raw files, 2026-10-06):
  forest_in / forest_edge  location of the village relative to forest/forest area, 1 = inside, 2 = edge, 3 = outside:
      2005 r305, 2008 r305 (the 2008 layout labels r305 "Jumlah Terminal", but the data label is "wilayah desa/kel
      berada" and the 1/2/3 distribution matches 2005), 2011 r306a (nagari file R305A), 2014 r308a, 2018-2024 r309a.
  pop   male + female population: 2005, 2008 and 2011 r401a + r401b (2011 nagari: jorong R301A + R301B summed).
        Not disseminated from 2014 on (PODES 2021 "Data yang tidak didiseminasikan"), so 2014-2024 carry the 2011
        value forward (pop_cf = 1). Cohorts 2018, 2021 and 2024 are therefore conditioned on 2011 population.
  agri  agriculture as the main income source: taken from mech_poly2005_a3.dta (agri_income, built in 03).
Unit aggregation as in 03: forest = max over member villages, pop = sum; missing if any member is missing.
Output: 4. cleandata/cov_tv_poly2005_a3.dta (id_parent_2005, wave_num, forest_in, forest_edge, ln_pop, pop_cf, agri)
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import glob
import numpy as np, pandas as pd, dbfread

R0 = "/Users/billytulungen/PhD Project/2. paper 1"
CD = f"{R0}/4. cleandata"
B = f"{R0}/00. input/PODES"
def num(s): return pd.to_numeric(s, errors="coerce")

W = {
    2005: ([f"{B}/PODES 2005/podes05.dta"], "id", "r305", ["r401a", "r401b"]),
    2008: ([f"{B}/PODES 2008/podes08.dta"], "prop+kab+kec+desa", "r305", ["r401a", "r401b"]),
    2011: ([f"{B}/PODES 2011/podes11.dta"], "iddesa", "r306a", ["r401a", "r401b"]),
    2014: ([f"{B}/PODES 2014/podes14.dta"], "r101+r102+r103+r104", "r308a", []),
    2018: ([f"{B}/PODES 2018/podes18.dta"], "r101+r102+r103+r104", "r309a", []),
    2021: (sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")), "r101+r102+r103+r104", "r309a", []),
    2024: (sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")), "r101+r102+r103+r104", "r309a", []),
}
def cols_of(p):
    with pd.io.stata.StataReader(p) as r: return {c.lower(): c for c in r.variable_labels().keys()}
def key(df, spec):   # identical to 03_raw_mech_cov.py
    if "+" in spec:
        k = ""
        for p, z in zip(spec.split("+"), [2, 2, 3, 3]):
            k = k + df[p].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(z)
        return k
    return df[spec].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)

out = []
for y, (files, kspec, fv, pv) in W.items():
    kc = kspec.split("+"); need = [fv] + pv
    dfs = []
    for f in files:
        h = cols_of(f); tv = [h[c] for c in need if c in h]; tk = [h[c] for c in kc if c in h]
        if not tv or len(tk) < len(kc): continue
        d = pd.read_stata(f, columns=tk + tv, convert_categoricals=False); d.columns = [c.lower() for c in d.columns]
        d["id"] = key(d, kspec); dfs.append(d.drop(columns=[c for c in kc if c != "id"]))
    m = dfs[0]
    for d in dfs[1:]:
        m = m.merge(d, on="id", how="outer", suffixes=("", "_dup")); m = m[[c for c in m.columns if not c.endswith("_dup")]]
    assert fv in m and all(c in m for c in pv), (y, list(m.columns))
    fo = num(m[fv]).where(num(m[fv]).isin([1, 2, 3]))
    r = pd.DataFrame({"wave": str(y), "id": m["id"],
                      "forest_in": np.where(fo.isna(), np.nan, (fo == 1).astype(float)),
                      "forest_edge": np.where(fo.isna(), np.nan, (fo == 2).astype(float)),
                      "pop": m[pv].apply(num).sum(axis=1, min_count=len(pv)) if pv else np.nan})
    r = r.drop_duplicates("id")
    print(y, len(r), "forest codes", fo.value_counts(dropna=False).sort_index().to_dict(),
          "| pop mean", round(float(np.nanmean(r["pop"])), 1) if pv else "n/a", flush=True)
    out.append(r)

# West Sumatra nagari 2011 (not in podes11.dta): forest from the nagari file (R305A = desa item 306),
# population from the jorong file (R301A/R301B = desa items 401a/401b), summed to the nagari
NB = f"{B}/PODES 2011"
def dbf(f): return pd.DataFrame(iter(dbfread.DBF(f, char_decode_errors="ignore")))
def kid(d): return (d.KODE_PROV.astype(str).str.zfill(2) + d.KODE_KAB.astype(str).str.zfill(2)
                    + d.KODE_KEC.astype(str).str.zfill(3) + d.KODE_DESA.astype(str).str.zfill(3))
n1 = dbf(f"{NB}/PODES 2011 Nagari/DATA/podes_nagari_2011_d1.dbf"); n1["id"] = kid(n1)
j1 = dbf(f"{NB}/PODES 2011 Jorong/DATA/podes_jorong_2011_d1.dbf"); j1["id"] = kid(j1)
jp = j1.assign(p=j1[["R301A", "R301B"]].apply(num).sum(axis=1, min_count=2)).groupby("id").p.sum(min_count=1)
fo = num(n1.R305A).where(num(n1.R305A).isin([1, 2, 3]))
nr = pd.DataFrame({"wave": "2011", "id": n1.id, "forest_in": np.where(fo.isna(), np.nan, (fo == 1).astype(float)),
                   "forest_edge": np.where(fo.isna(), np.nan, (fo == 2).astype(float))})
nr = nr.merge(jp.rename("pop"), left_on="id", right_index=True, how="left")
print("nagari 2011", len(nr), "with jorong population", int(nr["pop"].notna().sum()), flush=True)
out.append(nr)

R = pd.concat(out, ignore_index=True)
assert not R.duplicated(["wave", "id"]).any()
C = pd.read_csv(f"{CD}/crosswalk_trace2005_a3.csv", dtype=str); C["k"] = C.id_raw.str.zfill(10)
P = pd.read_stata(f"{CD}/panel_poly2005_a3.dta", columns=["id_parent_2005", "wave_num"])
C = C[C.unit_id2005.isin(set(P.id_parent_2005))]
m = C.merge(R.rename(columns={"id": "k"}), on=["wave", "k"], how="left", indicator=True)
print("members without a row:", (m._merge == "left_only").groupby(m.wave).sum().to_dict())
g = m.groupby(["unit_id2005", "wave"])
A = g[["forest_in", "forest_edge"]].max().join(g[["pop"]].sum(min_count=1))
miss = m[["forest_in", "pop"]].isna().groupby([m.unit_id2005, m.wave]).any()
A[["forest_in", "forest_edge"]] = A[["forest_in", "forest_edge"]].mask(miss[["forest_in"]].values.repeat(2, axis=1))
A["pop"] = A["pop"].mask(miss["pop"])
A = A.reset_index()
A["wave_num"] = A.wave.map({w: i + 2 for i, w in enumerate(["2005", "2008", "2011", "2014", "2018", "2021", "2024"])})
A = A.rename(columns={"unit_id2005": "id_parent_2005"}).drop(columns="wave").sort_values(["id_parent_2005", "wave_num"])
# population: carry the last observed value (2011) forward to 2014-2024
A["pop_cf"] = (A.wave_num >= 5).astype(int)
A.loc[A.wave_num >= 5, "pop"] = np.nan
A["pop"] = A.groupby("id_parent_2005")["pop"].ffill()
A["ln_pop"] = np.log(A["pop"].where(A["pop"] > 0))
M = pd.read_stata(f"{CD}/mech_poly2005_a3.dta", columns=["id_parent_2005", "wave_num", "agri_income"])
A = A.merge(M.rename(columns={"agri_income": "agri"}), on=["id_parent_2005", "wave_num"], how="left", validate="1:1")
assert len(A) == len(P)
print("means per wave:"); print(A.groupby("wave_num")[["forest_in", "forest_edge", "ln_pop", "agri"]].mean().round(3).to_string())
print("missing per wave:"); print(A.groupby("wave_num")[["forest_in", "ln_pop", "agri"]].apply(lambda d: d.isna().sum()).to_string())
X5 = pd.read_stata(f"{CD}/cov2005_poly_a3.dta", columns=["id_parent_2005", "forest_in", "forest_edge", "agri05", "ln_pop05"])
c = A[A.wave_num == 2].merge(X5, on="id_parent_2005", suffixes=("", "_05"))
print("2005 check against cov2005 (share equal):",
      {v: round(float((c[v] == c[v + "_05"]).mean()), 4) for v in ("forest_in", "forest_edge")},
      "agri", round(float((c.agri == c.agri05).mean()), 4),
      "ln_pop max abs diff", round(float((c.ln_pop - c.ln_pop05).abs().max()), 6))
A.drop(columns="pop").to_stata(f"{CD}/cov_tv_poly2005_a3.dta", write_index=False, version=118)
print("saved cov_tv_poly2005_a3.dta")
