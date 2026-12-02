# Rencana: TWFE mekanisme dengan crosswalk menurut basis tahun (2005, 2011, 2014, 2018)

## Context

Billy (30 Nov 2026): "coba regresikan. kalau misalnya datanya ada di 2014, maka anda diminta buat crosswalk ke basis 2014. jadi beda dengan baseline 2011, atau 2005. dicoba semua kemungkinan".

**Masalahnya.** Semua analisis mekanisme sejauh ini (q25–q30) memakai satuan desa berbasis 2011 (q01). Butir yang baru ada sejak 2014 atau 2018 dibaca di satuan 2011, padahal desa yang dimekarkan sesudah 2011 dilebur kembali ke induk 2011-nya.

Satuan berbasis tahun pertama tersedianya butir punya dua keunggulan:
- satuannya lebih halus, sehingga datanya lebih banyak;
- definisinya sesuai dengan tahun mulai data.

Basis 2005 memperpanjang panel bagi butir yang sudah ada sejak 2005 (perkelahian massal, kejahatan inti).

**Tujuan.** Setiap luaran diestimasi di setiap basis yang mungkin, dengan spesifikasi yang sudah disepakati:
- TWFE biasa;
- indeks ShakeMap 9 dan 10;
- efek tetap F1, F3, F2;
- populasi PU 2010 digitasi v2 (≥ 0,40 g utama, ≥ 0,25 g pendamping), dengan semua desa sebagai pembanding;
- galat baku **klaster kecamatan** (keputusan Billy untuk analisis ini), dengan SE klaster kabupaten disimpan sebagai pembanding.

Hasilnya dilaporkan apa pun bentuknya. Statusnya eksploratif dan dicatat di log deviasi (D151) sebelum dijalankan.

## Pendekatan

### 1. `q31_paparan_desa_sm.py`: stok ShakeMap per desa 2011, tujuh gelombang

- Jalankan bagian atas `p82_ukuran_pusgen.py` seperti di `q06_indeks_bertahap_2011.py` (blok "p82 chain", `exec` dengan `S_INJ` berisi beberapa titik saja) untuk memperoleh katalog Mw `EM`, `ME["w_gmpe"]`, dan `EN`. Tidak ada kernel GMPE berat.
- Jalankan blok "ShakeMap-based kernels" dari q06 untuk mencocokkan gempa ShakeMap ke `EM`. Cara ini sama dengan yang dipakai `q23_kontrol_mu_pulau.py` (`Q6[Q6.index("# ShakeMap-based kernels"):...]`).
- Hitung stok per desa 2011 dari `4. cleandata/q04a_shakemap_desa_2011.parquet`:
  - G dan N untuk PGA_SM (`pga_mean/100`) dan MMI_SM (`max(0, mmi_mean − 5)`);
  - pada ketujuh tanggal awal pencacahan `p73_umum.WAVES` (2005, 2008, 2011, 2014, 2018, 2021, 2024);
  - bobot `2^(−umur/6)`, hanya gempa sejak 2000.
- **Gerbang C1:** stok desa diagregasi ke satuan 2011 dengan bobot luas q06 (bagian desa anggota; luas kosong → bobot sama). Hasilnya harus **sama persis** dengan `G_PGA_SM`/`G_MMI_SM` di `q17_indeks_semua.parquet` (|Δ| < 1e-9).
- Keluaran: `4. cleandata/q31_paparan_desa_sm.parquet` (code2011, wave, G_*, N_*, luas).

### 2. `q32_crosswalk_basis.py`: satuan untuk basis 2005, 2011, 2014, 2018

| Basis | Sumber satuan | Gelombang |
|---|---|---|
| 2005 | `crosswalk_cassidy_v3.parquet` (unit_id 2005, has_podes) | 2005–2024 |
| 2011 | `q01_crosswalk_2011.parquet` | 2011–2024 |
| 2014 | `partition()` dari `q01_crosswalk_2011.py` disalin, dengan daftar gelombang 2014–2024 dan silsilah `v3_kerja/cassidy_run/work/podes_05_25.dta` (kolom `id_podes2014…2024`) | 2014–2024 |
| 2018 | Sama, dengan daftar gelombang 2018–2024 | 2018–2024 |

