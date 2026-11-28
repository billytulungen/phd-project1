# Temuan kelompok F: 04 Ekonomi perkotaan/regional/spasial dan 05 Harga properti

Disaring: 226 berkas (semua yang ada di `F_perkotaan_properti.txt`). Relevan (Y di ledger): 50. Cara kerja: grep kata kunci per pertanyaan di seluruh korpus, lalu bagian yang kena dibaca utuh (konteks ±400-2.500 karakter). Untuk makalah bencana, bagian kesimpulan dibaca juga. Halaman = nomor halaman PDF (jumlah `\f` + 1). Ligatur pdftotext ("ﬁ") ditulis biasa. Teks Rothenberg et al. punya huruf "g" pengganti spasi di pdftotext; kutipannya sudah dibersihkan dari "g" itu.

Aturan yang dinilai: "Klaim kausal hanya bila RF utama punya p RI < 0,05 DAN tandanya sama tanpa 2021 dan tanpa Palu."

Ringkasan arah: folder ini **tidak memuat pernyataan metodologis** bahwa signifikansi perlu atau tidak perlu untuk klaim kausal. Isinya praktik terapan. Praktiknya (a) mengaitkan bahasa kausal dengan asumsi desain, bukan dengan p-value; (b) makalah nol yang baik melaporkan rentang efek yang tersingkir; (c) banyak makalah bencana membaca koefisien tak signifikan sebagai bukti tidak ada efek. Pola (c) inilah yang paling ingin dicegah aturan Billy.

---

## Q1 Kausal vs signifikansi

1. **Coulson et al. (2020)**, `05__Coulson et al. (2020) Economic diversification and the resiliency hypothesis...`, hlm 7 dan 10.
   > "Note, the causal interpretation of βτ and δτ stems from the assumption that whether or not a region is hit by a natural disaster is random conditional on MSA and year-quarter fixed effects." (hlm 7)
   > "That is, to interpret our estimates as causal requires one to assume that price trends in impacted MSAs would have been proportional to price trends in non-impacted MSAs in the absence of treatment." (hlm 10)
   Tafsiran: dalam makalah bencana ini tafsiran kausal bersandar pada asumsi penugasan, bukan pada signifikansi. **Memperumit**: aturan Billy menambahkan syarat signifikansi yang tidak dipakai literatur sebagai syarat kausal.

2. **Ahlfeldt & Pietrostefani (2019)**, `04__Umum__Ahlfeldt dan Pietrostefani (2019)...`, hlm 2.
   > "For other outcomes, existing estimates are better interpreted as associations in the data since the causal interpretation would rest on the strong assumption that differences in density are historically determined by factors that have no contemporaneous effects on outcomes."
   Tafsiran: sintesis ini memilah estimasi menjadi "kausal" dan "asosiasi" menurut kekuatan identifikasinya, bukan menurut p-value. **Memperumit**: label kausal adalah soal desain. Signifikansi soal lain, yaitu presisi.

3. **Freedman et al. (2023)**, `05__Freedman et al. (2023) JUE Insight - The Impacts of Opportunity Zones on Zone Residents`, hlm 5.
   > "The clear violation of parallel trends, particularly for employment and poverty rates, would call into question any causal interpretation of results from a standard difference-in-differences approach..."
   Tafsiran: estimasi DiD bisa signifikan tetapi tetap gugur sebagai klaim kausal karena desainnya gagal. **Mendukung** gagasan bahwa signifikansi tidak cukup, dan bahwa uji desain (di aturan Billy: uji tanpa 2021/Palu) ikut menentukan.

4. **Paudel (2025)**, `05__Paudel (2025) Economic impact of large earthquakes...`, hlm 7.
   > "The parameter of interest β3 identifies the causal effect of the earthquake on residential property values under the common DID assumptions."
   Tafsiran: makalah gempa tunggal (Nepal 2015) ini menyatakan kausalitas dari asumsi DiD. **Memperumit**: praktik terbitan longgar, dan tidak ada syarat signifikansi atau ketahanan yang ditulis lebih dulu.

