"""19_trace2005_fuzzykec.py (2026-09-30)
Lanjutan 17 (raw_to_unit_v7). E10: desa 2005 yang masih hilang di gelombang t disambung ke desa mentah t
BEBAS di kecamatan yang sama (kode 7 digit atau nama kecamatan) bila kemiripan nama >=0,70 dan calon itu
satu-satunya yang >=0,70 (varian ejaan, mis. Minang SELAYU/SALAYO, MABBULILING/MAMBULILLING).
"""
import pandas as pd, difflib
from collections import defaultdict
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_v7.parquet")
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
for r in ru.itertuples(): union((r.wave, r.id), ('U', r.unit))
raw = {w: N[N.wave == w].id.tolist() for w in W}
nm = {(r.wave, r.id): r.n for r in N.itertuples()}; nk = {(r.wave, r.id): r.nk for r in N.itertuples()}
cnt = defaultdict(int)
for w in W[1:]:
    pres = defaultdict(set)
    for v in W:
        for i in raw[v]: pres[find((v, i))].add(v)
    has05 = {k for k, s in pres.items() if '2005' in s}
    free = [i for i in raw[w] if find((w, i)) not in has05]
    byk = defaultdict(list)
    for i in free: byk[i[:7]].append(i); byk['NK' + i[:2] + nk[(w, i)]].append(i)
    used = set()
    for i in raw['2005']:
        if w in pres[find(('2005', i))]: continue
        n = nm[('2005', i)]
        c = {j for key in (i[:7], 'NK' + i[:2] + nk[('2005', i)]) for j in byk.get(key, []) if j not in used}
        good = [j for j in c if n and difflib.SequenceMatcher(None, nm[(w, j)], n).ratio() >= 0.7]
        if len(good) == 1: union(('2005', i), (w, good[0])); used.add(good[0]); cnt[w + '_sambung'] += 1
        else: cnt[w + '_none'] += 1
print(dict(sorted(cnt.items())))
pres = defaultdict(set)
for v in W:
    for i in raw[v]: pres[find((v, i))].add(v)
rows = [(i, str(find(('2005', i))), *[v in pres[find(('2005', i))] for v in W]) for i in raw['2005']]
res = pd.DataFrame(rows, columns=['id2005', 'unit', *['h' + v for v in W]])
res['semua'] = res[['h' + v for v in W]].all(axis=1)
res['unit_n05'] = res.groupby('unit').id2005.transform('size')
res.to_parquet(f"{T}/trace2005_result_v8.parquet")
pd.DataFrame([(v, i, str(find((v, i)))) for v in W for i in raw[v]], columns=['wave', 'id', 'unit']).to_parquet(f"{T}/raw_to_unit_v8.parquet")
print('Desa survei 2005:', len(res), ' tertelusur 7 gelombang:', res.semua.sum(), f"({100*res.semua.mean():.2f}%)")
print('hadir per gelombang:', {v: round(100 * res['h' + v].mean(), 2) for v in W})
print('ukuran satuan:', res.drop_duplicates('unit').unit_n05.value_counts().sort_index().to_dict())
