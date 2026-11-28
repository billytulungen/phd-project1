# Temuan A: folder "03 Metodologi ekonometrika" (80 berkas)

Aturan baca yang diuji: "Klaim kausal hanya bila RF utama punya p RI < 0,05 DAN tandanya sama tanpa 2021 dan tanpa Palu."

Konvensi:
- Halaman = halaman PDF (jumlah `\f` sebelum posisi + 1). Untuk berkas JSTOR (Bertrand 2004, Conley 2012), halaman PDF = halaman cetak + 1 karena ada halaman sampul.
- Kutipan disalin dari teks pdftotext. Pada Goldsmith-Pinkham et al. ligatur "fi" rusak menjadi "4" di teks; dalam kutipan ditulis ulang sebagai "fi" dan diberi tanda [lig].
- Tanda: **[MENDUKUNG]**, **[MENENTANG]**, **[MEMPERUMIT]** terhadap aturan baca.
- Cakupan: 80 berkas disaring. 24 relevan (Y), 56 tidak (N); rincian per berkas di `A_ledger.tsv`. Satu berkas (Wald et al. 1999) teksnya kosong (19 byte, kemungkinan PDF hasil pindai), jadi isinya BELUM TERVERIFIKASI.

---

## Q1. Syarat menafsirkan estimasi sebagai kausal: desain, signifikansi, atau keduanya

Tidak ada berkas di folder ini yang menyatakan secara eksplisit bahwa signifikansi statistik *perlu* atau *tidak perlu* untuk klaim kausal. Yang ada adalah pemisahan konseptual antara identifikasi dan inferensi, ditambah praktik melaporkan "kesimpulan kausal" sebagai penolakan hipotesis di bawah asumsi tertentu.

1. **Heckman dan Pinto (2022)**, `Umum__Heckman dan Pinto (2022) ...`, hlm 3: "The definition of a causal effect precedes (and is conceptually distinct) from its identification or estimation." Hlm 4: "This assessment blurs the logic of causality by conflating the definition of causal effects with their estimation from data." Hlm 5: "3. The third task is the estimation and testing of identified causal parameters. This task lies within the realm of statistical analysis."
   - Tafsiran: definisi dan identifikasi efek kausal adalah urusan model dan desain. Pengujian statistik adalah tugas terpisah sesudahnya, jadi signifikansi bukan bagian dari *definisi* kausalitas.
   - **[MEMPERUMIT]**: aturan Anda menggabungkan syarat desain (tanda stabil) dan syarat inferensi (p RI) dalam satu ambang "klaim kausal". Heckman–Pinto memisahkan keduanya: identifikasi menjawab "apakah β kausal", pengujian menjawab "seberapa yakin kita soal besarnya".

2. **Borusyak dan Hull (2023)**, `Metode gempa dan paparan__Borusyak dan Hull (2023) ...`, hlm 12: "this notion of shock exogeneity combines two conceptually distinct conditions. First, it imposes an exclusion restriction, reflecting an economic model of how g can affect y. Second, it requires as-good-as-random shock assignment." Hlm 3: "Recentering ensures identification from the natural experiment".
   - Tafsiran: menurut kerangka yang Anda pakai, klaim kausal bertumpu pada (a) restriksi eksklusi dan (b) penugasan guncangan yang as-good-as-random. Keduanya asumsi desain, bukan hasil uji signifikansi.
   - **[MEMPERUMIT]**: kerangka acuan Anda sendiri menempatkan kausalitas pada asumsi, bukan pada p-value.

3. **Borusyak dan Hull (2023)**, hlm 24, cat. 36 (uji keseimbangan RI): "These results are consistent with correct specification of counterfactuals (i.e. we cannot reject Assumption 2), though we note they do not provide direct support for the exogeneity of HSR construction to the unobserved determinants of employment (Assumption 1)."
   - Tafsiran: lolos uji keseimbangan atau uji proses penugasan tidak membuktikan eksogenitas terhadap galat. Jadi "uji keseimbangan, plasebo lead, dan uji proses lolos" bukan bukti identifikasi, hanya tidak menyangkalnya.
   - **[MEMPERUMIT]**: dukungan desain yang Anda punya lebih lemah daripada kesan "semua uji lolos".

4. **Rambachan dan Roth (2023)**, `Difference-in-differences__Rambachan dan Roth (2023) ...`, hlm 30: "Thus, our conclusion of a significant effect on restaurant profits depends on whether we are willing to restrict that the post-treatment violations of parallel trends can be no more than twice as large as the maximal pre-treatment violation." Hlm 29: "It is natural to report both the sensitivity of the researcher's causal conclusion to the choice of this parameter and the "breakdown" parameter value at which particular hypotheses of interest can no longer be rejected".
   - Tafsiran: dalam praktik metodologis ini, "kesimpulan kausal" dioperasionalkan sebagai menolak hipotesis nol di bawah restriksi yang dinyatakan, lalu dilaporkan seberapa jauh restriksi itu boleh dilonggarkan.
   - **[MENDUKUNG]** bagian signifikansi dalam aturan Anda (kesimpulan = penolakan nol di bawah asumsi). **[MEMPERUMIT]** karena bentuknya kontinu (titik breakdown), bukan aturan biner ya/tidak.

