# QA s01: panel Susenas 2012–2025 (D86a, G1 tanpa paparan)

Dibuat 2026-11-21 21:25 oleh `1. dofiles/s01_susenas_bangun.py` (log `2. log/s01_susenas_bangun.log`; ekstraksi `2. log/s01_susenas_bangun_ekstrak_*.log`). Tidak ada berkas paparan yang dibaca, dan tidak ada penggabungan, korelasi, atau regresi dengan paparan.

## 1. Sumber yang dibaca

2012–2014, 2016–2018, 2024–2025 dibaca dari mount Google Drive per segmen 300 MB (berkas diusir dari disk sesudah tiap segmen). Mount itu macet pada 21 Nov 2026, sehingga 2015 dan 2019–2023 dibaca dengan `rclone cat --offset/--count` langsung ke memori (S01_RCLONE=1): byte yang sama, tanpa salinan berkas di disk Mac. Mode rclone tidak membaca label nilai (berkas *_labels.json kosong); kode diverifikasi dari sebaran nilai di bagian 4b.

| tahun | bagian | berkas | baris | kolom |
|---|---|---|---|---|
| 2012 | ind | My Drive/SUSENAS/2012m.dta | 1,114,445 | 28 |
| 2013 | ind | My Drive/SUSENAS/2013m.dta | 1,094,179 | 25 |
| 2014 | ind | My Drive/SUSENAS/2014m.dta | 1,098,280 | 32 |
| 2015 | ind | My Drive/SUSENAS/2015m.dta | 1,097,719 | 38 |
| 2016 | ind | My Drive/SUSENAS/2016m.dta | 1,109,749 | 41 |
| 2017 | ind | My Drive/SUSENAS/2017m.dta | 1,132,749 | 39 |
| 2018 | ind | My Drive/SUSENAS/2018m.dta | 1,131,825 | 28 |
| 2019 | ind | My Drive/SUSENAS/2019m.dta | 1,204,466 | 27 |
| 2020 | ind | My Drive/SUSENAS/2020m.dta | 1,258,328 | 25 |
| 2021 | ind | My Drive/SUSENAS/2021m.dta | 1,277,497 | 17 |
| 2022 | ind | My Drive/SUSENAS/2022m.dta | 1,237,946 | 18 |
| 2023 | ind | My Drive/SUSENAS/2023m.dta | 1,223,377 | 18 |
| 2024 | rt | My Drive/PERMINTAAN DATA SUSENAS/SUSENAS 2024  - 2025 ID DESA/SUSENAS 2024/ssn202403_kor_rt_iddesa.dta | 343,479 | 17 |
| 2024 | ind | My Drive/PERMINTAAN DATA SUSENAS/SUSENAS 2024  - 2025 ID DESA/SUSENAS 2024/ssn202403_kor_ind1_iddesa.dta | 1,211,394 | 15 |
| 2025 | id | My Drive/PERMINTAAN DATA SUSENAS/SUSENAS 2024 - 2025/id_desa/id_desa_susenas2025_rt.dta | 343,460 | 3 |
| 2025 | rt | My Drive/PERMINTAAN DATA SUSENAS/SUSENAS 2024 - 2025/2025/SUSENAS 2025/kor25rmt.dta | 343,460 | 13 |
| 2025 | kp | My Drive/PERMINTAAN DATA SUSENAS/SUSENAS 2024 - 2025/2025/SUSENAS 2025/mod430.dta | 343,460 | 6 |
| 2025 | ind | My Drive/PERMINTAAN DATA SUSENAS/SUSENAS 2024 - 2025/2025/SUSENAS 2025/kor25ind.dta | 1,173,633 | 14 |

## 2. Baris per tahun

| tahun | orang | rumah_tangga | rt_tanpa_kode_desa | desa | catatan |
|---|---|---|---|---|---|
| 2012 | 1,114,445 | 286,113 | 0 | 23,061 | code = IDDESA (share of persons): 0.99998; persons without village code: 0; households dropped (key collision): 0; bs_any components: [] |
| 2013 | 1,094,179 | 284,063 | 0 | 23,381 | persons without village code: 0; households dropped (key collision): 0; bs_any components: [] |
| 2014 | 1,098,280 | 285,399 | 0 | 23,820 | code = IDDESA (share of persons): 1.0; persons without village code: 0; households dropped (key collision): 1; bs_any components: ['bs_raskin', 'bs_pkh'] |
| 2015 | 1,097,719 | 285,908 | 0 | 23,701 | persons without village code: 0; households dropped (key collision): 0; bs_any components: [] |
| 2016 | 1,109,749 | 291,414 | 0 | 23,460 | code = IDDESA (share of persons): 1.0; persons without village code: 0; households dropped (key collision): 0; bs_any components: [] |
| 2017 | 1,132,749 | 297,276 | 0 | 23,358 | code = IDDESA (share of persons): 1.0; persons without village code: 0; households dropped (key collision): 0; bs_any components: ['bs_raskin', 'bs_kks', 'bs_pkh'] |
| 2018 | 1,131,825 | 295,155 | 0 | 23,731 | code = IDDESA (share of persons): 1.0; persons without village code: 0; households dropped (key collision): 0; bs_any components: ['bs_raskin', 'bs_kks', 'bs_pkh', 'bs_bpnt', 'bs_pemda'] |
| 2019 | 1,204,466 | 315,672 | 435 | 25,300 | persons without village code: 1661; households dropped (key collision): 0; bs_any components: ['bs_raskin', 'bs_kks', 'bs_pkh', 'bs_bpnt', 'bs_pemda'] |
| 2020 | 1,258,328 | 334,229 | 0 | 26,726 | persons without village code: 0; households dropped (key collision): 0; bs_any components: ['bs_kks', 'bs_pkh', 'bs_bpnt', 'bs_pemda'] |
| 2021 | 1,277,497 | 340,032 | 465 | 29,227 | persons without village code: 1795; households dropped (key collision): 0; bs_any components: [] |
| 2022 | 1,237,946 | 339,584 | 1,087 | 29,111 | persons without village code: 4283; households dropped (key collision): 0; bs_any components: [] |
| 2023 | 1,223,377 | 341,802 | 1,095 | 29,117 | persons without village code: 4198; households dropped (key collision): 0; bs_any components: [] |
| 2024 | 1,211,394 | 343,479 | 0 | 29,207 | 2024 ind rows without rt row: 0; person weight = household weight (share): 1.0; persons without village code: 0; households dropped (key collision): 0; bs_any components: ['bs_kks', 'bs_pkh', 'bs_bpnt', 'bs_bltdesa', 'bs_beras'] |
| 2025 | 1,173,633 | 343,460 | 0 | 27,163 | 2025 rt rows without id: 0; 2025 rt rows without KP summary: 0; 2025 ind rows without rt row: 0; person weight = household weight (share): 1.0; persons without village code: 0; households dropped (key collision): 0; bs_any components: ['bs_pkh', 'bs_bpnt', 'bs_bltdesa', 'bs_beras'] |

Berkas 2012–2014 memuat sampel setahun penuh (empat triwulan digabung). Tidak ada variabel triwulan atau tanggal. Digit ke-13 URUT (2012, 2014) membagi rumah tangga ke empat kelompok hampir sama besar (kode 2/4/6/8), cocok dengan subsampel triwulan, tetapi artinya tidak didokumentasikan di layout (BELUM TERVERIFIKASI), sehingga Maret tidak dipisahkan dan semua rumah tangga dipakai. Pangsa per kode:

| tahun | 0 | 2 | 4 | 6 | 8 |
|---|---|---|---|---|---|
| 2012 |  | 0.249 | 0.249 | 0.251 | 0.251 |
| 2013 |  | 0.249 | 0.248 | 0.251 | 0.252 |
| 2014 | 0.249 | 0.249 | 0.251 |  | 0.251 |

