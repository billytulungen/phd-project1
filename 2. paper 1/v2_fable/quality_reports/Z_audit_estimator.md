# Audit independen estimator Paper 1 (sebelum PAP v3 dibekukan)

Dibuat 13 November 2026. Crosswalk utama CAS26, pembanding CW2. Sasaran penilaian Tier B (bawaan `publication-bar.md`); audit ini memeriksa mekanika dan validitas inferensi, bukan kesiapan naskah. Semua angka di bawah berasal dari run skrip `z_audit_*` pada hari ini; log dan tabelnya disebut di tiap butir. Tidak ada skrip atau berkas hasil lama yang diubah, `c00_master.sh` tidak dijalankan, dan tidak ada paket yang dipasang.

## Ringkasan

Angka titik pipeline benar. Implementasi ulang dari data desa, crosswalk, MMI per gempa, dan jadwal pencacahan, tanpa mengimpor kode c0x/c11, mereproduksi 77 dari 77 besaran sampai empat desimal pada kedua crosswalk: himpunan 153 episode, tujuh episode utama, jumlah T dan C, τ_e, τ, τ^A, dasar, semua lead, dan pasangan plasebo yang layak. Tidak ada bug yang mengubah τ atau τ^A.

Masalahnya ada di inferensi, dan yang terbesar menyangkut selang utama. Selang Fisher dari inferensi plasebo-waktu terlalu sempit: cakupan nominal 95% hanya tercapai 77–80% pada data nyata (setiap sel plasebo bergantian menjadi pasangan "aktual semu" dengan efek +2 pp ditanam) dan 83–89% pada simulasi parametrik yang dikalibrasi ke data. Sebabnya sederhana: tiap episode hanya punya 4–5 sel plasebo, dan sebaran dari 4–5 nilai dipakai seolah-olah sebaran nol yang diketahui. Selang jackknife CV3 dengan t(6), yang sudah ada di PAP v2 sebagai inferensi nomor dua, mencakup 95% pada data nyata dan 97% pada simulasi. Pada CAS26 itu berarti selang yang layak dipegang adalah [−4,87; 4,41], bukan [−2,97; 2,93]; batas atas kenaikan menjadi 142% dasar, bukan 94%.

Empat temuan lain mengubah angka sekunder: kovarians RI untuk lead tidak sepadan dengan estimator lead-nya, aturan lead di kode lebih longgar daripada bunyi PAP §7, dua baris R3 meminjam sebaran RI milik τ, dan satu tempat membaca isian kosong sebagai nol. Pengapit ANCOVA tidak bekerja sebagai pengapit pada data ini, dengan alasan aljabar yang dijelaskan di bagian 4.

## 1. Implementasi ulang (tugas 1)

OK. `z_audit_00_inti.py` dan `z_audit_01_reimplementasi.py` membangun semuanya dari `podes_desa_gelombang.parquet`, crosswalk, `*_mmi_satuan_gempa*.parquet`, `mmi_gempa_ringkas.parquet`, dan `jadwal_pencacahan.csv`. Episode dibentuk ulang dari MMI per gempa dengan aturan §3.3; hasilnya 153 episode dengan himpunan gempa yang identik dengan pipeline. Aturan 1–6 menghasilkan tujuh episode utama yang sama. Perbandingan lengkap ada di `z_audit_01_banding_CAS26.csv` dan `z_audit_01_banding_CW2.csv` (77/77 sama; log `z_audit_01_reimplementasi.log`).

Enumerasi penuh 25.600 kombinasi pasangan plasebo juga cocok: setiap satu dari 2.000 undian pipeline adalah salah satu nilai enumerasi saya, untuk τ maupun τ^A. Pada CAS26 enumerasi memberi rata-rata plasebo −0,20, SD 1,57, p 0,987, selang [−2,98; 2,92]; undian pipeline memberi [−2,97; 2,93].

Saya juga menghargai bacaan lain dari kalimat PAP yang ambigu (`z_audit_01_varian_*.csv`). Menanggali pencemaran menurut tiap gempa anggota alih-alih gempa utama, atau menentukan "provinsi sama" sesudah pencemaran, tidak mengubah satu angka pun. Yang mengubah angka hanya pilihan yang memang sudah terdaftar sebagai ketahanan: luaran maksimum anggota (τ −0,49) dan jendela pencemaran 24 bulan (−0,29).

## 2. Kesesuaian estimand dan estimator (tugas 2)

