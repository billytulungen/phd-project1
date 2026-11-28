# Temuan C: buku teks (folder "10 Buku teks")

Aturan yang diuji: "Klaim kausal hanya bila RF utama punya p RI < 0,05 DAN tandanya sama tanpa 2021 dan tanpa Palu."

Disaring 30 berkas; 20 relevan (Y), 10 tidak (N: buku matematika murni, teori mikro, kunci latihan). Halaman = halaman PDF (jumlah \f + 1). Semua kutipan disalin dari teks pdftotext (ligatur "fi/fl" dinormalisasi). Label: **[MENDUKUNG]**, **[MENENTANG]**, **[MEMPERUMIT]** relatif terhadap aturan di atas.

---

## Q1 Kausal vs signifikansi

1. **Angrist & Pischke (2009)**, *Mostly Harmless Econometrics*, hlm 26-27. Identifikasi dan inferensi adalah dua FAQ yang terpisah: "Question number 3 asks, What is your identification strategy?" … "The fourth research FAQ borrows language from Rubin (1991): What is your mode of statistical inference?" Lalu haiku: "T-stat looks too good / Try clustered standard errors— / Significance gone".
   Tafsiran: tafsiran kausal bersumber dari strategi identifikasi, sedangkan inferensi adalah soal lain yang tetap bisa menggugurkan klaim. **[MEMPERUMIT]**: aturan menggabungkan keduanya dalam satu syarat, padahal buku ini memisahkannya.

2. **Angrist & Pischke (2009)**, hlm 32. "The difference in means is 0.72, a large and highly significant contrast in favor of the nonhospitalized, with a t-statistic of 58.9. Taken at face value, this result suggests that going to the hospital makes people sicker."
   Tafsiran: signifikansi yang sangat tinggi tidak cukup untuk klaim kausal tanpa desain. **[MENDUKUNG]** struktur DAN pada aturan (desain dan signifikansi sama-sama diperlukan); signifikansi sendiri jelas bukan syarat cukup.

3. **Verbeek (2017)**, *A Guide to Modern Econometrics*, hlm 77. "Whether or not such an extended interpretation of the ceteris paribus condition makes sense – and a causal interpretation is appropriate – depends crucially upon the economic context. Unfortunately, statistical tests provide very little guidance on this issue."
   Tafsiran: kelayakan tafsiran kausal ditentukan oleh konteks dan desain, bukan oleh uji statistik. **[MENENTANG]** jika aturan dibaca sebagai "p < 0,05 membuat klaim jadi kausal". Tidak menentang jika p hanya dipakai sebagai syarat bahwa efeknya ada.

4. **Cunningham (2021)**, *Causal Inference: The Mixtape*, hlm 177. "we never know a causal effect. We only estimate it. And then we rely on other procedures to give us reasons to believe the number we calculated is probably a causal effect. Randomization inference, like all inference, is epistemological scaffolding for a particular kind of belief—specifically, the likelihood that chance created this observed value through a particular kind of procedure."
   Tafsiran: RI menjawab "apakah kebetulan bisa menghasilkan angka ini", bukan "apakah angka ini kausal". **[MEMPERUMIT]**: p RI < 0,05 adalah syarat tentang kebetulan, jadi syarat kausalnya tetap harus datang dari desain.

5. **Wooldridge (2010)**, *Econometric Analysis of Cross Section and Panel Data*, hlm 919. "It is important to remember that the DL criticism of the standard difference-in-differences estimator has nothing to do with whether the increase in the minimum wage in New Jersey (in April 1992) was an exogenous event … Rather, DL's criticism only concerns inference."
   Tafsiran: masalah inferensi (sedikit klaster atau guncangan) dipisahkan dengan tegas dari eksogenitas. **[MEMPERUMIT]**: p RI yang besar melemahkan bukti adanya efek, tetapi tidak berarti desainnya tidak sah.

6. **Angrist & Pischke (2015)**, *Mastering 'Metrics*, hlm 59. "Statistically significant results provide strong evidence of a treatment effect, while results that fall short of statistical significance are consistent with the notion that the observed difference in treatment and control means is a chance finding."
   Tafsiran: dalam desain yang sah, signifikansi menjadi ambang bukti bahwa efek itu ada. **[MENDUKUNG]** syarat p < 0,05 sebagai syarat klaim efek. Catatan: konteksnya eksperimen acak.

