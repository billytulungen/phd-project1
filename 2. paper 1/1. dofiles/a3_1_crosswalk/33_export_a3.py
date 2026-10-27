"""33_export_a3.py (2026-09-30) Export a3 outputs from the 30 parquet files (source of truth). Unit key = smallest 2005
village code in the unit, zfill(10) (two malformed 9/8-digit 2005 survey codes in Paberiwai become 0530203010/0053020309; unique)."""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import pandas as pd
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
CD = "/Users/billytulungen/PhD Project/2. paper 1/4. cleandata"
r = pd.read_parquet(f"{T}/trace2005_result_a3.parquet"); ru = pd.read_parquet(f"{T}/raw_to_unit_a3.parquet")
L = pd.read_parquet(f"{T}/assign_links_a3.parquet"); A = pd.read_parquet(f"{T}/audit_rantai_a3.parquet")
lab = r.groupby('unit').id2005.min().str.zfill(10)
ru['unit_id2005'] = ru.unit.map(lab)
inf = L[['t', 'b', 'jenis', 'tg']].rename(columns={'t': 'wave', 'b': 'id'}).drop_duplicates(['wave', 'id'])
cw = ru.dropna(subset=['unit_id2005']).merge(inf, on=['wave', 'id'], how='left')
cw.loc[cw.wave == '2005', 'jenis'] = 'basis'
cw = cw.rename(columns={'id': 'id_raw', 'tg': 'tingkat'})[['wave', 'id_raw', 'unit_id2005', 'jenis', 'tingkat']]
cw.to_csv(f"{CD}/crosswalk_trace2005_a3.csv", index=False)
q = r.merge(A[['id2005', 'bukti']], on='id2005'); q['unit_id2005'] = q.unit.map(lab); q['id2005_z'] = q.id2005.str.zfill(10)
q.drop(columns='unit').to_csv(f"{CD}/kualitas_desa2005_a3.csv", index=False)
assert cw.unit_id2005.str.len().eq(10).all()
print('crosswalk', len(cw), ' units', cw.unit_id2005.nunique(), ' one key per internal unit:', r.unit.nunique() == lab.nunique())