Untuk setiap satuan:
- **Panel seimbang:** satuan harus punya rekaman di setiap gelombang sejak basisnya.
- **Desa 2011 anggota**, untuk paparan, populasi, dan kabupaten:
  - basis 2005 dan 2011: kode gelombang 2011 di satuan itu;
  - basis 2014 dan 2018: `id_podes2011` pada baris silsilah komponen yang sama. Kolom ini dibaca hanya untuk pemetaan, bukan untuk menautkan satuan.
- **Paparan satuan:** rata-rata stok desa 2011 anggota dengan bobot luas.
  - Aproksimasi untuk basis 2014 dan 2018: desa pecahan mewarisi nilai ShakeMap desa induk 2011-nya. ShakeMap beresolusi sekitar 1 km, sedangkan poligon desa 2014+ tidak tersedia.
  - Untuk basis 2011, nilainya harus identik dengan q17 (gerbang C2).
- **Populasi PU v2:** aturan mayoritas q12b (`q12b_digitasi_pu2010_presisi.py` baris 539–543) diterapkan pada desa 2011 anggota, memakai `q12b_hazard_pu2010_desa.parquet`. Untuk basis 2011, hasilnya harus mereproduksi `hz2_ge040`/`hz2_ge025` di `q12b_hazard_pu2010_satuan` (C3).
- **Provinsi, kabupaten, kecamatan:** modus kode 2011 desa anggota (7 digit untuk kecamatan). Batas 2011 dipakai agar kecamatan yang dimekarkan sesudah 2011 tidak mengubah klaster antarbasis.
- Keluaran: `4. cleandata/q32_crosswalk_basis.parquet` (basis, wave, code, unit_id) dan `q32_satuan_basis.parquet` (basis, unit_id, balanced, prov, kab, pu040, pu025, G per gelombang).
- Hanya kode dan agregat; tidak ada ID desa di tabel keluaran.

### 3. `q33_butir_desa.py`: semua butir tingkat desa, 2005–2024

Definisi disalin persis dari q25, q27, q28, lewat `02a_bersih_podes.load()` dan berkas bersih `podes_desa_gelombang`/`podes_desa_tambahan`.

| Butir | Gelombang |
|---|---|
| Perkelahian massal (gerbang R1301A/R1202a; aturan "ada di salah satu anggota" q01b) | 2005–2024 |
| Jenis perkelahian | 2008–2024 |
| Kejahatan: pencurian, pencurian dengan kekerasan, penganiayaan, pembakaran, pembunuhan, narkoba | 2005–2024 |
| Kejahatan: penipuan, perkosaan, perjudian | 2011–2024 |
| Keamanan, linmas, polisi, olahraga, koperasi, ibadah, TKI, SKTM | 2011–2024 |
| Inisiatif warga, kebiasaan gotong royong, ruang publik | 2014–2024 |
| Gotong royong mayoritas dan musibah, musyawarah, lembaga, 4G, HP | 2018–2024 |
| Ada sinyal, ada BTS | 2011–2024 |

Butir 2005/2008 selain perkelahian massal dan kejahatan inti **tidak** dibangun, karena rumusannya berbeda dan perlu audit kuesioner tersendiri. Ini dicatat sebagai keterbatasan.

Keluaran: `4. cleandata/q33_butir_desa.parquet` (terbatas; wave, code, butir).

### 4. `q34_twfe_basis.py`: estimasi semua kemungkinan

Untuk setiap basis, populasi (PU040, PU025, SEMUA), luaran, indeks (9, 10), dan efek tetap (F1 gelombang, F3 pulau × gelombang, F2 provinsi × gelombang):
- **Sampel:** satuan seimbang di basis itu, gelombang ≥ basis tempat luaran tersedia.
- **Agregasi luaran:** rata-rata anggota yang menjawab (×100 untuk biner), kecuali y yang memakai aturan q01b.
- **Paparan:** G per SD panel populasi pada basis itu.
- **Estimator:** demeaner bertahap dan `ols_cl` disalin dari `q25_mekanisme_twfe.py`.
- **Inferensi (keputusan Billy):** galat baku **klaster kecamatan** (CR1), dengan p dari t berderajat bebas G − 1 (G = jumlah kecamatan). SE klaster kabupaten tetap dihitung di kolom terpisah untuk gerbang dan perbandingan. Jumlah kecamatan dan kabupaten per sel dilaporkan.
- **Gerbang C4:** basis 2011 harus mereproduksi `q30_twfe.csv` untuk y dan `q25_v2/q27_v2/q28_v2` untuk butir yang sama: b persis (|Δb| < 1e-8), dan SE kabupaten persis (|Δ| < 1e-7).
- **Keluaran:**
  - `5. output/tables/q34/q34_hasil.csv` (semua sel);
  - ringkasan terkunci: indeks 10, F2, PU040, satu tabel luaran × basis, dengan jumlah satuan per basis;
  - `q34_cek.csv`.