7. **Huntington-Klein (2021)**, *The Effect*, hlm 70. "Statistical significance is not a marker of being correct or important. It's just a marker of being able to reject some theoretical distribution you've chosen." Catatan kaki 28: "The choice of 5% is completely arbitrary and yet widely applied."
   Tafsiran: ambang 5% bersifat konvensi. **[MEMPERUMIT]**: aturan sah sebagai konvensi yang ditetapkan lebih dulu, tetapi tidak punya dasar epistemik khusus.

8. **Greene (2018)**, *Econometric Analysis*, hlm 334. Greene mengutip Keane (2010): "What has always bothered me about the 'experimentalist' school is the false sense of certainty it conveys."
   Tafsiran: desain kuasi-eksperimen pun tidak memberi kepastian. **[MEMPERUMIT]**.

9. **Cunningham (2021)**, hlm 20-21. "Credible and valuable research requires that we believe that it is more important to do our work correctly than to try and achieve a certain outcome (e.g., confirmation bias, statistical significance, asterisks)."
   Tafsiran: proses lebih penting daripada hasil. **[MENDUKUNG]** semangat aturan yang ditetapkan sebelum melihat hasil.

10. **Acemoglu & Robinson (2006)**, hlm 74. "we emphasize that the patterns shown in Figures 3.5 through 3.10 do not correspond to causal effects of income and education on democracy and democratic transitions."
    Tafsiran: contoh pemisahan tegas antara pola deskriptif dan klaim kausal. Netral terhadap aturan.

## Q2 Hasil tak presisi atau nol

1. **Angrist & Pischke (2015)**, hlm 61. "The fact that an estimated difference is not significantly different from zero need not imply that the relationship under investigation is small or unimportant. Lack of statistical significance often reflects lack of statistical precision, that is, high sampling variance."
   Tafsiran: RF −2,79 (SE 2,62) harus dibaca sebagai tak presisi, bukan "tidak ada efek". **[MENDUKUNG]** konsekuensi aturan (tidak ada klaim kausal) asalkan tidak berubah menjadi klaim nol.

2. **Angrist & Pischke (2015)**, hlm 162. "Reduced-form estimates that are small and not significantly different from zero provide a strong and unbiased hint that the causal relationship of interest is weak or nonexistent as well, at least in the data at hand."
   Tafsiran: petunjuk ini hanya berlaku jika RF kecil. Di sini RF sekitar 66% dari rata-rata luaran 4,23, dan MDE-nya 11,5. **[MEMPERUMIT]**: RF ini tak presisi, bukan kecil, jadi tidak bisa dibaca sebagai petunjuk ketiadaan efek.

3. **Wooldridge (2018)**, *Introductory Econometrics*, hlm 155. "When H0 is not rejected, we prefer to use the language 'we fail to reject H0 at the x% level,' rather than 'H0 is accepted at the x% level.'"
   Hlm 157, pedoman 2: "If a variable is not statistically significant at the usual levels … you might still ask if the variable has the expected effect on y and whether that effect is practically large. … With large p-values … we are treading on thin ice because the practically large estimates may be due to sampling error".
   Tafsiran: estimasi besar dengan p besar dilaporkan dengan hati-hati, tidak disangkal. **[MENDUKUNG]**.

4. **Wooldridge (2018)**, hlm 157, pedoman 3. "It is common to find variables with small t statistics that have the 'wrong' sign. For practical purposes, these can be ignored: we conclude that the variables are statistically insignificant."
   Tafsiran: tanda dari estimasi yang tak signifikan tidak informatif. **[MEMPERUMIT]** syarat "tanda sama". Jika estimasi tanpa-2021 (+1,80) dan tanpa-Palu (+1,08) juga tak presisi, pembalikan tandanya sendiri lemah sebagai bukti. Syarat tanda baru bermakna bila sub-estimasinya cukup presisi.