## 3. Tingkat tautan desa ke satuan CAS26-R

Aturan: untuk tiap tahun y, gelombang calon adalah gelombang PODES dengan versi kode terdekat (daftar di skrip, WAVE_ORDER). Calon diurutkan menurut pangsa rumah tangga yang kode desanya ada di gelombang itu (versi kode efektif berkas Susenas tahun itu didahulukan); desa mengambil satuan dari gelombang pertama dalam urutan itu yang memuat kodenya, dan membawa link_wave. Urutan yang dipakai: 2012: 2011, 2014, 2018, 2008; 2013: 2011, 2014, 2018, 2008; 2014: 2014, 2011, 2018; 2015: 2014, 2018, 2011; 2016: 2014, 2018, 2011; 2017: 2018, 2021, 2014; 2018: 2018, 2021, 2014; 2019: 2018, 2021, 2014; 2020: 2018, 2021, 2024; 2021: 2021, 2018, 2024; 2022: 2021, 2018, 2024; 2023: 2021, 2018, 2024; 2024: 2024, 2021; 2025: 2024, 2021.

| tahun | households | hh_no_code | hh_linked | rt_tertaut_% | villages | vil_linked | desa_tertaut_% | units | lewat_gelombang |
|---|---|---|---|---|---|---|---|---|---|
| 2012 | 286,113 | 0 | 285,837 | 99.90 | 23,061 | 23,034 | 99.88 | 22,333 | 2011: 283,112, 2014: 167, 2018: 84, 2008: 2,474 |
| 2013 | 284,063 | 0 | 283,812 | 99.91 | 23,381 | 23,358 | 99.90 | 22,526 | 2011: 280,552, 2014: 3,011, 2008: 249 |
| 2014 | 285,399 | 0 | 283,523 | 99.34 | 23,820 | 23,656 | 99.31 | 22,730 | 2011: 5,027, 2014: 278,477, 2018: 19 |
| 2015 | 285,908 | 0 | 285,869 | 99.99 | 23,701 | 23,697 | 99.98 | 22,707 | 2011: 678, 2014: 284,832, 2018: 359 |
| 2016 | 291,414 | 0 | 291,288 | 99.96 | 23,460 | 23,451 | 99.96 | 22,417 | 2011: 492, 2014: 288,829, 2018: 1,967 |
| 2017 | 297,276 | 0 | 296,949 | 99.89 | 23,358 | 23,337 | 99.91 | 22,274 | 2014: 1,855, 2018: 295,054, 2021: 40 |
| 2018 | 295,155 | 0 | 295,155 | 100.00 | 23,731 | 23,731 | 100.00 | 22,557 | 2014: 709, 2018: 294,426, 2021: 20 |
| 2019 | 315,672 | 435 | 315,237 | 99.86 | 25,300 | 25,300 | 100.00 | 23,845 | 2018: 315,197, 2021: 40 |
| 2020 | 334,229 | 0 | 334,222 | 100.00 | 26,726 | 26,725 | 100.00 | 25,169 | 2018: 333,556, 2021: 666 |
| 2021 | 340,032 | 465 | 339,567 | 99.86 | 29,227 | 29,227 | 100.00 | 27,345 | 2018: 602, 2021: 338,965 |
| 2022 | 339,584 | 1,087 | 338,497 | 99.68 | 29,111 | 29,111 | 100.00 | 27,261 | 2021: 338,497 |
| 2023 | 341,802 | 1,095 | 340,707 | 99.68 | 29,117 | 29,117 | 100.00 | 27,267 | 2021: 340,707 |
| 2024 | 343,479 | 0 | 343,479 | 100.00 | 29,207 | 29,207 | 100.00 | 27,334 | 2024: 343,479 |
| 2025 | 343,460 | 0 | 343,460 | 100.00 | 27,163 | 27,163 | 100.00 | 25,327 | 2024: 343,460 |

## 4. Katalog variabel

