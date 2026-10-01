"""14_trace2005_bpshist.py (2026-09-30)
Lanjutan 13 (memuat raw_to_unit_v3). Sisi E6 dari histori MFD resmi BPS 1998-2013
(Crosswalks/village_crosswalk_1998_2013/*.dbf; satu baris = satu garis keturunan desa).
Jangkar 2005: kode baris (ID2005, ID2006, ID_SE06) = kode survei 2005 DAN nama mirip (>=0,7 atau saling memuat).
Target: 2008 (IDPODES, ID2008_1, ID2008_2), 2011 (IDPODES11, ID2011_1, ID2011_2),
2014 (ID2013_1). Sisi hanya ditambah bila satuan desa 2005 itu belum hadir di gelombang t.
Target yang sudah milik satuan 2005 lain = penggabungan resmi (dicatat 'gabung').
"""
import pandas as pd, dbfread, glob, re, difflib
from collections import defaultdict
C = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/Crosswalks/village_crosswalk_1998_2013"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_v3.parquet")
NUM = {'SATU':'1','DUO':'2','DUA':'2','TIGO':'3','TIGA':'3','AMPEK':'4','EMPAT':'4','LIMO':'5','LIMA':'5','ANAM':'6','ENAM':'6','TUJUAH':'7','TUJUH':'7','SALAPAN':'8','DELAPAN':'8','SAMBILAN':'9','SEMBILAN':'9','I':'1','II':'2','III':'3','IV':'4','V':'5','VI':'6','VII':'7','VIII':'8','IX':'9','X':'10'}
PFX = r'\b(DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMPONG|GAMPONG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|TIUH|KUTA|UPT|UPTD|SP)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); s = re.sub(PFX, ' ', s)
    return ''.join(NUM.get(t, t) for t in s.split())
def ok(a, b):
    if not a or not b: return False
    return a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a)) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.7
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
for r in ru.itertuples(): union((r.wave, r.id), ('U', r.unit))
N['m'] = N.nm.map(n2)
nm = {(r.wave, r.id): r.m for r in N.itertuples()}
raw = {w: N[N.wave == w].id.tolist() for w in W}; rs = {w: set(raw[w]) for w in W}
H = pd.concat([pd.DataFrame(iter(dbfread.DBF(f, char_decode_errors='ignore'))) for f in sorted(glob.glob(f"{C}/*.dbf"))], ignore_index=True)
def cid(x):
    try: return str(int(float(x))).zfill(10)
    except Exception: return ''
anch = [('ID2005', 'NM2005'), ('ID2006', 'NM2006'), ('ID_SE06', 'NM_SE06')]
tgt = {'2008': [('IDPODES', 'NMPODES'), ('ID2008_1', 'NM2008_1'), ('ID2008_2', 'NM2008_2')],
       '2011': [('IDPODES11', 'NMPODES11'), ('ID2011_1', 'NM2011_1'), ('ID2011_2', 'NM2011_2')],
       '2014': [('ID2013_1', 'NM2013_1')]}
pres = defaultdict(set)
for v in W:
    for i in raw[v]: pres[find((v, i))].add(v)
cnt = defaultdict(int); links = []
for r in H.itertuples(index=False):
    r = r._asdict()
    a = None
    for ic, nc in anch:
        i = cid(r[ic])
        if i in rs['2005'] and ok(n2(r[nc]), nm[('2005', i)]): a = i; break
    if not a: continue
    cnt['jangkar'] += 1
    for w, cols in tgt.items():
        u = find(('2005', a))
        if w in pres[u]: continue
        for ic, nc in cols:
            j = cid(r[ic])
            if j in rs[w]:
                uj = find((w, j)); claimed = '2005' in pres[uj]
                tag = f'{w}_' + ('gabung' if claimed else 'bebas')
                union(('2005', a), (w, j)); cnt[tag] += 1
                s = pres[uj] | pres[u]; pres[find((w, j))] = s
                links.append((a, w, j, tag)); break
print(dict(cnt))
pd.DataFrame(links, columns=['id2005', 'wave', 'id', 'tag']).to_csv(f"{T}/links_bpshist.csv", index=False)
pres = defaultdict(set)
for v in W:
    for i in raw[v]: pres[find((v, i))].add(v)
rows = [(i, str(find(('2005', i))), *[v in pres[find(('2005', i))] for v in W]) for i in raw['2005']]
res = pd.DataFrame(rows, columns=['id2005', 'unit', *['h' + v for v in W]])
res['semua'] = res[['h' + v for v in W]].all(axis=1)
res['unit_n05'] = res.groupby('unit').id2005.transform('size')
res.to_parquet(f"{T}/trace2005_result_v4.parquet")
pd.DataFrame([(v, i, str(find((v, i)))) for v in W for i in raw[v]], columns=['wave', 'id', 'unit']).to_parquet(f"{T}/raw_to_unit_v4.parquet")
print('Desa survei 2005:', len(res), ' tertelusur 7 gelombang:', res.semua.sum(), f"({100*res.semua.mean():.2f}%)")
print('hadir per gelombang:', {v: round(100 * res['h' + v].mean(), 2) for v in W})
print('ukuran satuan:', res.drop_duplicates('unit').unit_n05.value_counts().sort_index().to_dict())
