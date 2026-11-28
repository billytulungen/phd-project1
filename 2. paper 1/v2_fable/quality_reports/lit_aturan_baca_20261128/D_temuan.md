# Temuan D: folder "01 Bencana alam" (bencana umum, GMPE, gempa bumi, likuefaksi)

Penyisir: subagen D. Berkas di daftar: 182. Semua disaring dengan grep kata kunci per pertanyaan, lalu bagian yang kena dibaca per halaman (bukan hanya baris hit). Ledger: `D_ledger.tsv`.
Ringkasan: 182 disaring; 81 relevan (Y), 31 relevan lemah, 70 tidak relevan (tata kelola/kualitatif, COVID kebijakan, GMPE, likuefaksi, penginderaan jauh). Berkas "Kumpulan (2016-2022)" adalah gabungan empat artikel yang juga ada sebagai berkas tersendiri, jadi kutipan diambil dari berkas asli.

Catatan teknis: halaman = nomor halaman PDF (jumlah `\f` sebelum posisi + 1). Beberapa PDF JSTOR punya halaman sampul, jadi nomor PDF bisa berbeda dari nomor terbitan. Ligatur pdftotext ("ﬁ") ditulis ulang sebagai "fi". Teks dua kolom yang rusak diberi tanda [teks rusak].

Aturan yang diuji: "Klaim kausal hanya bila RF utama punya p RI < 0,05 DAN tandanya sama tanpa 2021 dan tanpa Palu."

---

## Gambaran umum praktik (Q6)

1. Tidak ada satu pun makalah di folder ini yang menetapkan aturan baca lebih dulu. Tidak ada PAP (grep "pre-analysis", "pre-regist": nol hit di 182 berkas).
2. Pola baku: bahasa kausal dibenarkan oleh asumsi desain (tren paralel, eksogenitas waktu gempa). Signifikansi lalu menentukan apakah efek "ada" atau "tidak ada". Kedua syarat itu dipakai bersama secara diam-diam, tidak pernah dirumuskan sebagai aturan.
3. Hasil tidak signifikan sangat sering ditulis sebagai "tidak ada efek", "no evidence", bahkan "confirms". Hanya sedikit makalah yang membedakan nol dari daya rendah.
4. Uji dominasi satu peristiwa (membuang satu gempa, wilayah paling terdampak, atau gelombang ekstrem) cukup umum. Semua makalah yang melakukannya melaporkan hasil yang "tetap". Hanya Cavallo et al. (2013) dan Belloc et al. (2016) yang melaporkan bahwa satu atau dua peristiwa menggerakkan hasil, dan bagaimana mereka menyesuaikan klaim.
5. RI atau permutasi dipakai cukup banyak (Kaplan et al. 2025; Belloc et al. 2016; Kim et al. 2017; Gualtieri et al. 2019; Huang et al. 2024; Lei et al. 2023; Zhang & Zhang 2023; Yin et al. 2022; Mackay et al. 2024). Semuanya mengonfirmasi hasil yang sudah signifikan. Tidak ada contoh dengan p RI > 0,05 yang tetap diklaim kausal, dan tidak ada contoh dengan p RI > 0,05 yang dibahas sebagai hasil utama.

---

## Q1. Kausal vs signifikansi

**Q1-a. Osberghaus & Fugger (2022)**, `...Osberghaus dan Fugger (2022) Natural disasters and climate change beliefs...`, hlm 4.
> "assuming there was no confounding event affecting only the treatment group at the time of the flood – these effects can be interpreted as causal. Given that we perceive the existence of such an event as highly unlikely, we conclude that the effect estimated by the DiD model is likely causal."

Hlm 4 juga: "we refrain from a causal interpretation of the results of the probit and the DiD estimations in the sub-samples ... formal pre-treatment analyses suffer from low statistical power, and we cannot safely exclude pre-treatment differences in some sub-groups."

Tafsiran: tafsir kausal digantungkan pada asumsi desain, bukan pada p-value. Mereka juga menahan klaim kausal ketika uji pra-tren tidak bertenaga. **Mendukung** bagian desain aturan (klaim butuh lebih dari signifikansi), dan **memperumit** karena syaratnya asumsi, bukan ambang p.

