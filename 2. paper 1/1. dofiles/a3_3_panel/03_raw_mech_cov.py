"""03_raw_mech_cov.py (2026-09-30)
(1) PODES mechanism variables at the raw village level per wave, aggregated to 2005 village units (a3 crosswalk).
    Definitions copied from 2. paper 1/1. dofiles/mechanism/09_build_mech_fresh_p2005.py (siskam_build, n_linmas, agri_income,
    n_tki including the TKI gate 'do not know' -> missing), gis/09_build_mech_mobilization.py (signal_strong) and
    clean_raw/clean_podes_0024.do (rd_asph, police):
      signal_strong : 2005 r911==1 | 2008 r910==1 | 2011 r1007b==2 | 2014 r1005b==2 | 2018-2024 r1005c in 1-2
      rd_asph       : 2005/2008 r901b1==1 | 2011-2024 r1001b1==1 (2024: 0 -> missing)
      police        : 2005 r1207bk2==1 | 2008 r1207b_2==1 | 2011 r1309bk2==1 | 2014-2024 r1306a==1
    Added 2026-10-04 (items checked against the questionnaires of every wave):
      sec_patrol     : residents formed a security squad, past year. Ya = 3 in 2005-2021 (2005 b/c/d use 3/5/7 for Ya
                       in the data; the 2005 layout's -1/-2 is wrong), = 1 in 2024: 2005/08 r1206b, 2011 r1308b,
                       2014-21 r1304b, 2024 r1304b. Wording widens slightly in 2014 ("pembentukan/pengaturan regu").
      sec_linmas_add : residents added hansip/linmas members, past year (Ya = 5; 2024 = 1): r1206c / r1308c / r1304c.
                       Identical wording in all waves.
      market_perm    : permanent or semi-permanent market in the village: 2005 r1111a==1, 2008 r1104a==1,
                       2011 r1205a==1, 2014 r1204a+r1204b>0, 2018 r1206bk2+r1206ck2>0, 2021 r1207bk2+r1207ck2>0,
                       2024 r1209bk2+r1209ck2>0.
      n_shops        : number of shops/warung (toko/warung kelontong): 2005 r1116, 2008 r1109, 2011 r1208, 2014 r1207,
                       2018 r1206f1k2, 2021 r1207jk2, 2024 r1209jk2; 999 = "tidak tahu" -> missing.
      mit_equip      : disaster safety equipment in the village (rubber boats, tents, masks ...), no 2005 item:
                       2008 r515a2==3, 2011 r603a2==3, 2014/18 r602c==5, 2021 r604c==5, 2024 r604c==1.
      transfer_ext   : transfers from district, province and central government to the village in the year before
                       the survey (juta Rp, nominal), 2008/2011/2014 only, desa only (kelurahan missing): form code 4
                       (none) -> 0, otherwise the value; 2014 adds ADD (r1501b_0), reported separately that year.
    siskam_build: wording becomes "pembangunan/pemeliharaan" (built or maintained) from 2014.
    n_linmas: the field has 2 digits in 2005, 2008, 2018 and 2021 (99 = tidak tahu -> missing there only) and is
      top-coded at 98 in every wave; blank 2008 entries (9% of villages, against 2-4% zeros, while later waves have
      17-22% zeros) are read as no members.
    West Sumatra nagari 2011 (not in podes11.dta): mechanisms from the nagari file (agri R401A, road R901B1, signal
    R904B, market R1005A, security efforts R1106A-C, police R1107BK2, transfers R1201B1-B3 K2/K3) and the jorong file
    summed or maxed to the nagari (TKI R302A+B, shops R1003, linmas R1104, safety equipment R503A2), following the
    "Nagari --> New Nagari" sheet of Layout Podes 2011 Desa.xlsx.
    Gotong royong is not used (question differs across waves; 2018+ "musibah" item is not about disasters).
    Unit aggregation: binary = max, count = sum; missing if any one member is missing.
(2) Time-invariant pre-treatment covariates per unit (all from PODES 2005 or the unit polygon):
      coastal (r304a==1), topo_slope (r304b==2, slope/hilltop), topo_valley (r304b==1, valley; plain = reference; coastal
      villages not asked -> 0), forest_in (r305==1), forest_edge (r305==2), agri05 (r402==1, agriculture main source),
      ln_pop05 (ln of male + female), c_lat, c_lon (representative point of the unit polygon), ln_area (km2, EPSG:6933).
      Merged units: coastal/forest/topo = max, agri05 = max, pop = sum.
Output: 4. cleandata/mech_poly2005_a3.dta (id_parent_2005, wave_num, ...), 4. cleandata/cov2005_poly_a3.dta
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import glob
import numpy as np, pandas as pd, geopandas as gpd, warnings
warnings.filterwarnings("ignore")
R0 = "/Users/billytulungen/PhD Project/2. paper 1"
T = f"{R0}/3. temp/trace2005"
CD = f"{R0}/4. cleandata"
B = "/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES"
def num(s): return pd.to_numeric(s, errors="coerce")
def eq(v): return lambda s: np.where(num(s).isna(), np.nan, (num(s) == v).astype(float))
def isin(vs, na0=False):
    def f(s):
        x = num(s)
        if na0: x = x.mask(x == 0)
        return np.where(x.isna(), np.nan, x.isin(vs).astype(float))
    return f
def cnt(s): return num(s)
W = {
 2005: dict(files=[f"{B}/PODES 2005/podes05.dta"], key="id", v={
     "signal_strong": (["r911"], eq(1)), "rd_asph": (["r901b1"], eq(1)), "police": (["r1207bk2"], eq(1)),
     "siskam_build": (["r1206a"], eq(1)), "n_linmas": (["r1208"], cnt), "agri_income": (["r402"], eq(1)),
     "n_tki": (["r406b1", "r406b2"], "sum"),
     "sec_patrol": (["r1206b"], eq(3)), "sec_linmas_add": (["r1206c"], eq(5)), "market_perm": (["r1111a"], eq(1)), "n_shops": (["r1116"], cnt)}),
 2008: dict(files=[f"{B}/PODES 2008/podes08.dta"], key="prop+kab+kec+desa", v={
     "signal_strong": (["r910"], eq(1)), "rd_asph": (["r901b1"], eq(1)), "police": (["r1207b_2"], eq(1)),
     "siskam_build": (["r1206a"], eq(1)), "n_linmas": (["r1208a"], cnt), "agri_income": (["r402"], eq(1)),
     "n_tki": (["r404b"], cnt),
     "sec_patrol": (["r1206b"], eq(3)), "sec_linmas_add": (["r1206c"], eq(5)), "market_perm": (["r1104a"], eq(1)), "n_shops": (["r1109"], cnt), "mit_equip": (["r515a2"], eq(3)), "tr_form": (["r13012a_", "r13012b_", "r13012c_"], "keep"), "tr_val": (["r13012a0", "r13012b0", "r13012c0"], "keep")}),
 2011: dict(files=[f"{B}/PODES 2011/podes11.dta"], key="iddesa", v={
     "signal_strong": (["r1007b"], eq(2)), "rd_asph": (["r1001b1"], eq(1)), "police": (["r1309bk2"], eq(1)),
     "siskam_build": (["r1308a"], eq(1)), "n_linmas": (["r1310"], cnt), "agri_income": (["r403a"], eq(1)),
     "n_tki": (["r402a", "r402b"], "sum"),
     "sec_patrol": (["r1308b"], eq(3)), "sec_linmas_add": (["r1308c"], eq(5)), "market_perm": (["r1205a"], eq(1)), "n_shops": (["r1208"], cnt), "mit_equip": (["r603a2"], eq(3)), "tr_form": (["r1401b1k", "r1401b2k", "r1401b3k"], "keep"), "tr_val": (["r1401b10", "r1401b20", "r1401b30"], "keep")}),
 2014: dict(files=[f"{B}/PODES 2014/podes14.dta"], key="r101+r102+r103+r104", v={
     "signal_strong": (["r1005b"], eq(2)), "rd_asph": (["r1001b1"], eq(1)), "police": (["r1306a"], eq(1)),
     "siskam_build": (["r1304a"], eq(1)), "n_linmas": (["r1305"], cnt), "agri_income": (["r404a"], eq(1)),
     "n_tki": (["r403b1", "r403b2"], "sum"), "tki_gate": (["r403a"], cnt),
     "sec_patrol": (["r1304b"], eq(3)), "sec_linmas_add": (["r1304c"], eq(5)), "market_perm": (["r1204a", "r1204b"], "pos"), "n_shops": (["r1207"], cnt), "mit_equip": (["r602c"], eq(5)), "tr_form": (["r1501b_k", "r1501c1_", "r1501c2_", "r1501c3_"], "keep"), "tr_val": (["r1501b_0", "r1501c10", "r1501c20", "r1501c30"], "keep")}),
 2018: dict(files=[f"{B}/PODES 2018/podes18.dta"], key="r101+r102+r103+r104", v={
     "signal_strong": (["r1005c"], isin([1, 2])), "rd_asph": (["r1001b1"], eq(1)), "police": (["r1306a"], eq(1)),
     "siskam_build": (["r1304a"], eq(1)), "n_linmas": (["r1305"], cnt), "agri_income": (["r403a"], eq(1)),
     "n_tki": (["r402b1", "r402b2"], "sum"), "tki_gate": (["r402a"], cnt),
     "sec_patrol": (["r1304b"], eq(3)), "sec_linmas_add": (["r1304c"], eq(5)), "market_perm": (["r1206bk2", "r1206ck2"], "pos"), "n_shops": (["r1206f1k2"], cnt), "mit_equip": (["r602c"], eq(5))}),
 2021: dict(files=sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")), key="r101+r102+r103+r104", v={
     "signal_strong": (["r1005c"], isin([1, 2])), "rd_asph": (["r1001b1"], eq(1)), "police": (["r1306a"], eq(1)),
     "siskam_build": (["r1304a"], eq(1)), "n_linmas": (["r1305"], cnt), "agri_income": (["r403a"], eq(1)),
     "n_tki": (["r402b1", "r402b2"], "sum"), "tki_gate": (["r402a"], cnt),
     "sec_patrol": (["r1304b"], eq(3)), "sec_linmas_add": (["r1304c"], eq(5)), "market_perm": (["r1207bk2", "r1207ck2"], "pos"), "n_shops": (["r1207jk2"], cnt), "mit_equip": (["r604c"], eq(5))}),
 2024: dict(files=sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")), key="r101+r102+r103+r104", v={
     "signal_strong": (["r1005c"], isin([1, 2])), "rd_asph": (["r1001b1"], isin([1], na0=True)), "police": (["r1306a"], eq(1)),
     "siskam_build": (["r1304a"], eq(1)), "n_linmas": (["r1305"], cnt), "agri_income": (["r403a"], eq(1)),
     "n_tki": (["r402b1", "r402b2"], "sum"),
     "sec_patrol": (["r1304b"], eq(1)), "sec_linmas_add": (["r1304c"], eq(1)), "market_perm": (["r1209bk2", "r1209ck2"], "pos"), "n_shops": (["r1209jk2"], cnt), "mit_equip": (["r604c"], eq(1))}),
}
def cols_of(p):
    with pd.io.stata.StataReader(p) as r: return {c.lower(): c for c in r.variable_labels().keys()}
def key(df, spec):
    if "+" in spec:
        k = ""
        for p, z in zip(spec.split("+"), [2, 2, 3, 3]):
            k = k + df[p].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(z)
        return k
    return df[spec].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
out = []
for y, w in W.items():
    need = sorted({c for cols, _ in w["v"].values() for c in cols}); kc = w["key"].split("+")
    dfs = []
    for f in w["files"]:
        h = cols_of(f); tv = [h[c] for c in need if c in h]; tk = [h[c] for c in kc if c in h]
        if not tv or len(tk) < len(kc): continue
        d = pd.read_stata(f, columns=tk + tv, convert_categoricals=False); d.columns = [c.lower() for c in d.columns]
        d["id"] = key(d, w["key"]); dfs.append(d.drop(columns=[c for c in kc if c != "id"]))
    m = dfs[0]
    for d in dfs[1:]:
        m = m.merge(d, on="id", how="outer", suffixes=("", "_dup")); m = m[[c for c in m.columns if not c.endswith("_dup")]]
    r = pd.DataFrame({"wave": str(y), "id": m["id"]})
    for nm, (cols, tf) in w["v"].items():
        miss = [c for c in cols if c not in m]
        assert not miss, (y, nm, miss)
        if tf == "keep":
            for c in cols: r[c] = num(m[c])
        elif tf == "pos":
            x = m[cols].apply(num)
            r[nm] = np.where(x.isna().all(axis=1), np.nan, (x.fillna(0).sum(axis=1) > 0).astype(float))
        else:
            r[nm] = m[cols].apply(num).sum(axis=1, min_count=len(cols)) if tf == "sum" else tf(m[cols[0]])
    r["n_tki"] = m[W[y]["v"]["n_tki"][0]].apply(num).fillna(0).sum(axis=1)   # = 09: missing -> 0 (no TKI)
    # Special codes, from the PODES 2011 enumerator manual (Pedoman Pencacah Podes 2011, ch. 4.1 rule g; the only
    # wave that documents them): an all-9s entry is "tidak tahu", 9...8 means the value exceeds the boxes.
    # "Tidak tahu" -> missing: 99 in the 2-box linmas count, 999 in the 3-box TKI counts (no 4-box 9999 occurs).
    # 98 / 998 are kept as censored values (">= 98", ">= 998"). The 2024 spike at 97 in linmas is undocumented and kept.
    r.loc[m[W[y]["v"]["n_tki"][0]].apply(num).eq(999).any(axis=1).values, "n_tki"] = np.nan
    if y in (2005, 2008, 2018, 2021):              # 2-digit field: 99 = tidak tahu
        r.loc[r.n_linmas.eq(99), "n_linmas"] = np.nan
    if y == 2008:                                  # blank = no members (see docstring)
        r["n_linmas"] = r.n_linmas.fillna(0)
    r["n_linmas"] = r.n_linmas.clip(upper=98)      # common top-code
    r.loc[r.n_shops.eq(999), "n_shops"] = np.nan
    if "tr_form" in W[y]["v"]:
        F = r[W[y]["v"]["tr_form"][0]]; V = r[W[y]["v"]["tr_val"][0]]
        V = V.where(~V.isin([9999, 99999]))       # all-9s = tidak tahu
        part = np.where(F.values == 4, 0.0, np.where(np.isin(F.values, [1, 2, 3]), V.values, np.nan))
        r["transfer_ext"] = pd.DataFrame(part).sum(axis=1, min_count=part.shape[1]).values
        r = r.drop(columns=W[y]["v"]["tr_form"][0] + W[y]["v"]["tr_val"][0])
    else:
        r["transfer_ext"] = np.nan
    for c in ("mit_equip",):
        if c not in r: r[c] = np.nan
    if "tki_gate" in r:
        r.loc[r.tki_gate == 3, "n_tki"] = np.nan; r = r.drop(columns="tki_gate")
    r = r.drop_duplicates("id")
    out.append(r)
    print(y, len(r), {c: round(float(np.nanmean(r[c])), 3) for c in r.columns if c not in ("wave", "id")}, flush=True)
# ---- West Sumatra nagari 2011 (nagari and jorong files; item map in the docstring)
import dbfread
NB = f"{B}/PODES 2011"
def dbf(f): return pd.DataFrame(iter(dbfread.DBF(f, char_decode_errors="ignore")))
def kid(d): return (d.KODE_PROV.astype(str).str.zfill(2) + d.KODE_KAB.astype(str).str.zfill(2)
                    + d.KODE_KEC.astype(str).str.zfill(3) + d.KODE_DESA.astype(str).str.zfill(3))
n1 = dbf(f"{NB}/PODES 2011 Nagari/DATA/podes_nagari_2011_d1.dbf"); n2 = dbf(f"{NB}/PODES 2011 Nagari/DATA/podes_nagari_2011_d2.dbf")
j1 = dbf(f"{NB}/PODES 2011 Jorong/DATA/podes_jorong_2011_d1.dbf"); j2 = dbf(f"{NB}/PODES 2011 Jorong/DATA/podes_jorong_2011_d2.dbf")
for d in (n1, n2, j1, j2): d["id"] = kid(d)
nm_ = n1[["id", "R401A", "R901B1", "R904B"]].merge(n2[["id", "R1005A", "R1106A", "R1106B", "R1106C", "R1107BK2"]
                                                     + [f"R1201B{i}K{k}" for i in (1, 2, 3) for k in (2, 3)]], on="id")
for d in (j1, j2): d["jid"] = d["id"] + d.KODE_JORON.astype(str).str.zfill(3)
assert j1.jid.is_unique and j2.jid.is_unique
jo = j1[["jid", "id", "R302A", "R302B", "R1003", "R503A2"]].merge(j2[["jid", "R1104"]], on="jid", how="outer", validate="1:1")
assert jo.id.notna().all()
jo = jo.assign(tki=jo[["R302A", "R302B"]].apply(num).sum(axis=1, min_count=2), shops=num(jo.R1003), linmas=num(jo.R1104),
               equip=eq(3)(jo.R503A2))
ja = jo.groupby("id").agg(n_tki=("tki", lambda x: x.sum(min_count=len(x))), n_shops=("shops", lambda x: x.sum(min_count=len(x))),
                          n_linmas=("linmas", lambda x: x.sum(min_count=len(x))), mit_equip=("equip", "max"))
nr = pd.DataFrame({"wave": "2011", "id": nm_.id, "signal_strong": eq(2)(nm_.R904B), "rd_asph": eq(1)(nm_.R901B1),
                   "police": eq(1)(nm_.R1107BK2), "siskam_build": eq(1)(nm_.R1106A), "agri_income": eq(1)(nm_.R401A),
                   "sec_patrol": eq(3)(nm_.R1106B), "sec_linmas_add": eq(5)(nm_.R1106C), "market_perm": eq(1)(nm_.R1005A)})
F = nm_[[f"R1201B{i}K2" for i in (1, 2, 3)]].apply(num).values; V = nm_[[f"R1201B{i}K3" for i in (1, 2, 3)]].apply(num)
V = V.where(~V.isin([9999, 99999])).values
part = np.where(F == 4, 0.0, np.where(np.isin(F, [1, 2, 3]), V, np.nan))
nr["transfer_ext"] = pd.DataFrame(part).sum(axis=1, min_count=3).values
nr = nr.merge(ja, left_on="id", right_index=True, how="left")
nr["n_linmas"] = nr.n_linmas.clip(upper=98)
print('nagari 2011', len(nr), 'with jorong rows', int(nr.n_tki.notna().sum()),
      {c: round(float(np.nanmean(nr[c])), 3) for c in nr.columns if c not in ("wave", "id")}, flush=True)
out.append(nr)
R = pd.concat(out, ignore_index=True)
assert not R.duplicated(["wave", "id"]).any(), "nagari ids overlap podes11 ids"
MV = [c for c in R.columns if c not in ("wave", "id")]
C = pd.read_csv(f"{CD}/crosswalk_trace2005_a3.csv", dtype=str); C['k'] = C.id_raw.str.zfill(10)
P = pd.read_stata(f"{R0}/4. cleandata/panel_poly2005_a3.dta")
units = set(P.id_parent_2005)
C = C[C.unit_id2005.isin(units)]
m = C.merge(R.rename(columns={'id': 'k'}), on=['wave', 'k'], how='left', indicator=True)
print('members without a mechanism row:', (m._merge == 'left_only').sum())
g = m.groupby(['unit_id2005', 'wave'])
BIN = ["signal_strong", "rd_asph", "police", "siskam_build", "agri_income", "sec_patrol", "sec_linmas_add", "market_perm",
       "mit_equip"]
CNT = ["n_linmas", "n_tki", "n_shops", "transfer_ext"]
A = g[BIN].max().join(g[CNT].sum(min_count=1))
miss = m[MV].isna().groupby([m.unit_id2005, m.wave]).any()
A = A.mask(miss[A.columns]).reset_index()
A['wave_num'] = A.wave.map({w: i + 2 for i, w in enumerate(['2005', '2008', '2011', '2014', '2018', '2021', '2024'])})
A = A.rename(columns={'unit_id2005': 'id_parent_2005'}).drop(columns='wave')
assert len(A) == len(P)
print('mechanism means per wave:'); print(A.groupby('wave_num')[BIN + CNT].mean().round(3).to_string())
print('missing:', A[BIN + CNT].isna().sum().to_dict())
A.to_stata(f"{R0}/4. cleandata/mech_poly2005_a3.dta", write_index=False, version=118)
# ---- 2005 covariates
d5 = pd.read_stata(f"{B}/PODES 2005/podes05.dta", columns=['id', 'r304a', 'r304b', 'r305', 'r402', 'r401a', 'r401b'],
                   convert_categoricals=False)
d5['k'] = d5.id.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
d5 = d5.drop_duplicates('k', keep=False)   # duplicated code 5302030010 (2 villages) dropped; its unit is outside the sample
X = pd.DataFrame({'k': d5.k, 'coastal': (num(d5.r304a) == 1).astype(float),
                  'topo_slope': (num(d5.r304b) == 2).astype(float), 'topo_valley': (num(d5.r304b) == 1).astype(float),
                  'forest_in': (num(d5.r305) == 1).astype(float), 'forest_edge': (num(d5.r305) == 2).astype(float),
                  'agri05': (num(d5.r402) == 1).astype(float), 'pop05': num(d5.r401a) + num(d5.r401b)})
bad = (num(d5.r304a).isna() | num(d5.r305).isna() | num(d5.r402).isna()).values   # r304b missing only for coastal villages (not asked)
X.loc[bad, [x for x in X.columns if x != 'k']] = np.nan
print('2005 villages with a missing covariate item:', int(bad.sum()))
c05 = C[C.wave == '2005'].merge(X, on='k', how='left', indicator=True)
print('2005 member villages without covariates:', (c05._merge == 'left_only').sum())
gc = c05.groupby('unit_id2005')
CV = gc[['coastal', 'topo_slope', 'topo_valley', 'forest_in', 'forest_edge', 'agri05']].max().join(gc[['pop05']].sum(min_count=1))
CV['ln_pop05'] = np.log(CV.pop05.where(CV.pop05 > 0))
U = gpd.read_file(f"{CD}/peta_satuan_a3.gpkg"); U = U[U.unit_id2005.isin(units)]
pt = U.representative_point()
geo = pd.DataFrame({'unit_id2005': U.unit_id2005.values, 'c_lat': pt.y.values, 'c_lon': pt.x.values,
                    'ln_area': np.log(U.to_crs(6933).area.values / 1e6)})
CV = CV.reset_index().merge(geo, on='unit_id2005', how='left').rename(columns={'unit_id2005': 'id_parent_2005'})
print('units', len(CV), '| missing per covariate:', CV.isna().sum().to_dict())
print(CV.describe().round(3).T[['mean', 'min', 'max']].to_string())
CV.drop(columns='pop05').to_stata(f"{R0}/4. cleandata/cov2005_poly_a3.dta", write_index=False, version=118)
print('saved mech_poly2005_a3.dta, cov2005_poly_a3.dta')
