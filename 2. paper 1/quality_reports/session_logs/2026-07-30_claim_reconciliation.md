# Session Log: Rekonsiliasi 824 Klaim Numerik main.tex
Date: 2026-07-30
Plan: /Users/billytulungen/.claude/plans/delegated-hatching-blossom.md

## Goal

Setiap satu dari 824 klaim numerik di `main.tex` berstatus matched ke log/tabel run baru,
dikoreksi, atau dihapus dengan prosa disunting. Nol klaim tanpa sumber.

## Approach

Mekanis, bukan per-mata. Kebiasaan paling mahal dalam pekerjaan ini (tercatat tiga kali dalam
satu hari di `2026-07-29_exporter_verification.md`) adalah memperbaiki satu instansi sebuah
cacat dan meninggalkan saudaranya. 824 angka adalah pekerjaan yang paling tidak toleran
terhadap kebiasaan itu, jadi pencocokan dilakukan lewat skrip yang menyapu seluruh ruang
nilai, dan hasil suntingan di-screen ulang dari awal alih-alih diperiksa mata.

## Alternatives rejected

- **Membaca 824 klaim satu per satu.** Ditolak: itu justru mode kerja yang gagal tiga kali
  minggu ini, dan 824 item melampaui kapasitas perhatian manusia maupun agen dalam satu pass.
- **Membangun index dari seluruh 264 log yang ada.** Ditolak, dan ini keputusan desain
  terpenting: log lama memuat angka pra-perbaikan spesifikasi. Klaim stale akan menemukan
  "sumber" di log lama lalu lolos sebagai matched. Kegagalan seperti itu tidak terlihat,
  yang membuatnya lebih mahal daripada tidak melakukan pengecekan sama sekali. Index dibatasi
  ke log dengan mtime >= waktu mulai master run Fase 1.
- **Menulis ekstraktor klaim baru.** Ditolak: `verif_D_extract_claims.py` sudah ada dan sudah
  memproduksi inventory 824 itu. Pola regex-nya dipakai sebagai kontrak bersama supaya ruang
  nilai klaim dan ruang nilai sumber identik.

## Key assumptions

- Migrasi spesifikasi ke baseline(2002) x wave sudah selesai di kode. Diverifikasi hari ini:
  nol dari 76 langkah master memakai `$ctrl_base` ter-lag; 40 file yang masih `L_*` semuanya
  di luar master (diagnostik/offline). 13 langkah memakai `b0_*` baseline levels dan semuanya
  masuk ke `csdid`, tidak satu pun ke `reghdfe`, sehingga tidak ada regresi yang diam-diam
  berjalan tanpa kontrol sementara tabelnya mengklaim ada kontrol.
- Angka di paper masih mewarisi sampel terpotong. Laporan 07-28 menyatakannya eksplisit.
- Format log Stata terpenggal di ~80 karakter, jadi parsing harus unwrap dulu.

## Decisions Log

- [09:5x] Kekhawatiran awal saya salah: saya menduga migrasi spesifikasi belum selesai
  sehingga rekonsiliasi akan berjalan di atas battery yang tidak konsisten. Cross-reference
  76 langkah master terhadap definisi `$ctrl_base` membuktikan sebaliknya. Rekonsiliasi
  memang langkah yang tepat sekarang, bukan setelah migrasi.
- [09:5x] Dua klaim stale sudah terkonfirmasi sebelum Fase 1 dimulai, keduanya lewat
  pembacaan sumber langsung bukan dugaan: klaim #201 `p = 0.011` versus tabel spatial-placebo
  yang baru diregenerasi (`p = 0.0100`), dan `"match rates of 96 to 100 percent by wave"`
  versus 87,2%/93,2% terverifikasi untuk pipeline nb2005. Yang kedua bukan hanya tak
  tereproduksi, kemungkinan besar salah: 94,1% milik vintage b2003 yang sudah ditinggalkan.