**Q1-b. Abdeljawad & Noy (2025b)**, `...Abdeljawad dan Noy (2025) The impact of the Christchurch earthquakes (2010–2011) on labour productivity...`, hlm 13.
> "the confidence intervals for all estimated coefficients exclude zero for each year preceding 2010. Therefore, we cannot definitively attribute the observed impact post-2010 to the earthquakes"

Tafsiran: efek pasca-gempa yang signifikan tidak diklaim kausal karena pra-tren gagal. Signifikansi tidak cukup. **Mendukung** gagasan bahwa klaim butuh syarat tambahan selain p.

**Q1-c. Aguirre et al. (2023)**, `...Aguirre et al. (2023) Medium-run local economic effects of a major earthquake...`, hlm 11.
> "As mentioned in Section 3.2, the parallel trend assumption is critical for a causal interpretation."

Callen (2015), hlm 8, senada: "if our identifying assumption is valid, can be interpreted as causal". Tafsiran: syarat kausal = asumsi identifikasi. **Netral/memperumit**: tidak ada yang menulis bahwa p < 0,05 perlu untuk klaim kausal.

**Q1-d. Cavallo et al. (2013)**, `...Cavallo et al. (2013) Catastrophic natural disasters and economic growth...`, hlm 11 [teks dua kolom rusak].
> "Though it is possible that these natural disasters somehow affected the likelihood of those radical political revolutions, we cannot substantiate such a causal claim."

Tafsiran: klaim kausal ditolak ketika saluran tidak bisa dipisahkan dari peristiwa lain. **Mendukung** kehati-hatian.

**Q1-e (kontra-contoh). Barbhuiya & Chatterjee (2020)**, `...Barbhuiya dan Chatterjee (2020) Vulnerability and resilience of the tourism sector...`, hlm 9.
> "we are able to find direct statistical support for causal relationships or lack thereof."

Tafsiran: kausalitas dan ketiadaannya disimpulkan langsung dari signifikansi panel FE. Ini contoh praktik lemah yang justru disasar aturan ini. **Mendukung** perlunya aturan desain.

**Q1-f. Bodet et al. (2016)**, `...Bodet et al. (2016) Come hell or high water...`, hlm 9.
> "These opportunities may not allow us to implement research designs that bring us closer to rigorous causality testing as once thought."

Tafsiran: "gempa/banjir = eksperimen alam" tidak otomatis memberi identifikasi. Selaras dengan CLAUDE.md Paper 1 §4. **Mendukung.**

---

## Q2. Hasil tak presisi atau nol

### Praktik yang baik (mendukung pelaporan hati-hati)

**Q2-a. Noy (2009)**, `...Noy (2009) The macroeconomic consequences of disasters...`, hlm 8.
> "Because of the usual statistical weaknesses of macro panels, we hesitate to conclude that we can confirm any of these hypotheses but rather that, for whatever reason, we have been unable to reject them."

Tafsiran: tidak menolak tidak sama dengan mengonfirmasi. **Mendukung** cara membaca p RI 0,534 sebagai "tidak teridentifikasi", bukan "nol".

**Q2-b. De & Thamarapani (2022)**, `...De dan Thamarapani (2022) Impacts of negative shocks on wellbeing and aspirations...`, hlm 4 (catatan kaki; data gempa Yogyakarta, IFLS).
> "In our context, MMI 7 or higher is not commonplace and we are unable to distinguish between null effect versus lack of sample power"

Tafsiran: nol dibedakan dari daya rendah, dalam setting gempa Indonesia. **Mendukung** pelaporan MDE (11,5 vs rata-rata 4,23).

**Q2-c. Gibson & Mullins (2020)**, `...Gibson dan Mullins (2020) Climate Risk and Beliefs in New York Floodplains...`, hlm 2.
> "These estimates are imprecise, and we cannot reject a hypothesized null effect in any of our main specifications."

Tafsiran: estimasi titik dilaporkan apa adanya dan ketidaktepatannya diakui. **Mendukung.**

**Q2-d. Dottori (2024)**, `...Dottori (2024) The effect of the earthquake in Central Italy on the depopulation...`, hlm 7.
> "While this kind of test may potentially suffer from low power in detecting pre-trends (Roth, 2022), there are two reassuring elements ... so that the lack of significance cannot be merely attributed to the potentially wide confidence intervals."

Tafsiran: satu-satunya berkas di folder ini yang mengutip Roth (2022) dan menimbang daya uji pra-tren. **Mendukung** syarat publication-bar.

