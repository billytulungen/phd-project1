# Checklist Submit, Journal of Development Economics

Diperbarui 2026-09-05. Centang sendiri; jangan percaya centang lama.

## Siap kirim

- [x] Naskah: `6. paper/paper1_journal.pdf`, 160 hal (badan teks 65 + apendiks daring)
- [x] Paket replikasi: `replication_package/`, 5,3 MB, dibangun ulang 2026-09-05
      **Bangun ulang lagi** sesudah analisis V.16 masuk: `python3 "1. dofiles/coverage/rebuild_replication_package.py"`
- [x] Highlights: `submission/highlights.md`, 5 poin, semuanya di bawah 85 karakter
- [x] Declaration of interest: `submission/declaration_of_interest.md`

## Perlu Anda isi dulu

- [ ] Cover letter: `submission/cover_letter.md` punya **7 placeholder**, yaitu
      tanggal, nama editor, jumlah halaman badan teks, dan usulan serta
      pengecualian wasit
- [ ] Acknowledgments: nama peserta seminar belum dimasukkan
- [ ] Nama lengkap: "I Dewa Gede Karma W." dan "Saut Aritua H. A. Sagala"
      masih disingkat di Acknowledgments

## Perlu Anda putuskan

- [ ] **Review buta.** Naskah sekarang menempelkan nama dan afiliasi di halaman
      pertama. Cek panduan penulis JDE yang berlaku: kalau prosesnya buta ganda,
      perlu halaman judul terpisah dan versi naskah tanpa identitas. Ini tidak
      bisa saya putuskan dari sini.
- [ ] **Apendiks terpisah atau menyatu.** Sekarang menyatu dalam satu PDF. Kalau
      sistemnya minta terpisah, apendiks daring perlu dipecah jadi berkas
      sendiri.

## Tidak dikirim

- `6. paper/paper1_supplement.pdf`, 13 hal. Disiapkan untuk permintaan wasit atau
  editor, dan sudah ikut di dalam paket replikasi.
- `6. paper/paper1_dissertation.pdf`, 175 hal. Versi lengkap untuk disertasi.

## Sebelum mengirim, jalankan lagi

```
cd "6. paper"
pdflatex paper1_journal && bibtex paper1_journal && pdflatex paper1_journal && pdflatex paper1_journal
pdflatex paper1_supplement && bibtex paper1_supplement && pdflatex paper1_supplement
grep -c "^! \|Reference.*undefined\|Citation.*undefined\|Overfull" paper1_journal.log
```

Angka terakhir harus nol. Kompilasi versi jurnal lebih dulu: suplemen membaca
berkas `.aux`-nya lewat paket `xr`.
