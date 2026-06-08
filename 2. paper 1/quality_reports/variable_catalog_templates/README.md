# Template Katalog Variabel dan Kelayakan Panel

**Tanggal:** 2026-06-08  
**Status:** template kerja; belum berisi verifikasi final dari kuesioner/layout/data mentah.

Folder ini berisi tiga template:

1. `master_variable_catalog_template.csv`  
   Katalog induk untuk semua kandidat variabel, termasuk posisi TOC, dataset, tahun, modul, pertanyaan, nama variabel mentah, variabel turunan, aturan pembentukan, missingness, komparabilitas, peringatan kausal, dan kode Stata/Python.

2. `panel_feasibility_template.csv`  
   Tabel kelayakan panel per variabel turunan dan horizon/wave. Tabel ini dipakai untuk memutuskan apakah variabel layak sebagai mekanisme utama, appendix, validasi cross-section, literature-only, atau ditolak sampai diverifikasi.

3. `illustrative_variable_rows_template.csv`  
   Baris contoh format awal. Semua baris diberi label `CONTOH FORMAT - BELUM FINAL DAN BELUM TERVERIFIKASI`. Baris ini hanya menunjukkan struktur pengisian dan tidak boleh dipakai sebagai klaim final sebelum audit kuesioner/layout/data mentah selesai.

## Prinsip Pengisian

- Jangan mengisi nomor pertanyaan atau nama variabel mentah secara pasti kecuali sudah dicek dari kuesioner, layout, atau data mentah.
- Jika belum pasti, isi dengan `BELUM TERVERIFIKASI` atau placeholder seperti `[isi setelah audit layout]`.
- Pisahkan `raw_variable_name` dari `generated_variable_name`. Nama variabel turunan boleh mengikuti do-file yang sudah ada; nama raw harus tetap menunggu verifikasi sumber.
- Kolom `causal_caution` wajib menjelaskan risiko interpretasi: proxy lemah, endogen terhadap gempa, reverse causality, perubahan definisi antar wave, conditional sample, atau variasi waktu lemah.
- Kolom `stata_code` dan `python_code` boleh berupa pseudocode sampai nama raw dan coding value final diverifikasi.