**Q2-e. Kocornik-Mina et al. (2020)**, `...Kocornik-Mina et al. (2020) Flooded Cities...`, hlm 42.
> "This is perhaps unsurprising, since our regression estimates using all the world's cities fall well within the standard confidence intervals estimated using the Indian data."

Tafsiran: estimasi tak presisi dibaca lewat selangnya (kompatibel dengan estimasi lain), bukan sebagai nol. **Mendukung.**

### Praktik yang memperumit: membaca estimasi titik meski tidak signifikan

**Q2-f. de Janvry et al. (2016)**, `...de Janvry et al. (2016) Weather Index Insurance and Shock Coping...`, hlm 10.
> "While the results are no longer significant at conventional levels, the estimates are very stable across the three specifications."

Tafsiran: kestabilan besaran diberi bobot walau p naik. **Memperumit**: aturan Billy hanya menuntut tanda yang sama, tidak besaran.

**Q2-g. Timar et al. (2018)**, `...Timar et al. (2018) That sinking feeling...`, hlm 8.
> "While we cannot reject an unchanged trend rate of growth following the earthquakes (because of the large standard error ...), the sizeable increase in magnitude of the trend coefficient implies that the shift downwards in price ... is likely to have been at least partially unwound"

Tafsiran: kesimpulan substantif ditarik dari estimasi titik yang tidak signifikan. **Menentang** gerbang p < 0,05 yang ketat, sekaligus contoh yang mungkin dikritik wasit.

**Q2-h. Khanal (2022)**, `...Khanal (2022) The impacts of the 2015 Gorkha earthquake on Children's health...`, hlm 6.
> "This diff-in-diff estimate for the less-than-one-year-olds is not statistically significant but it is economically significant"

Tafsiran: estimasi tak signifikan tetap dipakai sebagai bukti. **Menentang** gerbang ketat (praktik di jurnal sektor kesehatan).

### Praktik lemah: nol dibaca sebagai "tidak ada efek" (yang dilarang publication-bar)

- **Porcelli & Trezzi (2019)**, hlm 10: "In contrast to a common belief, earthquakes do not display a significant impact neither on (local) output growth nor on employment, 'at all levels of damages severity.'" Hlm 3: "the standard errors are large in all models making the coefficients insignificantly different from zero. In other words, ... the negative impact on output and employment seems to be reabsorbed".
- **Cavallo et al. (2013)**, hlm 13: "we conclude that unless a natural disaster triggers a radical political revolution; it is unlikely to affect economic growth."
- **Bechtel & Hainmueller (2011)**, hlm 2: "the electoral returns are small and not significant at conventional levels. Thus, after seven years, the flood response seems to have entirely vanished".
- **Trisilia et al. (2024)**, hlm 17: "This insignificant difference, however, confirms that the previous disasters experience apparently was not sufficient to gen[erate] ..."
- **Callen (2015)**, hlm 4: "our failure to reject selection of vulnerability based on preferences as strongly supporting the empirical strategy".
- **Wang & Wang (2023)**, hlm 9: "a statistically insignificant estimate for β2005 would endorse the assumption."

Tafsiran gabungan: di literatur ekonomi bencana, hasil tidak signifikan lazim dibaca sebagai ketiadaan efek, dan pra-tren yang lolos lazim dibaca sebagai validasi. Ini **menentang** pandangan bahwa praktik terbitan sudah menerapkan standar Imbens/Abadie. Standar publication-bar Billy lebih ketat daripada sebagian besar contoh terbitan di folder ini. Ini bukan argumen untuk melonggarkannya: wasit Tier B makin menuntutnya.

**Q2-i. Analog teknik. Green & Bommer (2019)**, `...Green dan Bommer (2019) What is the Smallest Earthquake Magnitude...`, hlm 7: "inferences about minimum magnitude thresholds for liquefaction made from field observations are inevitably subject to the claim that absence of evidence cannot be taken as evidence of absence."

---

## Q3. Sedikit guncangan / dominasi satu peristiwa

### Leave-one-event-out: bagaimana hasil yang berubah dibaca

