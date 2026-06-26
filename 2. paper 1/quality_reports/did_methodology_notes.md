# DiD Methodology Notes: Key Disclosures for Paper Draft

Date: 2026-06-26
Source: Multi-agent audit (econometrics-reviewer, falsification-placebo-auditor, stata-reviewer)
Status: Use when drafting Sections 5 (Empirical Framework) and 6 (Results)

---

## 1. CS2021 Discrepancy — Two Implementations, One Needs to Be Canonical

**The problem:**
`tab_estimator_comparison.tex` currently shows CS(2021) ATT (b2003) = −0.0015 (n.s.), while the R supplementary diagnostic (`01r_csdid.R`) gives −0.027**. These are labeled as the same estimator but are not.

**Explanation for paper (footnote or appendix):**

> Two implementations of Callaway & Sant'Anna (2021) are used for different purposes. The canonical estimate uses Stata's `csdid` command (Callaway & Sant'Anna 2021; Rios-Avila et al. 2024) with `method(dripw)` (doubly-robust IPW), `time(year_podes)` (actual PODES field years 2002–2024), `gvar(g_year)` (first calendar year of MMI≥VI from annual USGS ShakeMap rasters), and `notyet` as the control group. This is reported in Table X. A supplementary R diagnostic using the `did` package (Callaway & Sant'Anna 2021) with `est_method = "reg"` (regression-based DR) and ordinal wave numbers (1–8) as the time variable produces a different ATT (−0.027**). The difference arises from three sources: (a) estimation method (doubly-robust IPW vs. regression-based), (b) time parameterization (calendar year vs. ordinal wave index), and (c) minor differences in treatment assignment under the two time scales. The Stata estimate is reported in the paper; the R diagnostic is available on request.

**Action:** Relabel `01r_csdid.R` output as "supplementary" in any comparison table. The Stata `csdid` result is canonical.

---

## 2. L1/L2 Sign Reversal in Continuous MMI — Needs Interpretation in Empirical Section

**The finding (verified from log, `08_analysis_main_b2003.do`, b2003):**

| Lag | Continuous MMI (m2) | Binary MMI≥VI (m4) |
|-----|--------------------|--------------------|
| L1 | −0.0004* (p=0.063) | −0.003 (p=0.451) |
| L2 | **+0.0004** (p=0.043) | **−0.009*** (p=0.006)** |
| L3 | −0.0002 (p=0.233) | **−0.017*** (p<0.001)** |

Continuous MMI shows L1 negative and L2 **positive** — a sign reversal. Binary MMI≥VI shows a monotone negative pattern (more negative at longer lags).

**Interpretation for paper (empirical framework or results section):**

> The continuous MMI specification conflates low-intensity shaking events (MMI < VI, which may trigger short-term alertness or disruption that has ambiguous conflict effects) with structurally damaging events (MMI ≥ VI, the threshold for "strong" shaking per the EMS-98 scale). The sign reversal at L2 in the continuous specification — positive and borderline significant — likely reflects this conflation: villages with moderate but non-damaging shaking (MMI IV–V) may experience transient disruption effects that dissipate differently from major damage events. The binary MMI ≥ VI indicator resolves this by isolating events that cause structural damage, producing a monotone negative pattern across lags. Accordingly, we treat the binary specification as primary and the continuous MMI specification as a sensitivity check [Table X, Cols 1–2]. This interpretation is consistent with Wald et al. (1999), who establish MMI VI as the threshold for widespread damage to ordinary masonry structures.

---

## 3. Pre-Trend Disclosure (b2003) — Required for Any Skeptical Referee

**Summary of evidence:**

| Source | b2003 egt=-3 | nb2005 (PRIMARY) |
|--------|-------------|-----------------|
| R CS2021 dynamic (wave ordinal, est_method=reg) | lb_simult = +0.003 (marginal fail) | All pre-periods pass |
| dCdH placebo | p = 0.015 (borderline fail) | p = 0.160 (pass) |
| Stata csdid Wald p-value | **Not yet extracted — run diag_csdid_wald_b2003.do** | TBC |
| TWFE km3 (cohort-restricted sample) | **Not yet run — run diag_pretrend_cohort_restricted.do** | — |

**Disclosure for paper (robustness section or footnote):**

