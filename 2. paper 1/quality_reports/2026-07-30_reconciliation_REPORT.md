# Rekonsiliasi 824 klaim: koefisien bertahan, setiap ukuran sampel stale

Date: 2026-07-30
Plan: `/Users/billytulungen/.claude/plans/delegated-hatching-blossom.md`
Session log: `session_logs/2026-07-30_claim_reconciliation.md`

Master run: `2. log/00_master_paper1_nb2005_30_Jul_2026_11-35-51.log`
(mulai 11:35:51, selesai 13:59, 66 langkah eksekusi, **`All steps completed with rc=0.`**,
nol `r(NNN)`). Kegagalan `B2.6(rc=)` dari 29 Jul tertutup dan terbukti lewat run penuh.

Index: `2026-07-30_value_index.csv` — 64 log dan 27 tabel dari run ini saja
(201 log lama dan 51 tabel lama dikecualikan oleh cutoff 11:34:50), 17.935 nilai.
Hasil per klaim: `2026-07-30_reconciliation.csv`.

---

## Hasil

> **DIKOREKSI 2026-07-30 setelah audit adversarial.** Versi pertama laporan ini
> mengklaim "529 klaim (64,2%) terkonfirmasi kuat pada kesalahan positif 2,2%".
> Klaim itu SALAH, karena dua cacat yang dijelaskan di bagian "Cacat yang ditemukan
> audit" di bawah.
>
> **DIKOREKSI KEDUA KALI setelah rescreen.** Angka "824 klaim / 34 UNMATCHED" yang
> pernah berdiri di tabel ini juga tidak menggambarkan CSV yang seharusnya ia
> laporkan: `2026-07-30_reconciliation.csv` (15:59) berisi 844 klaim dan 49 UNMATCHED.
> Laporan ditulis 15:32 di atas inventory 824, lalu inventory dan reconciliation
> dibangun ulang 15:58/15:59 tanpa laporannya menyusul. Itu persis kebiasaan yang
> prinsip #1 melarang, kali ini pada laporan ini sendiri. Tabel di bawah adalah hasil
> **rescreen** yang otoritatif: `2026-07-30b_reconciliation.csv`, 842 klaim, index
> 73 log + 27 tabel (20.129 nilai, 1.516 unik), mencakup 4 do-file yang dimigrasi
> 16:03 dan dua batch 16:20/17:16.

| Status | Jumlah | Arti |
|---|---|---|
| CONFIRMED | 264 (31,4%) | klaim + pendamping cocok, toleransi klaim |
| CONFIRMED_VARIANT | 45 (5,3%) | idem, setelah penskalaan persen/tanda |
| CONFIRMED_PRECISION | 115 (13,7%) | cocok hanya pada presisi sumber yang lebih kasar |
| DERIVED | 1 (0,1%) | rasio turunan; verifikasi aritmetikanya |
| WEAK | 327 (38,8%) | hanya nilainya sendiri ditemukan, BUKAN konfirmasi |
| AMBIGUOUS | 50 (5,9%) | beberapa nilai sumber berbeda dalam toleransi |
| UNMATCHED | 40 (4,8%) | tidak ada sumber sama sekali |

### Kesalahan positif diukur PER BUCKET PRESISI

| Presisi klaim | CONFIRMED | CONFIRMED_PRECISION | WEAK |
|---|---|---|---|
| 4 desimal | **1,6%** | 43,5% | 41,6% |
| 3 desimal | **53,7%** | 59,9% | 93,5% |
| 2 desimal | **100%** | 100% | 100% |

**Metode ini hanya bekerja pada klaim 4 desimal.** Pada 3 desimal separuh nilai acak
lolos; pada 2 desimal semuanya lolos. Karena itu:

**Hanya 71 klaim terkonfirmasi pada tingkat kesalahan yang layak dipercaya.**
241 konfirmasi lainnya ditulis pada 3 desimal atau lebih kasar dan tidak boleh
diperlakukan sebagai terverifikasi.