5. **Nian (2023)**, `04__Pengukuran spasial__Nian (2023) Incentives, penalties, and rural air pollution`, hlm 4 dan 22.
   > "Therefore, one may find null effects simply due to low statistical power. [...] In sum, it is difficult to draw credible causal inference from these additional zones." (hlm 4)
   > "For this coefficient that is statistically significant, the economic magnitude is relatively small compared to the sample mean. Further, the statistical significance disappears when using the optimal bandwidth. Hence, it is hard to conclude that the effectiveness of the zones changes with promotion incentives." (hlm 22)
   Tafsiran: koefisien yang signifikan di satu spesifikasi tetapi hilang di spesifikasi utama tidak dijadikan klaim. **Mendukung** aturan "signifikan DAN tahan spesifikasi". Logika yang sama dipakai aturan Billy untuk uji tanpa 2021/Palu.

6. **Accetturo et al. (2021)**, `05__Accetturo et al. (2021) Housing supply elasticity and growth`, hlm 23.
   > "For these reasons, we contrast the statistical significance of the coefficients, rather than their magnitude."
   Tafsiran: contoh tandingan. Perbandingan antarstudi dilakukan lewat signifikansi, bukan besaran. **Menentang** semangat aturan Billy, yang memang tidak membaca signifikansi sebagai ukuran efek (dicatat sebagai praktik yang sebaiknya dihindari).

7. **Barone et al. (2021)**, `05__Barone et al. (2021) How do house prices respond to mortgage supply`, hlm 1.
   > "Our results indicate that mortgages have a positive and significant causal effect on house prices, with an estimated elasticity of around 0.1."
   Tafsiran: frasa "significant causal effect" menggabungkan dua klaim yang berbeda. Ini contoh bahasa yang dihindari pedoman AEA tanpa bintang. Netral terhadap aturan.

8. **Pope & Pope (2015)**, hlm 9; **Greenaway-McGrevy (2025)**, hlm 2; **Hidano et al. (2015)**, hlm 2. Klaim kausal dikaitkan dengan uji falsifikasi ("this falsification test in combination with the graphical analysis is supportive of a causal interpretation", Pope & Pope hlm 9), dengan SUTVA ("Causal inference requires the Stable Unit Treatment Value Assumption (SUTVA)", Greenaway-McGrevy hlm 2), dan dengan RD ("the causal implications from RD design can be deemed as credible as those from a randomized experiment (at the points of discontinuity)", Hidano hlm 2). **Memperumit**: semuanya menunjuk ke asumsi desain, tidak ada yang menunjuk ke ambang p.

---

## Q2 Hasil tak presisi atau nol

1. **Dröes & Koster (2016)**, `05__Dröes dan Koster (2016) Renewable energy and negative externalities - wind turbines`, hlm 2 dan 15.
   > "Both the Lang et al. (2014) and Vyn and McCullough (2014) papers find that there is no statistically significant effect of wind turbines on nearby property values. It is easy to mistakenly conclude that there is no effect, while the results are actually inconclusive" (hlm 2)
   > "This does not imply that there is no effect of wind turbine shadow on house prices but that, even with the quality of data used in this study, we cannot precisely estimate its effect." (hlm 15)
   Tafsiran: ini pernyataan paling eksplisit di folder ini bahwa estimasi tak signifikan tidak sama dengan nol. **Mendukung** cara Billy melaporkan −2,79 (SE 2,62) sebagai estimasi tak informatif, bukan sebagai "tidak ada efek".

2. **Chen et al. (2023)**, `05__Chen et al. (2023) JUE Insight - The (non-)effect of opportunity zones on housing prices`, hlm 2 dan 14.
   > "All exercises yield a similar result: OZs appear to have a negligible price impact that is statistically indistinct from zero. Our results are sufficiently precise that we can generally rule out a tract-level price impact of 1.5 percentage points or more annually." (hlm 2)
   > "First, the statistical uncertainty in our price estimates cannot reject a welfare impact of zero across many specifications." (hlm 14)
   Tafsiran: judul boleh menyebut "(non-)effect" hanya karena rentang yang tersingkir sempit. **Memperumit** bagi Billy: dengan MDE 11,5 terhadap rata-rata 4,23, Paper 1 tidak bisa menulis klaim rule-out semacam ini.

