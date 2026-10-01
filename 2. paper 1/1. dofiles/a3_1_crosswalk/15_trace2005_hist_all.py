"""15_trace2005_hist_all.py (2026-09-30)
Lanjutan 14 (memuat raw_to_unit_v4). Graf garis keturunan kode desa dari SEMUA histori BPS:
 MFD 1998-2013 (dbf per provinsi), desa_2013_2018, data_histori_2014_2-2019_2, hirarki_desa 2019-2021,
 mfd_namexw_2024_to_stable_v2 (2021-2024). Simpul (vintage, kode); satu baris = satu garis keturunan.
Desa mentah PODES ditempel ke simpul vintage padanannya bila kode sama DAN nama cocok.
Untuk satuan 2005 yang hilang di gelombang t: desa mentah t yang segaris keturunan dengan anggota
satuan itu (di gelombang mana pun) digabung ke satuan tersebut.
"""
import pandas as pd, dbfread, glob, re, difflib
from collections import defaultdict
C = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/Crosswalks"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_v4.parquet")
NUM = {'SATU':'1','DUO':'2','DUA':'2','TIGO':'3','TIGA':'3','AMPEK':'4','EMPAT':'4','LIMO':'5','LIMA':'5','ANAM':'6','ENAM':'6','TUJUAH':'7','TUJUH':'7','SALAPAN':'8','DELAPAN':'8','SAMBILAN':'9','SEMBILAN':'9','I':'1','II':'2','III':'3','IV':'4','V':'5','VI':'6','VII':'7','VIII':'8','IX':'9','X':'10'}
PFX = r'\b(DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMPONG|GAMPONG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|TIUH|KUTA|UPT|UPTD|SP)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); s = re.sub(PFX, ' ', s)
    return ''.join(NUM.get(t, t) for t in s.split())
def ok(a, b):
    if not a or not b: return False
    return a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a)) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.7
def cid(x):
    try: return str(int(float(x))).zfill(10)
    except Exception: return ''
# --- graf histori
hp = {}
def hf(x):
    while hp.setdefault(x, x) != x:
        hp[x] = hp[hp[x]]; x = hp[x]
    return x
def hu(a, b): hp[hf(a)] = hf(b)
hname = {}
def addrow(pairs):
    nodes = []
    for v, c, n in pairs:
        c = cid(c)
        if not c or c.endswith('000') and False: continue
        if not c or c[-3:] == '000': continue
        k = (v, c); nodes.append(k); hname.setdefault(k, n2(n))
    for a, b in zip(nodes, nodes[1:]): hu(a, b)
H1 = pd.concat([pd.DataFrame(iter(dbfread.DBF(f, char_decode_errors='ignore'))) for f in sorted(glob.glob(f"{C}/village_crosswalk_1998_2013/*.dbf"))], ignore_index=True)
v1 = [('2005', 'ID2005', 'NM2005'), ('2006', 'ID2006', 'NM2006'), ('SE06', 'ID_SE06', 'NM_SE06'), ('P08', 'IDPODES', 'NMPODES'),
      ('2008_1', 'ID2008_1', 'NM2008_1'), ('2008_2', 'ID2008_2', 'NM2008_2'), ('2009_1', 'ID2009_1', 'NM2009_1'), ('2009_2', 'ID2009_2', 'NM2009_2'),
      ('2010_1', 'ID2010_1', 'NM2010_1'), ('2010_2', 'ID2010_2', 'NM2010_2'), ('P11', 'IDPODES11', 'NMPODES11'), ('2011_1', 'ID2011_1', 'NM2011_1'),
      ('2011_2', 'ID2011_2', 'NM2011_2'), ('2012_1', 'ID2012_1', 'NM2012_1'), ('2012_2', 'ID2012_2', 'NM2012_2'), ('2013_1', 'ID2013_1', 'NM2013_1')]
for r in H1.itertuples(index=False):
    r = r._asdict(); addrow([(v, r[i], r[n]) for v, i, n in v1])
H2 = pd.read_excel(f"{C}/village_crosswalk_2013_2018/desa_2013_2018_1.xls", dtype=str)
v2 = [(c[2:], c, 'NM' + c[2:]) for c in H2.columns if c.startswith('ID')]
for r in H2.itertuples(index=False):
    r = r._asdict(); addrow([(v, r[i], r[n]) for v, i, n in v2])
