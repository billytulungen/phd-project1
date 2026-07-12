# Referee + Replication Audit: "Motive Without Mobilization" (nb2005 native-2005 re-anchor)

**Auditor:** Fable (maximum-rigor referee + data auditor mode)
**Date:** 2026-07-12 (evening; all "fresh" = logs produced after the M1 drop-in at Jul 12 13:58)
**Paper:** `6. paper/main.tex` (2,858 lines, compiled `main.pdf` Jul 12 20:23)
**Method:** every claim below is backed by a named log line, table file, live Stata MCP run, or PDF extraction. Two live Stata runs were executed for this audit (data-integrity + descriptive check; MCP logs `20260712204757.log`, `20260712205218.log`).

---

# (A) VERDICT AND TOP-5 PRIORITIES

**Verdict: NOT SUBMITTABLE in current state — but for a specific, fixable reason.** The design, data infrastructure, and honesty architecture are genuinely strong (the native-2005 data are verified clean; the tables regenerated on Jul 12 are almost all correct; the "Taking Stock" disclosure is model referee-proofing). The problem is that the **prose was written against the pre-re-anchor (hybrid 2003-boundary) results and was only partially updated**: the Results section reports a headline of −0.029*** that its own Table 2 (−0.0117**) contradicts on the same page; roughly 40 distinct numbers in the text are stale; several robustness claims (donut CS, spillover sign, kabupaten significance, wild bootstrap p, clogit ORs, event-study dynamics) are contradicted by the fresh Jul-12 logs; and the paper's two most load-bearing defenses given the weakened 2005 results — **HonestDiD (figures dated May 8/Jun 29)** and the **theft mechanism's clean pre-trend** — are respectively *not recomputed* and *spec-inconsistent* on the fresh data. A referee who checks any two numbers against any two tables will find a contradiction; an AEA data editor would return the package.

The good news: the fresh logs mostly *support* the paper. The estimator consensus (TWFE −0.0194***, SA t₀ −0.0174***, dCdH −0.0173***, windowed RF −0.0085***, CS pooled −0.0117**), the intensity gradient (−0.0067/−0.0193/−0.0299, re-verified post-re-anchor in `M2b_intensity_gradient_p2005.log`), Oster δ = −3.61, Conley 1%, wild-bootstrap honesty, the drop-G6 battery, and the ACLED/SNPK external checks all reproduce. The no-controls theft effect is *stronger* on native 2005 (+0.0704***, clean pre-trend) than the printed +0.0593. The paper does not need a weaker story; it needs the *current* story.

### Top-5 priorities (in order)

1. **Purge the stale-number layer (Section B list).** The Results §5.1 paragraph (main.tex:840–846) must be rewritten from `2. log/08_analysis_csdid_nb2005.log` and Table 2; the pre-trend p-values standardized to the fresh values (composite p=0.71, warga p=0.62 — the recurring "p=0.64" is stale everywhere it appears); the event-study dynamics paragraph (1050–1063) rewritten to the fresh, weaker dynamics; and every item in Section B fixed. This is one focused day of work with the fresh logs open.
2. **Recompute the pre-re-anchor survivors.** HonestDiD (logs Jun 29–Jul 10; figures May 8/Jun 29), randomization inference (input exported Jul 12 16:54 but no post-re-anchor run log), LOCO/LOEO (log Jul 10), low-intensity placebo (Jul 10), displacement (Jul 10), reporting-placebo head-age/sex (Jul 7), diag_g6_nocontrols (Jul 10), dCdH-absorbing (Jul 10), and gotong-royong/worship outcomes (09_mech_direct, Jul 6) were all run on the *hybrid* data. **HonestDiD is the critical one:** with fresh leads Tm2 = +0.022 (p=0.003) and Tm1 = −0.020 (p=0.012) against a pooled ATT of −0.0117, the claim that the identified set "stays bounded away from zero up to M̄ ≈ 1" almost certainly fails on recomputation (M̄=1 permits post-period violations the size of the largest pre-period one, ~0.02 > |ATT|). Recompute, report the true breakdown M̄, and rewrite every M̄≈1 sentence (lines 766, 802, 1120, 1133–35, 1224–27, 1384, 2820–22) around whatever survives — most likely anchored to the SA/dCdH event studies or the drop-G6 estimate (−0.0202***), which can plausibly carry an honest sensitivity claim.
3. **Fix the mechanism-crime table chimera.** `tables/tab_mechanism_crime_nb2005.tex` mixes runs: the theft ATT +0.0593 (0.0151) is the *with-controls* run (`11_export_mechanism_windowed_nb2005.log`, N=142,222) whose **pre-trend FAILS (Pre_avg +0.0971, p=0.01)**, while the table declares "Controls: No", N=189,900, and Pre_avg +0.002 (0.85) — which belong to the *no-controls* run (`12g_mech_theft_p2005.log`: ATT **+0.0704 (0.0111)**, Pre +0.0024 (p=0.85), N=188,168). Rebuild the whole table from one no-controls run (rerun csdid for robbery/assault without controls on native data — currently only theft has a fresh no-controls run), report the with-controls variant as a caveated robustness line, and reconcile the abstract (+5.9pp → +7.0pp under the declared spec) and text (+0.062 at line 1478 vs +0.054 in the table note — both stale).
4. **Reconcile the roads/contact contradiction.** Main text says paved-road access is "essentially flat (+0.4 points, insignificant)" (1330) and "likewise flat" (1628); the fresh covariate log shows paved-road Post_avg = **−0.0474 (p<0.001)** and the appendix covtrends table note calls that fall "direct evidence of physical contact disruption" (2714–15). Both cannot stand. The fresh data support a clean, better story: *passability* is unchanged (rd_pass_any +0.3pp, p=0.42) while the *paved share* falls (−4.7pp***) and *strong signal* falls (−2.2pp**): basic access persists, connection quality degrades. State that once, consistently, in §7.3, §6.3 and the covtrends note.
5. **Defuse the replication booby-trap that caused all of this.** The drop-in kept the legacy variable name `id_parent_2003` holding 2005-vintage values. Any old intermediate keyed on true 2003 codes now merges *silently but wrongly*: the shipped `08_doseresponse_nb2005.do` re-run on Jul 12 merged the stale `3. temp/firstexp_thresholds_nb2005.csv` (Jul 4) and produced different numbers (MMI≥VI TWFE −0.0200, CS −0.0212) than the paper's verified gradient. Rebuild every `firstexp_*.csv` (thresholds Jul 4, loeo Jul 6, lowint Jul 6) from the native panel, and either rename the key to `id_parent_2005` project-wide or add an assertion (e.g., a vintage flag variable checked at every merge). Until then the replication package is not safe to hand to a journal.