5. **Roth et al. (2023)**, `Difference-in-differences__Roth et al. (2023) What's trending ...`, hlm 21: "Nevertheless, permutation tests may be a useful benchmark: if one cannot reject the null of no treatment effects even if treatment had been randomly assigned, this suggests that there is not strong evidence of an effect in the data without other strong assumptions."
   - Tafsiran: kalau uji permutasi tidak menolak nol, datanya tidak memberi bukti kuat adanya efek. Dengan p RI 0,534, kalimat ini langsung berlaku.
   - **[MENDUKUNG]**: menahan klaim kausal saat p RI tidak kecil. Ini kutipan terkuat untuk syarat pertama aturan Anda.

6. **Roth dan Sant'Anna (2023), Efficient Estimation**, `Difference-in-differences__Roth dan Sant'Anna (2023) Efficient ...`, hlm 9: "Empirical researchers should therefore be explicit about the justification for identification. If parallel trends is justified on the basis of quasi-random treatment timing, then the methods developed in this paper can be used to obtain more precise estimates."
   - Tafsiran: kalau identifikasi bertumpu pada waktu perlakuan yang quasi-acak (seperti waktu gempa yang Anda permutasi), dasarnya harus dinyatakan eksplisit, dan estimator yang memanfaatkan asumsi itu bisa jauh lebih presisi.
   - **[MEMPERUMIT]**: p RI yang besar bisa sebagian berasal dari estimator yang tidak efisien, bukan hanya dari tidak adanya efek.

7. **Feigenberg et al. (tahun tidak diketahui)**, `Umum__Feigenberg et al. ...`, hlm 6: "Though this approach is more coarse than considering the magnitude, statistical significance and sign are particularly relevant for thinking about the ramifications for how research informs policy."
   - Tafsiran: perubahan tanda dan signifikansi adalah ukuran yang kasar tetapi relevan untuk menilai kerapuhan kesimpulan.
   - **[MENDUKUNG]** syarat stabilitas tanda (dengan catatan "coarse").

8. **StataCorp (2025)**, `Umum__StataCorp (2025) ...`, hlm 9: "the estimated association cannot be interpreted as causal. Below, we introduce the workflow, popular causal inference frameworks, and assumptions that allow researchers to draw causal inferences".
   - Tafsiran: manual juga menempatkan izin menafsirkan secara kausal pada asumsi.
   - **[MEMPERUMIT]** (sekunder).

---

## Q2. Melaporkan dan menafsirkan hasil yang tidak presisi atau nol

1. **Roth (2022)**, `Difference-in-differences__Roth (2022) Pretest with Caution ...`, hlm 2: "In the most extreme case, the bias from a trend detected only half the time is larger than the estimated treatment effect and a nominal 95 percent CI contains the true parameter only 24 percent of the time." Hlm 15: "Paying careful attention to the power of pretests against economically relevant alternatives (and their magnitudes) would be a substantial improvement on the current practice of focusing on statistical significance."
   - Tafsiran: uji yang tidak signifikan (di sini uji pra-tren) bisa berdaya rendah, jadi yang dilaporkan seharusnya daya ujinya terhadap besaran yang relevan, bukan sekadar lolos atau gagal.
   - **[MEMPERUMIT]**: berlaku juga untuk plasebo lead Anda. Lolosnya plasebo bermakna hanya sejauh dayanya terhadap efek seukuran estimasi.

2. **Roth et al. (2023)**, hlm 2: "First, the absence of a significant pre-trend does not necessarily imply that parallel trends holds; in fact, these tests often have low power." Hlm 17 (non-inferiority, Bilinski–Hatfield / Dette–Schumann): "rather than test the null that pre-treatment trends are zero, they test the null that the pre-treatment trend is large, and reject only if the data provides strong evidence that the pre-treatment trend is small."
   - Tafsiran: tidak adanya bukti tidak sama dengan bukti ketiadaan. Uji ekuivalensi atau non-inferioritas membalik peran hipotesis nol dan alternatif.
   - **[MEMPERUMIT]**: kalau Anda ingin menulis "efeknya kecil", alat yang tepat adalah uji ekuivalensi atau CI. p RI > 0,05 tidak cukup untuk itu.

3. **de Chaisemartin dan D'Haultfœuille (2026)**, `Difference-in-differences__de Chaisemartin dan D'Haultfoeuille (2026) ...`, hlm 40: "Placebos are jointly insignificant (F-test p-value=0.400). But the placebos are relatively large, and imprecisely estimated. ... Overall, even if the placebos do not clearly indicate a violation of the parallel-trends assumption, they may fail to detect violations of parallel trends large enough to substantially bias the DIDℓ estimates (see Roth, 2022)."
   - Tafsiran: plasebo yang "lolos" tetapi besar dan tidak presisi tidak boleh dibaca sebagai validasi.
   - **[MEMPERUMIT]** klaim "plasebo lead lolos".

