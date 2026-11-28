# Session Log: naskah v6 (konfirmatori, PAP v5 G4)
Date: 2026-11-22

## Goal
Menulis naskah Paper 1 v6 di `6. paper/v6_konfirmatori/` dari salinan v5_indeks, memasukkan hasil konfirmatori PAP v5 (G4). Tanpa estimasi baru.

## Approach
Angka v5 (indeks, validasi, PODES) tetap dari `angka_v5.tex` dan `tab_v5_*.tex` (p45, tidak disentuh). Angka konfirmatori dari skrip baru `1. dofiles/p48_tabel_v6.py` (membaca p47_*.csv, p46_d87_mde.csv, k01_*.csv, m02_hasil_bulanan.csv, g5_07_acled_indonesia.csv, berkas hash PAP v5) yang menulis `tab_v6_*.tex`, `angka_v6.tex`, `fig_v6_konfirmatori.pdf`. Kedua berkas makro dimuat bersama; p48 menolak nama makro yang bentrok.

## Decisions Log
- Judul: "Earthquakes and Communal Conflict: Evidence from Recurrent Exposure in Indonesia".
- Tabel ketahanan PODES (first difference, saudara Allen, waktu paruh, daya uji, lag) dipindah ke Lampiran D; teks utama memuat keseimbangan dan tabel utama PODES, lalu uji terdaftar.
- MDE PODES di teks utama memakai p46 (1,08; 31%; 5.000 tarikan) supaya sebanding dengan K0; tabel daya v5 (1,10; 2.000 tarikan) tetap di lampiran dengan catatan.
- Luaran Susenas disajikan x100 (poin persen; log x100); hanya penskalaan di p48.
- Himpunan RI V1/V2 (menyentuh tepi grid) tidak dicetak, ditandai "n.i.".
- K2–K5 (ACLED) tidak dibaca sebagai efek indeks karena keseimbangan gagal; dinyatakan sebagai langkah yang melampaui PAP.
- Tiga entri pustaka ditambah: Raleigh et al. 2010, Westfall dan Young 1993, Barron, Jaffrey dan Varshney 2016 (yang terakhir perlu dicek halaman/DOI).
- Placeholder baru: apakah PAP v5 juga disimpan di registri publik.

## Session End
Status: Done (kompilasi 0 galat, 61 halaman). ai_sweep hanya lapis mekanis (PASSAGE_SCANNER tidak tersedia); lintasan penilaian dilakukan manual.
Open questions:
- Nama dan gelar promotor, deklarasi AI, lokasi paket replikasi, pendanaan, status registri publik.
- Satu overfull hbox 9,8 pt di tab_A3 (berkas hasil d07, tidak disunting).
- Bobot dCdH dan jumlah guncangan efektif untuk panel kecamatan belum dihitung (bukan bagian PAP v5).
