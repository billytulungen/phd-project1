# Rencana: naskah v7, paparan gempa kumulatif (stok) dan perkelahian massal
Tanggal: 2026-11-26

1. **Tujuan.** Menulis ulang naskah Paper 1 (bahasa Inggris) di sekitar desain stok paparan kumulatif (D120: indeks bertahap, satuan 2011, KRB Tinggi, Borusyak–Hull recentering, IV, RI). Bingkainya kausal di bawah asumsi desain yang dinyatakan.
2. **Berkas.**
   - Baru: `1. dofiles/r05_naskah_v7.py`, yang hanya membaca CSV q06, q07, q09, q10, q15, p47 dan menulis `5. output/tables/tab_v7_*.tex`, `angka_v7.tex`, `fig_v7_*.pdf`.
   - Baru: `6. paper/v7_stok_paparan/{main.tex, appendix.tex, bangun.sh, references.bib}`.
   - Tidak ada estimasi baru. Berkas lama tidak diubah.
3. **Langkah.**
   1. Catat D133 di log deviasi.
   2. Tulis generator.
   3. Jalankan generator dan baca log.
   4. Tulis naskah.
   5. Kompilasi.
   6. Cek angka teks terhadap CSV.
4. **Verifikasi.** Log generator tanpa galat; LaTeX tanpa galat atau rujukan tak terdefinisi; semua angka berasal dari makro.
5. **Risiko.** Bingkai kausal melampaui bukti. Mitigasinya: klaim kausal disyaratkan pada asumsi yang dinyatakan; ketergantungan pada 2021, populasi PU 2010, SNPK K0 dan rangkaian efektif dilaporkan di teks utama.
