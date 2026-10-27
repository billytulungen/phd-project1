# Daftar periksa submisi World Development (Paper 1, naskah v3)

Folder ini adalah naskah aktif sejak 19 Okt 2026. Folder `6. paper/jde/` adalah versi JDE yang diarsipkan, dan folder `6. paper/wd/` adalah naskah lama yang tidak boleh disentuh. Persyaratan di bawah berasal dari Guide for Authors WD (dibaca 19 Okt 2026).

## Berkas yang diunggah

| Berkas | Isi | Status |
|---|---|---|
| `title_page.pdf` (+ `.tex`) | judul, penulis, afiliasi, penulis korespondensi, ucapan terima kasih, pendanaan, konflik kepentingan, CRediT, tautan PAP | perlu dilengkapi (butir [CONFIRM]) |
| `main_anon.pdf` (+ `.tex`, `sections/`, `tables/`) | naskah anonim: abstrak (236 kata, batas 250), 6 kata kunci, teks utama 9.429 kata (batas sekitar 10.000, tanpa abstrak, rujukan, catatan kaki, tabel, gambar), pernyataan data, deklarasi AI, rujukan bergaya APA | siap, kecuali tautan OSF anonim |
| `supplement.pdf` (+ `.tex`) | Online Appendix A–E (Tabel A.1 sampai E.8), anonim | siap |
| `submission/Figure_1.pdf` … `Figure_5.pdf` | gambar sebagai berkas terpisah, urut kemunculan | siap |
| `cover_letter_DRAFT.md` | draf surat pengantar, termasuk pemberitahuan data rahasia PODES | perlu ditinjau |

## Yang wajib Anda putuskan atau lengkapi

1. **Afiliasi dan alamat** ketiga penulis (nama lembaga lengkap, alamat pos, negara), serta email penulis korespondensi yang akan diterbitkan.
2. **Tautan OSF.** Unggah isi `quality_reports/osf_PAP_v3/` (PAP, sha256, log penyimpangan) ke OSF. Lalu buat dua tautan: tautan publik untuk halaman judul, dan tautan *view-only* anonim untuk naskah (`05_strategy.tex` dan bagian Data availability).
3. **Deklarasi AI generatif** di akhir naskah (draf dari naskah WD lama, disesuaikan). Pastikan isinya akurat.
4. **Ucapan terima kasih, pendanaan ReCIPE/FCDO, konflik kepentingan, dan CRediT** diambil dari naskah WD lama. Periksa apakah masih berlaku untuk versi ini.
5. **Persetujuan ko-penulis** atas versi ini (wajib menurut pedoman: "approved by all authors").
6. **Akses data BPS** untuk peneliti lain, dijelaskan di surat pengantar.

## Catatan persyaratan WD

- Review anonim ganda: halaman judul dan naskah anonim adalah dua berkas terpisah. Metadata PDF dan teks naskah sudah diperiksa: tidak ada nama penulis.
- Data rahasia harus diberitahukan ke editor sejak submisi; kode dan data replikasi wajib diserahkan pada tahap revisi.
- Peta wajib memuat catatan batas wilayah; sudah ditambahkan di Gambar 2.
- Highlights tidak diwajibkan WD. Draf highlights untuk JDE ada di `6. paper/jde/highlights.txt`.
- Rujukan: gaya bebas asal konsisten saat submisi; kutipan teks mengikuti APA (natbib + apalike).

## Kompilasi

Jalankan `latexmk -pdf supplement.tex` dan `latexmk -pdf main_anon.tex` masing-masing dua kali, karena kedua dokumen saling merujuk lewat `xr-hyper` dengan prefiks `S-` dan `M-`. `title_page.tex` dikompilasi terpisah.
