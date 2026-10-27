"""04_build_panel_sample_rules.py (2026-10-03)
Inputs for checking the complete-children rule of 34_orphan_parents.py (robustness, read by 54_*.do).

1. Relaxed panel: same construction as 02_build_panel.py, but units whose split villages could not all be
   located are kept. Units dropped because their polygon falls in the wrong province stay out, since their
   exposure would be measured on the wrong area.
2. Unit-wave outcomes for every traced KRB unit with a polygon, kept or dropped, with a flag for the main
   panel. Used to compare pre-exposure conflict of dropped and kept units.

Input : 4. cleandata/crosswalk_trace2005_a3.csv, panel_poligon_status_lengkap_a3.csv, panel_poly2005_a3.dta
        3. temp/trace2005/raw_outcomes.parquet, satuan_tidak_lengkap_a3.csv
Output: 4. cleandata/panel_poly2005_a3_relaxed.dta, 3. temp/trace2005/sample_rule_units_a3.dta
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import pandas as pd
R0 = "/Users/billytulungen/PhD Project/2. paper 1"
T = f"{R0}/3. temp/trace2005"
CD = f"{R0}/4. cleandata"
WAVES = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
Y = ['gate', 'any', 'theft', 'robbery', 'assault']
REN = {'unit_id2005': 'id_parent_2005', 'gate': 'conflict_gate', 'any': 'conflict_any', 'theft': 'crime_theft',
       'robbery': 'crime_robbery', 'assault': 'crime_assault'}

# unit-wave outcomes, same rule as 02_build_panel.py: max over members, missing if any member is missing
C = pd.read_csv(f"{CD}/crosswalk_trace2005_a3.csv", dtype=str)
O = pd.read_parquet(f"{T}/raw_outcomes.parquet")
C['k'] = C.id_raw.str.zfill(10)
m = C.merge(O.rename(columns={'id': 'k'}), on=['wave', 'k'], how='left')
g = m.groupby(['unit_id2005', 'wave'])
P = g[Y].max().mask(m[Y].isna().groupby([m.unit_id2005, m.wave]).any()).reset_index()
P['n_anggota'] = g.size().values

S = pd.read_csv(f"{CD}/panel_poligon_status_lengkap_a3.csv", dtype=str)
S['panel_b'] = S.panel.eq('True'); S['lengkap_b'] = S.lengkap.eq('True')
S['krb'] = pd.to_numeric(S.in_sample, errors='coerce').eq(1)
u = S.groupby('unit_id2005').agg(panel=('panel_b', 'all'), lengkap=('lengkap_b', 'all'), krb=('krb', 'max'),
                                 n05=('id2005', 'size')).reset_index()
inc = pd.read_csv(f"{T}/satuan_tidak_lengkap_a3.csv", dtype=str)
wrongprov = set(inc[inc.cara.fillna('').str.contains('poligon_salah_prov')].unit_id2005)
main = set(pd.read_stata(f"{CD}/panel_poly2005_a3.dta", columns=['id_parent_2005']).id_parent_2005)

base = u[u.panel & u.krb]
relaxed = set(base[~base.unit_id2005.isin(wrongprov)].unit_id2005)
print('traced KRB units with polygon:', len(base), '| main panel:', len(main & set(base.unit_id2005)),
      '| relaxed candidates (wrong-province polygons excluded):', len(relaxed))

def finish(D):
    D = D.copy()
    D['wave_num'] = D.wave.map({w: i + 2 for i, w in enumerate(WAVES)}).astype(int)
    D['year_podes'] = D.wave.astype(int)
    D['prov2'] = D.unit_id2005.str[:2]; D['kab4'] = D.unit_id2005.str[:4]
    D = D.merge(u[['unit_id2005', 'n05']], on='unit_id2005', how='left')
    D['n05'] = D.n05.astype(int); D['n_anggota'] = D.n_anggota.astype(int)
    return D.drop(columns=['wave']).rename(columns=REN)

# 1. relaxed panel: gate observed in all 7 waves
R = P[P.unit_id2005.isin(relaxed)]
nw = R.dropna(subset=['gate']).groupby('unit_id2005').wave.nunique()
bal = set(nw[nw == 7].index)
R = R[R.unit_id2005.isin(bal)]
assert len(R) == 7 * len(bal)
R = finish(R).sort_values(['id_parent_2005', 'wave_num'])
assert main <= set(R.id_parent_2005), 'main panel must be a subset of the relaxed panel'
R.to_stata(f"{CD}/panel_poly2005_a3_relaxed.dta", write_index=False, version=118)
print('relaxed panel: units', len(bal), '| rows', len(R), '| added to main:', len(bal - main))

# 2. all traced KRB units, long, with the main-panel flag
A = finish(P[P.unit_id2005.isin(set(base.unit_id2005))])
A['in_main'] = A.id_parent_2005.isin(main).astype(int)
A['wrong_prov'] = A.id_parent_2005.isin(wrongprov).astype(int)
A.to_stata(f"{T}/sample_rule_units_a3.dta", write_index=False, version=118)
d = A.drop_duplicates('id_parent_2005')
print('unit file: units', len(d), '| in main', int(d.in_main.sum()), '| dropped', int((d.in_main == 0).sum()),
      '| of which wrong-province polygon', int(d.wrong_prov.sum()))