- [11:30] Cache `wyoung` (29 Jul 16:44) lebih tua daripada panel (29 Jul 17:28), jadi perlu
  diputuskan pakai atau hapus. Dipakai, dengan alasan yang bisa diverifikasi:
  `15_common_sample_mechanism` memakai NOL kontrol (`reghdfe y D_treat, absorb(...)`), jadi
  imun terhadap perbaikan vektor kontrol, dan isi panel tidak berubah sejak 27 Jul karena
  rebuild B0.0 byte-identical. Ditemukan sekalian: cache divalidasi HANYA lewat
  `capture confirm file`, tanpa pemeriksaan apa pun terhadap panel. Itu lubang nyata, karena
  tabel hasilnya akan bermtime baru padahal isinya dari komputasi lama. Perlu diperbaiki
  saat repository cleanup.
- [11:35] Master run diluncurkan, task `2bbd81de29174366a9a894dca76eeb6b`. Cutoff index
  Fase 2 dicatat sebelum peluncuran: **2026-07-30 11:34:50**.

### [12:00] Desain Fase 3 dibatalkan dan diganti setelah diukur

Rancangan yang disetujui mencocokkan tiap nilai klaim ke seluruh index. Sebelum
mempercayainya saya uji placebo: ambil nilai plausibel acak yang BUKAN dari paper, hitung
berapa yang tetap menemukan "sumber".

| Cara | Cocok kebetulan |
|---|---|
| Nilai tunggal, index penuh, 4-desimal | 32,8% |
| Nilai tunggal, index penuh, 3-desimal | 85,4% |
| Nilai tunggal, hanya sel tabel, 4-desimal | 15,8% |
| **Gabungan koef+SE, jendela 25 baris, tanpa log master** | **1,5%** |

Sebabnya kepadatan: 518 koefisien unik dalam ~1.200 slot 4-desimal di rentang khas paper ini,
okupansi 43%. Pada kepadatan itu "MATCHED" dari nilai tunggal nyaris tidak membawa informasi.
Mitigasi yang saya tulis di rencana ("cocokkan eksak lebih dulu") ternyata tidak menolong:
justru klaim 3-desimal yang paling mudah cocok kebetulan, dan pada 3 desimal pencocokan eksak
sama saja dengan pencocokan toleran.

Dua penyelamat yang saya coba dan tolak: scoping lewat `\ref{tab:...}` hanya menjangkau 5%
klaim (48% kalau token seperti "warga"/"csdid" diikutkan), dan pencocokan gabungan
"file yang sama" masih 24,8% palsu karena log master memuat 1.418 nilai unik sehingga
"file yang sama" nyaris bukan batasan.

Yang dipakai: **gabungan dalam jendela kedekatan, log master dikeluarkan.** Sebuah klaim baru
CONFIRMED bila ia dan sekurang-kurangnya satu angka pendamping dari kalimat yang sama muncul
di satu jendela sumber yang sama. Koefisien yang cocok kebetulan tidak akan membawa SE atau
p-value yang benar di sebelahnya. 93% dari 824 klaim punya pendamping semacam itu; 57 klaim
sendirian dan hanya bisa diperiksa lemah.

Label WEAK sengaja dibuat dan sengaja tidak disebut MATCHED, dan skrip menghitung ulang
angka placebo setiap run supaya pembaca laporan selalu tahu arti kedua label itu.

- [12:05] Smoke test kedua skrip di atas log stale (cutoff 29 Jul) menemukan dua bug, keduanya
  lewat mencetak state bukan menebak dari pesan error:
  **(1) toleransi tidak diskalakan bersama varian** — kandidat 0.048 dari "4.8 percent" diuji
  dengan toleransi 0.05 yang berasal dari satu desimal pada angka 4.8, jendelanya ±0.05 di
  sekitar 0.048 sehingga hampir semua koefisien masuk; ini sendiri menyebabkan 86 klaim
  dilaporkan AMBIGUOUS tanpa sebab (turun ke 54 setelah diperbaiki).
  **(2) angka bulat prosa dihukum** — "68,000 villages" dilaporkan UNMATCHED padahal sumber
  terdekat 67.932; itu pembulatan sah. Ditambahkan toleransi pembulatan prosa yang hanya
  berlaku bila angkanya memang ditulis bulat, dan kecocokannya tetap ditandai di catatan.
  Placebo pasca-perbaikan: CONFIRMED 2,2%, WEAK 32,1%.

