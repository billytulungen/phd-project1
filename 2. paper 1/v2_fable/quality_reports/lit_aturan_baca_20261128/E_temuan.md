# Temuan penyisiran literatur: kode E (02 Konflik dan kekerasan, 06 Bantuan/rekonstruksi/relokasi, 07 Infrastruktur)

Saya menyaring 120 berkas, dan 46 di antaranya relevan. Rinciannya ada di `E_ledger.tsv`.

Cara membaca:
- Halaman yang dicantumkan adalah halaman PDF, dihitung sebagai jumlah `\f` + 1 pada teks pdftotext.
- Kutipan diambil verbatim. Ada dua penyesuaian. Ligatur OCR yang rusak (misalnya "2" untuk "fi" dan "1" untuk "fl" pada Bazzi & Blattman) dinormalkan dan ditandai [lig]. Teks JSTOR dua kolom yang tercampur ditandai [2-kol].
- Label penilaian merujuk pada aturan baca Paper 1: "klaim kausal hanya bila p RI < 0,05 DAN tandanya sama tanpa 2021 dan tanpa Palu". Labelnya MENDUKUNG, MENENTANG, atau MEMPERUMIT.

Satu berkas tidak bisa disaring isinya. Fearon & Laitin (2003) adalah pindaian JSTOR, dan hanya sampulnya yang terekstrak (9,6 KB untuk 23 halaman). Isinya BELUM TERVERIFIKASI.

---

## Q1. Kausal vs signifikansi

**1. Bazzi & Blattman (2014), AEJ: Macro.** Berkas `02 Konflik dan kekerasan__Bazzi dan Blattman (2014) ...`, hlm 18.
> "A robust result is generally one that has p < 0.05 for the main specification and is robust to small changes in specification and measurement, especially theoretically arbitrary ones. [...] Our preferred specification is not significant, however, and this figure demonstrates that small changes do not alter this fact." [lig]

- Tafsiran: definisi "hasil kokoh" di makalah pesaing paling sistematis ini berisi dua syarat bersamaan, yaitu p < 0,05 pada spesifikasi utama dan ketahanan terhadap perubahan kecil. Strukturnya hampir sama dengan aturan baca Paper 1.
- Catatan: makalah ini bicara "robust", bukan "kausal". Desain kausalnya sudah dianggap ada (guncangan harga ekspor). **MENDUKUNG.**

**2. Silverio-Murillo et al. (2024), World Development** (gempa Meksiko 2017). Berkas `...Silverio-Murillo et al. (2024) Do earthquakes increase or decrease crime`.
- hlm 4:
  > "If some of the coefficients are statistically significant, it suggests that the 'parallel trends' assumption is not satisfied and a causal relationship cannot be established."
- hlm 6:
  > "the event study results suggest that only assault and vandalism satisfy the parallel trends assumption. This implies that only in the cases of assault and vandalism, we can infer a causal effect of earthquakes on crime."
- Tafsiran: klaim kausal digerbangi oleh uji asumsi. Gerbangnya adalah pra-tren yang tidak signifikan, bukan signifikansi efek. Dari lima luaran, hanya dua yang diklaim kausal.
- **MEMPERUMIT.** Ini contoh gerbang biner. Tetapi gerbangnya memakai "pra-tren tidak signifikan = asumsi terpenuhi", yang ditolak `publication-bar.md` (pretest tanpa daya).

**3. De Juan et al. (2020), World Development** (gempa Nepal 2015). Berkas `...De Juan et al. (2020) Natural disasters, aid distribution, and social conflict`, hlm 2.
> "Since the spatial exposure to an earthquake hazard is determined exogenously, we can estimate credible causal effects."

- Tafsiran: klaim kausal diturunkan dari argumen penugasan ("eksogen"), bukan dari uji. Ini persis argumen "gempa adalah peristiwa alam" yang ditolak CLAUDE.md Paper 1 §4.
- **MENENTANG** sebagai praktik. Paper 1 sebaiknya tidak meniru pola ini.

**4. Couttenier et al. (2019), AER.** Berkas `...Couttenier et al. (2019) The Violent Legacy of Conflict`.
- hlm 4:
  > "our exercise relative to policy evaluation cannot go much beyond correlations. Thus, while our findings are consistent with the local environment having a causal impact, the data do not allow us to rule out all potential confounders."
- Pola yang sama muncul di hlm 31.
- Tafsiran: dalam satu makalah AER, label "kausal" atau "korelasional" ditentukan oleh desain tiap bagian, bukan oleh p-value. Bagian yang signifikan tetapi desainnya lemah diberi label korelasi.
- **MEMPERUMIT.** Ini mendukung bahwa desain adalah syarat perlu. Makalah ini tidak bicara soal signifikansi sebagai syarat.