| luaran | tingkat | definisi | tahun | variabel_mentah | kode |
|---|---|---|---|---|---|
| lexp | RT | log monthly per-capita household expenditure, nominal Rp (BPS aggregate) | 2012, 2013, 2015-2019 | exp_cap (BPS per-capita monthly expenditure in the merged file) | log(Rp) |
| lexp | RT | log monthly per-capita household expenditure, nominal Rp (BPS aggregate) | 2025 | kapita (mod430.dta, KP Blok 43 summary) | log(Rp) |
| lexp | RT | log monthly per-capita household expenditure, nominal Rp (BPS aggregate) | 2014, 2020-2024 | not in the files used | missing |
| food_share | RT | food share of monthly household expenditure | 2013 | food_cap / exp_cap | share |
| food_share | RT | food share of monthly household expenditure | 2016, 2017 | food / expend | share |
| food_share | RT | food share of monthly household expenditure | 2025 | food / expend (mod430) | share |
| food_share | RT | food share of monthly household expenditure | other years | no food total in file | missing |
| bs_raskin | RT | household bought/received Raskin/Rastra (subsidised or social-assistance rice) | 2014 | b7r1a (VII R.1.a) | 1 ya / 2 tidak |
| bs_raskin | RT | household bought/received Raskin/Rastra (subsidised or social-assistance rice) | 2017 | r2001 | 1 / 5 |
| bs_raskin | RT | household bought/received Raskin/Rastra (subsidised or social-assistance rice) | 2018 | r1601 (4 months) | 1 / 5 |
| bs_raskin | RT | household bought/received Raskin/Rastra (subsidised or social-assistance rice) | 2019 | R2101 (bansos rastra) | 1 / 5 |
| bs_raskin | RT | household bought/received Raskin/Rastra (subsidised or social-assistance rice) | 2012-2013, 2015-2016, 2020-2025 | block not in file or item not asked | missing |
| bs_kks | RT | household holds KPS/KKS card (shown or not shown) | 2017 | r2005 (KPS/KKS) | 1,2 = yes (card shown/not shown), 5 = no |
| bs_kks | RT | household holds KPS/KKS card (shown or not shown) | 2018 | r1608 (KPS/KKS) | 1,2 yes / 5 no |
| bs_kks | RT | household holds KPS/KKS card (shown or not shown) | 2019 | R2105 (KKS) | 1,2 yes / 5 no |
| bs_kks | RT | household holds KPS/KKS card (shown or not shown) | 2020 | R2202 (KKS) | 1,2 yes / 5 no |
| bs_kks | RT | household holds KPS/KKS card (shown or not shown) | 2024 | r2202 (KKS) | 1,2 yes / 5 no |
| bs_kks | RT | household holds KPS/KKS card (shown or not shown) | 2025 | not asked in Kor 2025 | missing |
| bs_kks | RT | household holds KPS/KKS card (shown or not shown) | 2012-2016, 2021-2023 | not in file | missing |
| bs_pkh | RT | household ever (2021+: in the last year) a PKH recipient | 2014 | b7r2a | 1 / 2 |
| bs_pkh | RT | household ever (2021+: in the last year) a PKH recipient | 2017 | r2006a | 1 / 5 |
| bs_pkh | RT | household ever (2021+: in the last year) a PKH recipient | 2018 | r1609 | 1 / 5 |
| bs_pkh | RT | household ever (2021+: in the last year) a PKH recipient | 2019 | R2106 | 1 / 5 |
| bs_pkh | RT | household ever (2021+: in the last year) a PKH recipient | 2020 | R2203 | 1 / 5 |
| bs_pkh | RT | household ever (2021+: in the last year) a PKH recipient | 2024 | r2203 (last year) | 1 / 5 |
| bs_pkh | RT | household ever (2021+: in the last year) a PKH recipient | 2025 | r2002 (last year) | 1 / 5 |
| bs_bpnt | RT | household ever a BPNT/Program Sembako recipient | 2018 | r1604 | 1 / 5 |
| bs_bpnt | RT | household ever a BPNT/Program Sembako recipient | 2019 | R2109 | 1 / 5 |
| bs_bpnt | RT | household ever a BPNT/Program Sembako recipient | 2020 | R2206 | 1 / 5 |
| bs_bpnt | RT | household ever a BPNT/Program Sembako recipient | 2024 | r2207 (BPNT/Program Sembako) | 1 / 5 |
| bs_bpnt | RT | household ever a BPNT/Program Sembako recipient | 2025 | r2005 | 1 / 5 |
| bs_bltdesa | RT | household member received BLT Desa (village-fund cash transfer), last year | 2024 | r2209a (BLT Desa, last year) | 1 / 5 |
| bs_bltdesa | RT | household member received BLT Desa (village-fund cash transfer), last year | 2025 | r2007a | 1 / 5 |
| bs_beras | RT | household member received government rice aid (Bapanas), last year | 2024 | r2209c (beras Bapanas) | 1 / 5 |
| bs_beras | RT | household member received government rice aid (Bapanas), last year | 2025 | r2007c | 1 / 5 |
| bs_pemda | RT | household received any assistance/subsidy from the regional government, last year | 2018 | r1611 | 1 / 5 |
| bs_pemda | RT | household received any assistance/subsidy from the regional government, last year | 2019 | R2111 | 1 / 5 |
| bs_pemda | RT | household received any assistance/subsidy from the regional government, last year | 2020 | R2209 | 1 / 5 |
| bs_any | RT | any of the assistance items asked in that year (definition varies by year) | each year | any of the bs_* items available that year (component list in the QA notes) | 1 if any = 1, 0 if all = 0 |
| rumah_milik | RT | dwelling owned by the household | 2014 | b6r3 | 1 milik sendiri vs 2-7 |
| rumah_milik | RT | dwelling owned by the household | 2017 | r1602 | 1 vs 2-5 |
| rumah_milik | RT | dwelling owned by the household | 2018 | r1502 | 1 vs 2-5 |
| rumah_milik | RT | dwelling owned by the household | 2019-2020 | R1802 | 1 vs 2-5 |
| rumah_milik | RT | dwelling owned by the household | 2024 | r1802 | 1 vs 2-5 |
| rumah_milik | RT | dwelling owned by the household | 2025 | r1602 | 1 vs 2-5 |
| atap_rapuh | RT | main roof of bamboo/straw/palm fibre/leaves | 2014 | b6r5 | 6 ijuk/rumbia vs 1-5,7 (no bamboo category) |
| atap_rapuh | RT | main roof of bamboo/straw/palm fibre/leaves | 2017 | r1607 | 5 bambu, 7 jerami/ijuk/daun/rumbia vs 1-4,6,8 |
| atap_rapuh | RT | main roof of bamboo/straw/palm fibre/leaves | 2018 | r1507 | 5, 7 vs rest |
| atap_rapuh | RT | main roof of bamboo/straw/palm fibre/leaves | 2019-2020 | R1806 | 5, 7 vs rest (2020 swaps seng/asbes 3/4) |
| atap_rapuh | RT | main roof of bamboo/straw/palm fibre/leaves | 2024 | r1806a | 5, 7 vs rest |
| atap_rapuh | RT | main roof of bamboo/straw/palm fibre/leaves | 2025 | r1606 | 6 bambu/jerami/ijuk/daun/rumbia vs rest |
| dinding_tembok | RT | main wall of masonry (tembok) | 2014 | b6r6 | 1 tembok vs 2-4 |
| dinding_tembok | RT | main wall of masonry (tembok) | 2017 | r1608 | 1 vs 2-7 |
| dinding_tembok | RT | main wall of masonry (tembok) | 2018 | r1508 | 1 vs 2-7 |
| dinding_tembok | RT | main wall of masonry (tembok) | 2019-2020 | R1807 | 1 vs 2-7 |
| dinding_tembok | RT | main wall of masonry (tembok) | 2024 | r1807 | 1 vs 2-7 |
| dinding_tembok | RT | main wall of masonry (tembok) | 2025 | r1607 | 1 vs 2-5 |
| lantai_tanah | RT | main floor of earth (2025: bamboo or earth) | 2014 | b6r7 | 5 tanah vs 1-4,6 |
| lantai_tanah | RT | main floor of earth (2025: bamboo or earth) | 2017 | r1609 | 8 tanah vs 1-7,9 |
| lantai_tanah | RT | main floor of earth (2025: bamboo or earth) | 2018 | r1509 | 8 vs rest |
| lantai_tanah | RT | main floor of earth (2025: bamboo or earth) | 2019-2020 | R1808 | 8 vs rest |
| lantai_tanah | RT | main floor of earth (2025: bamboo or earth) | 2024 | r1808 | 8 vs rest |
| lantai_tanah | RT | main floor of earth (2025: bamboo or earth) | 2025 | r1608 | 6 bambu/tanah vs rest (category merged in 2025) |
| bencana_alami | RT | household (informant) experienced a natural disaster in the last year (Kor 2017) | 2017 | r1801a (Blok XVIII, informant) | 1 / 5 |
| bencana_trauma | RT | trauma from that disaster (Kor 2017; 0 for households without a disaster) | 2017 | r1801b | 1 / 5; 0 where r1801a = 5 |
| korban_any | I->RT | any household member victim of crime (recall window varies by year) | 2012-2014 | jahat1 (Blok IV.A col. 7, last 12 months) | 1-6 type of crime = yes, 7 = no |
| korban_any | I->RT | any household member victim of crime (recall window varies by year) | 2015-2016 | r608 (Blok VI, Mar-Feb) | 1 / 5 |
| korban_any | I->RT | any household member victim of crime (recall window varies by year) | 2017 | r606 (Mar 2016-Feb 2017) | 1 / 5 |
| korban_any | I->RT | any household member victim of crime (recall window varies by year) | 2018 | crime block not in 2018m.dta | missing |
| korban_any | I->RT | any household member victim of crime (recall window varies by year) | 2019 | R901 (calendar 2018) | 1 / 5 |
| korban_any | I->RT | any household member victim of crime (recall window varies by year) | 2020-2021 | r904 (previous calendar year) | 1 / 5 |
| korban_any | I->RT | any household member victim of crime (recall window varies by year) | 2022-2025 | r905 (previous calendar year) | 1 / 5 |
| kerja_share | I->RT | share of members aged 15+ employed last week (worked or temporarily absent) | 2012-2014 | b5r24a1 worked / b5r25 temporarily absent | 1 / 2 |
| kerja_share | I->RT | share of members aged 15+ employed last week (worked or temporarily absent) | 2015-2016 | r1101a / r1102 | 1 / 5 |
| kerja_share | I->RT | share of members aged 15+ employed last week (worked or temporarily absent) | 2017-2018 | r801_a / r803 | 'A' / '' ; 1,5 |
| kerja_share | I->RT | share of members aged 15+ employed last week (worked or temporarily absent) | 2019 | R701_A / R703 | 'A' / '' ; 1,5 |
| kerja_share | I->RT | share of members aged 15+ employed last week (worked or temporarily absent) | 2020-2022 | r702_a / r704 | 'A' / '' ; 1,5 |
| kerja_share | I->RT | share of members aged 15+ employed last week (worked or temporarily absent) | 2023-2024 | r703_a / r705 | 'A' / '' ; 1,5 |
| kerja_share | I->RT | share of members aged 15+ employed last week (worked or temporarily absent) | 2025 | r703_a / r704 | 'A' / '' ; 1,5 |
| tani_share | I->RT | share of employed members aged 15+ whose main job is in agriculture | 2012-2014 | b5r30 | 1-6 (padi-palawija ... kehutanan) of 19 |
| tani_share | I->RT | share of employed members aged 15+ whose main job is in agriculture | 2015-2016 | r1103 | 1 Pertanian of 0-9 |
| tani_share | I->RT | share of employed members aged 15+ whose main job is in agriculture | 2017 | r804 | 1 Pertanian of 22 (KBLI sections, layout 2017) |
| tani_share | I->RT | share of employed members aged 15+ whose main job is in agriculture | 2018 | r804 | 1-6 of 26 |
| tani_share | I->RT | share of employed members aged 15+ whose main job is in agriculture | 2019 | R704 | 1-6 of 26 |
| tani_share | I->RT | share of employed members aged 15+ whose main job is in agriculture | 2020-2022 | r705 | 1-6 of 26 |
| tani_share | I->RT | share of employed members aged 15+ whose main job is in agriculture | 2023-2024 | r706 | 1-6 of 26 |
| tani_share | I->RT | share of employed members aged 15+ whose main job is in agriculture | 2025 | r705 | 1-6 of 26 |
| migran_kab_share | I->RT | share of members aged 5+ living in another regency/city 5 years ago | 2012-2014 | b5_tt1, b5_tt2 vs b1r1, b1r2 | differs = 1 |
| migran_kab_share | I->RT | share of members aged 5+ living in another regency/city 5 years ago | 2015-2016 | r1003a, r1003b | differs = 1 |
| migran_kab_share | I->RT | share of members aged 5+ living in another regency/city 5 years ago | 2017 | r506, r507 | differs = 1 |
| migran_kab_share | I->RT | share of members aged 5+ living in another regency/city 5 years ago | 2018-2021 | r604, r605 | differs = 1 |
| migran_kab_share | I->RT | share of members aged 5+ living in another regency/city 5 years ago | 2022-2025 | r603, r604 | differs = 1 |
| migran_prov_share | I->RT | share of members aged 5+ living in another province/country 5 years ago | all years | province part of the same items | differs = 1 (abroad codes count as 1) |

