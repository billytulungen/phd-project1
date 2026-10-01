"""13_trace2005_extend2.py (2026-09-30)
Lanjutan 12 (memuat raw_to_unit_v2). Sisi E5 untuk desa 2005 yang masih hilang di gelombang t,
kandidat hanya desa mentah t yang belum masuk satuan ber-desa-2005:
 a) KODE SAMA di t, nama kecamatan mirip (>=0,8), nama desa mirip (>=0,6) atau saling memuat
 b) provinsi (keluarga pemekaran), nama kecamatan mirip (>=0,8), nama desa saling memuat
    atau mirip >=0,85, kandidat unik
Nama dinormalkan: angka Romawi dan angka Minang/Indonesia -> digit.
"""
import pandas as pd, difflib, re
from collections import defaultdict
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_v2.parquet")
NUM = {'SATU': '1', 'SATO': '1', 'DUO': '2', 'DUA': '2', 'TIGO': '3', 'TIGA': '3', 'AMPEK': '4', 'EMPAT': '4',
       'LIMO': '5', 'LIMA': '5', 'ANAM': '6', 'ENAM': '6', 'TUJUAH': '7', 'TUJUH': '7', 'SALAPAN': '8', 'DELAPAN': '8',
       'SAMBILAN': '9', 'SEMBILAN': '9', 'SAPULUAH': '10', 'SEPULUH': '10',
       'I': '1', 'II': '2', 'III': '3', 'IV': '4', 'V': '5', 'VI': '6', 'VII': '7', 'VIII': '8', 'IX': '9', 'X': '10', 'XI': '11', 'XII': '12'}
PFX = r'\b(DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMPONG|GAMPONG|GAMPOENG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|TIUH|KUTA|UPT|UPTD|SP)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); s = re.sub(PFX, ' ', s)
    return ''.join(NUM.get(t, t) for t in s.split())
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
for r in ru.itertuples(): union((r.wave, r.id), ('U', r.unit))
N['m'] = N.nm.map(n2); N['mk'] = N.nm_kec.map(n2)
nm = {(r.wave, r.id): r.m for r in N.itertuples()}; nk = {(r.wave, r.id): r.mk for r in N.itertuples()}
raw = {w: N[N.wave == w].id.tolist() for w in W}; rs = {w: set(raw[w]) for w in W}
fam = {'91': ['91', '92', '94', '95', '96', '97'], '94': ['94', '91', '92', '95', '96', '97'], '73': ['73', '76'], '76': ['76', '73'],
       '64': ['64', '65'], '65': ['65', '64'], '82': ['82', '81'], '81': ['81', '82']}
def sim(a, b): return 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()
def cont(a, b): return bool(a) and bool(b) and min(len(a), len(b)) >= 4 and (a in b or b in a)
for rnd in range(2):
    for w in W[1:]:
        pres = defaultdict(set)
        for v in W:
            for i in raw[v]: pres[find((v, i))].add(v)
        has05 = {k for k, s in pres.items() if '2005' in s}
        free = set(i for i in raw[w] if find((w, i)) not in has05)
        byprov = defaultdict(list)
        for i in free: byprov[i[:2]].append(i)
        miss = [i for i in raw['2005'] if w not in pres[find(('2005', i))]]
        used = set(); c = defaultdict(int)
        for i in miss:
            n, k = nm[('2005', i)], nk[('2005', i)]
            hit = None
            if i in free and i not in used and sim(nk[(w, i)], k) >= 0.8 and (sim(nm[(w, i)], n) >= 0.6 or cont(nm[(w, i)], n)):
                hit, tag = i, 'kode_sama'
            else:
                cand = [j for p in fam.get(i[:2], [i[:2]]) for j in byprov[p] if j not in used and sim(nk[(w, j)], k) >= 0.8
                        and (cont(nm[(w, j)], n) or sim(nm[(w, j)], n) >= 0.85)]
                if len(cand) == 1: hit, tag = cand[0], 'prov_mirip'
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
res.to_parquet(f"{T}/trace2005_result_v3.parquet")
pd.DataFrame([(v, i, str(find((v, i)))) for v in W for i in raw[v]], columns=['wave', 'id', 'unit']).to_parquet(f"{T}/raw_to_unit_v3.parquet")
print('Desa survei 2005:', len(res), ' tertelusur 7 gelombang:', res.semua.sum(), f"({100*res.semua.mean():.2f}%)")
print('hadir per gelombang:', {v: round(100 * res['h' + v].mean(), 2) for v in W})
print('ukuran satuan:', res.drop_duplicates('unit').unit_n05.value_counts().sort_index().to_dict())
