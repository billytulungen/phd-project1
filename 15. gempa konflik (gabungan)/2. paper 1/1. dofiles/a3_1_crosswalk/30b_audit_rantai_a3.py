"""30b_audit_rantai_a3.py (written 2026-10-02 from ad hoc code of the 30 Sep 10:51 session)

Scores the continuation chain of every PODES 2005 survey village through 2024 from the a3 assignment
(30_trace2005_assign.py) and labels it by the weakest evidence on the chain:
  kuat (T1/T2/T3/TJ) | sedang (T4/T5/T1b) | lemah (T6/gabung) | putus.
(strong | medium | weak | broken; the labels are stored as data.)
Also prints a name-conflict diagnostic (node sits in another unit although its name matches exactly one
other 2005 village in the same subdistrict).

Input : 3. temp/trace2005/names_raw.parquet, raw_to_unit_a3.parquet, trace2005_result_a3.parquet,
        assign_links_a3.parquet
Output: 3. temp/trace2005/audit_rantai_a3.parquet (id2005, ts, utuh, bukti) -> read by 33_export_a3.py
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import pandas as pd, re, difflib
from collections import defaultdict

T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_a3.parquet")
r = pd.read_parquet(f"{T}/trace2005_result_a3.parquet"); L = pd.read_parquet(f"{T}/assign_links_a3.parquet")

# --- diagnostic: name conflicts ---
PFX = r'\b(PERSIAPAN|DESA|KELURAHAN|KEL|DS|KAMPUNG|GAMPONG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|UPT|SP)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); t = re.sub(PFX, ' ', s).split(); return ''.join(t if t else s.split())
N['m'] = N.nm.map(n2); N['mk'] = N.nm_kec.map(n2)
X = N.merge(ru, on=['wave', 'id']); u05 = X[X.wave == '2005'].groupby('unit').m.agg(set)
X = X[X.unit.isin(u05.index) & (X.wave != '2005')]
key05 = defaultdict(list)
for q in N[N.wave == '2005'].itertuples(): key05[(q.id[:4], q.mk, q.m)].append(q.id)
unit_of = dict(zip(r.id2005, r.unit))
def okn(a, S): return any(a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a)) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.7 for b in S)
X = X[[not okn(a, u05[u]) for a, u in zip(X.m, X.unit)]]
conf = sum(1 for q in X.itertuples() if len(key05.get((q.id[:4], q.mk, q.m), [])) == 1 and unit_of[key05[(q.id[:4], q.mk, q.m)][0]] != q.unit)
print('Name conflicts (node in another village unit although name = exactly one other 2005 village in the same subdistrict):', conf)

# --- continuation chain by weakest evidence ---
lan = L[L.jenis == 'lanjut'].set_index(['s', 'a']); gab = L[L.jenis == 'gabung'].set_index(['s', 'a'])
tiers = []
for i in N[N.wave == '2005'].id:
    cur = i; ts = []
    for s, t in zip(W, W[1:]):
        if (s, cur) in lan.index: ts.append(lan.loc[(s, cur), 'tg']); cur = lan.loc[(s, cur), 'b']
        elif (s, cur) in gab.index: ts.append('G'); cur = gab.loc[(s, cur), 'b']
        else: ts.append('X'); break
    tiers.append((i, ts))
A = pd.DataFrame(tiers, columns=['id2005', 'ts'])
A['utuh'] = A.ts.map(lambda l: 'X' not in l)
A['bukti'] = A.ts.map(lambda l: 'putus' if 'X' in l else ('lemah (T6/gabung)' if ({'T6', 'G'} & set(l)) else
                      ('sedang (T4/T5/T1b)' if ({'T4', 'T5', 'T1b'} & set(l)) else 'kuat (T1/T2/T3/TJ)')))
v = A.bukti.value_counts()
print(f'Chain 2005->2024 (n={len(A):,}):', ' | '.join(f"{k} {v[k]:,} ({100*v[k]/len(A):.2f}%)" for k in v.index))
A.to_parquet(f"{T}/audit_rantai_a3.parquet")
print('saved:', f"{T}/audit_rantai_a3.parquet", len(A))