3. **Freedman et al. (2023)**, hlm 1.
   > "Specifically, we estimate that following Opportunity Zone designation, employment rates of residents do not change, with statistically insignificant yet fairly precise estimates that are very near zero. We can rule out increases in employment rates larger than 0.2 percentage point with 95% confidence."
   Tafsiran: kalimat "do not change" hanya dipakai karena CI-nya sempit. **Mendukung** pembedaan antara nol yang presisi dan nol yang tidak informatif.

4. **Rothenberg et al. (2025)**, `04__Umum__Rothenberg et al. (2025) When Regional Policies Fail - KAPET Indonesia`, hlm 2, 7, 9.
   > "To verify that our null estimates of the KAPET program are precise, we use a simulated power analysis to calculate the minimum detectable effect sizes that our estimators can reliably estimate." (hlm 2)
   > "For this dependent variable, we conclude that our null result is fairly precise. Our 95 percent confidence intervals rule out effect sizes reported in prominent papers in the literature." (hlm 9)
   Tetapi juga (hlm 7):
   > "Across specifications, the effects on population are small and vary in sign, but the results are not statistically significant, suggesting that the program had no treatment effect."
   Tafsiran: makalah kebijakan Indonesia ini memakai MDE simulasi pada daya 80% (prosedur yang sama dengan Paper 1) untuk membela hasil nol, tetapi di tempat lain tetap tergelincir ke bahasa "no treatment effect". **Mendukung** praktik MDE Billy. Juga contoh tergelincir yang perlu dihindari.

5. **Imberman & Lovenheim (2016)**, hlm 17: "Our estimates are sufficiently precise to rule out all but very small positive effects on average." **Garin & Rothbaum (2025)**, hlm 25: "we do not find any effects comparable to those of the larger plants, though we cannot rule out the presence of small effects." Tafsiran: bahasa nol yang baku di jurnal top (QJE, JUE) selalu disertai rentang. **Mendukung**.

6. **Ahlfeldt et al. (2017)**, `04__Umum__Ahlfeldt et al. (2017) Urban renewal after the Berlin Wall`, hlm 22.
   > "This improvement in the stock of buildings has been accompanied by an increase in property prices in the range of 0.1–2% per year. In each case, the lower bound is not statistically distinguishable from zero. Considering the full range of estimates, there is somewhat stronger evidence of a positive policy effect on building condition than on property prices."
   Tafsiran: kesimpulan dirumuskan sebagai rentang dan kekuatan bukti yang bertingkat, bukan ya/tidak. **Memperumit** aturan biner Billy (kausal/tidak kausal). Alternatifnya adalah bahasa bertingkat.

7. **Lyu (2024)**, `05__Lyu (2024) Revisiting property tax capitalization`, hlm 8.
   > "Recent work has shown that using event study for pre-trends tests might subject to low power issue (e.g. Roth, 2022). Therefore, I conduct power calculations for pre-trends tests in Table A.3. The tests suggest that if there was a linear violation of parallel trends with slope 0.00308, then we would have 50% power to detect it."
   Tafsiran: uji pra-tren dilaporkan bersama daya ujinya. **Mendukung** praktik publication-bar Billy. Perlu dicatat bahwa plasebo lead yang "lolos" di Paper 1 juga butuh pernyataan daya.

8. **Contoh tandingan di makalah bencana (absence of evidence dibaca sebagai evidence of absence)**:
   - **Kiel & Matheson (2018)**, kebakaran Fourmile Canyon, hlm 6: "although again this figure is not statistically significant, so it would be reasonable to conclude that being in a 'high risk' or 'medium risk' area does not seem to have an impact on price". Di hlm 5 mereka sendiri lebih hati-hati: "since the interaction term is not statistically significant, we cannot conclude with certainty whether the perceptions of risk changed after the fire took place."
   - **Logan (2017)**, gempa Christchurch, hlm 17: "no significant price differentiating is detected in the coefficients for land risk control variables. [...] Therefore, on balance, the notion that consumers' accounted for land hazard risk prior to the earthquake can be rejected."
   - **Bond & Dermisi (2017)**, Canterbury, hlm 9: "The lack of any significant difference in the average sale prices of houses before or after both quakes in the TC3 areas suggests that regardless of the negative media coverage of these zones, the sale prices did not experience major shifts".
   - **Bin & Landry (2013)**, Fran dan Floyd, hlm 7: "the coefficients on the flood zone variables are not statistically significant, suggesting that initially price differentials between flood-zone properties and other properties were not present in the years preceding Hurricane Fran."
   Tafsiran: di literatur bencana-properti, hasil tak signifikan sering ditulis sebagai bukti tidak ada efek. **Mendukung** perlunya aturan baca tertulis seperti milik Billy, terutama larangan membaca p RI 0,534 sebagai "gempa tidak memengaruhi konflik". Pembanding yang netral: Nakagawa et al. (2009), hlm 12, "there is no significant evidence for negative price impacts of potentially important events such as the Great Hanshin-Awaji Earthquake".