**5. Kikuta (2019), JCR** (tsunami Sri Lanka). Berkas `...Kikuta (2019) Postdisaster Reconstruction...`, hlm 13.
> "The coefficient has a p value close to the conventional threshold (p = .075), suggesting a potential but inconclusive increase in violent events. [...] Despite the substantial effect size, the standard error is relatively large, implying weak identification of the causal effect. The estimate can be unbiased, but it is substantively underidentified" [lig: "p ¼ .075" di teks]

- Tafsiran: estimasi dengan p = 0,075 diberi label "inconclusive". Galat baku yang besar disebut "weak identification", sehingga presisi dan identifikasi dicampur.
- **MENDUKUNG** sikap "tidak klaim bila tak presisi". Pencampuran presisi dengan identifikasi perlu dihindari.

**6. Burke, Hsiang & Miguel (2015), Annual Review.** Berkas `...Burke et al. (2015) Climate and Conflict`, hlm 36.
> "The lack of a single, simple causal pathway linking climate and conflict does not imply that there is a lack of evidence that a causal relationship exists"

- Tafsiran: klaim kausal ditopang akumulasi bukti lintas studi (meta-analisis), bukan satu uji.
- **MEMPERUMIT.** Untuk satu desain dengan sedikit guncangan, bukti kumulatif lintas konteks tidak tersedia dari dalam paper sendiri.

---

## Q2. Hasil tak presisi atau nol

**7. Bazzi & Blattman (2014).**
- hlm 3:
  > "Our evidence, however, seems to rule out large systematic effects."
- Abstrak, hlm 1:
  > "Price shocks have no effect on new conflict, even large shocks in high-risk nations."
- Tafsiran: di badan teks null dibaca dengan benar, yaitu menyingkirkan efek besar. Di abstrak dipakai bahasa "no effect".
- **MEMPERUMIT.** Bahkan makalah teladan tidak konsisten, jadi Paper 1 perlu disiplin bahasa di abstrak.

**8. Bazzi & Gudgeon (2020/WP), Indonesia pemekaran.** Berkas `...Bazzi dan Gudgeon (2020) The political boundaries of ethnic divisions`, hlm 14.
> "splitting causes no change in the average incidence of conflict. Column 1 shows a null effect at the original district level. The point estimate and standard error are very small relative to the pre-split mean of around 57 percent"

- Tafsiran: klaim "no change" dibenarkan dengan presisi relatif terhadap rata-rata dasar, jadi null-nya presisi.
- **MENDUKUNG** praktik "null hanya informatif untuk rentang yang disingkirkan". Bedanya, null di Paper 1 tidak presisi: MDE 11,5 lawan rata-rata 4,23. Jadi bahasa "no change" tidak boleh dipakai.

**9. Mitre-Becerril & MacDonald (2024), JUE.** Berkas `...Mitre-Becerril dan MacDonald (2024)...`, hlm 2.
> "One alternative explanation for the null crime effects is that the research design was statistically under-powered to detect meaningful changes. We argue that does not seem to be the case. First, we can rule out smaller crime changes than the ones reported in other cities [...] Still, we cannot unequivocally rule out that having experienced a larger effect [...] may produce different crime effects."

- Tafsiran: null dibela dengan argumen daya dan perbandingan terhadap efek yang dilaporkan literatur.
- **MENDUKUNG.** Ini model pelaporan null untuk Paper 1. Bandingkan CI Paper 1 dengan magnitudo pesaing (misalnya De Juan, Amarasinghe).

**10. Voors et al. (2012), AER.** Berkas `...Voors et al. (2012) Violent Conflict and Behavior`, hlm 9–10.
> "Hence we potentially face the risk of incorrectly failing to reject the null of nontargeted violence. We tested the probability of a type II error [...] equal to 0.38 (or the power is 0.62). [...] the probability of a type II error is now less than 0.14 (power is 0.86), which is below the 0.20 (above 0.80) threshold"

- Tafsiran: null hanya "diterima" setelah daya ≥ 0,80 ditunjukkan.
- **MENDUKUNG.** Dengan logika ini, Paper 1 (MDE80 = 11,5 jauh di atas efek yang masuk akal) tidak bisa menerima null sebagai "tidak ada efek".

**11. Deryugina (2017), AEJ: Policy.** Berkas `...Deryugina (2017) The Fiscal Cost of Hurricanes`, hlm 3.
> "given the confidence intervals of the earnings estimates, I cannot rule out that victims experience a net loss of several hundred dollars per capita."