### [11:50] Prep Fase 4 sambil master jalan: tiga klaim tertunda ditelusuri

Dikerjakan karena tidak bergantung pada hasil master run, dan supaya pertanyaan ke penulis
nanti punya harga yang diketahui, bukan dugaan.

**Koreksi atas alarm saya sendiri pagi ini.** Saya melaporkan `"match rates of 96 to 100
percent by wave"` sebagai kemungkinan salah. Itu tidak berdiri: appendix merinci 95,9-100 per
gelombang sehingga intro konsisten dengannya, dan `93.2 percent` retention memang angka
terverifikasi. Saya membandingkannya dengan 87,2/93,2 yang besaran berbeda (retention panel
seimbang, yang justru dilaporkan paper secara terpisah).

Yang benar-benar terbuka: angka **per-gelombang** (98,4 utk 2011; 95,9 utk 2018; dst) tidak
punya produser di pipeline hidup. `matchrate_stage1.csv` adalah keluaran `run_reclink_stage1.do`,
yaitu tahap pencocokan nama, besaran berbeda; memakainya sebagai penyebut memberi
2005 = 71.654/68.635 = 104%, mustahil. `_check_matchrate_postclean.do` mengaudit crosswalk 2003
(vintage yang ditinggalkan) dan tidak dipanggil master. Teks klaimnya sendiri berbunyi
"verified from the raw wave files" = diverifikasi manual sekali waktu, tanpa kode.
BIAYA membangun produsernya: satu do-file yang harus membaca ulang berkas gelombang mentah
(Tier A, berlisensi), karena `chain_crosswalk_to_2005.csv` hanya memuat baris yang BERHASIL
dipetakan (100% di tiap gelombang) sehingga penyebutnya tidak ada di dalamnya. Bukan murah.

**`tab_loco`: klaim per-kohort ternyata SUDAH terpenuhi.** Tabel memuat delapan baris berlabel
kohort (Drop G3 2008 ... Drop G8 2024 + equal-weight average), produser `08_loco_loeo_nb2005.do`.
Butir "deskripsi per-kohort dihapus" di laporan exporter sudah tidak berlaku.

**`tab_region_check`: ditemukan pasangan stale yang sudah pasti.** Prosa main.tex versus catatan
tabel yang di-generate: desa in-sample 42.297 vs **42.743**; pernah-konflik 5.921 vs **6.030**;
efek province x wave -0,0066 vs **-0,0060**; p village-clustered 0,014 vs **0,025**;
p kabupaten 0,15 vs **0,18**. Tabelnya yang benar (spesifikasi baru, N=299.201); 42.297 adalah
angka pra-perbaikan dari `tab_matchrate_peta2005` dan 42.743 cocok dengan `F(3, 42742)` di
laporan resolusi 28 Jul. Yang benar-benar tak tereproduksi dari paragraf itu HANYA rincian
persentase provinsinya (Maluku 55%, Sulut/Sulteng 20-32%, NTT 30%, Jawa 10-15%, Aceh 5%);
catatan tabel menyebut provinsi-provinsi itu secara kualitatif tanpa satu angka pun.

### [rescreen] Fase 2→3 dijalankan ulang di atas log pasca-batch

Dijalankan atas permintaan, memakai cutoff yang sama (11:34:50) supaya log yang lahir
setelah reconciliation 15:59, yaitu 4 do-file yang dimigrasi 16:03 dan dua batch 16:20/17:16,
ikut terindeks. Index tumbuh dari 64 log/17.935 nilai menjadi **73 log + 27 tabel / 20.129
nilai (1.516 unik)**. Keluaran bertanda `b`: `2026-07-30b_value_index.csv`,
`2026-07-30b_reconciliation.csv`.

**Dua cacat ditemukan sebelum hasilnya boleh dipercaya, keduanya lewat mencetak state.**