Ketersediaan (persen rumah tangga dengan nilai tidak kosong, per tahun):

| luaran | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lexp | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 |
| food_share | 0.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 |
| bs_raskin | 0.0 | 0.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bs_kks | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 100.0 | 0.0 |
| bs_pkh | 0.0 | 0.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| bs_bpnt | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| bs_bltdesa | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| bs_beras | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| bs_pemda | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bs_any | 0.0 | 0.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| rumah_milik | 0.0 | 0.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| atap_rapuh | 0.0 | 0.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| dinding_tembok | 0.0 | 0.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| lantai_tanah | 0.0 | 0.0 | 100.0 | 0.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| bencana_alami | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| bencana_trauma | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| korban_any | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| kerja_share | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| tani_share | 95.2 | 95.2 | 95.2 | 95.4 | 94.9 | 94.8 | 95.0 | 95.2 | 94.9 | 95.1 | 95.2 | 95.0 | 95.0 | 94.8 |
| migran_kab_share | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| migran_prov_share | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |

Komponen bs_any per tahun: 2012: (tidak ada); 2013: (tidak ada); 2014: bs_raskin, bs_pkh; 2015: (tidak ada); 2016: (tidak ada); 2017: bs_raskin, bs_kks, bs_pkh; 2018: bs_raskin, bs_kks, bs_pkh, bs_bpnt, bs_pemda; 2019: bs_raskin, bs_kks, bs_pkh, bs_bpnt, bs_pemda; 2020: bs_kks, bs_pkh, bs_bpnt, bs_pemda; 2021: (tidak ada); 2022: (tidak ada); 2023: (tidak ada); 2024: bs_kks, bs_pkh, bs_bpnt, bs_bltdesa, bs_beras; 2025: bs_pkh, bs_bpnt, bs_bltdesa, bs_beras

## 4b. Verifikasi kode jawaban pada data

Sebaran nilai (baris orang; household items berulang di setiap anggota) untuk butir berkode, dibandingkan dengan kode kuesioner di katalog. '' = kotak pilihan tidak dicentang; NaN = tidak ditanyakan/di luar cakupan umur.

| tahun | butir | sebaran |
|---|---|---|
| 2015 | r608 | 1: 10,393; 5: 1,087,326 |
| 2015 | r1101a | 1: 507,684; 5: 385,600; NaN: 204,435 |
| 2015 | r1102 | 1: 11,615; 5: 373,985; NaN: 712,119 |
| 2015 | r1103 | 0: 7,626; 1: 221,934; 2: 9,262; 3: 37,554; 4: 2,210; 5: 29,784; 6: 93,107; 7: 20,030; 8: 4,850; 9: 92,942; NaN: 578,420 |

| tahun | butir | sebaran |
|---|---|---|
| 2017 | r606 | 1: 13,238; 5: 1,119,511 |
| 2017 | r801_a | '': 610,300; 'A': 522,449 |
| 2017 | r803 | 1: 7,267; 5: 396,502; NaN: 728,980 |
| 2017 | r804 | 1: 213,111; 10: 2,384; 11: 5,598; 12: 1,058; 13: 1,689; 14: 1,564; 15: 27,146; 16: 23,522; 17: 6,817; 18: 1,509; 19: 25,428; 2: 8,436; 20: 1,739; 21: 55; 3: 48,610; 4: 3,361; 5: 1,767; 6: 30,093; 7: 86,792; 8: 19,437; 9: 19,600; NaN: 603,033 |
| 2017 | r1602 | 1: 945,640; 2: 69,797; 3: 96,104; 4: 18,744; 5: 2,464 |
| 2017 | r1607 | 1: 14,036; 2: 399,434; 3: 78,887; 4: 593,673; 5: 1,334; 6: 8,742; 7: 35,221; 8: 1,422 |
| 2017 | r1608 | 1: 730,781; 2: 16,269; 3: 315,083; 4: 30,236; 5: 4,016; 6: 14,632; 7: 21,732 |
| 2017 | r1609 | 1: 11,572; 2: 423,954; 3: 2,109; 4: 55,533; 5: 182,882; 6: 390,368; 7: 9,816; 8: 54,802; 9: 1,713 |
| 2017 | r1801a | 1: 167,350; 5: 965,399 |
| 2017 | r1801b | 1: 77,674; 5: 89,676; NaN: 965,399 |
| 2017 | r2001 | 1: 400,622; 5: 732,127 |
| 2017 | r2005 | 1: 135,427; 2: 55,383; 5: 941,939 |
| 2017 | r2006a | 1: 91,271; 5: 1,041,478 |
| 2017 | rbln1 | 2: 6,021; 3: 1,125,470; 4: 1,258 |