OK untuk τ. OLS persamaan (3) sama dengan selisih rata-rata (selisih maksimum 5×10⁻¹⁴ pp). Regresi bertumpuk di c04 dengan bobot 1/(2n_Te) dan 1/(2n_Ce) memberi persis rata-rata bobot sama: koefisien Stata −0,2307183 sama dengan rata-rata tujuh kontras yang saya hitung lewat `collapse` (selisih 8×10⁻¹⁰, dari pembulatan bobot di CSV; `z_audit_04_boottest_CAS26.log`).

RISIKO untuk lead. Pipeline tidak mengestimasi persamaan (4); ia menghitung selisih panjang berpasangan Y[lead] − Y[pra], T dikurangi C, dengan sampel sendiri untuk tiap lead. Pada tumpukan tak seimbang, regresi efek tetap persamaan (4) memberi β_0 yang hampir sama (−0,2315 lawan −0,2307) tetapi lead yang berbeda: Pidie Jaya k=−3 menjadi −1,45 (berpasangan −0,95) dan k=−4 −0,18 (+0,31); Palu k=−4 +1,21 (+0,65) (`z_audit_05_pers4_CAS26.csv`). PAP v3 sebaiknya menulis estimator lead apa adanya, yaitu selisih panjang berpasangan.

RISIKO komposisi. Lead dan kontras utama tidak dihitung pada satuan yang sama. Lead k=−3 dan k=−4 Pidie Jaya memakai 17 dari 538 satuan T (3%), karena sisanya tercemar gempa Aceh 2004 pada gelombang 2005 dan 2008; lead k=−4 dan k=−5 Palu memakai 81–82% satuan T (`z_audit_03_komposisi_lead_CAS26.csv`). Vektor studi peristiwa yang masuk HonestDiD juga mencampur himpunan episode: lead −2 dan τ atas enam episode, lead −3 dan −4 atas lima. Versi yang komposisinya dijaga tetap (lima episode, satuan bersih dan teramati di kelima gelombang) memberi lead −4/−3/−2 sebesar −0,72/+0,54/+2,10 dan τ −1,71 pada 372 satuan T.

## 3. Inferensi randomisasi (tugas 3)

### 3.1 Yang benar

OK. Kelayakan pasangan plasebo, penerapan ulang pencemaran, gempa sendiri sebagai pencemar di pasangan bukan aktual, undian gabungan antarepisode, definisi p dua sisi, pemusatan pada rata-rata plasebo, dan rumus selang semuanya sesuai PAP §6.1 dan tereproduksi. Inversi Fisher di bawah efek aditif konstan punya bentuk tertutup {δ: |τ̂ − δ − μ| < q}, jadi tidak ada kisi dan tidak ada soal monotonisitas; rumus di `fisher()` benar. Sebaran RI tidak kasar: 25.600 kombinasi memberi 25.600 nilai berbeda.

Syarat "jendela sesudah tidak memuat gempa" di `pasangan_layak` tidak pernah mengikat, karena hanya pasangan aktual yang punya gempa di antara dua awal pencacahan. Tidak berbahaya.

### 3.2 Selang Fisher tidak mencapai cakupan nominal

RISIKO, prioritas pertama. Tiga bukti, semuanya tanpa menyentuh kontras aktual.

Pertama, data nyata (`z_audit_02_ri.py` bagian D1, `z_audit_02_cakupan_data_*.csv`). Setiap kombinasi satu sel plasebo per episode dijadikan pasangan aktual semu (25.600 kombinasi), efek +2 pp ditanam pada satuan T di gelombang sesudahnya, dan sebaran acuan dibentuk dari sel plasebo lain episode itu. Karena estimator linear, cakupan terhadap +2 pp sama dengan cakupan terhadap nol tanpa penanaman; versi Bernoulli pada data satuan (400 kombinasi) memberi geseran terealisasi 1,96 pp dan angka cakupan yang searah.

| Prosedur (nominal 95%) | CAS26, data nyata | CW2, data nyata | Simulasi parametrik, enam DGP |
|---|---|---|---|
| Selang Fisher RI (PAP §6.1) | 0,77 (0,80 bila sel berikutnya tidak dibuang) | 0,78 (0,80) | 0,83–0,89 |
| τ̂ ± 1,96 SD plasebo | 0,85 (0,90) | 0,86 (0,91) | 0,88–0,93 |
| CV3, t(6) | 0,947 | 0,950 | 0,967–0,977 |
| Selang Fisher untuk τ^A | 0,70 (0,81) | 0,71 (0,81) | tidak disimulasikan |

Lebar rata-rata: Fisher 5,0–5,5 pp, CV3 7,6 pp (CAS26). Angka data nyata berasal dari hanya 30 sel yang saling bergantung, jadi ia sendiri tidak presisi; ia juga sedikit pesimistis karena sel acuan per episode berkurang satu atau dua.

