"""34_orphan_parents.py (2026-09-30)
Aturan penulis: satuan desa 2005 harus lengkap di setiap gelombang. Bila satu saja desa anak/pemekaran tidak tertelusur
(desa 'yatim' = desa mentah gelombang w yang tidak ada di crosswalk_trace2005_a3), satuan induknya dibuang.
Induk yatim tidak diketahui dari histori BPS (kalau diketahui, desa itu sudah masuk sebagai 'anak'), jadi ditentukan
secara spasial dan konservatif:
  1. Lokasi yatim: 2014 = peta BPS 2014 (poly2014_match); 2011 = peta BPS 2011 (KODE2010); 2008/2018/2021/2024 = kode sama
     dengan yatim 2011/2014 yang sudah berlokasi; sisanya peta RBI BIG 2023 lewat nama desa dalam nama kab+kec.
  2. Kandidat induk = semua satuan yang poligonnya bersinggungan/tumpang tindih dengan poligon yatim (buffer ~50 m) dan
     punya anggota di kecamatan yang sama (7 digit kode) pada gelombang itu; bila kosong, syarat kabupaten; bila masih
     kosong, semua satuan yang bersinggungan.
  3. Yatim yang tak berlokasi: semua satuan yang punya anggota di kecamatan yang sama pada gelombang itu.
Revisi 2: peta BPS 2011 dibuang (atribut .dbf teracak terhadap geometri; provinsi cocok 2,2%). Yatim di luar satuan
yang bersinggungan (50 m) dengan satuan berangggota di kecamatan sama pada gelombang itu -> satuan itu ditandai (singgung_kec).
Satuan berpoligon peta 2011 atau salah provinsi juga ditandai.
Revisi: kandidat induk = satuan yang wilayah acuannya (poligon satuan 2014, peta 2011 anggota 2011, RBI 2023 anggota 2024) tumpang tindih
>=20% luas yatim atau >=10% luas satuan. Singgungan saja tidak cukup (versi pertama memakai singgungan: 29% satuan terbuang,
kebanyakan tetangga yang tidak bersalah). Yatim tak berlokasi: semua satuan berangggota di kecamatan yang sama.
Keluaran: 3. temp/trace2005/yatim_lokasi_a3.parquet, satuan_tidak_lengkap_a3.csv (unit_id2005, n_yatim, cara)
"""
import re, difflib, pandas as pd, geopandas as gpd, warnings
warnings.filterwarnings("ignore")
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
M = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/Map Indonesia (village)"
RBI = "/Volumes/BILLY/PhD-Archive/0. dataset/gis/batas wilayah/batas desa/batas_desa.gpkg"
PFX = r'\b(PERSIAPAN|DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMPONG|GAMPONG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|TIUH|KUTA|UPT|UPTD|SP|KABUPATEN|KAB|KOTA|KECAMATAN|KEC|DISTRIK)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); t = re.sub(PFX, ' ', s).split(); return ''.join(t if t else s.split())
def cid(x):
    try: return str(int(float(x))).zfill(10)
    except Exception: return ''
N = pd.read_parquet(f"{T}/names_raw.parquet")
C = pd.read_csv(f"{T}/crosswalk_trace2005_a3.csv", dtype=str)
o = N.merge(C[['wave', 'id_raw']].rename(columns={'id_raw': 'id'}), on=['wave', 'id'], how='left', indicator=True)
Y = o[o._merge == 'left_only'].drop(columns='_merge').reset_index(drop=True)
print('yatim per gelombang', Y.wave.value_counts().sort_index().to_dict(), flush=True)
U = gpd.read_file(f"{T}/peta_satuan_a3.gpkg")[['unit_id2005', 'geometry']]
crs = U.crs
# ---- geometri yatim
g14 = gpd.read_file(f"{M}/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp").to_crs(crs)
g14['pid'] = g14.index.astype(str); g14['code'] = g14.ID2013.map(cid)
pm = pd.read_parquet(f"{T}/poly2014_match.parquet")
code_of = dict(zip(g14.pid, g14.code)); geo14 = g14.dissolve('code').geometry
geo = {}
for q in pm.itertuples():
    c = code_of.get(q.pid)
    if c in geo14.index: geo.setdefault(('2014', q.id2014), geo14[c])
