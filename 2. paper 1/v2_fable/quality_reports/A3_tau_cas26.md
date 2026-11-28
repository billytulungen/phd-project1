# Tahap A3: τ pada crosswalk CAS26 (baris ketahanan eksploratif)

Dibuat 13 November 2026. Analisis eksploratif di luar PAP v2, dicatat di `log_deviasi_v2.md` (baris 13 Nov 04:36) sebelum ada yang dijalankan; dasar pra-registrasinya baris 13 Nov 04:13. Sasaran Tier B (bawaan); penilaian tier naskah tidak berubah oleh pekerjaan ini. CAS26 tidak menggantikan CW2: τ utama, klaim, dan semua angka kepala naskah tetap dari CW2.

## Ringkasan

Pada satuan CAS26, tujuh episode utama yang sama lolos aturan episode, dan τ = −0,23 pp, selang Fisher 95% [−2,97; 2,93], p = 0,991, dasar 3,11% (CW2: −0,47 [−3,79; 2,68], p = 0,775, dasar 3,57%). Hasil nol berbatas tidak berubah sifatnya: tanda sama, selang memuat nol, lebarnya 5,9 pp (CW2 6,5 pp). Dua hal bergeser dan perlu disebut apa adanya. Batas atas dalam poin hampir sama (2,93 lawan 2,68) tetapi relatif terhadap dasar menjadi 94% (CW2 75%), karena dasarnya turun. Batas bawah −2,97 kini sedikit di atas minus dasar (−3,11), sedangkan di CW2 batas bawah berada di bawah minus dasar; selang jackknife memuat minus dasar di kedua crosswalk.

## Cara paparan dibangun ulang, dan validasinya

Pembangunan poligon penuh berhasil; cadangan "paparan induk CW2" tidak dipakai.

1. `c11_peta_cas26.py` (salinan 03a). Poligon desa HDX 2020 ditautkan ke desa PODES 2021/2018/2024 dengan aturan 03a yang sama (kode + nama mirip; nama unik di kecamatan; kode + nama longgar), lalu dilebur per satuan CAS26; satuan tanpa poligon HDX memakai peta BPS 2014, sisanya titik pusat kecamatan. Vintage kode yang menautkan anggota CAS26 ke HDX adalah kode PODES 2021 (lalu 2018, 2024), sama seperti CW2. Nama desa diambil dari `crosswalk_unit_induk2005` (himpunan rekaman 2008–2024 identik). Hasil: 79.816 poligon lewat kode, 94 kode + nama longgar, 64 nama di kecamatan, 817 di luar garis 2005, 837 tidak tertaut (1,03% desa; CW2 1.639). Dari 70.126 satuan dalam cakupan, 69.755 berpoligon (99,47%; HDX 69.465, BPS 2014 290), 331 titik pusat kecamatan, 40 tanpa lokasi. Cakupan poligon CW2 99,41%.
2. `c11_mmi_cas26.py` (salinan 04b; `read_grid` dan `burn_event` tidak diubah). MMI rata-rata tertimbang luas untuk semua 2.114 gempa 1990–2024, sub-sel ≤ 1/600°, nilai titik untuk satuan sangat kecil atau hanya bertitik. 2.047.064 baris satuan×gempa (luas 2.033.653, titik 13.411). Semua gempa dihitung, bukan hanya yang masuk episode atau aturan pencemaran, supaya episode bisa dibentuk ulang persis seperti 04d.
3. `c11_episode_cas26.py` (salinan bagian episode 04d). 214 gempa dengan ≥1 satuan VI+, 153 episode, semuanya dengan himpunan gempa yang identik dengan episode CW2; nomor episode sama.
4. `c11_mmi_alt_titik_cas26.py` (salinan c01b beku): MMI titik dan ShakeMap alternatif pada satuan CAS26.

Validasi (`c11_validasi_paparan_cas26.py`, `c11_validasi_paparan_CAS26.csv`): 66.365 satuan CAS26 (94,64%) punya himpunan anggota tujuh gelombang yang identik dengan satu satuan CW2. Pada 1.915.976 baris satuan×gempa mereka, selisih mutlak MMI maksimum 0,041; hanya 41 baris berselisih di atas 0,001; tidak ada baris yang hanya ada di satu sisi; di tingkat satuan×episode tidak ada perpindahan pita. Selisih yang bukan nol berasal dari 6 satuan yang poligonnya berbeda walau anggotanya sama: 3 satuan kehilangan satu poligon yang di CW2 ditautkan lewat langkah "nama unik di kecamatan" (langkah itu bergantung pada satuan lain di kecamatan yang sama), dan 3 satuan BPS 2014 yang luasnya bergeser di bawah 0,0001 km² karena pemotongan terhadap tutupan HDX. Untuk 3.731 satuan CAS26 yang anggotanya berbeda dari induk CW2: selisih mutlak median 0,012, p95 0,20, maks 3,34, dan 2,46% baris satuan×episode berbeda pita dari induknya.

