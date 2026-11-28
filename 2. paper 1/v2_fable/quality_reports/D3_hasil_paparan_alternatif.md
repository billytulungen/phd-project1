> **Koreksi 13 Nov 2026, 19:50.** Catatan ini ditulis sebelum audit kode. Sesudah koreksi (log_deviasi_v3, baris koreksi 19:25):
> - NA dengan pembanding provinsi = −1,24, identik dengan AB. Angka −1,34 di bawah salah: satuan Nias 2005 ikut menjadi pembanding.
> - Selang CV3 dihitung atas gempa yang menyumbang, dengan t(E* − 1). Hasilnya: FE ℓ = 0 [−7,41; 10,91], AB ℓ = 0 [−4,21; 1,73], AB ℓ = 1 [−4,40; 1,22].
> - "Jawa Tengah 2011" (episode 94) sebenarnya gempa Sulawesi Tenggara (label konfigurasi beku keliru).
>
> Penjelasan lengkap dan mutakhir ada di `penjelasan_paparan_did/penjelasan_paparan_did.pdf`, dan semua sel kisi (D4, D5) di `5. output/tables/d14_gabungan_v3.csv`.

# D3: empat definisi paparan dan DiD (eksploratif, 13 Nov 2026)

Analisis di luar PAP v3, dicatat di `log_deviasi_v3.md` sebelum dijalankan. Tidak masuk aturan tafsir PAP dan tidak menggantikan τ. Rancangan: `plans/2026-11-13_paparan_alternatif_did.md`. Skrip: `d10_paparan_alternatif_v3.py`, `d11_did_paparan_v3.do`, `d11b_na_arah_v3.do`, `d12_ringkas_paparan_v3.py`; angka di `5. output/tables/d12_ringkasan_paparan_v3.csv`.

## Penempatan waktu

Gelombang yang "melihat" sebuah gempa adalah gelombang pertama yang pencacahannya mulai sesudah gempa utama. Untuk semua guncangan ≥ VII di dalam panel, jendela ingatan 12 bulan gelombang itu terbuka 0,3 sampai 22 bulan sesudah gempa:

| Episode | Gelombang | Jendela terbuka (bln) |
|---|---|---|
| Sumatera Utara 2023 | 2024 | 0,3 |
| Maluku 2023 | 2024 | 3,7 |
| Pidie Jaya 2016 | 2018 | 4,8 |
| Cianjur 2022 | 2024 | 5,3 |
| Sumatera Barat 2009 | 2011 | 6,0 |
| Yogyakarta 2006 | 2008 | 10,9 |
| Sulawesi Utara 2008 | 2011 | 16,5 |
| Palu 2018 | 2021 | 20,1 |
| Maluku Utara 2015 | 2018 | 21,2 |
| Lombok 2018 | 2021 | 21,9 |

Gempa yang dibuang dari desain bertahap:

- Jawa Tengah 2011, karena jatuh 23 hari sesudah pencacahan 2011 dimulai (ambigu).
- Tuban 2024, karena jatuh di dalam jendela 2024 dan dekat pencacahan.
- 3.952 satuan yang terguncang ≥ VII sebelum panel (Aceh 2004, Nias 2005). Karena dibuang, hasil tidak bergantung pada hari awal pencacahan 2005.

Akibat jadwal ini, PODES tidak pernah mengukur konflik pada tahun yang sama dengan gempa rusak di dalam panel. Definisi "paparan di dalam jendela ingatan" (NA-R) tidak bisa diestimasi: semua perpindahan statusnya jatuh di gelombang 2005, dan dCdH menolak berjalan.

## Hasil, ℓ = 0 (gelombang pertama yang melihat gempa), pp

Dasar T sekitar 3,3%. Selang CV3 adalah jackknife buang satu episode dengan t(6). Derajat bebas memakai tujuh episode yang punya ≥ 20 satuan diperlakukan, sesuai PAP.

