"""18_konflik_nama.py (2026-09-30)
Deteksi sambungan salah akibat kode desa dipakai ulang/dinomori ulang: simpul mentah 2008-2024 yang ada
di satuan desa 2005 dengan nama TIDAK cocok, padahal namanya PERSIS sama dengan TEPAT SATU desa 2005 lain
di kabupaten yang sama dengan nama kecamatan sama. Ditambahkan (kumulatif) ke override_nama.csv.
Argumen: versi raw_to_unit / trace2005_result yang diperiksa (mis. v7).
"""
import pandas as pd, difflib, re, sys, os
from collections import defaultdict
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
v = sys.argv[1]
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_{v}.parquet"); r = pd.read_parquet(f"{T}/trace2005_result_{v}.parquet")
PFX = r'\b(PERSIAPAN|DESA|KELURAHAN|KEL|DS|KAMPUNG|GAMPONG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|UPT|SP)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); s = re.sub(PFX, ' ', s); return ''.join(s.split())
N['m'] = N.nm.map(n2); N['mk'] = N.nm_kec.map(n2)
X = N.merge(ru, on=['wave', 'id'])
u05 = X[X.wave == '2005'].groupby('unit').m.agg(set)
X = X[X.unit.isin(u05.index) & (X.wave != '2005')]
def okname(a, S): return any(a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a)) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.7 for b in S)
X = X[[not okname(a, u05[u]) for a, u in zip(X.m, X.unit)]]
key05 = defaultdict(list)
for q in N[N.wave == '2005'].itertuples(): key05[(q.id[:4], q.mk, q.m)].append(q.id)
unit_of = dict(zip(r.id2005, r.unit))
rows = []
for q in X.itertuples():
    b = key05.get((q.id[:4], q.mk, q.m), [])
    if len(b) == 1 and unit_of[b[0]] != q.unit and len(q.m) >= 3: rows.append((q.wave, q.id, b[0]))
C = pd.DataFrame(rows, columns=['wave', 'id', 'id2005_benar'])
KF = f"{T}/override_nama.csv"
old = pd.read_csv(KF, dtype=str) if os.path.exists(KF) else C.iloc[:0]
allc = pd.concat([old, C]).drop_duplicates(['wave', 'id'], keep='last')
allc.to_csv(KF, index=False)
print(f'konflik baru {len(C)}; override kumulatif {len(allc)}; per gelombang', C.groupby('wave').size().to_dict())
