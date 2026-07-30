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
