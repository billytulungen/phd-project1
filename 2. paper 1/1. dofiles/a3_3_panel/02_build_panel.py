"""02_build_panel.py (2026-09-30)
Panel analisis di atas poligon desa 2005 hasil rekonstruksi (crosswalk_trace2005_a3).
Satuan = unit_id2005. Outcome satuan-gelombang = maksimum atas desa mentah anggota satuan di gelombang itu; bila satu
anggota saja kosong, outcome satuan kosong.
Sampel: satuan tertelusur 7 gelombang & berpoligon (panel == True); LENGKAP (34_orphan_parents.py: satu anak/pemekaran
tak tertelusur -> induk dibuang; poligon bukan peta BPS 2011 & provinsi benar); KRB (in_sample == 1); gate teramati 7 gelombang.
Nagari Sumbar 2011 hanya punya gate; conflict_any/theft satuan yang memuat nagari 2011 kosong di 2011.
Keluaran: 4. cleandata/panel_poly2005_a3.dta, 3. temp/trace2005/panel_poly2005_a3_qa.txt
"""
import pandas as pd
R0 = "/Users/billytulungen/PhD Project/2. paper 1"
T = f"{R0}/3. temp/trace2005"
WAVES = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
qa = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); qa.append(s)

C = pd.read_csv(f"{T}/crosswalk_trace2005_a3.csv", dtype=str)
O = pd.read_parquet(f"{T}/raw_outcomes.parquet")
C['k'] = C.id_raw.str.zfill(10)   # 2 kode 2005 Paberiwai tak berpadding di crosswalk; outcome mentah berkunci zfill(10)
m = C.merge(O.rename(columns={'id': 'k'}), on=['wave', 'k'], how='left', indicator=True)
log('crosswalk baris', len(C), '| cocok outcome', (m._merge == 'both').sum(), '| tanpa outcome', (m._merge == 'left_only').sum())
# pengecualian terdokumentasi: 2 desa 2005 Paberiwai berbagi kode mentah 5302030010 di podes05 (outcome tak bisa dipisah);
# satuannya (0530203010, 0053020309) sudah dibuang sebagai poligon salah provinsi -> outcome dibiarkan kosong
assert set(m[m._merge == 'left_only'].unit_id2005) <= {'0530203010', '0053020309'}
Y = ['gate', 'any', 'theft', 'robbery', 'assault']
g = m.groupby(['unit_id2005', 'wave'])
P = g[Y].max()
miss = m[Y].isna().groupby([m.unit_id2005, m.wave]).any()
P = P.mask(miss).reset_index()
P['n_anggota'] = g.size().values
log('satuan-gelombang', len(P), '| satuan', P.unit_id2005.nunique())

S = pd.read_csv(f"{T}/panel_poligon_status_lengkap_a3.csv", dtype=str)
S['panel_b'] = S.panel.eq('True'); S['lengkap_b'] = S.lengkap.eq('True')
S['krb'] = pd.to_numeric(S.in_sample, errors='coerce').eq(1)
u = S.groupby('unit_id2005').agg(panel=('panel_b', 'all'), lengkap=('lengkap_b', 'all'), krb=('krb', 'max'),
                                 n05=('id2005', 'size')).reset_index()
log('satuan di status:', len(u), '| panel+poligon', u.panel.sum(), '| + lengkap', (u.panel & u.lengkap).sum(),
    '| + KRB', (u.panel & u.lengkap & u.krb).sum())
keep = set(u[u.panel & u.lengkap & u.krb].unit_id2005)
P = P[P.unit_id2005.isin(keep)]
nw = P.dropna(subset=['gate']).groupby('unit_id2005').wave.nunique()
bal = set(nw[nw == 7].index)
log('satuan KRB lengkap:', len(keep), '| gate teramati di 7 gelombang:', len(bal), f'({100*len(bal)/max(len(keep),1):.2f}%)')
P = P[P.unit_id2005.isin(bal)].copy()
assert len(P) == 7 * len(bal)
P['wave_num'] = P.wave.map({w: i + 2 for i, w in enumerate(WAVES)}).astype(int)
P['year_podes'] = P.wave.astype(int)
P['prov2'] = P.unit_id2005.str[:2]
P['kab4'] = P.unit_id2005.str[:4]
P = P.merge(u[['unit_id2005', 'n05']], on='unit_id2005', how='left')
P = P.rename(columns={'unit_id2005': 'id_parent_2005', 'gate': 'conflict_gate', 'any': 'conflict_any', 'theft': 'crime_theft',
                      'robbery': 'crime_robbery', 'assault': 'crime_assault'})
for v in ['conflict_gate', 'conflict_any', 'crime_theft', 'crime_robbery', 'crime_assault']:
    log(f'{v}: rerata per gelombang', P.groupby('wave')[v].mean().round(4).to_dict(), '| kosong', int(P[v].isna().sum()))
d1 = P.drop_duplicates('id_parent_2005')
log('desa 2005 tercakup:', int(d1.n05.sum()), '| satuan gabungan (>1 desa 2005):', int((d1.n05 > 1).sum()))
P = P.drop(columns=['wave']).sort_values(['id_parent_2005', 'wave_num'])
P['n05'] = P.n05.astype(int); P['n_anggota'] = P.n_anggota.astype(int)
P.to_stata(f"{R0}/4. cleandata/panel_poly2005_a3.dta", write_index=False, version=118)
open(f"{T}/panel_poly2005_a3_qa.txt", 'w').write('\n'.join(qa) + '\n')
log('tersimpan: 4. cleandata/panel_poly2005_a3.dta baris', len(P))