- Tafsiran: null tentang pendapatan dibaca lewat ujung CI.
- **MENDUKUNG.**

**12. Zhao (2026), JCR** (bencana dan perang saudara Filipina). Berkas `...Zhao (2026) The Impact of Natural Disasters on the Ongoing Civil War`.
- hlm 20:
  > "Consistent with Hypotheses 1.2 and 2.2, the results show no statistically significant effect of natural disasters on battle-related violence in either homogeneous or enclave settings."
- hlm 19:
  > "Although the estimated coefficients for the enclave and mixed settings are not statistically significantly different, this increase [...] is substantively larger [...] This supports Hypothesis 3.1"
- Tafsiran: hasil tak signifikan dipakai sebagai dukungan untuk hipotesis nol. Selisih yang tak signifikan juga dipakai sebagai dukungan hipotesis.
- **MENENTANG** sebagai praktik. Ini contoh yang dihindari `publication-bar.md`.

**13. García Hombrados (2020), JEBO** (gempa Chile 2010). Berkas `...García Hombrados (2020)...`, hlm 19.
> "show null effects of the earthquake on the percentage of urban population ruling out this mechanism."

- Tafsiran: null tanpa analisis daya dipakai untuk "menyingkirkan" mekanisme.
- **MENENTANG** sebagai praktik ("absence of evidence").

**14. Bergholt & Lujala (2012), JPR.** Berkas `...Bergholt dan Lujala (2012)...`.
- hlm 3, [2-kol], fragmen:
  > "related natural disasters do not have any direct effect"
- hlm 15, [2-kol], disusun ulang dari baris tercampur:
  > "our insignificant 2SLS estimates might be an indication that the linkage between economic conditions and conflict risk is far more complex or heterogeneous"
- Tafsiran: bahasa "no direct effect" diturunkan dari null. Null juga ditafsirkan sebagai heterogenitas.
- **MENENTANG** sebagai praktik.
- Kalimat utuhnya BELUM TERVERIFIKASI karena teks dua kolom tercampur. Periksa PDF.

**15. Döring & Mustasilta (2024), JPR.** Berkas `...Döring dan Mustasilta (2024)...`, hlm 11.
> "not statistically significant in any of our models. This means we cannot find evidence for drought to increase the probability of communal violence locally. In fact, the estimate for the average direct is negative which would suggest drought decreases the likelihood"

- Tafsiran: kalimat pertama berhati-hati. Kalimat kedua langsung menafsirkan tanda estimasi yang tak signifikan.
- **MEMPERUMIT.** Ini contoh godaan yang sama dengan membaca tanda −2,79 di Paper 1.

**16. Lu & Yamazaki (2023)** (perikanan dan konflik, Indonesia). Berkas `...Lu dan Yamazaki (2023)...`, hlm 8.
> "when the search radius exceeds 100 nmi, the spillover effect of fisheries cannot be confirmed, as the estimated coefficient remains relatively constant at around 1.5 while the standard error (and hence the confidence interval) increases moderately."

- Tafsiran: koefisien stabil tetapi CI melebar, dan penulis menyatakan "tidak terkonfirmasi", bukan "tidak ada".
- **MENDUKUNG** bahasa yang hati-hati.

**17. Zhang & Dorussen (2025), JCR.** hlm 14:
> "The impact of aid on OSV is indeterminate but there is no evidence that aid increases violence."

- Tafsiran: kata "indeterminate" dipakai untuk null.
- **MENDUKUNG.** Ini contoh frasa alternatif.

---

## Q3. Sedikit guncangan, dominasi satu peristiwa, RI, dan leave-one-out

**18. Bazzi & Gudgeon (2020/WP), Lampiran D.6.** hlm 61–62.
> "Overall, the main finding of significant effects of ∆P remains fairly robust with the exception of the wild cluster bootstrap and the 'effective degrees of freedom' adjustment. [...] MacKinnon and Webb (2019) suggest that randomization inference may work better than the widely-used wild cluster bootstrap [...] We do not take a strong stand on which is the correct approach among the five considered in Table D.9 but believe that the weight of the evidence is in favor of statistically meaningful effects."

- Tabel D.9 (hlm 62), kolom 1 (original district): koefisien 0,036. p WCB = [0,117] dan p RI = [0,090].
- Tafsiran: makalah Indonesia ini, oleh penulis terkemuka, mempertahankan klaim kausal walaupun p RI > 0,05 dan p WCB > 0,10 pada spesifikasi utama. Dasarnya adalah "bobot bukti" lintas lima metode inferensi.
- **MENENTANG** aturan "p RI < 0,05 wajib". Praktik di lapangan lebih longgar.
- Catatan: di sana RI hanya salah satu dari lima metode. Di Paper 1, RI adalah inferensi utama yang ditetapkan lebih dulu, jadi kasusnya tidak setara.

