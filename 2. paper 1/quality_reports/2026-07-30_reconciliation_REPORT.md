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
> audit" di bawah. Angka di tabel ini adalah hasil setelah keduanya diperbaiki.

| Status | Jumlah | Arti |
|---|---|---|
| CONFIRMED | 268 (32,5%) | klaim + pendamping cocok, toleransi klaim |
| CONFIRMED_VARIANT | 44 (5,3%) | idem, setelah penskalaan persen/tanda |
| CONFIRMED_PRECISION | 113 (13,7%) | cocok hanya pada presisi sumber yang lebih kasar |
| DERIVED | 2 | rasio turunan; verifikasi aritmetikanya |
| WEAK | 321 (39,0%) | hanya nilainya sendiri ditemukan, BUKAN konfirmasi |
| AMBIGUOUS | 42 (5,1%) | beberapa nilai sumber berbeda dalam toleransi |
| UNMATCHED | 34 (4,1%) | tidak ada sumber sama sekali |

### Kesalahan positif diukur PER BUCKET PRESISI

| Presisi klaim | CONFIRMED | CONFIRMED_PRECISION | WEAK |
|---|---|---|---|
| 4 desimal | **1,5%** | 42,9% | 39,1% |
| 3 desimal | **52,1%** | 58,7% | 93,5% |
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

| Jenis | Total | Terkonfirmasi | dari itu, 4 desimal (dapat dipercaya) | Tanpa sumber |
|---|---|---|---|---|
| Koefisien | 483 | 182 | **68** | **0** |
| p-value | 164 | 92 | 3 | 7 |
| Persen | 113 | 38 | 0 | 0 |
| SE | 31 | 0 | 0 | 2 |
| **Ukuran sampel** | **33** | **0** | **0** | **25** |

**Nol koefisien tanpa sumber.** Tidak satu pun dari 483 koefisien gagal menemukan nilai
di output segar, dan karena arah ketidakhadiran dapat dipercaya (lihat asimetri di atas),
ini adalah pernyataan yang sah: tidak ada koefisien yang terbukti stale. Perbaikan
spesifikasi 28 Jul tidak menggugurkan hasil.

Perlu dibaca dengan tepat: "tidak ada yang terbukti stale" LEBIH LEMAH daripada
"semuanya terverifikasi". Hanya 68 koefisien terverifikasi pada tingkat kesalahan yang
layak dipercaya. Sisanya ditulis pada presisi yang membuat pencocokan nilai tidak
informatif, dan harus diverifikasi secara kontekstual, yaitu dengan menelusuri tabel mana
yang memproduksinya, bukan dengan pencarian nilai.

**Nol dari 33 ukuran sampel terkonfirmasi.** Setiap N di paper mewarisi sampel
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

Ditambah tujuh p-value: `p = 0,232` → 0,218; `p = 0,41` → 0,402; `p = 0,32` → 0,3068;
`p = 0,25`, `p = 0,33` dan dua lainnya.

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

## Sisa pekerjaan

1. Koreksi 33 N dan 7 p-value, masing-masing dari tabel/log yang memproduksi estimasi yang
   dibicarakan kalimatnya, bukan dari tetangga terdekat.
2. Baca 57 AMBIGUOUS dan 77 WEAK; sebagian besar kemungkinan fenomena N yang sama.
3. Perbaiki komentar header stale `00_master_paper1_nb2005.do` (masih −0,0203 / N=222.335)
   dan tabel status `2. paper 1/CLAUDE.md`.
4. Kompilasi, lalu jalankan ulang Fase 2→3 dari awal sebagai gate penutup.
