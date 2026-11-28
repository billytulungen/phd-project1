# Kode PAP v3 siap dibekukan

Dibuat 13 November 2026. Semua skrip ada di `v2_fable/1. dofiles/`, log di `v2_fable/2. log/`, data antara di `v2_fable/4. cleandata/`, tabel di `v2_fable/5. output/tables/`. Tidak ada yang ditulis di luar `v2_fable/`. Skrip beku v2 (`PAP_v2_kode.sha256`, enam berkas cocok) dan salinan CAS26 (`c11_*`) tidak disunting; `PAP_v2.md` cocok dengan hash-nya. Belum ada estimasi pada pasangan aktual: `PAP_v3.md` dan `PAP_v3.sha256` belum ada, dan mode aktual menolak berjalan. Sasaran tier yang dinilai: Tier B sebagai bawaan; penilaian jujurnya Tier C (PAP v3 bagian 13).

## 1. Skrip yang dibekukan (isi `PAP_v3_kode.sha256` nanti)

Hash dicatat saat PAP dibekukan, dengan `shasum -a 256` dari folder `1. dofiles`, atas lima berkas ini dalam urutan ini.

| Skrip | Peran | Masukan | Keluaran |
|---|---|---|---|
| `d00_konfig_v3.py` | Satu sumber konstanta. Sama dengan c00 beku untuk jadwal, jendela, ambang MMI, pencemaran 36 (24/48), aturan episode, DKI, COVID, seed 20261111. Baru: crosswalk dan hash dari `CROSSWALK_v3.txt`; hash lima berkas paparan A3 dan enam berkas sampel CW2 beku; `muat_crosswalk_v3()` (cakupan satuan, asersi partisi identik dengan A2); batas enumerasi 2 juta dan 200.000 sampel di atasnya; α 0,05 dan daya 0,80 untuk MDE; 20.000 ulangan simulasi daya; dasar aktual yang sudah terlihat (3,11; 3,62) untuk mode plasebo; `pap_beku()` memeriksa `PAP_v3.md` terhadap `PAP_v3.sha256` | `CROSSWALK_v3.txt`, `jadwal_pencacahan.csv` | tidak ada |
| `d01_sampel_v3.py` | Panel satuan×gelombang (rata-rata anggota ketat, longgar, maksimum), atribut satuan, baris satuan×episode dari paparan A3, guncangan ≥ VI, tabel episode aturan §4; fungsi `kontaminasi()` (tidak berubah) dan `kontaminasi_antara()` (aturan lead §7); cek identitas terhadap berkas `c01_*_CAS26` | `crosswalk_cassidy_v3.parquet`, `A2_crosswalk_cas26.parquet` (baris Nias 2005 dan cek partisi), `podes_desa_gelombang`, `podes_desa_tambahan`, `mmi_gempa_ringkas`, `podes_satuan_2000_2003_induk2005`, `crosswalk_unit_induk2005`, `KRB - desa.dta`, lima berkas `c11_*`/`c01b_*_CAS26` | `d01_{panel_satuan, satuan_atribut, satuan_episode, guncangan, episode, panel_2000_2003}_v3.parquet`, `D1_tabel_episode_v3.csv` |
| `d02_estimasi_v3.py` | Semua estimand §5–§12 per sel (episode, pasangan); inferensi utama CV3 t(E−1); sebaran acuan plasebo dengan enumerasi penuh; R3 uji langsung dengan permutasi label pasangan; uji pra-tren T1/T3 dan masukan HonestDiD pada himpunan L1/L3; komposisi lead; dekomposisi τ^A; BH pada p CV3; MDE; cakupan (mode plasebo); simulasi daya pra-tren; keseimbangan; berkas bertumpuk untuk boottest; estimator alternatif; mode `plasebo` / `aktual` | keluaran d01; sampel CW2 beku `c01_*.parquet` (hash diperiksa) | lihat bagian 3 |
| `d03_honestdid_v3.do` | HonestDiD relative magnitudes (M̄ 0; 0,5; 1; 1,5; 2 dan grid 0–4 langkah 0,1) pada L1 dan L3, smoothness pada L3, kovarians jackknife, koefisien tidak dipusatkan; himpunan dengan episode kurang dari jumlah koefisien + 1 dilewati | `d02_honestdid_bV{SUF}.csv` | `d03_honestdid{SUF}.csv`, `d03_honestdid_titik_patah{SUF}.csv` |
| `d04_boottest_v3.do` | WCR-C Webb (9.999 ulangan, seed 20261111) dan Rademacher terenumerasi (128 vektor untuk 7 episode) pada regresi bertumpuk (3), untuk τ, M-A, M-B, M-C; CV3 manual dengan selang dan p t(E−1) sebagai cek silang | `d02_tumpukan{SUF}.csv` | `d04_boottest{SUF}.csv` |

