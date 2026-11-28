# k01 QA: panel konflik ACLED dan SNPK per sumber (G1, tanpa paparan)

Dibangun 2026-11-21 07:44 oleh `1. dofiles/k01_konflik_bangun.py` (log `2. log/k01_konflik_bangun.log`; deviasi D86b). Tidak ada berkas paparan yang dibuka, dan tidak ada luaran yang dipasangkan, dikorelasikan, digambar, atau diregresikan terhadap paparan. Isi laporan ini hanya sebaran luaran tanpa paparan (gerbang G1). ACLED dan SNPK tidak pernah digabung.

## 0. Status holdout (diperiksa 21 Nov 2026 dari log deviasi, PAP, dan skrip; bukan dari ingatan)

Kedua sumber SUDAH pernah dipasangkan dengan guncangan gempa, dan hasilnya sudah dilihat. Yang belum pernah adalah pemasangan dengan indeks paparan kumulatif (indeks promotor dan saudaranya, D56–D85) dan dengan panel satuan ACLED bulanan/tahunan yang dibangun di sini. Rinciannya:

1. Proyek induk `2. paper 1` (8 Nov, `quality_reports/log_deviasi.md`, E27–E30, `g5_07_acled_indonesia.py`): ACLED Indonesia ditempatkan ke satuan desa (presisi 1–2) dan dipasangkan dengan episode gempa MMI ≥ VII vs IV–V, jendela ±24 bulan, 5 episode. Hasil terlihat: semua kejadian +0,15 pp [−0,98; 1,29], kekerasan kolektif +0,19, protes +0,26, pra-tren gagal (−1,22, p 0,001). Per episode: Lombok +2,98 pp, Palu −1,48 pp (dikutip di referee simulasi 8 Nov). E31–E34: ACLED global dipasangkan dengan desain grid global (termasuk sel Indonesia).
2. Proyek induk (9 Nov, E61, `g5_17_validasi.py`): SNPK 2007–2014 (kecamatan × gelombang) dan ACLED (satuan × gelombang 2018–2024) dibandingkan dengan laporan perkelahian massal PODES. Tanpa paparan.
3. v2_fable (13 Nov, `PAP_bulanan_v1.md`, `m01_panel_bulanan.py`, `m02_estimasi_bulanan.py`): SNPK (konflik jenis_kek 1; komunal 88881/88884/88885; 18 provinsi, gempa 2007–2012) dan ACLED (Political violence, gempa 2017–2023) pada kecamatan × bulan relatif, T = MMI kecamatan ≥ VI vs IV–V. Hasil per sumber terlihat (sesudah koreksi): SNPK +0,96 pp [−1,54; 3,46], 9 gempa; ACLED +0,48 pp [−0,33; 1,28], 8 gempa; sebelum koreksi gabungan +0,64 dan per sumber +0,71/+0,55. Tercatat juga di PAP_v4.md baris 21–22.
4. v2_fable (15 Nov, PAP v4 §5, `d35_snpk_pelaporan_v4.py`): SNPK dipasangkan ke satuan CAS26-R dan gelombang PODES pada desain A1 (guncangan ≥ VI). Run pertama yang salah memperlihatkan τ_S +4,16 [−6,76; 15,07]; run koreksi gagal gerbang (4 gempa efektif), hanya hitungan dilaporkan.
5. v2_fable (16 Nov, D32(g), `d49_validasi_snpk_v4.py`, Tabel A20 naskah v4): validasi butir PODES terhadap SNPK di kecamatan yang sama; tanpa paparan.
6. `PAP_v5_draf_paparan_berulang.md` (17 Nov) mengusulkan ACLED sebagai holdout untuk paparan kumulatif; grep seluruh `v2_fable/1. dofiles` menemukan ACLED/SNPK hanya di m00, m01, m02, d35, d49, d50 — tidak di skrip indeks (p-series). Catatan memori menyebut juga penautan ACLED di proyek arsip lama (skrip `08_acled_event_join.py`, naskah wd lama); tidak diperiksa ulang di sini.

Bacaan untuk PAP: tidak ada sumber yang segar terhadap 'guncangan gempa' secara umum. Keduanya segar hanya terhadap indeks paparan kumulatif dan terhadap spesifikasi satuan × waktu yang belum pernah dijalankan. Karena indeks berkorelasi 0,72 (dalam desa) dengan akumulasi ShakeMap (D84), hasil butir 1, 3, dan 4 informatif tentang arah yang mungkin dan wajib diungkap di PAP. Bagian SNPK yang benar-benar belum pernah disentuh adalah 1997 s.d. Maret 2004 (butir 3 memakai gempa 2007–2012 dengan jendela ±24 bulan, jadi bulan sejak 2005; butir 4 memakai jendela ingatan gelombang 2005–2014, yang untuk gelombang 2005 mulai April 2004): untuk bulan-bulan itu tidak ada pemasangan dengan paparan yang tercatat.

## 1. ACLED

Cakupan resmi ACLED untuk Indonesia mulai 1/2015 (daftar cakupan negara ACLED, salinan lokal `acled_cakupan_negara_2026-11-08.csv`). Berkas unduhan berakhir 7 Oktober 2025, sehingga panel memakai 2015-01 s.d. 2025-09; kejadian 1–7 Oktober 2025 dibuang. Tahun 2025 di panel tahunan hanya sembilan bulan (`n_bulan` = 9). Dokumentasi lokal tidak mencatat perubahan cakupan lain; jumlah kejadian per tahun dan skala sumber (di bawah) menunjukkan liputan yang naik tajam sejak 2018, yang harus dianggap perubahan pencatatan, bukan perubahan konflik.

Skema aktor di berkas ini adalah skema teks ACLED yang baru (bukan kode angka lama; kode lama 4 = identity militia). Jenis aktor yang ada di inter1/inter2: Civilians, External/Other forces, Political militia, Protesters, Rebel group, Rioters, State forces. **Identity militia tidak muncul sama sekali** (0 kejadian), sehingga keluarga komunal praktis = sub_event_type Mob violence.

