# Isu promotor tentang perlakuan biner, dan bagaimana indeks stok paparan menjawabnya

Tanggal: 29 Nov 2026. Pemicu: Billy, "sebelumnya kita mau menghandle beberapa isu yang diangkat oleh promotor jika hanya pakai binary; coba dipelajari dan disertai literatur pendukung". Catatan ini tidak memuat estimasi baru.

Label sumber:
- **[L]**: teks PDF di `5. main literature/` dibaca langsung.
- **[W]**: data bibliografi dicek lewat web 29 Nov; isinya tidak dibaca ulang.
- **[P]**: angka dari log deviasi v3 atau keluaran proyek.

## 1. Isu yang diangkat promotor

Sumber: deck `~/Downloads/ide exposure.pptx` (slide 1–2), juga diarsip di Drive sebagai `2026-09-29 ide_exposure.pdf`.

Slide 1 menyebut tiga hal tentang strategi identifikasi lama ("extensive margin: kena vs ga kena"):
- **I1.** Desain biner mengasumsikan proses bertahap (staggered) dengan status perlakuan yang tidak berubah (menyerap).
- **I2.** Desain biner tidak menangkap margin intensif, yaitu guncangan kuat lawan lemah.
- **I3.** Desain biner tidak menangkap akumulasi beberapa gempa di tempat dan waktu yang berbeda.

Slide 2 berisi usulan promotor. Paparan dibangun mirip market access, ditambah dimensi waktu: desa i terpapar oleh beberapa titik gempa di sekitarnya, sejak m tahun sebelum t:

$$\text{Gempa}_{it}=\sum_{t'=t-m}^{t} e^{-\theta m}\sum_{k=1}^{K}\frac{\text{Richter}_{kt'}}{d_{ik}^{2}}$$

## 2. Mengapa isu-isu itu nyata di data kita [P]

Ketiga isu terbukti di data proyek sebelum indeks stok dipakai.

- **I1, perlakuan menyerap.**
  - 75,4% desa terpapar sudah masuk kohort 2005, sehingga tidak punya pra-periode.
  - Efek kohort berbalik tanda menurut gelombang kalender.
  - Semua hasil utama hilang bila gelombang 2021 dan 2024 dibuang.
  - Desa terkena gempa berulang. Definisi interval episodik membuang 21,6% paparan yang benar, termasuk 94% desa Palu dan Lombok 2018.
  - Sumber: memori `project_within_event_design_20260812`, `project_provwave_rescue_20260816`, `project_exposure_interval_defect_20260812`.
- **I2, margin intensif.** Ambang MMI ≥ VI membuang perbedaan antara desa di dekat dan jauh dari ambang. Di dalam satu gempa, hanya 4,6% pasangan desa bertetangga berseberangan di ambang MMI VI pada Palu 2018 (memori `project_fig_event_mmi_palu_20260929`).
- **I3, akumulasi.** Selang antargelombang PODES 3–4 tahun, sedangkan luaran hanya mengamati 12 bulan. Di q21, sekitar 82% variasi pengidentifikasi berasal dari gempa yang jatuh sebelum jendela ingatan gelombang berikutnya. Dengan indikator biner "kena di periode ini", variasi itu hilang atau tercampur.

## 3. Literatur pendukung, per isu

| Isu | Literatur | Apa yang didukungnya | Sumber |
|---|---|---|---|
| I1 | de Chaisemartin & D'Haultfœuille (2020), AER: *Two-Way Fixed Effects Estimators with Heterogeneous Treatment Effects* | TWFE berbobot negatif bila efek heterogen. Ini juga berlaku untuk perlakuan non-biner, dan alat `twowayfeweights` kami (D59) berasal dari makalah ini | [L] |
| I1 | de Chaisemartin & D'Haultfœuille, *Difference-in-Differences Estimators of Intertemporal Treatment Effects*, arXiv 2007.04267 v14 (Mei 2026) | Abstrak: "The treatment may be non-binary, non-absorbing, and the outcome may be affected by treatment lags". Ini kerangka formal untuk gempa berulang dan berdosis. Abstrak yang sama menyebut regresi TWFE bisa bias bila efeknya heterogen | [L] |
| I1 | Callaway & Sant'Anna (2021); Sun & Abraham (2021); Goodman-Bacon (2021) | Estimator bertahap untuk perlakuan biner yang menyerap. Asumsi itulah yang dipersoalkan promotor | [L] |
| I1–I3 | Schmidheiny & Siegloch (2023), *Journal of Applied Econometrics* 38(5): 695–713 | Event study dengan ujung yang di-bin setara secara numerik dengan model distributed lag, dan bisa diperluas ke beberapa perlakuan dengan intensitas berbeda. Stok berbobot waktu adalah distributed lag yang bobot lag-nya dibatasi (geometrik) | [W] |
| I2 | Callaway, Goodman-Bacon & Sant'Anna, *Difference-in-Differences with a Continuous Treatment*, NBER WP 32117 (2024); arXiv 2107.02637 v8 (Des 2025); belum ada terbitan jurnal | Untuk perlakuan dosis, parameter TWFE linear sulit ditafsirkan. Perbandingan antar-dosis butuh asumsi tren paralel yang lebih kuat. Ini peringatan untuk indeks kontinu, bukan dukungan bebas syarat | [W] |
| I2 | Gignoux & Menéndez (2016), JDE 118: 26–44 (Indonesia, IFLS) | Preseden terdekat. PGA lokal dihitung dari relasi atenuasi untuk setiap gempa dan setiap kecamatan, lalu dibuat ambang intensitas VI dan VII. Waktu masuk lewat tiga keranjang umur (t sampai t−1, t−2 sampai t−5, t−6 sampai t−12). Gempa berulang dicek terpisah (§5.4.3) dan jarang terjadi di sampel mereka | [L] |
| I2 | Kirchberger (2017), JDE: *Natural disasters and labor markets* (Yogyakarta 2006) | Memakai intensitas ShakeMap USGS, ukuran eksogen berbasis PGV/PGA, bukan kerusakan yang dilaporkan | [L] |
| I2 | Guiteras, Jina & Mobarak (2015), AER P&P 105(5) | Paparan yang dilaporkan sendiri adalah proksi lemah, dan galat ukurnya berkorelasi dengan penentu luaran. Pakai ukuran fisik | [L] |
| I2 | Worden et al. (2012), BSSA | Konversi PGA/PGV ke MMI. Dasar untuk memperlakukan PGA sebagai ukuran guncangan | [L] |
| I3 | Hsiang & Jina (2014), NBER WP 20352 | Paparan siklon direkonstruksi dari model fisik untuk setiap negara dan tahun (1950–2008), dengan lag panjang. Pendapatan tidak pulih dalam 20 tahun. Ini preseden untuk paparan fisik kontinu yang terakumulasi dengan memori panjang | [W] |
| Rumus | Donaldson & Hornbeck (2016), QJE 131(2): 799–858 | Asal analogi "market access" di slide promotor: penjumlahan berbobot jarak atas banyak sumber | [W] |
| Rumus dan identifikasi | Borusyak & Hull (2023), *Non-Random Exposure to Exogenous Shocks*, Econometrica 91(6) | **Jembatan utama.** Contoh mereka sendiri adalah market access, yaitu perlakuan yang dihitung dari waktu guncangan dan geografi yang tetap. Meski guncangannya acak, paparannya tidak acak. Solusinya rekonsentrasi: kurangi rata-rata paparan atas kalender guncangan tandingan. Ini kerangka q18 dan q21 | [L] |