5. **Verbeek (2017)**, hlm 45. "A range of alternative hypotheses could be tested (e.g. 𝛽2 = 0, 𝛽2 = 0.1 and 𝛽2 = 0.5) with the result that none of them is rejected. … Calculating a confidence interval will help to see this. If the confidence bounds are wide, a wide range of parameter values are consistent with the data."
   Tafsiran: laporkan selang kepercayaan (atau selang RI), bukan hanya p. **[MENDUKUNG]** pelaporan pendamping aturan.

6. **Glewwe & Todd (2022)**, *Impact Evaluation in International Development*, hlm 377. "By definition, any evaluation will be unlikely to detect effects that are smaller than the evaluation design's minimum detectable effect size".
   Rumus MDE ada di hlm 150.
   Tafsiran: MDE 11,5 (sekitar 2,7 kali rata-rata luaran) berarti desain ini tidak bisa mendeteksi efek yang besarnya masuk akal. Hasil nol tidak informatif bagi efek di bawah MDE. **[MENDUKUNG]** penolakan klaim kausal, sekaligus menunjukkan bahwa aturan nyaris pasti gagal karena daya, bukan karena tidak ada efek.

7. **Huntington-Klein (2021)**, hlm 217. "An estimate not being statistically significant doesn't mean it's wrong. It just means it's not statistically significant." Dan: "Never, ever … give in to the thought 'oh no, my results aren't significant, I'd better change the analysis to get something significant.'"
   Tafsiran: jangan mengubah analisis demi signifikansi. **[MENDUKUNG]**.

8. **Huntington-Klein (2021)**, hlm 397. "That's what power analysis is good at—knowing when a fight is lost and you should really go home."
   Definisi MDE ada di hlm 389.
   Tafsiran: analisis daya sebaiknya dilakukan sebelum estimasi. **[MEMPERUMIT]**: dengan MDE 11,5, analisis daya ex ante sudah memprediksi bahwa aturan ini sulit lolos.

9. **DeGroot & Schervish (2012)**, hlm 634. "When this occurs, it does not mean that the experimenter should behave as if H0 is false. Similarly, if the data do not lead to rejecting H0, the result is not statistically significant at level α0, but the experimenter should not necessarily become convinced that H0 is true."
   Hlm 635: "Another way is to replace the single value of μ in the null hypothesis by an interval … A third way is to regard the statistical problem as one of estimation rather than one of testing hypotheses."
   Tafsiran: buku ini menganjurkan null berupa interval (mirip uji ekuivalensi) dan pendekatan estimasi. **[MEMPERUMIT]**: aturan biner bisa dilengkapi dengan selang.

10. **Larsen & Marx (2018)**, hlm 362. "In a court trial, when a jury returns a verdict of 'Not guilty,' they are not saying that they necessarily believe that the defendant is innocent."
    Lihat juga Greene (2018) hlm 156: "Not rejecting the null hypothesis is not equivalent to accepting it".
    Tafsiran: tidak ditolak tidak sama dengan nol. **[MENDUKUNG]** bahasa hasil.

11. **Cunningham (2021)**, hlm 203, cat. 24. "it's actually not designed to pick up small treatment effects because often those small values will be swamped by the randomization process."
    Contoh praktik di hlm 173 (Thornton): "not precise enough to say either way anyway".
    Tafsiran: RI berdaya rendah untuk efek kecil, dan contohnya memperlihatkan bahasa yang tepat untuk hasil tak presisi. **[MEMPERUMIT]**.

## Q3 Sedikit guncangan, dominasi satu peristiwa, RI, leave-one-out

1. **Cunningham (2021)**, hlm 200-201, mengutip Young 2019. "With the removal of just one observation, 35% of 0.01-significant reported results in the average paper can be rendered insignificant at that level." Dan: "Randomization inference, it appears, is somewhat more robust to the presence of leverage in a few observations."
   Tafsiran: bukti yang bergantung pada satu pengamatan atau klaster patut diragukan, dan RI lebih tahan leverage. **[MENDUKUNG]** penggunaan RI sekaligus syarat leave-one-out (tanpa Palu).

2. **Cunningham (2021)**, hlm 488. "In the extreme case with only one treatment unit, the over-rejection rate at a significance of 5% can be as high as 80% in simulations even using the wild bootstrap technique … I have preferred to use randomization inference following Buchmueller et al. [2011]."
   Tafsiran: dengan sedikit unit perlakuan, RI lebih disukai daripada SE klaster atau wild bootstrap. **[MENDUKUNG]** p RI sebagai ukuran inferensi utama.

