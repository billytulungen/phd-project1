"""03_raw_mech_cov.py (2026-09-30)
(1) Variabel mekanisme PODES di tingkat desa mentah per gelombang, diagregasi ke satuan desa 2005 (crosswalk a3).
    Definisi disalin dari 2. paper 1/1. dofiles/mechanism/09_build_mech_fresh_p2005.py (siskam_build, n_linmas, agri_income,
    n_tki termasuk gate TKI 'tidak tahu' -> kosong), gis/09_build_mech_mobilization.py (signal_strong) dan
    clean_raw/clean_podes_0024.do (rd_asph, police):
      signal_strong : 2005 r911==1 | 2008 r910==1 | 2011 r1007b==2 | 2014 r1005b==2 | 2018-2024 r1005c in 1-2
      rd_asph       : 2005/2008 r901b1==1 | 2011-2024 r1001b1==1 (2024: 0 -> kosong)
      police        : 2005 r1207bk2==1 | 2008 r1207b_2==1 | 2011 r1309bk2==1 | 2014-2024 r1306a==1
    Gotong royong tidak dipakai (pertanyaan berbeda antargelombang). Agregasi satuan: biner = maks, hitungan = jumlah;
    kosong bila satu anggota saja kosong.
(2) Kovariat pra-perlakuan tetap menurut waktu per satuan (semua dari PODES 2005 atau poligon satuan):
      coastal (r304a==1), topo_slope (r304b==2, lereng/puncak), topo_valley (r304b==1, lembah; dataran = acuan; pesisir
      tidak ditanya -> 0), forest_in (r305==1), forest_edge (r305==2), agri05 (r402==1, pertanian sumber utama),
      ln_pop05 (ln laki-laki + perempuan), c_lat, c_lon (titik representatif poligon satuan), ln_area (km2, EPSG:6933).
      Satuan gabungan: coastal/forest/topo = maks, agri05 = maks, pop = jumlah.
Keluaran: 4. cleandata/mech_poly2005_a3.dta (id_parent_2005, wave_num, ...), 4. cleandata/cov2005_poly_a3.dta
"""
import glob
import numpy as np, pandas as pd, geopandas as gpd, warnings
warnings.filterwarnings("ignore")
R0 = "/Users/billytulungen/PhD Project/2. paper 1"
T = f"{R0}/3. temp/trace2005"
B = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/PODES"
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
     "n_tki": (["r406b1", "r406b2"], "sum")}),
 2008: dict(files=[f"{B}/PODES 2008/podes08.dta"], key="prop+kab+kec+desa", v={
     "signal_strong": (["r910"], eq(1)), "rd_asph": (["r901b1"], eq(1)), "police": (["r1207b_2"], eq(1)),
     "siskam_build": (["r1206a"], eq(1)), "n_linmas": (["r1208a"], cnt), "agri_income": (["r402"], eq(1)),
     "n_tki": (["r404b"], cnt)}),
 2011: dict(files=[f"{B}/PODES 2011/podes11.dta"], key="iddesa", v={
     "signal_strong": (["r1007b"], eq(2)), "rd_asph": (["r1001b1"], eq(1)), "police": (["r1309bk2"], eq(1)),
     "siskam_build": (["r1308a"], eq(1)), "n_linmas": (["r1310"], cnt), "agri_income": (["r403a"], eq(1)),
     "n_tki": (["r402a", "r402b"], "sum")}),
 2014: dict(files=[f"{B}/PODES 2014/podes14.dta"], key="r101+r102+r103+r104", v={
     "signal_strong": (["r1005b"], eq(2)), "rd_asph": (["r1001b1"], eq(1)), "police": (["r1306a"], eq(1)),
     "siskam_build": (["r1304a"], eq(1)), "n_linmas": (["r1305"], cnt), "agri_income": (["r404a"], eq(1)),
     "n_tki": (["r403b1", "r403b2"], "sum"), "tki_gate": (["r403a"], cnt)}),
 2018: dict(files=[f"{B}/PODES 2018/podes18.dta"], key="r101+r102+r103+r104", v={
     "signal_strong": (["r1005c"], isin([1, 2])), "rd_asph": (["r1001b1"], eq(1)), "police": (["r1306a"], eq(1)),
     "siskam_build": (["r1304a"], eq(1)), "n_linmas": (["r1305"], cnt), "agri_income": (["r403a"], eq(1)),
     "n_tki": (["r402b1", "r402b2"], "sum"), "tki_gate": (["r402a"], cnt)}),
 2021: dict(files=sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")), key="r101+r102+r103+r104", v={
     "signal_strong": (["r1005c"], isin([1, 2])), "rd_asph": (["r1001b1"], eq(1)), "police": (["r1306a"], eq(1)),
     "siskam_build": (["r1304a"], eq(1)), "n_linmas": (["r1305"], cnt), "agri_income": (["r403a"], eq(1)),
     "n_tki": (["r402b1", "r402b2"], "sum")}),
 2024: dict(files=sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")), key="r101+r102+r103+r104", v={
     "signal_strong": (["r1005c"], isin([1, 2])), "rd_asph": (["r1001b1"], isin([1], na0=True)), "police": (["r1306a"], eq(1)),
     "siskam_build": (["r1304a"], eq(1)), "n_linmas": (["r1305"], cnt), "agri_income": (["r403a"], eq(1)),
     "n_tki": (["r402b1", "r402b2"], "sum")}),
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
        r[nm] = m[cols].apply(num).sum(axis=1, min_count=len(cols)) if tf == "sum" else tf(m[cols[0]])
    r["n_tki"] = m[W[y]["v"]["n_tki"][0]].apply(num).fillna(0).sum(axis=1)   # = 09: kosong -> 0 (tanpa TKI)
    if "tki_gate" in r:
        r.loc[r.tki_gate == 3, "n_tki"] = np.nan; r = r.drop(columns="tki_gate")
    r = r.drop_duplicates("id")
    out.append(r)
    print(y, len(r), {c: round(float(np.nanmean(r[c])), 3) for c in r.columns if c not in ("wave", "id")}, flush=True)
