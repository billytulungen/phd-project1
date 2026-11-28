# Tahap C1: kode siap dibekukan bersama PAP v2

Dibuat 11 November 2026. Semua skrip ada di `v2_fable/1. dofiles/`, log di `v2_fable/2. log/`, data antara di `v2_fable/4. cleandata/`, tabel di `v2_fable/5. output/tables/`. Tidak ada yang menulis di luar `v2_fable/`. Sasaran tier yang dinilai: Tier B sebagai bawaan `publication-bar.md`; penilaian jujur ada di `B_rantai_desain.md` bagian 12 (realistis Tier C).

## 1. Skrip yang dibekukan (isi `PAP_v2_kode.sha256`)

Hash dicatat pada saat PAP dibekukan, dengan `shasum -a 256` atas berkas berikut, dalam urutan ini:

| Skrip | Peran | Masukan | Keluaran |
|---|---|---|---|
| `c00_konfig.py` | Satu sumber konstanta: jalur, jadwal pencacahan dan jendela ingatan per gelombang, jendela bencana (tahap pertama), ambang MMI, jendela pencemaran (36; 24/48), aturan episode (≥10 T, ≥10 C), DKI, jendela COVID, seed 20261111, N_RI 2.000, faktor MDE 2,80, grid HonestDiD, q BH; hash crosswalk CW2 dari `CROSSWALK_TERPILIH.txt`; `pap_beku()` | `CROSSWALK_TERPILIH.txt`, `jadwal_pencacahan.csv` (diasersi sama) | — |
| `c01b_mmi_alt_titik.py` | MMI titik (grid pilihan) dan MMI rata-rata luas pada ShakeMap alternatif peringkat 1, hanya untuk gempa episode kandidat (R5) | `episode`, `mmi_gempa_ringkas`, `units_peta.gpkg`, `units_titik`, `00. input/usgs_shakemap/{raster,gridxml,alt}` | `c01b_mmi_alt_titik.parquet` |
| `c01_sampel.py` | Panel satuan×gelombang rata-rata anggota (ketat, longgar `_lg`, maksimum v1 `conf_any_max`), n_vil, atribut satuan (provinsi, KRB), baris satuan×episode (pita, std, titik, alt, jarak hiposentral), guncangan ≥ VI, tabel episode aturan §4, versi B12 (R7); fungsi `kontaminasi()` dipakai c02 | CW2 (hash diperiksa), `podes_desa_gelombang`, `podes_desa_tambahan`, `units_titik`, `episode`, `satuan_episode`, `mmi_satuan_gempa`, `mmi_gempa_ringkas`, `podes_satuan_2000_2003_induk2005`, `crosswalk_unit` (B12), `KRB - desa.dta`, keluaran c01b | `c01_panel_satuan(.b12).parquet`, `c01_satuan_atribut`, `c01_satuan_episode(_b12)`, `c01_guncangan`, `c01_episode`, `c01_panel_2000_2003`, `C1_tabel_episode.csv` |
| `c02_estimasi.py` | Semua estimand §5–§12 (τ, τ^A, τ 7 episode berlead, bobot n_T, spesifikasi v1 pada CW2 dan B12, dosis per pita dan kemiringan, lead −2…−5, tahap pertama per pita, C vs R, M-A…M-D, deskriptif M-A', M-B', M-B'', H, heterogenitas 1–3, R1–R11), RI pasangan plasebo dengan inversi Fisher dan selang normal, varian tanpa destinasi 2018→2021, CV3 jackknife, buang-satu, uji Wald pra-tren dengan kovarians RI dan daya Roth, (b, V) HonestDiD (RI dan jackknife, R12), keseimbangan, berkas bertumpuk untuk boottest; mode `plasebo` / `aktual` | keluaran c01 | `c02_estimasi{SUF}.csv`, `c02_per_episode{SUF}.csv`, `c02_mde{SUF}.csv`, `c02_pratren_wald{SUF}.csv`, `c02_daya_pratren{SUF}.csv`, `c02_honestdid_bV{SUF}.csv`, `c02_keseimbangan{SUF}.csv`, `c02_tumpukan{SUF}.csv`, `c02_pasangan_plasebo{SUF}.csv`, `c02_ri_undian{SUF}.parquet`, `c02_ri_undian_tanpa_2018_2021{SUF}.parquet` |
| `c03_honestdid.do` | HonestDiD relative magnitudes (M̄ 0; 0,5; 1; 1,5; 2 dan grid halus 0–4 langkah 0,1 untuk titik patah) dan smoothness (M 0; 0,005; 0,01; 0,02), pada kovarians RI (utama) dan jackknife (R12) | `c02_honestdid_bV{SUF}.csv` | `c03_honestdid{SUF}.csv`, `c03_honestdid_titik_patah{SUF}.csv` |
| `c04_boottest.do` | WCR-C (Webb, 9.999 ulangan, seed 20261111) dan WCR-S (`jk noci`) pada regresi bertumpuk (3) dengan bobot 1/(2n_Te), 1/(2n_Ce) (koefisien = rata-rata bobot sama τ_e), klaster episode; CV3 jackknife manual | `c02_tumpukan{SUF}.csv` | `c04_boottest{SUF}.csv` |