4. **de Chaisemartin dan D'Haultfœuille (2020)**, `... (2020) Two-Way Fixed Effects ...`, hlm 23: "Therefore, the placebos suggest that even the already small and insignificant DIDM estimator may overestimate the union premium, due to a positive pretrend."
   - Tafsiran: estimasi yang kecil dan tidak signifikan tetap ditafsirkan beserta arah biasnya, bukan diringkas menjadi "nol".
   - **[MEMPERUMIT]**.

5. **Conley et al. (2012)**, `Variabel instrumental__Conley et al. (2012) Plausibly exogenous`, hlm 9 (PDF): "many would still consider the [$3,700, $17,000] interval evidence that ß is of an economically important size." Hlm 11 (PDF): "The intervals in figure 5 suggest that the data are essentially uninformative about the returns to schooling under priors consistent with the evidence in Bound et al. (1995)."
   - Tafsiran: interval dilaporkan dan dinilai dari besaran ekonominya, termasuk menyebut data "essentially uninformative" bila intervalnya terlalu lebar.
   - **[MENDUKUNG]** penulisan hasil nol sebagai "tidak informatif". Dengan MDE 11,5 terhadap rata-rata 4,23, RF Anda masuk kategori ini.

6. **Bertrand et al. (2004)**, `Difference-in-differences__Bertrand et al. (2004) ...`, hlm 19 (PDF): "The power of this test also declines quite fast. With twenty states, the null of no effect is rejected in only 19 percent of the cases when there is a 2 percent effect."
   - Tafsiran: inferensi yang benar dengan sedikit unit sering berdaya sangat rendah, sehingga "tidak menolak" adalah hasil yang wajar walaupun efeknya ada.
   - **[MEMPERUMIT]**.

7. **Borusyak dan Hull (2023)**, hlm 25: "Neither of the two adjusted estimates is statistically distinguishable from zero according to either Conley (1999) spatial-clustered standard errors or permutation-based inference (which yields a wider confidence interval in this setting)." Di halaman yang sama: "there are several possible explanations for the substantive finding of a small employment effect of MA." Tabel 1 hlm 22, Panel A kol. 2: 0,084 (0,097), CI RI 95% [−0,245, 0,337].
   - Tafsiran: dalam aplikasinya sendiri, Borusyak–Hull melaporkan CI RI dan menyebut hasilnya "small employment effect". Pembacaan saya dari tabel cetak: CI RI itu juga memuat estimasi OLS tak tersesuaikan 0,232. Artinya bahasa "small effect" di sana lebih kuat daripada yang didukung CI.
   - **[MEMPERUMIT]**: contoh nyata bahwa bahkan penulis metode memakai bahasa hasil nol yang lebih longgar daripada `publication-bar.md`. Yang patut ditiru adalah pelaporan CI RI-nya, bukan kalimatnya.

8. **Abadie et al. (2015)**, `Umum__Abadie et al. (2015) ...`, hlm 5: "our confidence that a particular synthetic control estimate reflects the impact of the intervention under scrutiny would be severely undermined if we obtained estimated effects of similar or even greater magnitudes in cases where the intervention did not take place."
   - Tafsiran: inferensi dirumuskan sebagai keyakinan bertingkat berdasarkan sebaran plasebo, bukan ambang biner.
   - **[MEMPERUMIT]**.

---

## Q3. Sedikit guncangan, dominasi satu peristiwa, RI dan rekentering, leave-one-out

### Borusyak dan Hull (2023): pembacaan mendalam

- **Mengapa estimasinya kausal.** Hlm 3: "Valid shock counterfactuals can be used to avoid OVB by a "recentering" procedure which involves measuring and appropriately adjusting for a single confounder: the expected treatment." Hlm 3: "observations only get high vs. low values of the recentered treatment because the observed shocks were drawn instead of the counterfactuals, which is assumed to happen by chance."
  - Tafsiran: sumber kausalitas adalah spesifikasi kontrafaktual guncangan yang benar (Asumsi 2) ditambah eksogenitas guncangan (Asumsi 1). Signifikansi tidak ikut menentukan.
