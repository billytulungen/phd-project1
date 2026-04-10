import os
import csv
import numpy as np
from qgis.core import (
    QgsRasterLayer,
    QgsVectorLayer,
    QgsProject,
    QgsCoordinateTransformContext,
    QgsField,
    QgsFeature,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsCoordinateTransformContext
)
from qgis.PyQt.QtCore import QVariant
from qgis.analysis import QgsZonalStatistics

# ================================
# 🔧 KONFIGURASI
# ================================
root_dir = "/Users/billytulungen/Downloads/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure"
vector_desa_path = "/Users/billytulungen/Downloads/PhD Project/0. dataset/gis/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp"
output_dir = "/Users/billytulungen/Downloads/PhD Project/0. dataset/gis/gempa bumi/output_mmi_simplified"
output_filename = "Panel_Data_MMI_Desa_Gabungan.csv" # Nama file output gabungan

os.makedirs(output_dir, exist_ok=True)

# List global untuk menampung semua data (Panel Data)
final_panel_data = []

print("🚀 Memulai konstruksi paparan gempa (Mode: GABUNGAN / PANEL DATA)...")

# ================================
# 📋 FUNGSI BANTUAN
# ================================

def get_zonal_stats_native(vector_layer, raster_path, prefix="tmp_"):
    """Menghitung statistik zonal rata-rata."""
    raster_layer = QgsRasterLayer(raster_path, "temp_raster")
    if not raster_layer.isValid():
        return {}

    zone_stats = QgsZonalStatistics(
        vector_layer,        
        raster_layer,        
        prefix,              
        1,                   
        QgsZonalStatistics.Mean
    )
    
    result_code = zone_stats.calculateStatistics(None)
    
    if result_code != 0:
        return {}

    results = {}
    field_name = f"{prefix}mean"
    idx = vector_layer.fields().lookupField(field_name)
    
    if idx == -1:
        return {}

    for feature in vector_layer.getFeatures():
        val = feature.attributes()[idx]
        if val == list or val is None:
            val = 0.0
        
        if val > 0:
            results[feature.id()] = float(val)

    # Bersihkan field temporary
    vector_layer.dataProvider().deleteAttributes([idx])
    vector_layer.updateFields()
    
    return results

