# Session Log: run PAP v3 aktual dan pembaruan naskah ke v3
Date: 2026-11-13

## Goal
Menjalankan PAP v3 persis seperti beku, memverifikasinya secara independen, dan memperbarui naskah lengkap ke v3.

## Approach
Skrip beku d00–d04 tidak disentuh; semua yang baru ditulis sebagai berkas baru (d05, d07, d08, d09, d00_master_v3.sh) dengan keluaran berakhiran `_v3`, supaya hasil dan manifest v2 tetap utuh.

## Decisions Log
- 06:36 d02 aktual, d03, d04 jalan bersih. Hash PAP dan lima skrip cocok sebelum dan sesudah.
- 06:38 Cek independen d08 (dari teks PAP, tanpa impor kode beku): 27/27 sama sampai 4 desimal.
- 06:41 Deviasi D1 (level per gelombang) dan D2 (titik patah +100% dari grid; konversi) dicatat sebelum dijalankan. D2 tidak sepenuhnya mendahului pembacaan (grid L1 sempat tampil); dicatat di log deviasi.
- 06:44 Tabel dan gambar v3 ke nama baru `_v3`; alasan: `tab_*.tex` lama tercakup HASIL_BEKU_v2_2.
- 06:50 Wing et al. (2024) tidak ada di references.bib; diverifikasi dari PDF lokal lalu ditambahkan.
- 06:52 Kalimat COVID diubah dari "tidak mendukung penjelasan pandemi murni" menjadi "tidak menetapkan dan tidak menyingkirkan": uji langsung v3 bertanda −0,75 lalu +2,03 (pola turun lalu naik), keduanya tak terbedakan dari nol.
- 06:55 Kalimat sasaran jurnal di PAP §13 tidak diterjemahkan ke lampiran naskah (penilaian internal, bukan isi operatif).
- 07:02 Master v3 dijalankan penuh empat kali (terakhir sesudah perbaikan teks catatan tabel); CSV estimasi identik byte demi byte antar-run.

## Session End
Status: Done
Open questions:
- Pemindai register ai-sweep (PASSAGE_SCANNER) tidak terpasang; sapuan hanya lapis mekanis + baca tangan. Butir plumbing dilaporkan, belum diputuskan Billy.
- Unggah PAP v1–v3 ke OSF; isi deklarasi AI.
- Smoothness L3 pada M = 0 menyingkirkan nol ([−2,21; −0,50]); dilaporkan sebagai deskriptif.