- **Gempa sebagai contoh.** Hlm 15: "The assignment process may also be given by scientific knowledge when the shocks are randomized naturally, such as when g captures weather or seismic shocks governed by meteorological or geological processes". Hlm 9, cat. 9 (Carvalho et al. 2021): "The earthquake assignment process is also more complex, exhibiting spatial correlation. Our recentering approach still applies naturally in cases like this."
- **Permutasi di dalam klaster (zona tektonik).** Hlm 15: "Similar expected instrument calculations follow under weaker shock exchangeability conditions, such as when the gk are iid within, but not across, a set of known clusters and the class of within-cluster permutations is used to draw counterfactuals."
  - **[MENDUKUNG]** desain permutasi waktu di dalam zona tektonik.
- **Jumlah guncangan dan konsistensi.** Hlm 17: "First, a large number of exogenous shocks is essentially necessary for the recentered instrument to not have many strong cross-sectional dependencies." Lalu: "Moreover, the concentration of exposure to this growing number of shocks matters." Proposisi 3 (hlm 29): "WMD implies KN → ∞".
  - Tafsiran: konsistensi asimtotik butuh banyak guncangan dengan paparan yang tidak terkonsentrasi (ukuran mirip HHI). Dengan sekitar 10,7 rangkaian efektif dan Palu memegang 25% variasi, argumen konsistensi ini lemah.
  - **[MEMPERUMIT]**: presisi rendah memang diharapkan secara struktural, dan dominasi Palu adalah persis "konsentrasi paparan" yang mereka peringatkan.
- **RI berlaku di sampel hingga, termasuk dengan sedikit guncangan.** Hlm 18: "The RI approach guarantees correct coverage in finite samples of both observations and shocks." Hlm 4: "shock counterfactuals can be used for exact finite-sample inference and specification tests via randomization inference (RI)."
  - **[MENDUKUNG]** pemakaian RI sebagai inferensi utama ketika guncangan sedikit.
- **Batas RI: efek konstan / sharp null.** Hlm 18, cat. 27: "Specifically, RI guarantees the validity of tests for the model parameter β, which can be interpreted as a constant treatment effect. Valid inference with heterogeneous effects in the kind of interdependent data we study is a difficult challenge, even with an asymptotic approach". Hlm 20, cat. 31: "this heterogeneous effects extension applies to identification but not randomization-based confidence intervals which, as noted above, require a sharp null hypothesis βi = b for all i." Hlm 19: "While the use of RI for inference on causal effects may be complicated by treatment effect heterogeneity, the sharp hypothesis of zero placebo effects is a natural null."
  - Tafsiran: p RI 0,534 adalah uji sharp null "tidak ada efek di mana pun". Kalau efek berbeda-beda antargempa (dan pembalikan tanda tanpa Palu mengisyaratkan begitu), RI tidak memberi inferensi yang terjamin untuk rata-rata efek.
  - **[MEMPERUMIT]**: syarat "p RI < 0,05" menguji nol yang lebih sempit daripada pertanyaan "rata-rata efek per gempa".
- **Sebaran koefisien hasil permutasi hanya berguna untuk β = 0.** Hlm 19, cat. 29: "The distribution of reduced-form coefficients across counterfactual shocks is also not useful, except for testing β = 0, as that distribution is centered around zero rather than β." Hlm 18: "Inversion of such tests yields confidence interval for β by collecting all b that are not rejected."
  - Tafsiran: 2.000 permutasi koefisien RF sah untuk p-value terhadap nol. Untuk selang kepercayaan, RI harus diinversi dengan statistik T(b), seperti CI RI di Tabel 1 mereka.
  - **[MEMPERUMIT]**: untuk memenuhi tuntutan "laporkan CI" di `publication-bar.md`, perlu CI RI hasil inversi, bukan hanya p.
- **Presisi.** Hlm 13: "Controlling for µi can be thought of as recentering zi while also removing the residual variation in yi which is cross-sectionally correlated with µi. As usual, removing this residual variation may generate precision gains in large samples". Hlm 26: "Then controlling for candidate µi instead of recentering can have a valuable "double-robustness" property."
  - Tafsiran: untuk eksperimen alamiah mereka merekomendasikan mengontrol µi (bukan hanya merekentering) karena ada sifat double-robust dan potensi kenaikan presisi.
- **Panel dan efek tetap unit.** Hlm 14, cat. 19: "unit fixed effects generally purge OVB only when the expected instrument is time-invariant".
  - Tafsiran: kalau paparan yang diharapkan berubah antargelombang, efek tetap desa saja tidak cukup, dan µit perlu disesuaikan per gelombang.
- **Leave-out.** Hlm 24–25, cat. 37: "In BH we provide additional robustness checks, ... including province fixed effects, dropping influential prefectures, and examining the role of treatment effect heterogeneity."
  - **[MENDUKUNG]** (lemah): membuang unit berpengaruh dipakai sebagai uji ketahanan, bukan sebagai syarat klaim.

### Literatur lain