| tahun | butir | sebaran |
|---|---|---|
| 2019 | r901 | 1: 12,669; 5: 1,191,797 |
| 2019 | r701_a | '': 651,364; 'A': 553,102 |
| 2019 | r703 | 1: 8,111; 5: 420,062; NaN: 776,293 |
| 2019 | r704 | 1: 99,730; 10: 1,385; 11: 32,289; 12: 87,543; 13: 20,906; 14: 27,794; 15: 2,193; 16: 5,514; 17: 1,151; 18: 1,793; 19: 1,776; 2: 16,130; 20: 30,319; 21: 27,310; 22: 8,859; 23: 1,651; 24: 28,852; 25: 1,858; 26: 24; 3: 70,856; 4: 17,283; 5: 10,313; 6: 4,680; 7: 8,619; 8: 50,658; 9: 1,727; NaN: 643,253 |
| 2019 | r1802 | 1: 1,014,378; 2: 70,359; 3: 98,908; 4: 18,447; 5: 2,374 |
| 2019 | r1806 | 1: 16,294; 2: 394,026; 3: 86,579; 4: 662,158; 5: 4,368; 6: 8,570; 7: 30,315; 8: 2,156 |
| 2019 | r1807 | 1: 790,173; 2: 17,408; 3: 330,377; 4: 26,773; 5: 4,987; 6: 12,453; 7: 22,295 |
| 2019 | r1808 | 1: 11,628; 2: 474,638; 3: 3,852; 4: 51,895; 5: 194,520; 6: 405,319; 7: 11,674; 8: 48,249; 9: 2,691 |
| 2019 | r2101 | 1: 238,180; 5: 966,286 |
| 2019 | r2105 | 1: 128,058; 2: 50,789; 5: 1,025,619 |
| 2019 | r2106 | 1: 191,497; 5: 1,012,969 |
| 2019 | r2109 | 1: 95,369; 5: 1,109,097 |
| 2019 | r2111 | 1: 77,385; 5: 1,127,081 |

| tahun | butir | sebaran |
|---|---|---|
| 2020 | r904 | 1: 11,601; 5: 1,246,727 |
| 2020 | r702_a | '': 682,445; 'A': 575,883 |
| 2020 | r704 | 1: 9,760; 5: 442,948; NaN: 805,620 |
| 2020 | r705 | 1: 99,176; 10: 1,585; 11: 34,374; 12: 90,605; 13: 22,211; 14: 30,892; 15: 2,275; 16: 5,641; 17: 1,218; 18: 2,142; 19: 1,984; 2: 18,566; 20: 30,048; 21: 29,041; 22: 9,204; 23: 1,708; 24: 30,769; 25: 2,445; 26: 42; 3: 73,587; 4: 18,147; 5: 11,370; 6: 5,030; 7: 9,372; 8: 52,208; 9: 2,003; NaN: 672,685 |
| 2020 | r1802 | 1: 1,058,997; 2: 70,726; 3: 109,004; 4: 19,353; 5: 248 |
| 2020 | r1806 | 1: 16,290; 2: 413,938; 3: 713,530; 4: 75,614; 5: 2,551; 6: 7,474; 7: 26,479; 8: 2,452 |
| 2020 | r1807 | 1: 846,560; 2: 15,859; 3: 337,015; 4: 22,508; 5: 3,079; 6: 10,390; 7: 22,917 |
| 2020 | r1808 | 1: 20,792; 2: 499,901; 3: 4,849; 4: 54,763; 5: 197,423; 6: 420,711; 7: 10,733; 8: 46,791; 9: 2,365 |
| 2020 | r2202 | 1: 125,323; 2: 54,496; 5: 1,078,509 |
| 2020 | r2203 | 1: 203,769; 5: 1,054,559 |
| 2020 | r2206 | 1: 216,166; 5: 1,042,162 |
| 2020 | r2209 | 1: 87,880; 5: 1,170,448 |

| tahun | butir | sebaran |
|---|---|---|
| 2021 | r904 | 1: 9,361; 5: 1,268,136 |
| 2021 | r702_a | '': 697,749; 'A': 579,748 |
| 2021 | r704 | 1: 8,439; 5: 456,162; NaN: 812,896 |
| 2021 | r705 | 1: 112,045; 10: 1,654; 11: 32,891; 12: 85,827; 13: 19,703; 14: 27,446; 15: 2,363; 16: 5,257; 17: 1,150; 18: 2,352; 19: 1,681; 2: 22,203; 20: 28,359; 21: 26,437; 22: 9,345; 23: 1,399; 24: 29,370; 25: 1,876; 26: 46; 3: 79,499; 4: 18,956; 5: 12,274; 6: 5,943; 7: 10,229; 8: 47,979; 9: 1,903; NaN: 689,310 |

| tahun | butir | sebaran |
|---|---|---|
| 2022 | r905 | 1: 5,912; 5: 1,232,034 |
| 2022 | r702_a | '': 674,763; 'A': 563,183 |
| 2022 | r704 | 1: 7,957; 5: 450,922; NaN: 779,067 |
| 2022 | r705 | 1: 111,344; 10: 1,753; 11: 31,308; 12: 78,480; 13: 18,906; 14: 26,432; 15: 2,123; 16: 4,759; 17: 985; 18: 2,429; 19: 1,790; 2: 19,817; 20: 28,005; 21: 26,229; 22: 8,674; 23: 1,381; 24: 35,941; 25: 1,709; 26: 50; 3: 77,681; 4: 17,846; 5: 11,222; 6: 5,776; 7: 10,035; 8: 44,694; 9: 1,771; NaN: 666,806 |

| tahun | butir | sebaran |
|---|---|---|
| 2023 | r905 | 1: 6,460; 5: 1,216,916; NaN: 1 |
| 2023 | r703_a | '': 648,349; 'A': 575,028 |
| 2023 | r705 | 1: 9,036; 5: 432,170; NaN: 782,171 |
| 2023 | r706 | 1: 106,360; 10: 1,748; 11: 31,607; 12: 85,915; 13: 20,869; 14: 29,710; 15: 2,223; 16: 4,847; 17: 1,339; 18: 2,044; 19: 2,149; 2: 24,225; 20: 29,570; 21: 28,456; 22: 9,279; 23: 1,687; 24: 25,949; 25: 2,496; 26: 18; 3: 73,694; 4: 17,969; 5: 13,456; 6: 5,430; 7: 10,628; 8: 50,734; 9: 1,662; NaN: 639,313 |

## 5. Cakupan satuan

Satuan di d01_panel_satuan_v3: 70,126. Satuan dengan sedikitnya satu rumah tangga Susenas: 61,863, dan 61,256 di antaranya ada di d01 (87.4% satuan d01). Satuan Susenas di luar d01: 607.

| tahun | satuan | di_d01 |
|---|---|---|
| 2012 | 22,333 | 22,177 |
| 2013 | 22,526 | 22,348 |
| 2014 | 22,730 | 22,555 |
| 2015 | 22,707 | 22,536 |
| 2016 | 22,417 | 22,246 |
| 2017 | 22,274 | 22,121 |
| 2018 | 22,557 | 22,396 |
| 2019 | 23,845 | 23,662 |
| 2020 | 25,169 | 24,964 |
| 2021 | 27,345 | 27,123 |
| 2022 | 27,261 | 27,041 |
| 2023 | 27,267 | 27,047 |
| 2024 | 27,334 | 27,113 |
| 2025 | 25,327 | 25,136 |

Jumlah tahun Susenas per satuan (semua satuan / satuan d01):

| tahun_minimal | semua | d01 |
|---|---|---|
| 1 | 61,863 | 61,256 |
| 2 | 52,980 | 52,517 |
| 5 | 32,221 | 31,989 |
| 10 | 10,523 | 10,463 |
| 14 | 2,886 | 2,872 |

## 6. Rata-rata luaran per tahun (sebaran saja)

Rata-rata nasional berbobot penimbang rumah tangga (semua rumah tangga bergeocode, tertaut atau tidak):

