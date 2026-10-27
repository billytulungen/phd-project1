"""02_build_panel.py (2026-09-30)
Analysis panel on the reconstructed 2005 village polygons (crosswalk_trace2005_a3).
Unit = unit_id2005. Unit-wave outcome = maximum over the unit's raw member villages in that wave; if any one
member is missing, the unit outcome is missing.
Sample: units traced in all 7 waves with a polygon (panel == True); complete (34_orphan_parents.py: one untraced
child/split village -> parent dropped; polygon not from the BPS 2011 map and correct province); KRB (in_sample == 1);
gate observed in all 7 waves.
West Sumatra nagari 2011: all outcomes from the nagari and jorong files (01_raw_outcomes.py, since 2026-10-04).
never_split = 1 if the unit has exactly one raw member village in every wave: the max over several members is
mechanically higher, so estimates on never-split units check that village splitting does not drive the results.
Output: 4. cleandata/panel_poly2005_a3.dta, 3. temp/trace2005/panel_poly2005_a3_qa.txt
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import pandas as pd
R0 = "/Users/billytulungen/PhD Project/2. paper 1"
T = f"{R0}/3. temp/trace2005"
CD = f"{R0}/4. cleandata"
WAVES = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
qa = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); qa.append(s)

C = pd.read_csv(f"{CD}/crosswalk_trace2005_a3.csv", dtype=str)
O = pd.read_parquet(f"{T}/raw_outcomes.parquet")
C['k'] = C.id_raw.str.zfill(10)   # 2 Paberiwai 2005 codes are unpadded in the crosswalk; raw outcomes are keyed zfill(10)
m = C.merge(O.rename(columns={'id': 'k'}), on=['wave', 'k'], how='left', indicator=True)
log('crosswalk rows', len(C), '| with outcome', (m._merge == 'both').sum(), '| without outcome', (m._merge == 'left_only').sum())
# documented exception: 2 Paberiwai 2005 villages share raw code 5302030010 in podes05 (outcomes cannot be separated);
# their units (0530203010, 0053020309) are already dropped as wrong-province polygons -> outcome left missing
assert set(m[m._merge == 'left_only'].unit_id2005) <= {'0530203010', '0053020309'}
Y = ['gate', 'any', 'warga', 'desa', 'suku', 'vs_security', 'vs_govt', 'students', 'other', 'theft', 'theft_broad', 'robbery', 'assault']
g = m.groupby(['unit_id2005', 'wave'])
P = g[Y].max()
miss = m[Y].isna().groupby([m.unit_id2005, m.wave]).any()
P = P.mask(miss).reset_index()
P['n_anggota'] = g.size().values
log('unit-waves', len(P), '| units', P.unit_id2005.nunique())

S = pd.read_csv(f"{CD}/panel_poligon_status_lengkap_a3.csv", dtype=str)
S['panel_b'] = S.panel.eq('True'); S['lengkap_b'] = S.lengkap.eq('True')
S['krb'] = pd.to_numeric(S.in_sample, errors='coerce').eq(1)
u = S.groupby('unit_id2005').agg(panel=('panel_b', 'all'), lengkap=('lengkap_b', 'all'), krb=('krb', 'max'),
                                 n05=('id2005', 'size')).reset_index()
log('units in status file:', len(u), '| panel+polygon', u.panel.sum(), '| + complete', (u.panel & u.lengkap).sum(),
    '| + KRB', (u.panel & u.lengkap & u.krb).sum())
keep = set(u[u.panel & u.lengkap & u.krb].unit_id2005)
P = P[P.unit_id2005.isin(keep)]
nw = P.dropna(subset=['gate']).groupby('unit_id2005').wave.nunique()
bal = set(nw[nw == 7].index)
log('complete KRB units:', len(keep), '| gate observed in all 7 waves:', len(bal), f'({100*len(bal)/max(len(keep),1):.2f}%)')
P = P[P.unit_id2005.isin(bal)].copy()
assert len(P) == 7 * len(bal)
P['wave_num'] = P.wave.map({w: i + 2 for i, w in enumerate(WAVES)}).astype(int)
P['year_podes'] = P.wave.astype(int)
P['prov2'] = P.unit_id2005.str[:2]
P['kab4'] = P.unit_id2005.str[:4]
P = P.merge(u[['unit_id2005', 'n05']], on='unit_id2005', how='left')
P = P.rename(columns={'unit_id2005': 'id_parent_2005', 'gate': 'conflict_gate', 'any': 'conflict_any', 'warga': 'conflict_warga', 'desa': 'conflict_desa', 'suku': 'conflict_suku', 'vs_security': 'conflict_vs_security', 'vs_govt': 'conflict_vs_govt',
                      'students': 'conflict_students', 'other': 'conflict_other', 'theft': 'crime_theft', 'theft_broad': 'crime_theft_broad',
                      'robbery': 'crime_robbery', 'assault': 'crime_assault'})
P['never_split'] = (P.groupby('id_parent_2005').n_anggota.transform('max') == 1).astype(int)
log('never-split units:', int(P.drop_duplicates('id_parent_2005').never_split.sum()), 'of', P.id_parent_2005.nunique())
for v in ['conflict_gate', 'conflict_any', 'conflict_warga', 'conflict_desa', 'conflict_suku', 'conflict_vs_security', 'conflict_vs_govt', 'conflict_students', 'conflict_other', 'crime_theft', 'crime_theft_broad', 'crime_robbery', 'crime_assault']:
    log(f'{v}: mean by wave', P.groupby('wave')[v].mean().round(4).to_dict(), '| missing', int(P[v].isna().sum()))
d1 = P.drop_duplicates('id_parent_2005')
log('2005 villages covered:', int(d1.n05.sum()), '| merged units (>1 2005 village):', int((d1.n05 > 1).sum()))
P = P.drop(columns=['wave']).sort_values(['id_parent_2005', 'wave_num'])
P['n05'] = P.n05.astype(int); P['n_anggota'] = P.n_anggota.astype(int)
P.to_stata(f"{R0}/4. cleandata/panel_poly2005_a3.dta", write_index=False, version=118)
open(f"{T}/panel_poly2005_a3_qa.txt", 'w').write('\n'.join(qa) + '\n')
log('saved 4. cleandata/panel_poly2005_a3.dta, rows', len(P))