**Q3-a. Belloc, Drago & Galbiati (2016)**, `...Belloc et al. (2016) Earthquakes, Religion, and Transition to Self-Government...`, hlm 24, plus catatan kaki 19 di halaman yang sama.
> "we re-estimate model (2) by excluding earthquakes one-by-one ... When we exclude the earthquake which struck northern-central Italy in 1117 (this earthquake hit 92 out of 121 cities), the point estimate ... remains negative (-0.0026 with a t-statistics equal to -1.33), indicating that the 1117 earthquake is a strong driver of our results, although it is not the only episode that generates the regression output."

Catatan kaki 19: hanya gempa 1117 menghasilkan −0,0120 (t = −2,81), terhadap −0,0085 di sampel penuh.

Tafsiran: kasus paling mirip Palu (satu gempa mendominasi). Tanpa gempa itu, estimasinya bertanda sama tetapi tidak signifikan, dan penulis (QJE) **tetap mempertahankan klaim** dengan menyebut gempa itu "strong driver".
- **Mendukung** syarat "tanda sama tanpa peristiwa dominan" sebagai standar minimum yang diterima jurnal top.
- **Memperumit**: jurnal top menerima klaim meski hasil tanpa peristiwa dominan tidak signifikan. Aturan Billy (tanda sama, tidak harus signifikan) persis setara dengan standar Belloc. Paper 1 justru gagal di syarat itu (tanda berbalik, +1,08).

**Q3-b. Cavallo, Galiani, Noy & Pantano (2013)**, `...Cavallo et al. (2013)...`, hlm 2, abstrak [teks dua kolom rusak].
> "We find that only extremely large disasters have a negative effect on output in both the short and the long runs. However, we also show that this results from two events where radical political revolutions followed the disasters."

Hlm 12, catatan kaki: "It might well be that other big events that occur simultaneously or after the disaster end up driving the results."

Tafsiran: efek rata-rata digerakkan dua peristiwa (keduanya gempa: Iran 1978 dan Nicaragua 1972) yang bersamaan dengan guncangan lain (revolusi). Penulis **mencabut klaim umum** dan menyempitkannya. Ini contoh paling dekat dengan gabungan Palu + COVID di Paper 1: dominasi peristiwa plus guncangan bersamaan, dan pembacaannya adalah "klaim umum tidak bertahan". **Mendukung kuat** aturan Billy.

**Q3-c. Lu et al. (2023)**, `...Lu et al. (2023) Natural disasters and high-stakes exam performance - Evidence from the 2008 Wenchuan...`, hlm 9.
> "After excluding them simultaneously in Column (4), however, the magnitude of the impact falls by half but remains statistically significant, suggesting that, as expected, Wenchuan and Beichuan contributed the most losses."

Hlm yang sama juga mengakui: "only around 0.5% of the total sample are treated, and the unbalance control-treatment sample might fish results".

Tafsiran: wilayah paling terdampak dibuang satu per satu lalu bersama. Penurunan besaran dibaca sebagai heterogenitas intensitas, bukan kerapuhan, karena tandanya dan signifikansinya bertahan. **Mendukung.**

**Q3-d. Analog teknik. Boore et al. (2013)**, `...Boore et al. (2013) NGA-West2 equations...`, hlm 69.
> "the results are sensitive to a single earthquake (M7.9 Wenchuan, China) for T > 6 sec. ... we repeat the regression excluding Wenchuan to examine its impact. ... However, the resulting M scaling is more consistent with simulations than if Wenchuan is excluded. Accordingly, we chose to retain the Wenchuan mainshock data"

Tafsiran: peristiwa dominan tidak otomatis "dibuang". Keputusan diambil dari bukti eksternal (simulasi). **Memperumit**: kalau Palu adalah peristiwa paling informatif (25% variasi), membuangnya juga membuang sinyal. Hasil tanpa Palu adalah uji kerapuhan, bukan estimasi yang "lebih benar".

**Q3-e. Barone & Mocetti (2014)**, `...Barone dan Mocetti (2014) Natural disasters, growth and institutions - A tale of two earthquakes...`, hlm 2 dan 7.
> "yielded a positive effect in Friuli and a negative one in Irpinia." (hlm 2)
> "In the comparative case study setting the standard statistical tests based on the normality assumption are not available. An alternative method to measure significance is running a number of placebo studies." (hlm 7)

Tafsiran: dua gempa sebanding menghasilkan tanda berlawanan, dan perbedaannya dijelaskan lewat institusi. **Memperumit**: tanda yang berbalik saat satu gempa dibuang bisa mencerminkan heterogenitas efek yang nyata (estimand rata-rata per gempa memang bisa bergantung pada komposisi), bukan sekadar kerapuhan. Namun bagi klaim rata-rata tunggal, itu tetap berarti klaim tidak bertahan.