Kedua, simulasi parametrik yang meniru seluruh prosedur (bagian D2, 20.000 ulangan per DGP, `z_audit_02_cakupan_simulasi_*.csv`): posisi pasangan aktual dan himpunan pasangan layak persis seperti data, skala per episode dari data (Palu 8,2 pp, Sumatera Barat 6,8, Pidie Jaya 1,0). Cakupan Fisher 0,865 bila beda level T−C iid antargelombang, 0,836 bila kontrasnya iid, 0,849 dengan AR(1), 0,847 dengan ekor tebal, 0,852 dengan satu gelombang pencilan, 0,890 dengan guncangan gelombang bersama.

Ketiga, cek kewarasan (`z_audit_02b_cek_simulasi.py`): pada kasus paling bersih, kontras normal iid, cakupan prosedur yang sama naik ke nominal hanya bila sel plasebo per episode banyak: 0,83 dengan 4 sel, 0,86 dengan 5, 0,92 dengan 10, 0,94 dengan 30, 0,95 dengan 100. Jadi kekurangan cakupan itu bukan soal data ini; ia melekat pada pemakaian 4–5 nilai sebagai sebaran nol. Ragam RI juga terkonsentrasi: Palu menyumbang 47% dan Sumatera Barat 25% (CAS26), sehingga derajat bebas efektifnya kecil.

Akibat untuk hasil utama CAS26: τ −0,23; Fisher RI [−2,97; 2,93]; CV3 t(6) [−4,87; 4,41] (SE 1,90); WCR-C Webb [−4,38; 4,55]; WCR-C Rademacher terenumerasi (128 vektor tanda) [−4,18; 4,65]. Ketiga prosedur tingkat-episode sepakat pada lebar sekitar 9 pp. Batas atas kenaikan 142% dasar (CV3) atau 146% (WCR-C), bukan 94%. Batas bawah berada di bawah minus dasar pada ketiganya. MDE ikut berubah: 2,80 × SE CV3 = 5,3 pp, atau 6,4 pp bila memakai kuantil t(6), lawan 4,38 pp di `c02_mde_CAS26.csv`. Hasil nol berbatas tetap ada, tetapi batasnya jauh lebih longgar daripada yang kini tertulis.

### 3.3 Keabsahan plasebo-waktu

RISIKO. Prosedur ini bukan uji randomisasi dalam arti penugasan yang diacak ulang: pasangan aktual tidak termasuk himpunan acuan, dan yang diasumsikan adalah keterpertukaran kontras antarpasangan gelombang di dalam episode. Empat hal melemahkan asumsi itu.

Delapan dari 30 sel plasebo terletak sesudah gempa (Yogyakarta 4, Sumatera Barat 3, Pidie Jaya 1). Inversi Fisher menganggap sel acuan tidak tersentuh efek; itu benar hanya bila efek berhenti di gelombang sesudah atau menetap sebagai geseran level. Dengan acuan pra-gempa saja (enam episode, 1.200 kombinasi) selang CAS26 menjadi [−3,22; 2,19] untuk τ enam episode −0,29.

Enam sel berbagi gelombang pra dengan pasangan aktual (pasangan pra−1 → pra), sehingga berkorelasi negatif secara mekanis dengan kontras aktual bila beda level berbalik; kemiringan pembalikan −0,92 di log deviasi mengatakan memang begitu.

Sel plasebo tidak selalu memakai himpunan T yang sama: dua sel Pidie Jaya (2005→2008, 2008→2011) memakai 17 satuan T, bukan 538.

Kontras antarepisode pada pasangan kalender yang sama tidak tampak independen. Pasangan 2011→2014 positif di lima dari enam episode (+2,7; +2,6; +1,5; +8,6; +0,9; −0,4) dan 2014→2018 negatif di lima dari enam (−1,9; −3,7; −1,0; −11,8; −9,3; +3,3): beda T−C melonjak pada gelombang 2014 di banyak episode sekaligus, gelombang ketika frasa "di desa/kelurahan" masuk ke kuesioner. Korelasi berpasangan rata-rata 0,19 dan ragam rata-rata per pasangan kalender 5,76 pp² lawan 4,48 yang diharapkan di bawah independensi; dengan enam pasangan kalender ini bukti lemah, tetapi arahnya menaikkan ragam sebenarnya di atas yang dihitung undian independen antarepisode. Lombok dan Palu berbagi pasangan aktual 2018→2021, Cianjur dan Maluku 2021→2024.

### 3.4 Presisi undian