**Bottom line on framing (per the author's decision to keep CS primary):** the honest-but-not-self-defeating presentation is (i) CS(2021) as the primary *design*, with its pooled ATT (−0.0117, p=0.034) explicitly framed as the most conservative member of a five-estimator consensus band of −0.9 to −1.9pp; (ii) the robust core up front — estimator consensus, intensity gradient, theft composition (now +7.0pp), Conley 1%, permutation p<0.001, drop-G6 −0.0202***; (iii) the weak points disclosed exactly as "Taking Stock" already does (pooled CS 5%, province WCB p≈0.16, baseline×wave p=0.04, warga aggregate null), defended by the verified doubly-robust either/or property and a *recomputed* HonestDiD. The current draft already has the right architecture; it must simply say the same (fresh) thing everywhere.

---

# (B) NUMBER-CORRECTNESS FINDINGS

Legend: **C** = critical (headline/contradicts own table), **M** = major (wrong number, materially misleading), **m** = minor (rounding/drift/cosmetic). "Fresh" = post-drop-in log (≥ Jul 12 13:58).

### B.1 Verified correct (no action)
| Claim | Where | Fresh source |
|---|---|---|
| CS pooled ATT −0.0117** (0.0055, p=0.034), N=220,575; warga −0.0035 (p=0.45) | Table 2; tab_dropaceh; abstract/intro "1.2pp" | 08_analysis_csdid_nb2005.log:412,315 |
| Pre_avg −0.0020 (p=0.71) composite; −0.0024 (p=0.62) warga | Table 2; main.tex:757–760 | same log:421,324 |
| TWFE −0.0194*** (0.0033), N=225,325; warga −0.0086*** (0.0026) | est-comp, alt-outcome, cluster tables | 08_robust_extra_absorbing:99,238 |
| Windowed RF d6_w1 −0.0085*** (0.0031); DL w2 −0.0325***, w3 +0.0028; w0 −0.0139*** | tab_main_windowed | 06_analysis_main_windowed:170–333 |
| SA t₀ −0.0174*** / warga −0.0072**; t₊₁ −0.0121*** | Table 2 Panel B; conclusion "−1.7***" | 08_analysis_sunab:259–271 |
| dCdH Effect₁ −0.0173*** (0.0041); E₂ −0.0093; E₃ −0.0038; Placebo₁ +0.0087*; joint placebo p=0.148; 3,429 switchers | tab_dcdh; est-comp switching row | 11_export_dcdh_table:214–242 |
| Intensity gradient TWFE −0.0067/−0.0193/−0.0299; treated 11,061/3,503/833; CS≥VII −0.0101 (0.0067) | tab_robust_mmi; §5.3 | **M2b_intensity_gradient_p2005.log:174–237 (post-re-anchor re-verification)** |
| Oster δ(1.3R²)=−3.61; δ(R²max=1)=−0.347; β −0.0194, R²=0.2418, Rmax=0.3144 | §6.2; appendix | 08_oster_absorbing:121–169 |
| Conley basis: β −0.0269 on coordinate subsample, SE 0.0080–0.0095 ⇒ t −2.8..−3.4 | §6.2; appendix | 08_conley_fwl_export:244 + params CSV Jul 12 |
| Wild cluster bootstrap p=0.156 (any) / 0.152 (warga) | tab_robust_cluster note; Taking Stock; appendix 2337–40 | 08_balance_boottest:417,475 |
| Drop-G6 −0.0202***, drop-Aceh −0.0205***, both −0.0238***; warga column; Ns | tab_dropaceh (all cells) | 08_dropaceh_g6 (all RESULT lines) |
| Bad-control table (all 10 cells incl. demo-only −0.0232***, baseline-fixed −0.0103 w/ Pre +0.0103 p=0.007) | tab:badcontrol | 08_badcontrol_baseline RESULT lines |
| Baseline×wave joint lead p=0.0426 (warga p=0.219) | tab:badcontrol note; "p=0.04" claims | 08_baseline_x_wave:414–577 |
| Slope-balance −0.0120** vs −0.0117** | tab:slopebalance | 08_slopebalance:295,374 |
| AltMMI table (mean/max/median/centroid/drop-large rows, TWFE and CS) | tab:altmmi | 08_altmmi_ctrl:181–696 (fresh, native rasters) |
| ACLED table (PODES −0.0371***, any +0.0045**, mob +0.0026*, N=115,818) | tab_robust_acled | 08_acled_mobviolence:142–346 |
| SNPK table (identitas TWFE −0.0765***, CS −0.0824***, Pre p=0.218) | tab_snpk; §App-SNPK | 08_snpk_analysis (kabupaten-level; boundary-independent) |
| Group-ATT appendix table (both panels, all cells: G4 −0.0151, G6 +0.0139***, G7 −0.0343 …) | tab:group_att | 08_analysis_csdid:440–444, 343–347 |
| Mechanism-het table (xPolice −0.0062**, xRoad −0.0014, xDist +0.0007) | tab_mechanism_het | 09_mechanism_het:175–314 |
| Composite decomposition: warga −0.0086***, desa −0.0117*** | main.tex:858–861 | 08_composite_decomp:97–99 |
| signal_strong ATT −0.0218 (p=0.0099), pre-mean 0.688 | §7.3 | 09_mech_mobilization:531,117 |
| light_street +0.0612***, Pre +0.031*** | appendix table | 09_mech_mobilization (light rows) |
| Crosswalk robustness: never-split TWFE −0.0161 (t=−5.58, N=207,116), CS −0.0148 (p=0.001) w/ induced Pre +0.0128; full −0.0112 | App boundary | 08_crosswalk_robust:152–299 |
| clogit any WITH controls OR 0.619, z=−4.49 (= main-text "OR 0.62, z=−4.5") | main.tex:1303 | 08_nonlinear_clogit:239 — **but label it "with controls"** |
| 4.8% pre-treatment rate, N=11,237 pre-treatment cells; 2.5% pooled; 42,299 in-sample villages | abstract, §5.1:880,892 | **Live MCP run this audit: mean=0.0480, N=11,237; pooled 0.0255** |
| Forward-lag placebo table: F1 −0.0101 (t=−1.87), reverses sign dropping G7 (+0.0074) | tab_robust_extra Panel D; 2479–83 | 08_fwdlag_placebo_audit:114–153 |
| Religious polarization interaction −0.0219 (0.0052), t=−4.26 | main.tex:1718 value | exploratory_relig_het:141 — **but see B.3 #28 on clustering** |
| Ethnic polarization "not robust, we do not lean on it" | main.tex:1723 | exploratory_polar_het (interaction t≈−1.4; split flips) ✓ honest |

### B.2 CRITICAL discrepancies (paper contradicts fresh log and/or its own table)

| # | Location (file:line) | Paper says | Correct (fresh source) | Sev |
|---|---|---|---|---|
| 1 | main.tex:840–841 | CS composite ATT "−0.029*** (SE 0.009, z=−3.31, N=223,026)" | **−0.0117** (0.0055, z=−2.12, p=0.034, N=220,575)** — its own Table 2, 08_analysis_csdid:412. The −0.029 is the pre-re-anchor hybrid value | C |
| 2 | main.tex:841–843 | warga "−0.012 (SE 0.008, p=0.11)"; "CS dynamic t₊₁ = −0.023***" | warga −0.0035 (0.0046, p=0.45); warga Tp1 = −0.0096** (p=0.027). Same paragraph later says p=0.45 — self-contradiction | C |
| 3 | main.tex:844 | pre-trend "(p=0.64 and 0.71)" | p=0.71 (composite) and 0.62 (warga). The stale p=0.64 recurs at :172, :797, :1050, :1074, :1123, :1770 → all become 0.71 | C |
| 4 | main.tex:845–847 | SA "t₀ = −0.024*** composite; −0.014*** definition-consistent" | −0.0174*** and −0.0072** (08_analysis_sunab:263,230; Table 2 Panel B) | C |
| 5 | main.tex:1050–1059 + fig caption 1074–78 | Tm2 +0.031 (p=0.015); Tm1 −0.025 (p=0.041); "Post-treatment ATTs (Tp0–Tp4) consistently negative, range −0.017 to −0.041"; caption N=223,026 | Tm2 **+0.0223 (p=0.003)**; Tm1 **−0.0198 (p=0.012)**; post: Tp0 −0.0131 (p=0.23), Tp1 −0.0184 (p=0.001), **Tp2 +0.0010 (p=0.87)**, Tp3 −0.0102 (p=0.25), Tp4 −0.0157 (p=0.10); N=220,575 (08_analysis_csdid:423–431). "Consistently negative" and "significant from t₁ onward" (:921) are both false on fresh data | C |
| 6 | main.tex:919–921, 1059–1061, 166, abstract:91–92 | "negative throughout … significant from one wave after onset (t₁) onward"; "no decay for more than a decade"; "persists for over a decade" | Only Tp1 is individually significant; Tp2 ≈ 0 (positive); Tp4 p=0.10. Rewrite persistence as: negative at every horizon except a near-zero t+2, individually significant at t+1, jointly no evidence of reversal — and lean on the dCdH E₁>E₂>E₃ decay profile and calendar-ATT evidence instead of "no decay" | C |
| 7 | main.tex:1201–1203 | province wild bootstrap "p = 0.081 composite, p = 0.011 warga … we report both" | **p = 0.156 and 0.152** (08_balance_boottest:417,475). Direct contradiction with Taking Stock (:1393) and appendix (:2337–39), which are correct | C |
| 8 | main.tex:2341–2345 | "conflict_any clears the 10 percent threshold … warga remains significant at 5 percent" (province level) | Contradicts p=0.156/0.152 stated two sentences earlier. Delete the sentence; neither outcome is significant under province-level inference | C |
| 9 | main.tex:1247–1250 | "both outcomes significant at 1 percent under kabupaten clustering, with province retaining conflict_any at 10 percent and conflict_warga at 5 percent" | Kabupaten: 5% both (t = −2.27 any, −2.01 warga); province: neither (t = −1.64, −1.54) — 08_robust_extra_absorbing:143–348 & tab_robust_cluster | C |
| 10 | main.tex:1267 | donut CS "−0.0317*** with a clean pre-trend" | **−0.0123 (p=0.17), Pre_avg −0.0139 (p=0.064)** — 08_sutva_estimate Part 2b. Appendix :2456 has the right estimate but also calls the pre-trend "clean"; at p=0.064 it is marginal — disclose | C |
| 11 | main.tex:1263–1266 | "where the spillover coefficient is itself significant it shares the sign of the direct effect, so any contamination biases the estimate toward zero" | No spillover coefficient is significant, and all are **positive** (+0.0059/+0.0109/+0.0143, all p>0.10) — 08_sutva_estimate:194–290. Appendix :2449–51 is correct; make main text match it | C |
| 12 | main.tex:946–949 | DL "null in the exposure window itself (−0.0009, SE 0.0065), reaches −0.0425*** (0.0053) two windows later" | Contemporaneous −0.0139*** (0.0049) — significant, not null; w2 = −0.0325*** (0.0048) — 06_analysis_main_windowed:332, 211, and the paper's own tab_main_windowed. The "mass fighting responds with a delay" narrative must be rewritten: the fresh pattern is immediate-and-building (w0 −0.014, w1 −0.009, w2 −0.032, w3 ≈ 0) | C |
| 13 | tables/tab_mechanism_crime_nb2005.tex + main.tex:94,1447,1478 | Theft +0.0593 (0.0151), "Controls: No", N=189,900, Pre_avg +0.002 (0.85); robbery/assault "clean"; text "+0.062 with controls"; note "+0.054***" | Chimera (see Priority 3). Fresh no-controls: **+0.0704 (0.0111), Pre +0.0024 (p=0.85), N=188,168** (12g_mech_theft:240–241). Fresh with-controls: +0.0593 (0.0151) but **Pre +0.0971 (p=0.01) FAILS**; robbery with-controls Pre +0.0579 (p=0.00) FAILS (11_export_mechanism:142–147). Rebuild single-spec; update abstract 5.9pp accordingly | C |
| 14 | est-comp table (tables/tab_estimator_comparison.tex), row "dCdH Effect₁ (absorbing) −0.0173 (0.0041), N=270,242" | — | Duplicates the *switching* estimate with the *SA sample's* N. The genuine absorbing dCdH (08_dcdh_absorbing, Jul 10 — pre-re-anchor) was −0.0139 (0.0035), N=227,131, 2,928 switchers. Re-estimate post-re-anchor or drop the row (and fix "seven estimates" in :984–992, fig caption :999–1009) | C |
| 15 | Lines 766, 802, 1120, 1133–35, 1224–27, 1373–74, 1384, 2820–22 + figs | HonestDiD: "sign robust up to M̄ ≈ 1" (RM and SD) | **Unverified post-re-anchor and likely false.** Figures dated May 8 (CS) / Jun 29 (dCdH); logs Jun 29–Jul 10, all pre-drop-in, computed for the old −0.029-era estimates. With fresh Tm2 +0.022 vs pooled ATT −0.0117, RM breakdown at M̄=1 is implausible. Recompute and rewrite | C |

### B.3 Major stale numbers / unverified-post-re-anchor items

| # | Location | Paper says | Correct / status | Sev |
|---|---|---|---|---|
| 16 | main.tex:452–453 | N = 228,750 (TWFE) and 223,026 (CS) | **225,325** and **220,575** (fresh logs; the flagged 228,750 legacy pattern) | M |
| 17 | main.tex:168–169, 1772 | dCdH fresh-exposure "−2.1 points" / "−2.1*** pp" | **−1.7** (Effect₁ −0.0173) | M |
| 18 | main.tex:650–651 | "the two agree … (−0.027 versus −0.021)" | Stale pair. Use TWFE absorbing −0.019 vs episodic −0.017 (or CS −0.012 vs dCdH −0.017 with adjusted wording) | M |
| 19 | main.tex:925–926 | "concentrated in the large Padang 2009 cohort (G4, −3.2***)" | G4 = −0.0151 (p=0.069); the largest is G7 −0.0343 (p=0.090); no cohort is *** with controls (08_analysis_csdid:440–444). Rewrite the cohort-heterogeneity paragraph | M |
| 20 | main.tex:909–910 | "2018 Lombok–Palu cohort shows the largest cohort ATT (−5.1 points)" | That cohort (G7, treated 2021) = **−3.4 points, p=0.09** | M |
| 21 | main.tex:916–917 & 669–670 vs tab:group_att | "estimable for G4, G5, G7, G8 under the control specification"; "all six cohorts reported without controls in Appendix Table" | Fresh: G4–G8 (five cohorts, **including G6**) estimable with controls; the appendix table *is* the with-controls one. Align text to table | M |
| 22 | main.tex:928–931 | no-controls: "five of six cohort ATTs negative, cohort-share-weighted average −2.1***"; G6 "633 of 736 villages in Aceh", pre-rate "0.16 percent" | Source (diag_g6_nocontrols, Jul 10) is pre-re-anchor. Fresh map log gives G6 modal-event Pidie Jaya with **591** villages; counts changed. Re-run the no-controls group diagnostics on native data before keeping any of these numbers | M |
| 23 | main.tex:963–964; fig caption 2172 | Bacon: 96.9% / 3.1% | **96.2% / 3.8%** (08_bacon_absorbing:158–161: Never_v_timing weight 0.9619) | M |
| 24 | main.tex:1149 | never-treated-dropped ATT "−0.038, p = 0.007" | **−0.0346, p = 0.013** (08_notyet_only:279); warga −0.0193 (p=0.115); Tm1 −0.0058 (p=0.78) ✓ direction of claim survives | M |
| 25 | main.tex:1116–1118 | "stable in magnitude across control sets, from −0.019 with no covariates to −0.029 with the full lagged set, so the covariates … remove a selection-driven pre-trend without creating the effect" | Now backwards: no-controls ≈ −0.019***, full controls **−0.0117**. Controls *shrink* the point estimate and de-noise the pre-trend. Restate stability via the bad-control table range (−0.0103 to −0.0232, all negative, all ≤5%) | M |
| 26 | main.tex:2328 vs 1200 | "eight placebo standard deviations" (appendix) vs "five" (main) | −0.0112/0.0025 ≈ 4.5 ⇒ "roughly five". Also: no post-re-anchor RI run log exists (perm_input_nb2005.csv exported Jul 12 16:54; python run not logged) — re-run and archive output | M |
| 27 | main.tex:2526–2536 | clogit appendix: OR 0.50 (z=−6.7, N=39,529, 5,647 villages); with controls 0.43; warga 0.56/0.47 (z −4.5/−4.7); Poisson IRR 0.53 (z −6.4) | Fresh (08_nonlinear_clogit RESULT lines): any no-ctrl **OR 0.750 (z=−3.14, N=38,871, 5,553 villages)**; ctrl **OR 0.619 (z=−4.49)**; warga **0.933 (z=−0.62, null!)** no-ctrl, 0.741 (z=−2.24) ctrl; Poisson **IRR 0.789 (z=−2.87)**. "Roughly halves the odds" no longer true; the warga no-controls null must be disclosed | M |
| 28 | main.tex:1718–19 | religious-polarization interaction "kabupaten-clustered" | Fresh run clusters at **village** (exploratory_relig_het:117: `vce(cluster village_code)`). Either fix the text or (better, since the moderator varies at kabupaten level — Moulton) re-run kabupaten-clustered and report that t | M |
| 29 | main.tex:1738 | ACLED overlap: PODES falls "−4.3*** pp" | **−3.7** (−0.0371, 08_acled_mobviolence:346; the paper's own table says −0.0371) | M |
| 30 | main.tex:1626–1629 | roads: "four-wheel (−0.1 points, p=0.80); year-round (−0.7 points, p=0.22)" | Fresh: rd_pass_any **+0.3pp (p=0.42)**; rd_pass_allyr −0.6pp (p=0.30) (09_mech_mobilization:375,443). Nulls survive; numbers stale | M |
| 31 | Appendix mobil. table :2617 | "No mobile signal +0.0127** (0.0057), p=0.026, Pre +0.032" | Fresh: **−0.0038 (p=0.52), Pre +0.0227 (p<0.001)** — sign flipped (09_mech_mobilization signal_none rows). Rebuild row (its "don't interpret" conclusion survives) | M |
| 32 | tab:covtrends (2696–2703) + text 1317–18, 1330–34 | Whole covariate table stale; "internet, schools, police posts show none"; police "−1.5pp, p<0.001"; road "+0.4 flat" | Fresh (08_covariate_pretrends): ln pop Pre +0.047***/Post **+0.160***; ln hh +0.047/+0.171***; elec +0.0059 (0.094)/+0.0207***; road +0.0188 (0.001)/**−0.0474***\*; internet Pre **−0.0083 (p=0.026) FAILS**; police Pre −0.0033 (0.37)/Post −0.0123 (0.030) ⇒ "−1.2pp, p=0.03"; health −0.0584***/+0.0013; schools +0.0048/+0.0757 (0.032). Rebuild table and the three dependent text claims; see Priority 4 | M |
| 33 | tab_balance + main.tex:824–827 | balance cells; "largest 0.145 (health) and −0.128 (distance)"; note "n = 2,928" | Fresh (08_balance_boottest BAL lines): conflict 0.0288/0.0239 (nd 0.031); pop 3,026/3,304 (**nd −0.069, sign flip — treated villages are now *smaller***); largest nd **0.147 (health)** and **−0.094 (electricity)**; N treated **3,503**, never 35,103. Rebuild table + prose. Consequence: the "earthquakes strike the denser … parts of the hazard zone" narrative (:151, :881, :1317) is contradicted in levels; keep only the *faster-growing* (pre-trend) version, which is verified | M |
| 34 | tab:descriptive (584–612) + :562 | MMI lag means 1.941/1.988/1.955, maxima 8.2/8.3/8.5; Panel D (pop 1,774.8, hh 468.4); "0.4 percent … MMI≥VI in prior wave"; note mentions "2002 field wave" | Live MCP this audit: L1/L2/L3 mmi = **1.924/1.969/1.785**, maxima 7.93/8.34/8.48; L1_D_mmi6 = 0.0058 ⇒ "0.6 percent"; Panel D means look pre-collapse-era (2005-wave parent-level pop is ~3.3k, so a pooled lagged mean of 1,775 is not credible) — regenerate the whole table from the native file; drop the 2002-wave note (not in sample) | M |
| 35 | tab_loco (all cells) + main.tex:1180–91, 2283–2315 | LOCO/LOEO range −0.014..−0.025, benchmark −0.0187, event village counts (Padang 959 etc.); table note "with-controls headline ATT is −0.029***" | Log is Jul 10 (pre-re-anchor); input firstexp_loeo.csv Jul 6. Unverified on native data (fresh map attribution: Padang 796, Lombok 328, Cianjur 143). Re-run; and fix the table note's stale −0.029*** → −0.0117** | M |
| 36 | main.tex:1206–08, 2347–2362 | low-intensity −0.0115 (p<0.001); "smaller than the MMI≥VI effect (−0.027) and MMI≥VII (−0.031)"; "consistent … with the negative spatial spillover (−0.016)" | Log Jul 10 pre-re-anchor + stale firstexp_lowint.csv; comparators −0.027/−0.031 match no printed gradient; the "negative spillover −0.016" no longer exists (fresh spillovers positive, n.s.). Re-run and rewrite | M |
| 37 | main.tex:1163–1176 (displacement) | log-pop +0.014 (t=2.6)/+0.035 (t=3.3); hh +0.019 (t=3.4); conditional −0.030 (0.012) | 08_displacement log Jul 10 = pre-re-anchor; unverified. (Fresh csdid covtrends Post ln-pop +0.16 is a different estimator but suggests magnitudes will change.) Re-run | M |
| 38 | tab:placebo_admin (2106–2144) | head-age/sex placebos; conflict −0.0190 (t=−6.6); N=224,551; note "2003-parent boundaries" | 08_placebo_reporting log Jul 7 = pre-re-anchor. Re-run on native data; fix boundary wording. This is a headline falsification test — it must be current | M |
| 39 | main.tex:1645–1650 | gotong royong, worship venues, Karang Taruna "statistically unchanged … each with a clean pre-trend" | Karang Taruna verified fresh (ATT +0.0072, p=0.54; Pre p=0.16 — 09_mech_socialcapital:488–500). Gotong royong & worship venues come from 09_mech_direct (Jul 6, pre-re-anchor) — re-run | M |
| 40 | main.tex:1126 | dCdH joint placebo "does not reject (p = 0.10)" | p = **0.148** (11_export_dcdh:239) | m |
| 41 | main.tex:1271 & 2474 | forward lag "t = −1.79"; "one-third the magnitude" | t = **−1.87**; ratio −0.0101/−0.0241 ≈ **two-fifths** (the table itself is correct) | m |
| 42 | main.tex:861–863 | ethnic subtype "−0.0010, base rate 0.08 percent" | −0.0005, base 0.07% (08_composite_decomp:100) | m |
| 43 | main.tex:1693 | road interaction "−0.0015" | −0.0014 (its own table/log) | m |
| 44 | tab_robust_cluster cells | warga −0.0085 (t −3.29); prov SE 0.0117 (t −1.65) | Fresh: −0.0086 (t −3.31); SE 0.0118 (t −1.64). Regenerate table from Jul-12 log | m |
| 45 | main.tex:2336 | "province-level clustering (18 clusters)" | **28 clusters** (log's own regression output :373; the "18" is a stale hard-coded header string in the do-file — fix there too) | m |
| 46 | main.tex:2398–2401 | altMMI appendix prose: "CS(2021) ATT from −0.016 to −0.019, all significant at the 1 percent level" | Contradicts its own table: CS range −0.0084 (n.s.) to −0.0117**; TWFE −0.0158..−0.0201. Main-text version (:1244–45) is correct — copy it | M |
| 47 | main.tex:508–513 (map caption) | "constant 2003 boundary polygon … 37,845 villages … 30,971" | Constant **2005** polygons; **42,299** in-sample; 30,445 outside (72,744 total) — maps_2005_run.out:2–3 | M |
| 48 | main.tex:2006–07; 2135; 2233 | "constant 2003-parent boundaries" (appendix boundary §); placebo note "2003-parent"; "first two digits of id_parent_2003" | All → 2005; and remove the raw variable name from the table note (manuscript-hygiene rule) | M |
| 49 | main.tex:1052–56 vs 1127–31 vs 1149–51 | "the definition-consistent warga … leads are individually clean"; "(3) the Sun–Abraham leads are individually insignificant (Tm3 p=0.78, Tm2 p=0.53), as are the CS leads for the definition-consistent outcome" | Fresh: warga Tm2 **+0.0120 (p=0.047) — significant**; Tm1 −0.0114 (p=0.084); SA Tm3 p=0.21, Tm2 p=**0.079** (marginal; the SA table row +0.0097 should carry a 10% star under the paper's own convention). The "warga leads are clean" defense is no longer available; rebuild the mean-reversion rebuttal around (i) the not-yet-treated-only estimate (fresh −0.0346, p=0.013, Tm1 ≈ 0), (ii) opposite-signed leads cancelling, (iii) recomputed HonestDiD | C |
| 50 | Appendix soc-cap §2634–47 | "sports-activity group … in each case the aggregate pre-treatment mean is itself significant" | sport_any Pre_avg p = **0.139** — not significant (its own table says 0.139). Misclassified: sport_any (−0.0132**, clean-ish PT) is arguably *supportive* organizational-capacity evidence being buried on incorrect grounds. Either justify exclusion differently (questionnaire item-count break) or promote with caution | M |
| 51 | 5. output/figures | fig_eventstudy_dcdh_nb2005.pdf (May 12), 4× fig_honestdid_*_nb2005.pdf (May 8/Jun 29) still \included | Regenerate post-re-anchor (all other included figures are Jul 12) | C |

---

# (C) DATA & MAPS = 2005 — **PASS**, with wording/hygiene caveats

**Canonical analysis file** `4. cleandata/podes_mmi_native_b2005.dta` (Jul 12 13:58) — verified by live Stata run this audit:
- 432,796 obs = **61,828 villages × 7 waves** (2005–2024; no 2002 wave). in_sample==1: **296,093 = 42,299 villages × 7, exactly balanced** (every village has 7 waves).
- Variable labels confirm the re-anchor: `id_parent_2003` = "Stable harmonized (**native 2005**) village boundary [legacy name]"; `in_sample` = "KRB Medium/High at **native 2005 boundaries** (PVMBG 2010; DIRECT id_parent_2005)"; all MMI lags labeled "native 2005 bdry".
- Live re-verification of the paper's anchor magnitudes on this file: ever-treated pre-treatment conflict mean **0.0480 (N = 11,237 cells)**; pooled in-sample mean **0.0255**. The abstract's "quarter of 4.8 percent" chain is genuine on native-2005 data.

**Clean panel** `4. cleandata/podes_mmi_p2005_b2005.dta` (Jul 11 20:07): 432,796 obs; key `id_parent_2005` exists with **61,828 distinct values**; in_sample 296,093. PASS.

**Backups:** `podes_mmi_native_b2005_B2003BAK.dta` and `firstexp_windowed_nb2005_B2003BAK.dta` present (Jul 12 13:58). PASS.

**Maps/figures:** `1. dofiles/gis/10_maps_timeline_nb2005.py:59` reads `3. temp/peta_desa_2005.gpkg` (built Jul 2); run log `maps_2005_run.out` (Jul 12 17:55–56) reports 72,744 polygons, 42,299 in-sample, cohort modal events (Yogyakarta 304, Padang 796, Aceh Singkil 85, Pidie Jaya 591, Lombok 328, Cianjur 143); `fig_map_sample_nb2005.pdf`, `fig_map_treated_nb2005.pdf`, `fig_timeline_cohorts_nb2005.pdf` regenerated Jul 12 17:56 in **both** `5. output/figures/` (the `\graphicspath` source) and `6. paper/figures/`. PASS.

**Caveats (must fix):**
1. Map *captions* still say "constant 2003 boundary polygon" with 2003-era counts 37,845/30,971 (B.3 #47); script docstring line 19 still says 2003.
2. Stale figures still included: eventstudy_dcdh (May 12), all four HonestDiD PDFs (May 8/Jun 29) (B.3 #51).
3. **Live replication hazard:** the legacy key name with changed values means every pre-drop-in intermediate silently mis-merges. Demonstrated: the Jul-12 re-run of `08_doseresponse_nb2005.do` merged the Jul-4 `firstexp_thresholds_nb2005.csv` and produced MMI≥VI TWFE −0.0200 / CS −0.0212 (N=226,718/220,217) instead of the verified −0.0193/−0.0117. The verified gradient instead comes from `M2b_intensity_gradient_p2005.log` (Jul 12 17:19). Rebuild `firstexp_thresholds/loeo/lowint_nb2005.csv` from the native panel and add key-vintage assertions; note the CS-at-MMI≥V table cell (−0.0070**) has no post-re-anchor source yet.

---

# (D) ARGUMENT AUDIT (section by section)

### Title / Abstract
- Framing is strong and Bellemare-compliant: mechanism-in-title, magnitudes and the treated-base benchmark in the abstract, honest closing list of checks.
- **Overclaims to trim:** "an effect that persists for over a decade" — fresh dynamics show only Tp1 individually significant and Tp2 ≈ 0 (B.2 #5–6). Replace with "and shows no evidence of reversal over the following decade." "Survives … HonestDiD sensitivity" cannot stay until recomputed (Priority 2). "Theft rises by 5.9 percentage points" must match the rebuilt crime table (likely 7.0pp).
- "roughly a quarter of the 4.8 percent pre-treatment rate" — verified live; keep.

### 1. Introduction
- Question, design, data, magnitude, and mechanism all stated early: excellent. The "why it matters" paragraph earns its place.
- Fix: dCdH "−2.1 points" (:168), "p = 0.64" (:172). The sentence "the aggregate pre-trend does not reject (p = 0.64), and no single check carries the claim" is exactly the right posture — keep it with p = 0.71.
- "first village-level causal estimate of the earthquake–conflict relationship for Indonesia" — defensible (Yudhistira et al. 2021 is IT→conflict; Bai & Li 2021 is social capital); keep but be ready to defend against Kirchberger-adjacent work in a referee round.

### 2. Conceptual Framework
- The production function (Eq. 1) genuinely generates the five predictions, and prediction 2 (composition of disorder) is the paper's intellectual core. Good.
- **Prediction 3 is now the weak joint:** "capacity inputs observably degraded, monitoring S should rise." Fresh evidence: police posts *fall* (−1.2pp, p=0.03), street lighting *rises* but fails PT, road passability flat, paved share falls, signal falls. The paper already concedes S is "least directly measured" (:1592–94) — good — but §2 still predicts "indicators of monitoring and state presence (S) should rise (Section 7.3)" (:369–370) and Section 7.3 never shows that. Either soften the prediction ("S rises through temporary external presence PODES cannot record; the durable village-level proxy, police posts, if anything falls") in §2, or drop S from the tested-predictions list and treat it as acknowledged-untested (the CLAUDE.md rule: do not list predictions that are not tested).
- Contact-disruption paragraph cites Bai & Li (2021) and Cassar et al. (2017) as countervailing social-capital evidence and then explains why the PODES proxies don't show it — this is careful and should survive review.

### 3. Data and Measurement
- The PODES-credibility paragraph (census, respondent, what-it-misses) is textbook. Keep.
- Fix the stale Ns (:452–53), map captions, the descriptive table (B.3 #34), and "0.4 percent" → 0.6.
- The "definition change at 2008" is handled honestly (composite vs warga + decomposition). But note the new tension: the fresh warga aggregate is a null (−0.0035, p=0.45) *and* its Tm2 lead is significant (p=0.047), so warga can no longer serve as *both* the definition-consistency check *and* the clean-pre-trend witness. Recommended repositioning: warga's job is definition consistency (its TWFE −0.0086*** and SA t₀ −0.0072** deliver that); the clean-leads job passes to Sun–Abraham (with the honest note that its Tm2 p=0.079) and the recomputed HonestDiD.

### 4. Empirical Framework
- dripw/notyet description and the doubly-robust either/or sentence are correct (verified against the SZ2020 PDF — see E).
- "Why absorbing treatment?" is a model paragraph, but its numbers (−0.027 vs −0.021) are stale (B.3 #18).
- "Cohort composition" paragraph contradicts the appendix table (B.3 #21).
- The "time-variable correction" paragraph narrates an internal coding bug ("this was an error in an earlier specification") — this is replication-README material, not paper material. Cut to a footnote.
- Balance: rebuild from fresh log; note the treated-smaller-population flip (B.3 #33) and adjust the "denser" narrative everywhere.

### 5. Results
- **§5.1 is the single worst section for correctness** (B.2 #1–6): its prose describes the pre-re-anchor results while Table 2 shows the current ones. After the rewrite, the paragraph should read: composite ATT −0.0117 (p=0.034); warga −0.0035 (p=0.45) with the significance concentrated in TWFE/SA margins; SA t₀ −0.0174***/−0.0072**; pre-trends p=0.71/0.62.
- Economic-magnitude ¶: the CI-honesty sentence ("wide, approaching zero at its conservative end … best read as evidence of a sizeable average reduction measured with modest precision") is exactly the right register — keep verbatim. The "2-in-5 chance over a decade" sentence is arithmetic garnish resting on an independence assumption across years applied to a 12-month recall measure observed triennially; recommend cutting (saves defending it).
- Cohort-heterogeneity ¶: rebuild around the fresh group table (G4 −0.015*, G7 −0.034*, G6 +0.014***); the honest statement is that *no single cohort is individually strong with controls but five of five estimable point estimates except G6 are negative*, and precision comes from pooling — that is a fine, honest message and consistent with the LOCO exercise (once re-run).
- §5.2: rewrite the distributed-lag story to the fresh immediate-and-building pattern (B.2 #12); the "timing artifact" contribution (calendar vs window alignment) survives and is genuinely valuable — keep it.
- §5.3 intensity gradient: verified post-re-anchor; keep. The explicit CS-VII divergence note is good practice.
- §5.4 event study: rewrite to fresh dynamics; the disclosure posture ("not a perfectly clean visual pass") is right, but the *content* of the disclosure must be the fresh leads, and the persistence claim must be weakened (B.2 #5–6).

### 6. Robustness
- The organizing principle (each check answers a named threat) is exactly right, and there is no decorative robustness — every exercise maps to a threat. The problem is execution drift: main text §6 and its own appendix disagree on the donut (−0.0317*** vs −0.0123 n.s.), the spillover sign, kabupaten/province significance, and the bootstrap p (B.2 #7–11). **Rule for the fix: the appendix + "Taking Stock" are (mostly) the fresh truth; rewrite main-text §6 from them, not vice versa.**
- Mean-reversion rebuttal (:1137–1156): fact 2 survives fresh (not-yet-only ATT −0.0346, p=0.013, Tm1 ≈ 0); fact 3 ("warga leads individually clean") is dead (B.3 #49); replace with the SA leads (with honest p=0.079) and recomputed HonestDiD.
- "Taking Stock" (:1379–1404) is the best-written page in the paper and — after updating warga TWFE −0.0086***/SA −0.0072** and confirming p≈0.15 — should become the template the rest of §6 is squared against.

### 7. Mechanisms
- The discrimination logic (collective vs individual × economic vs violent) is the paper's contribution-defining move and reads beautifully. Three execution problems:
  1. The crime table chimera (Priority 3) — must be one spec; the no-controls rebuild makes the result *stronger* (+7.0pp).
  2. The road/contact contradiction (Priority 4).
  3. The with-controls theft PT failure (p=0.01) must either be explained (control availability drops the 2005 base wave, mechanically shortening the pre-period) or disclosed; do not leave it discoverable-but-unmentioned.
- The four-fact reporting-artifact defense + head-age/sex falsification is excellent referee-proofing — but the falsification table is pre-re-anchor (B.3 #38); re-run before anyone else notices.
- §7.4 heterogeneity: the religious-polarization result is fresh and strong, but the clustering description is wrong (B.3 #28) and — because the moderator is kabupaten-level — kabupaten clustering is the *econometrically correct* choice; re-run and accept whatever t emerges. The honest handling of ethnic polarization ("not robust and we do not lean on it") is verified by the fresh logs (split-sample flips) — keep.
- The buried sport_any result (B.3 #50): a −1.3pp** decline in villages having any active sports group, with a passing pre-trend, is direct evidence on the assembly/organizational margin — currently misfiled under "failed pre-trends." Either promote (with the item-count-break caveat) or fix the misclassification text.

### 8 (§7.5). External Event-Data Comparison
- The event-level ACLED coding table is a genuinely persuasive piece of referee-proofing; keep it prominent. Fix −4.3 → −3.7 (B.3 #29). SNPK panel is verified and honestly framed (identitas negative w/ clean PT; broad aggregate null; vigilante subcategory unusable) — keep as is.
- Structural: `\subsection{External Event-Data Comparison}` sits inside Section 7 but is labeled `sec:external` and referenced in the roadmap as a "Section." Promote to `\section` (it is a distinct evidentiary source, not a mechanism) or fix the roadmap wording.

### 9. Conclusion
- Correct register throughout; the external-validity paragraph (what travels: the production-function logic, not the sign) is the right way to end. Fix: p=0.64 → 0.71 (:1770); dCdH −2.1 → −1.7 (:1772); soften "persists for more than a decade" to match fresh dynamics; the "quarter of the 4.8 percent" is verified.
- The two policy implications are appropriately modest and flagged as bounded by the design — compliant with the conclusion standard.

### Cross-cutting prose issues
- The "why the analysis begins in 2005 / v1703 vs r1202a" explanation appears three times nearly verbatim (:1013–1024, :1936–1954, :2005–2017). Keep the Results version (or move to Data), delete the other two.
- Table notes still reference raw variable names (`id_parent_2003`, `L_rd_asph`, `r502a/b`) contrary to the project's manuscript-hygiene rule.
- The appendix "Event Study Figures" section is unnumbered-labelless and includes the stale dCdH figure.

---

# (E) LITERATURE AUDIT

### The five commissioned checks

**(a) Sant'Anna–Zhao (2020) doubly-robust claim — CORRECT.** Verified against the PDF (`0. literature/Sant_Anna et al. (2020)…`): abstract and §2.2 state the estimators are "consistent if either (but not necessarily both) a propensity score or outcome regression working models are correctly specified." The paper's rendering at main.tex:748–753 ("identifies the ATT under conditional parallel trends if either the outcome-regression working model or the propensity-score model is correctly specified, not necessarily both") is faithful. One refinement a picky referee may raise: double robustness protects against *misspecification of one nuisance model*, not against failure of conditional parallel trends itself — the paper's own framing mostly respects this, but the sentence at :1370–72 ("consistent if either … model is correct") is deployed as a response to the PT-test rejection; make explicit that the DR property addresses the *functional-form/conditioning* channel of that rejection, while HonestDiD addresses the assumption itself.

**(b) Rambachan–Roth (2023) — framing CORRECT, computation STALE.** The paper frames HonestDiD as bounding how much residual PT violation the result can absorb, correctly distinguishes Δ^RM (M̄) and Δ^SD (M), and correctly uses it as the response to the p=0.04 baseline×wave rejection. But every HonestDiD artifact predates the re-anchor (figures May 8/Jun 29; logs Jun 29–Jul 10) and was computed for the −0.029-era estimates. See Priority 2: with the fresh lead structure, "M̄ ≈ 1" is very unlikely to survive; report the recomputed breakdown value honestly (e.g., "the sign is identified for M̄ up to X̄"), and if X̄ is small, shift weight to the drop-G6 estimate or SA event study for the sensitivity claim.

**(c) Roth–Sant'Anna (2023, ECMA) functional form — CORRECT.** Used at :1299–1301 to motivate the conditional logit ("parallel trends need not survive the change of functional form") — an accurate, appropriately modest use of their insensitivity result.

**(d) SZ (2020) Remark 1 for TWFE — CORRECT and page-accurate.** Verified from the PDF: Remark 1 states the TWFE specification "implicitly imposes … (i) homogeneous (in X) treatment effects, and (ii) … rules out X-specific trends in both treated and comparison groups." The paper's sentence at :753–756 tracks this almost verbatim and correctly deploys it as a reason CS(2021) is primary. Keep the `[Remark~1]` locator — referees appreciate it.

**(e) Missing/incorrect DiD citations:**
- **Bertrand, Duflo & Mullainathan (2004) — MISSING from references.bib** (grep count: 0), despite the PDF sitting in `0. literature/`. The paper runs 7-wave DiD on serially correlated binary outcomes and discusses clustered inference at length; BDM is the canonical citation. Add at :687–688 (clustering discussion) alongside Abadie et al. (2023).
- de Chaisemartin & D'Haultfœuille (2020, AER) — the negative-weights companion to Goodman-Bacon; optional but natural next to `goodman_bacon2021` at :962–967. Sun–Abraham, Bacon, dCdH-2024, Roth et al. (2023) are all present and correctly used.
- The phrase "eliminating the always-control problem \citep{callaway_santanna2021}" (:201–202) — CS(2021) do not use this term; the KRB restriction is really an overlap/comparability argument. Reword ("ensuring all comparison villages face non-trivial earthquake risk, so the not-yet-treated comparison is drawn from the same risk set") and keep the citation for the estimator, not the phrase.

### Substantive citation checks (all read against PDFs/bib)

| Citation | Use in paper | Verdict |
|---|---|---|
| `bai2023` = Bai, "Shaking Legitimacy" (EJ 2023) | Minor shaking → legitimacy loss → *more* conflict in historical China; used as the sign-flipped comparator and for the felt-band contrast (:219–221, 1211–14, 1416–19, 1823–25) | **Correct and well-deployed** — the felt-shaking-band contrast with Bai's identification is a genuinely sharp touch |
| `kirchberger2017` (JDE, "Natural Disasters and Labor Markets") | ":306–307 — '\citet{kirchberger2017} finds some support for this [opportunity-cost/conflict prediction] in cross-sectional seismic data'" | **MIS-CITATION.** Verified from the PDF: Kirchberger studies *labor markets* after the 2006 Yogyakarta quake and finds **positive wage growth** (labor reallocation into construction). It is not a conflict paper and its finding cuts *against* labor-market-collapse. Fix: move the cite to the recovery-absorption channel ¶ (:1600–1605), where it genuinely belongs ("post-quake labor demand shifts into reconstruction, raising wages — \citealt{kirchberger2017}"), and delete the "finds some support" clause. Keep the separate exogeneity-argument cite (:735) — that use is fine |
| `yanagizawadrott2014` (QJE, Rwanda radio) | ":1656–57 — social capital 'can lower the cost of mobilizing violence'" and in the coordination-cite list (:1471) | **Imprecise.** YD is propaganda/mass mobilization, not social capital. The on-point cite is Satyanath, Voigtländer & Voth (2017, JPE) "Bowling for Fascism." Add SVV; YD can stay in the :1471 list (mass mobilization technology) |
| `dejuan2020` (WD, Nepal 2015) | ":322 — disaster response brings monitoring that 'raises the cost of organizing violence'" | **Stretch.** De Juan et al. study aid-distribution grievances and social conflict after the Gorkha quake; they are not primarily a monitoring paper (and aid misallocation *raises* conflict in their setting). Keep for "disaster response reshapes local conflict conditions," but do not attribute the monitoring-cost mechanism to them; Berman et al. (2011) carries that load better |
| `bai_li2021` (WD) | Seismic exposure raised social participation, same Indonesian quakes | Correct (title/venue verified) and honestly used as *countervailing* evidence |
| `cassar_et_al2017`, `belloc_et_al2016`, `gignoux_menendez2016`, `fetzer2020`, `dube_vargas2013`, `miguel_et_al2004`, `bazzi_blattman2014`, `dalbo_dalbo2011` | Standard uses | All correct |
| `miguel2005` (REStud witch killings) | Scarcity → violence against individual targets, invoked for the ACLED vigilante events | Correct and apt |
| `mehlum_et_al2006`, `blakeslee_fishman2018` | Property crime responds to income shocks more than violent crime | Correct |
| `esteban_et_al2012`, `montalvo_reynalquerol2005`, `bazzi_gudgeon2021` | Polarization measure + SNPK precedent | Correct |
| `civelli_et_al2023` (EJ, urban sprawl & social capital, Indonesia) | Built environment shapes inter-group contact density | Acceptable |
| `yudhistira_et_al2021` | Mobile signal ↔ local conflict in Indonesia | Correct and the right proxy-justifying cite |
| `brancati2007`, `nel_righarts2008`, `slettebak2012` | Cross-national disagreement on disaster→conflict sign | Correct characterization of each |
| `imbens_wooldridge2009`, `oster2019`, `roodman_et_al2019`, `conley1999`, `wald1999`, `angrist_pischke2009`, `abadie_et_al2023`, `goodman_bacon2021`, `sun_abraham2021`, `dechaisemartin_dhaultfoeuille2024`, `barron_et_al2016` | Method cites | All correct |

---

# (F) RECOMMENDED CUTS AND RESTRUCTURE (top-field length & focus)

Current: ~18k words / 91 pages. World Development target: ≤10k main text. The architecture is right; the cuts are mostly *deduplication* and *table-not-text* discipline.

1. **Single-source-of-truth rule (biggest fix and biggest saving):** every robustness number should live in exactly one table; main-text §6 states the threat, the answer, and a pointer — 2–4 sentences per threat. The current duplication (main §6 + appendix prose + table notes each restating numbers) is what allowed the stale-number layer to form. Saves ~1,500 words and prevents recurrence.
2. **Deduplicate the 2005-start/v1703 explanation** (three copies → one, in Data). Saves ~400 words.
3. **Move to appendix/footnotes:** the time-variable correction ¶ (implementation), the "resolving a pre-period signal" ¶ (fold its content into §6.1 — it currently pre-litigates the same leads twice), the RI mechanics ¶, the SNPK crosswalk-vintage forensics (already mostly in the table note).
4. **Cut:** the "2-in-5 chance over a decade" sentence; the "eight/five placebo SD" flourish (report p and the draw count only); the stale "estimator count" framing if the dCdH-absorbing row is dropped (retitle figure "Six estimators, one sign").
5. **Estimator-comparison table:** after fixing row 5, this table + figure can absorb §5.2's second half; the dCdH discussion needs one paragraph, not three (it appears at :710–726, :969–983, and App C).
6. **Mechanism section order** (small restructure, big clarity gain): (i) crime composition (rebuilt table), (ii) reporting-artifact defense + falsification, (iii) direct capacity inputs (signal/roads, *one* consistent story per Priority 4, promoting sport_any if the author accepts), (iv) social capital null, (v) polarization heterogeneity, (vi) external data. This is nearly the current order — the change is merging §7.2's channel list into (iii) and cutting the repeated "what each alternative predicts" enumeration (:1550–1564 repeats :1447–1474).
7. **Appendix hygiene:** delete unused `tab_mechanism_direct_nb2005.tex` from the tables folder or wire it in; number/label the "Event Study Figures" appendix; regenerate the two stale figure families.
8. **Framing of the weakened results (keep, do not bury):** the paper's honesty is its referee armor. The three disclosures (pooled CS 5%; province WCB ≈0.15; baseline×wave p=0.04) should stay in "Taking Stock" *and* be echoed once in the introduction's identification paragraph in one clause ("the pooled staggered estimate clears the 5 percent level, and we mark the margins where inference is more fragile"), so no referee can claim discovery. What must *not* stay is any sentence that oversells relative to the fresh logs — the persistence claim, the "clean warga leads," "M̄≈1" (until recomputed), and the province-level significance remnants are the four that currently do.

---

## Appendix: audit trail (what was checked against what)

- **Live Stata MCP runs (this audit):** data-integrity run (`.statamcp/stata-mcp-log/20260712204757.log`) — file structure, balance, labels, keys, 4.8%/11,237/2.5%; descriptive run (`20260712205218.log`) — Panel A/C means.
- **Fresh logs read (post-drop-in, Jul 12 ≥13:58):** 08_analysis_csdid, 06_analysis_main_windowed, 08_analysis_sunab, 11_export_dcdh_table, 11_export_staggered_windowed, 11_export_mechanism_windowed, 12g_mech_theft_p2005, M2b_intensity_gradient_p2005, 08_robust_extra_absorbing, 08_oster_absorbing, 08_conley_fwl_export, 08_permutation_export, 08_balance_boottest, 08_baseline_x_wave, 08_badcontrol_baseline, 08_slopebalance, 08_dropaceh_g6, 08_notyet_only, 08_sutva_estimate, 08_fwdlag_placebo_audit, 08_composite_decomp, 08_nonlinear_clogit, 08_bacon_absorbing, 08_crosswalk_robust, 08_covariate_pretrends, 08_altmmi_ctrl, 08_acled_mobviolence, 09_mechanism_het, 09_mech_mobilization, 09_mech_socialcapital, 08_g6_geographic_check, exploratory_relig_het, exploratory_polar_het, maps_2005_run.out.
- **Pre-re-anchor logs identified as the source of unverified paper content:** 08_loco_loeo (Jul 10), 08_placebo_lowint (Jul 10), 08_displacement (Jul 10), 08_dcdh_absorbing (Jul 10), 08_honestdid_* (Jun 29–Jul 10), 08_placebo_reporting (Jul 7), 09_mech_direct (Jul 6), diag_g6_nocontrols (Jul 10), zz_verify_pretreatment_rate (Jul 10; superseded by this audit's live check), 08_snpk (Jul 10; kabupaten-level, boundary-independent — accepted).
- **PDF extractions:** Sant'Anna & Zhao (2020) abstract, §2.2, Remark 1; Kirchberger (2017) abstract (markitdown cache).
- **Stale intermediates found:** firstexp_thresholds_nb2005.csv (Jul 4), firstexp_loeo_nb2005.csv (Jul 6), firstexp_lowint_nb2005.csv (Jul 6) — all pre-date the re-anchor and are keyed on true-2003 parent codes.