### 1.1 Pemetaan keluarga (event_type × sub_event_type; notes tidak dipakai)

| disorder_type | event_type | sub_event_type | a_komunal | a2_kerusuhan | b_kekerasan | c_protes | n |
|---|---|---|---|---|---|---|---|
| Demonstrations | Protests | Peaceful protest | 0 | 0 | 0 | 1 | 18,073 |
| Demonstrations | Protests | Protest with intervention | 0 | 0 | 0 | 1 | 812 |
| Demonstrations | Riots | Violent demonstration | 0 | 1 | 1 | 0 | 1,001 |
| Political violence | Battles | Armed clash | 0 | 0 | 1 | 0 | 661 |
| Political violence | Battles | Government regains territory | 0 | 0 | 1 | 0 | 2 |
| Political violence | Explosions/Remote violence | Air/drone strike | 0 | 0 | 1 | 0 | 47 |
| Political violence | Explosions/Remote violence | Grenade | 0 | 0 | 1 | 0 | 5 |
| Political violence | Explosions/Remote violence | Remote explosive/landmine/IED | 0 | 0 | 1 | 0 | 19 |
| Political violence | Explosions/Remote violence | Suicide bomb | 0 | 0 | 1 | 0 | 10 |
| Political violence | Riots | Mob violence | 1 | 1 | 1 | 0 | 971 |
| Political violence | Violence against civilians | Abduction/forced disappearance | 0 | 0 | 1 | 0 | 31 |
| Political violence | Violence against civilians | Attack | 0 | 0 | 1 | 0 | 1,084 |
| Political violence | Violence against civilians | Sexual violence | 0 | 0 | 1 | 0 | 37 |
| Political violence; Demonstrations | Protests | Excessive force against protesters | 0 | 0 | 0 | 1 | 46 |
| Strategic developments | Strategic developments | Agreement | 0 | 0 | 0 | 0 | 2 |
| Strategic developments | Strategic developments | Arrests | 0 | 0 | 0 | 0 | 127 |
| Strategic developments | Strategic developments | Change to group/activity | 0 | 0 | 0 | 0 | 23 |
| Strategic developments | Strategic developments | Disrupted weapons use | 0 | 0 | 0 | 0 | 59 |
| Strategic developments | Strategic developments | Looting/property destruction | 0 | 0 | 0 | 0 | 330 |
| Strategic developments | Strategic developments | Non-violent transfer of territory | 0 | 0 | 0 | 0 | 2 |
| Strategic developments | Strategic developments | Other | 0 | 0 | 0 | 0 | 126 |

Keluarga: `a_komunal` = Mob violence atau Identity militia; `a2_kerusuhan` = semua Riots (Mob violence + Violent demonstration); `b_kekerasan` = Battles + Violence against civilians + Explosions/Remote violence + Riots; `c_protes` = Protests (termasuk Protest with intervention dan Excessive force against protesters). Strategic developments tidak masuk keluarga mana pun. `tewas_*` = jumlah fatalities ACLED per keluarga.

Interaksi pada Mob violence (8 terbanyak): Rioters-Civilians 306; Rioters-Rioters 270; Rioters only 195; State forces-Rioters 177; Rioters-External/Other forces 20; Political militia-Rioters 3.

### 1.2 Kejadian dibaca, disimpan, ditautkan

Label country selain Indonesia yang dibuang: Pacific Ocean 216, Indian Ocean 17.

| index | n |
|---|---|
| dibaca | 23,793 |
| Indonesia | 23,560 |
| dalam periode 2015-01..2025-09 | 23,468 |
| presisi 1 | 22,581 |
| presisi 1 tertaut satuan | 22,373 |
| presisi 1 tak tertaut (di luar poligon) | 208 |
| presisi 1-2 tertaut kecamatan HDX | 23,321 |
| presisi 1-3 tertaut kabupaten HDX | 23,431 |

Presisi lokasi (geo_precision) dalam periode: 1 = 96.2%; 2 = 3.3%; 3 = 0.5%. Presisi waktu (time_precision): 1 = 22,892; 2 = 488; 3 = 88 (2 = minggu, 3 = bulan; bulan diambil dari event_date).

Presisi 1 ditempatkan ke tepat satu satuan lewat titik-dalam-poligon (poligon terkecil bila tumpang tindih; 0 kejadian jatuh di > 1 poligon). Presisi 2 hanya ke kecamatan HDX 2020 (`k01_acled_kecamatan_*`, presisi 1–2), presisi 3 hanya ke kabupaten HDX 2020 (`k01_acled_kabupaten_*`, presisi 1–3; kolom `*_p12` = hanya presisi 1–2).

**Uji hitung ganda:** lulus. Setiap event_id_cnty unik dan tertaut ke paling banyak satu satuan (22,373 kejadian tertaut satuan; maksimum satuan per kejadian = 1). Jumlah per keluarga di panel tahunan sama persis dengan jumlah kejadian tertaut.

Kejadian per presisi dan tahun:

| geo_precision | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 557 | 409 | 310 | 1,013 | 1,558 | 1,872 | 2,162 | 3,395 | 3,511 | 3,923 | 3,871 | 22,581 |
| 2 | 45 | 23 | 20 | 70 | 64 | 120 | 72 | 61 | 67 | 124 | 110 | 776 |
| 3 | 5 | 3 | 3 | 10 | 10 | 20 | 21 | 3 | 9 | 13 | 14 | 111 |
| All | 607 | 435 | 333 | 1,093 | 1,632 | 2,012 | 2,255 | 3,459 | 3,587 | 4,060 | 3,995 | 23,468 |

Skala sumber per tahun (dari kolom source_scale):