BUG kecil (presisi). Dengan 2.000 undian, batas selang bergoyang dengan SD 0,06–0,08 pp dan p dengan SD 0,012–0,018. Pada CW2 batas atas beku 2,68 padahal nilai eksaknya 2,76. Enumerasi 25.600 kombinasi selesai di bawah satu detik dan menghapus galat ini.

## 4. Pengapit ANCOVA (tugas 4)

OK untuk kode: strata, bobot π^T, pembuangan strata kosong, dan normalisasi ulang sesuai persamaan (5), dan tereproduksi per episode.

RISIKO untuk tafsir. Untuk luaran biner berlaku identitas (selisih 0,0000 pp di 36 dari 37 sel; sel ke-37, Pidie Jaya 2005→2008, tidak punya satuan ber-Y_pra > 0 sehingga ρ_C tidak terdefinisi; `z_audit_02_ancova_*.csv`)

τ^A_e = (Ȳ₁T − Ȳ₁C) − (p_T − p_C)·ρ_C, sedangkan τ_e = (Ȳ₁T − Ȳ₁C) − (Ȳ₀T − Ȳ₀C),

dengan p pangsa satuan ber-Y_pra > 0 dan ρ_C = E[Y₁ | C, S=1] − E[Y₁ | C, S=0]. Pada data ini ρ_C rata-rata 0,08. Jadi τ^A hampir sama dengan beda level T−C di gelombang sesudah: ia mengurangi 8% dari beda pra, sementara DiD mengurangi seluruhnya. Indikator tertinggal satu gelombang hampir tidak memprediksi luaran, sehingga "ignorabilitas bersyarat pada luaran tertinggal" tidak menghapus beda level antarkelompok yang menetap.

Itu menjelaskan rata-rata plasebo −1,37 di laporan F tanpa perlu pembalikan ke rata-rata. Rata-rata τ^A sel pra-gempa −1,39 (CAS26) hampir sama dengan rata-rata beda level sesudah di sel yang sama, −1,59. Beda level itu menetap per episode: Maluku τ^A plasebo −8,0 sampai −13,5 di kelima pasangan (aktual −9,4), Palu +7,0 sampai +14,4 (aktual +0,6), Sumatera Barat rata-rata −4,7 (aktual +2,5). Angka mentah τ^A = −1,69 karena itu memuat beda level permanen; dikurangi rata-rata plasebo tiap episode ia menjadi −1,28, dengan pola per episode yang sama seperti τ_e (Palu −8,8; Sumatera Barat +7,2; Lombok −4,8).

Logika pengapit juga tidak berlaku pada rata-rata. Urutan τ_e dan τ^A_e ditentukan tanda (p_T − p_C), dan tanda itu berganti antarepisode (negatif di Yogyakarta, Sumatera Barat, Cianjur, Maluku; positif di Pidie Jaya, Lombok, Palu). Bila kebenaran tiap episode terletak di antara τ_e dan τ^A_e, yang mengapit rata-ratanya adalah rata-rata minimum dan rata-rata maksimum per episode, yaitu [−3,12; +1,20] pada CAS26, bukan [−1,69; −0,23]. Strata juga tipis: satuan T ber-Y_pra > 0 hanya 0/28, 16/443, 4/538, 6/87, 28/228, 1/67, 0/21.

Catatan sumber: Ding dan Li (2019) tidak ada di `5. main literature`, jadi syarat teoremanya tidak saya periksa dan tidak saya kutip; argumen di atas berdiri pada identitas yang diverifikasi dari data. Aturan tafsir §14.2 ("setanda dan kedua selang memuat nol → null berbatas dari selang yang lebih lebar") sebaiknya tidak lagi bersandar pada τ^A sebagai pengapit.

## 5. Uji pra-tren dan HonestDiD (tugas 5)

OK untuk hitungan. Statistik Wald tereproduksi dari (b, V) di CSV (2,1040), dan V tereproduksi dari berkas undian (selisih 7×10⁻¹⁷). Dengan kovarians eksak W = 2,18, p χ²(3) 0,535, p RI atas statistiknya sendiri 0,532. Daya Roth tereproduksi (0,39 dan 0,95). Masukan HonestDiD benar: urutan (lead −4, −3, −2, τ) kronologis, `pre(1/3) post(4/4)`, target koefisien pasca tunggal, b terpusat pada rata-rata plasebo. Menjalankan ulang `honestdid` pada (b, V) yang sama memberi angka identik dengan c03: M̄ 0,5 [−6,17; 5,89], M̄ 1 [−10,15; 9,30]; dengan V eksak [−6,27; 5,99] dan [−10,43; 9,50]. Membalik urutan pra mengubah hasil, jadi urutannya memang berpengaruh dan yang dipakai sudah benar (`z_audit_03_honestdid_CAS26.csv`). Paket R HonestDiD tidak terpasang dan tidak saya pasang; pengecekan ulang memakai paket Stata yang sama, jadi ini verifikasi masukan, bukan verifikasi algoritma.