`SUF` = `_v3_PLASEBO` di mode plasebo, `_v3` di mode aktual. Tidak dibekukan tetapi disimpan: `d06_cek_v3.py` (verifikasi terhadap implementasi independen audit, sel plasebo saja).

Hash berkas pada 13 November 2026 sesudah run terakhir (akan dicatat ulang saat beku):

```
4326868a80a57b948b54d088f8ac5b5b404d303194f77365b6a34f4b7f469bd5  d00_konfig_v3.py
f824c0d7c036df586454b1c26ab6dc3542aa305017dec5cdb063ba15c26eb7d2  d01_sampel_v3.py
f73d4b0553ba75054d402566446b45a4c17749cefd0aa695ce70d87f4b6d4618  d02_estimasi_v3.py
4b4d16d52750c60eda829b5a5580f9f92434ea3eeae10de58da474077d12356b  d03_honestdid_v3.do
4c4cc5ab66414e34c0e117a60a09f1a977906a928b8490e6dcd6a13c8b3ffc84  d04_boottest_v3.do
```

## 2. Yang berubah dari kode beku v2

| Bagian PAP v3 | Perubahan kode | Temuan audit |
|---|---|---|
| §3.4 | Crosswalk CAS26-R; partisi dan nomor satuan diasersi identik dengan A2 pada 558.468 rekaman; cakupan satuan diasersi sama dengan semesta paparan (70.126) | — |
| §6.1 | CV3 t(E−1) untuk setiap estimand (SE, selang, p dua sisi, p ekor kanan, rentang buang-satu) | cakupan selang Fisher |
| §6.2 | Sebaran acuan plasebo dari sel dengan enumerasi penuh; kolom acuan dikosongkan untuk lead | B1, B5 |
| §7 | `kontaminasi_antara()`: tidak ada guncangan ≥ VI dalam [awal jendela lead − 36 bulan, awal pencacahan pra]; dipakai juga oleh R11 dan R12 | B2 |
| §7 | Uji T1 (t) dan T3 (Hotelling) serta (b, V) HonestDiD dari kovarians jackknife pada L1 dan L3 | B1 |
| §12 R3 | Uji langsung: permutasi label pasangan atas pasangan plasebo layak | B3 |
| §11, R2, R8 | `riwayat()`: kosong tetap kosong; bendera kelurahan sama | B4 |
| §12 R7 | CW2 (sampel beku v2) menggantikan B12 | — |
| §12 R12 | Studi peristiwa komposisi tetap | — |
| §5.3 | `ancova_bagian()`: L1, L0, p_T, p_C, ρ_C per episode | tafsir pengapit |
| §13 | MDE dari SE CV3 penugasan plasebo; simulasi daya pra-tren | — |
| §12.1 | Estimator alternatif; di mode plasebo memakai waktu semu satu gelombang lebih awal dan tidak membaca gelombang pada atau sesudah paparan pertama satuan terperlakukan | — |

## 3. Cara menjalankan mode aktual (sesudah pembekuan)

1. Bekukan PAP: salin teks final `PAP_v3_draf.md` ke `v2_fable/quality_reports/PAP_v3.md`, lalu dari folder itu `shasum -a 256 PAP_v3.md | cut -d' ' -f1 > PAP_v3.sha256`. Dari folder `1. dofiles`: `shasum -a 256 d00_konfig_v3.py d01_sampel_v3.py d02_estimasi_v3.py d03_honestdid_v3.do d04_boottest_v3.do > ../quality_reports/PAP_v3_kode.sha256`.
2. `cd /private/tmp && env PYTHONHASHSEED=0 /Users/billytulungen/gis-env/bin/python -I "<v2_fable>/1. dofiles/d02_estimasi_v3.py" --mode aktual`. d01 tidak perlu dijalankan ulang (keluarannya tidak bergantung mode; 5 detik bila ingin). Skrip keluar dengan kode 2 dan pesan `REFUSED` bila `sha256(PAP_v3.md)` tidak sama dengan isi `PAP_v3.sha256`; diuji 13 November 2026 pukul 06:25 sebelum kedua berkas itu ada.
3. `cd "<v2_fable>/1. dofiles" && /Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp -b do d03_honestdid_v3.do _v3`, lalu `... -b do d04_boottest_v3.do _v3`. Jalankan dari folder do-file dengan nama relatif; log batch sementara di folder do-file boleh dihapus, log resmi ada di `2. log/`. Cari `^r(` di kedua log.
4. Waktu jalan 13 November 2026 (Mac 8 GB): d01 5 detik; d02 plasebo 44 detik (12 detik di antaranya cek cakupan, 30 detik simulasi daya); d03 dan d04 masing-masing di bawah satu menit; d06 6 detik.
5. Sesudah run aktual: skrip tabel dan gambar (`c07_tabel.py`, `c05_gambar.py`) perlu versi v3 yang membaca berkas `d02_*_v3.csv`; keduanya belum ditulis dan tidak mengubah estimand.