**19. Zhao (2026).** hlm 23.
> "I conduct a randomization inference [...] I randomly reshuffle the values of Di,t across the study period. For example, Di,t in December 2011 may be replaced by its value from December 2012. I repeat this process 1000 times [...] The estimated interaction effect between natural disasters and the mixed setting exceeds 95% of the placebo estimates (p < 0.05)"

- Tafsiran: ini pesaing bencana-konflik yang memakai RI dengan mengacak waktu bencana, analog dengan permutasi waktu di Paper 1. RI dipakai sebagai konfirmasi di samping SE konvensional, bukan sebagai inferensi utama.
- **MEMPERUMIT.** Ini memberi preseden metode. Ambangnya p < 0,05, tetapi efek interaksi enclave hanya p < 0,1 dan tetap dilaporkan.

**20. Xu & Wang (2019)** (gempa Kobe, satu peristiwa). Berkas `...Xu dan Wang (2019) Urban redevelopment...`, hlm 17.
> "the probability of estimating a larger (negative) effect under a random permutation of the treatment is 1/73, or <5%. In a confidence interval setting, we would conclude that the estimated effects for Fukushima and Kita are both significant at a 5% confidence level."

- Tafsiran: untuk satu peristiwa, inferensi memakai permutasi peringkat dengan ambang 5%.
- **MENDUKUNG** RI sebagai inferensi utama untuk sedikit guncangan.

**21. García Hombrados (2020).** hlm 10.
> "Because exposure to the earthquake was defined at the municipality level and the number of municipalities in treatment and control areas is limited (35 in the base specification), I follow Cameron, Gelbach and Miller (2008) and cluster standard errors at the municipality level using the wild bootstrapped procedure"

- **MENDUKUNG** inferensi sedikit-klaster sebagai standar.

**22. Shayo & Zussman (2017), AEJ: Applied.** hlm 17.
> "As the number of geographical units is small, this may yield downward-biased standard errors. To address this, we also use the wild cluster bootstrap method"

- Hal yang sama dilakukan Ahsan et al. (2022), hlm 29:
  > "To account for the small number of clusters, we use the Cameron et al. (2008) wild-cluster bootstrap procedure"
- **MENDUKUNG.**

**23. Bazzi & Blattman (2014).** hlm 25.
> "The data are not independently distributed, and so we should view the standard errors with caution (even if we want to cluster on the dependent variable, there are too few clusters to give meaningful analysis). But the sign and magnitude of coefficients are informative."

- Tafsiran: bila inferensi tidak bisa dipercaya karena klaster terlalu sedikit, penulis beralih membaca tanda dan magnitudo.
- **MEMPERUMIT.** Ini dipakai untuk meta-regresi p-value, bukan untuk efek utama.

**24. Besley & Mueller (2012), AER.** hlm 19.
> "We can also check whether the results are driven by the most violent region in the data, namely Belfast. There is a risk that this observation is the most influential for our findings. To test for this, column 6 in Table 4 reports the results excluding Belfast. The coefficient is only slightly smaller and is still strongly significant."

- Tafsiran: unit paling berpengaruh dibuang sebagai uji ketahanan. Yang dilaporkan adalah tanda dan signifikansi tetap. Ini analog dengan Palu.
- **MENDUKUNG** syarat "tanda sama tanpa unit dominan".
- Catatan: kasus yang tandanya berbalik tidak ada di korpus ini.

**25. Becker & Pascali (2019), AER.** hlm 36.
> "Online Appendix Table A.30 excludes the five most prominent pogroms waves one by one."

- hlm 21: makalah yang sama membuang 18 wilayah satu per satu.
- **MENDUKUNG.** Membuang peristiwa terbesar satu per satu adalah uji standar.

**26. Uji buang-satu lain.**
- Fetzer (2020, JEEA), hlm 19:
  > "results are further robust to dropping each state in turn, alleviating concerns that the results may be driven by any one specific state."
- Gehring et al. (2023), hlm 32:
  > "leaving out each year and province one at a time"
- Mitre-Becerril (2024), hlm 13:
  > "the leave-one-out effects are very similar to our preferred estimate"
- Berman & Couttenier (2015, REStat), hlm 13:
  > "dropping each country separately from the estimations (results available on request)"
- Zhang & Dorussen (2025), hlm 23:
  > "largely robust for excluding individual countries"