def process_year(year_dir, year, master_vector_path):
    print(f"\n{'='*60}")
    print(f"🏡 TAHUN {year}: Persiapan Data")
    print(f"{'='*60}")

    # 1. Cek Event
    event_dirs = [d for d in os.listdir(year_dir) if os.path.isdir(os.path.join(year_dir, d))]
    
    if not event_dirs:
        print("⚠️ Tidak ada event tahun ini.")
        return False

    # Cari raster valid untuk referensi CRS
    target_crs = None
    ref_raster_path = None
    
    for event in event_dirs:
        chk_path = os.path.join(year_dir, event, "mmi_mean.flt")
        if os.path.exists(chk_path):
            tmp_rl = QgsRasterLayer(chk_path, "crs_checker")
            if tmp_rl.isValid():
                target_crs = tmp_rl.crs()
                ref_raster_path = chk_path
                break
    
    if target_crs is None:
        print("❌ Tidak ditemukan raster valid. Skip tahun ini.")
        return False

    # 2. Load Vektor
    master_layer = QgsVectorLayer(master_vector_path, "master", "ogr")
    if not master_layer.isValid():
        return False
    
    source_crs = master_layer.crs()
    need_transform = source_crs != target_crs
    xform = QgsCoordinateTransform(source_crs, target_crs, QgsProject.instance()) if need_transform else None
    
    # 3. Buat Memory Layer
    uri = "Polygon?crs=" + target_crs.authid()
    village_layer = QgsVectorLayer(uri, f"Desa_{year}", "memory")
    village_layer_data = village_layer.dataProvider()
    
    # Copy Fields
    village_layer_data.addAttributes(master_layer.fields())
    village_layer.updateFields()
    
    # Copy Features
    feats = []
    for feat in master_layer.getFeatures():
        new_feat = QgsFeature(village_layer.fields())
        geom = feat.geometry()
        if xform:
            geom.transform(xform)
        new_feat.setGeometry(geom)
        new_feat.setAttributes(feat.attributes())
        feats.append(new_feat)
    
    village_layer_data.addFeatures(feats)
    
    # 4. Analisis Event
    memory_feature_ids = [f.id() for f in village_layer.getFeatures()]
    village_mmi_collection = {fid: [] for fid in memory_feature_ids}
    
    for event_idx, event in enumerate(event_dirs, 1):
        raster_path = os.path.join(year_dir, event, "mmi_mean.flt")
        if not os.path.exists(raster_path): continue

        event_results = get_zonal_stats_native(village_layer, raster_path)
        if not event_results: continue
            
        for vid, val in event_results.items():
            if val > 0:
                village_mmi_collection[vid].append(val)

    # 5. Agregasi ke Memory Layer
    village_layer_data.addAttributes([
        QgsField("MMI_max", QVariant.Double, len=10, prec=4),
        QgsField("n_event", QVariant.Int)
    ])
    village_layer.updateFields()

    updates = {} 
    mmi_max_idx = village_layer.fields().lookupField("MMI_max")
    n_event_idx = village_layer.fields().lookupField("n_event")

    stat_max_mmi_list = []

    for vid in memory_feature_ids:
        mmi_list = village_mmi_collection.get(vid, [])
        if mmi_list:
            max_val = max(mmi_list)
            n_val = len(mmi_list)
            stat_max_mmi_list.append(max_val)
        else:
            max_val = 0.0
            n_val = 0
        
        updates[vid] = {
            mmi_max_idx: float(max_val),
            n_event_idx: int(n_val)
        }

    village_layer.startEditing()
    for fid, attrs in updates.items():
        for idx, val in attrs.items():
            village_layer.changeAttributeValue(fid, idx, val)
    village_layer.commitChanges()

    # 6. EXTRACT DATA KE LIST GLOBAL (Tanpa Save CSV disini)
    print(f"📥 Mengambil atribut data tahun {year}...")
    
    # Ambil nama field
    field_names = [field.name() for field in village_layer.fields()]
    
    count = 0
    for feature in village_layer.getFeatures():
        attrs = feature.attributes()
        # Buat dictionary row: Nama Kolom -> Nilai
        row_dict = dict(zip(field_names, attrs))
        
        # Tambahkan kolom TAHUN agar jadi Panel Data
        row_dict['TAHUN_DATA'] = year 
        
        final_panel_data.append(row_dict)
        count += 1

    # Info Akhir
    count_affected = len(stat_max_mmi_list)
    max_mmi_all = max(stat_max_mmi_list) if stat_max_mmi_list else 0
    print(f"   📈 Info Tahun {year}: Desa Diproses={count}, Terdampak={count_affected}, Max MMI={max_mmi_all:.4f}")
    
    return True

# ================================
# 🔁 LOOP UTAMA
# ================================
dekade_dirs = [os.path.join(root_dir, d) for d in os.listdir(root_dir) if os.path.isdir(os.path.join(root_dir, d))]
dekade_dirs.sort()

for dekade_path in dekade_dirs:
    try:
        tahun_candidates = sorted([int(d) for d in os.listdir(dekade_path) if d.isdigit() and os.path.isdir(os.path.join(dekade_path, d))])
    except: continue

    for year in tahun_candidates:
        year_dir = os.path.join(dekade_path, str(year))
        process_year(year_dir, year, vector_desa_path)

# ================================
# 💾 EXPORT FINAL (GABUNGAN)
# ================================
print(f"\n{'='*60}")
print("💾 MENYIMPAN DATA GABUNGAN (PANEL DATA)")
print(f"{'='*60}")

if final_panel_data:
    full_output_path = os.path.join(output_dir, output_filename)
    
    # Ambil keys (header) dari baris pertama, pastikan TAHUN_DATA ada di depan atau belakang
    field_header = list(final_panel_data[0].keys())
    
    # Pindahkan 'TAHUN_DATA' ke kolom pertama agar lebih rapi (opsional)
    if 'TAHUN_DATA' in field_header:
        field_header.insert(0, field_header.pop(field_header.index('TAHUN_DATA')))

    try:
        with open(full_output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=field_header)
            writer.writeheader()
            writer.writerows(final_panel_data)
            
        print(f"✅ SUKSES! File tersimpan di:\n   {full_output_path}")
        print(f"📊 Total Baris Data: {len(final_panel_data)}")
    except Exception as e:
        print(f"❌ Gagal menyimpan CSV: {e}")
else:
    print("⚠️ Tidak ada data yang berhasil diproses.")

print("\n✨ SELESAI!")