`SUF` = `_PLASEBO` untuk mode plasebo, kosong untuk mode aktual.

## 2. Cara menjalankan mode aktual (sesudah pembekuan)

1. Bekukan PAP: simpan teks final sebagai `v2_fable/quality_reports/PAP_v2.md`, lalu `shasum -a 256 PAP_v2.md | cut -d' ' -f1 > PAP_v2.sha256`. Catat hash keenam skrip di atas ke `PAP_v2_kode.sha256`.
2. `cd /private/tmp && env PYTHONHASHSEED=0 /Users/billytulungen/gis-env/bin/python -I "<v2_fable>/1. dofiles/c02_estimasi.py" --mode aktual` (c01b dan c01 tidak perlu dijalankan ulang; keluarannya tidak bergantung mode). Skrip menolak (exit 2, pesan `REFUSED`) bila `sha256(PAP_v2.md)` ≠ isi `PAP_v2.sha256`; diuji 11 Nov 2026 sebelum berkas itu ada.
3. `cd "<v2_fable>/1. dofiles" && /Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp -b do c03_honestdid.do` lalu `... -b do c04_boottest.do` (argumen kosong = aktual). Jalankan dari folder do-file dengan nama berkas relatif, karena batch Stata memecah path berspasi; log batch sementara (`c03_honestdid.log`, `c04_boottest.log` di folder do-file) boleh dihapus, log resmi ada di `2. log/`.
4. Waktu jalan 11 Nov 2026 (Mac 8 GB): c01b 72 s, c01 10 s, c02 plasebo ±5 menit untuk 2×2.000 undian, c03 < 1 menit, c04 < 1 menit.

## 3. Keluaran yang diharapkan di naskah (peta ke berkas)