3. **Cunningham (2021)**, hlm 183. "That means that you need to know your data and the process by which units were assigned to treatment to know how to conduct the randomization inference."
   Tafsiran: RI hanya sah bila skema permutasinya meniru aturan penugasan (di sini: waktu gempa dipermutasi di dalam zona tektonik). **[MEMPERUMIT]**: p RI 0,534 hanya bermakna sejauh skema itu benar.

4. **Cunningham (2021)**, hlm 440. "Borusyak et al. [2019] … show that exogenous independent shocks to many industries allow a Bartik design to identify causal effects regardless of whether the shares are exogenous".
   Hlm 441 (Rotemberg weights): "higher valued weights indicate that those instruments are responsible for more of the identifying variation … If regions with high weights pass some basic specification tests, then confidence in the overall identification strategy is more defensible."
   Tafsiran: kerangka guncangan butuh banyak guncangan independen, sedangkan sekitar 10,7 rangkaian efektif dengan Palu 25% melemahkannya. Pemberat terbesar harus diperiksa khusus. **[MENDUKUNG]** pemeriksaan tanpa-Palu. **[MEMPERUMIT]**: dominasi dipakai sebagai diagnostik, bukan otomatis sebagai pembatal.

5. **Wooldridge (2018)**, hlm 340. "Outlying observations can provide important information by increasing the variation in the explanatory variables (which reduces standard errors). But OLS results should probably be reported with and without outlying observations in cases where one or several data points substantially change the results."
   Hlm 673: "do your results change much when those observations are excluded from the estimation? If so, you may have to alter functional forms to allow for these observations or argue that they follow a completely different model."
   Tafsiran: laporkan dengan dan tanpa Palu. Bila tandanya berubah, salah satu kemungkinan adalah Palu memang berbeda (heterogenitas), bukan bahwa efeknya palsu. **[MENDUKUNG]** pelaporan. **[MEMPERUMIT]** tafsiran pembalikan tanda.

6. **Huntington-Klein (2021)**, hlm 240. "And keep in mind, it's fine for the presence of the outlier to affect the slope of the OLS line. In fact, it should." Cat. 50: "If it didn't, we could save ourselves a lot of time with this transformation business and just drop all the outliers."
   Tafsiran: pengaruh besar satu pengamatan tidak dengan sendirinya cacat. **[MEMPERUMIT]** syarat tanda-sama-tanpa-Palu.

7. **Voth, dalam Bisin & Federico (2021)**, hlm 298, cat. 12. "Most of the fragility critique appears to be a case of 'reverse p-hacking', where out of the N specifications in a paper, a single one is singled out and subjected to every possible permutation, until a coefficient drops below standard significance levels. A fair-minded approach would instead consider the overall pattern of coefficient size and significance".
   Tafsiran: membiarkan satu pengujian kerapuhan menentukan vonis bisa menjadi p-hacking terbalik. **[MENENTANG]** sebagian. Namun aturan ini ditetapkan lebih dulu dan hanya memuat dua pengecualian yang punya alasan desain (COVID, dominasi Palu), jadi bukan pencarian ex post seperti yang dikritik Voth.

8. **Voth, dalam Bisin & Federico (2021)**, hlm 298. "The standard Conley correction of standard errors for spatial correlation is sufficient to assess the significance of findings. If randomization inference is to be used, it should only be used with spatial noise as the exogenous variable".
   Hayashi (2000) hlm 361: "Statistical inference treating countries as if they were independent data points would overstate statistical significance."
   Tafsiran: ketergantungan spasial menggelembungkan signifikansi. Voth berpendapat RI harus menjaga struktur spasial. **[MEMPERUMIT]**: permutasi waktu di dalam zona tetap menjaga geografi paparan, dan hal ini perlu dinyatakan.

9. **Angrist & Pischke (2009)**, hlm 341. "Alas, the bottom line here is not entirely clear, nor is the more basic question of when few clusters are fatal for inference. … At a minimum, you'd like to show that your conclusions are consistent with the inferences that arise from an analysis of group averages, since this is a conservative and transparent approach."
   Angrist & Pischke (2015) hlm 224: "a pair or a handful of clusters may not be enough."
   Tafsiran: pakai inferensi konservatif dan transparan bila klaster sedikit. **[MENDUKUNG]**.

