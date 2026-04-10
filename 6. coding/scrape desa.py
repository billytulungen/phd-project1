#!/usr/bin/env python3
"""
Scrape kode wilayah BPS–Kemendagri untuk seluruh Indonesia
Periode default: 2024 Semester 1 (BPS) – 2022 (Kemendagri)
"""

import requests, csv, time, sys
import pandas as pd
from tqdm import tqdm

# ---------------------------
# Parameter pokok
# ---------------------------
PERIODE   = "2024_1.2022"         # ganti jika perlu
BASES     = [
    "https://sig.bps.go.id/rest-bridging/getwilayah",   # utama
    "https://sig.bps.go.id/rest-drop-down/getwilayah"   # fallback
]
HEADERS   = {"User-Agent": "kode-wilayah-scraper/1.0"}
THROTTLE  = 0.05                  # detik jeda antarpanggilan

# ---------------------------
# Fungsi pemanggil API dgn fallback
# ---------------------------
def fetch(level: str, parent: str = "0") -> list[dict]:
    params = {"level": level, "parent": parent, "periode_merge": PERIODE}
    for url in BASES:
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=30)
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            continue
    raise RuntimeError(f"Gagal fetch {level}-{parent}")

# ---------------------------
# Loop hierarki wilayah
# ---------------------------
rows = []

print(f"⏳ Mengambil data periode: {PERIODE}")
provinsi = fetch("provinsi", "0")

for prov in tqdm(provinsi, desc="Provinsi"):
    kabupaten = fetch("kabupaten", prov["kode_bps"])
    for kab in kabupaten:
        kecamatan = fetch("kecamatan", kab["kode_bps"])
        for kec in kecamatan:
            desa = fetch("desa", kec["kode_bps"])
            for d in desa:
                rows.append({
                    # ---- Desa ----
                    "kode_bps_desa":   d["kode_bps"],
                    "nama_bps_desa":   d["nama_bps"],
                    "kode_dagri_desa": d["kode_dagri"],
                    "nama_dagri_desa": d["nama_dagri"],
                    # ---- Induk Kecamatan ----
                    "kode_bps_kec":    kec["kode_bps"],
                    "nama_bps_kec":    kec["nama_bps"],
                    # ---- Induk Kabupaten ----
                    "kode_bps_kab":    kab["kode_bps"],
                    "nama_bps_kab":    kab["nama_bps"],
                    # ---- Induk Provinsi ----
                    "kode_bps_prov":   prov["kode_bps"],
                    "nama_bps_prov":   prov["nama_bps"],
                })
            time.sleep(THROTTLE)
        time.sleep(THROTTLE)
    time.sleep(THROTTLE)

print(f"✅ Selesai — {len(rows):,} baris desa")

# ---------------------------
# Simpan output
# ---------------------------
df = pd.DataFrame(rows)

csv_file   = f"kode_wilayah_{PERIODE}.csv"
stata_file = f"kode_wilayah_{PERIODE}.dta"

df.to_csv(csv_file, index=False, encoding="utf-8")
try:
    df.to_stata(stata_file, write_index=False, version=118)  # Stata 13
except Exception as e:
    print(f"⚠️  Gagal ekspor .dta: {e}")

print(f"📂 CSV  tersimpan: {csv_file}")
print(f"📂 DTA  tersimpan: {stata_file} (jika tanpa error)")
