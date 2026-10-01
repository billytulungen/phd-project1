"""16_trace2005_jorong.py (2026-09-30)
Lanjutan 15 (raw_to_unit_v5). Sumatera Barat 2011: PODES 2011 dicacah per nagari; desa 2005 yang
hilang di 2011 dicocokkan ke JORONG 2011 (mfd_podes_jorong2011.dbf / podes_jorong_2011_d1.dbf) bernama
sama/mirip di kecamatan yang sama (kode atau nama), lalu disatukan dengan NAGARI induk jorong itu
(kode prov+kab+kec+desa di PODES 2011).
"""
import pandas as pd, dbfread, re, difflib
from collections import defaultdict
P = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/PODES/PODES 2011"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_v5.parquet")
NUM = {'SATU':'1','DUO':'2','DUA':'2','TIGO':'3','TIGA':'3','AMPEK':'4','EMPAT':'4','LIMO':'5','LIMA':'5','ANAM':'6','ENAM':'6','TUJUAH':'7','TUJUH':'7','SALAPAN':'8','DELAPAN':'8','SAMBILAN':'9','SEMBILAN':'9','I':'1','II':'2','III':'3','IV':'4','V':'5','VI':'6','VII':'7','VIII':'8','IX':'9','X':'10'}
PFX = r'\b(DESA|KELURAHAN|KEL|DS|KAMPUNG|NAGARI|JORONG|DUSUN|KORONG|KAMPUANG)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); s = re.sub(PFX, ' ', s)
    return ''.join(NUM.get(t, t) for t in s.split())
def sim(a, b): return 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()
J = []
for f in [f"{P}/mfd_podes_jorong2011.dbf", f"{P}/PODES 2011 Jorong/DATA/podes_jorong_2011_d1.dbf"]:
    d = pd.DataFrame(iter(dbfread.DBF(f, char_decode_errors='ignore')))
    print(f.split('/')[-1], d.shape, list(d.columns)[:12])
    cols = {c.upper(): c for c in d.columns}
    def g(*ks):
        for k in ks:
            if k in cols: return d[cols[k]].astype(str)
        return None
    kp, kk, kc, kd = g('KODE_PROV', 'PROP', 'KDPROV'), g('KODE_KAB', 'KAB', 'KDKAB'), g('KODE_KEC', 'KEC', 'KDKEC'), g('KODE_DESA', 'DESA', 'KDDESA')
    nj, nk = g('NAMA_JORON', 'NAMA_JORONG', 'NMJORONG', 'JORONG', 'NAMA'), g('NAMA_KEC', 'KECAMATAN', 'NMKEC')
    if kp is None or nj is None: continue
    J.append(pd.DataFrame({'nag': kp.str.zfill(2) + kk.str.zfill(2) + kc.str.zfill(3) + kd.str.zfill(3), 'nj': nj.map(n2),
                           'nk': nk.map(n2) if nk is not None else ''}))
J = pd.concat(J).drop_duplicates()
r11 = set(N[N.wave == '2011'].id)
J = J[J.nag.isin(r11)]
print('jorong dengan nagari di PODES 2011:', len(J), ' nagari:', J.nag.nunique())
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
for r in ru.itertuples(): union((r.wave, r.id), ('U', r.unit))
raw = {w: N[N.wave == w].id.tolist() for w in W}
N['m'] = N.nm.map(n2); N['mk'] = N.nm_kec.map(n2)
n05 = N[N.wave == '2005'].set_index('id')
pres = defaultdict(set)
for v in W:
    for i in raw[v]: pres[find((v, i))].add(v)
miss = [i for i in raw['2005'] if '2011' not in pres[find(('2005', i))]]
print('hilang 2011:', len(miss), ' di antaranya Sumbar:', sum(i[:2] == '13' for i in miss))
bykec = defaultdict(list)
for r in J.itertuples(): bykec[r.nag[:7]].append(r); bykec['NK' + r.nk].append(r)
cnt = defaultdict(int)
for i in miss:
    if i[:2] != '13': continue
    n, k = n05.at[i, 'm'], n05.at[i, 'mk']
    hit = None
    for key in [i[:7], 'NK' + k]:
        c = [r for r in bykec.get(key, []) if r.nj == n]
        if not c: c = [r for r in bykec.get(key, []) if sim(r.nj, n) >= 0.85]
        nags = {r.nag for r in c}
        if len(nags) == 1: hit = nags.pop(); break
    if hit: union(('2005', i), ('2011', hit)); cnt['jorong'] += 1
    else: cnt['none'] += 1
print(dict(cnt))
pres = defaultdict(set)
for v in W:
    for i in raw[v]: pres[find((v, i))].add(v)
rows = [(i, str(find(('2005', i))), *[v in pres[find(('2005', i))] for v in W]) for i in raw['2005']]
res = pd.DataFrame(rows, columns=['id2005', 'unit', *['h' + v for v in W]])
res['semua'] = res[['h' + v for v in W]].all(axis=1)
res['unit_n05'] = res.groupby('unit').id2005.transform('size')
res.to_parquet(f"{T}/trace2005_result_v6.parquet")
pd.DataFrame([(v, i, str(find((v, i)))) for v in W for i in raw[v]], columns=['wave', 'id', 'unit']).to_parquet(f"{T}/raw_to_unit_v6.parquet")
print('Desa survei 2005:', len(res), ' tertelusur 7 gelombang:', res.semua.sum(), f"({100*res.semua.mean():.2f}%)")
print('hadir per gelombang:', {v: round(100 * res['h' + v].mean(), 2) for v in W})