1. **Goodman-Bacon (2021)**, `Difference-in-differences__Goodman-Bacon (2021) ...`, hlm 3: "Much of the sensitivity across specifications comes from changes in weights, or a small number of 2x2 DD's, and need not indicate bias." Hlm 16: "Dropping California changes yields an OLS estimate of 3.32 and a WLS estimate of 1.43."
   - Tafsiran: estimasi yang berubah saat satu unit berbobot besar dibuang bisa mencerminkan pergeseran bobot dan heterogenitas, tidak otomatis bias.
   - **[MENENTANG]** pembacaan "tanda berbalik tanpa Palu, berarti hasil utama tidak kausal". **[MEMPERUMIT]**: pembalikan itu justru menunjukkan bahwa estimand rata-rata sangat bergantung pada satu komponen.

2. **Goldsmith-Pinkham et al. (2020)**, `Variabel instrumental__Goldsmith-Pinkham et al. (2020) ...`, hlm 15: "We also show that this measure is different than simply dropping instruments and seeing how estimates change, since dropping an instrument combines sensitivity-to-misspeci[fi]cation (i.e., αk) as well as the relative misspeci[fi]cation of different instruments" [lig]. Hlm 19: "This result explains why in the presence of heterogeneity using different instruments (i.e., z lk) would generate different point estimates (i.e., βˆ k) even without misspeci[fi]cation." [lig] Hlm 24: "The distribution of sensitivity is skewed, so that a small number of instruments have a large share of the weight."
   - Tafsiran: membuang satu sumber variasi (Palu) mencampur dua hal, yaitu sensitivitas dan perbedaan efek antarsumber. Rekomendasi mereka adalah melaporkan bobot dan estimasi per sumber.
   - **[MEMPERUMIT]**: syarat "tanda sama tanpa Palu" tidak bisa membedakan antara "Palu tidak valid" dan "efek Palu berbeda".

3. **Abadie et al. (2015)**, hlm 12: "Here we iteratively reestimate the baseline model to construct a synthetic West Germany omitting in each iteration one of the countries that received a positive weight ... this sensitivity check allows us to evaluate to what extent our results are driven by any particular control country."
   - **[MENDUKUNG]** leave-one-out sebagai uji apakah hasil digerakkan oleh satu unit. Catatan: di sana leave-one-out dipakai sebagai pemeriksaan sensitivitas yang dilaporkan, bukan syarat biner untuk klaim.

4. **Roth et al. (2023)**, hlm 20–21 (sedikit klaster): "Thus, while the wild bootstrap may perform well in certain scenarios with a small number of clusters, it too requires strong homogeneity assumptions." Hlm 21: "recent research has made progress on the problem of conducting inference with relatively few clusters, but all of the available approaches require the researcher to impose some potentially strong additional assumptions." Hlm 21: "the ''sharp'' null of no effects for all units may not be as economically interesting as the ''weak'' null of no average effects."
   - **[MEMPERUMIT]**: dengan sedikit guncangan, tidak ada inferensi tanpa asumsi kuat. RI menukar asumsi homogenitas dengan asumsi penugasan, dan yang diuji adalah sharp null.

5. **Roth dan Sant'Anna (2023), Efficient**, hlm 4: "These FRTs have the dual advantages that they are finite-sample exact under the sharp null of no treatment effects, and asymptotically valid for the weak null of no average effects."
   - Tafsiran: FRT dengan statistik terstudentisasi juga valid (asimtotik) untuk weak null.
   - **[MEMPERUMIT]**: bila RI Anda memakai koefisien mentah (tidak terstudentisasi), interpretasinya terbatas pada sharp null.

6. **Abadie et al. (2022)**, `Umum__Abadie et al. (2022) When Should You Adjust ...`, hlm 33: "If sampling is not clustered, standard errors should be clustered at the treatment assignment level because the estimand of interest depends on potential outcomes and the sampling of potential outcomes is determined only by the assignment mechanism."
   - **[MENDUKUNG]** inferensi pada level penugasan (gempa), yang dalam desain Anda diwujudkan lewat RI.

7. **Abadie dan Cattaneo (2018)**, `Umum__Abadie dan Cattaneo (2018) ...`, hlm 10: "However, a rejection of Neyman's null, using the t-statistic discussed above in the context of sampling-based frequentist inference, does not imply that Fisher's test will reject. This is explained by Ding (2017) using the power properties of the two types of tests and illustrated by Young (2017)."
   - Tafsiran: uji Fisher (RI) dan uji Neyman (t) bisa memberi jawaban berbeda. Karena itu RI sering lebih konservatif.
   - **[MEMPERUMIT]**.

8. **Bertrand et al. (2004)**, hlm 9 (PDF): "if true laws were randomly assigned, the distribution of the parameter estimates obtained using these placebo laws could be used to form a randomization inference test of the significance of the DD estimate [Rosenbaum 1996]."
   - **[MENDUKUNG]** RI berbasis penugasan palsu, dengan syarat penugasan memang acak.