---

## Q3 Sedikit guncangan, dominasi satu peristiwa, RI, rekentering, buang-satu

1. **Ahlfeldt et al. (2017)**, Berlin urban renewal, hlm 20-22. Ini temuan terkuat untuk Q3.
   > "The relatively large number of treatment and control areas available in Berlin arguably helps with the identification because idiosyncratic year-area specific shocks are more likely to cancel each other out within larger groups of treated or control areas." (hlm 20)
   > "The variation in point estimates is large, however. The standard deviation exceeds the mean of the point estimate if five or less treatment areas are sampled." (hlm 21)
   > "Yet, the degree of variability in the treatment estimates across the series where relatively few treatment or control areas are used is an interesting finding in its own right. It seems important to acknowledge that the inference of causal policy effects in similar settings is particularly challenging." (hlm 22)
   Tafsiran: dengan 22 area perlakuan, sebaran estimasi baru "berperilaku baik" bila tersedia ±5 area atau lebih per kelompok. Satu area menghasilkan estimasi yang hampir tidak berpola. **Mendukung** syarat "tanda sama tanpa Palu": dengan ~10,7 rangkaian efektif dan satu gempa yang memegang 25% variasi, ketergantungan pada satu unit adalah ancaman nyata.

2. **Baldomero-Quintana et al. (2025)**, `05__Baldomero-Quintana et al. (2025) Infrastructures of race...`, hlm 8.
   > "To assess whether a few pueblos significantly influence our findings, we reestimate the RDD coefficients while systematically excluding one pueblo at a time. Figure C.5 showcases the empirical distribution of these leave-one-out RDD estimates. These results demonstrate that the observed effect is not predominantly driven by any specific pueblo."
   Juga di hlm 8: randomization inference dengan 1.000 iterasi ("the probability of obtaining a randomized RDD estimate as substantial as our main RDD estimate ... is less than 0.001"), plus galat baku Conley. Tafsiran: leave-one-out dipakai sebagai uji ketahanan, dan lolosnya ikut menopang klaim. **Mendukung**: kebalikannya (tanda berbalik bila satu unit dibuang) adalah tanda bahwa efek bergantung pada unit itu.

3. **Muñoz-Morales & Singh (2023)**, penembakan di sekolah, hlm 2 dan 6.
   > "However, we are cautious in interpreting the long-term estimates, as they are driven by fewer episodes." (hlm 2)
   Tafsiran: dengan 11 peristiwa (7 di sampel utama), horizon yang hanya diidentifikasi sedikit peristiwa ditandai hati-hati, tetapi klaim tidak dibatalkan. Galat baku diklaster di census tract, bukan per peristiwa. **Memperumit**: praktiknya "hati-hati" alih-alih "tidak kausal", dan inferensinya lebih longgar daripada standar Billy.

4. **Gibbons et al. (2021)**, gempa induksi fracking di Inggris, hlm 11 dan 6.
   > "The importance of the Bowland Basin for UK shale gas development is further underlined by the fact that it is the only area where shale gas exploration wells have been fracked." (hlm 11)
   > "Across all specifications, standard errors are clustered on the ward level." (hlm 6)
   Tafsiran: efektif satu peristiwa perlakuan (Preese Hall 1), dengan inferensi di level ward, jauh di bawah level penugasan. Ancamannya ditangani dengan plasebo gempa kecil di lokasi lain dan sumur konvensional (hlm 12-14), bukan dengan inferensi yang disesuaikan untuk sedikit klaster. **Memperumit**: jurnal top field (JUE) menerima desain satu-peristiwa dengan klaster rendah. Standar Billy jauh lebih ketat daripada praktik ini.