### Asimetri yang menyelamatkan deliverable ini

Toleransi yang lebih longgar membuat KETIDAKHADIRAN makin bermakna, bukan makin lemah:
makin lebar jendelanya, makin sulit sebuah nilai tetap tidak ditemukan. Karena itu

- **UNMATCHED dapat dipercaya** (temuan angka stale), dan
- **CONFIRMED di bawah 4 desimal tidak dapat dipercaya** (klaim keterverifikasian).

Seluruh temuan operasional laporan ini, yaitu 33 ukuran sampel dan 7 p-value yang
stale, bersandar pada arah yang dapat dipercaya. Yang runtuh adalah klaim menenangkan
"64% sudah terverifikasi", bukan daftar kerjanya.

## Cacat yang ditemukan audit adversarial

1. **`companions_of()` memperlakukan posisi yang tidak diketahui sebagai wildcard.**
   Syaratnya berbunyi `if pos < 0 or opos < 0 or abs(...) <= N`, sehingga ketika posisi
   tidak ditemukan SETIAP klaim lain di blok yang sama diterima sebagai pendamping.
   Bukan kasus langka: ekstraktor memotong kalimat di 400 karakter dan pemisahnya hanya
   memecah di `[.!?]\s+[A-Z\\$]`, pola yang nyaris tak pernah muncul di dalam
   `\begin{table}`, sehingga satu blok tabel menjadi satu "kalimat" raksasa.
   Terukur: 261 dari 824 klaim (31,7%) terkena, rata-rata pendamping 22,9 lawan 2,7,
   dan 206 konfirmasi bersandar pada lebih dari 10 pendamping. Cocok palsu terverifikasi:
   klaim #384 (`0.090`, p-value baris kohort G7) "dikonfirmasi" lewat 47 pendamping dari
   `08_sutva_estimate_nb2005.log`, do-file yang tidak memproduksi tabel itu.
2. **Placebo hanya menguji kasus tersempit.** Ia mengundi 4 desimal, satu pendamping,
   dan koefisien negatif saja, padahal hanya 43% klaim koefisien dan 2% p-value ditulis
   4 desimal, 40% koefisien nyata bertanda positif, dan jalur sungguhan mencari
   pendamping terbaik dari banyak kandidat. Angka 2,2% yang dilaporkan menggambarkan
   kondisi yang jarang berlaku.

Satu temuan audit yang saya periksa dan TOLAK: klaim bahwa "66 langkah" salah. Log
memuat 66 tag langkah unik (`grep -oE '^\[[AB][0-9.]+[a-z]*\]' | sort -u`); angka 76
adalah jumlah do-file yang tertulis di master termasuk 11 langkah Tier A yang dilewati.

242 klaim (29,4%) kini ditandai `in_table_block`: "kalimat"-nya sebenarnya potongan blok
tabel LaTeX, sehingga kedekatan teks di dalamnya bukan bukti dua angka dilaporkan bersama.

## Temuan utama: koefisien bertahan, N tidak

Angka di tabel ini dari rescreen (`2026-07-30b_reconciliation.csv`, 842 klaim).

| Jenis | Total | Terkonfirmasi | WEAK | AMBIGUOUS | Tanpa sumber |
|---|---|---|---|---|---|
| Koefisien | 481 | 244 | 216 | 21 | **0** |
| p-value | 164 | 110 | 27 | 24 | 3 |
| Persen | 113 | 64 | 43 | 5 | 0 |
| SE | 31 | **0** | 29 | 0 | 2 |
| **Ukuran sampel** | **53** | **3** | 12 | 0 | **35** |

**Nol koefisien tanpa sumber.** Tidak satu pun dari 481 koefisien gagal menemukan nilai
di output segar, dan karena arah ketidakhadiran dapat dipercaya (lihat asimetri di atas),
ini adalah pernyataan yang sah: tidak ada koefisien yang terbukti stale. Perbaikan
spesifikasi 28 Jul tidak menggugurkan hasil. Rescreen atas index yang lebih besar
memperkuatnya, bukan melemahkannya.