9. **de Chaisemartin dan D'Haultfœuille (2023)**, hlm 14: "it could be the case that only a small number of groups can be included in those comparisons. We deal with this issue by proposing confidence intervals that are exact in a finite sample of groups under a normality assumption". **Wing et al. (2024)**, hlm 25: wild bootstrap dan koreksi derajat bebas disebut sebagai alternatif bila klaster terlalu sedikit.
   - Catatan pendukung, tanpa tanda.

---

## Q4. Guncangan bersamaan (misalnya COVID): dibuang sebagai uji ketahanan atau dijadikan syarat

Tidak ada berkas di folder ini yang menjadikan "estimasi tanpa periode guncangan bersamaan" sebagai *syarat* klaim. Pendekatan yang ditemukan: periode itu dibiarkan, lalu dinilai seberapa besar pelanggaran asumsi yang masuk akal di periode tersebut.

1. **Rambachan dan Roth (2023)**, hlm 30: "Given that the first year after the treatment coincided with a large recession in France (2009), it may be plausible that the differential factors affecting restaurants were larger in that year than in the pre-treatment period. Our approach helps formalize how much larger they would need to be to reject the conclusion of a null effect (or other hypotheses)."
   - Tafsiran: guncangan bersamaan diperlakukan sebagai alasan untuk melonggarkan restriksi pelanggaran tren (sensitivitas), bukan untuk membuang periodenya.
   - **[MEMPERUMIT]**: pendekatan analog untuk gelombang 2021 adalah analisis sensitivitas yang membolehkan pelanggaran lebih besar di 2021, bukan syarat tanda sama.

2. **Roth et al. (2023)**, hlm 19: "on the other hand, if the treatment occurred at the beginning of a recession much larger than anything seen in the pre-treatment period, then a violation of parallel trends of that magnitude may indeed be plausible, so that the results are less robust than we might like. Thus, economic knowledge will be very important in understanding the robustness of a particular result."
   - **[MEMPERUMIT]**: guncangan bersamaan menurunkan kekokohan hasil. Penilaiannya bertumpu pada pengetahuan konteks.

3. **Abadie et al. (2015)**, hlm 5: "These tests are feasible if there are available data for a sufficiently large number of time periods when no structural shocks to the outcome variable occurred."
   - Tafsiran: periode dengan guncangan struktural merusak kemampuan plasebo waktu.
   - **[MENDUKUNG]** (tidak langsung) kecurigaan terhadap gelombang 2021.

4. **Roth (2022)**, hlm 9: "in a study using COVID-19 cases as the outcome, for example, it would not be very informative to check for parallel pre-trends for years prior to 2019."
   - Contoh COVID dipakai untuk soal relevansi periode pra-perlakuan, bukan soal membuang periode. Hanya marginal untuk Q4.

---

## Q5. PAP dan aturan baca, hipotesis utama vs sekunder, pengujian berganda, mengubah aturan sesudah melihat hasil

Tidak ada berkas tentang PAP di folder ini (Olken 2015 dan sejenisnya tidak ada dan tidak dikutip). Ada empat temuan yang berkaitan:

1. **Roth (2022)**, hlm 1: "Second, conditioning the analysis on the result of a pretest can distort estimation and inference, potentially exacerbating the bias of point estimates and under-coverage of confidence intervals." Hlm 14: "Requiring an insignificant pre-trend to publish a paper thus has an ambiguous effect on average bias in published work, depending on which of these effects dominates."
   - Tafsiran: aturan yang mengkondisikan pelaporan atau kesimpulan pada hasil uji (screening) mengubah sifat statistik dari apa yang lolos.
   - **[MEMPERUMIT]**: aturan Anda adalah screening tiga syarat. Kalau dipakai untuk memutuskan *klaim* (bukan pelaporan), sifat sampling dari "klaim yang lolos" ikut berubah. Karena aturannya ditulis sebelum melihat hasil dan semua hasil tetap dilaporkan, risikonya kecil, tetapi tetap ada.

2. **Borusyak et al. (2024)**, `Difference-in-differences__Borusyak et al. (2024) Revisiting ...`, hlm 2: "We conclude that it is important to separate out testing the assumptions about pre-trends from the estimation of dynamic treatment effects under those assumptions." Hlm 7: "with pre-specified non-stochastic weights w1 = (wit)it∈1 that can depend on treatment assignment and timing, but not on realized outcomes".
   - **[MENDUKUNG]** penetapan estimand dan bobotnya sebelum melihat luaran, serta pemisahan uji asumsi dari estimasi.