10. **Wooldridge (2010)**, hlm 918-920. "Thus the DL approach can be used in situations where one requires very strong statistical evidence for the effect of a policy." Dan: "Why should we reject the usual large Mg inference simply because the job-training program has heterogeneous effects?"
    Tafsiran: inferensi konservatif cocok untuk "bukti statistik sangat kuat". Namun jika estimand didefinisikan sebagai rata-rata atas gempa yang benar-benar terjadi, heterogenitas antargempa tidak membatalkan inferensi. **[MEMPERUMIT]**: syarat tanpa-Palu menguji generalisasi ke populasi gempa, bukan estimand bobot-sama atas gempa sampel.

11. **Angrist & Pischke (2009)**, hlm 257. "It's heartening to find that the estimated effects of interest are unchanged by the inclusion of these trends, and discouraging otherwise."
    Tafsiran: kestabilan estimasi lintas spesifikasi menopang tafsiran kausal. **[MENDUKUNG]** syarat tanda-sama.

## Q4 Guncangan bersamaan (COVID)

Tidak ada buku teks di folder ini yang membahas membuang periode pandemi, apalagi menjadikannya syarat atau sekadar uji ketahanan. Temuan terdekat:

1. **Huntington-Klein (2021)**, hlm 439. "So keep it short, unless you're in a situation where you're sure that in your case there really is nothing else going on besides your treatment and business-as-usual in the long term".
   Hlm 441: "This is good both for supporting the 'nothing else changes at the same time' assumption".
   Tafsiran: asumsi "tidak ada kejadian lain bersamaan" diakui sebagai asumsi identifikasi. **[MENDUKUNG]** perlakuan COVID sebagai ancaman identifikasi (alasan desain), bukan sekadar dekorasi.

2. **Glewwe & Todd (2022)**, hlm 196. "changes over time that have nothing to do with the impact of the program may be mistakenly included as part of the estimated program effect. Economy-wide effects could be affecting outcomes such as earnings or employment, or regional weather shocks could be affecting outcomes such as land productivity."
   Tafsiran: guncangan luas yang bersamaan mencemari estimasi. **[MENDUKUNG]** syarat tanpa-2021. Catatan: buku ini tidak menyebut membuang periode sebagai solusi.

3. **Cunningham (2021)**, hlm 489-490. "Just because they were similar before does not logically require they be the same after." Dan: "technically pre-treatment similarities are neither necessary nor sufficient to guarantee parallel counterfactual trends [Kahn-Lang and Lang, 2019]."
   Tafsiran: lolosnya plasebo lead dan uji keseimbangan tidak menyingkirkan guncangan bersamaan sesudah perlakuan. **[MENDUKUNG]** perlunya syarat tanpa-2021 secara terpisah.

4. **McCawley, dalam Hill (2014)**, hlm 513. "it is difficult to disentangle the long-term effects of the large aid program on the one hand and of the 2005 peace settlement on the other."
   Tafsiran: contoh Indonesia (Aceh) tentang dua guncangan bersamaan yang tidak bisa dipisahkan. Ilustrasi saja, bukan aturan.

5. **Huntington-Klein (2021)**, hlm 478. "When failing a prior trends test, some researchers will see this as a reason to add 'controls for trends' to salvage their research design … this can have the unfortunate effect of controlling away some of the actual treatment effect".
   Tafsiran: koreksi ex post bisa menghapus efek yang sebenarnya. **[MEMPERUMIT]**: membuang 2021 juga membuang efek yang sungguh terjadi pada gelombang itu, jadi syarat ini mengubah estimand.

## Q5 PAP, aturan baca, pengujian berganda

1. **Greene (2018)**, hlm 158. "We will decide in advance how far the estimate of b2 must be from zero to lead to rejection of the null hypothesis. Once the rule is laid out, the test, itself, is mechanical. … The crucial element is that the rule is decided upon in advance."
   Tafsiran: logika Neyman-Pearson menuntut aturan yang ditetapkan sebelum data dilihat. **[MENDUKUNG]** kuat.