Perlu dibaca dengan tepat: "tidak ada yang terbukti stale" LEBIH LEMAH daripada
"semuanya terverifikasi". Hanya **51** koefisien terverifikasi pada tingkat kesalahan yang
layak dipercaya, yaitu CONFIRMED dan ditulis 4 desimal (dari 209 koefisien 4-desimal).
Sisanya ditulis pada presisi yang membuat pencocokan nilai tidak
informatif, dan harus diverifikasi secara kontekstual, yaitu dengan menelusuri tabel mana
yang memproduksinya, bukan dengan pencarian nilai.

**Nol dari 31 SE terkonfirmasi**, 29 WEAK dan 2 tanpa sumber. SE ditulis 3 desimal di
paper, presisi tempat pencocokan nilai memang tidak informatif, jadi ini bukan bukti SE
stale; ia bukti SE belum terverifikasi sama sekali dan harus ditelusuri lewat tabel
produsernya.

**Hanya 3 dari 53 ukuran sampel terkonfirmasi; 35 tanpa sumber sama sekali.** Setiap N di paper mewarisi sampel
pra-perbaikan. Pergeserannya kecil tetapi sistematis, dan arahnya konsisten dengan panel
yang tumbuh akibat pemulihan nagari West Sumatra dan kembalinya gelombang pertama:

| Klaim paper | Nilai segar | Sumber |
|---|---|---|
| 296.079 | 296.296 | `15_common_sample_mechanism` |
| 217.506 | 217.595 | `33_pga_windowed_robust` |
| 243.440 | 244.580 | `tab_mech_ctrlvars` |
| 35.102 | 35.112 | `08_balance_boottest` |
| 3.502 | 3.493 | `tab_timing_clean` |
| 42.297 | **42.743** | `tab_region_check` |
| 5.921 | **6.030** | `tab_region_check` |
| 30.447 | 30.275 | `13_stacked_event` |
| 187.613 | 187.838 | `08_sutva_estimate` |
| 213.594 | 211.257 | `15_common_sample_mechanism` |

Ditambah p-value. Pada rescreen tinggal **tiga** yang tanpa sumber, bukan tujuh:
`p = 0,32` (kandidat 0,3068, `09_het_warga_and_pvsf`) dan `p = 0,25` di dua tempat
(kandidat 0,2358, `08_dropaceh_g6`). Dari empat sisanya, dua sudah disunting di `main.tex`
pada 16:01 (`p = 0,232` dan `p = 0,33` tidak lagi ada di berkas) dan `p = 0,41` bergerak dari
UNMATCHED ke **WEAK**. Perlu dibaca dengan benar: WEAK bukan "sudah bersumber". Nilainya kini
muncul di index (`p=0.4019`, `08_robust_extra_absorbing`) tetapi tanpa pendamping, dan pada
2 desimal placebo untuk WEAK adalah 100%. Jadi statusnya berubah dari "terbukti tak bersumber"
menjadi "tak terinformasikan", bukan menjadi terverifikasi.

## Peringatan untuk yang mengerjakan koreksinya

**Nilai terdekat BUKAN otomatis nilai yang benar.** Kolom `nearest_verified` adalah
kandidat, bukan jawaban. `217.506` misalnya punya tetangga terdekat di log PGA, padahal
kalimat yang memuatnya berbicara tentang sampel estimasi CS. Setiap N harus diambil dari
tabel atau log yang memproduksi estimasi yang dibicarakan kalimat itu. Mengganti dengan
tetangga terdekat secara buta akan menghasilkan angka yang bersumber tetapi salah, yang
lebih buruk daripada angka stale karena kelihatan terverifikasi.

## Catatan metodologis: mengapa pencocokan nilai tunggal ditolak

Rancangan awal mencocokkan tiap nilai klaim ke seluruh index. Uji placebo, yaitu mengambil
nilai plausibel acak yang BUKAN dari paper lalu menghitung berapa yang tetap menemukan
"sumber", membatalkannya:

| Cara | Cocok kebetulan |
|---|---|
| Nilai tunggal, index penuh, 4-desimal | 32,8% |
| Nilai tunggal, index penuh, 3-desimal | 85,4% |
| Nilai tunggal, hanya sel tabel, 4-desimal | 15,8% |
| Gabungan koef+SE, jendela 25 baris, tanpa log master | **1,5%** |

Sebabnya kepadatan: 518 koefisien unik dalam ~1.200 slot 4-desimal di rentang khas paper
ini, okupansi 43%. Mitigasi "cocokkan eksak lebih dulu" tidak menolong, karena pada 3
desimal pencocokan eksak sama saja dengan pencocokan toleran. Scoping lewat `\ref{tab:}`
hanya menjangkau 5% klaim. Log master dikecualikan karena ia mengagregasi output anaknya
(1.418 nilai unik dalam satu berkas), sehingga "jendela yang sama" di dalamnya nyaris
bukan batasan.

Tiga bug ditemukan lewat mencetak state, bukan menebak dari pesan error:

1. **Toleransi tidak diskalakan bersama varian.** Kandidat 0,048 dari "4.8 percent" diuji
   dengan toleransi 0,05 dari satu desimal pada angka 4,8. Sendirian, bug ini memalsukan
   86 klaim menjadi AMBIGUOUS.
2. **Angka bulat prosa dihukum.** "68,000 villages" dilaporkan tanpa sumber padahal
   sumber terdekat 67.932.
3. **Presisi sumber diabaikan.** Log Stata sering mencetak 3 desimal sementara paper
   menulis 4. Sumber `-0.034` berarti rentang [-0.0345, -0.0335] yang MEMUAT klaim
   `-0.0339`; keduanya angka yang sama. Ini sendiri memalsukan 20 dari 26 "koefisien
   stale" pada putaran pertama. Melebur toleransi kedua sisi menutup itu tetapi menaikkan
   kesalahan positif dari 2,2% ke 23%, jadi kedua jalur dipisah menjadi status sendiri
   dengan angka placebo masing-masing alih-alih dilebur.

Skrip menghitung ulang angka placebo setiap run, karena kepadatan index berubah tiap
master run dan label tanpa angka itu tidak berarti apa-apa.

## Status tiga klaim yang keputusannya tertunda

- **`tab_loco` per-kohort: SUDAH TERPENUHI.** Tabel memuat delapan baris berlabel kohort
  (Drop G3 2008 … Drop G8 2024 + equal-weight average), produser `08_loco_loeo_nb2005.do`.
  Butir ini tidak perlu dikerjakan.
- **Match rate crosswalk: klaim agregat SAH, per-gelombang tidak bersumber.** Intro
  "96 to 100 percent" konsisten dengan appendix (95,9–100), dan 93,2% retention memang
  terverifikasi. Yang tidak punya produser adalah angka per-gelombang (98,4 utk 2011;
  95,9 utk 2018; dst). Biaya membangunnya: satu do-file yang harus membaca berkas gelombang
  mentah Tier A, karena `chain_crosswalk_to_2005.csv` hanya memuat baris yang berhasil
  dipetakan (100% tiap gelombang) sehingga penyebutnya tidak ada di dalamnya.
