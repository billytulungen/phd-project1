# Paket Submisi — Journal of Development Economics

Dibangun 2026-09-22, sumber dan PDF disegarkan 2026-09-23 dari naskah
terkoreksi. Angka di cover letter dan highlights dicocokkan pada 22-09; kalau
cover letter mengutip angka naskah, cocokkan ulang sebelum kirim.

## Apa yang diunggah ke Editorial Manager

| Slot di Editorial Manager | Berkas |
|---|---|
| Cover Letter | `cover_letter.md` (salin isinya ke kotak teks, atau ekspor ke PDF) |
| Manuscript | `pdf/paper1_journal.pdf` — 86 hal, badan teks + Appendix A--E |
| Supplementary Material | `pdf/paper1_supplement.pdf` — 157 hal |
| Highlights | `highlights.md` — 5 poin, masing-masing <= 85 karakter |
| Declaration of Interest | `declaration_of_interest.md` |

Kalau jurnal meminta sumber LaTeX, unggah isi `source/`.

## Yang HARUS diisi sebelum kirim

1. `cover_letter.md`: `[Tanggal]`, `[Nama Editor]`, dua usulan wasit, satu wasit
   yang dikecualikan.
2. `declaration_of_interest.md`: periksa dan tanda tangani.
3. Acknowledgments di naskah: "I Dewa Gede Karma W." dan
   "Saut Aritua H. A. Sagala" masih disingkat; lengkapi namanya.

## Kalau mengubah `source/` dan mengompilasi ulang

Naskah merujuk ke suplemen lewat paket `xr`, yang membaca
`paper1_supplement.aux`. Urutannya **wajib**:

```
pdflatex paper1_supplement.tex ; bibtex paper1_supplement ; pdflatex paper1_supplement.tex
pdflatex paper1_journal.tex    ; bibtex paper1_journal    ; pdflatex paper1_journal.tex
pdflatex paper1_supplement.tex ; pdflatex paper1_journal.tex
```
Tautan `xr` berlaku **dua arah**: naskah membaca `paper1_supplement.aux` dan
suplemen membaca `paper1_journal.aux`. Kedua berkas `.aux` disertakan, tetapi
satu putaran saja tidak cukup — ulangi sampai tidak ada peringatan "Rerun".

Kalau dibalik, rujukan ke Supplementary Material tercetak `??`. Ini bukan
teoretis: saat paket ini dibangun, urutan yang salah menghasilkan **47 rujukan
tak terselesaikan**.

`.bbl` sudah disertakan dan mutakhir (journal 48 entri, supplement 50), jadi
bibtex tidak perlu dijalankan kecuali Anda menambah sitasi.

## Yang sengaja TIDAK disertakan

- `paper1_indonesia.tex` — versi Indonesia, bukan untuk submisi. Ia tidak memakai
  satu pun tabel atau figur eksklusif, jadi mengeluarkannya tidak mengurangi apa
  pun.
- `paper1_dissertation.tex` — versi disertasi, 189 hal.
- `README_OVERLEAF.md` — instruksi kerja Overleaf, bukan materi submisi.
- `tab_snpk_nb2005.tex` — tidak di-`input` naskah mana pun.