| Naskah | Isi | Sumber |
|---|---|---|
| T1 Deskripsi dan keseimbangan | Kovariat 2005 (pesisir, pertanian, multietnis, kelurahan, perkotaan, SD per desa, puskesmas, pasar, log penduduk, jarak hiposentral, zona KRB) T vs C provinsi sama, rata-rata bobot sama episode, beda standar; mode aktual menambah baris perkelahian pra dan riwayat perkelahian | `c02_keseimbangan.csv`; sebaran MMI dari `C1_tabel_episode.csv` (n per pita) |
| T2 Hasil utama | τ (2), τ^A (5), spesifikasi v1 pada CW2 (5.4), bobot n_T; estimasi pp, % dasar, p RI, selang Fisher 95%, selang normal, SE CV3 dan selang t, rentang buang-satu, E dan guncangan efektif | `c02_estimasi.csv` baris `tau`, `tau_A`, `tau_v1_cw2`, `tau_bobot_T`; `c04_boottest.csv` (WCR-C, WCR-S) |
| T3 Diagnostik | Lead −2…−4 dengan selang RI, uji Wald gabungan dan p, daya terhadap tren 50% dan 100% dasar, E[τ̂ | lolos]; HonestDiD RM per M̄ dan titik patah; SD di lampiran; R12 (kovarians jackknife) | `c02_estimasi.csv` (`lead_m*`), `c02_pratren_wald.csv`, `c02_daya_pratren.csv`, `c03_honestdid.csv`, `c03_honestdid_titik_patah.csv` |
| T4 Mekanisme | M-A, M-B, M-C, M-D dengan BH q<0,10 (keluarga 4 uji), deskriptif M-A', M-B', M-B'', H fase | `c02_estimasi.csv` baris `MA_*`, `MB_*`, `MC_*`, `MD_*`, `MBp_*`, `MBpp_*`, `MAp_*`, `H_*` |
| T5 Heterogenitas | τ per Z dan selisih untuk riwayat, multietnis, KRB (KRB deskriptif, di luar keluarga BH) | `c02_estimasi.csv` baris `HET_*` |
| A-tabel ketahanan | R1–R11 masing-masing satu baris, sampel masing-masing, selang 95% RI; R3 uji langsung COVID; R4 perluasan VI; R5 pasti/alt/titik; R7 B12/maks/tunggal; R8 seluruh jejak/dicocokkan/strata pesisir; R9 24/48; R10 kosong/kematian; R11 baseline rata | `c02_estimasi.csv` baris `R*` |
| A-tabel tahap pertama dan validasi | F per pita pada episode teramati, C vs R, korban jiwa per pita | `c02_estimasi.csv` baris `F_*`, `CR_konflik` |
| F1 Peta dan sebaran MMI | Peta episode utama dan histogram MMI satuan per episode | `c01_satuan_episode.parquet` (internal) + `units_peta.gpkg`; skrip gambar dibuat di Tahap C2/D (`c05_gambar.py`, belum ada) |
| F2 Studi peristiwa | β̄_k, k = −5…0, selang RI | `c02_estimasi.csv` (`lead_m*`, `tau_lead7`) |
| F3 HonestDiD | Selang robust per M̄ (RM) dan per M (SD) | `c03_honestdid.csv` |
| F4 Buang-satu | τ_(−e) per episode | `c02_per_episode.csv` + kolom `loo_*` di `c02_estimasi.csv` |
| F5 Tahap pertama | F per pita dan episode | `c02_per_episode.csv` (`F_*_pp`) |

Skrip gambar (`c05_gambar.py`) dan master (`c00_master.sh`) belum ditulis; keduanya tidak mengubah estimand dan ditulis di Tahap C2/D, lalu ditambahkan ke daftar hash sebagai lampiran.

## 4. Pengaman yang ada di kode

- `Pasangan.__init__` menolak pasangan aktual untuk episode mana pun bila `allow_actual=False`, dan `allow_actual=True` menuntut `pap_beku()`.
- `Pasangan.lead` di mode plasebo mengasersi bahwa tidak ada lead yang mereproduksi kontras aktual (gelombang lead = pra aktual dan gelombang pra = sesudah aktual).
- `check_crosswalk()` menghentikan skrip bila hash CW2 di disk berbeda dari catatan Tahap A; `check_schedule()` bila jadwal di c00 berbeda dari `jadwal_pencacahan.csv`.
- `conf_any_max` diasersi identik dengan `podes_satuan_gelombang.conf_any` (02b) di setiap satuan-gelombang.
- Keluaran CSV tidak memuat kode desa maupun `unit_id`; berkas bertumpuk untuk boottest hanya memuat posisi episode, D, ΔY, bobot.