- Tafsiran: semua makalah ini melaporkan leave-one-out yang LOLOS. **Tidak satu pun** dari 120 berkas melaporkan leave-one-out yang membalik tanda beserta cara membacanya. Grep "sign flip/reverse/change" dan "one at a time/in turn" sudah dijalankan pada seluruh 120 berkas.
- **MEMPERUMIT.** Tidak ada preseden langsung. Kemungkinan ada bias publikasi terhadap uji LOO yang gagal (bandingkan Burke et al. tentang file drawer, butir 31).

**27. Pembacaan perubahan tanda yang tak signifikan.**
- Bazzi & Blattman (2014), hlm 31:
  > "Lagged shocks have no systematic relationship with current battle deaths—the magnitude and even sign change easily, and none are significant."
- Mitre-Becerril (2024), hlm 14:
  > "One may argue that as motor vehicle theft (Panel H) presents a sign change for a few estimates (4.1 percent of them), it provides suggestive evidence of a crime increase. We find this argument unlikely as only 14.6 (0.6) percent of the coefficients are significant"
- Tafsiran: tanda yang berubah-ubah ditambah ketiadaan signifikansi dibaca sebagai "tidak ada hubungan sistematis".
- **MENDUKUNG.** Logika ini sejalan dengan aturan Paper 1 bahwa tanda yang tidak stabil berarti tidak ada klaim.

**28. Kikuta (2019).** hlm 17.
> "both of the coefficients become statistically indistinguishable from zero. This result may be due to the reduced efficiency in the estimators or to the presence of unknown confounders. [...] If the regional fixed effects and demographic covariates reduce the efficiency of the estimates without causing biases, the increased sample size should address the problem. In contrast, if the fixed effects and covariates would represent confounding variables, they should alter the estimates and p values regardless of the sample sizes."

- Tafsiran: Kikuta membedakan dua hal. Hilangnya signifikansi karena efisiensi berarti titik estimasi stabil. Perubahan karena bias berarti titik estimasinya bergeser.
- **MEMPERUMIT/MENDUKUNG.** Kasus Paper 1 (−2,79 menjadi +1,80 atau +1,08) adalah pergeseran titik, bukan sekadar presisi. Menurut logika Kikuta, ini lebih mengkhawatirkan daripada SE yang melebar.

**29. Amarasinghe et al. (2026), EER** (pesaing global bencana-konflik).
- hlm 25:
  > "when we add country×year fixed effects in Column (2), the statistical significance disappears. [...] These results suggest that the pattern of negative effect of natural disasters on conflict does exist in the contemporary time period, but the inclusion of a relatively conservative set of country×year fixed effects results in a p-value below the standard threshold of statistical significance." [lig: "e↵ects", "⇥" di teks]
  
  Kata "below" ada di teks asli. Yang dimaksud jelas "above". Simbol ⇥ di teks dibaca ×.
- Tabel 2, hlm 8: efek langsung kontemporer −0,0026 (0,0022). Namun teks di halaman yang sama menulis "disasters reduce conflict in the district they strike".
- Tafsiran: pesaing terdekat mempertahankan klaim arah walaupun efek kontemporernya tak signifikan di spesifikasi terketat.
- **MENENTANG** aturan ketat Paper 1 dari sisi praktik pesaing. Ini juga contoh yang bisa dikritik referee.

**30. Becerra, Cavallo & Noy (2014)** (event study bantuan pasca-bencana besar). hlm 15, catatan 11.
> "It is possible that another event that had an impact on aid flows happened concurrently. However, since the specific timing of large natural disasters is largely unpredictable it seems reasonable to assume that our event study approach overcomes this problem in a large enough sample."

- Tafsiran: pembelaan "waktu bencana acak" terhadap guncangan bersamaan hanya berlaku bila sampel peristiwanya besar (di sana 98 peristiwa).
- **MENDUKUNG** keharusan uji tanpa 2021 di Paper 1. Dengan sekitar 10,7 rangkaian efektif, argumen "rata-rata hilang" tidak berlaku.

---

## Q4. Guncangan bersamaan, termasuk COVID

**31. Nunn & Qian (2014), AER.** hlm 9, catatan 12.
> "We use data from 1975–2006 because 1973 and 1974 are outliers when low US wheat production coincided with the initial OPEC oil shock (October 1973–March 1974) that drastically increased oil and commodity prices."

- Tafsiran: periode yang bertepatan dengan guncangan besar dibuang **dari sampel utama**, sebagai keputusan desain, bukan sebagai uji ketahanan. Hasil dengan semua tahun dilaporkan di catatan.
- **MEMPERUMIT.** Ada preseden untuk membuang periode guncangan bersamaan sejak awal, bukan menjadikannya syarat klaim. Pilihan ini perlu diputuskan sebelum melihat hasil.