| Definisi | Estimator, pembanding | Estimasi | SE | Selang 95% | Plasebo −1 |
|---|---|---|---|---|---|
| Episodik (EP) | beda pertama bertumpuk, provinsi sama, bobot sama | −0,23 | 1,90 (CV3) | [−4,87; 4,41] | lead −2: 1,84 |
| Paparan pertama (FE) | dCdH, provinsi sama | +1,75 | 3,75 (CV3) | [−7,4; 10,9] | 1,11 |
| Menyerap (AB) | dCdH, provinsi sama | −1,24 | 1,21 (CV3) | [−4,2; 1,7] | 1,25 |
| Tidak menyerap (NA) | dCdH, provinsi sama | −1,34 | 0,62 (klaster kab.) | [−2,6; −0,1] | 1,17 |
| FE / AB / NA | dCdH = CS, nasional | −0,92 / −0,85 / −0,86 | ≈ 0,5–0,7 (klaster kab.) | | **2,5 / 3,0 / 2,9 (SE ≈ 0,7)** |
| FE / AB | BJS, satuan + gelombang | −1,54 / −1,61 | 0,46 / 0,42 (klaster kab.) | | |
| FE / AB | BJS, satuan + provinsi × gelombang | +1,75 / −1,17 | 1,10 / 0,66 (klaster kab.) | | |

Horizon ℓ = +1:

- EP: +1,20 [−5,2; 7,6] atas 5 episode. Jendelanya terbuka 42–57 bulan sesudah gempa; ℓ = +1 Pidie Jaya jatuh di 2021 (COVID).
- AB dCdH provinsi: −1,59, dengan selang t(6) [−4,4; 1,3].

Plasebo dCdH diukur mundur dari F−1, jadi nilai positif berarti luaran T sudah turun relatif sebelum gempa.

## Bacaan

1. Tidak ada definisi yang memberi efek berbeda dari nol bila inferensi dilakukan di tingkat gempa. Tandanya juga berganti antardefinisi: dari +1,75 sampai −1,61.
2. Tanda bergantung pada satu episode, dan episodenya berbeda menurut definisi.
   - FE positif karena Sumatera Barat. Pembanding provinsinya hanya 21 satuan yang tidak terguncang ≥ VI, dengan dasar 11,1% yang turun 7,1 pp. Ini masalah 20 satuan C yang sama dengan di PAP. Tanpa Sumatera Barat, FE menjadi −1,57.
   - AB negatif karena Palu. AB memasukkan satuan yang diguncang pita VI oleh gempa yang sama ke dalam pembanding, sehingga pembanding Sumatera Barat menjadi 301 satuan dan kontras kohort itu 0,15. Tanpa Palu, AB menjadi −0,26.
3. Pembanding nasional gagal uji tren. Satuan yang kemudian terguncang sudah turun sekitar 2,5–3 pp relatif terhadap desa lain se-Indonesia pada selang sebelum gempa. Estimasi nasional (−0,85 sampai −1,6) karena itu tidak dipakai untuk klaim. Pembanding provinsi sama memperkecil plasebo itu menjadi sekitar 1,1–1,2, dengan tanda yang sama.
4. SE klaster kabupaten (0,4–0,6) jauh lebih sempit daripada CV3 atas episode (1,2–3,7). Selang yang sempit itu mengabaikan bahwa gempa efektifnya hanya sedikit, sehingga tidak dipakai untuk inferensi.
5. Selang AB dengan pembanding provinsi ([−4,2; 1,7], batas atas 51% dasar) lebih sempit daripada τ. Namun pembandingnya memuat satuan yang sebagian terpapar (pita VI), dan tandanya bergantung pada Palu. Dengan aturan validitas internal di atas validitas eksternal, selang ini bukan batas yang lebih bersih. Bacaan PAP tidak berubah: efeknya terbatas, tandanya tak tentu.

## Status klaim

"Hasil tidak bergantung pada definisi paparan" **lebih sempit**. Tidak ada definisi yang memberi efek yang terbedakan dari nol, tetapi arah titiknya bergantung pada definisi dan pada satu episode, yaitu Sumatera Barat atau Palu. Klaim yang tidak berubah: efek terbatas dan tanda tak tentu.