## Rekaman PODES

`podes_desa_gelombang` 2005 berisi 69.955 desa (belum mencerminkan `podes05_gab.dta` 69.957) dan 2008 berisi 75.378 (tanpa 32 desa SILASTIK). Dua desa Sumba Timur 2005 dan 32 desa Puncak Jaya 2008 punya rekaman menurut CAS26 tetapi tidak punya baris luaran; mereka dimasukkan sebagai anggota dengan semua butir kosong, sehingga di bawah aturan ketat satuannya kosong pada gelombang itu. d3 SILASTIK tidak dibuka. Ke-34 desa itu berada di Nusa Tenggara Timur (gelombang 2005) dan Papua (gelombang 2008); episode yang memakai gelombang itu sebagai pra atau sesudah (Yogyakarta 2005→2008, Sumatera Barat 2008→2011) mengambil T dan C provinsi-sama di Jawa dan Sumatera Barat, jadi rekaman kosong itu tidak menyentuh τ. Ini disimpulkan dari letak provinsinya, tidak dari run terpisah.

## Kode: apa yang berubah dari skrip beku

Skrip beku tidak disentuh; hash `PAP_v2_kode.sha256` dan `PAP_v2.sha256` cocok sebelum dan sesudah. `c11_estimasi_cas26.py` dijalankan `--mode aktual` dan tetap memeriksa hash PAP.

| Salinan | Dari | Baris berubah | Isi perubahan |
|---|---|---|---|
| `c11_konfig_cas26.py` | `c00_konfig.py` | 5 dibuang, 29 ditambah | crosswalk dibaca dari `CROSSWALK_USULAN_v3.txt`; path paparan CAS26; `SUFX = "_CAS26"`; fungsi `muat_crosswalk_cas26` (cakupan satuan). Tanggal, ambang, aturan episode, benih, konstanta inferensi tidak berubah. |
| `c11_sampel_cas26.py` | `c01_sampel.py` | 29 / 63 | modul konfig; baris crosswalk; fungsi `tambah_rekaman_kosong` (34 rekaman kosong); masukan paparan; assert reproduksi panel G1 CW2 dibuang (tidak ada padanannya); fungsi `panel_2000_2003_cas26`; akhiran nama keluaran. `agregasi`, `kontaminasi`, `tabel_episode`, `pita`, `b12` tidak berubah. |
| `c11_estimasi_cas26.py` | `c02_estimasi.py` | 10 / 15 | dua baris import, baris `SUF`, tujuh nama berkas masukan, docstring. Tidak ada baris estimasi atau inferensi yang berubah. |
| `c11_mmi_alt_titik_cas26.py` | `c01b_mmi_alt_titik.py` | 8 / 9 | modul konfig, nama log, tiga berkas masukan, nama keluaran. |
| `c11_peta_cas26.py` | `03a_peta_satuan.py` | 44 / 45 | pemetaan desa→satuan (fungsi `muat_cw`), path keluaran, blok QA markdown diganti satu baris log (QA asli mencetak kode desa). |
| `c11_mmi_cas26.py` | `04b_mmi_satuan.py` | 34 / 17 | poligon dan titik satuan, path keluaran, blok QA diganti satu baris log. |
| `c11_episode_cas26.py` | `04d_episode_waktu.py` | bagian episode saja | masukan, penyelarasan nomor episode, keluaran; bagian jadwal dan satuan×gelombang tidak disalin. |
| `c03_honestdid.do`, `c04_boottest.do` | beku | 0 | dipanggil dengan argumen `_CAS26`; tidak disalin. |

Tiga keputusan yang saya ambil dan catat di log sebelum run, karena tidak ada padanan langsungnya:

- Cakupan satuan = satuan CAS26 yang memuat rekaman 2005 mana pun, termasuk 656 rekaman Nias 2005 milik Cassidy. Ini padanan `in_2005_unit` CW2, yang juga memuat desa Nias tanpa data 2005. Kolom `in_2005_unit` di berkas CAS26 lebih sempit (hanya satuan dengan desa 2005 berdata) dan tidak dipakai, supaya 656 satuan Nias tidak hilang dari gelombang-gelombang kemudian.
- Riwayat 2000/2003 (hanya untuk heterogenitas riwayat dan pencocokan R8 pada pasangan berawal 2005) diambil dari satuan CW2 induk; 22 satuan CAS26 punya lebih dari satu induk.
- Baris B12 dihitung kode salinan dengan paparan diturunkan lewat satuan CAS26; angkanya (−0,92) bukan padanan baris R7 naskah dan tidak dilaporkan.

