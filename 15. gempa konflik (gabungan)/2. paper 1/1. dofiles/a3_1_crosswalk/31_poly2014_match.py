"""31_poly2014_match.py (2026-09-30)
Match raw PODES 2014 villages to polygons of the BPS 2014 village map (Batas_Desa_Terbaru_2014_BPS.shp, code ID2013).
Tiers: P1 same code and name matches | P2 BPS lineage 2013_x -> 2014_x (desa_2013_2018, history 2014-2019)
and name matches | P3 exact name within the subdistrict (7-digit code, or subdistrict name within the district), unique |
P4 name similarity >=0.8 within the subdistrict, unique |
P5 village split 2013-2014 without its own polygon -> its parent's polygon (BPS lineage), flagged as shared.
A polygon can be the own polygon of only one village. Output: 3. temp/trace2005/poly2014_match.parquet
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import pandas as pd, pyogrio, re, difflib
from collections import defaultdict, Counter
S = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/Map Indonesia (village)/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp"
C = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/Crosswalks"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
PFX = r'\b(PERSIAPAN|DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMPONG|GAMPONG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|TIUH|KUTA|UPT|UPTD|SP)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); t = re.sub(PFX, ' ', s).split(); return ''.join(t if t else s.split())
def sim(a, b): return 1.0 if a == b else (difflib.SequenceMatcher(None, a, b).ratio() if a and b else 0.0)
def ok(a, b): return bool(a) and bool(b) and (a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a)) or sim(a, b) >= 0.75)
def cid(x):
    try: return str(int(float(x))).zfill(10)
    except Exception: return ''
g = pyogrio.read_dataframe(S, read_geometry=False).astype(str)
g['pid'] = g.index.astype(str); g['code'] = g.ID2013.map(cid); g['n'] = g.DESA.map(n2); g['nk'] = g.KECAMATAN.map(n2)
N = pd.read_parquet(f"{T}/names_raw.parquet"); R = N[N.wave == '2014'].copy()
R['n'] = R.nm.map(n2); R['nk'] = R.nm_kec.map(n2)
print('polygons', len(g), ' unique codes', g.code.nunique(), ' PODES 2014 villages', len(R))
match = {}; usedp = set(); tier = Counter()
def take(i, p, tg): match[i] = (p, tg); usedp.add(p); tier[tg] += 1
bycode = defaultdict(list)
for q in g.itertuples(): bycode[q.code].append(q)
rn = dict(zip(R.id, R.n)); rk = dict(zip(R.id, R.nk))
# P1
for i in R.id:
    for q in bycode.get(i, []):
        if q.pid not in usedp and ok(q.n, rn[i]): take(i, q.pid, 'P1'); break
# P2: lineage 2013 -> 2014
H = pd.read_excel(f"{C}/village_crosswalk_2013_2018/desa_2013_2018_1.xls", dtype=str)
lin = defaultdict(set)   # 2014 code -> 2013 code
for r in H.itertuples(index=False):
    r = r._asdict(); c13 = {cid(r[c]) for c in ['ID2013_1', 'ID2013_2']} - {''}
    for c in ['ID2014_1', 'ID2014_2']:
        c14 = cid(r[c])
        if c14: lin[c14] |= c13
for i in R.id:
    if i in match: continue
    for c13 in lin.get(i, ()):
        for q in bycode.get(c13, []):
            if q.pid not in usedp and ok(q.n, rn[i]): take(i, q.pid, 'P2'); break
        if i in match: break
# P3 / P4
def free_idx():
    k7 = defaultdict(list); kn = defaultdict(list)
    for q in g.itertuples():
        if q.pid in usedp: continue
        k7[(q.code[:7], q.n)].append(q.pid); kn[(q.code[:4], q.nk, q.n)].append(q.pid)
    return k7, kn
k7, kn = free_idx()
rem = [i for i in R.id if i not in match]
c7 = Counter((i[:7], rn[i]) for i in rem); cn = Counter((i[:4], rk[i], rn[i]) for i in rem)
for i in rem:
    for key, cnt, idx in [((i[:7], rn[i]), c7, k7), ((i[:4], rk[i], rn[i]), cn, kn)]:
        pool = [p for p in idx.get(key, []) if p not in usedp]
        if len(pool) == 1 and cnt[key] == 1: take(i, pool[0], 'P3'); break
gp = g.set_index('pid')
bykec = defaultdict(list)
for q in g.itertuples():
    bykec[q.code[:7]].append(q.pid); bykec[(q.code[:4], q.nk)].append(q.pid)
for i in [i for i in R.id if i not in match]:
    pool = {p for key in (i[:7], (i[:4], rk[i])) for p in bykec.get(key, []) if p not in usedp}
    good = [p for p in pool if sim(gp.at[p, 'n'], rn[i]) >= 0.8]
    if len(good) == 1: take(i, good[0], 'P4')
# P5: village split -> parent polygon (shared)
share = {}
for i in [i for i in R.id if i not in match]:
    ps = set()
    for c13 in lin.get(i, ()):
        for q in bycode.get(c13, []): ps.add(q.pid)
    if len(ps) == 1: share[i] = (next(iter(ps)), 'P5'); tier['P5'] += 1
tier['tanpa'] = len(R) - len(match) - len(share)
print(dict(tier))
out = pd.DataFrame([(i, p, tg) for i, (p, tg) in {**match, **share}.items()], columns=['id2014', 'pid', 'tingkat'])
out.to_parquet(f"{T}/poly2014_match.parquet")
print('PODES 2014 villages with a polygon:', len(out), f"({100*len(out)/len(R):.2f}%)", ' polygons used:', out.pid.nunique(), 'of', len(g))
