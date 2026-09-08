# Checklist Submit, Journal of Development Economics

Diperbarui 2026-09-08. Centang sendiri; jangan percaya centang lama.

## Siap kirim

- [x] Naskah: `6. paper/paper1_journal.pdf`, 164 hal (badan teks + apendiks daring)
- [x] Paket replikasi: `replication_package/`, 5,7 MB, dibangun ulang 2026-09-08
      sesudah V.31 masuk. Bangun ulang tiap kali ada do-file atau tabel baru:
      `python3 "1. dofiles/coverage/rebuild_replication_package.py"`
- [x] Highlights: `submission/highlights.md`, 5 poin, semuanya di bawah 85 karakter
- [x] Declaration of interest: `submission/declaration_of_interest.md`

## Perlu Anda isi dulu

- [ ] Cover letter: `submission/cover_letter.md` punya **7 placeholder**, yaitu
      tanggal, nama editor, jumlah halaman badan teks, dan usulan serta
      pengecualian wasit
- [ ] Acknowledgments: nama peserta seminar belum dimasukkan
- [ ] Nama lengkap: "I Dewa Gede Karma W." dan "Saut Aritua H. A. Sagala"
      masih disingkat di Acknowledgments

## Sudah dicek terhadap panduan penulis JDE (2026-09-05)

- [x] **Panjang abstrak.** Batas JDE 250 kata. Abstrak sekarang 241 kata, aman.
      Tidak perlu dipangkas.
- [x] **Review buta.** JDE memakai *single anonymized review*, jadi identitas
      penulis boleh tercantum di naskah. Tidak perlu halaman judul terpisah dan
      tidak perlu versi anonim.
- [x] **Declaration of interest.** JDE mewajibkan pengungkapan hubungan finansial
      dan personal, plus peran pendana terhadap desain studi, pengumpulan dan
      analisis data, penulisan, dan keputusan submit. Draf di
      `submission/declaration_of_interest.md` sudah memuat keempatnya.
- [x] **Data availability.** JDE hanya menerbitkan bila data terdokumentasi jelas
      dan tersedia untuk replikasi, dan meminta pernyataan ketersediaan data saat
      submit. Paket replikasi plus `DATA_AVAILABILITY.md` menjawab ini; mikrodata
      BPS yang rahasia dijelaskan cara memperolehnya, bukan disertakan.

## Perlu Anda putuskan

- [ ] **Apendiks terpisah atau menyatu.** Sekarang menyatu dalam satu PDF. Kalau
      sistem Editorial Manager meminta terpisah, apendiks daring perlu dipecah
      jadi berkas sendiri.

## Ikut dikirim

- `6. paper/paper1_supplement.pdf`, 13 hal. Judulnya sudah disinkronkan dengan
  naskah pada 2026-09-08 dan statusnya diubah menjadi ikut dikirim, karena naskah
  menunjuk ke sana di enam tempat; melampirkannya menghilangkan rujukan yang
  tidak bisa dibuka pembaca.

## Tidak dikirim
- `6. paper/paper1_dissertation.pdf`, 189 hal. Versi lengkap untuk disertasi.

## Gerbang verifikasi angka

Ditambahkan 2026-09-08. Tiga cacat angka pernah bertahan berbulan-bulan karena
tidak ada langkah yang membandingkan naskah dengan log: tabel plasebo yang
koefisiennya diketik, estimasi Oster yang usang seluruhnya, dan estimasi CS
gotong yang p-nya 0,022 tetapi dilaporkan 0,008. Jalankan ini sebelum submit dan
sesudah tiap perubahan angka:

```
python3 "1. dofiles/coverage/verify_manuscript.py"
```

Harus berakhir dengan `BLOCK=0`. Gerbang ini juga jalan otomatis sebagai langkah
Z.1d di master. WARN boleh ada, tetapi bacalah: sebagian menandai angka yang
hanya hidup sebagai prosa tanpa tabel.

## Sebelum mengirim, jalankan lagi

```
cd "6. paper"
pdflatex paper1_journal && bibtex paper1_journal && pdflatex paper1_journal && pdflatex paper1_journal
pdflatex paper1_supplement && bibtex paper1_supplement && pdflatex paper1_supplement
grep -c "^! \|Reference.*undefined\|Citation.*undefined\|Overfull" paper1_journal.log
```

Angka terakhir harus nol. Kompilasi versi jurnal lebih dulu: suplemen membaca
berkas `.aux`-nya lewat paket `xr`.
