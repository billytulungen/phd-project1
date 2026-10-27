"""30_trace2005_assign.py (2026-09-30)  -- assignment version (replaces union-find 11-19)
Traces PODES 2005 survey villages (68,637 codes) to 2008-2024 through consecutive wave pairs.
In each pair (s -> t) every village in s gets at most one successor (continuation) in t, one-to-one,
by evidence tier in order:
  T1 same code and name matches | T2 BPS lineage (forward, parent->descendant) and name matches |
  T3 exact name, unique within the subdistrict (7-digit code, or subdistrict name within the district) |
  T4 exact name, unique within the province family (>=5 letters; subdistrict name similarity >=0.6, or unique
  on both sides) | T5 name similarity >=0.80 within the subdistrict, unique |
  T6 BPS lineage without a name match, only remaining descendant, same district/province family |
  TJ (2008->2011 West Sumatra) village name = 2011 jorong name in the subdistrict -> its parent nagari.
Village in s without a successor: merged (gabung) into village s' if its BPS/jorong descendant is the successor
of s' and the district is the same.
Leftover village in t (not a continuation): child (anak) of the village in s whose BPS descendants include it
(same district/province family).
Input: 3. temp/trace2005/names_raw.parquet (10_names_by_wave.py), BPS history and jorong files on BILLY.
Output: 3. temp/trace2005/assign_links_a3.parquet, raw_to_unit_a3.parquet, trace2005_result_a3.parquet
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import pandas as pd, dbfread, glob, re, difflib
from collections import defaultdict, Counter
C = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/Crosswalks"
P11 = "/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES/PODES 2011"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
NUM = {'SATU':'1','SATO':'1','DUO':'2','DUA':'2','TIGO':'3','TIGA':'3','AMPEK':'4','EMPAT':'4','LIMO':'5','LIMA':'5','ANAM':'6','ENAM':'6','TUJUAH':'7','TUJUH':'7','SALAPAN':'8','DELAPAN':'8','SAMBILAN':'9','SEMBILAN':'9','I':'1','II':'2','III':'3','IV':'4','V':'5','VI':'6','VII':'7','VIII':'8','IX':'9','X':'10','XI':'11','XII':'12'}
PFX = r'\b(PERSIAPAN|DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMPONG|GAMPONG|GAMPOENG|NAGARI|JORONG|KORONG|NEGERI|DUSUN|LEMBANG|PEKON|TIUH|KUTA|UPT|UPTD|SP)\b'
def _tok(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper())
    t = re.sub(PFX, ' ', s).split()
    return t if t else s.split()
def n2(s):
    """main normalisation: drop administrative prefixes, no number mapping"""
    return ''.join(_tok(s))
def n2num(s):
    """alternative normalisation: Roman/word numerals -> digits (nagari IV KOTO = AMPEK KOTO)"""
    return ''.join(NUM.get(t, t) for t in _tok(s))
def toks(s): return {t for t in _tok(s) if len(t) >= 4}
def sim(a, b):
    if not a or not b: return 0.0
    return 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()
def _ok1(a, b):
    return bool(a) and bool(b) and (a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a)) or sim(a, b) >= 0.75)
def ok(a, b):
    """a, b = node keys (wave, id) or normalised name strings"""
    if isinstance(a, tuple): return _ok1(nm[a], nm[b]) or _ok1(nmn[a], nmn[b])
    return _ok1(a, b)
FAM = {'91':'PAPUA','92':'PAPUA','94':'PAPUA','95':'PAPUA','96':'PAPUA','97':'PAPUA','73':'SULSEL','76':'SULSEL','64':'KALTIM','65':'KALTIM',
       '81':'MALUKU','82':'MALUKU','21':'RIAU','14':'RIAU','19':'SUMSEL','16':'SUMSEL','36':'JABAR','32':'JABAR','75':'SULUT','71':'SULUT'}
fam = lambda i: FAM.get(i[:2], i[:2])
def cid(x):
    try: return str(int(float(x))).zfill(10)
    except Exception: return ''
# ---------------- name data
N = pd.read_parquet(f"{T}/names_raw.parquet")
N['m'] = N.nm.map(n2); N['mn'] = N.nm.map(n2num); N['mk'] = N.nm_kec.map(n2); N['tk'] = N.nm.map(toks)
nm = {(r.wave, r.id): r.m for r in N.itertuples()}; nmn = {(r.wave, r.id): r.mn for r in N.itertuples()}
nk = {(r.wave, r.id): r.mk for r in N.itertuples()}; tk = {(r.wave, r.id): r.tk for r in N.itertuples()}
raw = {w: N[N.wave == w].id.tolist() for w in W}; rs = {w: set(raw[w]) for w in W}
# ---------------- BPS lineage graph (directed, vintages in order)
ORD = ['2005','2006','SE06','2007','2007_2','2008_1','P08','2008_2','2009_1','2009_2','2010_1','2010_2','P11','2011_1','2011_2','2012_1','2012_2',
       '2013_1','2013_2','2014_1','2014_2','2015_1','2015_2','2016_1','2016_2','2017_1','2017_2','2018_1','2018_2','2019_1','2019_2','2020','2020_1','2020_2',
       '2021_1','2022','2023','M2024']
rank = {v: i for i, v in enumerate(ORD)}
fwd = defaultdict(set); hnm = {}
def addrow(pairs):
    seq = []
    for v, c, n in pairs:
        c = cid(c)
        if not c or c[-3:] == '000' or v not in rank: continue
        seq.append((v, c)); hnm.setdefault((v, c), n2(n))
    seq.sort(key=lambda x: rank[x[0]])
    for a, b in zip(seq, seq[1:]):
        if a != b: fwd[a].add(b)
H1 = pd.concat([pd.DataFrame(iter(dbfread.DBF(f, char_decode_errors='ignore'))) for f in sorted(glob.glob(f"{C}/village_crosswalk_1998_2013/*.dbf"))], ignore_index=True)
m1 = [('2005','ID2005','NM2005'),('2006','ID2006','NM2006'),('SE06','ID_SE06','NM_SE06'),('2007','ID2007','NM2007'),('2007_2','ID2007_2','NM2007_2'),
      ('2008_1','ID2008_1','NM2008_1'),('P08','IDPODES','NMPODES'),('2008_2','ID2008_2','NM2008_2'),('2009_1','ID2009_1','NM2009_1'),('2009_2','ID2009_2','NM2009_2'),
      ('2010_1','ID2010_1','NM2010_1'),('2010_2','ID2010_2','NM2010_2'),('P11','IDPODES11','NMPODES11'),('2011_1','ID2011_1','NM2011_1'),('2011_2','ID2011_2','NM2011_2'),
      ('2012_1','ID2012_1','NM2012_1'),('2012_2','ID2012_2','NM2012_2'),('2013_1','ID2013_1','NM2013_1')]
for r in H1.itertuples(index=False):
    r = r._asdict(); addrow([(v, r[i], r[n]) for v, i, n in m1])
H2 = pd.read_excel(f"{C}/village_crosswalk_2013_2018/desa_2013_2018_1.xls", dtype=str)
for r in H2.itertuples(index=False):
    r = r._asdict(); addrow([(c[2:], r[c], r['NM' + c[2:]]) for c in H2.columns if c.startswith('ID')])
H3 = pd.read_excel(f"{C}/village_crosswalk_2014_2021/data_histori_2014_2_hingga_2019_2.xlsx", dtype=str)
for r in H3.itertuples(index=False):
    r = r._asdict(); addrow([(c[4:], r[c], r['NMDS' + c[4:]]) for c in H3.columns if c.startswith('DESA')])
for f in ['hirarki_desa_2019_2020.dbf', 'hirarki_desa_2020.dbf', 'hirarki_desa_2021.dbf']:
    d = pd.DataFrame(iter(dbfread.DBF(f"{C}/village_crosswalk_2014_2021/{f}", char_decode_errors='ignore')))
    for r in d.itertuples(index=False):
        r = r._asdict(); addrow([(c[4:], r[c], r['NMDS' + c[4:]]) for c in d.columns if c.startswith('DESA')])
X = pd.read_csv(f"{C}/village_crosswalk_2020_2024/mfd_namexw_2024_to_stable_v2.csv", dtype=str)
for r in X.itertuples(index=False):
    addrow([('2021_1', r.id2021, r.nmdesa), ('2022', r.id2022, r.nmdesa), ('2023', r.id2023, r.nmdesa), ('M2024', r.id2024, r.nmdesa)])
ATT = {'2005': ['2005','2006','SE06'], '2008': ['P08','2008_1','2008_2'], '2011': ['P11','2011_1','2011_2'], '2014': ['2014_1','2014_2','2013_2'],
       '2018': ['2018_1','2018_2'], '2021': ['2021_1','2020_2'], '2024': ['M2024']}
def starts(w, i):
    return [(v, i) for v in ATT[w] if (v, i) in hnm and (ok(hnm[(v, i)], nm[(w, i)]) or ok(hnm[(v, i)], nmn[(w, i)]))]
def desc(w, i, t):
    """raw codes in t that are BPS descendants of raw village (w,i)."""
    tgt = set(ATT[t]); out = set(); seen = set(); st = starts(w, i)
    while st:
        x = st.pop()
        if x in seen: continue
        seen.add(x)
        if x[0] in tgt and x[1] in rs[t]: out.add(x[1])
        if rank[x[0]] >= max(rank[v] for v in tgt): continue
        st.extend(fwd.get(x, ()))
    return out
print('history graph: nodes', len(hnm), flush=True)
# West Sumatra jorong 2011
jr = pd.DataFrame(iter(dbfread.DBF(f"{P11}/mfd_podes_jorong2011.dbf", char_decode_errors='ignore'))).astype(str)
jr['nag'] = jr.KODE_PROV.str.zfill(2) + jr.KODE_KAB.str.zfill(2) + jr.KODE_KEC.str.zfill(3) + jr.KODE_DESA.str.zfill(3)
jr['nj'] = jr.NAMA_JORON.map(n2); jr['nk'] = jr.NAMA_KEC.map(n2)
jor = defaultdict(set)
for r in jr[jr.nag.isin(rs['2011'])].itertuples(): jor[(r.nag[:4], r.nk, r.nj)].add(r.nag); jor[(r.nag[:7], r.nj)].add(r.nag)
# ---------------- assignment per wave pair
links = []   # (s, a, t, b, type, tier)
for s, t in zip(W, W[1:]):
    A = raw[s]; Bset = set(raw[t])
    cont = {}; used = set(); tier = Counter()
    D = {a: desc(s, a, t) for a in A}
    ctier = {}
    def take(a, b, tg):
        cont[a] = b; used.add(b); tier[tg] += 1; ctier[a] = tg
    # T1
    for a in A:
        if a in Bset and ok((t, a), (s, a)): take(a, a, 'T1')
    # T2
    for a in A:
        if a in cont: continue
        c = [b for b in D[a] if b not in used and ok((t, b), (s, a))]
        if len(c) >= 1:
            c.sort(key=lambda b: -sim(nm[(t, b)], nm[(s, a)])); take(a, c[0], 'T2')
    # index of unassigned t
    def rem_index():
        k7 = defaultdict(list); kn = defaultdict(list); fm = defaultdict(list)
        for b in raw[t]:
            if b in used: continue
            k7[(b[:7], nm[(t, b)])].append(b); kn[(b[:4], nk[(t, b)], nm[(t, b)])].append(b); fm[(fam(b), nm[(t, b)])].append(b)
        return k7, kn, fm
    k7, kn, fm = rem_index()
    remA = [a for a in A if a not in cont]
    ca7 = Counter((a[:7], nm[(s, a)]) for a in remA); can = Counter((a[:4], nk[(s, a)], nm[(s, a)]) for a in remA)
    # T3
    for a in remA:
        n = nm[(s, a)]
        if not n: continue
        for key, cnt in [((a[:7], n), ca7), ((a[:4], nk[(s, a)], n), can)]:
            pool = (k7 if len(key) == 2 else kn).get(key, [])
            pool = [b for b in pool if b not in used]
            if len(pool) == 1 and cnt[key] == 1: take(a, pool[0], 'T3'); break
    # T1b: same code, same subdistrict name, name similarity >=0.7 or a shared word of >=4 letters (runs after T3)
    for a in A:
        if a in cont or a not in Bset or a in used: continue
        if sim(nk[(t, a)], nk[(s, a)]) >= 0.8 and (sim(nm[(t, a)], nm[(s, a)]) >= 0.7 or tk[(t, a)] & tk[(s, a)]):
            take(a, a, 'T1b')
    # T4
    k7, kn, fm = rem_index(); remA = [a for a in A if a not in cont]
    cfa = Counter((fam(a), nm[(s, a)]) for a in remA)
    kabpair = {(a[:4], b[:4]) for a, b in cont.items() if ctier[a] in ('T1', 'T2') and a[:4] != b[:4]}
    for a in remA:
        n = nm[(s, a)]
        if len(n) < 5: continue
        pool = [b for b in fm.get((fam(a), n), []) if b not in used]
        if len(pool) == 1 and cfa[(fam(a), n)] == 1:
            b = pool[0]
            # a long unique name is enough within the district; across districts (2026-10-03 review) the district pair
            # must be backed by T1/T2 links in this wave pair, otherwise far-away namesakes get linked
            same_kab = b[:4] == a[:4] or (a[:4], b[:4]) in kabpair
            if sim(nk[(t, b)], nk[(s, a)]) >= 0.6 or (len(n) >= 6 and same_kab): take(a, b, 'T4')
    # T5
    remA = [a for a in A if a not in cont]
    byk = defaultdict(list)
    for b in raw[t]:
        if b not in used: byk[b[:7]].append(b); byk[(b[:4], nk[(t, b)])].append(b)
    for a in remA:
        n = nm[(s, a)]
        if not n: continue
        pool = {b for key in (a[:7], (a[:4], nk[(s, a)])) for b in byk.get(key, []) if b not in used}
        good = [b for b in pool if sim(nm[(t, b)], n) >= 0.8]
        if len(good) == 1: take(a, good[0], 'T5')
    # T6
    for a in [a for a in A if a not in cont]:
        c = [b for b in D[a] if b not in used and (b[:4] == a[:4] or fam(b) == fam(a))]
        if len(c) == 1: take(a, c[0], 'T6')
    # TJ jorong (West Sumatra 2008->2011)
    jmap = {}
    if (s, t) == ('2008', '2011'):
        for a in A:
            if a[:2] != '13': continue
            ng = jor.get((a[:4], nk[(s, a)], nm[(s, a)]), set()) | jor.get((a[:7], nm[(s, a)]), set())
            if len(ng) == 1: jmap[a] = next(iter(ng))
        for a, b in jmap.items():
            if a not in cont and b not in used: take(a, b, 'TJ')
    rev = {b: a for a, b in cont.items()}
    # merge (gabung)
    for a in [a for a in A if a not in cont]:
        tg = set(b for b in D[a] if b in rev) | ({jmap[a]} if jmap.get(a) in rev else set())
        tg = [b for b in tg if rev[b][:4] == a[:4]]
        tgs = {rev[b] for b in tg}
        if len(tgs) == 1:
            links.append((s, a, t, tg[0], 'gabung', 'G')); tier['gabung'] += 1
        else: tier['hilang'] += 1
    for a, b in cont.items(): links.append((s, a, t, b, 'lanjut', ctier[a]))
    # child (anak)
    par = defaultdict(set)
    for a in A:
        for b in D[a]:
            if b not in used: par[b].add(a)
    for b in raw[t]:
        if b in used: continue
        ps = [a for a in par.get(b, ()) if a in cont and (a[:4] == b[:4] or fam(a) == fam(b))]
        if not ps: ps = [a for a in par.get(b, ()) if a in cont]
        if ps:
            ps.sort(key=lambda a: (a[:7] != b[:7], a)); links.append((s, ps[0], t, b, 'anak', None)); tier['anak'] += 1
        else: tier['t_tanpa_induk'] += 1
    print(s, '->', t, dict(tier), flush=True)
L = pd.DataFrame(links, columns=['s', 'a', 't', 'b', 'jenis', 'tg'])
L.to_parquet(f"{T}/assign_links_a3.parquet")
# ---------------- units: trace from 2005 villages along the continuation chain; children and merges join the unit
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
for w in W:
    for i in raw[w]: find((w, i))
for r in L.itertuples(): union((r.s, r.a), (r.t, r.b))
pres = defaultdict(set); cntw = defaultdict(Counter)
for w in W:
    for i in raw[w]: pres[find((w, i))].add(w)
rows = [(i, str(find(('2005', i))), *[w in pres[find(('2005', i))] for w in W]) for i in raw['2005']]
res = pd.DataFrame(rows, columns=['id2005', 'unit', *['h' + w for w in W]])
res['semua'] = res[['h' + w for w in W]].all(axis=1)
res['unit_n05'] = res.groupby('unit').id2005.transform('size')
res.to_parquet(f"{T}/trace2005_result_a3.parquet")
pd.DataFrame([(w, i, str(find((w, i)))) for w in W for i in raw[w]], columns=['wave', 'id', 'unit']).to_parquet(f"{T}/raw_to_unit_a3.parquet")
print('2005 survey villages:', len(res), ' traced in all 7 waves:', res.semua.sum(), f"({100*res.semua.mean():.2f}%)")
print('present per wave:', {w: round(100 * res['h' + w].mean(), 2) for w in W})
print('unit size:', res.drop_duplicates('unit').unit_n05.value_counts().sort_index().to_dict())
