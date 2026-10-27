"""06_satuan_salah_prov_a3.py (written 2026-10-02 from ad hoc code of the 30 Sep 20:37 session)

Validates unit polygon locations: each unit's representative point must fall in the same province as its
2005 village code according to the RBI village boundary map. Split provinces are mapped to their parent (65->64,
76->73, Papua 91-97 as one group). Mismatched units are recorded; 34_orphan_parents.py
drops them from the panel.

Input : 4. cleandata/peta_satuan_a3.gpkg (32b_peta_satuan_a3.py)
        3. temp/trace2005/panel_poligon_status_a3.csv (05_panel_poligon_status_a3.py)
        RBI batas_desa.gpkg on drive BILLY
Output: 3. temp/trace2005/satuan_poligon_salah_prov_a3.csv (unit_id2005, KDPPUM, KDPKAB, sumber)
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import warnings; warnings.filterwarnings('ignore')
import geopandas as gpd, pandas as pd

T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
CD = "/Users/billytulungen/PhD Project/2. paper 1/4. cleandata"
RBI = "/Volumes/BILLY/PhD-Archive/0. dataset/gis/batas wilayah/batas desa/batas_desa.gpkg"

R = gpd.read_file(RBI, columns=['KDPPUM', 'KDPKAB']).to_crs(4326)
def grp(p):
    """Province group of a code; split provinces map to their parent, Papua 91-97 to one group (93 added 2026-10-03)."""
    # lstrip: two Paberiwai units have 8/9-digit 2005 codes padded to 0053020309 / 0530203010
    p = str(p).lstrip('0')[:2]
    return {'65': '64', '76': '73', '91': '9x', '92': '9x', '93': '9x', '94': '9x', '95': '9x', '96': '9x', '97': '9x'}.get(p, p)

U = gpd.read_file(f"{CD}/peta_satuan_a3.gpkg"); pt = U.copy(); pt['geometry'] = U.representative_point()
J = gpd.sjoin(pt, R, predicate='within'); J = J[~J.index.duplicated()]
J['ok'] = J.unit_id2005.map(grp) == J.KDPPUM.map(grp)
print('units with polygon', len(U), 'points inside RBI', len(J), ' province match', J.ok.mean().round(4), ' mismatch', (~J.ok).sum())
print(J[~J.ok].sumber.value_counts().to_dict())
assert J.ok.mean() > 0.95, f"province match only {J.ok.mean():.1%}: check grp() or the inputs before dropping units"
st = pd.read_csv(f"{T}/panel_poligon_status_a3.csv", dtype=str); bad = set(J[~J.ok].unit_id2005)
k = st[pd.to_numeric(st.in_sample, errors='coerce').eq(1)]
print('KRB units affected', k[k.unit_id2005.isin(bad)].unit_id2005.nunique())
J[~J.ok][['unit_id2005', 'KDPPUM', 'KDPKAB', 'sumber']].to_csv(f"{T}/satuan_poligon_salah_prov_a3.csv", index=False)