2. **Glewwe & Todd (2022)**, hlm 137. "Pre-analysis plans (PAPs) are designed to avoid data mining by committing researchers, in writing, to a limited set of analyses before they begin to analyze the data. … any analysis that goes beyond what is specified in the PAP is considered to be exploratory".
   Hlm 138: "a strictly followed PAP can provide strong evidence that data mining did not occur".
   Hlm 140: alternatif berupa PAP sederhana ditambah analisis eksploratori berlabel, atau PAP berurutan.
   Tafsiran: aturan baca yang dibekukan adalah praktik yang dianjurkan. Mengubahnya sesudah melihat hasil menjadikan analisis itu eksploratori. **[MENDUKUNG]**. Hlm 138-139 juga mencatat kelemahan PAP (kaku, mekanisme tak terduga). **[MEMPERUMIT]**.

3. **Glewwe & Todd (2022)**, hlm 164, merangkum Schochet (2008). "(2) protocols for multiple hypothesis testing be established before data analysis to reduce the possibility that tests could be manipulated".
   Hlm 162: "Because of the potential for loss of power, there is controversy in the literature as to the usefulness of multiple testing procedures."
   Tafsiran: protokol uji ditetapkan lebih dulu, dengan biaya berupa daya. **[MENDUKUNG]**, sekaligus **[MEMPERUMIT]** (persyaratan konjungtif menurunkan daya).

4. **Wooldridge (2018)**, hlm 156. "Unfortunately, one's willingness to consider higher significance levels can depend on one's underlying agenda."
   Tafsiran: ambang alpha harus ditetapkan sebelum hasil dilihat. **[MENDUKUNG]**. Hlm 157 memberi contoh pembaca yang berbeda pendapat ("opinions would legitimately differ on whether a one-sided p-value of .11 is sufficiently small"). **[MEMPERUMIT]**.

5. **Wooldridge (2018)**, hlm 674. "we can try to minimize data mining by not searching over numerous models or estimation methods until a significant result is found and then reporting only that result. If a variable is statistically significant in only a small fraction of the models estimated, it is quite likely that the variable has no effect in the population."
   Tafsiran: klaim yang hanya muncul di sebagian kecil spesifikasi patut diragukan. **[MENDUKUNG]** syarat konjungtif.

6. **Voth, dalam Bisin & Federico (2021)**, hlm 295. "One simple way to address the multiple hypothesis testing problem would be to pre-register empirical analyses … Researchers would have to state ex ante which patterns in the data they expect, and why."
   Tafsiran: pra-registrasi dianjurkan juga untuk data observasional. **[MENDUKUNG]**.

7. **Verbeek (2017)**, hlm 81. "In general, data snooping refers to the fact that a given set of data is used more than once to choose a model specification and to test hypotheses."
   Hlm 46: Brodeur et al. (2015) menemukan "a tendency of researchers to inflate the value of almost-rejected tests by choosing slightly more 'significant' specifications."
   Tafsiran: inflasi uji yang hampir lolos adalah risiko nyata. **[MENDUKUNG]** larangan mengubah aturan.

8. **du Plessis, dalam Kincaid & Ross (2009)**, hlm 452. Hoover & Perez punya tiga sikap: "First, don't do it, but if you must, then adjust the tests accordingly. Second, you can't avoid data mining, hence you should investigate and (somehow) report al possible model specifications. Thirdly, data mining is an essential part of reasonable econometrics, but needs to be implemented in the right way."
   Hlm 456 (Mayer): penulis didorong "to report more than just the final specification, especially that they report specifications that conflict with the final model".
   Tafsiran: laporkan spesifikasi yang bertentangan. **[MENDUKUNG]** pelaporan tanpa-2021 dan tanpa-Palu apa pun hasilnya.

9. **DeGroot & Schervish (2012)**, hlm 634. "it seems more reasonable for the experimenter to take the values of both α(δ) and β(δ) into account when choosing a test procedure, rather than to fix a value of α(δ) and minimize β(δ)."
   Tafsiran: alpha tetap 0,05 dengan daya rendah (MDE 11,5) mengabaikan galat tipe II. **[MEMPERUMIT]**: aturan sah, tetapi dirancang hampir pasti tidak lolos untuk efek yang besarnya realistis.

