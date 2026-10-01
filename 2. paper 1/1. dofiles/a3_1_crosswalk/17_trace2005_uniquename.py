"""17_trace2005_uniquename.py (2026-09-30)
Lanjutan 16 (raw_to_unit_v6). E9: desa 2005 yang masih hilang di gelombang t disambung ke desa mentah t
yang BEBAS bila nama desa (dinormalkan, prefiks PERSIAPAN dibuang, >=5 huruf) SAMA PERSIS dan nama itu
UNIK di keluarga provinsi baik di antara semua desa mentah t maupun di antara desa survei 2005.
Menangkap desa yang pindah ke kecamatan/kabupaten hasil pemekaran (terutama Papua Barat).
"""
import pandas as pd, re
from collections import defaultdict, Counter
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_v6.parquet")
NUM = {'SATU':'1','DUO':'2','DUA':'2','TIGO':'3','TIGA':'3','AMPEK':'4','EMPAT':'4','LIMO':'5','LIMA':'5','ANAM':'6','ENAM':'6','TUJUAH':'7','TUJUH':'7','I':'1','II':'2','III':'3','IV':'4','V':'5','VI':'6','VII':'7','VIII':'8','IX':'9','X':'10'}
PFX = r'\b(PERSIAPAN|DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMPONG|GAMPONG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|TIUH|KUTA|UPT|UPTD|SP)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); s = re.sub(PFX, ' ', s)
    return ''.join(NUM.get(t, t) for t in s.split())
fam = {'91': 'PAPUA', '92': 'PAPUA', '94': 'PAPUA', '95': 'PAPUA', '96': 'PAPUA', '97': 'PAPUA', '73': 'SULSEL', '76': 'SULSEL',
       '64': 'KALTIM', '65': 'KALTIM', '81': 'MALUKU', '82': 'MALUKU', '21': 'RIAU', '14': 'RIAU', '19': 'SUMSEL', '16': 'SUMSEL',
       '36': 'JABAR', '32': 'JABAR', '75': 'SULUT', '71': 'SULUT'}
F = lambda i: fam.get(i[:2], i[:2])
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
for r in ru.itertuples(): union((r.wave, r.id), ('U', r.unit))
N['m'] = N.nm.map(n2)
nm = {(r.wave, r.id): r.m for r in N.itertuples()}
raw = {w: N[N.wave == w].id.tolist() for w in W}
c05 = Counter((F(i), nm[('2005', i)]) for i in raw['2005'])
cnt = defaultdict(int)
for w in W[1:]:
    pres = defaultdict(set)
    for v in W:
        for i in raw[v]: pres[find((v, i))].add(v)
    has05 = {k for k, s in pres.items() if '2005' in s}
    ct = Counter((F(i), nm[(w, i)]) for i in raw[w])
    byk = {(F(i), nm[(w, i)]): i for i in raw[w]}
    for i in raw['2005']:
        if w in pres[find(('2005', i))]: continue
        k = (F(i), nm[('2005', i)])
        if len(k[1]) < 5 or c05[k] != 1 or ct.get(k, 0) != 1: cnt[w + '_none'] += 1; continue
        j = byk[k]
        if find((w, j)) in has05: cnt[w + '_diklaim'] += 1; continue
        union(('2005', i), (w, j)); cnt[w + '_sambung'] += 1
print(dict(sorted(cnt.items())))
pres = defaultdict(set)
for v in W:
    for i in raw[v]: pres[find((v, i))].add(v)
rows = [(i, str(find(('2005', i))), *[v in pres[find(('2005', i))] for v in W]) for i in raw['2005']]
res = pd.DataFrame(rows, columns=['id2005', 'unit', *['h' + v for v in W]])
res['semua'] = res[['h' + v for v in W]].all(axis=1)
res['unit_n05'] = res.groupby('unit').id2005.transform('size')
res.to_parquet(f"{T}/trace2005_result_v7.parquet")
pd.DataFrame([(v, i, str(find((v, i)))) for v in W for i in raw[v]], columns=['wave', 'id', 'unit']).to_parquet(f"{T}/raw_to_unit_v7.parquet")
print('Desa survei 2005:', len(res), ' tertelusur 7 gelombang:', res.semua.sum(), f"({100*res.semua.mean():.2f}%)")
print('hadir per gelombang:', {v: round(100 * res['h' + v].mean(), 2) for v in W})
