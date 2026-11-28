# A4. Crosswalk desa mengikuti Cassidy, Merdikawati & Velayudhan (2026), dijalankan ulang pada PODES kita

Tanggal: 13 November 2026. Dasar: `keputusan_v3.md` (keputusan Billy 13 Nov, Pilihan 1). Sasaran: Tier B (bawaan). Laporan ini hanya soal data; tidak ada luaran konflik yang dibaca. Tidak ada kode desa di laporan ini.

## Ringkasan

Pipeline Stata mereka (master.do dan do-file 1, 2, 3, 4, 6) berjalan sampai selesai tanpa galat pada PODES mentah kita, dan uji integritas mereka sendiri lulus (0 rekaman hilang, 0 baris tercampur). Lineage hasil replikasi sama dengan lineage terbitan untuk semua rekaman yang kita punya: 85.931 baris di keduanya, dan seluruh pasangan rekaman antargelombang 2005–2024 yang melibatkan rekaman kita identik (kesesuaian 100% di 21 pasangan gelombang). Satu-satunya selisih adalah PODES 2005 Nias (656 rekaman), yang ada di data penulis dan tidak ada di data kita. Akibatnya partisi satuan berjangkar 2005 dari lineage replikasi sama persis dengan `A2_crosswalk_cas26.parquet` pada 558.468 rekaman yang dicakup keduanya. Angka atrisi tidak berubah dari A2: 214 dari 69.957 desa basis (0,31%), dibanding CW2 317 (0,45%).

Berkas final: `4. cleandata/crosswalk_cassidy_v3.parquet`, sha256 `963dfa9f169110b7d09549f7fe2e0549cbb5c938147451f7f70203600df15164` (juga `.dta`; keduanya tercatat di `4. cleandata/CROSSWALK_v3.txt`).

## 1. Apa yang dijalankan

Folder kerja `v3_kerja/cassidy_run/`. Isinya: salinan do-file mereka, `make_dofiles.py` (membuat salinan itu dari paket secara mekanis, sehingga seluruh perubahan terhadap kode mereka terekam di `DIFF_terhadap_paket.diff`), `0_adapt_raw.do` (kode kita: menyusun `podes_raw/` dari berkas mentah kita), `iterate_stubs.py` dan `stubs/` (daftar variabel survei yang dibuat kosong), serta `work/` (keluaran, 2,9 GB; `work/master.log`). `temp/` sudah dihapus. reclink2 sudah terpasang sebelumnya, jadi tidak ada instalasi dari jaringan.

Berkas paket yang belum ada diunduh dari GitHub lewat API blob dan dicek dengan SHA git serta ukuran (crosswalk resmi BPS 1998–2013, 2010–2015, 2013–2018, 2021–2024, MFD 2024 semester 2, crosswalk kabupaten, berkas nama 2018–2025 dan Nias). Berkas kita yang SHA git-nya identik dengan berkas repo (MFD 2005, 2008, 2011; crosswalk 2014–2021) disalin ke folder paket. Berkas lama di paket tidak berubah; `SUMBER.md` ditambah catatan dan `MANIFEST_sha256.txt` dibuat ulang (90 berkas). Cermin Google Drive diperbarui dengan rsync tanpa `--delete`, dan 90 checksum di sana cocok.

Waktu run penuh master sekitar 25 menit di Mac ini.

## 2. Perubahan terhadap kode mereka

Diff lengkap: `v3_kerja/cassidy_run/DIFF_terhadap_paket.diff` (63 baris ditambah, 43 baris diganti; do-file 1, 2, 6 dan semua do-file aux tidak berubah).

master.do:
1. `global root` diisi folder kerja.
2. Satu baris tambahan menjalankan `0_adapt_raw.do` sebelum do-file 1.
3. `set varabbrev off`, agar variabel yang tidak ada di berkas kita tidak diam-diam digantikan variabel lain lewat singkatan nama.
4. do-file 5 (kode Kemendagri) tidak dijalankan. Ia bukan bagian lineage PODES dan 514 berkas `bydistrict/` tidak diunduh.

3_clean_podes.do:
1. `import dbase "$podes_raw/..."` diganti `use` di 13 tempat, karena PODES mentah kita berbentuk .dta. Nagari dan jorong 2011 tetap dibaca dari DBF asli BPS.
2. Bagian PODES 2005 Nias dilewati (`if 0 { }`) karena berkasnya tidak kita miliki; sebagai gantinya disimpan `podes2005nias.dta` kosong supaya do-file 4 dan 6 berjalan tanpa diubah.
3. 21 `assert` atas isi survei dibuat tidak fatal (`cap noi assert`). Hanya satu yang benar-benar gagal: pada PODES 2008 kita, 1.868 dari 10.666 desa pesisir punya isian topografi, sedangkan di berkas penulis kosong. Ini beda vintage berkas BPS, bukan soal kode atau nama.