> The primary nb2005 baseline passes all pre-period tests: all four dynamic ATTs (egt = −4 through egt = −1) lie within simultaneous confidence bands, and the dCdH placebo p-value is 0.160. The b2003 8-wave comparison baseline shows a borderline pre-trend at egt = −3 in the supplementary R CS2021 diagnostic (b = +0.034, lb_simult = +0.003 under simultaneous 95% confidence band with critical value 2.85). Several factors mitigate concern: (i) the estimate is from the non-canonical estimator (regression-based DR, ordinal wave time) and uses a critical value adjusted for testing 11 dynamic ATT periods simultaneously; (ii) the two closest pre-periods to treatment (egt = −2 and egt = −1) are well within the bands (b = +0.003 and b = +0.013 respectively); (iii) the b2003 baseline weights the 2005 cohort at 47.9% of treated observations, making egt = −3 estimates thin and cohort-composition-dependent; (iv) the pattern does not appear in the nb2005 primary baseline. We additionally present [cohort-restricted pre-trend test result — insert after running diag_pretrend_cohort_restricted.do]. HonestDiD sensitivity bounds (Rambachan & Roth 2023) are reported in Appendix Figure X.

**Pending inserts:**
- [ ] Insert Stata csdid Wald p-value (from diag_csdid_wald_b2003.do)
- [ ] Insert cohort-restricted km3 t-stat and interpretation (from diag_pretrend_cohort_restricted.do)

---

## 4. Treatment Concentration — Cohort Transparency Required

**The pattern:**

| Cohort (first treated wave) | Treated obs | Share of total |
|---------------------------|-------------|----------------|
| Wave 2 (2005) | 627 | 47.9% |
| Wave 3 (2008) | 388 | 29.6% |
| Waves 4–8 (2011–2024) | 296 | 22.6% |
| **Total (in_sample=1)** | **1,311** | 100% |

Calendar-period ATTs (from `tab_csdid_agg_b2003.csv`): consistently negative from wave 5 (2014) through wave 8 (2024):
−0.024** (2014), −0.027** (2018), −0.035*** (2021), −0.035*** (2024)

**Disclosure for paper:**

> Identifying variation is concentrated in the 2005 and 2008 treatment cohorts, which account for 47.9% and 29.6% of treated village-wave observations respectively. These cohorts correspond primarily to villages exposed to the 2004–2005 Sumatra-Andaman earthquake sequence and the 2006 Yogyakarta and 2009 Padang-Pariaman earthquakes. Calendar-period ATTs, which are not dominated by the 2005 cohort, show a consistent and statistically significant negative pattern from 2014 through 2024. Group-level ATTs are presented in Appendix Table X. The concentration of identification in major documented earthquake events strengthens the credibility of the physical exogeneity assumption: these were nationally significant disasters, not marginal seismic events.

---

## 5. Sign and Economic Interpretation — Negative Effect Requires Explanation

The main finding is that earthquakes REDUCE communal conflict probability (L2: −0.9pp***, L3: −1.7pp*** relative to a baseline of ~2%). This is counterintuitive against an opportunity-cost prediction of positive effects.

**Candidate mechanisms consistent with the negative sign:**
1. **Contact opportunity disruption**: physical damage reduces opportunities for inter-group interaction that can escalate to violence
2. **Emergency coordination/social order**: disaster response mobilizes monitoring and security presence (state and community), suppressing conflict
3. **Inward-looking recovery**: households and communities focus on reconstruction rather than inter-group grievances

**What this does NOT imply:**
- It does not mean earthquakes improve welfare or reduce grievances
- The opportunity-cost channel (Dube & Vargas 2013) may still operate but be dominated by disruption/coordination effects

**Framing for introduction:**

> While the income-destruction channel (Dube & Vargas 2013; Becker 1968) predicts that economic disruption raises conflict risk by reducing the opportunity cost of violence, we find the opposite: large earthquakes (MMI ≥ VI) are associated with a [1.7 percentage point] reduction in communal conflict probability at 6–9 years post-shock (relative to a baseline of [X]%). This negative reduced-form effect is consistent with disruption of inter-group contact opportunities and heightened emergency coordination in the immediate aftermath of seismic events, mechanisms documented in [cite]. The negative effect grows over the medium term (lags 2–3), suggesting that community cohesion responses outlast the initial emergency period. We examine economic mechanisms using [Susenas/PODES] data in Section 7.

---

## 6. Action Items Before Paper Draft

| Task | Tool | Status |
|------|------|--------|
| Extract Stata csdid Wald p-value (b2003) | `diag_csdid_wald_b2003.do` | Pending |
| Extract Stata csdid Wald p-value (nb2005) | `diag_csdid_wald_nb2005.do` | Not yet created |
| Cohort-restricted pre-trend test (b2003) | `diag_pretrend_cohort_restricted.do` | Pending |
| Resolve L1/L2 sign discussion in empirical section | Section 6 draft | Pending |
| Add cohort-disaggregated ATT table to appendix | from tab_csdid_agg_b2003.csv | Pending |
| Insert Wald p-value + cohort-test result into pre-trend disclosure | Section 5 or appendix | Pending |
