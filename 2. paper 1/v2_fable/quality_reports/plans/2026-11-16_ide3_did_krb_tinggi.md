# Rencana: paparan ide exposure 3 sebagai perlakuan, KRB tinggi, tiga baseline, semua estimator DiD

Tanggal 16 Nov 2026. Permintaan Billy: "ini jadi treatmentnya. lalu batasi samplenya hanya krb tinggi.. data yang digunakan hanya desa yang balanced. gunakan gempa mulai tahun 2000. kemudian buat 3 set data, baseline 2005, 2008, 2011. Buat baseline regresinya dulu pake TWFE, lalu buat regresi utk semua estimator lainnya. lalu buat event study utk semua estimator." Deviasi D45 (log_deviasi_v3), eksploratif, di luar PAP v4.

## Pilihan yang ditetapkan sebelum luaran dibaca
1. Perlakuan = Gempa_it ide exposure 3 (p03): Σ e^{−ln2/6·umur} M/max(d,10)², jendela 15 th, HANYA gempa sejak 1 Jan 2000 (M ≥ 5, ComCat). Komponen baru = gempa sejak awal pencacahan gelombang sebelumnya (2005: sejak 1 Jan 2000).
2. Sampel = satuan panel seimbang p01 dengan krb_high = 1 (≥ separuh desa anggota di KRB kelas tinggi): 17.505 satuan, 230 kabupaten, 28 provinsi.
3. Luaran = conf_any_ada (konflik di salah satu desa anggota, versi ketat), dalam poin persen. Kosong tetap kosong.
4. Tiga set: B05 = gelombang 2005–2024, B08 = 2008–2024, B11 = 2011–2024; satuan sama.
5. TWFE dasar (indeks kontinu, distandarkan per 1 SD dalam set): y = β·Gempa_it + α_i + λ_t (N) dan + provinsi×gelombang (P). Event study kontinu = distributed lag atas komponen baru (lead −2, −1 dan lag 0, 1, 2), mengikuti Schmidheiny–Siegloch.
6. Estimator robust-heterogenitas butuh perlakuan biner menyerap (indeks berubah di setiap satuan tiap gelombang, jadi tidak ada stayer untuk dCdH kontinu). Peristiwa = gelombang pertama komponen baru ≥ c, c = persentil 90 komponen baru gabungan gelombang 2008–2024 di sampel (ditetapkan sekarang, angka tunggal untuk semua set). Di set Bb, satuan yang peristiwanya jatuh pada atau sebelum gelombang dasar b dikeluarkan dari estimator biner (sudah terperlakukan di dasar).
7. Estimator biner (rantai d21, N dan P): TWFE statis + ES, Sun–Abraham, ETWFE, Gardner, BJS, CS notyet/never (N), dCdH (P: trends_nonparam prov), LP-DiD, Stacked WFH; diagnostik bobot TWFE. Klaster kabupaten.
8. Gambar event study per set: semua estimator, horizon −3..+3 (yang tersedia), rujukan −1.

## Verifikasi
Log Python/Stata dibaca; jumlah satuan per set dan per kohort dilaporkan; estimator gagal dicatat (GAGAL_rc), tidak disembunyikan.

## Risiko
Sedikit gempa efektif → klaster kabupaten terlalu optimis (dicatat, RI tidak termasuk permintaan ini). Indeks M/d² didominasi gempa kecil (10% dari M ≥ 6). Ambang biner c mengubah siapa perlakuan; dilaporkan apa adanya.