5. **Huang (2021)**, Christchurch, hlm 7.
   > "Robust standard errors are used in columns (5) and (6) due to the small number of clusters at both the segment and area unit levels."
   Tafsiran: ketika klaster sedikit, makalah ini beralih ke SE robust, yang lebih tidak konservatif. Itu kebalikan dari rekomendasi (wild bootstrap atau RI). **Menentang** sebagai praktik. Jadi pilihan Billy (RI) lebih kuat daripada praktik yang diterbitkan.

6. **Chiovelli et al. (2025)**, `04__Umum__Chiovelli et al. (2025) Landmines and Spatial Development` (Econometrica), hlm 30.
   > "Borusyak and Hull (2025) point out that even when examining the role of exogenous transportation investments, the estimates may suffer from omitted-variables bias, as they may propagate more strongly in central areas. By taking the difference between the two MA measures, we account for the inherent correlation between market access and a locality's centrality."
   Tafsiran: contoh terapan rekentering ala Borusyak-Hull. Paparan yang diharapkan dikurangkan memakai ukuran tandingan, bukan permutasi, dan inferensinya tetap klaster distrik. **Mendukung** logika rekentering Paper 1. Paper 1 sendiri lebih jauh karena memakai RI dari permutasi.

7. **Büchler et al. (2021)**, hlm 13, dan **Couture & Handbury (2020)**, hlm 9. Shift-share dengan bobot Rotemberg: "These weights indicate which industries/languages entering the instruments are driving the results" (Büchler hlm 13); "Recent work on Bartik instruments (Borusyak et al., 2018; Goldsmith-Pinkham et al., 2019) recommend exploring which industries drive variation in the instrument" (Couture & Handbury hlm 9). Tafsiran: dalam desain shift-share, melaporkan guncangan mana yang memegang identifikasi adalah praktik baku. **Mendukung** pelaporan bahwa Palu memegang 25% variasi. Tetapi kedua makalah hanya melaporkan bobot, tidak mensyaratkan hasil bertahan tanpa sektor dominan.

8. **Ambrus et al. (2020)**, wabah kolera London, hlm 26: satu peristiwa dinilai terhadap distribusi plasebo dari batas acak di seluruh London ("the close to 30 percent drop in prices at the BSP boundary observed in Soho is well below the fifth percentile of the average price differences observed in paired subcells across London"). **Guzi et al. (2021)**, hlm 11-13: uji permutasi dan koreksi autokorelasi spasial untuk RD. **Jean et al. (2016)**, hlm 4: citra ditukar acak 1.000 kali. Tafsiran: inferensi berbasis permutasi atau plasebo lazim dipakai bila satu peristiwa atau autokorelasi spasial mengancam SE konvensional. **Mendukung** pilihan RI.

9. **Saiz & Salazar Miranda (2023)**, hlm 32: "Both scenarios emphasize the importance of appropriately clustering standard errors (Abadie et al., 2023)." **Coulson et al. (2020)**, hlm 12: "robust standard errors are clustered at the level of treatment". **Mendukung** inferensi di level penugasan.

Catatan: tidak ada berkas di folder ini yang membahas cara membaca hasil yang **berbalik tanda** bila satu peristiwa dibuang. Yang ada hanya leave-one-out yang "lolos" (Baldomero-Quintana) dan peringatan variabilitas (Ahlfeldt et al. 2017).

---

## Q4 Guncangan bersamaan (COVID, krisis)

1. **Muñoz-Morales & Singh (2023)**, hlm 3.
   > "For our main analysis, we exclude the three episodes that took place in 2007 [...] because the results might be confounded by the financial crisis that occurred around the same time, and we do not have the school attendance boundar[ies...]" ... "We discuss the results for these four episodes in Appendix B."
   Tafsiran: peristiwa yang berbarengan dengan guncangan makro **dibuang dari spesifikasi utama** dan dilaporkan di lampiran. **Memperumit**: dasar praktik untuk menjadikan "tanpa 2021" sebagai syarat. Hanya saja di sini keputusan itu masuk desain utama, bukan aturan baca sesudahnya.