3. **Abadie dan Cattaneo (2018)**, hlm 17: "the specification for the propensity score can be constructed without knowledge or use of the outcome variable. This feature of matching and IPW estimators provides a potential safeguard against specification searches and p-hacking, a point forcefully made by Rubin (2007)." Hlm 11: "the role of multiple hypothesis testing and alternative inference methods, such as model selection, shrinkage, and empirical Bayes approaches" disebut sebagai arah riset.
   - **[MENDUKUNG]** keputusan desain yang dibuat tanpa melihat luaran (analog dengan µi dan permutasi yang ditetapkan sebelum RF).

4. **Butts (2023)**, `Difference-in-differences__Butts (2023) ...`, hlm 5: "Further, this method removes incentives from "pre-testing" the choice of rings to find a significant result since the estimates are determined completely by the data". **Baker et al. (2022)**, `Difference-in-differences__Baker et al. (2022) ...`, hlm 10: "A researcher, expecting editors and referees to be more likely to publish statistically significant results (Andrews and Kasy, 2019; Kim and Ji, 2015), may very well reject such "good" projects".
   - **[MENDUKUNG]** (tidak langsung) aturan yang ditetapkan lebih dulu sebagai perlindungan dari pencarian spesifikasi.

Soal mengubah aturan sesudah melihat hasil: tidak ditemukan pernyataan di folder ini. BELUM ADA BUKTI DI FOLDER A.

---

## Q6. Praktik empiris: bagaimana makalah gempa dan paparan membuat klaim

Folder "Metode gempa dan paparan" (19 berkas) hampir seluruhnya seismologi dan rekayasa. Tidak ada makalah ekonomi tentang bencana atau gempa dan konflik dengan klaim kausal berbasis regresi. Satu-satunya aplikasi ekonomi kausal adalah Borusyak dan Hull (HSR China), dengan rujukan ke Carvalho et al. (2021) sebagai contoh gempa. Polanya:

1. **Borusyak dan Hull (2023)**, hlm 21–22: OLS tak tersesuaikan "is also highly statistically significant", tetapi "Panel A of Figure 1, however, gives reason for caution against causally interpreting the OLS coefficient."
   - Tafsiran: signifikansi tinggi ditolak sebagai dasar klaim kausal karena desainnya tidak meyakinkan. Ini arah sebaliknya dari aturan Anda: signifikansi tidak cukup tanpa desain.
   - **[MENDUKUNG]** syarat bahwa desain harus kuat, apa pun signifikansinya.

2. **Kajitani et al. (2013)**, `Metode gempa dan paparan__Kajitani et al. (2013) ...`, hlm 18: "A large portion of economic impact—probably the majority—can be attributed not to ground shaking, ground failure, or other common modes of earthquake damage, but to earthquake-induced tsunami and tsunami-related nuclear power plant failure."
   - Tafsiran: studi kasus satu peristiwa memakai bahasa atribusi ("attributed") tanpa kontrafaktual atau uji statistik. Bahasa kausalnya tidak dikaitkan dengan signifikansi.
   - **[MEMPERUMIT]**: contoh praktik yang lebih longgar. Bukan standar untuk diikuti.

3. **Mangalathu et al. (2020)**, `Metode gempa dan paparan__Mangalathu et al. (2020) ...`, hlm 22: "Note that this conclusion is specific to the Napa earthquake dataset and cannot be generalized for all earthquakes." Hlm 24: "This study utilized data from a single earthquake that was considered moderate in terms of the physical damage caused to infrastructure."
   - Tafsiran: hasil dari satu gempa dibatasi secara eksplisit ke gempa itu.
   - **[MENDUKUNG]** kehati-hatian terhadap hasil yang digerakkan satu peristiwa (Palu).

4. **Engler et al. (2025)**, `Metode gempa dan paparan__Engler et al. (2025) ...`, hlm 1: "the aggregate shaking regarding the mean macroseismic intensity estimates (from the ShakeMap output) is a biased representation of the aggregate shaking when shaking uncertainty is included." **Wald et al. (2022)**, hlm 7: "We pursue the best possible estimates of shaking, but that does not imply that the shaking is known anywhere, let alone everywhere." Dan: "All ShakeMap IM estimates are probabilistic, that is, statistical in nature."
   - Tafsiran: paparan MMI adalah estimasi probabilistik. Ringkasan rata-rata bisa bias untuk ukuran agregat.
   - **[MEMPERUMIT]**: menambah lapisan ketidakpastian pada variabel paparan, yang ikut menekan presisi RF.

5. **Bodenmann et al. (2024)**, hlm 2: "if a group of damaged buildings is observed, we do not know a-priori whether they were damaged because they were particularly vulnerable or the ground shaking was particularly strong, or because of both. This study aims to provide further insights into this causality dilemma".
   - Tafsiran: literatur rekayasa juga mengakui masalah identifikasi antara kerentanan dan intensitas.
   - Konteks, tanpa tanda.

