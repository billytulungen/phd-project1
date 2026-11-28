# Rencana D42: tren paralel bersyarat, semua estimator, estimasi ulang

Tanggal: 2026-11-16 (ditulis sebelum kode apa pun dijalankan)
Permintaan Billy: "pastikan bahwa estimator ATT, event study yang kita gunakan sudah kausal walaupun conditional parallel trend ... di csdid atau estimator lain harus memakai covariate time invariant. gunakan semua cara mana yang tepat, lalu estimasi kembali semuanya."

## Tujuan

Menilai, dengan uji yang bisa gagal, apakah ATT dan event study dapat dibaca kausal di bawah tren paralel bersyarat (CPT) pada kovariat yang tidak berubah waktu dan ditetapkan sebelum perlakuan. Estimasi ulang semua estimator dengan kovariat yang sama. D22 tetap estimasi utama paper (PAP v4). D42 tidak mengganti D22; hasilnya dilaporkan apa pun arahnya.

## Asumsi yang diuji

CPT: E[Y_{F+e}(0) − Y_{F−1}(0) | X, prov, G = g] = E[Y_{F+e}(0) − Y_{F−1}(0) | X, prov, G > max(F+e, F)] untuk semua e. X = 13 karakteristik 2005, diukur sebelum guncangan bagi semua satuan sampel (semua satuan tak terguncang di gelombang 2005), jadi tetap waktu dan tidak dipengaruhi perlakuan: multi_ethnic, coastal, agri_main, st_kel, urban, fac_pusk, fac_market, fac_sd_n, log_pop, n_vil, conf_any (2005), crime_theft (2005), crime_assault (2005). Provinsi = strata eksak. Tidak ada kovariat berubah waktu (menghindari bad control). Status F−2 (sel D22) adalah luaran tertinggal; perannya diperiksa terpisah lewat bracketing (B6), bukan dimasukkan ke X.

Overlap: probabilitas terguncang < 1 untuk semua X dalam provinsi kohort; diperiksa (A4).

## Sampel

Sampel bersama d70/d71: satuan KRB 3–4 dengan 13 kovariat lengkap, tanpa sel provinsi × kohort dengan < 30 pembanding (45.392 satuan; 2.436 terguncang). Luaran y_fe (D22). Panel 7 gelombang, waktu = urutan gelombang.

## Estimator (semua dengan X yang sama, perbedaan panjang dari F−1 untuk pra dan pasca)