**Uji dominasi lain yang "lolos"** (semuanya melaporkan hasil tetap; tidak ada contoh tanda berbalik):
- **Mackay et al. (2024)**, hlm 9: membuang lima negara paling terdampak, "Once again, our results remain robust."
- **Keerthiratne & Tol (2018)**, hlm 9: membuang gelombang pasca-tsunami dan pasca-perang, "Excluding the post-tsunami data somewhat reduces the value of the key parameter of interest, but the difference with the results in Table 3 is not significant."
- **Yamamura (2016)**, hlm 14: Kobe diperlakukan sebagai "outlier" dan dibuang di kolom 4–6.
- **Noy et al. (2023)**, hlm 12: membuang GEJE 2011 karena kerusakannya dari tsunami, yang tidak ada di model shakemap.
- **Skidmore & Toya (2002)**, hlm 11: membuang negara landlocked dan Asia bertumbuh tinggi.
- **Dottori (2024)**, hlm 8: leave-one-donor-out SCM "not reported for the sake of space".
- **Gillespie et al. (2025)**, hlm 16: membuang properti dekat banjir 2011.

Tafsiran: uji leave-one-out di literatur ini hampir selalu dilaporkan hanya ketika lolos (kemungkinan bias publikasi). Ada juga yang tidak dilaporkan sama sekali (Dottori; Fabling et al. 2023 hlm 12 "excluded here for brevity"). Laporan Paper 1 yang terbuka soal tanda berbalik akan lebih jujur daripada norma folder ini.

### Inferensi dengan sedikit peristiwa: RI/permutasi, placebo, WCB

**Q3-f. Belloc et al. (2016)**, hlm 23–24. Placebo berupa gempa acak dengan struktur ruang-waktu nyata, 10.000 ulangan.
> "We then produce 28 'placebo' earthquakes occurring in 28 random years and assign them to random cities ... Whilst randomly assigned, the 'placebo' earthquakes reflect the true time and space clustering of the real data." (hlm 23)
> "this exercise offers considerable evidence that our results are not an artifact of a small number of 'treated' cities in the dataset and the potentially correlated nature of the error terms." (hlm 24)

Tafsiran: analog terdekat desain RI Paper 1 (permutasi waktu dengan pengelompokan dipertahankan), dipakai sebagai pertahanan inferensi untuk sedikit unit terperlakukan. **Mendukung** RI sebagai kriteria.

**Q3-g. Kaplan et al. (2025)**, `...Kaplan et al. (2025) Pandering in the Shadows...`, hlm 15–16. Tanggal mulai bencana diacak ulang 10.000 kali.
> "All panels are based on 10,000 regressions, with randomly reshuffled start dates of disasters." (hlm 15)
> "the true point estimate exceeds 99.8% of placebo coefficients. ... Based on the evidence in Figure 3, we conclude that, in the days just after a natural disaster strikes, congresspeople are significantly more likely to support the positions of their special interest donors." (hlm 16)

Hlm 20: membuang hari yang masuk ke lebih dari satu jendela peristiwa, "The results are noisier but qualitatively robust".

Tafsiran: kesimpulan "significantly" diikat langsung ke p RI. **Mendukung** p RI sebagai gerbang.

**Q3-h. Lain-lain:**
- **Gualtieri et al. (2019)**, hlm 7: "placebo earthquakes in all similar to each of the L'Aquila shakes", dengan pusat gempa lain.
- **Kim et al. (2017)**, hlm 2: "Permutation tests strongly highlight the actual epicenter over placebo locations."
- **Kashiwagi & Todo (2023, gempa Sulawesi 2018)**, hlm 7: placebo jarak ke sesar aktif lain selain Palu-Koro, "statistically insignificant".
- **duPont et al. (2015, Kobe)**, hlm 7: "the post-event trajectory of Kobe is not significantly outside the range of estimates for other regions. This second observation suggests that the small identified impact on Kobe's population indeed does not indicate a statistically robust and large deviation from its expected trend."
  - Tafsiran: inferensi placebo yang tidak menolak dibaca sebagai "tidak kuat secara statistik", bukan sebagai bukti nol. **Mendukung** cara membaca p RI 0,534.