4_merge_podes.do: dua blok sisipan (`preserve` … `restore`) sesudah dua panggilan reclink2, yang menyimpan daftar tautan yang diterima dengan nama tidak identik ke `work/p1_reclink_2005.dta` dan `p1_reclink_2008.dta`. Data di memori tidak diubah.

## 3. Penyesuaian berkas mentah (di `0_adapt_raw.do`, bukan di kode mereka)

- 2005: `podes05_gab.dta` (69.957 desa) dipakai sebagai pod06_a; urutan variabel disamakan dengan urutan field DBF BPS (dari header pesanan SILASTIK). Tidak perlu variabel kosong.
- 2008: `podes08.dta` (75.378) ditambah 32 desa SILASTIK bagian d1 dan d2; d3 tidak dibaca. Kode ditulis tanpa nol di depan seperti di berkas nama 2008, karena kode mereka menggabung berdasarkan teks. Empat rekaman di Papua memakai kode kabupaten/kecamatan yang berbeda dari berkas nama BPS 2008 dan dari berkas penulis; kodenya disamakan dengan berkas nama, lalu dipetakan kembali ke kode kita saat berkas final dibuat (sama seperti di A2).
- 2011, 2014, 2018: satu berkas .dta kita menjadi bagian pertama; bagian lain hanya berisi kunci.
- 2021, 2024: empat bagian seperti saat dibeli.
- 2019, 2020, 2025 (tidak kita beli): kode dan nama diambil dari berkas nama BPS yang disertakan paket di `names/`; semua variabel survei kosong. Gelombang 2025 tidak bisa dilewati karena baris lineage mereka berjangkar pada desa 2025.
- Variabel survei yang dirujuk kode mereka tetapi tidak ada dengan nama itu di berkas kita dibuat kosong: 16 (2008), 34 (2011), 65 (2014), 0 (2005, 2018, 2021, 2024), serta 134, 144, 121 untuk 2019, 2020, 2025. Penyebabnya nama variabel .dta 2008/2011/2014 kita terpotong 8 karakter. Sudah dicek di do-file 3 dan 4: tidak ada variabel survei yang dipakai untuk membentuk kode, nama, atau membuang baris; penggabungan hanya memakai kode dan nama.

Akibatnya variabel survei di `work/podesYYYY.dta` dan `work/podes_05_25.dta` tidak lengkap dan tidak boleh dipakai untuk analisis; yang sah dari run ini adalah kode, nama, dan lineage.

## 4. Perbandingan dengan lineage terbitan

Jumlah baris 85.931 di keduanya. Baris yang memegang rekaman per gelombang sama dengan README mereka untuk 2008 (85.390), SP2010 (85.468), 2011 (85.510), 2014 (85.510), 2018 (85.539), 2021 (85.547), 2024 (85.548); untuk 2005 kita 83.742 dan mereka 84.690. Rekaman yang hanya muncul di satu gelombang juga sama dengan README: 109 (2005), 40 (2008), 22 (SP2010), 101 (2011), 28 (2014).

| Gelombang | Rekaman kita | Dipegang lineage replikasi | Dipegang lineage terbitan | Rekaman tertaut ke gelombang lain (replikasi) |
|---|---|---|---|---|
| 2005 | 69.957 | 69.956 | 69.956 (+656 Nias) | 69.847 |
| 2008 | 75.410 | 75.410 | 75.410 | 75.370 |
| 2011 | 78.609 | 78.609 | 78.609 | 78.507 |
| 2014 | 82.190 | 82.190 | 82.190 | 82.162 |
| 2018 | 83.931 | 83.931 | 83.931 | 83.930 |
| 2021 | 84.096 | 84.096 | 84.096 | 84.096 |
| 2024 | 84.276 | 84.276 | 84.276 | 84.276 |

Pasangan rekaman yang berbagi baris (misalnya rekaman 2005 X dengan rekaman 2008 Y) dibandingkan untuk semua 21 pasangan gelombang. Di antara rekaman kita, tidak ada satu pun pasangan yang hanya ada di terbitan atau hanya ada di replikasi. Pasangan yang hanya ada di terbitan seluruhnya melibatkan rekaman 2005 Nias (656 pada 2005–2008, sampai 948 pada 2005–2024). Baris dengan tujuh kode rekaman yang identik: 84.983 dari 85.931; 948 baris sisanya adalah baris keturunan Nias, yang di replikasi tidak memegang rekaman 2005. Baris yang memegang ketujuh gelombang kita: 83.345 (replikasi) dan 84.293 (terbitan), selisih 948 yang sama.

