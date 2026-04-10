import processing
# ───── Agregasi desa ke kecamatan  ────────────────────────────────────────────────────
src  = "/folder/batas_desa_fixed.gpkg"     # hasil Fix Geometries
out  = "/folder/kecamatan.shp"             # boleh .gpkg juga

processing.run("native:dissolve", {
    'INPUT':  src,
    'FIELD':  ['KDCPUM'],
    'OUTPUT': out
})

print("✓  Layer kecamatan disimpan di", out)
