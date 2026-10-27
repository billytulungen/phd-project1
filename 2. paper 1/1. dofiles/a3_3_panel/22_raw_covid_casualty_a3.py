"""22_raw_covid_casualty_a3.py  (2026-10-07)
Two sets of PODES items at the raw village level, aggregated to 2005 village units (a3 crosswalk), for
76_poly_a3_covid_casualty.do.

(1) Casualties of mass fights, 2014-2024 (Kuesioner/Layout PODES 2014-2024, R1301 col. 3 and 4): for each fight
    type b1-b7 (1 between groups of residents, 2 between villages, 3 with security forces, 4 with government officers,
    5 students, 6 between ethnic groups, 7 other), K3 = any person killed (1 = yes, 2 = no), K4 = any person injured.
    Raw names: 2014 r1301b{t}0 (K3) and r1301b{t}1 (K4) (truncated names; r1301b{t}_ is the count, r1301b{t}2 the
    cause bitmask, as in 17_fight_cause_a3.py); 2018-2024 r1301b{t}k3, r1301b{t}k4. A blank entry means no fight of
    that type and is coded 0.
      cas_dead_comm / cas_inj_comm / cas_any_comm : killed / injured / either, in communal fights (types 1, 2, 6)
      cas_any_all                               : killed or injured in any mass fight (types 1-7)
    West Sumatra nagari 2014+ are ordinary desa records, so no special file is needed.
(2) COVID-19 outbreak in the village (PODES 2021 R709H, reference year 2020 to the enumeration; PODES 2024 R711H):
      covid_klb : village reports a COVID-19 outbreak (KLB) (col. 2: 1 = yes, 2 = no)
      covid_cases, covid_deaths : number of patients and of deaths (col. 3, 4); blank -> 0 when covid_klb = no
Unit aggregation: binary = max over member villages, counts = sum; missing if any member record is missing.
Input : 00. input/PODES (raw), 4. cleandata/crosswalk_trace2005_a3.csv, panel_poly2005_a3.dta
Output: 4. cleandata/covid_casualty_poly2005_a3.dta (id_parent_2005, wave_num, cas_*, covid_*)
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import glob
import numpy as np, pandas as pd

R0 = "/Users/billytulungen/PhD Project/2. paper 1"
CD = f"{R0}/4. cleandata"
B = f"{R0}/00. input/PODES"
TYPES = range(1, 8)
COMM = (1, 2, 6)
def num(s): return pd.to_numeric(s, errors="coerce")

W = {
    2014: ([f"{B}/PODES 2014/podes14.dta"], {t: (f"r1301b{t}0", f"r1301b{t}1") for t in TYPES}, None),
    2018: ([f"{B}/PODES 2018/podes18.dta"], {t: (f"r1301b{t}k3", f"r1301b{t}k4") for t in TYPES}, None),
    2021: (sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")),
           {t: (f"r1301b{t}k3", f"r1301b{t}k4") for t in TYPES}, ("r709hk2", "r709hk3", "r709hk4")),
    2024: (sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")),
           {t: (f"r1301b{t}k3", f"r1301b{t}k4") for t in TYPES}, ("r711hk2", "r711hk3", "r711hk4")),
}
KEY = ["r101", "r102", "r103", "r104"]


def cols_of(p):
    with pd.io.stata.StataReader(p) as r: return {c.lower(): c for c in r.variable_labels().keys()}


def key(df):   # identical to 03_raw_mech_cov.py for the r101+r102+r103+r104 key
    k = ""
    for p, z in zip(KEY, [2, 2, 3, 3]):
        k = k + df[p].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(z)
    return k


out = []
for y, (files, cas, cov) in W.items():
    need = [c for pair in cas.values() for c in pair] + (list(cov) if cov else [])
    dfs = []
    for f in files:
        h = cols_of(f); tv = [h[c] for c in need if c in h]; tk = [h[c] for c in KEY if c in h]
        if not tv or len(tk) < 4: continue
        d = pd.read_stata(f, columns=tk + tv, convert_categoricals=False); d.columns = [c.lower() for c in d.columns]
        d["id"] = key(d); dfs.append(d.drop(columns=KEY))
    m = dfs[0]
    for d in dfs[1:]:
        m = m.merge(d, on="id", how="outer", suffixes=("", "_dup")); m = m[[c for c in m.columns if not c.endswith("_dup")]]
    miss = [c for c in need if c not in m]
    assert not miss, (y, miss)
    r = pd.DataFrame({"wave": str(y), "id": m["id"]})
    dead = {t: (num(m[cas[t][0]]) == 1).astype(float) for t in TYPES}   # blank (no fight) or 2 -> 0
    inj = {t: (num(m[cas[t][1]]) == 1).astype(float) for t in TYPES}
    r["cas_dead_comm"] = np.maximum.reduce([dead[t] for t in COMM])
    r["cas_inj_comm"] = np.maximum.reduce([inj[t] for t in COMM])
    r["cas_any_comm"] = np.maximum(r.cas_dead_comm, r.cas_inj_comm)
    r["cas_any_all"] = np.maximum.reduce([np.maximum(dead[t], inj[t]) for t in TYPES])
    if cov:
        k2, k3, k4 = (num(m[c]) for c in cov)
        r["covid_klb"] = np.where(k2.isna(), np.nan, (k2 == 1).astype(float))
        r["covid_cases"] = np.where(k2 == 2, 0, k3.fillna(0))
        r["covid_deaths"] = np.where(k2 == 2, 0, k4.fillna(0))
        r.loc[k2.isna(), ["covid_cases", "covid_deaths"]] = np.nan
    r = r.drop_duplicates("id")
    print(y, len(r), {c: round(float(np.nanmean(r[c])), 4) for c in r.columns if c not in ("wave", "id")}, flush=True)
    out.append(r)

R = pd.concat(out, ignore_index=True)
C = pd.read_csv(f"{CD}/crosswalk_trace2005_a3.csv", dtype=str); C["k"] = C.id_raw.str.zfill(10)
P = pd.read_stata(f"{CD}/panel_poly2005_a3.dta", columns=["id_parent_2005", "wave_num"])
C = C[C.unit_id2005.isin(set(P.id_parent_2005)) & C.wave.isin(["2014", "2018", "2021", "2024"])]
m = C.merge(R.rename(columns={"id": "k"}), on=["wave", "k"], how="left", indicator=True)
print("members without a row:", (m._merge == "left_only").groupby(m.wave).sum().to_dict())
V = [c for c in R.columns if c not in ("wave", "id")]
g = m.groupby(["unit_id2005", "wave"])
BIN = [c for c in V if c.startswith("cas_") or c == "covid_klb"]
CNT = [c for c in V if c in ("covid_cases", "covid_deaths")]
A = g[BIN].max().join(g[CNT].sum(min_count=1))
A = A.mask(m[V].isna().groupby([m.unit_id2005, m.wave]).any()[A.columns]).reset_index()
A["wave_num"] = A.wave.map({"2014": 5, "2018": 6, "2021": 7, "2024": 8})
A = A.rename(columns={"unit_id2005": "id_parent_2005"}).drop(columns="wave")
print("means per wave:"); print(A.groupby("wave_num")[BIN + CNT].mean().round(4).to_string())
print("missing per wave:"); print(A.groupby("wave_num")[BIN].apply(lambda d: d.isna().sum()).to_string())
A.to_stata(f"{CD}/covid_casualty_poly2005_a3.dta", write_index=False, version=118)
print("saved covid_casualty_poly2005_a3.dta", len(A))
