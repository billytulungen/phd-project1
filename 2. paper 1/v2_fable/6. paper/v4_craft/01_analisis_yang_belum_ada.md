# Analyses and citations that v4 would need and that do not exist

Date: 13 November 2026. None of the items below was run or added. Each is something a referee at a top field journal could ask for when reading v4, with the reason. Nothing in `5. output`, the frozen plan or the frozen scripts was touched. Any of the analyses would be outside PAP v3 and would have to be entered in `log_deviasi_v3.md` before it is run.

## A. Analyses

1. **External validation of the outcome.** Compare the PODES mass-fight item with dated event data (ACLED from 2015, SNPK to 2014) for the same villages or subdistricts. Why: the whole paper rests on one yes-or-no item answered by the village head; v4 argues its strengths and weaknesses in words only (Section 4.2). The v1 notes mention an ACLED contrast, but no v3 output exists.
2. **First stage for Lombok, Palu and Cianjur from a source other than the census.** For example official damage counts by village or satellite damage assessments. Why: the first stage is unobserved for three of seven episodes, including the two with the largest contrasts; a referee will ask whether modelled intensity tracks damage there.
3. **Restricted wild cluster bootstrap with jackknifed scores (WCR-S) beside WCR-C.** Why: `publication-bar.md` asks for it with few clusters; `d04_boottest_v3.csv` holds WCR-C only.
4. **Formal comparison with effect sizes in the literature.** Equivalence tests or a table that puts the estimates of De Juan et al. (2020), Kikuta (2019), Amarasinghe et al. (2026), Bai (2023), Garcia Hombrados (2020) and Silverio-Murillo et al. (2024) on the same scale (percent of baseline) next to the interval. Why: v4 says these effects "lie inside the interval" on the strength of two percentages carried from v3; a referee will want the conversion shown and the magnitudes verified against the papers.
5. **The bound in unit-weighted terms.** The "62 additional unit reports" multiplies the equal-weight upper end by the number of treated units. A consistent count needs the treated-unit-weighted baseline and bound (the unit-weighted estimate exists: +1.01 [−8.71; 10.73]; its baseline in the table is the equal-weight one). Why: the economic reading of the bound in Section 6.3 is the paper's headline interpretation.
6. **Sample flow and differential missingness.** A table per episode from units in the footprint, to units after contamination, to units with a non-missing outcome in both waves (1,418 → 1,412 treated), with a test of whether missingness differs by treatment. Why: v4 reports item non-response as an outcome but not attrition from the estimation sample.
7. **Covariate-adjusted estimate.** A doubly robust or reweighted contrast on the 2005 covariates. Why: Table 3 shows standardized differences of −0.41 (multi-ethnic) and 1.10 (hazard zone); the matched and coastal-strata rows address part of this, but no row adjusts for the two large imbalances.
8. **Spillovers by distance.** A contrast of comparison units by distance band from the nearest treated unit, or a "donut" that drops comparison units within a given distance. Why: the displacement test uses the province boundary and has three episodes; distance is the natural margin.
9. **Sensitivity to the assumed first day of the 2005 enumeration.** Why: the day is assumed, and the Nias earthquake of 28 March 2005 is a pre-panel event only under that assumption.
10. **Pandemic interaction.** A test of whether recovery from the 2018 earthquakes interacted with COVID-19 is not possible with the census; it needs monthly conflict data for 2019–2021 in Lombok and Central Sulawesi. Why: the two largest negative contrasts are measured across the pandemic.
11. **Intensive margin.** The number of fights or of deaths per unit (the fight block has counts in some waves) as an outcome. Why: the item cannot distinguish one fight from ten; v4 uses "any death" only.
12. **Power of the first-stage gradient test and of M-D.** `d02_mde_v3.csv` has no first-stage row, and its M-D row is not shown in Appendix Table A9. Why: completeness of the power table.
13. **Passage-scanner sweep.** `/ai-sweep` with the model-scored layer was not run on v4; only a mechanical search for stock filler was done.

## B. Citations that seem to be missing from `references.bib`

None was added, because none could be verified in this pass.

1. Indonesian disaster-management law and the BNPB regulation on housing assistance by damage category. Section 2.2 states that housing assistance depends on an assessment of damage to each house; this sentence needs an official source or should be cut.
2. BPS documentation for PODES (questionnaires and enumerator manuals per wave), now cited only in table notes without a bibliography entry.
3. A reference for the Modified Mercalli scale (USGS).
4. Becker (1968) or a standard reference for the opportunity-cost channel; a contest-theory reference for M-B; the "therapeutic community" literature for M-D.
5. MacKinnon, Nielsen and Webb (2023) for the cluster jackknife (CV3) and for its use with few clusters; Roodman et al. (2019) and Webb for the wild cluster bootstrap and six-point weights.
6. Ding and Li (2019) on the relation between difference-in-differences and the lagged-outcome estimator (background to τ^A).
7. Work on local conflict in Indonesia that uses PODES or SNPK as outcome data, to support the description of communal conflict in Section 2.3.
8. Recent articles from the target journal and close substitutes on disasters and conflict (CLAUDE.md §9.2); a competitor search (`contribution-scout`) was not part of this task.

## C. Statements carried from v3 that were not re-verified here

- The 15 percent (Mexico) and 30 percent (Chile) magnitudes and the one-line summaries of each cited paper in the introduction come from the v3 text.
- The definition of "split off" and "lumped" in the note to Appendix Table A3 (flagged in `G_hasil_v3.md`, item 7).

## Pembaruan 15 November 2026 (sesi endogenitas, A1 masuk naskah)

- Butir A.8 (limpahan menurut jarak): dikerjakan untuk spesifikasi utama A1 (donat pita V, 25 km, 50 km; D11, Tabel A12).
- Butir A.6 (alur sampel dan kosong diferensial): untuk A1 sudah ada (D9 f, g); alur sampel A1 belum ditabelkan di naskah.
- Butir A.13: `/ai-sweep` dijalankan dalam mode mekanis saja (PASSAGE_SCANNER tidak terpasang); lapisan register bermodel BELUM jalan.
- Baru, belum ada: (i) rekentering Borusyak–Hull (rencana di `quality_reports/plans/2026-11-15_rekentering_borusyak_hull.md`); (ii) gambar studi peristiwa A1 berbahasa Inggris untuk naskah (d27/d29 masih berlabel Indonesia); (iii) mekanisme dan heterogenitas pada A1 (sekarang hanya pada desain praregistrasi); (iv) WCR-S untuk A1; (v) sumber resmi BPS tentang cara pengisian formulir nagari/jorong 2011 dan tentang patahan DKI 2008–2011; (vi) Bagian 4.5–4.6 naskah (aturan episode, deskriptif) masih hanya menggambarkan sampel praregistrasi; deskriptif populasi A1 ada di Tabel A14 dan A16 saja.