H3 = pd.read_excel(f"{C}/village_crosswalk_2014_2021/data_histori_2014_2_hingga_2019_2.xlsx", dtype=str)
v3 = [(c[4:], c, 'NMDS' + c[4:]) for c in H3.columns if c.startswith('DESA')]
for r in H3.itertuples(index=False):
    r = r._asdict(); addrow([(v, r[i], r[n]) for v, i, n in v3])
for f in ['hirarki_desa_2019_2020.dbf', 'hirarki_desa_2020.dbf', 'hirarki_desa_2021.dbf']:
    d = pd.DataFrame(iter(dbfread.DBF(f"{C}/village_crosswalk_2014_2021/{f}", char_decode_errors='ignore')))
    ids = [c for c in d.columns if c.startswith('DESA')]
    for r in d.itertuples(index=False):
        r = r._asdict(); addrow([(c[4:], r[c], r['NMDS' + c[4:]]) for c in ids])
X = pd.read_csv(f"{C}/village_crosswalk_2020_2024/mfd_namexw_2024_to_stable_v2.csv", dtype=str)
for r in X.itertuples(index=False):
    addrow([('2021_1', r.id2021, r.nmdesa), ('2022', r.id2022, r.nmdesa), ('2023', r.id2023, r.nmdesa), ('M2024', r.id2024, r.nmdesa)])
# tempel desa mentah
att = {'2005': ['2005', '2006', 'SE06'], '2008': ['P08', '2008_1', '2008_2'], '2011': ['P11', '2011_1', '2011_2'],
       '2014': ['2014_1', '2014_2', '2013_2'], '2018': ['2018_1', '2018_2'], '2021': ['2021_1', '2020_2'], '2024': ['M2024']}
N['m'] = N.nm.map(n2)
rawH = defaultdict(list); nat = defaultdict(int)
for r in N.itertuples():
    for v in att[r.wave]:
        k = (v, r.id)
        if k in hname and ok(hname[k], r.m):
            rawH[hf(k)].append((r.wave, r.id)); nat[r.wave] += 1; break
print('desa mentah tertempel ke histori:', dict(nat), flush=True)
csz = defaultdict(int)
for k in list(hp): csz[hf(k)] += 1
print('komponen histori terbesar (jumlah simpul kode):', sorted(csz.values())[-5:], flush=True)
rawcomp = {}
for c, lst in rawH.items():
    for x in lst: rawcomp[x] = c
# --- satuan
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
for r in ru.itertuples(): union((r.wave, r.id), ('U', r.unit))
raw = {w: N[N.wave == w].id.tolist() for w in W}
for rnd in range(3):
    mem = defaultdict(list)
    for v in W:
        for i in raw[v]: mem[find((v, i))].append((v, i))
    pres = {u: {v for v, _ in l} for u, l in mem.items()}
    cnt = defaultdict(int)
    for i in raw['2005']:
        u = find(('2005', i)); missing = [w for w in W if w not in pres[u]]
        if not missing: continue
        hcs = {rawcomp[x] for x in mem[u] if x in rawcomp}
        for w in missing:
            cand = [x for hc in hcs for x in rawH[hc] if x[0] == w]
            if cand:
                for x in cand:
                    cnt[w + ('_gabung' if '2005' in pres[find(x)] else '_bebas')] += 1
                    union(('2005', i), x)
            else: cnt[w + '_none'] += 1
    print('ronde', rnd, dict(sorted(cnt.items())), flush=True)
mem = defaultdict(list)
for v in W:
    for i in raw[v]: mem[find((v, i))].append((v, i))
pres = {u: {v for v, _ in l} for u, l in mem.items()}
rows = [(i, str(find(('2005', i))), *[v in pres[find(('2005', i))] for v in W]) for i in raw['2005']]
res = pd.DataFrame(rows, columns=['id2005', 'unit', *['h' + v for v in W]])
res['semua'] = res[['h' + v for v in W]].all(axis=1)
res['unit_n05'] = res.groupby('unit').id2005.transform('size')
res.to_parquet(f"{T}/trace2005_result_v5.parquet")
pd.DataFrame([(v, i, str(find((v, i)))) for v in W for i in raw[v]], columns=['wave', 'id', 'unit']).to_parquet(f"{T}/raw_to_unit_v5.parquet")
print('Desa survei 2005:', len(res), ' tertelusur 7 gelombang:', res.semua.sum(), f"({100*res.semua.mean():.2f}%)")
print('hadir per gelombang:', {v: round(100 * res['h' + v].mean(), 2) for v in W})
print('ukuran satuan:', res.drop_duplicates('unit').unit_n05.value_counts().sort_index().to_dict())