- **Rincian persentase provinsi `tab_region_check`: SUDAH DIBANGUN PRODUSERNYA.**
  `1. dofiles/31_region_province_shares_nb2005.do` (log `31_region_province_shares_nb2005.log`,
  rc=0). Angka prosa ternyata BENAR semua, hanya belum bersumber:

  | Provinsi | Prosa | Terverifikasi |
  |---|---|---|
  | Maluku (81) | 55% | 54,9% |
  | Sulawesi Utara (71) | "20–32%" | 32,3% |
  | Sulawesi Tengah (72) | idem | 19,8% |
  | NTT (53) | 30% | 30,3% |
  | Aceh (11) | 5% | 4,8% |
  | Jawa (32–36) | "10–15%" | 9,8–15,2 |

  **Satu keputusan penulis tersisa: DKI Jakarta (31) = 47,1%**, jauh di luar rentang
  "10 sampai 15 persen" yang kalimatnya berikan untuk Jawa. Basisnya kecil (136 desa
  in-sample) dan Jawa non-DKI memang 9,8–15,2, tetapi kalimatnya saat ini menyapu
  seluruh Jawa tanpa pengecualian.

  Angka induk paragraf itu yang stale, bukan persentasenya: 42.297→**42.743**,
  5.921→**6.030**, −0,0066→−0,0060, p 0,014→0,025, p 0,15→0,18.

- **Match rate per gelombang: dikonfirmasi butuh Tier A, setelah diuji lebih dalam.**
  Petunjuk penulis bahwa desa dapat ditelusuri di semua wave diuji dan berbuah sebagian:
  panel harmonisasi memang seimbang sempurna, 61.493 desa × 8 gelombang, dan
  61.493/65.894 = **93,3%** mengonfirmasi klaim retention 93,2%. Tetapi penyebut
  per-gelombang tetap tidak ada di artefak bersih: `podes_panel_unbalanced.dta` sudah
  dikolaps ke induk-2003 sehingga `bps` bukan semesta desa mentah, dan
  `chain_crosswalk_to_2005.csv` memuat 553.108 baris yang semuanya punya induk (100%
  menurut konstruksi). Memakai `matchrate_stage1.csv` sebagai penyebut memberi
  2005 = 71.654/68.635 = 104%, mustahil.

## Rescreen: dua cacat skrip, dan satu temuan yang lebih besar daripada angka

Fase 2→3 dijalankan ulang di atas index yang lebih besar (73 log + 27 tabel, 20.129 nilai)
supaya log yang lahir setelah 15:59 ikut terhitung. Dua cacat harus ditutup lebih dulu.

1. **`DEFAULT_CLAIMS` di `verif_D3_match_claims.py` masih di-hardcode ke inventory 07-27
   (824 klaim).** Ketika ekstraktor diperluas 15:58 supaya pola `sample_size` menerima bentuk
   LaTeX `{,}`, ia mulai menulis inventory bertanggal baru (842 klaim) dan D3 diam-diam terus
   menyaring yang lama. Akibatnya **20 klaim N yang justru menjadi alasan perluasan itu tidak
   pernah dicocokkan**, dan 15 di antaranya UNMATCHED. Dua di antaranya adalah N headline yang
   dikutip di badan utama, `222{,}335` dan `217{,}506`. Kegagalannya tanpa gejala: rc=0 dan
   ringkasan tetap terlihat wajar. Diperbaiki menjadi `latest_claims()` plus gate yang berhenti
   kalau inventory lebih tua daripada `main.tex`.
2. **Pengecualian log agregator hanya mencocokkan `00_master`.** Batch runner ad-hoc
   `_run_*_batch.log` memakai satu `log using` untuk 4 dan 2 do-file sekaligus, sifat yang sama
   dengan master. Diperluas lewat `is_aggregator()`. **Diukur, dan dampaknya NOL:** 0 dari 842
   klaim berubah status, karena jendela agregator hanya duplikat dari log anak yang juga
   terindeks. Perbaikannya benar secara prinsip tetapi tidak menyelamatkan apa pun di sini.

### Corrections pass 16:01 yang tidak tercatat, dan tiga nilai barunya tidak bersumber

Perbandingan inventory 15:59 dengan rescreen memperlihatkan `main.tex` disunting pada 16:01,
dan suntingan itu tidak tercatat di laporan atau session log mana pun. Ia memang menerapkan
sebagian rekomendasi laporan ini, dan menerapkannya dengan benar menurut prinsip #1: `42.297`
→ `42.743` disapu di **ketiga** kemunculannya sekaligus. Yang juga terpakai: `5.921` → `6.030`,
`35.102` → `35.112`, `p = 0,232` dan `p = 0,33` diganti.