## 4. Keluaran dan petanya ke naskah

Semua berkas di `5. output/tables/`, nama diakhiri `{SUF}.csv`.

| Naskah | Isi | Sumber |
|---|---|---|
| T1 Episode dan keseimbangan | Tabel episode (tanggal, pasangan, h_e, T dan C per pita); kovariat 2005 T lawan C provinsi sama, beda standar; mode aktual menambah perkelahian pra dan riwayat | `D1_tabel_episode_v3.csv`, `d02_keseimbangan`, `d02_per_episode` (n_T, n_C bersih, dasar) |
| T2 Hasil utama | τ, τ^A, spesifikasi v1, bobot n_T: estimasi, % dasar, SE CV3, selang dan p t(E−1), WCR-C Webb dan Rademacher (τ), rentang buang-satu, E dan guncangan efektif; di panel bawah sebaran acuan plasebo (rata-rata, SD, p, selang) dengan angka cakupannya | `d02_estimasi` baris `tau`, `tau_A`, `tau_v1`, `tau_bobot_T`; `d04_boottest`; `d02_cakupan_v3_PLASEBO` |
| T3 Diagnostik | Lead −2…−5 dengan SE CV3; uji T1 dan T3 (statistik, p Hotelling F, p χ²); daya terhadap tren 50% dan 100% dasar aktual dan E[τ̂ \| lolos]; HonestDiD L1 dan L3 per M̄, titik patah | `d02_estimasi` (`lead_m*`, `tau_L1`, `tau_L3`), `d02_pratren`, `d02_daya_pratren`, `d03_honestdid`, `d03_honestdid_titik_patah` |
| T4 Mekanisme | M-A, M-B, M-C dengan p CV3, q BH, WCR-C; deskriptif M-D, M-A', M-B', M-B'', H fase | `d02_estimasi` baris `MA_*`, `MB_*`, `MC_*`, `MD_*`, `MBp_*`, `MBpp_*`, `MAp_*`, `H_*`; `d02_bh`; `d04_boottest` |
| T5 Heterogenitas | τ per Z dan selisih untuk riwayat, multietnis (BH), zona bahaya (deskriptif) | `d02_estimasi` baris `HET_*`; `d02_bh` |
| A1 Ketahanan | R1–R12, satu baris per varian, selang CV3; R3 uji langsung dengan p permutasi; R7 CW2 (τ dan v1); R12 komposisi tetap | `d02_estimasi` baris `R*` |
| A2 Tahap pertama dan validasi | F per pita pada episode teramati, p satu sisi t(3) untuk F_T, C vs R, korban jiwa | `d02_estimasi` baris `F_*`, `CR_konflik` (kolom `p_cv3_kanan`); `d02_per_episode` |
| A3 Atrisi crosswalk | CAS26-R lawan CW2 dan lineage terbitan | `v3_kerja/tabel/A4_*.csv` (sudah ada, Tahap A4) |
| A4 Dosis | Pita VI, VII, VIII+ lawan C; kemiringan per MMI | `d02_estimasi` baris `dosis_*`; `d02_per_episode` |
| A5 Lead per episode dan komposisi | Lead per episode per k, jumlah T dan C per lead, pangsa terhadap sampel τ, baris komposisi tetap R12 | `d02_komposisi_lead`, `d02_per_episode` |
| A6 Sel plasebo | Ke-30 sel: pasangan, sebelum atau sesudah gempa, berbagi gelombang pra, n_T, n_C, τ, τ^A, komponen L1, L0, p_T, p_C, ρ_C | `d02_sel_plasebo`, `d02_sel_plasebo_lead`, `d02_pasangan_plasebo` |
| A7 τ^A dan dekomposisinya | Per episode: τ_e, τ^A_e, L1, L0, p_T, p_C, ρ_C, identitas, rata-rata τ^A plasebo, τ^A terpusat; rentang rata-rata minimum dan maksimum (di log) | `d02_ancova_dekomposisi` |
| A8 Estimator alternatif | Tumpukan Wing et al., jendela seimbang, tipe Callaway–Sant'Anna (tiga pembanding, dengan e = −2), tipe imputasi (dua efek tetap), kemiringan MMI | `d02_alternatif`, `d02_alternatif_kohort` |
| A9 Daya uji dan cakupan | MDE per estimand; cakupan acuan plasebo dan CV3; daya pra-tren | `d02_mde`, `d02_cakupan_v3_PLASEBO`, `d02_daya_pratren` |
| F1 Peta dan sebaran MMI | Peta episode utama dan histogram MMI satuan per episode | `d01_satuan_episode_v3.parquet` (internal) + `c11_units_peta_CAS26.gpkg` |
| F2 Studi peristiwa | Lead −5…−2 dan τ dengan selang CV3; versi komposisi tetap R12 di sampingnya | `d02_estimasi` (`lead_m*`, `tau_L1`, `R12_seimbang_*`) |
| F3 HonestDiD | Selang per M̄ untuk L1 dan L3, berlabel kepekaan deskriptif | `d03_honestdid` |
| F4 Buang-satu | τ tanpa tiap episode | `d02_per_episode` + kolom `loo_*` di `d02_estimasi` |
| F5 Tahap pertama | F per pita dan episode | `d02_per_episode` (`F_*_pp`) |