**32. Becerra et al. (2014).** hlm 5.
> "We further exclude 17 additional observations either because they coincided with another major event in the country that also could have affected foreign aid (e.g. Afghanistan in 2002)"

- **MEMPERUMIT** dengan alasan yang sama: pembuangan ex ante sebagai definisi sampel.

**33. García Hombrados (2020).** hlm 12.
> "the effect of the earthquake on home burglary is also robust to the exclusion of households living in municipalities that were affected by the tsunami, suggesting that the impact of the earthquake is not confounded by the effects of the tsunami"

- Tafsiran: guncangan bersamaan (tsunami) diuji dengan membuang sub-sampel yang terkena.
- **MENDUKUNG** uji "tanpa 2021". Di sana uji itu lolos, jadi tidak ada preseden untuk kasus yang gagal.

**34. Fetzer (2020).** hlm 25.
> "Another concern is that the timing of the introduction of NREGA coincides with a commodity price boom."

- Ditangani dengan interaksi kontrol sektor tambang, bukan dengan membuang periode.
- **MEMPERUMIT.** Ini alternatif: mengendalikan kanal guncangan bersamaan, bukan membuang gelombangnya.

**35. Sandi (2026), JDE.** hlm 7.
> "these robustness checks strongly suggest that the observed reduction in conflict is driven by the mining ban itself, rather than by other concurrent shocks"

- **MENDUKUNG** sebagai norma. Ancaman guncangan bersamaan dibahas eksplisit.

**36. Imami et al. (2023)** (gempa Albania 2019 dan COVID). hlm 3.
> "The two disasters are analysed in conjunction given the overlapping timelines of the crises that they provoked."

- Tafsiran: satu-satunya berkas yang memuat gempa dan COVID dalam jendela yang sama. Keduanya tidak dipisahkan, melainkan dianalisis bersama.
- **MEMPERUMIT.** Bukan model untuk Paper 1.

Tidak ada berkas konflik di korpus E yang menangani COVID sebagai guncangan bersamaan pada panel konflik. Silverio-Murillo (2024, hlm 3) hanya menyebut literatur kejahatan semasa COVID, dan sampelnya 2017–2018.

---

## Q5. PAP, aturan baca, dan pengujian berganda

**37. Bazzi & Blattman (2014).** hlm 35.
> "It is unrealistic to expect the profession to ex ante specify nonexperimental tests and models, let alone preregister hypotheses and methods. Nevertheless, there are a few steps that can be taken that minimize the risk of research and publication bias, such as a systematic look at alternative dependent variables, rigorous robustness checks, splitting datasets into training and testing samples"

- Pada halaman yang sama mereka mengutip Ioannidis (2005) tentang fleksibilitas desain.
- **MEMPERUMIT.** Pada 2014 PAP untuk studi non-eksperimen dianggap tidak realistis, sehingga PAP v1 Paper 1 lebih ketat daripada norma lapangan. Penulis yang sama mendorong robustness sistematis sebagai pengganti.

**38. Burke et al. (2015).** hlm 23.
> "authors may conduct multiple statistical tests in their analysis, for example, varying climate variables, conflict variables, or subsamples, and report only their strongest findings. These findings may not be representative of the data; furthermore, they may exhibit spurious correlations because statistical uncertainty is generally not corrected for the multiple testing."

- hlm 5:
  > "It is possible that authors selectively focus on their strongest results in terms of coefficient magnitude or statistical significance, introducing bias."
- **MENDUKUNG** aturan baca ex ante dan larangan pencarian spesifikasi.

**39. Burke et al. (2015).** hlm 22–23.
> "we think this issue is generally less likely to be problematic in the climate-conflict literature because many papers have been published reporting associations that are not statistically significant [...] these analyses are often framed as interesting precisely because they present an alternative finding on a controversial topic"

- Tafsiran: di literatur iklim-konflik, hasil null bisa terbit bila dibingkai sebagai temuan alternatif dalam perdebatan.
- **MENDUKUNG** kelayakan publikasi Paper 1 dengan hasil nol.

**40. Ray & Esteban (2017), Annual Review.** hlm 19.
> "85 different variables have been used in the literature (Hegre & Sambanis 2006). Trying them out in various hopeful combinations smacks uncomfortably of data mining."

- **MENDUKUNG** pembatasan spesifikasi ex ante.