| luaran | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lexp | 13.192 | 13.256 |  | 13.469 | 13.575 | 13.681 | 13.767 | 13.818 |  |  |  |  |  | 14.106 |
| food_share |  | 0.584 |  |  | 0.550 | 0.577 |  |  |  |  |  |  |  | 0.557 |
| bs_raskin |  |  | 0.511 |  |  | 0.359 | 0.347 | 0.108 |  |  |  |  |  |  |
| bs_kks |  |  |  |  |  | 0.145 | 0.139 | 0.122 | 0.119 |  |  |  | 0.162 |  |
| bs_pkh |  |  | 0.025 |  |  | 0.060 | 0.087 | 0.118 | 0.121 |  |  |  | 0.156 | 0.140 |
| bs_bpnt |  |  |  |  |  |  | 0.011 | 0.103 | 0.153 |  |  |  | 0.204 | 0.181 |
| bs_bltdesa |  |  |  |  |  |  |  |  |  |  |  |  | 0.048 | 0.035 |
| bs_beras |  |  |  |  |  |  |  |  |  |  |  |  | 0.163 | 0.151 |
| bs_pemda |  |  |  |  |  |  | 0.048 | 0.043 | 0.056 |  |  |  |  |  |
| bs_any |  |  | 0.514 |  |  | 0.410 | 0.413 | 0.276 | 0.230 |  |  |  | 0.379 | 0.343 |
| rumah_milik |  |  | 0.798 |  |  | 0.796 | 0.800 | 0.801 | 0.801 |  |  |  | 0.850 | 0.851 |
| atap_rapuh |  |  | 0.016 |  |  | 0.015 | 0.013 | 0.013 | 0.011 |  |  |  | 0.007 | 0.005 |
| dinding_tembok |  |  | 0.709 |  |  | 0.746 | 0.756 | 0.768 | 0.782 |  |  |  | 0.812 | 0.825 |
| lantai_tanah |  |  | 0.072 |  |  | 0.055 | 0.051 | 0.044 | 0.040 |  |  |  | 0.027 | 0.017 |
| bencana_alami |  |  |  |  |  | 0.112 |  |  |  |  |  |  |  |  |
| bencana_trauma |  |  |  |  |  | 0.048 |  |  |  |  |  |  |  |  |
| korban_any | 0.028 | 0.029 | 0.032 | 0.035 | 0.032 | 0.042 |  | 0.038 | 0.035 | 0.026 | 0.016 | 0.018 | 0.016 | 0.025 |
| kerja_share | 0.675 | 0.676 | 0.680 | 0.668 | 0.659 | 0.654 | 0.654 | 0.655 | 0.652 | 0.645 | 0.636 | 0.647 | 0.648 | 0.656 |
| tani_share | 0.340 | 0.338 | 0.329 | 0.328 | 0.320 | 0.310 | 0.302 | 0.286 | 0.283 | 0.332 | 0.319 | 0.316 | 0.307 | 0.291 |
| migran_kab_share | 0.042 | 0.041 | 0.044 | 0.043 | 0.046 | 0.055 | 0.054 | 0.054 | 0.050 | 0.051 | 0.030 | 0.023 | 0.019 | 0.025 |
| migran_prov_share | 0.022 | 0.022 | 0.020 | 0.023 | 0.024 | 0.029 | 0.028 | 0.028 | 0.026 | 0.026 | 0.015 | 0.011 | 0.010 | 0.013 |

Sebaran rata-rata satuan × tahun (rata-rata, SD, p10, p50, p90 di antara satuan, tanpa bobot):