- **Cavallo et al. (2013)**, hlm 5–6: memperluas pendekatan placebo Abadie menjadi inferensi kuantitatif untuk rata-rata lintas studi kasus, "As in classical permutation tests".

**Q3-i. Wild cluster bootstrap.**
- **Joseph (2022, Haiti)**, hlm 5: "Due to the limited number of districts, we used the wild cluster bootstrap ... since conventional inference methods are unreliable and assumptions about large samples do not hold."
- **Falco & Corbi (2023)**, hlm 2: WCB dipakai "due to the small number of clusters given by region at 16". Namun di Tabel 1, p WCB kolom (1) untuk Rademacher-999 sebesar 0,0930, sedangkan teks menyebut koefisien "positive and significant at the 1%". Pembacaan tata letak tabel: **BELUM TERVERIFIKASI** sepenuhnya (pdftotext meratakan tabel); nilai 0,0930 untuk kolom 1 muncul di kedua pembacaan.
  - Tafsiran: contoh inferensi sedikit klaster yang dilaporkan tetapi tidak dipakai dalam teks. **Mendukung** perlunya aturan yang mengikat teks ke p inferensi yang benar.
- **Hornbeck & Keniston (2017)**, hlm 21: SE Conley dipakai karena korelasi spasial "might otherwise overstate the statistical precision of the baseline estimates".

**Q3-j. Pembacaan placebo menurut tanda (memperumit). Nandi et al. (2018)**, `...Nandi et al. (2018) The effect of natural disaster on fertility...`, hlm 21.
> "The placebo DID regression models do not show any statistically significant positive effect of the assumed treatment"

Tabelnya di halaman yang sama memuat −0,005** untuk perlakuan semu 2005 pada laju kelahiran. Tafsiran: placebo yang signifikan tetapi bertanda berlawanan diabaikan karena tandanya. **Memperumit**: menunjukkan bahwa tanda dipakai secara asimetris dalam praktik. Aturan Billy yang simetris ("tanda sama") lebih ketat dan lebih sulit dimanipulasi.

---

## Q4. Guncangan bersamaan (COVID dan analognya)

Tidak ada makalah empiris di folder ini yang menangani COVID sebagai guncangan bersamaan dalam estimasi. Segarra-Alméstica et al. (2022), hlm 1, hanya menyebut "the impacts of the most recent and ongoing COVID pandemic could not be studied fully". Analog yang ada:

**Q4-a. Cavallo et al. (2013).** Lihat Q3-b. Guncangan susulan (revolusi) menggerakkan hasil, dan klaim disempitkan. Diperlakukan sebagai **syarat** klaim, bukan sekadar uji ketahanan. **Mendukung** aturan Billy yang menjadikan "tanpa 2021" syarat.

**Q4-b. Osberghaus & Fugger (2022)**, hlm 3.
> "While we cannot exclude a residual risk that there was a confounding event at the time of the flood, which affected only the treatment group, we regard this as very unlikely."

Tafsiran: guncangan bersamaan diakui tidak bisa diuji. Klaim kausal bergantung pada penilaian itu. Di Paper 1, COVID bukan "unlikely" karena memang terjadi di 2021, jadi argumen ini tidak tersedia. **Mendukung.**

**Q4-c. Fabling et al. (2023)**, hlm 7: "We restrict attention to a one year interval before September 2010 to avoid the impact of the Global Financial Crisis on the outcome variables since this shock may have had differing impacts across cities." Tafsiran: periode guncangan bersamaan dikeluarkan dari jendela pra-perlakuan sebagai pilihan desain. **Mendukung.**

**Q4-d. Lain-lain:**
- Meltzer et al. (2021), hlm 11: membuang tract yang terkena Irene 2011 sebelum Sandy, hasilnya tetap.
- Masiero & Santarossa (2021), hlm 6: mengontrol "concurrent shocks such as floods".
- Keerthiratne & Tol (2018), hlm 9: membuang gelombang pasca-tsunami dan pasca-perang sebagai uji outlier, hasilnya tetap signifikan.

Semua ini diperlakukan sebagai uji ketahanan yang lolos. Tidak ada contoh di mana uji itu gagal lalu klaim tetap dipertahankan.

---

## Q5. PAP, aturan baca, pengujian berganda

