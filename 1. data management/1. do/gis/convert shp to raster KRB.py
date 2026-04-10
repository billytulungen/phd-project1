import os, glob, processing
from qgis.core import (
    QgsVectorLayer, QgsRasterLayer, QgsProject
)

# ───── 1. SET FOLDER  ────────────────────────────────────────────────────
FOLDER_ROOT = r'/Users/ekaprisytiawagiu/Downloads/phd project/00. gis/earthquake/kawasan rawan gempa'
FOLDER_OUT  = r'/Users/ekaprisytiawagiu/Downloads/phd project/00. gis/earthquake/output raster'
os.makedirs(FOLDER_OUT, exist_ok=True)

# ───── 2. EKSPRESI CASE → kelas_num  ─────────────────────────────────────
CASE_EXPR = (
    "CASE "
    "WHEN \"KELAS\" = 'Kawasan Rawan Bencana Gempabumi Sangat Rendah' THEN 1 "
    "WHEN \"KELAS\" = 'Kawasan Rawan Bencana Gempabumi Rendah' THEN 2 "
    "WHEN \"KELAS\" = 'Kawasan Rawan Bencana Gempabumi Menengah' THEN 3 "
    "WHEN \"KELAS\" = 'Kawasan Rawan Bencana Gempabumi Tinggi'  THEN 4 "
    "ELSE 0 END"
)

# ───── 3. LOOP SEMUA SHAPEFILE  ──────────────────────────────────────────
for shp in glob.glob(os.path.join(FOLDER_ROOT, '**', '*.shp'), recursive=True):
    name = os.path.splitext(os.path.basename(shp))[0]
    tif_out = os.path.join(FOLDER_OUT, f'{name}.tif')
    print(f'▶︎ {name}')

    # A. tambahkan kelas_num ke layer SEMENTARA
    fc_out = processing.run(
        'qgis:fieldcalculator',
        {
            'INPUT'      : shp,
            'FIELD_NAME' : 'kelas_num',
            'FIELD_TYPE' : 1,          # Integer 32-bit
            'NEW_FIELD'  : True,
            'FORMULA'    : CASE_EXPR,
            'OUTPUT'     : 'memory:'   # langsung layer-memory
        }
    )['OUTPUT']                        # ← path/obj layer sementara

    # B. rasterisasi layer-memory tsb.
    processing.run(
        'gdal:rasterize',
        {
            'INPUT'   : fc_out,        # <<< penting!
            'FIELD'   : 'kelas_num',
            'UNITS'   : 1,             # derajat (EPSG:4326)
            'WIDTH'   : 0.01,
            'HEIGHT'  : 0.01,
            'NODATA'  : 0,
            'OUTPUT'  : tif_out
        }
    )

    # C. (opsional) tampilkan di panel Layers
    QgsProject.instance().addMapLayer(QgsRasterLayer(tif_out, name))

print('✔  Semua shapefile selesai diraster.')