| tahun | International | Local partner-Other | Local partner-Regional | National | National-International | National-Regional | New media | New media-International | New media-National | New media-Subnational | Other | Other-International | Other-National | Other-New media | Other-Regional | Other-Subnational | Regional | Subnational | Subnational-International | Subnational-National |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2015 | 28 | 0 | 6 | 442 | 3 | 0 | 0 | 0 | 0 | 0 | 119 | 2 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016 | 0 | 0 | 0 | 286 | 1 | 0 | 0 | 0 | 0 | 0 | 132 | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | 20 | 0 | 1 | 193 | 0 | 0 | 0 | 0 | 0 | 0 | 110 | 1 | 3 | 0 | 1 | 0 | 1 | 3 | 0 | 0 |
| 2018 | 48 | 1 | 2 | 924 | 7 | 0 | 0 | 0 | 0 | 0 | 56 | 5 | 18 | 1 | 0 | 5 | 1 | 23 | 1 | 1 |
| 2019 | 52 | 2 | 3 | 1,394 | 8 | 2 | 0 | 0 | 0 | 0 | 96 | 1 | 22 | 0 | 1 | 4 | 6 | 36 | 0 | 5 |
| 2020 | 13 | 0 | 20 | 1,800 | 6 | 1 | 19 | 0 | 4 | 0 | 41 | 1 | 31 | 0 | 0 | 10 | 3 | 58 | 0 | 5 |
| 2021 | 8 | 0 | 14 | 1,996 | 8 | 0 | 66 | 1 | 9 | 2 | 85 | 1 | 24 | 0 | 0 | 0 | 0 | 38 | 0 | 3 |
| 2022 | 0 | 0 | 9 | 3,284 | 2 | 0 | 16 | 1 | 6 | 1 | 70 | 0 | 11 | 3 | 0 | 4 | 1 | 41 | 0 | 10 |
| 2023 | 3 | 0 | 5 | 3,343 | 4 | 0 | 13 | 0 | 3 | 1 | 74 | 0 | 33 | 5 | 0 | 4 | 1 | 88 | 0 | 10 |
| 2024 | 3 | 0 | 22 | 3,799 | 0 | 0 | 20 | 0 | 12 | 2 | 62 | 0 | 14 | 15 | 0 | 6 | 0 | 86 | 1 | 18 |
| 2025 | 0 | 0 | 25 | 3,776 | 0 | 0 | 23 | 0 | 11 | 0 | 74 | 0 | 24 | 7 | 0 | 4 | 0 | 41 | 0 | 10 |

### 1.3 Kejadian per provinsi (admin1) × tahun

| admin1 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Aceh | 35 | 9 | 13 | 48 | 81 | 61 | 62 | 101 | 134 | 102 | 106 |
| Bali | 6 | 8 | 5 | 8 | 13 | 16 | 22 | 38 | 28 | 35 | 26 |
| Bangka-Belitung | 3 | 3 | 0 | 9 | 13 | 13 | 11 | 28 | 48 | 41 | 26 |
| Banten | 9 | 2 | 3 | 19 | 29 | 51 | 70 | 90 | 72 | 109 | 107 |
| Bengkulu | 0 | 1 | 1 | 8 | 6 | 7 | 12 | 36 | 21 | 20 | 48 |
| Central Java | 24 | 25 | 20 | 57 | 94 | 89 | 103 | 220 | 198 | 260 | 340 |
| Central Kalimantan | 1 | 0 | 0 | 1 | 6 | 4 | 7 | 28 | 28 | 30 | 41 |
| Central Papua | 36 | 27 | 50 | 47 | 63 | 122 | 173 | 117 | 143 | 241 | 211 |
| Central Sulawesi | 14 | 12 | 3 | 9 | 19 | 24 | 38 | 52 | 58 | 71 | 109 |
| East Java | 73 | 28 | 20 | 135 | 195 | 204 | 224 | 324 | 324 | 359 | 314 |
| East Kalimantan | 6 | 2 | 1 | 5 | 24 | 71 | 53 | 69 | 53 | 60 | 78 |
| East Nusa Tenggara | 11 | 2 | 2 | 13 | 14 | 25 | 59 | 96 | 61 | 77 | 92 |
| Gorontalo | 0 | 3 | 1 | 1 | 1 | 7 | 3 | 32 | 32 | 36 | 26 |
| Highland Papua | 26 | 22 | 8 | 57 | 85 | 52 | 117 | 81 | 161 | 152 | 145 |
| Jakarta | 109 | 68 | 61 | 165 | 201 | 198 | 255 | 365 | 438 | 503 | 402 |
| Jambi | 10 | 7 | 2 | 24 | 19 | 28 | 23 | 51 | 63 | 38 | 47 |
| Lampung | 4 | 6 | 2 | 10 | 20 | 15 | 16 | 42 | 59 | 50 | 62 |
| Maluku | 3 | 2 | 3 | 3 | 7 | 39 | 40 | 57 | 56 | 65 | 96 |
| North Kalimantan | 2 | 2 | 0 | 3 | 4 | 5 | 16 | 24 | 21 | 14 | 22 |
| North Maluku | 0 | 4 | 5 | 7 | 8 | 8 | 6 | 36 | 62 | 56 | 63 |
| North Sulawesi | 3 | 5 | 3 | 10 | 7 | 19 | 34 | 44 | 36 | 32 | 29 |
| North Sumatra | 21 | 26 | 7 | 36 | 96 | 114 | 124 | 184 | 157 | 189 | 168 |
| Papua | 31 | 32 | 26 | 44 | 64 | 75 | 84 | 90 | 150 | 136 | 73 |
| Riau | 15 | 9 | 4 | 33 | 28 | 26 | 30 | 62 | 40 | 21 | 59 |
| Riau Islands | 16 | 6 | 0 | 13 | 18 | 26 | 31 | 48 | 54 | 39 | 44 |
| South Kalimantan | 0 | 0 | 3 | 6 | 12 | 21 | 31 | 57 | 32 | 43 | 39 |
| South Papua | 4 | 10 | 9 | 23 | 20 | 24 | 13 | 14 | 14 | 25 | 24 |
| South Sulawesi | 26 | 37 | 25 | 92 | 146 | 194 | 97 | 182 | 141 | 188 | 244 |
| South Sumatra | 10 | 0 | 2 | 12 | 19 | 21 | 25 | 58 | 70 | 77 | 63 |
| Southeast Sulawesi | 3 | 2 | 3 | 7 | 26 | 36 | 48 | 74 | 54 | 74 | 44 |
| Southwest Papua | 8 | 7 | 4 | 5 | 13 | 49 | 63 | 52 | 82 | 101 | 95 |
| West Java | 51 | 35 | 28 | 106 | 146 | 210 | 200 | 323 | 330 | 363 | 351 |
| West Kalimantan | 2 | 2 | 2 | 10 | 17 | 17 | 17 | 50 | 47 | 59 | 48 |
| West Nusa Tenggara | 9 | 2 | 2 | 10 | 23 | 23 | 23 | 93 | 89 | 93 | 115 |
| West Papua | 18 | 14 | 7 | 15 | 27 | 34 | 32 | 58 | 55 | 44 | 41 |
| West Sulawesi | 4 | 2 | 2 | 20 | 26 | 38 | 33 | 86 | 69 | 84 | 72 |
| West Sumatra | 1 | 1 | 1 | 6 | 18 | 20 | 24 | 49 | 56 | 56 | 43 |
| Yogyakarta | 13 | 12 | 5 | 16 | 24 | 26 | 36 | 48 | 51 | 117 | 82 |

