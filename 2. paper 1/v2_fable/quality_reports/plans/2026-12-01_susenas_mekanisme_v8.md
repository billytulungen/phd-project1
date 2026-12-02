# Rencana: uji mekanisme dengan SUSENAS ber-ID desa, spesifikasi v8 (TWFE)

## Tujuan
Menguji cerita biaya peluang, rekonstruksi, dan bantuan dengan data rumah tangga SUSENAS Maret 2012–2025, yang punya ID desa. Ketiga cerita ini tidak bisa diuji dengan PODES karena PODES tidak punya pendapatan atau pekerjaan. Semua estimasi memakai TWFE v8 (D165); tidak ada recentering (D173).

## Yang sudah ada
- **Agregat `s01_susenas_satuan_tahun.parquet`** (D86a), unit × tahun 2012–2025, berisi:
  - lexp (log pengeluaran per kapita) dan food_share;
  - kerja_share dan tani_share;
  - bs_* (bantuan sosial);
  - atap_rapuh, lantai_tanah, rumah_milik;
  - migran_kab_share;
  - korban_any (korban kejahatan);
  - bencana_alami.
- **Ekstrak mentah lokal** sudah dihapus (perintah `hapus`).
- **q20** memakai desain recentering, jadi tidak dipakai lagi.

## Tahap A (tanpa unduhan)
1. **q50a: stok guncangan pada tanggal survei SUSENAS.**
   - Rantai q31/q06 dijalankan dengan tanggal evaluasi 1 Maret setiap tahun 2012–2025.
   - Untuk 2012–2014, ikuti rata-rata empat tanggal kuartalan seperti q20/PAP v5.
   - Keluarannya G_MMI_SM dan G_PGA_SM per satuan 2011 × tahun.
   - Gerbang: pada tanggal mulai pencacahan PODES, hasilnya harus sama dengan q17.
2. **q50: TWFE v8.**
   - Model: y_it (rata-rata satuan-tahun SUSENAS) pada Gs.
   - Efek tetap satuan dan provinsi × tahun, dengan kontrol ln penduduk 2010 × tahun.
   - Sampel: sp2010; PU040 utama, PU025 pendamping; indeks 10 dan 9.
   - SE klaster kabupaten (bintang) dan kecamatan.
   - Panel tidak seimbang, karena sampel desa SUSENAS berganti tiap tahun.
3. **Prediksi**, ditulis di D186 sebelum hasil:

   | Cerita | lexp | kerja_share | Konstruksi (tahap B) | bs_* | Lainnya |
   |---|---|---|---|---|---|
   | Biaya peluang | turun | turun | — | — | — |
   | Rekonstruksi | naik/tetap | — | naik | — | — |
   | Bantuan | — | — | — | naik | — |
   | Kerusakan | — | — | — | — | atap_rapuh / lantai_tanah naik |
   | Kejahatan individu | — | — | — | — | korban_any tetap |

   Cerita kapasitas aksi kolektif tidak punya ukuran langsung di SUSENAS Kor.
4. **Aturan baca.** Tanda dan CI di sel terkunci (PU040, indeks 10, provinsi × tahun, klaster kabupaten). Semua hasil dilaporkan apa pun arahnya.

## Tahap B (perlu izin unduhan)
5. **Pangsa pekerja konstruksi** (KBLI seksi F), dari variabel sektor pekerjaan utama.
   - Ini variabel yang sama dengan tani_share; kode konstruksi berbeda per tahun dan akan diverifikasi dari label nilai.
   - Butuh ekstraksi ulang dari Drive, mengikuti aturan s01: satu berkas disalin dengan `rclone copyto` ke `3. temp`, dibaca kolomnya, lalu langsung dihapus.
   - Berkasnya:
     - 2012m–2023m.dta, sekitar 21 GB total (terbesar 2020m.dta, 5,0 GB);
     - Susenas 2024.zip (615 MB);
     - SUSENAS 2025 (406 MB).
   - Ruang disk dicek sebelum setiap salinan.

## Keluaran
- Agregat saja; tanpa ID desa: `5. output/tables/q50/`.
- Satu paragraf pada cerita "Lower incomes" dan "A contest over relief" di bagian Mechanisms naskah.
- Satu tabel lampiran.

## Risiko
- Sampel SUSENAS per desa kecil, dan desa tidak disurvei setiap tahun. Variasi di dalam satuan hanya berasal dari satuan yang tersurvei berulang, jadi estimasinya bisa tidak presisi.
- Stok guncangan perlu dibangun ulang; gerbang ke q17 wajib lolos.
- Hasilnya juga bisa bergantung pada Sulawesi Tengah, sehingga perlu dilaporkan bersama uji tanpa Sulteng.