BUG (mengubah Wald, daya, dan selang HonestDiD). Kovarians RI bukan kovarians estimator lead yang sebenarnya. Lead aktual k=−4 adalah rata-rata lima episode, tetapi di penugasan plasebo ia rata-rata atas 2,05 episode; hanya 1,6% penugasan memakai lima, dan 67% memakai dua atau kurang. Untuk k=−3: lima lawan 3,7 (`z_audit_06_komposisi_ri_lead_CAS26.csv`). Akibatnya SD RI lead −4 sebesar 5,07 pp, sepuluh kali SD jackknife antarepisode (0,53); lead −3 2,60 lawan 0,51. Lead −2 berlawanan arah: SD RI 1,49, jackknife 2,15. Sumbernya `c11_estimasi_cas26.py:387` dan `:571` (c02: 382, 566): himpunan episode pemilik tiap lead mengikuti pasangan plasebo yang terundi, bukan pasangan aktual. Uji Wald jadi hampir tidak menimbang lead −3 dan −4, dan HonestDiD menerima matriks yang salah skala. Dengan kovarians jackknife Wald = 4,97, p 0,17 (tak terpusat); tetap tidak menolak, tetapi jauh dari p 0,55. RI tidak bisa memperbaikinya untuk lead jauh, sebab Lombok dan Palu hanya punya satu pasangan plasebo yang memiliki lead −4.

BUG kecil. Aturan lead di kode lebih longgar daripada bunyi PAP §7 ("tidak ada guncangan ≥ VI di antara gelombang lead dan gelombang pra"). `kontaminasi(..., lead_waves=True)` (`c11_sampel_cas26.py:254–259`; `c01_sampel.py:218`) hanya memeriksa jendela gelombang lead itu sendiri dan jendela pasangan; guncangan di celah antara keduanya lolos. Menerapkan bunyi PAP mengubah Palu k=−3 dari +1,74 ke +2,00 (12 satuan T keluar) dan rata-rata lead −3/−4/−5 dari +0,80/−0,69/−1,01 ke +0,85/−0,72/−1,00 (CAS26); pada CW2 lead −3 dari −0,31 ke −0,17. Lead −2 dan τ tidak berubah. Wald tidak saya hitung ulang dengan aturan ini; geserannya paling besar 0,14 pp terhadap SD 2,6 pp.

RISIKO. HonestDiD bersandar pada normalitas asimtotik dengan jumlah klaster yang membesar (Rambachan dan Roth 2023, Asumsi 6 dan pembahasannya); di sini ada enam episode. Selangnya layak dilaporkan sebagai kepekaan deskriptif, bukan sebagai selang berjaminan cakupan. Dengan satu lead saja (k=−2, yang komposisinya sama dengan τ) selang M̄ 1 menjadi [−5,16; 6,90]. Daya pra-tren 0,95 dihitung terhadap dasar plasebo 4,56; terhadap dasar aktual enam episode (3,62) dayanya 0,81 untuk tren 100% dasar dan 0,25 untuk 50%. Uji di Roth (2022) memakai kriteria "tidak ada koefisien pra yang signifikan sendiri-sendiri", bukan Wald gabungan; label "gaya Roth" perlu menyebut beda itu.

## 6. Wild cluster bootstrap dan CV3 (tugas 6)

OK. Regresi, bobot, klaster (7), Webb, 9.999 ulangan, dan benih di c04 benar; `boottest` 4.5.0. WCR-C Webb p 0,903 [−4,38; 4,55]; dengan 99.999 ulangan [−4,36; 4,62]; Rademacher terenumerasi [−4,18; 4,65]. Rumus jackknife benar, dan karena τ adalah rata-rata tujuh kontras, SE CV3 identik dengan simpangan baku kontras dibagi √7 (1,8955 pada keduanya); CR1 1,8964.

RISIKO (pengungkapan). WCR-S tidak menambah apa pun di desain ini: p-nya 0,9027 lawan 0,9028 untuk WCR-C, selisih satu ulangan. Di bawah nol, model terbatas hanya berisi efek tetap episode, dan membuang satu klaster tidak mengubah efek tetap klaster lain, sehingga residu jackknife sama dengan residu terbatas biasa. Selang WCR-S dari `boottest, jk` tidak stabil ([−2,31; 1,92] pada CAS26 tetapi [−5,92; 5,02] pada CW2) dan benar tidak dilaporkan c04 (`noci`). MacKinnon–Webb tidak ada di folder literatur dan tidak saya kutip.