g11 = gpd.read_file(f"{M}/Admin_Desa_Indonesia_BPS_2011/Admin_Desa_Indonesia_BPS_2011.shp").to_crs(crs)
g11['code'] = g11.KODE2010.map(cid); geo11 = g11[g11.code != ''].dissolve('code').geometry
src = {}
for r in Y.itertuples():
    k = (r.wave, r.id)
    if r.wave == '2014' and k in geo: src[k] = 'peta2014'
for r in Y.itertuples():      # kode sama dengan yatim berlokasi di 2011/2014
    k = (r.wave, r.id)
    if k in src: continue
    for w in ['2014']:
        if (w, r.id) in src:
            nm0 = N[(N.wave == w) & (N.id == r.id)].n
            if len(nm0) and difflib.SequenceMatcher(None, nm0.iloc[0], r.n).ratio() >= 0.75:
                geo[k] = geo[(w, r.id)]; src[k] = f'kode{w}'; break
print('berlokasi sebelum RBI:', len(src), flush=True)
# RBI 2023: nama desa di dalam kab+kec (nama kec/kab dari names_raw nk; kab dari desa lain di wave)
R = gpd.read_file(RBI, columns=['NAMOBJ', 'WADMKC', 'WADMKK']).to_crs(crs)
R['n'] = R.NAMOBJ.map(n2); R['nk'] = R.WADMKC.map(n2)
rb = R.groupby(['nk', 'n']).geometry.apply(lambda s: s.union_all() if len(s) == 1 else None)
rb = rb.dropna()   # hanya pasangan (kec, desa) unik
for r in Y.itertuples():
    k = (r.wave, r.id)
    if k in src or r.wave not in ('2018', '2021', '2024', '2008', '2011', '2014'): continue
    if (r.nk, r.n) in rb.index: geo[k] = rb[(r.nk, r.n)]; src[k] = 'rbi2023'
# yatim yang masih belum berlokasi: pakai lokasi yatim berkode sama di gelombang lain (nama mirip)
nmk = dict(zip(zip(N.wave, N.id), N.n))
byid = {}
for (w, i) in list(src): byid.setdefault(i, []).append(w)
for r in Y.itertuples():
    k = (r.wave, r.id)
    if k in src: continue
    for w in sorted(byid.get(r.id, []), key=lambda w: abs(int(w) - int(r.wave))):
        if difflib.SequenceMatcher(None, nmk.get((w, r.id), ''), r.n).ratio() >= 0.75:
            geo[k] = geo[(w, r.id)]; src[k] = f'kode{w}'; break
# validasi lokasi yatim: titik representatif harus jatuh di provinsi (RBI, kode Kemendagri 2 digit = BPS) yang sesuai kode
# yatim. Peta BPS 2011 terbukti punya atribut-geometri tertukar (mis. NGEMPLAK Klaten berpoligon di Mamasa).
def grp(p):
    p = str(p)[:2]; return {'65': '64', '76': '73', '91': '9x', '92': '9x', '94': '9x', '95': '9x', '96': '9x', '97': '9x'}.get(p, p)
