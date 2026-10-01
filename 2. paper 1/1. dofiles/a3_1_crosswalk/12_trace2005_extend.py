"""12_trace2005_extend.py (2026-09-30)
Lanjutan 11: memuat satuan hasil 11 (raw_to_unit.parquet) dan menambah sisi
E4 tingkat provinsi, untuk desa yang kabupatennya dimekarkan sesudah 2005:
  a) nama desa DAN nama kecamatan sama, unik di provinsi, di antara desa mentah bebas
  b) nama desa sama unik di provinsi, nama kecamatan mirip (>=0,8)
  c) (Papua 91/94 dan provinsi baru 76/65) juga mencari di provinsi induk/pecahan
Diulang per gelombang dua ronde. Tulis ulang trace2005_result.parquet (versi _v2).
"""
import pandas as pd, difflib
from collections import defaultdict
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit.parquet")
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
for r in ru.itertuples(): union((r.wave, r.id), ('U', r.unit))
nm = {(r.wave, r.id): r.n for r in N.itertuples()}; nk = {(r.wave, r.id): r.nk for r in N.itertuples()}
raw = {w: N[N.wave == w].id.tolist() for w in W}
# provinsi "keluarga": pemekaran provinsi sesudah 2005
fam = {'91': ['91', '92', '94', '95', '96', '97'], '94': ['94', '91', '92', '95', '96', '97'],
       '73': ['73', '76'], '76': ['76', '73'], '64': ['64', '65'], '65': ['65', '64'],
       '82': ['82', '81'], '81': ['81', '82'], '92': ['92', '91'], '95': ['95', '94'], '96': ['96', '94'], '97': ['97', '94']}
def provs(p): return fam.get(p, [p])
def sim(a, b): return 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()
cnt = defaultdict(int)
for rnd in range(2):
    for w in W[1:]:
        pres = defaultdict(set)
        for v in W:
            for i in raw[v]: pres[find((v, i))].add(v)
        has05 = {k for k, s in pres.items() if '2005' in s}
        free = [i for i in raw[w] if find((w, i)) not in has05]
        byname = defaultdict(list)
        for i in free: byname[(i[:2], nm[(w, i)])].append(i)
        miss = [i for i in raw['2005'] if w not in pres[find(('2005', i))]]
        used = set(); c = defaultdict(int)
        for i in miss:
            n, k = nm[('2005', i)], nk[('2005', i)]
            if not n: c['noname'] += 1; continue
            cand = [j for p in provs(i[:2]) for j in byname.get((p, n), []) if j not in used]
            a = [j for j in cand if nk[(w, j)] == k]
            hit = None
            if len(a) == 1: hit, tag = a[0], 'prov_namakec'
            elif len(a) == 0:
                b = [j for j in cand if sim(nk[(w, j)], k) >= 0.8]
                if len(b) == 1: hit, tag = b[0], 'prov_kecmirip'
            if hit: union(('2005', i), (w, hit)); used.add(hit); c[tag] += 1
            else: c['none'] += 1
        print('ronde', rnd, w, 'hilang', len(miss), dict(c), flush=True)
pres = defaultdict(set)
for v in W:
    for i in raw[v]: pres[find((v, i))].add(v)
rows = [(i, str(find(('2005', i))), *[v in pres[find(('2005', i))] for v in W]) for i in raw['2005']]
res = pd.DataFrame(rows, columns=['id2005', 'unit', *['h' + v for v in W]])
res['semua'] = res[['h' + v for v in W]].all(axis=1)
res['unit_n05'] = res.groupby('unit').id2005.transform('size')
res.to_parquet(f"{T}/trace2005_result_v2.parquet")
pd.DataFrame([(v, i, str(find((v, i)))) for v in W for i in raw[v]], columns=['wave', 'id', 'unit']).to_parquet(f"{T}/raw_to_unit_v2.parquet")
print('Desa survei 2005:', len(res), ' tertelusur 7 gelombang:', res.semua.sum(), f"({100*res.semua.mean():.2f}%)")
print('hadir per gelombang:', {v: round(100 * res['h' + v].mean(), 2) for v in W})
print('ukuran satuan:', res.drop_duplicates('unit').unit_n05.value_counts().sort_index().to_dict())