## 7. Estimator alternatif (tugas 7)

Deskriptif; tidak menggantikan estimand utama. SE = jackknife atas episode atau kohort. `z_audit_05_alternatif_*.csv`.

| Estimator | Pembanding dan bobot | CAS26 (pp) | SE | CW2 (pp) |
|---|---|---|---|---|
| PAP pers. (2) | C provinsi sama; bobot sama per episode; 7 episode | −0,23 | 1,90 | −0,47 |
| Pers. (4) efek tetap dua arah per episode, tumpukan tak seimbang | sama | −0,23 | 1,90 | −0,48 |
| Tumpukan berbobot Wing et al. (2024) | sama; bobot jumlah satuan T | +1,01 | 3,97 | +0,91 |
| Studi peristiwa bertumpuk, jendela seimbang (−2, −1, 0), bobot sama | 6 episode | −0,26 (e=−2: +1,84) | 2,23 | −0,52 (+0,55) |
| Sama, bobot Wing et al. | 6 episode | +1,13 (e=−2: +0,86) | 4,03 | +1,01 (−0,11) |
| Tipe Callaway–Sant'Anna ATT(g,g) | belum terguncang ≥ VII, seluruh Indonesia; bobot kohort | −0,85 (e=−2: +2,93) | 1,81 | −0,89 (+2,85) |
| Sama | belum pernah ≥ VI, seluruh Indonesia | −0,83 (e=−2: +2,95) | 1,81 | −0,87 (+2,87) |
| Sama | belum pernah ≥ VI, provinsi sama | +2,12 (e=−2: +1,11) | 4,31 | +2,07 (+0,11) |
| Tipe imputasi Borusyak et al. (2024) | efek tetap satuan + gelombang | −1,61 | 1,75 | −1,54 |
| Sama | efek tetap satuan + provinsi×gelombang | −1,17 | 1,62 | −1,23 |
| Dosis kontinu, kemiringan ΔY pada MMI di dalam episode | semua pita ≥ IV, provinsi sama; pp per satuan MMI | +0,02 | 0,83 | −0,05 |

Kesimpulan tidak berubah sifatnya: tidak ada estimator yang jauh dari nol relatif terhadap SE-nya, dan tandanya berganti menurut bobot dan pembanding. Tiga hal menjelaskan selisihnya.

Bobot. Rata-rata tertimbang Wing et al. adalah ATT agregat terpangkas dengan bobot jumlah satuan perlakuan per sub-eksperimen; pada pasangan (pra, sesudah) ia persis `tau_bobot_T` pipeline (+1,0097 dari rumus tertutup, dari regresi berbobot Q, dan dari c02). Sumatera Barat (31% satuan T, τ_e +9,1) dan Pidie Jaya (38%) mendominasi; jumlah guncangan efektifnya 3,6.

Pembanding. Kohort 2011 (Sumatera Barat) memberi +1,84 dengan pembanding nasional dan +9,31 dengan pembanding provinsi sama; τ_e +9,14 di desain utama bertumpu pada 20 satuan C yang luarannya turun dari 11,7 ke 4,2. Inilah sumber terbesar beda antarbaris, dan ia sudah tercatat di log deviasi.

Estimand. Panel bertahap memuat 13 episode (1.550 satuan pertama kali terguncang ≥ VII), tidak menerapkan aturan pencemaran dan aturan jendela ingatan, dan menimbang per satuan. Kohort 2021 (Lombok dan Palu, 314 satuan) memberi −5,9 dengan "lead" e=−2 sebesar +10,1: lonjakan beda T−C pada gelombang 2014 terbawa ke estimasi apa pun yang memakai 2018 sebagai dasar. Estimator dCdH tidak saya jalankan; perlakuannya menyerap dan satu kali per satuan pada definisi ini, sehingga ia tidak menambah perbandingan di luar dua baris di atas.

## 8. Data kosong dan pembobotan (tugas 8)