1. **`DEFAULT_CLAIMS` di D3 masih di-hardcode ke inventory 07-27 (824 klaim).** Ketika
   `verif_D_extract_claims.py` diperluas 15:58 (pola `sample_size` menerima bentuk LaTeX
   `{,}`) ia mulai menulis `2026-07-30_claim_inventory.csv` (842 klaim), dan D3 diam-diam
   terus menyaring yang lama. **20 klaim N yang justru menjadi alasan perluasan itu tidak
   pernah dicocokkan**, dan 15 di antaranya UNMATCHED, termasuk `222{,}335` dan `217{,}506`
   yaitu kedua N headline yang dikutip di badan utama. Tidak ada gejalanya: rc=0, ringkasan
   tetap terlihat wajar. Diperbaiki menjadi `latest_claims()` (pilih inventory terbaru) plus
   gate yang berhenti kalau inventory lebih tua daripada `main.tex`.
2. **Pengecualian log agregator hanya mencocokkan `00_master`.** Batch runner ad-hoc
   `_run_*_batch.log` memakai satu `log using` untuk 4 dan 2 do-file, sifat yang sama dengan
   master. Diperluas lewat `is_aggregator()`. **Diukur, dan dampaknya NOL:** 0 dari 842 klaim
   berubah status. Sebabnya jendela agregator hanya duplikat, karena setiap anak menulis log
   sendiri. Perbaikannya benar secara prinsip tetapi tidak menyelamatkan apa pun di sini, dan
   saya catat begitu alih-alih mengklaimnya sebagai temuan.

**Laporan 15:32 juga stale terhadap CSV 15:59 yang seharusnya ia gambarkan**, 824 klaim /
34 UNMATCHED versus 844 / 49 yang sebenarnya. Persis kebiasaan yang prinsip #1 melarang,
kali ini pada laporannya sendiri. Tabel hasilnya diperbarui.

**Temuan pokok bertahan dan menguat.** Nol dari 481 koefisien UNMATCHED. Yang runtuh adalah
ukuran sampel dan SE: **35 dari 53 N tanpa sumber sama sekali, hanya 3 terkonfirmasi**, dan
**0 dari 31 SE terkonfirmasi** (29 WEAK, 2 UNMATCHED).

**Yang lebih besar daripada angkanya: satu paragraf badan utama stale pada ARGUMENnya.**
Kalimat yang memuat `N = 222{,}335` berbunyi "because each control enters lagged by one wave
... the controls are unavailable for the first analysis wave; after dropping observations with
missing controls or outcomes". Itu justifikasi spesifikasi kontrol ter-lag, yaitu cacat yang
dibuang 28 Juli. Spesifikasi hidup memakai `baseline(2002) × wave` dan TIDAK menghapus
gelombang pertama: `08_baseline_x_wave_nb2005.log` memberi `D_treat = -0.0110 SE 0.0026
t = -4.20 N=246.449`. Jadi kalimat itu menjelaskan pembatasan sampel yang sudah tidak berlaku
sambil mengutip N yang sudah tidak ada. Ini suntingan prosa, bukan penggantian angka.

Sekaligus konfirmasi peringatan "nilai terdekat BUKAN nilai yang benar": `nearest_verified`
untuk `222{,}335` adalah 222.467, yang ternyata **jumlah missing yang dihasilkan `gen rel`**,
bukan ukuran sampel apa pun. N CS 217.506 juga tidak ada di output segar; log csdid 11:50
memberi 264.915 dan 289.303, bergerak naik seperti yang diperkirakan dari kembalinya
gelombang pertama dan pemulihan nagari.

**Corrections pass 16:01 ditemukan lewat diff inventory, bukan dari catatan.** Membandingkan
inventory 15:59 dengan rescreen memperlihatkan `main.tex` disunting 16:01 tanpa tercatat di
laporan atau session log. Ia menerapkan sebagian rekomendasi laporan dengan benar, `42.297`
→ `42.743` disapu di ketiga kemunculannya, juga `5.921`→`6.030`, `35.102`→`35.112`, dan dua
p-value. Tetapi tiga nilai yang ia tulis UNMATCHED pada output sekarang: `3.677` (2×, laporan
merekomendasikan 3.493, kandidat segar 3.681) dan `30.001` (rekomendasi 30.275, kandidat segar
29.996). Perlu diperiksa penulis apakah bergeser akibat migrasi 16:03 atau salah sumber sejak
awal. Ini bentuk risiko "kelihatan terverifikasi karena baru disunting".