2. **Crispino & Loberto (2025)**, subsidi renovasi Italia, hlm 2 dan 7.
   > "For instance, the activation of this subsidy program coincided with the COVID-19 pandemic, which had a significant impact on the housing market." (hlm 7)
   > "Accounting for the Covid-19 shock – which affected asymmetrically the housing market based on the distance from the central business district – the estimate of the effect doubles." (hlm 2)
   Tafsiran: COVID tidak dibuang. Kanal COVID dimodelkan (DiDiD dan interaksi jarak ke CBD), dan estimasinya berubah besar. **Memperumit**: alternatif selain membuang 2021 adalah memodelkan kanal COVID. Perubahan besar sesudah COVID ditangani juga muncul di sini.

3. **Daepp et al. (2023)**, Katrina, hlm 7.
   > "However, the coinciding timing of Hurricane Katrina and the housing market drivers of the Great Recession raises concerns about the role of the recession as a potential confounder. We estimate heterogeneous effects stratified by both sending and receiving neighborhood characteristics to distinguish a segregation effect from possible confounding by the Great Recession"
   Tafsiran: guncangan bersamaan dipisahkan lewat prediksi heterogenitas yang berbeda, bukan dengan membuang periode. **Memperumit**.

4. **Bäckman & Lutz (2025)**, hlm 13: periode boom COVID dipakai sebagai plasebo ("2020 (the Covid-19-era house price boom)"), dan hlm 6 membatasi sampel ke 2003-2006 sebagai ketahanan. **Gazze (2021)**, hlm 8: "focusing on a pre-2008 sample yields similar patterns ... showing that my findings are not driven by stronger effects of the 2008 housing crisis on older homes." Tafsiran: membuang periode krisis lazim sebagai **uji ketahanan**, dan hasilnya dilaporkan "serupa". **Mendukung** posisi bahwa uji tanpa 2021 relevan. Namun di literatur ini uji itu tidak pernah diperlakukan sebagai syarat yang ditulis lebih dulu.

5. **Huang (2021)**, hlm 1: "Since only one year elapsed between the first earthquake and the release of TCs, the main identification challenge is to separate the impacts of earthquakes and the i[nformation]..." Tafsiran: dalam studi gempa, kedekatan waktu dua guncangan diakui sebagai tantangan identifikasi utama.

---

## Q5 PAP, aturan baca, pengujian berganda

1. **Michler et al. (2022)**, `04__Pengukuran spasial__Michler et al. (2022) Privacy protection, measurement error...` (JDE), hlm 3, 8, 9.
   > "...[pre-analysis plans] become common in experimental economics, they are still relatively uncommon for binding researchers' hands when using observational data (Janzen and Michler, 2021). The use of a pre-analysis plan allowed us to pre-define the sources of data for inclusion in the study, what metrics would be tested using what functional forms, and how we would compare results across models in the absence of formal statistical tests." (hlm 3; awal kalimat terpotong kolom pdftotext)
   > "If methods, approaches, or inference criteria differ from our plan, we highlight these differences. Results arising from these deviations in our plan should be interpreted as exploratory." (hlm 9)
   Tafsiran: PAP untuk data observasional dengan blinding (kelompok pembangkit data terpisah dari kelompok analisis), PAP terisi ("populated PAP", Duflo et al. 2020), dan aturan bahwa deviasi bersifat eksploratif. **Mendukung** kuat praktik Billy: aturan baca yang dibekukan lebih dulu, dan analisis tambahan diberi label. **Memperumit**: catatan kaki 13 (hlm 9) menunjukkan model yang sudah dipra-spesifikasi dikeluarkan dari naskah karena "no discernible effect" (tetap ada di PAP terisi). Jadi PAP tidak menghalangi pemangkasan pelaporan asalkan ada jejaknya.

2. **Kiel & Matheson (2018)**, hlm 5-6. Sesudah interaksi risiko gabungan tak signifikan ("we cannot conclude with certainty"), mereka menulis "It is possible that the formulation of the risk variable which combines all high levels of risk is masking some of the variation" lalu memecah kategori risiko dan menemukan efek signifikan di "very high risk" (−21,7%). Tafsiran: contoh spesifikasi yang diubah sesudah melihat hasil nol. **Mendukung** perlunya aturan baca yang dikunci lebih dulu.