OK. `conf_any` hanya bernilai 0 atau 1; kosong hanya 526 desa pada 2008 dan tetap kosong. Tiga puluh dua desa Puncak Jaya 2008 yang hanya ada di SILASTIK tidak punya baris luaran; pada CAS26 mereka masuk sebagai anggota berisian kosong dan ke-32 satuannya kosong pada 2008 (0 yang terisi). Pada CW2 baris crosswalk tanpa luaran (635 Nias 2005, 32 Puncak Jaya 2008) tidak membuat satu pun satuan-gelombang terisi dari anggota yang tersisa. Aturan ketat membuang 34 satuan-gelombang yang terisi sebagian (semua 2008). Di sampel utama CAS26 yang hilang karena luaran kosong hanya 6 satuan T Sumatera Barat dan 8 satuan C Yogyakarta (0,42% T; 0,13% C). Luaran pecahan dari satuan multi-desa paling banyak di pembanding Maluku (33 dari 273) (`z_audit_06_kosong_CAS26.csv`). Pengisian nol pada jumlah per jenis 2008 di 02a terdokumentasi dan tidak menyentuh `conf_any`.

BUG kecil (baris sekunder). `riwayat()` memakai `np.nan_to_num` (`c11_estimasi_cas26.py:213`; c02: 208): satuan yang riwayatnya terisi di sebagian gelombang dan kosong di gelombang lain dibaca "tidak pernah berkonflik" pada gelombang kosong itu. Terkena 34 satuan T/C di CAS26 (Pidie Jaya 22, Palu 9) dan 76 di CW2. Hanya memengaruhi `HET_riwayat_*` dan pencocokan R8. Pola yang sama untuk `st_kel` (baris 447) tidak mengenai satu satuan pun.

## 9. Lain-lain (tugas 9)

BUG (dua baris sekunder). `c11_estimasi_cas26.py:685` (c02: 680): estimand yang tidak ada di tabel undian diberi sebaran RI milik τ. Itu mengenai `R3_uji_langsung_2018_2021` dan `R3_uji_langsung_2021_2024`; p dan selang Fisher kedua baris itu (CAS26: p 0,757 dan 0,149) dihitung dari sebaran τ tujuh episode, padahal barisnya rata-rata 4 dan 3 episode. PAP R3 meminta permutasi label pasangan, yang tidak diimplementasikan.

OK. Tidak ada galat geser-satu gelombang: pasangan aktual, jendela, dan batas pencemaran tereproduksi dari CSV jadwal. Pengecualian DKI, benih, dan urutan deterministik. Aturan 3 terpenuhi dengan jarak 3,7 sampai 21,2 bulan dari kejadian terakhir ke awal jendela sesudah.

RISIKO (pengungkapan). Gempa Nias 28 Maret 2005 (2.883 satuan ≥ VII) terjadi empat hari sebelum awal pencacahan PODES 2005 yang diasumsikan 1 April; hari itu belum terverifikasi dari dokumen BPS. Statusnya sebagai gempa pra-panel bergantung pada asumsi tersebut. Tidak ada episode utama yang gempanya jatuh dalam 45 hari dari awal pencacahan mana pun.

## Daftar BUG dan dampaknya

| Kode | Apa | Dampak pada τ, τ^A | Dampak lain |
|---|---|---|---|
| B1 | Kovarians RI untuk lead tidak sepadan komposisi episodenya | nol | SD lead −4 5,07 lawan 0,53 jackknife; Wald 2,10 (p 0,55) lawan 4,97 (p 0,17) dengan jackknife; selang HonestDiD memakai skala yang salah |
| B2 | Aturan lead lebih longgar daripada PAP §7 | nol | lead −3 +0,80 → +0,85 (CAS26), −0,31 → −0,17 (CW2); Palu k=−3 +1,74 → +2,00 |
| B3 | Baris R3 uji langsung meminjam sebaran RI τ | nol | p dan selang dua baris itu tidak sah |
| B4 | Riwayat konflik: kosong dibaca nol | nol | 34 satuan (CAS26) di `HET_riwayat_*` dan R8 pencocokan |
| B5 | 2.000 undian alih-alih enumerasi | nol | batas selang ±0,06–0,08 pp; CW2 batas atas 2,68 lawan eksak 2,76 |

Bukan bug kode tetapi mengubah angka kepala bila diperbaiki: kekurangan cakupan selang Fisher (bagian 3.2). CAS26 [−2,97; 2,93] menjadi [−4,87; 4,41] dengan CV3 t(6).

## Usulan untuk PAP v3

Tidak ada usulan di bawah yang dipilih dengan melihat kontras aktual; semuanya berdasar sel plasebo, simulasi, atau aljabar. Namun hasil aktual CAS26 dan CW2 sudah terlihat, dan itu perlu ditulis di §0.

Perbaikan yang harus masuk:

1. Selang dan p utama τ memakai prosedur tingkat-episode yang cakupannya terbukti: CV3 dengan t(E−1), didampingi WCR-C. RI plasebo-waktu tetap dilaporkan sebagai sebaran acuan plasebo, dengan angka cakupannya (0,77–0,89) di lampiran. Perubahan ini melebarkan selang, jadi ia berlawanan dengan kepentingan klaim.
2. RI dihitung dengan enumerasi penuh, bukan undian.
3. MDE §13 dihitung ulang dengan SE yang dipakai untuk inferensi utama.
4. Kovarians untuk Wald dan HonestDiD: jackknife episode pada himpunan episode yang tetap; RI tidak dipakai untuk lead k ≤ −3. Karena hanya enam episode, HonestDiD diberi label kepekaan deskriptif.
5. Kode lead disamakan dengan bunyi §7, atau bunyi §7 disamakan dengan kode; pilih satu sebelum beku.
6. Baris R3 uji langsung: implementasikan permutasi label pasangan atau kosongkan kolom RI-nya.
7. `riwayat()`: kosong tetap kosong.

Pengungkapan:

1. τ^A bukan pengapit pada data ini: ρ_C ≈ 0,08 sehingga τ^A ≈ beda level sesudah. Aturan §14.2 ditulis ulang tanpa peran pengapit; bila τ^A tetap dilaporkan, laporkan juga versi terpusat per episode dan rentang [rata-rata minimum, rata-rata maksimum].
2. Lead diestimasi sebagai selisih panjang berpasangan, dengan komposisi satuan dan episode per lead ditabelkan (Pidie Jaya k=−3, −4: 17 dari 538 satuan T).
3. Delapan dari 30 sel plasebo terletak sesudah gempa; dua sel Pidie Jaya memakai 17 satuan T; pola bersama gelombang 2014 antarepisode.
4. WCR-S identik dengan WCR-C di desain ini.
5. Sumatera Barat: τ_e +9,1 dengan 20 pembanding provinsi sama, +1,8 dengan pembanding nasional.
6. Daya pra-tren dinyatakan terhadap dasar aktual, dan kriteria ujinya (Wald gabungan) disebut.
7. Tanggal awal PODES 2005 belum terverifikasi dan gempa Nias 28 Maret 2005 berada empat hari sebelumnya.

Tambahan opsional:

1. Tabel estimator alternatif bagian 7 sebagai lampiran, dengan catatan beda pembanding dan estimand.
2. Studi peristiwa dengan komposisi tetap (lima episode) di samping versi sekarang.
3. Baris R11 (dasar = rata-rata semua gelombang pra) diberi inferensi yang sama dengan τ dan ditempatkan di tabel utama. Alasan ex ante: bila beda level T−C berfluktuasi di sekitar rata-rata episodenya (kemiringan pembalikan −0,92 dari sel plasebo), dasar satu gelombang lebih bising daripada rata-rata beberapa gelombang. Ini keputusan desain yang perlu diambil Billy; saya tidak mengusulkan mengganti estimand utama.

## Yang tidak dikerjakan atau belum pasti

Paket R HonestDiD tidak terpasang, jadi algoritma HonestDiD tidak diverifikasi dengan implementasi kedua. Ding dan Li (2019), MacKinnon dan Webb, dan Young tidak ada di folder literatur dan tidak dikutip; rujukan yang saya baca dari PDF di folder: Roth (2022), Rambachan dan Roth (2023), Wing et al. (2024), Callaway dan Sant'Anna (2021), Borusyak et al. (2024). Estimator Callaway–Sant'Anna dan imputasi di bagian 7 saya tulis tangan tanpa kovariat dan tanpa SE analitik; labelnya "tipe". Angka cakupan data nyata bertumpu pada 30 sel, sehingga 0,77 dan 0,80 jangan dibaca sebagai angka presisi; arah dan besarnya didukung simulasi. Dampak B2 pada Wald dan HonestDiD tidak dihitung ulang. Estimand sekunder lain di c02 (mekanisme, heterogenitas, R1–R12) tidak saya implementasi ulang satu per satu; selang Fisher mereka terkena masalah cakupan yang sama.

## Berkas

Kode: `1. dofiles/z_audit_00_inti.py`, `z_audit_01_reimplementasi.py`, `z_audit_02_ri.py`, `z_audit_02b_cek_simulasi.py`, `z_audit_03_pratren.py`, `z_audit_03_honestdid.do`, `z_audit_04_boottest.do`, `z_audit_05_estimator_alternatif.py`, `z_audit_06_lain.py`. Log: `2. log/z_audit_*`. Tabel: `5. output/tables/z_audit_*.csv`. Skrip 02, 03, 05, 06 menerima argumen `CAS26` atau `CW2`; do-file 03 menerima `CAS26`/`CW2`, do-file 04 menerima akhiran `_CAS26` atau kosong.
