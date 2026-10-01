"""20_audit_trace2005.py (2026-09-30) Audit crosswalk_trace2005 v8: nama, geografi, satuan gabungan,
kesepakatan dengan crosswalk lama, sampel acak. Hanya membaca."""
import pandas as pd, difflib, re, sys
V = sys.argv[1] if len(sys.argv) > 1 else "v8"
from collections import defaultdict
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_{V}.parquet"); r = pd.read_parquet(f"{T}/trace2005_result_{V}.parquet")
PFX = r'\b(PERSIAPAN|DESA|KELURAHAN|KEL|DS|KAMPUNG|GAMPONG|NAGARI|JORONG|NEGERI|DUSUN|LEMBANG|PEKON|UPT|SP)\b'
def n2(s):
    s = re.sub(r'[^A-Z0-9 ]', ' ', str(s).upper()); s = re.sub(PFX, ' ', s); return ''.join(s.split())
N['m'] = N.nm.map(n2)
X = N.merge(ru, on=['wave', 'id']); X = X[X.unit.isin(set(r.unit))]
g05 = X[X.wave == '2005'].groupby('unit').agg(m05=('m', set), kab05=('id', lambda s: {i[:4] for i in s}), prov05=('id', lambda s: {i[:2] for i in s}))
Y = X[X.wave != '2005'].join(g05, on='unit')
def best(a, S): return max((1.0 if a == b else (0.95 if min(len(a), len(b)) >= 4 and (a in b or b in a) else difflib.SequenceMatcher(None, a, b).ratio())) for b in S)
Y['sim'] = [best(a, S) for a, S in zip(Y.m, Y.m05)]
Y['kab_sama'] = [i[:4] in K for i, K in zip(Y.id, Y.kab05)]
Y['prov_sama'] = [i[:2] in P for i, P in zip(Y.id, Y.prov05)]
print('=== 1. Nama: simpul mentah 2008-2024 di satuan 2005:', len(Y))
Y['kelas'] = pd.cut(Y.sim, [-1, 0.5, 0.7, 0.9, 1.01], labels=['<0,5', '0,5-0,7', '0,7-0,9', '>=0,9'])
print((Y.groupby(['wave', 'kelas']).size().unstack() / Y.groupby('wave').size().values[:, None] * 100).round(2).to_string())
# satuan: apakah tiap gelombang ada minimal satu simpul yang namanya cocok dengan desa 2005?
k = Y.groupby(['unit', 'wave']).sim.max().unstack()
print('\nsatuan-gelombang TANPA satu pun nama cocok (>=0,7):', int((k < 0.7).sum().sum()), 'dari', int(k.notna().sum().sum()), ' per gelombang', (k < 0.7).sum().to_dict())
print('\n=== 2. Geografi: simpul di kabupaten berbeda dari desa 2005:', f"{100*(~Y.kab_sama).mean():.2f}%", ' provinsi berbeda:', f"{100*(~Y.prov_sama).mean():.2f}%")
pv = Y[~Y.prov_sama]; print('   provinsi berbeda, pasangan terbanyak:', (pv.prov05.map(lambda s: '/'.join(sorted(s))) + '->' + pv.id.str[:2]).value_counts().head(8).to_dict())
print('\n=== 3. Satuan gabungan (>1 desa 2005):')
u = r.drop_duplicates('unit'); mg = r[r.unit_n05 > 1]
print('   satuan:', (u.unit_n05 > 1).sum(), ' desa 2005 di dalamnya:', len(mg), f"({100*len(mg)/len(r):.2f}%)")
mk = mg.groupby('unit').id2005.agg(lambda s: len({i[:7] for i in s}))
print('   satuan gabungan yang melintasi kecamatan (kode 2005):', (mk > 1).sum(), ' lintas kabupaten:', (mg.groupby('unit').id2005.agg(lambda s: len({i[:4] for i in s})) > 1).sum())
nper = X[X.wave != '2005'].groupby(['unit', 'wave']).size()
print('   simpul mentah per satuan-gelombang: median', nper.median(), ' p99', nper.quantile(.99), ' maks', nper.max())
print('\n=== 4. Kesepakatan dengan crosswalk lama (induk P = kode 2005, nama cocok):')
cw = pd.read_csv("/Users/billytulungen/PhD Project/2. paper 1/3. temp/chain_crosswalk_to_2005.csv", dtype=str)
cw = cw[cw.year_podes != '2005']
unit05 = dict(zip(r.id2005, r.unit)); unit_raw = dict(zip(zip(ru.wave, ru.id), ru.unit))
c = cw[cw.id_parent_2005.isin(unit05.keys())].copy()
c['u_lama'] = c.id_parent_2005.map(unit05); c['u_baru'] = [unit_raw.get((w, i)) for w, i in zip(c.year_podes, c.wave_id)]
c = c.dropna(subset=['u_baru'])
print('   sambungan lama yang bisa dibandingkan:', len(c), ' sama:', f"{100*(c.u_lama == c.u_baru).mean():.2f}%")
d = c[c.u_lama != c.u_baru]; print('   berbeda per gelombang:', d.groupby('year_podes').size().to_dict())
print('\n=== 5. Sampel acak 15 simpul dengan nama TIDAK cocok (<0,7), untuk cek manual:')
n05 = N[N.wave == '2005'].groupby(N.merge(ru, on=['wave', 'id']).unit if False else 'id').first()
lab05 = X[X.wave == '2005'].groupby('unit').nm.agg(lambda s: ' | '.join(sorted(s)[:3]))
kec05 = X[X.wave == '2005'].groupby('unit').nm_kec.first()
s = Y[Y.sim < 0.7].sample(15, random_state=7)
for q in s.itertuples():
    print(f"   {q.wave} {q.id} {q.nm} / {q.nm_kec}  <=  2005: {lab05[q.unit]} / {kec05[q.unit]}  (sim {q.sim:.2f})")
Y[['wave', 'id', 'nm', 'nm_kec', 'unit', 'sim', 'kab_sama', 'prov_sama']].to_parquet(f"{T}/audit_simpul_{V}.parquet")

ins = set(pd.read_csv("/Users/billytulungen/PhD Project/2. paper 1/3. temp/insample_ids_p2005.csv", header=None, dtype=str)[0])
k = Y.groupby(['unit', 'wave']).sim.max().unstack(); namaok = (k >= 0.7).all(axis=1)
lk = r[r.unit_n05 > 1].groupby('unit').id2005.agg(lambda s: s.str[:7].nunique() > 1)
r['nama_ok'] = r.unit.map(namaok).fillna(False).astype(bool); r['lintas_kec'] = r.unit.map(lk).fillna(False).astype(bool)
r['ketat'] = r.semua & r.nama_ok & (~r.lintas_kec)
print('\n=== 6. Angka KETAT (7 gelombang + nama cocok tiap gelombang + bukan gabungan lintas kecamatan):')
for lab, d in [('Nasional', r), ('KRB', r[r.id2005.isin(ins)])]:
    print(f"   {lab}: longgar {d.semua.sum():,} ({100*d.semua.mean():.2f}%) | KETAT {d.ketat.sum():,}/{len(d):,} = {100*d.ketat.mean():.2f}% | gagal nama {(d.semua & ~d.nama_ok).sum():,} | lintas-kec {(d.semua & d.lintas_kec).sum():,}")
r[['id2005', 'unit', 'semua', 'nama_ok', 'lintas_kec', 'ketat']].to_parquet(f"{T}/audit_desa2005_{V}.parquet")
