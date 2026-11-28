# Session Log: naskah v7, stok paparan kumulatif
Date: 2026-11-26
Plan: quality_reports/plans/2026-11-26_naskah_v7_stok_paparan.md

## Goal
Menulis ulang naskah Paper 1 (Inggris) di sekitar desain stok paparan kumulatif (D120): indeks bertahap dari rumus promotor ke PGA GMPE, populasi KRB Tinggi, bingkai kausal di bawah asumsi Borusyak–Hull.

## Approach
Tanpa estimasi baru. Generator `1. dofiles/r05_naskah_v7.py` membaca q06/q07/q09/q10/q11/q15/p47/p82_5 dan menulis tab_v7_*, angka_v7.tex (175 makro), fig_v7_*. Naskah ada di `6. paper/v7_stok_paparan/`; kompilasi bersih (0 galat, 0 undefined, 0 overfull), 22 halaman.

## Decisions Log
- Indeks utama: indeks 3 (PGA GMPE, batuan referensi). Indeks 1–2 (promotor) ditampilkan sebagai tangga, sesuai pilihan Billy ("yang bisa menangkap ide promotor").
- Desain kausal: recentered OLS dan IV Borusyak–Hull dengan RI; kontrol μ sebagai pendamping. Laporan riset (agen research) menyarankan, sebagai langkah berikut, lag terdistribusi per jendela gempa yang di-recenter (Schmidheiny–Siegloch + BH) dan dCdH dengan perlakuan guncangan baru sebagai cek. Keduanya belum dijalankan dan perlu entri log deviasi lebih dulu.
- Semua hasil yang melemahkan klaim ada di teks utama: tanpa 2021, PU 2010, K0 SNPK, rangkaian efektif, proses pengacakan, plasebo bertanda sama.
- Telaah econometrics-reviewer: 8 temuan, semuanya diterapkan (bobot negatif IV, RI hanya pendekatan, PU 2010 tidak mendahului 2004–2010, klaim "sharpen", uji lemah lawan kuat, plasebo, Prediksi 2–3, abstrak).
- Bintang dihapus (gaya AEA). Inferensi ditulis sebagai p RI dan himpunan RI.

## Session End
Status: Done (draf). Belum ada /ai-sweep atau proofreader.
Open questions:
- Nama promotor, lokasi paket replikasi, dan deklarasi AI.
- Himpunan RI untuk plasebo dan untuk populasi PU 2010 (saran reviewer).
- Apakah lag terdistribusi recentered dijadikan desain utama (PAP v6)?