RP = gpd.read_file(RBI, columns=['KDPPUM']).to_crs(crs)
kk = list(src)
pt = gpd.GeoDataFrame({'k': range(len(kk))}, geometry=gpd.GeoSeries([geo[k] for k in kk], crs=crs).representative_point().values, crs=crs)
jp = gpd.sjoin(pt, RP, predicate='within'); jp = jp[~jp.index.duplicated()]
provok = {kk[i]: grp(kk[i][1]) == grp(p) for i, p in zip(jp.k, jp.KDPPUM)}
bad = [k for k in kk if not provok.get(k, False)]
print('lokasi yatim ditolak (provinsi tidak cocok / di luar RBI):', len(bad), pd.Series([src[k] for k in bad]).value_counts().to_dict(), flush=True)
for k in bad: src.pop(k)
Y['cara_lokasi'] = [src.get((r.wave, r.id), 'tak_berlokasi') for r in Y.itertuples()]
print(Y.groupby('wave').cara_lokasi.value_counts().unstack(fill_value=0), flush=True)
# ---- wilayah satuan per peta acuan: poligon satuan (geografi 2014), poligon peta 2011 anggota 2011, poligon RBI 2023 anggota 2024
c11 = C[C.wave == '2011']; c24 = C[C.wave == '2024'].merge(N[N.wave == '2024'][['id', 'n', 'nk']], left_on='id_raw', right_on='id')
A11 = gpd.GeoDataFrame({'unit_id2005': []}, geometry=[], crs=crs)   # peta 2011 tidak dipakai (atribut teracak)
k24 = [(a, b) in rb.index for a, b in zip(c24.nk, c24.n)]
A24 = gpd.GeoDataFrame(c24[k24].assign(geometry=[rb[(a, b)] for a, b in zip(c24[k24].nk, c24[k24].n)])[['unit_id2005', 'geometry']], crs=crs)
# validasi: poligon acuan anggota (2011/RBI) hanya dipakai bila bersinggungan dengan poligon satuannya sendiri (buffer ~1 km)
Ub = U.set_index('unit_id2005').geometry.buffer(0.01)
def valid(A):
    g = Ub.reindex(A.unit_id2005).values
    ok = gpd.GeoSeries(A.geometry.values, crs=crs).make_valid().intersects(gpd.GeoSeries(g, crs=crs), align=False).values
    return A[ok]
n11, n24 = len(A11), len(A24); A24 = valid(A24)
print(f'acuan 2011 lolos validasi {len(A11)}/{n11}, RBI {len(A24)}/{n24}', flush=True)
TU = pd.concat([U.assign(peta='2014'), A11.assign(peta='2011'), A24.assign(peta='rbi')], ignore_index=True)
TU = gpd.GeoDataFrame(TU, geometry='geometry', crs=crs).to_crs(6933); TU['geometry'] = TU.geometry.make_valid()
print('wilayah acuan satuan:', TU.peta.value_counts().to_dict(), flush=True)
loc = Y[Y.cara_lokasi != 'tak_berlokasi'].copy()
G = gpd.GeoDataFrame(loc[['wave', 'id']], geometry=[geo[(r.wave, r.id)] for r in loc.itertuples()], crs=crs).to_crs(6933)
G['geometry'] = G.geometry.make_valid(); G['a_y'] = G.area; TU['a_u'] = TU.area
J = gpd.sjoin(G, TU, predicate='intersects')
gi = G.geometry.loc[J.index].values; ui = TU.geometry.loc[J.index_right].values
J['a_i'] = gpd.GeoSeries(gi, crs=6933).intersection(gpd.GeoSeries(ui, crs=6933), align=False).area.values
J['s_y'] = J.a_i / J.a_y; J['s_u'] = J.a_i / J.a_u
H = J[(J.s_y >= 0.20) | (J.s_u >= 0.10)]
hit = H.groupby(['wave', 'id']).unit_id2005.agg(set).to_dict()
Gb = G.copy(); Gb['geometry'] = Gb.geometry.buffer(50)
Jt = gpd.sjoin(Gb, TU[TU.peta == '2014'][['unit_id2005', 'geometry']], predicate='intersects')
touch = Jt.groupby(['wave', 'id']).unit_id2005.agg(set).to_dict()
mem = C.assign(kec=C.id_raw.str[:7])
kec_units = mem.groupby(['wave', 'kec']).unit_id2005.agg(set).to_dict()
rows = []
for r in Y.itertuples():
    k = (r.wave, r.id)
    if k in hit: c, cara = hit[k], 'tumpang_tindih'
    elif r.cara_lokasi == 'tak_berlokasi': c, cara = kec_units.get((r.wave, r.id[:7]), set()), 'kec_tak_berlokasi'
    else:
        c = touch.get(k, set()) & kec_units.get((r.wave, r.id[:7]), set())
        cara = 'singgung_kec' if c else 'di_luar_satuan'
    for u in c: rows.append((r.wave, r.id, u, cara))
    if not c: rows.append((r.wave, r.id, None, cara if cara == 'di_luar_satuan' else 'tanpa_kandidat'))
