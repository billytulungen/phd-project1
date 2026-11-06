"""32_unit_polygons.py (2026-09-30)
Fixed polygon per 2005 village unit (crosswalk_trace2005_a3). Main source: BPS 2014 map via the unit's members in PODES 2014
(31_poly2014_match; all pieces with the same code are included; P5 split villages use the parent polygon). A polygon may
belong to only one unit; claims by >1 unit are logged. Fallback: BPS 2011 map (KODE2010) via the unit's members in PODES 2011,
accepted if overlap with other units' polygons is < 10% of its area.
Output: 3. temp/trace2005/unit_polygons_a3.gpkg, unit_poly_status_a3.csv
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import pandas as pd, geopandas as gpd, re, difflib
from collections import defaultdict, Counter
M = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/Map Indonesia (village)"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
CD = "/Users/billytulungen/PhD Project/2. paper 1/4. cleandata"
PFX = r'\b(PERSIAPAN|DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMPONG|GAMPONG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|TIUH|KUTA|UPT|UPTD|SP)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); t = re.sub(PFX, ' ', s).split(); return ''.join(t if t else s.split())
def ok(a, b): return bool(a) and bool(b) and (a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a)) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.75)
def cid(x):
    try: return str(int(float(x))).zfill(10)
    except Exception: return ''
cw = pd.read_csv(f"{CD}/crosswalk_trace2005_a3.csv", dtype=str)
units = sorted(cw.unit_id2005.unique())  # keys already zfill(10) from 33
# ---- 2014
g14 = gpd.read_file(f"{M}/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp")
g14['pid'] = g14.index.astype(str); g14['code'] = g14.ID2013.map(cid)
pieces = g14.groupby('code').pid.agg(list).to_dict(); code_of = dict(zip(g14.pid, g14.code))
pm = pd.read_parquet(f"{T}/poly2014_match.parquet")
u14 = dict(zip(cw[cw.wave == '2014'].id_raw, cw[cw.wave == '2014'].unit_id2005))
claim = defaultdict(set); src = {}
for q in pm.itertuples():
    u = u14.get(q.id2014)
    if u is None: continue
    for p in pieces.get(code_of[q.pid], [q.pid]):
        claim[p].add(u)
multi = {p: s for p, s in claim.items() if len(s) > 1}
print('2014 polygons claimed by units:', len(claim), ' claimed by >1 unit:', len(multi))
# polygon claimed by >1 unit: give it to the unit whose 2014 member owns it (P1-P4); P5 loses
own = {}
for q in pm[pm.tingkat != 'P5'].itertuples():
    u = u14.get(q.id2014)
    if u:
        for p in pieces.get(code_of[q.pid], [q.pid]): own.setdefault(p, u)
final = {}
for p, s in claim.items():
    final[p] = own.get(p, sorted(s)[0]) if len(s) > 1 else next(iter(s))
g14['unit'] = g14.pid.map(final)
a = g14.dropna(subset=['unit'])[['unit', 'geometry']].copy()
a['geometry'] = a.geometry.buffer(0)
U14 = a.dissolve('unit').reset_index(); U14['sumber'] = '2014'
print('units with a 2014 polygon:', len(U14), 'of', len(units))
# ---- 2011 fallback
miss = set(units) - set(U14.unit)
g11 = gpd.read_file(f"{M}/Admin_Desa_Indonesia_BPS_2011/Admin_Desa_Indonesia_BPS_2011.shp")
g11['code'] = g11.KODE2010.map(cid); g11['n'] = g11.DESA.map(n2); g11['nk'] = g11.KECAMATAN.map(n2)
N = pd.read_parquet(f"{T}/names_raw.parquet"); R11 = N[N.wave == '2011'].copy(); R11['n'] = R11.nm.map(n2); R11['nk'] = R11.nm_kec.map(n2)
c11 = cw[(cw.wave == '2011') & cw.unit_id2005.isin(miss)].merge(R11[['id', 'n', 'nk']], left_on='id_raw', right_on='id')
byc = g11.groupby('code').groups; byk = defaultdict(list)
for i, q in g11.iterrows(): byk[(q.code[:4], q.nk, q.n)].append(i)
rows = []
for q in c11.itertuples():
    idx = [i for i in byc.get(q.id_raw, []) if ok(g11.at[i, 'n'], q.n)]
    if not idx:
        c = byk.get((q.id_raw[:4], q.nk, q.n), [])
        if len(c) == 1: idx = c
    for i in idx: rows.append((q.unit_id2005, i))
fb = pd.DataFrame(rows, columns=['unit', 'i']).drop_duplicates('i')
F = g11.loc[fb.i, ['geometry']].assign(unit=fb.unit.values)
F['geometry'] = F.geometry.buffer(0)
U11 = F.dissolve('unit').reset_index()
# overlap with 2014 units
U11m = U11.to_crs(6933); U14m = U14.to_crs(6933)
ov = gpd.overlay(U11m[['unit', 'geometry']], U14m[['unit', 'geometry']].rename(columns={'unit': 'u14'}), how='intersection', keep_geom_type=True)
ov['a'] = ov.area; share = ov.groupby('unit').a.sum() / U11m.set_index('unit').area
U11['ov'] = U11.unit.map(share).fillna(0)
acc = U11[U11.ov < 0.10].copy(); acc['sumber'] = '2011'
print('2011 fallback: candidates', len(U11), ' accepted (overlap <10%)', len(acc))
U = pd.concat([U14[['unit', 'sumber', 'geometry']], acc[['unit', 'sumber', 'geometry']]], ignore_index=True)
U = gpd.GeoDataFrame(U, geometry='geometry', crs=g14.crs)
U.to_file(f"{T}/unit_polygons_a3.gpkg", driver='GPKG')
st = pd.DataFrame({'unit_id2005': units}); st['sumber'] = st.unit_id2005.map(dict(zip(U.unit, U.sumber))).fillna('tanpa')
st.to_csv(f"{T}/unit_poly_status_a3.csv", index=False)
print(st.sumber.value_counts().to_dict())
