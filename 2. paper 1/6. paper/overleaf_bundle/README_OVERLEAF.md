# Paper 1 di Overleaf

Dibangun ulang 22 September 2026 dari sumber terkini.

## Cara memakai

1. Di Overleaf: **New Project → Upload Project**, pilih `paper1_overleaf.zip`.
2. **Menu → Compiler: pdfLaTeX**. Jangan XeLaTeX atau LuaLaTeX.
3. **Menu → Main document: `paper1_journal.tex`**.
4. Recompile.

Naskah akan langsung jadi tanpa langkah tambahan, karena
`paper1_supplement.aux` dan kedua berkas `.bbl` sudah disertakan.

## Kalau Anda mengubah isi Supplementary Material

Rujukan silang naskah ke suplemen memakai paket `xr`, yang membaca
`paper1_supplement.aux`. Jadi urutannya:

1. Ganti Main document ke `paper1_supplement.tex`, Recompile.
2. Kembalikan Main document ke `paper1_journal.tex`, Recompile.
3. Ulangi langkah 1 dan 2 sekali lagi.

Tautan `xr` berlaku **dua arah**: naskah membaca `paper1_supplement.aux` dan
suplemen membaca `paper1_journal.aux`. Karena itu satu putaran tidak cukup;
ulangi sampai tidak ada peringatan "Rerun to get cross-references right".

Kalau ini dilewati, rujukan ke Supplementary Material akan tercetak `??`.

## Kalau Anda menambah atau mengubah sitasi

Overleaf menjalankan BibTeX sendiri. Cukup Recompile dua kali. Berkas
`.bbl` yang disertakan hanya supaya kompilasi pertama langsung benar.

## Isi

| Berkas | Keterangan |
|---|---|
| `paper1_journal.tex` | naskah, 77 halaman, tabel dan figur di dalam teks |
| `paper1_supplement.tex` | Supplementary Material, 154 halaman |
| `paper1_indonesia.tex` | versi bahasa Indonesia, 120 halaman; badan teks diterjemahkan, lampiran tetap bahasa Inggris |
| `numbers_auto.tex` | makro angka, dibangkitkan Stata |
| `references.bib` | 98 entri |
| `jpe.bst` | gaya pustaka ekonomi, disertakan agar tidak bergantung versi TeX Live Overleaf |
| `tables/` | 73 tabel, seluruhnya dibangkitkan Stata lewat esttab |
| `figures/` | 11 figur |

## Satu-satunya perbedaan dari versi lokal

`\graphicspath` diubah dari `{{../5. output/figures/}}` menjadi `{{figures/}}`,
karena Overleaf tidak menyukai spasi dalam path. Tidak ada perubahan lain.

## Jangan edit di sini

`tables/` dibangkitkan Stata dan akan tertimpa. Perbaikan tabel dilakukan di
do-file, bukan di berkas `.tex` tabelnya.
