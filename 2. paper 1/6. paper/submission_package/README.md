# Paket Submisi — Journal of Development Economics

Dibangun 2026-09-22. Sumber dan PDF disegarkan lagi 2026-09-24 dari master
`6. paper/paper1_journal.tex` dan `paper1_supplement.tex`, yang sudah memuat
tambahan setelah 23-09 (de Juan 2020, dekomposisi per kohort, catatan PODES
Updating) dan perbaikan konsistensi 24-09. Angka di cover letter dan highlights
dicocokkan pada 22-09; pada 24-09 hanya angka utama yang dikoreksi (1,6 menjadi
1,7 poin). Angka lain di cover letter belum dicocokkan ulang terhadap naskah
sekarang, jadi periksa sebelum kirim.

Paket ini salinan, bukan sumber kerja. Sunting master di `6. paper/`, lalu
salin ulang ke `source/` dengan `graphicspath` diganti ke `{figures/}`, dan
kompilasi dengan urutan di bawah.

## Perubahan 2026-09-24

- Angka HonestDiD Lampiran E dan suplemen kini bersumber dari
  `2. log/36b_honestdid_targets_nb2005.log` (do-file
  `1. dofiles/36b_honestdid_targets_nb2005.do`). Yardstick FE-gelombang 0,037
  (2,2 x efek) dan efek lag1 -0,0173 yang dikutip sebelumnya tidak dapat
  direproduksi dan sudah dibuang.
- Angka HonestDiD CS(2021) dan Sun--Abraham di Lampiran E dan Bagian 5.2/6.2
  dicocokkan dengan `2. log/35_honestdid_csdid_nb2005.log` dan
  `2. log/08_honestdid_sa_nb2005.log` (keduanya 11 Sep). Titik patah SA kini
  0,45--0,50 (bukan 0,40--0,45), *warga* 0,15--0,20 (bukan 0,05--0,10).
- Tindak lanjut audit Fable (29 temuan): estimasi baru 89 (event study per
  kohort + HonestDiD kohort 2021; uji lag 2--4), 90 (komposisi tanpa kohort
  always-treated), 91 (moderator sinyal + tren sinyal x gelombang), 92 (lantai
  reversi), 93 (conditional logit); diagnostik puskesmas, onset, dan BJS
  dijalankan ulang. Paragraf kohort di Bagian 6.1 kini melaporkan keenam kohort
  dan batas HonestDiD kohort 2021 (tanpa margin).
- Tahap kedua audit: label spesifikasi RI, onset, event studies, dan plasebo
  dikoreksi; catatan Tabel 2, 4, 6, dan C.1 diperbaiki di do-file pembuatnya
  (17, 15, 76, 88) lalu dijalankan ulang, angka tabel tidak berubah. Dekomposisi
  per gempa kini tercetak di `2. log/94_gate_event_print_nb2005.log`. Naskah
  utama sekarang 90 halaman.
- Catatan Tabel E.1 dibangun ulang oleh
  `1. dofiles/coverage/build_honestpref_table.py` tanpa klausa FE-gelombang.
- Perbaikan konsistensi naskah: peta jalan Pendahuluan, prediksi pencurian
  sebagai urutan di Bagian 3, klaim *warga* di Diskusi, rujukan Lampiran D,
  kalimat duplikat di Lampiran A, dan pembedaan estimand di Bagian 7.1.

## Apa yang diunggah ke Editorial Manager

| Slot di Editorial Manager | Berkas |
|---|---|
| Cover Letter | `cover_letter.md` (salin isinya ke kotak teks, atau ekspor ke PDF) |
| Manuscript | `pdf/paper1_journal.pdf` — 90 hal, badan teks + Appendix A--E |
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