3. **Polloni (2019)**, hlm 2: "my DD estimates fail to detect an overall price impact [...] I argue that this result is likely due to heterogeneous treatment effects across locations". Tafsiran: hasil nol dijelaskan sesudahnya lewat heterogenitas, tanpa jejak pra-spesifikasi. **Mendukung** larangan di CLAUDE.md Paper 1 bahwa heterogenitas tidak dipakai untuk menyelamatkan hasil nol.

4. **Hill (2013)**, survei indeks hedonik, hlm 27, mengutip Shiller (2008):
   > "One could strategically vary the list of included variables until one found the results one wanted. [...] Thus, the indices have the appearance of hypotheses rather than objective facts"
   **Mendukung** alasan umum untuk aturan yang ditulis lebih dulu.

5. **Pengujian berganda**: **Amini et al. (2022)**, hlm 10: "The estimates are statistically insignificant for all variables except population and gross revenue, which are significant at the 10 % level. However, once we adjust for the fact that we are testing multiple hypothesis, they will no longer be statistically significant." **Baldomero-Quintana et al. (2025)**, hlm 5: "When conducting multiple hypothesis tests, we present FDR-adjusted p-values (q-values) as suggested by Anderson (2008)." Tafsiran: koreksi berganda dipakai untuk luaran sekunder atau mekanisme. Tidak ada yang membahas hipotesis utama dengan syarat gabungan (p < 0,05 DAN dua uji tanda). Catatan untuk aturan Billy: syarat gabungan seperti itu lebih ketat daripada satu uji, sehingga daya klaimnya turun. Folder ini tidak membahas hal tersebut.

6. **Lepinteur et al. (2025)**, hlm 1: eksperimen survei "was pre-registered via Open Science Framework". Ini pra-registrasi untuk eksperimen, bukan untuk desain observasional.

Tidak ada berkas yang membahas mengubah aturan baca sesudah melihat hasil, selain label "exploratory" untuk deviasi di Michler et al.

---

## Q6 Praktik empiris di makalah bencana/gempa/konflik (contoh konkret)

- **Bahasa kausal dari desain, tanpa syarat signifikansi atau ketahanan yang ditulis lebih dulu**: Paudel (2025, hlm 7), Coulson et al. (2020, hlm 7, 10), Bin & Landry (2013, hlm 6-7, "true causal effects ... Assuming that properties outside the flood zone represent a valid control group"), Singh (2019, hlm 5), Hidano et al. (2015, hlm 2).
- **Pra-tren tak signifikan dipakai sebagai validasi**, padahal ini ditolak publication-bar Billy: Paudel (2025, hlm 11): "I therefore fail to reject the null hypothesis of parallel trends." Fekrazad (2019, hlm 7): "the coefficients on all (except 1) lead variables in the 4 regressions are statistically insignificant at the 5% level, supporting the validity of the relationship". Kiel & Matheson (2018, hlm 6): "gives us confidence in our approach". Chiovelli et al. (2025, hlm 22): "The F -test fails to reject the null hypothesis of no differences in luminosity".
- **Hasil tak signifikan dibaca sebagai tidak ada efek**: Logan (2017), Bond & Dermisi (2017), Bin & Landry (2013), Kiel & Matheson (2018), lihat Q2 butir 8.
- **Sedikit peristiwa yang dominan**: hampir semua makalah gempa-properti di folder ini adalah studi satu peristiwa atau satu rangkaian: Christchurch/Canterbury (Huang, Bond & Dermisi, Logan), Nepal 2015 (Paudel), Preese Hall (Gibbons et al.), Sandy (Ortega & Taşpınar, Cohen et al. 2021), Fourmile Canyon (Kiel & Matheson). Inferensinya diklaster di unit spasial kecil, bukan di level peristiwa. Tidak satu pun memakai RI di level peristiwa atau wild bootstrap. Fekrazad (2019, hlm 6) menyebut efek gempa berkorban besar "is not precisely estimated and is statistically insignificant at the 5% level" karena peristiwanya sedikit, lalu tidak mengklaimnya.
- **Konflik**: Chiovelli et al. (2025, ranjau pascaperang saudara Mozambik) dan Muñoz-Morales & Singh (2023, kekerasan penembakan) adalah yang paling dekat. Keduanya memakai uji pra-tren dan ketahanan, tetapi tidak membuat aturan baca biner. Muñoz-Morales & Singh menandai horizon yang hanya didukung sedikit peristiwa sebagai "cautious".
- **Implikasi untuk aturan Billy**: dibandingkan praktik terbitan di folder ini, aturan Billy jauh lebih konservatif. Folder ini tidak memberi preseden langsung untuk syarat gabungan "p RI < 0,05 DAN tanda sama tanpa 2021 dan tanpa Palu", tetapi juga tidak memberi argumen menentangnya. Argumen yang paling relevan datang dari Ahlfeldt et al. (2017): dengan sedikit unit, estimasi sangat bervariasi menurut unit mana yang masuk, dan inferensi kausal "particularly challenging".