Tetapi tiga nilai yang ia tulis tidak dapat disumberkan pada output sekarang:

| Ditulis 16:01 | Rekomendasi laporan | Kandidat segar | Status rescreen |
|---|---|---|---|
| `3.677` (2 kemunculan) | 3.493 | 3.681 (`08_doseresponse`, `tab_robust_mmi`) | UNMATCHED |
| `30.001` | 30.275 | 29.996 (`08_crosswalk_robust`) | UNMATCHED |

Dua kemungkinan, dan keduanya perlu diperiksa penulis: nilainya diambil dari tabel produsernya
pada saat itu lalu bergeser lagi ketika 4 do-file dimigrasi 16:03, atau ia diambil dari sumber
yang salah sejak awal. Yang jelas, ini bentuk risiko yang laporan ini peringatkan di bagian
"Peringatan": angka yang **kelihatan** terverifikasi karena baru disunting, padahal tidak.

### Satu paragraf badan utama stale pada argumennya, bukan hanya angkanya

Kalimat yang memuat `N = 222{,}335` berbunyi: *"because each control enters lagged by one wave
(for example, lagged village population), the controls are unavailable for the first analysis
wave; after dropping observations with missing controls or outcomes, the analysis sample is
N = 222,335 village-waves for the absorbing two-way fixed-effects specification and
N = 217,506 for our primary Callaway--Sant'Anna estimator."*

Itu adalah justifikasi spesifikasi kontrol **ter-lag**, yaitu persis cacat yang dibuang
28 Juli. Spesifikasi hidup memakai `baseline(2002) × wave` dan TIDAK menghapus gelombang
pertama. Output segar: `08_baseline_x_wave_nb2005.log` memberi
`D_treat = -0.0110  SE 0.0026  t = -4.20  N=246.449`. Jadi paragraf ini menjelaskan pembatasan
sampel yang sudah tidak berlaku sambil mengutip dua N yang sudah tidak ada. **Ini suntingan
prosa yang memerlukan keputusan penulis, bukan penggantian angka**, dan ia berada di badan
utama tempat sampel headline dijelaskan.

Sekaligus contoh terkuat dari peringatan "nilai terdekat BUKAN nilai yang benar":
`nearest_verified` untuk `222{,}335` adalah 222.467, yang setelah ditelusuri ternyata
**jumlah missing yang dihasilkan `gen rel`** di log yang sama, bukan ukuran sampel apa pun.
Mengganti secara buta akan menghasilkan angka yang bersumber tetapi salah. N CS 217.506 juga
tidak ada di output segar: `08_analysis_csdid_nb2005.log` (11:50) memberi 264.915 dan 289.303.

## Sisa pekerjaan

1. **Keputusan penulis:** paragraf `N = 222{,}335` / `217{,}506` di badan utama menjelaskan
   penghapusan gelombang pertama akibat kontrol ter-lag, rasional yang sudah tidak berlaku.
   Perlu ditulis ulang, tidak cukup diganti angkanya.
2. Koreksi 35 N tanpa sumber dan 3 p-value, masing-masing dari tabel/log yang memproduksi
   estimasi yang dibicarakan kalimatnya, bukan dari tetangga terdekat.
3. 31 SE belum terverifikasi sama sekali (0 CONFIRMED). Telusuri lewat tabel produsernya;
   pencocokan nilai pada 3 desimal tidak akan pernah informatif untuknya.
4. Baca 50 AMBIGUOUS dan 327 WEAK; sebagian besar kemungkinan fenomena N dan presisi yang sama.
5. Perbaiki komentar header stale `00_master_paper1_nb2005.do` (masih −0,0203 / N=222.335)
   dan tabel status `2. paper 1/CLAUDE.md`.
6. Kompilasi, lalu jalankan ulang Fase 2→3 dari awal sebagai gate penutup.