| luaran | tahun | satuan | rata | sd | p10 | p50 | p90 |
|---|---|---|---|---|---|---|---|
| lexp | 2012 | 22,333 | 13.122 | 0.442 | 12.583 | 13.092 | 13.703 |
| lexp | 2013 | 22,526 | 13.184 | 0.428 | 12.670 | 13.150 | 13.748 |
| lexp | 2015 | 22,707 | 13.387 | 0.435 | 12.864 | 13.356 | 13.951 |
| lexp | 2016 | 22,417 | 13.500 | 0.442 | 12.953 | 13.479 | 14.069 |
| lexp | 2017 | 22,274 | 13.592 | 0.436 | 13.057 | 13.574 | 14.156 |
| lexp | 2018 | 22,557 | 13.670 | 0.425 | 13.144 | 13.651 | 14.216 |
| lexp | 2019 | 23,845 | 13.715 | 0.422 | 13.197 | 13.696 | 14.264 |
| lexp | 2025 | 25,327 | 14.024 | 0.392 | 13.542 | 14.010 | 14.517 |
| food_share | 2013 | 22,526 | 0.606 | 0.088 | 0.491 | 0.611 | 0.715 |
| food_share | 2016 | 22,417 | 0.566 | 0.085 | 0.456 | 0.569 | 0.671 |
| food_share | 2017 | 22,274 | 0.594 | 0.087 | 0.482 | 0.599 | 0.703 |
| food_share | 2025 | 25,327 | 0.574 | 0.082 | 0.467 | 0.577 | 0.674 |
| bs_raskin | 2014 | 22,730 | 0.511 | 0.367 | 0.000 | 0.516 | 1.000 |
| bs_raskin | 2017 | 22,274 | 0.382 | 0.363 | 0.000 | 0.278 | 0.976 |
| bs_raskin | 2018 | 22,557 | 0.397 | 0.357 | 0.000 | 0.312 | 0.975 |
| bs_raskin | 2019 | 23,845 | 0.199 | 0.308 | 0.000 | 0.000 | 0.773 |
| bs_kks | 2017 | 22,274 | 0.164 | 0.189 | 0.000 | 0.106 | 0.428 |
| bs_kks | 2018 | 22,557 | 0.157 | 0.183 | 0.000 | 0.102 | 0.412 |
| bs_kks | 2019 | 23,845 | 0.138 | 0.172 | 0.000 | 0.085 | 0.378 |
| bs_kks | 2020 | 25,169 | 0.134 | 0.172 | 0.000 | 0.077 | 0.378 |
| bs_kks | 2024 | 27,334 | 0.165 | 0.211 | 0.000 | 0.079 | 0.488 |
| bs_pkh | 2014 | 22,730 | 0.027 | 0.078 | 0.000 | 0.000 | 0.107 |
| bs_pkh | 2017 | 22,274 | 0.069 | 0.116 | 0.000 | 0.000 | 0.220 |
| bs_pkh | 2018 | 22,557 | 0.105 | 0.147 | 0.000 | 0.045 | 0.305 |
| bs_pkh | 2019 | 23,845 | 0.140 | 0.169 | 0.000 | 0.088 | 0.382 |
| bs_pkh | 2020 | 25,169 | 0.144 | 0.167 | 0.000 | 0.095 | 0.382 |
| bs_pkh | 2024 | 27,334 | 0.179 | 0.189 | 0.000 | 0.131 | 0.446 |
| bs_pkh | 2025 | 25,327 | 0.164 | 0.181 | 0.000 | 0.114 | 0.423 |
| bs_bpnt | 2018 | 22,557 | 0.007 | 0.039 | 0.000 | 0.000 | 0.000 |
| bs_bpnt | 2019 | 23,845 | 0.079 | 0.152 | 0.000 | 0.000 | 0.300 |
| bs_bpnt | 2020 | 25,169 | 0.165 | 0.187 | 0.000 | 0.108 | 0.435 |
| bs_bpnt | 2024 | 27,334 | 0.213 | 0.230 | 0.000 | 0.146 | 0.558 |
| bs_bpnt | 2025 | 25,327 | 0.192 | 0.220 | 0.000 | 0.121 | 0.512 |
| bs_bltdesa | 2024 | 27,334 | 0.090 | 0.192 | 0.000 | 0.000 | 0.286 |
| bs_bltdesa | 2025 | 25,327 | 0.074 | 0.181 | 0.000 | 0.000 | 0.227 |
| bs_beras | 2024 | 27,334 | 0.159 | 0.241 | 0.000 | 0.000 | 0.544 |
| bs_beras | 2025 | 25,327 | 0.160 | 0.237 | 0.000 | 0.015 | 0.527 |
| bs_pemda | 2018 | 22,557 | 0.064 | 0.170 | 0.000 | 0.000 | 0.192 |
| bs_pemda | 2019 | 23,845 | 0.058 | 0.172 | 0.000 | 0.000 | 0.155 |
| bs_pemda | 2020 | 25,169 | 0.063 | 0.168 | 0.000 | 0.000 | 0.190 |
| bs_any | 2014 | 22,730 | 0.515 | 0.364 | 0.000 | 0.522 | 1.000 |
| bs_any | 2017 | 22,274 | 0.442 | 0.343 | 0.000 | 0.381 | 1.000 |
| bs_any | 2018 | 22,557 | 0.468 | 0.338 | 0.017 | 0.421 | 1.000 |
| bs_any | 2019 | 23,845 | 0.353 | 0.305 | 0.000 | 0.274 | 0.877 |
| bs_any | 2020 | 25,169 | 0.259 | 0.237 | 0.000 | 0.206 | 0.596 |
| bs_any | 2024 | 27,334 | 0.429 | 0.292 | 0.023 | 0.408 | 0.854 |
| bs_any | 2025 | 25,327 | 0.397 | 0.289 | 0.006 | 0.361 | 0.826 |
| rumah_milik | 2014 | 22,730 | 0.830 | 0.206 | 0.537 | 0.891 | 1.000 |
| rumah_milik | 2017 | 22,274 | 0.834 | 0.202 | 0.549 | 0.896 | 1.000 |
| rumah_milik | 2018 | 22,557 | 0.839 | 0.198 | 0.561 | 0.899 | 1.000 |
| rumah_milik | 2019 | 23,845 | 0.844 | 0.199 | 0.566 | 0.907 | 1.000 |
| rumah_milik | 2020 | 25,169 | 0.845 | 0.199 | 0.566 | 0.909 | 1.000 |
| rumah_milik | 2024 | 27,334 | 0.877 | 0.185 | 0.631 | 0.977 | 1.000 |
| rumah_milik | 2025 | 25,327 | 0.883 | 0.174 | 0.648 | 0.969 | 1.000 |
| atap_rapuh | 2014 | 22,730 | 0.037 | 0.134 | 0.000 | 0.000 | 0.101 |
| atap_rapuh | 2017 | 22,274 | 0.034 | 0.122 | 0.000 | 0.000 | 0.097 |
| atap_rapuh | 2018 | 22,557 | 0.031 | 0.117 | 0.000 | 0.000 | 0.089 |
| atap_rapuh | 2019 | 23,845 | 0.030 | 0.114 | 0.000 | 0.000 | 0.083 |
| atap_rapuh | 2020 | 25,169 | 0.025 | 0.108 | 0.000 | 0.000 | 0.048 |
| atap_rapuh | 2024 | 27,334 | 0.014 | 0.084 | 0.000 | 0.000 | 0.000 |
| atap_rapuh | 2025 | 25,327 | 0.014 | 0.089 | 0.000 | 0.000 | 0.000 |
| dinding_tembok | 2014 | 22,730 | 0.591 | 0.350 | 0.000 | 0.663 | 1.000 |
| dinding_tembok | 2017 | 22,274 | 0.626 | 0.345 | 0.062 | 0.719 | 1.000 |
| dinding_tembok | 2018 | 22,557 | 0.631 | 0.343 | 0.071 | 0.723 | 1.000 |
| dinding_tembok | 2019 | 23,845 | 0.642 | 0.340 | 0.077 | 0.741 | 1.000 |
| dinding_tembok | 2020 | 25,169 | 0.657 | 0.339 | 0.085 | 0.765 | 1.000 |
| dinding_tembok | 2024 | 27,334 | 0.701 | 0.334 | 0.114 | 0.834 | 1.000 |
| dinding_tembok | 2025 | 25,327 | 0.715 | 0.328 | 0.134 | 0.849 | 1.000 |
| lantai_tanah | 2014 | 22,730 | 0.076 | 0.167 | 0.000 | 0.000 | 0.257 |
| lantai_tanah | 2017 | 22,274 | 0.060 | 0.148 | 0.000 | 0.000 | 0.194 |
| lantai_tanah | 2018 | 22,557 | 0.058 | 0.144 | 0.000 | 0.000 | 0.190 |
| lantai_tanah | 2019 | 23,845 | 0.050 | 0.134 | 0.000 | 0.000 | 0.162 |
| lantai_tanah | 2020 | 25,169 | 0.047 | 0.131 | 0.000 | 0.000 | 0.144 |
| lantai_tanah | 2024 | 27,334 | 0.030 | 0.105 | 0.000 | 0.000 | 0.090 |
| lantai_tanah | 2025 | 25,327 | 0.018 | 0.078 | 0.000 | 0.000 | 0.019 |
| bencana_alami | 2017 | 22,274 | 0.141 | 0.302 | 0.000 | 0.000 | 0.768 |
| bencana_trauma | 2017 | 22,274 | 0.065 | 0.197 | 0.000 | 0.000 | 0.179 |
| korban_any | 2012 | 22,333 | 0.026 | 0.065 | 0.000 | 0.000 | 0.104 |
| korban_any | 2013 | 22,526 | 0.026 | 0.063 | 0.000 | 0.000 | 0.108 |
| korban_any | 2014 | 22,730 | 0.030 | 0.067 | 0.000 | 0.000 | 0.113 |
| korban_any | 2015 | 22,707 | 0.032 | 0.070 | 0.000 | 0.000 | 0.119 |
| korban_any | 2016 | 22,417 | 0.031 | 0.068 | 0.000 | 0.000 | 0.113 |
| korban_any | 2017 | 22,274 | 0.039 | 0.078 | 0.000 | 0.000 | 0.136 |
| korban_any | 2019 | 23,845 | 0.035 | 0.077 | 0.000 | 0.000 | 0.127 |
| korban_any | 2020 | 25,169 | 0.031 | 0.073 | 0.000 | 0.000 | 0.115 |
| korban_any | 2021 | 27,345 | 0.024 | 0.062 | 0.000 | 0.000 | 0.099 |
| korban_any | 2022 | 27,261 | 0.015 | 0.049 | 0.000 | 0.000 | 0.054 |
| korban_any | 2023 | 27,267 | 0.017 | 0.053 | 0.000 | 0.000 | 0.059 |
| korban_any | 2024 | 27,334 | 0.014 | 0.050 | 0.000 | 0.000 | 0.037 |
| korban_any | 2025 | 25,327 | 0.020 | 0.061 | 0.000 | 0.000 | 0.078 |
| kerja_share | 2012 | 22,333 | 0.697 | 0.139 | 0.521 | 0.693 | 0.886 |
| kerja_share | 2013 | 22,526 | 0.698 | 0.142 | 0.518 | 0.695 | 0.890 |
| kerja_share | 2014 | 22,730 | 0.700 | 0.137 | 0.527 | 0.698 | 0.885 |
| kerja_share | 2015 | 22,707 | 0.691 | 0.144 | 0.509 | 0.687 | 0.890 |
| kerja_share | 2016 | 22,417 | 0.684 | 0.144 | 0.505 | 0.679 | 0.880 |
| kerja_share | 2017 | 22,274 | 0.673 | 0.136 | 0.502 | 0.668 | 0.854 |
| kerja_share | 2018 | 22,557 | 0.673 | 0.134 | 0.505 | 0.669 | 0.851 |
| kerja_share | 2019 | 23,845 | 0.672 | 0.136 | 0.502 | 0.668 | 0.855 |
| kerja_share | 2020 | 25,169 | 0.668 | 0.138 | 0.497 | 0.664 | 0.852 |
| kerja_share | 2021 | 27,345 | 0.662 | 0.139 | 0.487 | 0.656 | 0.849 |
| kerja_share | 2022 | 27,261 | 0.653 | 0.137 | 0.482 | 0.646 | 0.839 |
| kerja_share | 2023 | 27,267 | 0.664 | 0.138 | 0.490 | 0.659 | 0.851 |
| kerja_share | 2024 | 27,334 | 0.664 | 0.139 | 0.486 | 0.659 | 0.852 |
| kerja_share | 2025 | 25,327 | 0.676 | 0.142 | 0.497 | 0.669 | 0.869 |
| tani_share | 2012 | 22,333 | 0.454 | 0.331 | 0.000 | 0.448 | 0.917 |
| tani_share | 2013 | 22,524 | 0.455 | 0.333 | 0.000 | 0.447 | 0.926 |
| tani_share | 2014 | 22,729 | 0.434 | 0.331 | 0.000 | 0.417 | 0.907 |
| tani_share | 2015 | 22,706 | 0.443 | 0.338 | 0.000 | 0.427 | 0.924 |
| tani_share | 2016 | 22,417 | 0.428 | 0.334 | 0.000 | 0.406 | 0.909 |
| tani_share | 2017 | 22,273 | 0.424 | 0.327 | 0.000 | 0.405 | 0.892 |
| tani_share | 2018 | 22,557 | 0.417 | 0.321 | 0.000 | 0.397 | 0.879 |
| tani_share | 2019 | 23,845 | 0.411 | 0.320 | 0.000 | 0.383 | 0.879 |
| tani_share | 2020 | 25,168 | 0.409 | 0.317 | 0.000 | 0.378 | 0.872 |
| tani_share | 2021 | 27,345 | 0.444 | 0.316 | 0.000 | 0.445 | 0.882 |
| tani_share | 2022 | 27,261 | 0.436 | 0.318 | 0.000 | 0.426 | 0.888 |
| tani_share | 2023 | 27,267 | 0.428 | 0.315 | 0.000 | 0.419 | 0.877 |
| tani_share | 2024 | 27,334 | 0.424 | 0.316 | 0.000 | 0.410 | 0.875 |
| tani_share | 2025 | 25,327 | 0.405 | 0.317 | 0.000 | 0.373 | 0.870 |
| migran_kab_share | 2012 | 22,333 | 0.037 | 0.076 | 0.000 | 0.000 | 0.118 |
| migran_kab_share | 2013 | 22,526 | 0.034 | 0.073 | 0.000 | 0.000 | 0.109 |
| migran_kab_share | 2014 | 22,730 | 0.036 | 0.088 | 0.000 | 0.000 | 0.107 |
| migran_kab_share | 2015 | 22,707 | 0.036 | 0.077 | 0.000 | 0.000 | 0.117 |
| migran_kab_share | 2016 | 22,417 | 0.038 | 0.075 | 0.000 | 0.000 | 0.123 |
| migran_kab_share | 2017 | 22,274 | 0.045 | 0.079 | 0.000 | 0.000 | 0.138 |
| migran_kab_share | 2018 | 22,557 | 0.046 | 0.078 | 0.000 | 0.000 | 0.141 |
| migran_kab_share | 2019 | 23,845 | 0.044 | 0.079 | 0.000 | 0.000 | 0.134 |
| migran_kab_share | 2020 | 25,169 | 0.041 | 0.074 | 0.000 | 0.000 | 0.129 |
| migran_kab_share | 2021 | 27,345 | 0.044 | 0.079 | 0.000 | 0.000 | 0.139 |
| migran_kab_share | 2022 | 27,261 | 0.029 | 0.064 | 0.000 | 0.000 | 0.099 |
| migran_kab_share | 2023 | 27,267 | 0.023 | 0.055 | 0.000 | 0.000 | 0.080 |
| migran_kab_share | 2024 | 27,334 | 0.018 | 0.048 | 0.000 | 0.000 | 0.061 |
| migran_kab_share | 2025 | 25,327 | 0.023 | 0.052 | 0.000 | 0.000 | 0.081 |
| migran_prov_share | 2012 | 22,333 | 0.018 | 0.050 | 0.000 | 0.000 | 0.064 |
| migran_prov_share | 2013 | 22,526 | 0.016 | 0.047 | 0.000 | 0.000 | 0.057 |
| migran_prov_share | 2014 | 22,730 | 0.015 | 0.046 | 0.000 | 0.000 | 0.050 |
| migran_prov_share | 2015 | 22,707 | 0.017 | 0.046 | 0.000 | 0.000 | 0.060 |
| migran_prov_share | 2016 | 22,417 | 0.018 | 0.047 | 0.000 | 0.000 | 0.068 |
| migran_prov_share | 2017 | 22,274 | 0.022 | 0.051 | 0.000 | 0.000 | 0.080 |
| migran_prov_share | 2018 | 22,557 | 0.022 | 0.051 | 0.000 | 0.000 | 0.078 |
| migran_prov_share | 2019 | 23,845 | 0.021 | 0.051 | 0.000 | 0.000 | 0.077 |
| migran_prov_share | 2020 | 25,169 | 0.020 | 0.049 | 0.000 | 0.000 | 0.071 |
| migran_prov_share | 2021 | 27,345 | 0.021 | 0.051 | 0.000 | 0.000 | 0.080 |
| migran_prov_share | 2022 | 27,261 | 0.013 | 0.038 | 0.000 | 0.000 | 0.050 |
| migran_prov_share | 2023 | 27,267 | 0.011 | 0.035 | 0.000 | 0.000 | 0.036 |
| migran_prov_share | 2024 | 27,334 | 0.008 | 0.032 | 0.000 | 0.000 | 0.024 |
| migran_prov_share | 2025 | 25,327 | 0.011 | 0.035 | 0.000 | 0.000 | 0.036 |