Penjelasan tiap selisih:
- Nias: PODES 2005 Nias (656 desa) tidak kita miliki. Desa-desa itu tetap ada di lineage sejak 2008, hanya tanpa rekaman 2005.
- SILASTIK 2008: 32 desa tambahan sudah ada di berkas penulis, jadi tidak menimbulkan selisih.
- Satu rekaman 2005 kita tidak punya satuan, di terbitan maupun replikasi: kode mereka sendiri membuang satu rekaman 2005 (do-file 3, baris 2194).
- Dua kode 2005 yang rusak di sumber ditangani kode mereka dengan hasil yang sama seperti di A2.
- PODES 2020: berkas nama BPS memuat 83.556 desa, sedangkan PODES 2020 penulis 84.038. Ini hanya memengaruhi kolom 2020, yang tidak kita pakai; tautan gelombang kita tidak berubah (lihat kesesuaian 100% di atas).

## 5. Berkas satuan final

Satuan berjangkar 2005 adalah komponen terhubung dari baris lineage yang berbagi rekaman PODES, dengan logika `partition()` dari a02 yang dieksekusi langsung dari teks sumbernya. Baris desa hasil pemekaran mengulang rekaman induknya; tanpa penggabungan ini rekaman induk akan terhitung lebih dari sekali.

Partisi dari lineage replikasi sama dengan CAS26 (A2): setara pada 558.468 rekaman yang dicakup keduanya, tanpa satu pun satuan yang terbelah di salah satu arah. Bedanya dengan `A2_crosswalk_cas26.parquet` hanya dua: berkas final tidak memuat 656 baris Nias 2005 (yang di A2 bertanda `has_podes` salah), dan ada kolom tambahan `sumber_tautan`.

Skema: `wave`, `code`, `unit_id`, `has_podes`, `in_2005_unit`, `sumber_tautan`. Isi: 558.468 baris; satuan yang memuat desa basis 69.470.

Sumber tautan per rekaman kita (pendekatan, lihat catatan):

| Gelombang | Crosswalk resmi BPS (kode dan nama) | Crosswalk manual penulis | reclink2, nama tidak identik |
|---|---|---|---|
| 2005 | 67.940 | 816 | 1.200 |
| 2008 | 73.750 | 1.596 | 64 |
| 2011 | 77.582 | 1.027 | 0 |
| 2014 | 81.623 | 567 | 0 |
| 2018 | 83.667 | 264 | 0 |
| 2021 | 84.093 | 3 | 0 |
| 2024 | 84.273 | 3 | 0 |

Catatan: "manual" berarti rekaman itu disebut di berkas crosswalk manual penulis untuk pasangan gelombang terkait; "reclink2" berarti rekaman itu diterima reclink2 (skor minimum 0,97, kode wajib sama) dengan nama yang tidak identik; sisanya tertaut lewat kode dan nama crosswalk BPS. Koreksi yang ditulis langsung di do-file 4 (ratusan baris `replace`/`recode`) tidak ditandai tersendiri dan masuk kategori pertama. Kolom ini untuk deskripsi, bukan untuk analisis.

## 6. Atrisi dan pagar uji nama

Definisi Tahap A, basis rekaman mutakhir (69.957 desa 2005). Angka CW2 dan CAS26 di A2 direproduksi persis sebelum berkas baru dinilai.

| | CW2 | CAS26 (terbitan) | Final v3 (replikasi) |
|---|---|---|---|
| Desa basis tanpa satuan | 2 | 1 | 1 |
| Tidak teramati 2008 | 222 | 156 | 156 |
| Tidak teramati 2011 | 216 | 153 | 153 |
| Tidak teramati 2014 | 184 | 140 | 140 |
| Tidak teramati 2018 | 192 | 140 | 140 |
| Tidak teramati 2021 | 219 | 140 | 140 |
| Tidak teramati 2024 | 240 | 140 | 140 |
| Atrisi kumulatif | 317 (0,45%) | 214 (0,31%) | 214 (0,31%) |
| Satuan yang memuat desa basis | 68.115 | 69.470 | 69.470 |
| Desa basis yang sendirian di satuannya | 95,64% | 98,91% | 98,91% |
| Satuan terbesar (desa basis) | 67 | 10 | 10 |
| Uji nama 2005→2024, kerangka Tahap A: lulus / terpisah / tergabung | 99,36 / 0,47 / 2,94 | 99,68 / 0,32 / 0,25 | 98,86 / 0,32 / 0,25 |
| Uji nama, hanya desa basis kita (46.108 desa) | 99,43 / 0,43 / 2,96 | 99,68 / 0,32 / 0,25 | 99,68 / 0,32 / 0,25 |
| Lolos pagar (lulus ≥ 98%, terpisah ≤ 1%, tergabung ≤ 3%) | ya | ya | ya |