**41. Koreksi pengujian berganda.**
- Weisel & Zultan (2016), hlm 7:
  > "From all 28 possible pairwise comparisons, none are significant when applying a Bonferroni correction."
- Mitre-Becerril (2024), hlm 13:
  > "Only two coefficients out of the 32 are significant, which is not surprising considering a five percent false discovery rate."
- **MENDUKUNG.** Hasil plasebo yang signifikan sesekali dibaca sebagai temuan palsu yang diharapkan.

---

## Q6. Praktik makalah bencana-konflik: arah, bahasa kausal, dan peristiwa dominan

**Arah temuan berlawanan di korpus E.**

| Makalah | Arah | Pembingkaian |
|---|---|---|
| Brancati (2007, JCR), hlm 22 | Gempa **menaikkan** konflik | "the analyses in this study reveal that natural disasters, at least in the case of earthquakes, do not reduce conflict and actually seem to intensify it" |
| De Juan et al. (2020), hlm 1 | Gempa Nepal **menurunkan** konflik sosial | "This pacifying effect is mediated by government aid distribution: as more aid is distributed, the conflict-mitigating effects of the earthquake are weakened." Kedua arah dibingkai sebagai efek langsung yang meredam versus efek bantuan yang memicu. |
| Amarasinghe et al. (2026), hlm 1 | Menurunkan di lokasi, menaikkan di tetangga, total naik | "natural disasters decrease conflict incidence in the affected locality, increase conflict incidence in neighbouring localities, and lead to an overall net increase" |
| Bai (2023), hlm 13 dan 18 | Guncangan minor menaikkan (legitimasi), mayor menurunkan (bantuan) | Dua arah dipisahkan oleh intensitas dan bantuan. Efek mayor tanpa bantuan (p = 0,17) ditafsirkan dari magnitudo: "the magnitude is quite large (1.443, column (5)) compared with the effect of minor shaking (0.291, column (5))" |
| Klitzsch (2014), hlm 1 | Satu tsunami, dua hasil (Aceh damai, Sri Lanka gagal) | "It is, however, unclear why disasters sometimes contribute to conflict escalation and sometimes to mitigating conflict." Dibingkai kondisional pada dukungan internasional. |
| Silverio-Murillo et al. (2024), hlm 3 | Tinjauan: kejahatan naik atau turun | "The empirical evidence is mixed regarding the effects of disasters on personal crimes [...] and property crimes" |
| García Hombrados (2020) vs Kalsi et al. (2025) | Gempa Chile menurunkan pencurian; banjir Kenya menaikkan kejahatan | Dibingkai lewat modal sosial vs biaya-manfaat dan stres |
| Xu et al. (2016), hlm 5 | Tinjauan sistematis | "Most studies suggested that natural disasters exacerbated pre-existing conflicts, but some studies also found that disasters could reduce or mitigate existing conflicts." |
| Bergholt & Lujala (2012) | Tidak ada efek langsung pada onset | "no direct effect" (lihat butir 14) |

Tafsiran: literatur bencana-konflik sangat terbelah arahnya. Hampir semua makalah merekonsiliasi perbedaan dengan **heterogenitas atau kondisionalitas** (intensitas, bantuan, institusi, tetangga), bukan dengan ketidakpastian statistik. Tidak ada yang mengatakan "estimasi kami tidak cukup presisi untuk menentukan arah".

Penilaian: **MEMPERUMIT.**
- Hasil Paper 1 yang tandanya bergantung pada Palu dan 2021 sejalan dengan literatur yang terbelah.
- Ada godaan menjelaskannya dengan heterogenitas ex post. CLAUDE.md §7.5 melarang hal ini.
- Ada kontribusi yang bisa dibela: Paper 1 bisa menunjukkan bahwa ketidakpastian, bukan heterogenitas, menjelaskan sebagian perbedaan tanda, karena dengan sedikit guncangan efektif satu peristiwa dapat membalik tanda. Ini **unverified** sebagai klaim literatur; belum ada makalah di korpus yang menyatakannya.

**Dominasi satu peristiwa di makalah gempa tunggal.**
- De Juan (Nepal 2015), Silverio-Murillo (Meksiko 2017), García Hombrados (Chile 2010), Kikuta (tsunami 2004), Andrabi & Das (Pakistan 2005), dan Xu & Wang (Kobe 1995) masing-masing memakai SATU peristiwa.
- Inferensinya di tingkat unit (munisipalitas, VDC, desa), kecuali Xu & Wang (permutasi SC) dan García Hombrados (WCB dengan 35 klaster).
- Tidak ada yang membahas bahwa jumlah guncangan efektifnya satu.
- De Juan (hlm 29) mengakui sebagian:
  > "While the discontinuity itself is not statistically significant at the 95 percent level—supposedly because of the low number of observation per time-period (only 14 earthquake-affected districts)—the temporal pattern is in line with"