### 1.4 Sebaran luaran satuan × tahun (dalam cakupan; tanpa paparan)

Semesta 70,126 satuan; 69,755 punya poligon dan dicakup, 371 tanpa poligon diberi kosong (cakupan = 0).

| tahun | n_kunci | a_komunal_jumlah | a_komunal_pangsa>=1 | a_komunal_maks | a2_kerusuhan_jumlah | a2_kerusuhan_pangsa>=1 | a2_kerusuhan_maks | b_kekerasan_jumlah | b_kekerasan_pangsa>=1 | b_kekerasan_maks | c_protes_jumlah | c_protes_pangsa>=1 | c_protes_maks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2015 | 69,755 | 40 | 0.0005 | 2 | 69 | 0.0008 | 4 | 149 | 0.0014 | 5 | 388 | 0.0018 | 52 |
| 2016 | 69,755 | 26 | 0.0003 | 3 | 46 | 0.0005 | 4 | 93 | 0.0008 | 5 | 304 | 0.0014 | 28 |
| 2017 | 69,755 | 9 | 0.0001 | 2 | 25 | 0.0002 | 3 | 91 | 0.0006 | 12 | 207 | 0.0012 | 32 |
| 2018 | 69,755 | 34 | 0.0004 | 2 | 73 | 0.0008 | 7 | 160 | 0.0013 | 7 | 825 | 0.0031 | 99 |
| 2019 | 69,755 | 60 | 0.0007 | 7 | 171 | 0.0015 | 14 | 321 | 0.0024 | 17 | 1,159 | 0.004 | 109 |
| 2020 | 69,755 | 75 | 0.0009 | 6 | 213 | 0.002 | 14 | 349 | 0.003 | 15 | 1,457 | 0.0059 | 103 |
| 2021 | 69,755 | 90 | 0.0012 | 3 | 159 | 0.0019 | 5 | 359 | 0.0029 | 15 | 1,697 | 0.0059 | 131 |
| 2022 | 69,755 | 64 | 0.0008 | 3 | 172 | 0.0017 | 7 | 312 | 0.0027 | 11 | 3,024 | 0.0093 | 221 |
| 2023 | 69,755 | 92 | 0.0011 | 4 | 209 | 0.0021 | 6 | 417 | 0.0032 | 22 | 2,988 | 0.0104 | 266 |
| 2024 | 69,755 | 191 | 0.0021 | 7 | 330 | 0.0032 | 11 | 521 | 0.0041 | 19 | 3,270 | 0.0107 | 303 |
| 2025 | 69,755 | 199 | 0.0022 | 6 | 392 | 0.0035 | 20 | 605 | 0.0046 | 22 | 3,154 | 0.0116 | 235 |

## 2. SNPK (NVMS)

Kode lokasi: menurut FAQ NVMS, semua kejadian diberi kode BPS 2011 apa pun tahun kejadiannya (provinsi dan kabupaten mengikuti batas 2008; kecamatan dan desa tidak disesuaikan dengan pemekaran). Data mengonfirmasi: kode kecamatan cocok 99,5–100% dengan vintage 2011 untuk setiap tahun 1997–2014, sedangkan vintage 2005 hanya 82–95%. Karena itu vintage 2011 dipakai untuk semua tahun, bukan vintage terdekat tahun kejadian; kode yang tidak ada di 2011 (misalnya Kalimantan Utara 65xx, dipakai sejak 2012) diterjemahkan lewat vintage 2014 lalu 2008 bila satuannya menunjuk ke satu kode 2011.

SNPK tidak memuat kode desa, hanya nama desa (desa1–3). Penautan ke satuan memakai desa1: nama yang dinormalkan (huruf besar, tanpa awalan desa/kelurahan/kampung/gampong/nagari, tanpa spasi dan tanda baca) harus cocok persis dengan nama desa PODES di kecamatan kejadian (tier 1; vintage 2011, lalu 2014, 2008) atau, bila tidak ada, di kabupatennya (tier 2), dan harus menunjuk ke satu satuan saja. Nama yang menunjuk ke > 1 satuan tidak ditautkan. Akibatnya panel satuan SNPK hanya memuat kejadian yang desanya disebut media dan namanya cocok; nol di panel satuan berarti tidak ada kejadian TERTAUT, bukan tidak ada kejadian. Panel kecamatan dan kabupaten memuat semua kejadian berkode.

### 2.1 Kategori resmi (meta_tp_kek1_new × jenis_kek) dan keluarga

| meta_tp_kek1_new | 1 Konflik | 2 Kriminalitas | 3 KDRT | 4 Kekerasan dalam Penegakan Hukum |
|---|---|---|---|---|
| 88880 Konflik Lainnya | 3,586 | 0 | 0 | 0 |
| 88881 Konflik Sumber Daya | 7,074 | 0 | 0 | 0 |
| 88882 Konflik Tata Kelola Pemerintah | 3,670 | 0 | 0 | 0 |
| 88883 Konflik Pemilihan dan Jabatan | 3,157 | 0 | 0 | 0 |
| 88884 Konflik Identitas | 5,620 | 0 | 0 | 0 |
| 88885 Konflik Main Hakim Sendiri | 29,226 | 0 | 0 | 0 |
| 88886 Kekerasan dalam Penegakan Hukum | 0 | 0 | 0 | 11,701 |
| 88887 Kriminalitas | 0 | 142,196 | 0 | 0 |
| 88888 KDRT | 0 | 0 | 20,990 | 0 |
| 88889 Konflik Separatisme | 8,522 | 0 | 0 | 0 |