Rumah tangga per satuan-tahun: 2012: median 10, p90 20, 2013: median 10, p90 20, 2014: median 10, p90 20, 2015: median 10, p90 20, 2016: median 10, p90 20, 2017: median 10, p90 20, 2018: median 10, p90 20, 2019: median 10, p90 20, 2020: median 10, p90 20, 2021: median 10, p90 20, 2022: median 10, p90 20, 2023: median 10, p90 20, 2024: median 10, p90 20, 2025: median 10, p90 20.

## 7. Penanda

r105_beda_podes (r105 Susenas berbeda dengan PODES 2024 desa tertaut; dibawa sebagai pangsa rumah tangga beda_podes_share dan flag_r105_beda_podes, tidak dibuang):

| tahun | desa | desa_r105_beda_podes |
|---|---|---|
| 2024 | 29,207 | 9 |
| 2025 | 27,163 | 2,110 |

Kor 2017: pangsa rumah tangga dengan bulan kunjungan pertama (rbln1) = Maret: 0.994.

## 8. Kerahasiaan

- Mikrodata Susenas hanya dibaca dari mount Google Drive; setiap segmen 300 MB diusir dari disk lokal sesudah dibaca. Ekstrak kolom terbatas (baris individu) hanya di `3. temp/s01_susenas_ekstrak/` (tidak ikut sinkron ke Drive) dan dihapus dengan `s01_susenas_bangun.py hapus` sesudah pembangunan final.
- `4. cleandata/s01_susenas_desa_tahun.parquet` memuat kode desa BPS: berkas terbatas, tidak untuk dibagikan. `s01_susenas_satuan_tahun.parquet` hanya memuat unit_id.
- Laporan ini dan log tidak memuat kode desa, ID rumah tangga, nama, atau baris rumah tangga.
- Satuan-tahun dengan sedikit rumah tangga (lihat n_households) adalah rata-rata dari sedikit responden; jangan diterbitkan per satuan.