---

## R Rujukan

| Rujukan yang dicari | Dikutip? | Berkas dan apa yang dikutip |
|---|---|---|
| Wasserstein & Lazar 2016 | Tidak | tidak ada di 226 berkas |
| Imbens 2021 (JEP p-values) | Tidak | yang ada hanya Imbens lain: Imbens & Rubin 2010 (Saiz & Salazar Miranda), Athey & Imbens 2017 (Meng 2023), Arkhangelsky et al. 2021 (Rothenberg et al., Paudel) |
| Amrhein, Greenland & McShane 2019 | Tidak | tidak ada |
| Young 2019 (QJE, Channeling Fisher) | Tidak | yang terdekat: **Waxman et al. (2020)** mengutip Young (2017) "Consistency Without Inference: Instrumental Variables in Practical Application" (hlm 12, 30) untuk kehati-hatian tafsiran IV |
| Borusyak, Hull & Jaravel 2022 | **Ya** | **Almagro & Domínguez-Iino (2025)** hlm 9, 40 (REStud 89(1), 2022) untuk instrumen shift-share; **Büchler et al. (2021)** hlm 5, 14 (REStud, 2021, doi) untuk asumsi validitas shift-share; **Couture & Handbury (2020)** hlm 9, 27 (NBER WP 24997, 2018) untuk menelusuri industri mana yang menggerakkan instrumen; **Barone et al. (2021)** hlm 6, 14 (NBER WP 2018) untuk syarat eksogenitas Bartik |
| Borusyak & Hull (paparan tidak acak) | Ya (terkait) | **Chiovelli et al. (2025)** hlm 30, 38: "Borusyak and Hull (2025) ... Non-Random Exposure to Exogenous Shocks: Theory and Applications, Econometrica 91 (6)". Tahun tercetak 2025 padahal volume 91 = 2023, dicetak apa adanya. Dipakai untuk membangun market access terekentering |
| Olken 2015 (JEP PAP) | Tidak | **Michler et al. (2022)** hlm 8, 24 mengutip Duflo, Banerjee, Finkelstein, Katz, Olken & Sautman (2020), "In praise of moderation: Suggestions for the scope and use of pre-analysis plans for RCTs in economics" (NBER WP 26993) |
| Abadie 2020 (AER: Insights) | Tidak | yang ada: Abadie, Athey, Imbens & Wooldridge (2023) "When should you adjust standard errors for clustering?" di **Saiz & Salazar Miranda (2023)** hlm 32 |
| McCloskey & Ziliak | Tidak | Naoi et al. (2009) mengutip J.P. Ziliak, tetapi untuk value of statistical life (Kniesner et al. 2007), bukan Ziliak-McCloskey |
| Lainnya yang relevan | | Roth (2022) di **Lyu (2024)** hlm 8 (daya pra-tren); Black et al. (2022) simulated power di **Rothenberg et al. (2025)** hlm 7-9; Anderson (2008) di **Baldomero-Quintana** hlm 5, 14 dan **Currie et al. (2015)** hlm 31; Cameron & Miller (2015) di **Nian (2023)** hlm 7; Conley (1999) di banyak berkas |