A1. Callaway–Sant'Anna DR (Sant'Anna–Zhao "dripw": PS logit + OR linear), ATT(g,t) per kohort, dalam provinsi (pembanding hanya dari provinsi kohort itu; PS logit pada X + dummy provinsi), pembanding (a) belum terguncang pada max(t, g), (b) tak pernah terguncang. Agregasi waktu-peristiwa dengan bobot jumlah satuan terguncang. Juga varian OR saja dan IPW saja.
A2. BJS imputasi dengan efek tetap satuan + provinsi × gelombang + X × gelombang (CPT linear), pra-periode dengan plasebo sisih-keluar (seperti D40b).
A3. dCdH dengan penyesuaian regresi luaran pada X dalam provinsi (= D22 tanpa sel status F−2).
A4. Sun–Abraham dan TWFE dengan X × gelombang (pembanding; TWFE tidak tahan heterogenitas).
A5. D22 (utama, tanpa rekentering pada sampel bersama) dan versi DR D36 sebagai acuan.
Validasi: (i) DR Python = Stata drdid pada perbandingan 2×2 kohort 2021 ℓ = 0 (selisih ≤ 1e-6); (ii) BJS-X Python = Stata did_imputation dengan fe(uid prov#t) dan X×gelombang, ℓ = 0, 1 (≤ 1e-6); (iii) csdid notyet long2 dripw pada satu kohort sebagai pemeriksaan definisi pembanding.

## Diagnostik CPT

B1. Keseimbangan dan overlap: beda baku tiap X sebelum/sesudah bobot IPW per kohort; sebaran PS; ukuran sampel efektif Kish; bobot terbesar.
B2. Plasebo bersyarat (event study pra-gempa) untuk A1–A3: uji Wald gabungan atas semua plasebo yang teridentifikasi dengan kovarians jackknife CV3 (F(k, E−1)); pita sup-t.
B3. Daya uji pra-tren (Roth 2022, paket R pretrends): kemiringan linear yang dideteksi 50% dan 80%, untuk A1.
B4. HonestDiD (Rambachan–Roth 2023) untuk A1, ℓ = 0 dan ℓ = 1: magnitudo relatif M̄ ∈ {0,5; 1; 1,5; 2} dan breakdown; kovarians jackknife.
B5. Rekentering Borusyak–Hull untuk A1 (not-yet, ℓ = 0, 1, plasebo F−2) dengan 285 undian bersyarat (±25% switcher teramati, sama dengan D22), interval RI t16.
B6. Bracketing (Ding & Li 2019; Angrist & Pischke 2009): penduga luaran-tertinggal (penyesuaian Y_{F−1}, Y_{F−2} dan X, dalam provinsi, pembanding belum terguncang) vs penduga DiD A1; di bawah syarat stasioneritas efek sebenarnya berada di antara keduanya.
B7. Kepekaan himpunan kovariat: tanpa X; X; X + status F−2 (= arah D22).
B8. Plasebo per kelompok kohort (2008–2011 vs 2014–2021) di bawah A1 untuk melihat apakah kegagalan plasebo kohort 2014–2021 (D32) hilang setelah pengondisian.

Inferensi: jackknife buang-satu-gempa (CV3), t16, semua estimator; RI untuk B5.

## Aturan baca (ditetapkan sebelum hasil)

ATT ℓ dibaca "kausal di bawah CPT" untuk sebuah estimator bila ketiganya terpenuhi: (1) uji gabungan plasebo bersyarat tidak menolak pada 10% (CV3); (2) sesudah pembobotan semua |beda baku| < 0,10 dan tidak ada kohort dengan sampel efektif pembanding < 30; (3) interval HonestDiD M̄ = 1 untuk ℓ dilaporkan, dan kesimpulan (rentang efek yang tersingkir) dinyatakan dengan interval itu. Bila (1) atau (2) gagal: "tidak terbukti kausal", dilaporkan apa adanya. Daya uji (B3) selalu disebut bersama (1). Bila estimator yang lolos memberi kesimpulan berbeda dari D22, perbedaannya masuk teks utama; bila sama, lampiran dan satu paragraf teks utama.

## Keluaran

Skrip d72 (estimasi + diagnostik, Python), d72_validasi.do (Stata), d73 (HonestDiD/pretrends), d74 (tabel/gambar). Tabel A29, Gambar F17, subbagian lampiran "Conditional parallel trends", satu paragraf §6.3 (dan §5 identifikasi bila perlu).

## Risiko

Kohort kecil (2014: 19 satuan) → PS terpisah sempurna; ditangani dengan ridge 1e-6 dan trim 0,995 seperti D36, dan dilaporkan. Waktu hitung rekentering (285 × kohort × horizon logit). Kovarians jackknife singular bila plasebo jauh hanya dari sedikit gempa → uji gabungan memakai horizon dengan E ≥ 10.

## Tinjauan

Satu agen independen (Fable) meninjau rencana dan kode, tanpa akses data mikro.

## Amandemen D42a (ditulis sesudah tinjauan independen, SEBELUM kode dijalankan)

Tinjauan independen (agen Fable, hanya membaca rencana dan kode) menunjukkan: plasebo F−2 D22 sebagian mekanis (sel dicocokkan pada status F−2); X memuat luaran 2005 (conf_any) sehingga untuk kohort 2008 "DiD" sebenarnya penyesuaian luaran tertinggal; aturan "lolos uji pra-tren" lemah daya dan rawan seleksi antarvarian; PS dengan kohort 19 satuan terpisah sempurna; plasebo sisih-keluar BJS hanya menyisihkan satu gelombang sehingga F−1 tetap ikut fit (daya rendah); pembanding "hanya yang terguncang belakangan" belum ada. Perubahan:

1. Estimator primer CPT ditetapkan sekarang: dCdH-X = first switchers vs not-yet switchers dalam provinsi, penyesuaian regresi luaran pada X (tanpa sel status F−2; tanpa PS). Semua lainnya kepekaan. Klaim bertahan hanya bila tidak ada varian yang berlawanan tanda atau berbeda material (> 1 SE primer) pada ℓ = 0.
2. Aturan baca baru: (a) ekuivalensi, bukan tidak-menolak: interval 90% (t16) plasebo F−2 dan F−3 estimator primer harus berada di dalam ±δ, δ = 0,87 pp (setengah dari kenaikan terkecil yang diklaim tersingkir di teks, 1,74 pp); (b) plasebo F−3 kohort 2014–2021 di bawah estimator primer harus memenuhi (a), bila tidak, bacaan kausal untuk kohort itu ditarik dan disebut di teks utama; (c) angka utama kesimpulan = interval HonestDiD (magnitudo relatif, M̄ = 1, kovarians jackknife diskalakan (t16/1,96)², disebut aproksimasi) dan M̄ breakdown; (d) arah bias dinyatakan sebelumnya: celah pra-gempa positif lalu turun → bias pasca negatif bila penyebabnya regresi ke rata-rata, sehingga sisi atas interval yang rapuh. Uji gabungan Hotelling dan keseimbangan dilaporkan sebagai deskripsi, bukan gerbang.
3. Tambahan: (i) pembanding hanya yang terguncang belakangan (F ≤ 2024, belum terguncang pada max(t, g)) untuk dCdH-X dan CS; (ii) himpunan kovariat X-tanpa-Y (buang conf_any, crime_theft, crime_assault 2005); (iii) event study kohort seimbang: kohort 2011–2021 untuk {F−2, F, F+1} dan kohort 2014–2021 untuk {F−3, F−2, F, F+1}; (iv) BJS-X dengan plasebo menyisihkan F−1…F−k bersama; BJS tanpa X juga dihitung dengan imputer yang memberi NaN pada satuan tanpa observasi tak terperlakukan (cek bug d70); (v) tren paralel multiplikatif: versi Poisson dari dCdH-X (rasio rata-rata terprediksi pembanding, PPML pada provinsi + X); (vi) tolok ukur regresi ke rata-rata: model transisi Y_t pada Y_{t−1}, Y_{t−2}, X, provinsi × gelombang pada satuan tak pernah terguncang, memprediksi jalur pra-gempa satuan terguncang; (vii) rekentering Borusyak–Hull dipindah ke estimator primer dCdH-X (285 undian; interval disebut aproksimasi, ditambah p RI).
4. PS: CS-DR tetap dihitung sebagai kepekaan, ESS per kohort dilaporkan; tidak dipakai sebagai gerbang.
5. Tidak dikerjakan sekarang (dicatat sebagai keterbatasan): SDID per kohort, plasebo pasca-pencacahan berbasis tanggal, plasebo MMI IV–V.