Keluarga: `a_identitas` = 88884 Konflik Identitas; `a_komunal` = 88881 Konflik Sumber Daya + 88884 Konflik Identitas + 88885 Konflik Main Hakim Sendiri (definisi m01, 13 Nov); `b_konflik` = jenis_kek 1 (semua konflik kekerasan, 88880–88885, 88889); `b_semua` = semua kejadian (konflik, kriminalitas, KDRT, kekerasan dalam penegakan hukum). Satu kolom per kategori resmi: `k_sumber_daya` (88881), `k_tata_kelola` (88882), `k_pemilihan_jabatan` (88883), `k_main_hakim_sendiri` (88885), `k_separatisme` (88889), `k_konflik_lainnya` (88880), `penegakan_hukum` (88886), `kriminalitas` (88887), `kdrt` (88888); 88884 = `a_identitas`. SNPK tidak mencatat protes damai, jadi keluarga (c) tidak ada; `demonstrasi_kekerasan` (bentuk kekerasan 3, demonstrasi yang disertai kekerasan) dicatat terpisah dan TIDAK setara dengan `c_protes` ACLED. Dampak: `tewas_*` (kil_total), `cedera_*` (inj_total), `bangunan_rusak_*` (build_dmg_total) untuk a_identitas, a_komunal, b_konflik.

### 2.2 Cakupan provinsi × tahun

Aturan cakupan (NVMS_coverage.xlsx): Kalimantan Barat sejak 1997; Aceh, Maluku, Maluku Utara, Papua, Papua Barat, Kalimantan Tengah, NTT, Sulawesi Tengah sejak 1998; Sumatera Utara, Lampung, NTB, Jawa Timur, Sulawesi Selatan, Sulawesi Utara, DKI Jakarta dan kabupaten/kota Jabodetabek di Jawa Barat (3201, 3216, 3271, 3275, 3276) dan Banten (3603, 3671, 3674) sejak 2005; Kalimantan Timur dan Kalimantan Utara sejak 2012; 16 provinsi lain (dan sisa Jawa Barat dan Banten) hanya 2014. Semua berakhir Desember 2014 (tabel resmi menyebut Jan–Mar 2015, tetapi berkas data berhenti di 2014). Bulan pertama data per provinsi cocok dengan tabel resmi kecuali beberapa kejadian lepas sebelum cakupan (kolom terakhir), yang dibuang dari panel:

| prov | bulan_pertama_data | tahun_awal_resmi | kejadian_sebelum_cakupan |
|---|---|---|---|
| 11 | 1998-01 | 1998 | 0 |
| 12 | 2000-02 | 2005 | 2 |
| 13 | 2012-05 | 2014 | 30 |
| 14 | 2012-05 | 2014 | 30 |
| 15 | 2012-05 | 2014 | 22 |
| 16 | 2004-01 | 2014 | 99 |
| 17 | 2012-06 | 2014 | 21 |
| 18 | 2005-01 | 2005 | 0 |
| 19 | 2012-07 | 2014 | 9 |
| 21 | 2012-05 | 2014 | 60 |
| 31 | 2005-01 | 2005 | 0 |
| 32 | 2005-01 | 2014 | 100 |
| 33 | 2012-05 | 2014 | 80 |
| 34 | 2012-05 | 2014 | 34 |
| 35 | 2005-01 | 2005 | 0 |
| 36 | 2005-01 | 2014 | 14 |
| 51 | 2012-06 | 2014 | 12 |
| 52 | 2005-01 | 2005 | 0 |
| 53 | 1998-01 | 1998 | 0 |
| 61 | 1997-01 | 1997 | 0 |
| 62 | 1998-06 | 1998 | 0 |
| 63 | 2012-06 | 2014 | 18 |
| 64 | 2012-01 | 2012 | 0 |
| 65 | 2012-01 | 2012 | 0 |
| 71 | 2005-01 | 2005 | 0 |
| 72 | 1998-01 | 1998 | 0 |
| 73 | 2005-01 | 2005 | 0 |
| 74 | 2012-06 | 2014 | 24 |
| 75 | 2012-05 | 2014 | 8 |
| 76 | 2012-05 | 2014 | 2 |
| 81 | 1998-01 | 1998 | 0 |
| 82 | 1998-04 | 1998 | 0 |
| 91 | 1998-01 | 1998 | 0 |
| 94 | 1998-01 | 1998 | 0 |

Kejadian per provinsi (kode 2011) × tahun; * = dicakup, J = hanya kabupaten Jabodetabek dicakup:

| prov | 1997 | 1998 | 1999 | 2000 | 2001 | 2002 | 2003 | 2004 | 2005 | 2006 | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 11 | 0 | *228 | *1,185 | *1,645 | *2,626 | *2,400 | *1,935 | *1,536 | *400 | *374 | *574 | *760 | *898 | *742 | *758 | *835 | *628 | *563 |
| 12 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | *3,363 | *2,940 | *2,725 | *2,617 | *2,403 | *2,189 | *2,499 | *2,860 | *3,149 | *3,134 |
| 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 20 | *536 |
| 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 | 15 | *885 |
| 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 16 | *433 |
| 16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 36 | 62 | *2,152 |
| 17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 15 | *1,067 |
| 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | *1,517 | *1,499 | *1,157 | *1,163 | *1,349 | *820 | *835 | *702 | *672 | *723 |
| 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 6 | *277 |
| 21 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 44 | *646 |
| 31 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | *2,339 | *2,123 | *1,902 | *1,363 | *1,382 | *1,021 | *1,188 | *1,270 | *1,087 | *1,051 |
| 32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | J815 | J720 | J516 | J485 | J607 | J490 | J563 | J709 | J598 | *1,607 |
| 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 29 | 51 | *1,232 |
| 34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 26 | *407 |
| 35 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | *5,150 | *5,883 | *4,858 | *5,020 | *4,609 | *3,486 | *3,711 | *3,357 | *2,357 | *2,619 |
| 36 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | J568 | J364 | J242 | J198 | J240 | J195 | J252 | J271 | J239 | *445 |
| 51 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 6 | *502 |
| 52 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | *844 | *839 | *797 | *822 | *573 | *617 | *544 | *675 | *792 | *658 |
| 53 | 0 | *227 | *591 | *767 | *531 | *580 | *956 | *1,015 | *842 | *793 | *700 | *803 | *736 | *669 | *685 | *729 | *656 | *660 |
| 61 | *135 | *292 | *589 | *824 | *1,617 | *1,583 | *1,637 | *1,507 | *1,456 | *1,402 | *1,261 | *1,018 | *1,020 | *692 | *502 | *359 | *310 | *311 |
| 62 | 0 | *12 | *78 | *113 | *365 | *637 | *519 | *379 | *357 | *414 | *399 | *395 | *425 | *401 | *474 | *470 | *558 | *660 |
| 63 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 14 | *390 |
| 64 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | *689 | *785 | *762 |
| 65 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | *126 | *100 | *87 |
| 71 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | *1,723 | *1,579 | *1,899 | *1,341 | *1,652 | *1,413 | *1,497 | *1,435 | *1,522 | *1,664 |
| 72 | 0 | *110 | *147 | *248 | *332 | *532 | *510 | *576 | *375 | *465 | *443 | *460 | *372 | *369 | *345 | *563 | *444 | *372 |
| 73 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | *785 | *587 | *1,140 | *1,246 | *1,377 | *828 | *919 | *799 | *1,247 | *1,224 |
| 74 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 17 | *253 |
| 75 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 3 | *160 |
| 76 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | *39 |
| 81 | 0 | *62 | *296 | *349 | *217 | *152 | *115 | *287 | *296 | *444 | *423 | *530 | *516 | *503 | *383 | *341 | *357 | *289 |
| 82 | 0 | *8 | *23 | *73 | *3 | *3 | *54 | *29 | *128 | *123 | *113 | *161 | *173 | *235 | *255 | *315 | *329 | *327 |
| 91 | 0 | *15 | *14 | *30 | *57 | *21 | *20 | *6 | *330 | *305 | *164 | *321 | *217 | *462 | *404 | *497 | *445 | *476 |
| 94 | 0 | *42 | *47 | *215 | *195 | *236 | *349 | *623 | *1,403 | *1,131 | *1,225 | *1,044 | *1,381 | *1,112 | *1,263 | *1,642 | *1,609 | *1,435 |

Himpunan cakupan seimbang: `seimbang_98` = satuan yang dicakup seluruh 1998–2014 (9 provinsi); `seimbang_05` = dicakup seluruh 2005–2014 (9 + 6 provinsi + Jabodetabek). Satuan yang anggotanya tersebar di > 1 kabupaten dianggap dicakup sejak tahun terakhir di antara kabupaten anggotanya.

### 2.3 Kejadian dibaca, disimpan, ditautkan

| index | n |
|---|---|
| dibaca | 235,742 |
| dalam cakupan resmi | 235,177 |
| di luar cakupan (dibuang dari panel) | 565 |
| dalam cakupan, kode kecamatan ada | 201,168 |
| dalam cakupan, tertaut kecamatan 2011 | 201,131 |
| dalam cakupan, tertaut kabupaten 2011 | 234,875 |
| dalam cakupan, ada nama desa | 102,535 |
| dalam cakupan, tertaut satuan (tier 1) | 75,123 |
| dalam cakupan, tertaut satuan (tier 2) | 5,073 |
| dalam cakupan, tertaut satuan (total) | 80,196 |

Vintage kode yang dipakai (kejadian dalam cakupan):

| index | kecamatan | kabupaten |
|---|---|---|
| 2011 | 200,903 | 234,555 |
| kode 0 | 34,009 | 0 |
| 2014 | 219 | 320 |
| 2008 ambigu | 28 | 0 |
| tak ada | 9 | 302 |
| 2008 | 9 | 0 |

Hasil penautan nama desa (kejadian dalam cakupan):

| tautan_desa | n |
|---|---|
| tanpa nama desa | 132,642 |
| 1: 2011 | 73,534 |
| nama tak cocok | 21,129 |
| 2: 2011 | 4,978 |
| 1: 2008 | 1,268 |
| ambigu (1) | 652 |
| ambigu (2) | 412 |
| 1: 2014 | 321 |
| satuan di luar semesta d01 | 146 |
| 2: 2014 | 61 |
| 2: 2008 | 34 |

Laju tautan per tahun (kejadian dalam cakupan):

