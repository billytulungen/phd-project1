import os, glob

# ───── Merging Raster  ────────────────────────────────────────────────────
FOLDER_RASTER = '/Users/ekaprisytiawagiu/Downloads/phd project/00. gis/earthquake/output raster'
OUTPUT_RASTER = '/Users/ekaprisytiawagiu/Downloads/phd project/00. gis/earthquake/output raster/INDONESIA.tif'

raster_files = glob.glob(os.path.join(FOLDER_RASTER, '*.tif'))

import processing
processing.run("gdal:merge", {
    'INPUT'       : raster_files,
    'PCT'         : False,
    'SEPARATE'    : False,
    'NODATA_INPUT': 0,
    'NODATA'      : 0,
    'DATA_TYPE'   : 5,   # UInt16
    'OUTPUT'      : OUTPUT_RASTER
})
print("✓ Semua raster berhasil digabung.")