R = pd.concat(out, ignore_index=True)
MV = [c for c in R.columns if c not in ("wave", "id")]
C = pd.read_csv(f"{T}/crosswalk_trace2005_a3.csv", dtype=str); C['k'] = C.id_raw.str.zfill(10)
P = pd.read_stata(f"{R0}/4. cleandata/panel_poly2005_a3.dta")
units = set(P.id_parent_2005)
C = C[C.unit_id2005.isin(units)]
m = C.merge(R.rename(columns={'id': 'k'}), on=['wave', 'k'], how='left', indicator=True)
print('anggota tanpa baris mekanisme:', (m._merge == 'left_only').sum())
g = m.groupby(['unit_id2005', 'wave'])
BIN = ["signal_strong", "rd_asph", "police", "siskam_build", "agri_income"]
A = g[BIN].max().join(g[["n_linmas", "n_tki"]].sum(min_count=1))
miss = m[MV].isna().groupby([m.unit_id2005, m.wave]).any()
A = A.mask(miss[A.columns]).reset_index()
A['wave_num'] = A.wave.map({w: i + 2 for i, w in enumerate(['2005', '2008', '2011', '2014', '2018', '2021', '2024'])})
A = A.rename(columns={'unit_id2005': 'id_parent_2005'}).drop(columns='wave')
assert len(A) == len(P)
print('rerata mekanisme per gelombang:'); print(A.groupby('wave_num')[BIN + ['n_linmas', 'n_tki']].mean().round(3).to_string())
print('kosong:', A[BIN + ['n_linmas', 'n_tki']].isna().sum().to_dict())
A.to_stata(f"{R0}/4. cleandata/mech_poly2005_a3.dta", write_index=False, version=118)
# ---- kovariat 2005
d5 = pd.read_stata(f"{B}/PODES 2005/podes05.dta", columns=['id', 'r304a', 'r304b', 'r305', 'r402', 'r401a', 'r401b'],
                   convert_categoricals=False)
d5['k'] = d5.id.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
d5 = d5.drop_duplicates('k', keep=False)   # kode 5302030010 ganda (2 desa) dibuang; satuannya di luar sampel
X = pd.DataFrame({'k': d5.k, 'coastal': (num(d5.r304a) == 1).astype(float),
                  'topo_slope': (num(d5.r304b) == 2).astype(float), 'topo_valley': (num(d5.r304b) == 1).astype(float),
                  'forest_in': (num(d5.r305) == 1).astype(float), 'forest_edge': (num(d5.r305) == 2).astype(float),
                  'agri05': (num(d5.r402) == 1).astype(float), 'pop05': num(d5.r401a) + num(d5.r401b)})
bad = (num(d5.r304a).isna() | num(d5.r305).isna() | num(d5.r402).isna()).values   # r304b kosong hanya utk pesisir (tak ditanya)
X.loc[bad, [x for x in X.columns if x != 'k']] = np.nan
print('desa 2005 dengan butir kovariat kosong:', int(bad.sum()))
c05 = C[C.wave == '2005'].merge(X, on='k', how='left', indicator=True)
print('desa 2005 anggota tanpa kovariat:', (c05._merge == 'left_only').sum())
gc = c05.groupby('unit_id2005')
CV = gc[['coastal', 'topo_slope', 'topo_valley', 'forest_in', 'forest_edge', 'agri05']].max().join(gc[['pop05']].sum(min_count=1))
CV['ln_pop05'] = np.log(CV.pop05.where(CV.pop05 > 0))
U = gpd.read_file(f"{T}/peta_satuan_a3.gpkg"); U = U[U.unit_id2005.isin(units)]
pt = U.representative_point()
geo = pd.DataFrame({'unit_id2005': U.unit_id2005.values, 'c_lat': pt.y.values, 'c_lon': pt.x.values,
                    'ln_area': np.log(U.to_crs(6933).area.values / 1e6)})
CV = CV.reset_index().merge(geo, on='unit_id2005', how='left').rename(columns={'unit_id2005': 'id_parent_2005'})
print('satuan', len(CV), '| kosong per kovariat:', CV.isna().sum().to_dict())
print(CV.describe().round(3).T[['mean', 'min', 'max']].to_string())
CV.drop(columns='pop05').to_stata(f"{R0}/4. cleandata/cov2005_poly_a3.dta", write_index=False, version=118)
print('tersimpan mech_poly2005_a3.dta, cov2005_poly_a3.dta')