| tahun | kejadian | kode_kec_ada | tertaut_kec2011 | tertaut_kab2011 | nama_desa_ada | tertaut_satuan | tertaut_satuan_dari_bernama |
|---|---|---|---|---|---|---|---|
| 1997 | 135 | 0.948 | 0.948 | 1 | 0.356 | 0.222 | 0.625 |
| 1998 | 996 | 0.785 | 0.785 | 0.998 | 0.46 | 0.274 | 0.596 |
| 1999 | 2,970 | 0.868 | 0.868 | 0.997 | 0.416 | 0.236 | 0.568 |
| 2000 | 4,264 | 0.812 | 0.812 | 0.997 | 0.403 | 0.234 | 0.581 |
| 2001 | 5,943 | 0.778 | 0.778 | 0.995 | 0.347 | 0.187 | 0.538 |
| 2002 | 6,144 | 0.761 | 0.761 | 0.993 | 0.323 | 0.17 | 0.528 |
| 2003 | 6,095 | 0.807 | 0.807 | 0.998 | 0.383 | 0.213 | 0.556 |
| 2004 | 5,958 | 0.764 | 0.764 | 0.998 | 0.325 | 0.185 | 0.571 |
| 2005 | 22,691 | 0.834 | 0.834 | 0.999 | 0.319 | 0.237 | 0.743 |
| 2006 | 21,985 | 0.845 | 0.845 | 0.999 | 0.377 | 0.281 | 0.746 |
| 2007 | 20,538 | 0.806 | 0.806 | 0.998 | 0.313 | 0.228 | 0.727 |
| 2008 | 19,747 | 0.823 | 0.823 | 0.998 | 0.362 | 0.268 | 0.74 |
| 2009 | 19,930 | 0.833 | 0.833 | 0.997 | 0.357 | 0.272 | 0.761 |
| 2010 | 16,244 | 0.893 | 0.893 | 1 | 0.557 | 0.464 | 0.834 |
| 2011 | 17,077 | 0.903 | 0.903 | 1 | 0.571 | 0.489 | 0.856 |
| 2012 | 18,596 | 0.908 | 0.908 | 1 | 0.533 | 0.451 | 0.846 |
| 2013 | 17,818 | 0.92 | 0.92 | 1 | 0.545 | 0.465 | 0.853 |
| 2014 | 28,046 | 0.903 | 0.902 | 1 | 0.576 | 0.504 | 0.876 |

Laju tautan per keluarga:

| index | kejadian dalam cakupan | pangsa tertaut kecamatan | pangsa tertaut satuan |
|---|---|---|---|
| a_identitas | 5,577 | 0.868 | 0.418 |
| a_komunal | 41,711 | 0.886 | 0.376 |
| b_konflik | 60,579 | 0.864 | 0.334 |
| b_semua | 235,177 | 0.855 | 0.341 |

**Uji hitung ganda:** lulus. idkejadian unik (235,742); setiap kejadian tertaut ke paling banyak satu satuan, satu kecamatan, dan satu kabupaten. Jumlah per keluarga di panel tahunan satuan sama persis dengan jumlah kejadian tertaut.

### 2.4 Sebaran luaran × tahun (dalam cakupan; tanpa paparan)

Satuan (hanya kejadian bernama desa yang tertaut):

| tahun | n_kunci | a_identitas_jumlah | a_identitas_pangsa>=1 | a_identitas_maks | a_komunal_jumlah | a_komunal_pangsa>=1 | a_komunal_maks | b_konflik_jumlah | b_konflik_pangsa>=1 | b_konflik_maks | b_semua_jumlah | b_semua_pangsa>=1 | b_semua_maks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1997 | 1,529 | 10 | 0.0065 | 1 | 12 | 0.0078 | 1 | 12 | 0.0078 | 1 | 30 | 0.0183 | 2 |
| 1998 | 18,026 | 11 | 0.0004 | 3 | 47 | 0.0022 | 3 | 65 | 0.0028 | 4 | 273 | 0.0113 | 8 |
| 1999 | 18,026 | 157 | 0.0039 | 28 | 218 | 0.0067 | 29 | 330 | 0.0119 | 29 | 702 | 0.0237 | 31 |
| 2000 | 18,026 | 218 | 0.0063 | 14 | 310 | 0.0099 | 15 | 520 | 0.0191 | 16 | 998 | 0.0332 | 18 |
| 2001 | 18,026 | 153 | 0.0047 | 18 | 252 | 0.009 | 18 | 564 | 0.0227 | 20 | 1,110 | 0.0402 | 21 |
| 2002 | 18,026 | 74 | 0.0025 | 5 | 163 | 0.0066 | 6 | 441 | 0.0199 | 7 | 1,047 | 0.0391 | 15 |
| 2003 | 18,026 | 35 | 0.0012 | 4 | 142 | 0.0059 | 7 | 427 | 0.0194 | 7 | 1,297 | 0.0414 | 42 |
| 2004 | 18,026 | 14 | 0.0006 | 5 | 116 | 0.0049 | 6 | 314 | 0.0144 | 7 | 1,105 | 0.0332 | 31 |
| 2005 | 40,360 | 38 | 0.0008 | 2 | 788 | 0.0162 | 5 | 1,012 | 0.0204 | 8 | 5,380 | 0.0751 | 34 |
| 2006 | 40,360 | 47 | 0.0009 | 4 | 931 | 0.0196 | 5 | 1,119 | 0.023 | 6 | 6,182 | 0.0874 | 27 |
| 2007 | 40,360 | 26 | 0.0006 | 4 | 677 | 0.0138 | 10 | 833 | 0.0168 | 11 | 4,678 | 0.0673 | 26 |
| 2008 | 40,360 | 33 | 0.0007 | 3 | 834 | 0.0174 | 8 | 1,084 | 0.0213 | 18 | 5,286 | 0.077 | 38 |
| 2009 | 40,360 | 45 | 0.0009 | 4 | 864 | 0.0178 | 17 | 1,078 | 0.0219 | 20 | 5,419 | 0.0804 | 51 |
| 2010 | 40,360 | 209 | 0.0035 | 15 | 1,532 | 0.0296 | 16 | 1,867 | 0.0345 | 17 | 7,542 | 0.1 | 39 |
| 2011 | 40,360 | 248 | 0.0042 | 8 | 1,848 | 0.0344 | 12 | 2,180 | 0.0393 | 15 | 8,343 | 0.11 | 44 |
| 2012 | 41,704 | 317 | 0.0054 | 13 | 1,998 | 0.0357 | 15 | 2,431 | 0.0423 | 15 | 8,380 | 0.1088 | 49 |
| 2013 | 41,704 | 290 | 0.0051 | 8 | 1,854 | 0.0323 | 13 | 2,285 | 0.0384 | 16 | 8,278 | 0.1025 | 42 |
| 2014 | 70,126 | 404 | 0.0046 | 12 | 3,112 | 0.0328 | 22 | 3,693 | 0.0383 | 23 | 14,146 | 0.1086 | 50 |

Kecamatan 2011 (semua kejadian berkode kecamatan):