6. **Naqvi (2017)**, hlm 11: simulasi ABM gempa Pakistan 2005 dengan "The simulations are conducted 50 times using random seeds". Ketidakpastian yang dilaporkan adalah SD antar-run, tanpa inferensi kausal. Tidak relevan untuk aturan.

---

## R. Rujukan

Hasil pencarian di daftar pustaka ke-80 berkas (regex nama penulis dan judul, termasuk ejaan "Channelling"):

| Rujukan | Ditemukan? | Berkas, halaman, isi |
|---|---|---|
| Wasserstein & Lazar 2016 (ASA) | Tidak | – |
| Imbens 2021 (JEP, p-values) | Tidak | (yang muncul hanya Imbens & Menzel 2021 "A Causal Bootstrap", di Abadie et al. 2022 hlm 35, dan Imbens, Kallus, Mao 2021 di Callaway–Karami hlm 25; bukan rujukan yang dicari) |
| Amrhein, Greenland & McShane 2019 | Tidak | – |
| Young 2019 (QJE, "Channeling Fisher") | **Ya, versi WP 2017** | Abadie dan Cattaneo (2018), daftar pustaka hlm 39: "Young A. 2017. Channelling Fisher: randomization tests and the statistical insignificance of seemingly significant experimental results. Work. Pap., London School Econ." Dikutip di hlm 10 sebagai ilustrasi bahwa penolakan nol Neyman tidak berarti uji Fisher ikut menolak. |
| Borusyak, Hull & Jaravel 2022 (REStud) | **Ya** | Borusyak dan Hull (2023) hlm 4 dan 17 (rekentering dan syarat konsistensi diperluas dari shift-share BHJ), daftar pustaka hlm 35. Goldsmith-Pinkham et al. (2020) mengutip versi WP 2019 (hlm 3, 18, 42; daftar pustaka hlm 38 dan 71), termasuk catatan bahwa di BHJ (2019a, Tabel 1 kol. 6) estimasinya "one-sixth the size and no longer statistically significant" setelah kontrol industri 2 digit (hlm 43). Roth dan Sant'Anna (Efficient) mengutip Borusyak & Hull 2020 (hlm 8, 37), bukan BHJ. |
| Olken 2015 (JEP, PAP) | Tidak | (yang ada hanya Olken & Barron 2009 di Oster 2019, hlm 5 dan 19; bukan rujukan yang dicari) |
| Abadie 2020 (AER: Insights, nonsignificance) | Tidak | (yang dikutip Abadie et al. 2020 "Sampling-based vs. Design-based Uncertainty", di Borusyak & Hull hlm 34–35 dan Abadie et al. 2022) |
| McCloskey & Ziliak | Tidak | Butts (2023) hlm 2, 5, 8 mengutip **A. McCloskey & Michaillat (2021)** "Incentive-compatible critical values" (soal researcher degrees of freedom). Ini Adam McCloskey, bukan Deirdre McCloskey & Ziliak. Askan et al. mengutip J. McCloskey (seismolog). |

---

## Ringkasan arah bukti terhadap aturan baca

- Syarat 1 (p RI < 0,05). Didukung oleh Roth et al. 2023 hlm 21 (RI yang gagal berarti tidak ada bukti kuat), Borusyak–Hull hlm 4 dan 18 (RI adalah inferensi eksak yang sesuai bila guncangan sedikit), dan Rambachan–Roth (kesimpulan dinyatakan sebagai penolakan nol di bawah asumsi). Diperumit oleh tiga hal: RI menguji sharp null atau efek konstan (BH cat. 27 dan 31; Roth et al. hlm 21), CI harus didapat lewat inversi (BH cat. 29), dan RI lebih konservatif daripada uji Neyman (Abadie–Cattaneo hlm 10).
- Syarat 2 dan 3 (tanda sama tanpa 2021 dan tanpa Palu). Didukung sebagai uji sensitivitas (Abadie et al. 2015 leave-one-out; Feigenberg et al. tanda dan signifikansi sebagai ukuran kasar; Mangalathu satu gempa tak tergeneralisasi). Ditentang atau diperumit sebagai syarat biner: perubahan karena satu komponen "need not indicate bias" (Goodman-Bacon hlm 3); membuang satu sumber mencampur sensitivitas dengan heterogenitas (Goldsmith-Pinkham hlm 15 dan 19); guncangan bersamaan ditangani lewat sensitivitas besaran pelanggaran, bukan lewat pembuangan periode (Rambachan–Roth hlm 30; Roth et al. hlm 19). Dominasi Palu adalah "konsentrasi paparan" yang menurut BH (hlm 17) melemahkan konsistensi.
- Tidak ada berkas yang menyatakan bahwa signifikansi *perlu* atau *tidak perlu* untuk klaim kausal. Pemisahan yang konsisten di seluruh folder: kausalitas berasal dari desain dan asumsi, sedangkan pengujian menentukan seberapa banyak yang bisa dikatakan tentang besarnya efek.