Angka lulus 98,86% pada kerangka Tahap A bukan penurunan mutu. Kerangka itu memuat 384 desa Nias yang namanya ada di berkas kunci tetapi tidak punya rekaman PODES 2005 di data kita; di berkas final mereka tidak punya satuan 2005, sedangkan di A2 mereka ikut karena lineage terbitan memuat rekaman Nias penulis. Pada desa basis kita saja, hasilnya sama dengan CAS26.

Tabel: `v3_kerja/tabel/A4_*.csv`. Log: `2. log/a04_crosswalk_cassidy_v3.log`. Skrip: `1. dofiles/a04_crosswalk_cassidy_v3.py`.

## 7. Teks metode untuk bagian Data (siap tempel)

> We follow villages across PODES waves with the crosswalk method of \citet{CassidyMerdikawatiVelayudhan2026}. Their procedure links each wave to the official BPS village crosswalks by village code and name, applies the authors' manual corrections where the official crosswalks are missing or wrong, and matches the remaining PODES 2005 and 2008 villages by fuzzy name matching within the same village code (\texttt{reclink2}, minimum score 0.97). We re-ran their published code on our own PODES files for 2005, 2008, 2011, 2014, 2018, 2021 and 2024, changing only what our file formats required; Appendix X lists every change. The result is a lineage file in which each row follows one village through BPS code changes. When a village splits, each successor has its own row and repeats the parent's record in the years before the split. Because our unit of analysis must hold each village record exactly once, we merge lineage rows that share a PODES record into one unit. A unit is therefore the smallest group of villages whose combined territory is traceable through every split and merger from 2005 to 2024, and outcomes and exposure are aggregated to that unit.
>
> Of the 69,957 villages in PODES 2005, 69,743 (99.69 percent) belong to a unit observed in all six later waves; 214 (0.31 percent) do not, 156 of them already missing in 2008. The 69,956 villages with a unit form 69,470 units, 98.9 percent of villages are the only 2005 village in their unit, and the largest unit holds ten. Our re-run reproduces the authors' published lineage exactly for every record in our files. The one difference is that our PODES 2005 lacks the separate Nias enumeration (656 villages in two districts), so Nias villages enter our panel in 2008 and are outside the 2005 base.

Yang perlu diisi orkestrator: nomor lampiran. Bila PAP v3 memakai basis selain 69.957, angka di paragraf kedua ikut berubah.

## 8. Yang tampak janggal atau perlu diketahui

1. Lima perubahan melampaui "path saja": `import dbase` menjadi `use`, bagian Nias dilewati, 21 assert isi survei dibuat tidak fatal, `set varabbrev off`, dan dua blok sisipan pencatat reclink2. Semuanya ada di diff. Tidak satu pun mengubah logika penautan.
2. Variabel survei di `work/` tidak lengkap (lihat bagian 3). Jangan dipakai.
3. `podes_raw/` (917 MB) berisi salinan PODES mentah yang sudah disesuaikan, dan `work/` 2,9 GB. Keduanya lokal di `v3_kerja/cassidy_run/`, tidak untuk git atau dibagikan; boleh dihapus bila ruang disk perlu (sisa 24 GB), karena bisa dibangun ulang dengan `master.do`.
4. PODES 2008 kita berbeda vintage dari berkas penulis pada isi survei (topografi desa pesisir) dan pada kode empat rekaman di Papua. Ini relevan bila nanti variabel 2008 dibandingkan dengan studi lain.
5. Karena lineage replikasi identik dengan terbitan untuk rekaman kita, hasil A3 (τ pada CAS26) tidak berubah oleh langkah ini; yang berubah hanya status crosswalk dari "lineage terbitan" menjadi "metode mereka dijalankan ulang dan terverifikasi".
6. a04 mengeksekusi sebagian teks sumber `a02_cassidy2026.py` (pemuat rekaman, `partition()`, `score()`, uji nama). Bila a02 diubah, a04 ikut berubah.