10. **Huntington-Klein (2021)**, hlm 481, cat. 31. "if you have a lot of pretreatment periods, then by sheer chance alone some might show effects anyway … don't freak out."
    Angrist & Pischke (2015) hlm 37: "In tables with many comparisons, the presence of a few isolated statistically significant differences is usually also attributable to chance."
    Tafsiran: dalam uji berganda (keseimbangan, plasebo), satu kegagalan bisa kebetulan, dan logika yang sama berlaku untuk satu keberhasilan. **[MEMPERUMIT]**.

11. **Cunningham (2021)**, hlm 589-590, merangkum Ferman et al. 2020. "it is theoretically possible to 'hack' the analysis in order to find statistical significance that suits one's priors." Rekomendasinya: "presenting multiple results under a variety of commonly specified specifications."
    Tafsiran: RI dan synth pun rentan pencarian spesifikasi. **[MENDUKUNG]**.

## Q6 Praktik empiris (bencana, konflik, Indonesia)

1. **Bisin & Federico (2021)**, bab 20, hlm 638, tentang Belloc et al. (2016). "Belloc et al. (2016) argue that earthquakes were dramatic, unexplainable events that were justified as acts of a vengeful God. … they find that earthquakes delayed commune development only in places governed by bishops, presumably because bishops had a stronger hold of their subjects than did secular rulers".
   Tafsiran: efeknya diringkas dengan bahasa kausal ("delayed"), mekanismenya dengan pagar ("presumably"). Bahasa kausal tidak dikaitkan dengan p dalam ringkasan ini (BELUM TERVERIFIKASI terhadap makalah aslinya).

2. **Bisin & Federico (2021)**, bab 21, hlm 698, tentang konflik sipil dan intervensi. "research designs relying on shift-share instruments, while possibly enabling more systematic cross-national analyses, may be susceptible to confounding due to spurious trends (see, for instance, Christian and Barrett (2017))." Juga: "The most credible causal estimates in this literature … rely on more narrow, within-case variation; but it is unclear the extent to which any one of these internally-valid studies of individual historical cases can be prudently generalized".
   Tafsiran: desain shift-share untuk konflik (Nunn-Qian, Dube-Naidu) rawan tren palsu. Validitas internal di dalam satu kasus tidak menjamin generalisasi. **[MENDUKUNG]** syarat tanpa-Palu dan tanpa-2021 sebagai uji generalisasi.

3. **Mietzner, dalam Hill (2014)**, hlm 82. "the full implementation of decentralization in the post-2001 period not only prevented the outbreak of further mass violence, but also helped to end existing conflicts."
   Tafsiran: klaim kausal tentang konflik komunal Indonesia yang ditarik dari deret waktu deskriptif (Varshney et al.) tanpa uji apa pun. Ini contoh praktik yang tidak dituntut aturan seketat ini (literatur studi wilayah).

4. **Huntington-Klein (2021)**, hlm 584. Abadie & Gardeazabal (2003), konflik Basque: "Statistical significance is generally not determined by figuring out the sampling distribution of our estimation method beforehand, but rather by 'randomization inference,' a method of using placebo tests to estimate a null distribution".
   Cunningham (2021) hlm 599: p eksak California 0,026 "less than the conventional 5% most journals want to (arbitrarily) see for statistical significance."
   Tafsiran: pada studi konflik dengan satu unit perlakuan, RI dan plasebo adalah inferensi standar, dan ambang 5% disebut arbitrer tetapi tetap dipakai.

5. **Glewwe & Todd (2022)**, hlm 66. "To the authors' surprise, they found that the average treatment effect on students' test scores was small and statistically insignificant. Subgroup analysis revealed that the books did have a significant positive effect for the most advanced students".
   Lihat juga hlm 122 tentang data mining subkelompok.
   Tafsiran: contoh hasil rata-rata nol yang diikuti heterogenitas. Buku ini sendiri memperingatkan bahwa praktik semacam itu butuh pra-spesifikasi. **[MENDUKUNG]** larangan memakai heterogenitas untuk menyelamatkan hasil nol.

6. Bisin & Federico (2021) hlm 118 (tabel) mencantumkan Bentzen (2019), "Religiosity / Earthquakes / … / Natural experiment, DD". Tidak ada diskusi inferensi di sana.