## 4. Apa yang dijawab indeks stok, dan apa yang tidak

| Isu | Dijawab? | Catatan dari data kita [P] |
|---|---|---|
| I1 | **Ya.** Stok tidak mengasumsikan perlakuan menyerap. Gempa baru menaikkan stok, dan stok meluruh tanpa gempa | Bayarannya, perubahan stok tercampur peluruhan mekanis. Pada D60, ΔE < 0 di 68% satuan-gelombang, dan komponen peluruhan berkorelasi −0,95 dengan E_{i,t−1}. TWFE kontinu berbobot negatif: pada D59, 48.588 dari 87.524 bobot negatif (Σ −0,661). Karena itu indeks dipakai lewat rekonsentrasi Borusyak–Hull, bukan TWFE polos |
| I2 | **Ya, dengan perubahan ukuran.** Rumus M/d² ternyata didominasi gempa jauh yang tidak terasa | Pada D58, indeks bernilai positif di 100% satuan-gelombang. Hanya 15–18% nilai indeks berasal dari gempa yang terasa ≥ MMI V. Sebab itu kernelnya diganti ke PGA GMPE batuan (D91, D94, D95; indeks 3 di q21). Strukturnya tetap: jumlah atas gempa, berbobot umur |
| I3 | **Ya.** Inilah keunggulan utama stok, karena gempa di antara jendela ingatan tetap terpakai | Waktu paruh 6 tahun adalah asumsi. Kepekaan 3 dan 9 tahun wajib dilaporkan. Gignoux & Menéndez menunjukkan alternatif bebas asumsi waktu paruh, yaitu keranjang umur |
| Baru | Isu yang tidak diangkat slide: penjumlahan slide sampai t′ = t | Blok t′ = t sama dengan jendela ingatan pertanyaan konflik PODES ("setahun terakhir"). Usulan 29 Nov: stok utama = blok t−m sampai t−1, dan blok t sebagai suku terpisah. Rumus promotor tetap; hanya blok terakhir dipisah |
| Tidak terjawab oleh pengukuran mana pun | Jumlah guncangan independen | Guncangan efektif PU040 sekitar 10,7, dan Palu menyumbang 25% variasi. Indeks yang lebih kaya tidak menambah eksperimen alam. Selang RI tetap lebar, jadi jawabannya berupa batas efek |

## 5. Kalimat untuk naskah dan promotor (draf)

> A binary indicator of strong shaking treats exposure as a one-time, absorbing event and discards both the intensity of shaking and the accumulation of repeated earthquakes, which in our setting are the norm rather than the exception. Following the market-access logic of Donaldson and Hornbeck (2016), we instead measure each village's exposure as the age-discounted sum of predicted peak ground acceleration from all earthquakes since 2000. Because such a formula treatment is non-randomly distributed even when earthquake timing is as good as random, we recentre it on its expectation over counterfactual earthquake calendars (Borusyak and Hull, 2023) and base inference on those calendars.

Klaim yang **tidak** boleh dibuat: bahwa indeks ini "menyelesaikan" heterogenitas efek. Callaway, Goodman-Bacon & Sant'Anna (2024) dan de Chaisemartin & D'Haultfœuille menunjukkan bahwa dosis kontinu membawa asumsi tambahan. Yang dijawab rekonsentrasi adalah bias dari paparan yang tidak acak, bukan heterogenitas.
