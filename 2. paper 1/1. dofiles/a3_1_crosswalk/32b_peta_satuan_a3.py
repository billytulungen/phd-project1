"""32b_peta_satuan_a3.py (written 2026-10-02 from ad hoc code of the 30 Sep 17:10 session)

Publishes the unit polygons from 32_unit_polygons.py as the a3 unit map keyed on unit_id2005.

Input : 3. temp/trace2005/unit_polygons_a3.gpkg (columns unit, sumber)
Output: 4. cleandata/peta_satuan_a3.gpkg, layer peta_satuan_a3 (unit_id2005, sumber)
          -> read by 04a/04b_*_unitpoly_a3.py, 06_satuan_salah_prov_a3.py, 34_orphan_parents.py, 03_raw_mech_cov.py
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import geopandas as gpd

T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
CD = "/Users/billytulungen/PhD Project/2. paper 1/4. cleandata"
U = gpd.read_file(f"{T}/unit_polygons_a3.gpkg").rename(columns={'unit': 'unit_id2005'})
assert U.unit_id2005.is_unique and U.unit_id2005.str.len().eq(10).all()
U.to_file(f"{CD}/peta_satuan_a3.gpkg", layer='peta_satuan_a3', driver='GPKG')
print('unit polygons', len(U), '| key length', U.unit_id2005.str.len().value_counts().to_dict(),
      '| source', U.sumber.value_counts().to_dict())