- Kikuta (hlm 10) membela studi satu kasus:
  > "the purpose of this article is not to establish a general law [...] The analysis of a single case serves this purpose."
- Hlm 18 di makalah yang sama:
  > "We need to be cautious about generalizing the case of Sri Lanka."
- Tafsiran: standar lapangan untuk studi satu gempa jauh lebih longgar daripada aturan Paper 1. Mereka tidak memakai inferensi di tingkat penugasan.
- **MEMPERUMIT.** Aturan Paper 1 lebih ketat daripada praktik pesaing. Itu bisa dibela sebagai keunggulan desain, tetapi berarti Paper 1 menahan klaim yang di makalah lain akan dibuat.

**Bahasa kausal dan signifikansi.**
- Pola dominan adalah "statistically significant" sama dengan "temuan".
- Pola lainnya: "not statistically significant" sama dengan "no effect" atau "consistent with H0" (Zhao, Bergholt, García Hombrados). Contoh tandingannya adalah Mitre-Becerril, Voors, Deryugina, dan Lu & Yamazaki, yang memakai daya atau CI.
- Pembacaan tanda koefisien yang tak signifikan juga lazim:
  - Andrabi & Das, hlm 19: "although most village and household coefficients are not statistically significant, many of them have the same negative sign", lalu diikuti uji gabungan.
  - Berman et al. (2013), hlm 4: "two of the three interaction coefficients are negative".
  - Döring & Mustasilta, hlm 11.
- **MEMPERUMIT.** Praktik lapangan longgar. Aturan Paper 1 lebih dekat ke Bazzi & Blattman (butir 1).

---

## R. Rujukan yang dicari

Saya menjalankan grep pada seluruh 120 berkas untuk Wasserstein, Imbens 2021 atau "reporting of uncertainty", Amrhein, Young 2019 atau "Channeling Fisher", Borusyak, Olken 2015 atau "Promises and Perils", Abadie, McCloskey/Ziliak, dan Greenland.

- **Tidak ada satu berkas pun** yang mengutip Wasserstein & Lazar (2016), Imbens (2021), Amrhein, Greenland & McShane (2019), Young (2019), Borusyak, Hull & Jaravel (2022), Olken (2015), Abadie (2020), atau McCloskey & Ziliak.

Rujukan yang berdekatan:

| Berkas | Rujukan | Lokasi |
|---|---|---|
| Amarasinghe et al. (2026) | Borusyak, Jaravel & Spiess (2024, REStud), estimator imputasi, bukan shift-share BHJ | hlm 8, 14 |
| Mei et al. (2025) | Borusyak, Jaravel & Spiess (2024) | hlm 6, 11 |
| Bazzi & Gudgeon (2020) | Young (2016), "Improved, nearly exact, statistical inference ... effective degrees of freedom corrections", dan MacKinnon & Webb (2019), "Wild bootstrap randomization inference for few treated clusters" | hlm 75 |
| Zhang & Dorussen (2025) | Abadie, Athey, Imbens & Wooldridge (2017), "When Should You Adjust Standard Errors for Clustering?" | hlm 25 |
| Besley & Mueller (2012), Lu & Yamazaki (2023) | Abadie & Gardeazabal (2003) | – |
| Ray & Esteban (2017) | Abadie & Gardeazabal (2010) | – |
| Xu & Wang (2019) | Abadie, Diamond & Hainmueller (2010) | – |
| Couttenier et al. (2019) | Abadie & Cattaneo (2018) | – |
| Crost et al. (2014) | Casey, Glennerster & Miguel (2012, QJE), "Reshaping Institutions: Evidence on Aid Impacts Using a Preanalysis Plan" | hlm 23 |
| Bazzi & Blattman (2014) | Ioannidis (2005), Rosenthal (1979), Hegre & Sambanis (2006) | hlm 35 |
| Burke et al. (2015) | Card & Krueger (1995), Brodeur et al. (2013), Gerber & Malhotra (2008a,b), Franco, Malhotra & Simonovits (2014), Rosenthal (1979) | hlm 22–24, 38–40 |
| Sexton (2020) | Imbens & Kolesár (2012, small-sample SE) | – |

Kesimpulan R: korpus konflik, bantuan, dan infrastruktur ini tidak memuat literatur reformasi p-value (ASA, Imbens 2021, Amrhein, Abadie 2020) maupun literatur rekentering paparan (BHJ 2022).