- Tidak ada PAP atau aturan baca ex ante di 182 berkas (nol hit).
- Koreksi pengujian berganda dipakai:
  - **Bertinelli et al. (2023)**, hlm 10: "we have 16 hypothesis tests ... the probability that one or more false rejections occur when using a critical value of 0.05 is 1–0.9516 = 55.99% ... computing Anderson (2008)'s sharpened q-values."
  - **Akesaka (2019)**, hlm 5: sharpened q-values (Benjamini et al. 2006; Anderson 2008).
  - **Perdana & Vall Castelló (2025)**, hlm 6: Bonferroni untuk 8 uji.
  - **Bai & Li (2021)**, hlm 9: CFA untuk mengurangi positif palsu.

Tafsiran: folder ini **tidak memberi bukti** untuk atau melawan aturan baca ex ante. Pengoreksian pengujian berganda adalah satu-satunya disiplin inferensi pra-komitmen yang muncul.

---

## R. Rujukan target

Tidak ada berkas di daftar D yang mengutip:
- Wasserstein & Lazar (2016);
- Imbens (2021);
- Amrhein, Greenland & McShane (2019);
- Young (2019);
- Borusyak, Hull & Jaravel (2022);
- Olken (2015);
- Abadie (2020);
- McCloskey & Ziliak.

Hasil grep pada daftar pustaka (nama penulis ditambah tahun):
- **Gillespie et al. (2025)**, hlm 3 dan 22, mengutip **Borusyak, Jaravel & Spiess (2021)** "Revisiting event study designs" (estimator imputasi). Ini bukan BHJ shift-share.
- **Randell et al. (2021)**, hlm 12, mengutip "Gundersen & Ziliak (2015)". Ini J. P. Ziliak (ketahanan pangan), bukan S. T. Ziliak.
- **Bodet et al. (2016)**, hlm 9, mengutip **Abadie, Athey, Imbens & Wooldridge (2014)** "Finite Population Causal Standard Errors" (NBER WP), dalam argumen tentang inferensi frekuentis vs Bayesian (hlm 4).
- **Testa (2021)**, hlm 19, mengutip **Imbens & Wooldridge (2017)** "When should you adjust your standard errors for clustering?"
- Olken lain yang dikutip: Dell, Jones & Olken (2014); Olken (2009, TV/radio Indonesia); Olken (2007); Burgess et al. (2012). Tidak ada Olken (2015).
- Abadie lain: Abadie et al. (2010, 2015) dan Abadie (2021) tentang synthetic control; Abadie (2005).

---

## Ringkasan penilaian terhadap aturan Billy

| Unsur aturan | Bukti yang mendukung | Bukti yang menentang/memperumit |
|---|---|---|
| Klaim kausal butuh desain, bukan hanya p | Osberghaus & Fugger 2022; Abdeljawad & Noy 2025b; Bodet 2016; Cavallo 2013 | Barbhuiya & Chatterjee 2020 (kausalitas dari signifikansi) |
| p RI < 0,05 sebagai gerbang | Kaplan 2025 (kesimpulan diikat ke RI); Belloc 2016; duPont 2015 (RI tak menolak dibaca "not statistically robust") | de Janvry 2016; Timar 2018; Khanal 2022 (estimasi titik tak signifikan tetap ditafsirkan) |
| Tanda sama tanpa peristiwa dominan | Belloc 2016 QJE (tanpa gempa 1117: tanda sama, t = −1,33, klaim dipertahankan sebagai "strong driver"); Lu 2023; Cavallo 2013 (dua peristiwa menggerakkan, klaim umum dicabut) | Boore 2013 (peristiwa dominan bisa yang paling informatif); Barone & Mocetti 2014 (tanda berbeda antargempa = heterogenitas nyata) |
| Tanda sama tanpa periode guncangan bersamaan | Cavallo 2013 (revolusi); Fabling 2023 (GFC); Osberghaus 2022 | Tidak ada contoh tandingan di folder ini |
| Hasil nol dilaporkan dengan daya/selang | Noy 2009; De & Thamarapani 2022; Gibson & Mullins 2020; Dottori 2024; Kocornik-Mina 2020 | Mayoritas praktik: Porcelli & Trezzi 2019; Cavallo 2013; Bechtel & Hainmueller 2011; Trisilia 2024; Callen 2015; Wang & Wang 2023 menulis nol sebagai "tidak ada efek" atau pra-tren sebagai validasi |