### 5. Penyajian dan log

- **D151** (rencana, sebelum kode) dan **D151 hasil** di `quality_reports/log_deviasi_v3.md`. Isinya:
  - aproksimasi paparan untuk basis 2014 dan 2018;
  - catatan bahwa ShakeMap sebelum 2013 berupa rekonstruksi model (memori `project_mmi_provenance_20260815`), yang relevan untuk basis 2005;
  - catatan bahwa rumusan perkelahian 2005 berbeda (memori `project_gate_outcome_20260809`).
- Log sesi diperbarui.
- Ringkasan untuk Billy: tabel luaran × basis (koefisien, galat baku, jumlah satuan, tanda di semua sel), plus pembacaan apakah kesimpulan mekanisme berubah menurut basis.

## Berkas kritis (dibaca atau disalin, tidak diubah)

- `1. dofiles/q01_crosswalk_2011.py`: `partition()` (baris 131–153) dan pemberian ID satuan.
- `1. dofiles/q06_indeks_bertahap_2011.py`: rantai p82 (exec, `REPL`) dan blok "ShakeMap-based kernels" (bobot luas `mem_p.w`).
- `1. dofiles/q23_kontrol_mu_pulau.py`: pola menjalankan blok ShakeMap q06.
- `1. dofiles/q25_mekanisme_twfe.py`, `q27_gotong_royong.py`, `q28_sinyal_bts.py`: definisi butir, `demean()`, `ols_cl()`.
- `1. dofiles/q12b_digitasi_pu2010_presisi.py`: aturan mayoritas satuan (baris 539–543).
- `1. dofiles/p73_umum.py`: `WAVES`, `EN`, `T_MULAI`.

## Verifikasi

1. **C1:** stok desa yang diagregasi ke satuan 2011 = q17 G_PGA_SM/G_MMI_SM, persis.
2. **C2/C3:**
   - basis 2011 mereproduksi q01 (satuan, keseimbangan), q12b (PU040 = 7.545; PU025 = 31.125) dan stok q17;
   - basis 2014 dan 2018: setiap rekaman tepat di satu satuan, dan jumlah rekaman per gelombang = has_podes.
3. **C4:** basis 2011 mereproduksi q30 dan q25_v2/q27_v2/q28_v2 persis.
4. Setiap skrip dijalankan dengan `/Users/billytulungen/gis-env/bin/python3 -I`. Log dibaca (cari "FAILED", "Traceback"), jumlah satuan per basis dan cakupan luaran dicek, keluaran dipastikan ada.
5. RAM 8 GB: skrip dijalankan berurutan, satu per satu.

## Risiko

- **Silsilah Cassidy bisa menggabungkan desa secara berlebihan** pada basis 2014/2018. Dilaporkan: ukuran komponen terbesar dan jumlah satuan.
- **Aproksimasi paparan** untuk desa pecahan pasca-2011 bisa menghasilkan galat ukur klasik pada stok. Ditulis sebagai keterbatasan.
- **Basis 2005:** pra-periode panjang tetapi ShakeMap 2005–2012 berupa rekonstruksi model, dan rumusan perkelahian 2005 berbeda. Hasil basis 2005 diberi label pembanding.
- **Klaster kecamatan** lebih kecil daripada tingkat korelasi guncangan, karena satu gempa mengenai banyak kecamatan sekaligus. Galat baku kecamatan bisa lebih sempit daripada kabupaten, dan lebih mudah terlalu optimistis. Karena itu SE kabupaten selalu dilaporkan berdampingan.
- **Banyak sel → banyak bintang kebetulan.** Dilaporkan jumlah sel dengan p < 0,10 dibanding harapan kebetulan, dan klaim tetap "sejalan dengan".