Kolom `d02_estimasi`: `estimasi_pp`, `n_episode`, `dasar_pp`, `estimasi_pct_dasar`, `se_cv3_pp`, `db_t`, `p_cv3`, `p_cv3_kanan`, `ci95_cv3_lo_pp`, `ci95_cv3_hi_pp`, `loo_min_pp`, `loo_max_pp`, lalu kolom berawalan `acuan_` (rata-rata dan SD plasebo, p terpusat, selang inversi, jumlah penugasan, tanda enumerasi penuh, pangsa penugasan berkomposisi episode sama, SD tanpa destinasi 2018→2021).

## 5. Pengaman di kode

- `d02 --mode aktual` berhenti dengan kode 2 bila `pap_beku()` salah. `Pasangan.__init__` menolak pasangan aktual untuk episode mana pun kecuali mode aktual dan PAP beku. `alternatif_bertahap(0)` (waktu aktual) mengasersi hal yang sama.
- `Pasangan.lead` di mode plasebo mengasersi bahwa tidak ada lead yang mereproduksi kontras aktual.
- `check_crosswalk()` dan `check_inputs()` menghentikan skrip bila hash crosswalk, paparan A3, atau sampel CW2 beku berubah; `check_schedule()` bila jadwal berbeda dari `jadwal_pencacahan.csv`.
- Keluaran CSV tidak memuat kode desa maupun nomor satuan; berkas bertumpuk hanya memuat posisi episode, D, ΔY, bobot.

## 6. Verifikasi yang sudah dijalankan (sel plasebo saja)

`d06_cek_v3.py`, 13 November 2026, 13 dari 13 cek lolos (`d06_cek_v3.csv`, `d06_cek_v3.log`): himpunan 30 sel plasebo, τ dan τ^A tiap sel, jumlah T dan C sama dengan `z_audit_02_sel_plasebo_CAS26.csv` dan dengan pemanggilan baru kelas audit (selisih terbesar 7×10⁻¹⁵ pp); 52 sel lead plasebo di bawah aturan §7 sama dengan `Desain.lead(strict_between=True)` audit; rata-rata dan SD sebaran plasebo eksak τ (−0,200; 1,572; 25.600 penugasan) dan τ^A sama dengan audit; cakupan acuan, normal, dan CV3 sama dengan audit (0,768; 0,851; 0,947); kontras kohort tipe Callaway–Sant'Anna pada waktu semu sama dengan minus kontras pra-periode audit. Di Stata, CV3 manual d04 pada penugasan semu sama dengan d02 (SE 1,0976 pp, p 0,4343), dan d03 berjalan untuk L1; L3 dilewati di mode plasebo karena penugasan semu hanya memberi tiga episode berlead lengkap, jadi jalur L3 baru teruji pada run aktual (lima episode, empat koefisien).

## 7. Yang belum dikerjakan

Skrip tabel dan gambar v3, master v3, dan `HASIL_BEKU_v3.sha256` ditulis sesudah run aktual. Jalur L3 di d03 belum pernah dijalankan dengan data. `log_deviasi_v3.md` dibuat kosong (hanya kepala) dan diisi bila ada analisis di luar PAP v3.
