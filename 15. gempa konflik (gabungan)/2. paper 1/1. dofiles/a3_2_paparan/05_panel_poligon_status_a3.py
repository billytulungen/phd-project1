"""05_panel_poligon_status_a3.py (written 2026-10-02 from ad hoc code of the 30 Sep 17:10 and 17:15 sessions)

Polygon-panel status of every PODES 2005 survey village: traced in all 7 waves (semua), has a polygon from
the BPS 2014/2011 map (poly), both (panel), plus the KRB status of its unit (in_sample = KRB class 3/4).

Input : 4. cleandata/kualitas_desa2005_a3.csv (33_export_a3.py)
        3. temp/trace2005/unit_poly_status_a3.csv (32_unit_polygons.py)
        3. temp/trace2005/krb_flag_unitpoly_a3.csv (04b_krb_unitpoly_a3.py)
Output: 3. temp/trace2005/panel_poligon_status_a3.csv -> read by 06_satuan_salah_prov_a3.py, 34_orphan_parents.py
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import pandas as pd

T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
CD = "/Users/billytulungen/PhD Project/2. paper 1/4. cleandata"
q = pd.read_csv(f"{CD}/kualitas_desa2005_a3.csv", dtype=str)
st = pd.read_csv(f"{T}/unit_poly_status_a3.csv", dtype=str)
k = pd.read_csv(f"{T}/krb_flag_unitpoly_a3.csv", dtype={'unit_id2005': str})

q = q.merge(st, on='unit_id2005', how='left')
q['poly'] = q.sumber.isin(['2014', '2011']); q['semua'] = q.semua == 'True'
q['panel'] = q.poly & q.semua
q = q.merge(k[['unit_id2005', 'in_sample', 'krb_kelas']], on='unit_id2005', how='left')

print(f"National: 2005 villages {len(q):,} | polygon panel {q.panel.sum():,} ({100*q.panel.mean():.2f}%) "
      f"= {q[q.panel].unit_id2005.nunique():,} units")
d = q[q.in_sample == 1]
print(f"KRB (unit polygon): 2005 villages {len(d):,} | balanced polygon panel {d.panel.sum():,} ({100*d.panel.mean():.2f}%) "
      f"= {d[d.panel].unit_id2005.nunique():,} units")
print('  chain evidence:', d[d.panel].bukti.value_counts().to_dict())
u = k[k.in_sample == 1]; print('KRB units:', len(u), ' traced in 7 waves:', u.unit_id2005.isin(q[q.panel].unit_id2005).sum())
q.to_csv(f"{T}/panel_poligon_status_a3.csv", index=False)