P = pd.DataFrame(rows, columns=['wave', 'id', 'unit_id2005', 'cara'])
print('pasangan yatim-induk per cara:', P.cara.value_counts().to_dict())
print('yatim per cara (unik):', P.drop_duplicates(['wave', 'id', 'cara']).groupby(['wave', 'cara']).size().unstack(fill_value=0))
print('induk per yatim tumpang_tindih:', P[P.cara == 'tumpang_tindih'].groupby(['wave', 'id']).size().describe().round(2).to_dict())
# diagnostik: yatim di_luar_satuan yang bersinggungan dengan satuan mana pun (kecamatan pemekaran?)
dl = P[P.cara == 'di_luar_satuan']
Q = pd.DataFrame([(w, i, u) for w, i in zip(dl.wave, dl.id) for u in touch.get((w, i), set())], columns=['wave', 'id', 'unit_id2005'])
print('di_luar_satuan: yatim', len(dl), 'bersinggungan dgn satuan', Q[['wave', 'id']].drop_duplicates().shape[0], 'satuan tersinggung', Q.unit_id2005.nunique())
Q.to_parquet(f"{T}/yatim_singgung_lain_kec_a3.parquet")
P.to_parquet(f"{T}/yatim_induk_a3.parquet")
Y.to_parquet(f"{T}/yatim_lokasi_a3.parquet")
S = P.dropna(subset=['unit_id2005']).groupby('unit_id2005').agg(n_yatim=('id', 'size'), cara=('cara', lambda s: ';'.join(sorted(set(s))))).reset_index()
us = pd.read_csv(f"{T}/unit_poly_status_a3.csv", dtype=str)
xb = pd.concat([pd.DataFrame({'unit_id2005': us[us.sumber == '2011'].unit_id2005, 'n_yatim': 0, 'cara': 'poligon_peta2011'}),
                pd.DataFrame({'unit_id2005': pd.read_csv(f"{T}/satuan_poligon_salah_prov_a3.csv", dtype=str).unit_id2005, 'n_yatim': 0, 'cara': 'poligon_salah_prov'})])
S = pd.concat([S, xb]).groupby('unit_id2005').agg(n_yatim=('n_yatim', 'sum'), cara=('cara', lambda s: ';'.join(sorted(set(';'.join(s).split(';')))))).reset_index()
S.to_csv(f"{T}/satuan_tidak_lengkap_a3.csv", index=False)
print('satuan tidak lengkap:', len(S), 'dari', C.unit_id2005.nunique(), S.cara.value_counts().to_dict())
st = pd.read_csv(f"{T}/panel_poligon_status_a3.csv", dtype=str)
st['panel_b'] = st.panel.eq('True'); st['krb'] = pd.to_numeric(st.in_sample, errors='coerce').eq(1)
st['lengkap'] = ~st.unit_id2005.isin(S.unit_id2005)
st.to_csv(f"{T}/panel_poligon_status_lengkap_a3.csv", index=False)
for lab, d in [('semua', st), ('KRB', st[st.krb])]:
    a = d.panel_b.sum(); b = (d.panel_b & d.lengkap).sum()
    print(f"{lab}: desa 2005 {len(d)}, panel poligon {a} ({100*a/len(d):.2f}%), + anak lengkap {b} ({100*b/len(d):.2f}%); satuan {d[d.panel_b & d.lengkap].unit_id2005.nunique()}")