| tahun | n_kunci | a_identitas_jumlah | a_identitas_pangsa>=1 | a_identitas_maks | a_komunal_jumlah | a_komunal_pangsa>=1 | a_komunal_maks | b_konflik_jumlah | b_konflik_pangsa>=1 | b_konflik_maks | b_semua_jumlah | b_semua_pangsa>=1 | b_semua_maks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1997 | 175 | 22 | 0.0971 | 2 | 43 | 0.1314 | 9 | 44 | 0.1314 | 9 | 128 | 0.2343 | 30 |
| 1998 | 1,817 | 26 | 0.0105 | 4 | 133 | 0.0446 | 10 | 191 | 0.0572 | 10 | 782 | 0.1414 | 42 |
| 1999 | 1,817 | 337 | 0.038 | 86 | 533 | 0.0875 | 87 | 1,119 | 0.1447 | 90 | 2,579 | 0.2273 | 132 |
| 2000 | 1,817 | 461 | 0.0462 | 83 | 745 | 0.0958 | 86 | 1,755 | 0.1827 | 88 | 3,462 | 0.2532 | 170 |
| 2001 | 1,817 | 297 | 0.0424 | 52 | 630 | 0.0952 | 56 | 2,379 | 0.2031 | 92 | 4,625 | 0.2845 | 318 |
| 2002 | 1,817 | 139 | 0.0215 | 28 | 506 | 0.0837 | 40 | 2,241 | 0.1866 | 62 | 4,676 | 0.2906 | 240 |
| 2003 | 1,817 | 64 | 0.0138 | 8 | 465 | 0.0814 | 63 | 1,940 | 0.1921 | 66 | 4,919 | 0.3154 | 298 |
| 2004 | 1,817 | 49 | 0.0127 | 9 | 427 | 0.0732 | 32 | 1,679 | 0.1794 | 51 | 4,549 | 0.3236 | 233 |
| 2005 | 3,878 | 135 | 0.0258 | 9 | 2,961 | 0.2225 | 58 | 3,704 | 0.2736 | 60 | 18,916 | 0.5023 | 357 |
| 2006 | 3,878 | 136 | 0.0209 | 8 | 2,983 | 0.2313 | 34 | 3,495 | 0.2666 | 37 | 18,567 | 0.5204 | 225 |
| 2007 | 3,878 | 124 | 0.0219 | 9 | 2,548 | 0.22 | 42 | 3,133 | 0.2625 | 45 | 16,558 | 0.5289 | 252 |
| 2008 | 3,878 | 117 | 0.0209 | 4 | 2,700 | 0.247 | 34 | 3,412 | 0.2914 | 38 | 16,253 | 0.548 | 225 |
| 2009 | 3,878 | 181 | 0.0242 | 10 | 2,795 | 0.2377 | 55 | 3,490 | 0.2852 | 68 | 16,601 | 0.5694 | 322 |
| 2010 | 3,878 | 384 | 0.0521 | 27 | 2,986 | 0.263 | 44 | 3,704 | 0.3087 | 51 | 14,502 | 0.5624 | 183 |
| 2011 | 3,878 | 467 | 0.0578 | 17 | 3,377 | 0.2744 | 55 | 4,011 | 0.305 | 72 | 15,422 | 0.5603 | 293 |
| 2012 | 4,018 | 613 | 0.0687 | 24 | 3,969 | 0.2979 | 62 | 4,916 | 0.3442 | 76 | 16,891 | 0.5752 | 288 |
| 2013 | 4,018 | 569 | 0.0625 | 14 | 3,637 | 0.2693 | 105 | 4,519 | 0.3121 | 109 | 16,391 | 0.561 | 349 |
| 2014 | 6,771 | 721 | 0.056 | 21 | 5,533 | 0.2731 | 129 | 6,628 | 0.3146 | 132 | 25,310 | 0.5946 | 331 |

## 3. Irisan dengan sampel B11 (jumlah satuan saja)

B11 = satuan panel seimbang 2005–2024 dengan krb_high = 1 (aturan p04; 17.505 satuan; D83 memakai 17.333 di antaranya yang kovariatnya lengkap). Hanya jumlah satuan dalam cakupan; tidak ada luaran yang dilihat pada sampel ini.

| index | n |
|---|---|
| satuan B11 | 17,505 |
| ACLED: punya poligon (dicakup 2015-01..2025-09) | 17,496 |
| SNPK: dicakup sejak 1997 (Kalbar) | 0 |
| SNPK: dicakup sejak 1998 (seimbang 1998-2014) | 7,201 |
| SNPK: dicakup sejak 2005 (seimbang 2005-2014) | 11,331 |
| SNPK: dicakup sejak 2012 | 11,332 |
| SNPK: dicakup 2014 saja atau lebih | 17,505 |
| SNPK: tanpa kode wilayah | 0 |

Semua satuan:

| index | n |
|---|---|
| semua satuan | 70,126 |
| ACLED poligon | 69,755 |
| SNPK sejak 1998 | 18,026 |
| SNPK sejak 2005 | 40,360 |
| SNPK sejak 2012 | 41,704 |
| SNPK 2014 | 70,126 |

## 4. Berkas

Di `4. cleandata/`: `k01_acled_satuan_bulan`, `k01_acled_satuan_tahun`, `k01_acled_kecamatan_{bulan,tahun}` (adm3_pcode HDX 2020, presisi 1–2), `k01_acled_kabupaten_{bulan,tahun}` (adm2_pcode HDX 2020, presisi 1–3 plus kolom `_p12`), `k01_acled_kejadian_tautan`; `k01_snpk_satuan_bulan`, `k01_snpk_satuan_tahun` (dengan `seimbang_98`, `seimbang_05`), `k01_snpk_kecamatan_{bulan,tahun}` (kec2011), `k01_snpk_kabupaten_{bulan,tahun}` (kab2011), `k01_snpk_kejadian_tautan`; `k01_satuan_wilayah` (kode wilayah 2011 dan HDX tiap satuan, tahun awal cakupan SNPK, punya poligon, anggota B11). Semua panel berbentuk persegi: sel di luar cakupan bernilai kosong dengan `cakupan` = 0; di dalam cakupan, nol adalah nol. Tabel pendukung di `5. output/tables/k01_*.csv`.