## Tabel episode

Jumlah satuan sesudah aturan pencemaran, sebelum syarat luaran tidak kosong di kedua gelombang (`C1_tabel_episode.csv`, `C1_tabel_episode_CAS26.csv`).

| Episode | Pasangan | T CW2 | T CAS26 | C CW2 | C CAS26 |
|---|---|---|---|---|---|
| Yogyakarta 2006 | 2005→2008 | 28 | 28 | 1.966 | 1.967 |
| Sumatera Barat 2009 | 2008→2011 | 436 | 449 | 20 | 20 |
| Pidie Jaya 2016 | 2014→2018 | 536 | 538 | 2.489 | 2.462 |
| Lombok 2018 | 2018→2021 | 85 | 87 | 198 | 206 |
| Palu 2018 | 2018→2021 | 215 | 228 | 453 | 484 |
| Cianjur 2022 | 2021→2024 | 67 | 67 | 683 | 685 |
| Maluku 2023 | 2021→2024 | 21 | 21 | 268 | 273 |

Himpunan tujuh episode utama bertahan, begitu pula himpunan delapan episode spesifikasi v1 dan pasangan plasebo yang layak per episode. Perluasan VI bertambah satu episode (ep 117, gempa 20 Desember 2015, 1 satuan T) dari empat menjadi lima, sehingga baris R4 perluasan memakai 12 episode, bukan 11.

## Angka berdampingan

Semua dalam poin persentase; selang = inversi Fisher 95% dari 2.000 undian (benih 20261111).

| Besaran | CW2 (`c02_estimasi.csv`) | CAS26 (`c02_estimasi_CAS26.csv`) |
|---|---|---|
| τ | −0,47 [−3,79; 2,68], p 0,775 | −0,23 [−2,97; 2,93], p 0,991 |
| Dasar (rata-rata pra T) | 3,57 | 3,11 |
| SD undian plasebo; MDE | 1,74; 4,88 | 1,56; 4,38 |
| τ^A | −1,38 [−2,95; 0,83], p 0,304 | −1,69 [−3,01; 0,42], p 0,169 |
| Spesifikasi v1 (8 episode) | −1,42 [−4,13; 1,38] | −1,23 [−3,55; 1,61] |
| τ berbobot n_T | +0,91 [−5,57; 6,42] | +1,01 [−4,54; 6,38] |
| CV3: SE; selang t(6) | 1,95; [−5,25; 4,31] | 1,90; [−4,87; 4,41] |
| WCR-C: p; selang | 0,825; [−4,73; 4,46] | 0,903; [−4,38; 4,55] |
| Buang-satu episode | [−2,08; 0,68] | [−1,79; 0,88] |
| Lead −2 / −3 / −4 / −5 | +0,55 / −0,31 / −1,31 / −2,17 | +1,84 / +0,80 / −0,69 / −1,01 |
| Wald tiga lead | 0,59, p 0,898 | 2,10, p 0,551 |
| Daya pra-tren (50% / 100% dasar) | 0,34 / 0,92 | 0,39 / 0,95 |
| HonestDiD, kov. RI, M̄ = 0,5 | [−6,88; 6,26] | [−6,17; 5,89] |
| HonestDiD, kov. RI, M̄ = 1 | [−10,83; 10,30] | [−10,15; 9,30] |
| Titik patah M̄ (memuat nol) | 0 | 0 |
| Tahap pertama F_T (4 episode); SE CV3 | 50,56; 9,44 | 49,99; 9,98 |
| F_VI / F_VII / F_VIII | 33,97 / 47,48 / 86,29 | 34,02 / 47,01 / 85,97 |

τ_e per episode (CW2 → CAS26): Yogyakarta +0,10 → +0,10; Sumatera Barat +9,16 → +9,14; Pidie Jaya −1,40 → −1,39; Lombok −4,59 → −4,09; Palu −7,38 → −6,91; Cianjur +0,47 → +0,47; Maluku +0,33 → +1,07. Satuan T dengan luaran di kedua gelombang: 1.382 → 1.412.

Cek independen (`c11_cek_independen_cas26.py`): τ dan ketujuh τ_e dihitung ulang dengan pandas dari data desa, crosswalk, dan MMI per gempa, tanpa membaca keluaran `c01_*_CAS26` dan tanpa mengimpor kode c11 lain; semuanya, beserta jumlah T dan C, sama dengan `c11_estimasi` sampai empat desimal.

## Tafsir

Hasil nol berbatas bertahan. Estimasi bergeser 0,24 pp ke arah nol, jauh di dalam SD plasebo (1,6–1,7 pp), dan tidak ada tanda yang berbalik di tingkat episode; Sumatera Barat tetap +9 dengan 20 pembanding, Palu dan Lombok tetap negatif. Presisi sedikit lebih baik (SD plasebo 1,56 lawan 1,74).