## R Rujukan

| Rujukan dicari | Ada di berkas C? | Rincian |
|---|---|---|
| Wasserstein & Lazar 2016 (ASA) | Ya | Verbeek (2017) teks hlm 45 (dua kali, termasuk cat. 15: "any effect, no matter how tiny, can produce a small p-value if the sample size or measurement precision is high enough"); daftar pustaka hlm 500 |
| Imbens 2021 JEP | Tidak | Tidak ditemukan di 30 berkas |
| Amrhein, Greenland & McShane 2019 | Tidak | — |
| Young 2019 QJE "Channeling Fisher" | Ya | Cunningham (2021) teks hlm 174, 200-201; daftar pustaka hlm 634 ("Chanelling Fisher: Randomization tests and the statistical insignificance of seemingly significant experimental results. QJE 134(2):557–598") |
| Borusyak, Hull & Jaravel | Sebagian | Cunningham (2021) mengutip versi naskah: "Borusyak, K., Hull, P., and Jaravel, X. (2019). Quasi-experimental shift-share research designs. Unpublished manuscript." (hlm 622; teks hlm 440-441), bukan versi REStud 2022 |
| Olken 2015 JEP (PAP) | Ya | Glewwe & Todd (2022) teks hlm 137, 138, 140; daftar pustaka hlm 144. Hill (2014) dan Bisin & Federico hanya mengutip Olken 2007/2009/Dell-Jones-Olken (bukan PAP) |
| Abadie 2020 AER:I "Statistical nonsignificance" | Tidak | Yang ada: Abadie, Athey, Imbens & Wooldridge (2020) Econometrica, ketidakpastian berbasis desain (Cunningham hlm 115, 174; ref hlm 620); Huntington-Klein mengutip Abadie 2021 JEL (synth) dan Abadie et al. 2017 NBER (klaster) |
| McCloskey & Ziliak | Ya (tidak langsung) | Kincaid & Ross (2009), bab du Plessis, hlm 453: Ziliak & McCloskey (2004) menemukan "no less than three-quarters of the papers published during the 1990s used statistical significance as the sole criterion for the inclusion of a variable"; ref hlm 472-473 (McCloskey & Ziliak 1996 JEL; Ziliak & McCloskey 2004 J. Socio-Economics). Tidak ada bab tersendiri oleh McCloskey/Ziliak. Hit "Ziliak" di Wooldridge (2010) adalah J. P. Ziliak (bukan orang yang sama); "McCloskey 1976" di Bisin & Federico adalah karya sejarah ekonomi |

## Ringkasan arah

- Kuat **mendukung**: aturan ditetapkan lebih dulu (Greene, Glewwe-Todd, Wooldridge 2018, Voth). RI untuk sedikit unit atau guncangan dan pemeriksaan leave-one-out (Cunningham/Young, Angrist-Pischke). Laporkan dengan dan tanpa pengamatan berpengaruh (Wooldridge 2018). Hasil tak signifikan tidak disebut "tidak ada efek" (Angrist-Pischke 2015, Wooldridge, Verbeek, DeGroot, Larsen-Marx).
- **Menentang** atau **memperumit**: (a) signifikansi bukan sumber kausalitas, dan uji statistik "provide very little guidance" untuk tafsiran kausal (Verbeek; Angrist-Pischke; Wooldridge 2010); (b) tanda dari estimasi yang tak signifikan tidak informatif (Wooldridge 2018 pedoman 3), jadi syarat "tanda sama" hanya berarti bila sub-estimasinya presisi; (c) pengaruh besar satu peristiwa bisa sah dan informatif (Wooldridge 2018 hlm 340; Huntington-Klein hlm 240), dan vonis dari satu uji kerapuhan bisa menjadi "reverse p-hacking" (Voth); (d) alpha tetap dengan daya rendah mengabaikan galat tipe II (DeGroot), dan MDE 11,5 membuat aturan ini hampir pasti gagal karena daya; (e) membuang 2021 mengubah estimand (Huntington-Klein hlm 478, analogi).
- Tidak ada buku teks yang membahas guncangan bersamaan berupa pandemi, atau membuang satu periode sebagai syarat klaim kausal.