Yang berubah dan memengaruhi kalimat klaim bila kelak CAS26 menjadi crosswalk utama:

- "Menyingkirkan kenaikan di atas 75% dasar" menjadi 94% dasar pada CAS26. Batas dalam poin hampir sama; yang turun adalah dasarnya, 3,57 → 3,11. Dari selisih 0,47 pp, 0,34 berasal dari Maluku 2023, yang rata-rata pra kelompok T-nya 2,38% di CW2 (satu satuan gabungan bernilai 0,5 dari 21) dan 0% di CAS26; Palu menyumbang 0,10. Klaim relatif terhadap dasar jadi peka terhadap satu satuan di episode terkecil.
- Batas bawah −2,97 berada sedikit di atas minus dasar (−3,11), jadi kalimat "tidak menyingkirkan penurunan apa pun" tidak berlaku persis pada CAS26 untuk selang Fisher; selang CV3 dan WCR tetap memuat minus dasar.
- Lead −2 naik dari +0,55 ke +1,84 (p 0,18), terutama karena Sumatera Barat (−5,29 → −2,56) dan Maluku (−4,84 → −0,67). Wald gabungan tetap tidak menolak (p 0,55), dan itu bukan validasi tren paralel di kedua crosswalk.
- τ^A sedikit lebih negatif dan p-nya 0,17; tetap bukan uji tambahan menurut aturan tafsir PAP.

## Perubahan pada naskah

- `c07_tabel.py`: `a1` membaca `c02_estimasi_CAS26.csv` dan menambah satu baris sesudah baris crosswalk terbaik kedua, "Alternative crosswalk: Cassidy et al. (2026) lineage (exploratory)", berkode "---" karena tidak ada di butir 12 PAP; catatan tabel mendapat satu kalimat. Hanya `tab_A1_ketahanan.tex` yang berubah; sepuluh tabel lain identik per byte.
- `main.tex`: satu kalimat di akhir paragraf terakhir subbagian Robustness; subbagian baru B.6 "An alternative village crosswalk released after the plan was frozen" (tiga paragraf: perbandingan atrisi, cara, hasil). Perbandingan atrisi menyebut kedua basis secara eksplisit: 0,35% lawan 0,50% pada 69.955 desa (angka beku bagian data), dan 0,31% lawan 0,45% pada basis mutakhir 69.957. Bagian data, abstrak, intro, hasil utama, dan lampiran PAP tidak disentuh.
- `references.bib`: entri `CassidyMerdikawatiVelayudhan2026` (working paper; data dan kode PODES Merge, DOI 10.5281/zenodo.24172713).
- Kompilasi `bangun.sh`: 0 galat, 0 rujukan tak terdefinisi, 0 overfull di atas 10 pt, 49 halaman (sebelumnya 48). Halaman 32 (pustaka), 35 (Tabel A1), 44–45 (B.6) dibaca.
- `c00_master.sh`: blok G (langkah c11, c03/c04 berargumen `_CAS26`, cek independen) sebelum c05/c07; manifest ditulis ke `HASIL_BEKU_v2_2.sha256` (93 berkas, `shasum -c` lolos semua). `HASIL_BEKU_v2.sha256` dan `HASIL_BEKU_v2_1.sha256` tidak diubah.

## Yang tampak janggal atau belum dikerjakan

- `c00_master.sh` yang baru lolos cek sintaks tetapi belum dijalankan ujung ke ujung; setiap langkah c11 dijalankan satu per satu dengan perintah yang sama. Manifest v2_2 ditulis dari berkas di disk dengan perintah manifest master.
- `HASIL_BEKU_v2_1.sha256` kini gagal untuk satu berkas, `tab_A1_ketahanan.tex`, karena tabel itu mendapat baris baru. Itu memang akibat yang diminta; 59 berkas lain masih cocok.
- Teks Inggris di `A2_cassidy2026.md` menyebut CW2 "99,55 persen"; nilai tepatnya 99,547%, dan naskah memakai bentuk atrisi (0,45%).
- Catatan Tabel A1 menulis "codes follow item 12 of the pre-analysis plan"; baris baru berkode "---" dan dijelaskan di kalimat terakhir catatan.
- Entri pustaka Cassidy et al. ditulis dari sitasi di `A2_cassidy2026.md`; judul working paper dan DOI tidak saya cek ulang ke sumbernya di sesi ini.
- Nama estimand `tau_v1_cw2` di CSV CAS26 adalah warisan nama kolom c02; isinya spesifikasi v1 pada satuan CAS26.
- `/ai-sweep` belum dijalankan atas tiga paragraf baru.
- Berkas `c11_units_peta_CAS26.gpkg` berukuran 290 MB di `v2_fable/4. cleandata`.
