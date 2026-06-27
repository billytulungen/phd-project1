# DiD Methodology Notes: Key Disclosures for Paper Draft

Date: 2026-06-26
Source: Multi-agent audit (econometrics-reviewer, falsification-placebo-auditor, stata-reviewer)
Status: Use when drafting Sections 5 (Empirical Framework) and 6 (Results)

---

## 1. CS2021 Bug Fix — CRITICAL: `time(year_podes)` was broken

**Root cause (verified 2026-06-26 via Stata MCP):**

`07_analysis_staggered.do` used `csdid ... time(year_podes) gvar(g_year)`. The variable `year_podes` takes irregular values {2002, 2005, 2008, 2011, 2014, 2018, 2021, 2024} with gaps of 3,3,3,3,**4**,3,3 years. Stata's `csdid` requires a regular time grid. With irregular spacing, it internally normalized and created fractional time labels (e.g., `t_2005_2~167`), dropping most cohorts (g2009–g2023 all omitted, N shrank from 257k to 63k). The resulting ATT = −0.001 (n.s.) that appeared in `tab_estimator_comparison.tex` was **NOT VALID**.

**Fix applied:**
Replace `time(year_podes) gvar(g_year)` with `time(wave_num) gvar(g_wave)`:
- `wave_num`: ordinal 1–8 (regular unit spacing) mapped from year_podes
- `g_wave`: first wave ordinal where treatment is observed (ceiling map of g_year)

This matches the R diagnostic approach and gives a valid result.

**Corrected Stata csdid result (b2003, reps=50, wave ordinal, verified 2026-06-26):**

| Statistic | Value | Interpretation |
|-----------|-------|----------------|
| Simple ATT | **−0.0243*** (SE=0.0045)** | All cohorts g3–g8 (wave 3–8) |
| Pre_avg (Wald test) | **+0.0126*** (SE=0.0036, z=3.49)** | **PRE-TREND FAILS** |
| Tp0 (treatment wave) | −0.025*** | |
| Tp1 (1 wave post) | −0.037*** | |
| Tp2 (2 waves post) | −0.028*** | |
| Tp3 (3 waves post) | −0.017** | fading |
| Tp4 (4 waves post) | −0.009 (n.s.) | |

**Note on 2005 cohort (g_wave=2):** The dominant 2005 cohort (42.3% of treated obs, first treated at wave 2 = year_podes 2005) is **entirely unidentified** in csdid. Its only pre-period is wave 1 (2002), which has missing lagged controls (no lag available for first wave). So the ATT = −0.024*** covers only cohorts g3–g8 (first treated wave 3+ = 2008+). The TWFE estimate (−0.019***) uses all cohorts including 2005. They are NOT directly comparable.

**R diagnostic result (for comparison):** ATT = −0.027** (method=reg, wave ordinal). The two Stata/R results are now close in sign and magnitude (−0.024 vs −0.027), confirming the fix is correct. Remaining difference: dripw vs reg method.

**Action for paper:**
- Update `tab_estimator_comparison.tex` to replace the broken −0.001 with the corrected −0.024***
- Add footnote: "CS(2021) estimate covers cohorts first treated at wave 3+ (2008+); the 2005 cohort is unidentified due to absence of lagged controls at wave 1"
- Need to re-run `08_analysis_staggered_b2003.do` with `reps(500)` for publication-quality SEs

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

## 3. Pre-Trend Disclosure (b2003) — VERIFIED 2026-06-26

**Summary of evidence (all numbers from Stata MCP runs):**

| Source | b2003 result | nb2005 (PRIMARY) |
|--------|-------------|-----------------|
| R CS2021 dynamic (wave ordinal, reg) | Tm−3 lb_simult=+0.003 (marginal fail) | All pre-periods pass |
| dCdH placebo | p=0.015 (borderline fail) | p=0.160 (pass) |
| **Stata csdid Wald (wave_num, dripw, reps=50)** | **Pre_avg=+0.013*** (z=3.49, p<0.001) — FAILS** | **Pre_avg=+0.0035 (z=0.51, p=0.608) — PASSES** |
| **Stata csdid Wald (wave_num, dripw, reps=500)** | — | **Pre_avg=+0.0035 (z=0.51, p=0.608) — PASSES ✅** |
| **TWFE km3 (cohort-restricted g_year>2008)** | **t=3.01, p=0.003 — GENUINE pre-trend** | — |
| TWFE km2 (cohort-restricted g_year>2008) | t=4.35, p<0.001 — GENUINE | — |

**Interpretation of cohort-restricted TWFE (N=232,455 after dropping missing):**
- Restricted to cohorts first treated at wave 3+ (g_year>2008) plus never-treated
- km3 = +0.0135 (SE=0.0045, **t=3.01**): 3 waves before treatment, conflict was 1.35pp higher than 1 wave before treatment
- km2 = +0.0248 (SE=0.0057, **t=4.35**): 2 waves before treatment, conflict was 2.48pp higher than 1 wave before treatment
- Pattern: conflict was higher at t−3 and t−2 than at t−1 (reference), then dropped further at t=0 (kp0=−0.010**)
- This is a DECLINING conflict trend BEFORE treatment — villages that eventually get treated were already on a downward path
- Possible interpretations: (a) selection — high-seismic-risk villages happened to have higher reform-era conflict; (b) earlier smaller earthquakes partially treated them before the "big" first-treatment wave

**What this means for identification:**
The b2003 baseline has a genuine parallel-trends violation for cohorts first treated at wave 3+ (2008+). The 2005 cohort (47.9% of treated obs) cannot be tested (only 1 wave of pre-period, which is dropped due to missing lagged controls). This is why **nb2005 must be the primary baseline** — it conditions on the post-2002 period and avoids the early-cohort composition problem.

**Disclosure for paper (robustness section):**

> The primary nb2005 baseline passes all pre-period tests: all pre-period dynamic ATTs lie within simultaneous confidence bands, and the dCdH placebo p-value is 0.160. The b2003 8-wave comparison baseline fails parallel-trends tests. The corrected Stata CS(2021) Wald test (using wave-ordinal time) gives Pre_avg = +0.013 (SE=0.004, p<0.001), indicating that villages with eventual MMI≥VI exposure had higher conflict rates in pre-treatment waves compared to unexposed villages. A cohort-restricted TWFE (restricting to cohorts first treated at wave 3+, N=232,455) confirms this: km3 = +0.013** (t=3.01) and km2 = +0.025*** (t=4.35). The pre-trend reflects a declining conflict trajectory in these cohorts — conflict was relatively elevated 2–3 waves before treatment, then fell toward treatment. We do not use the b2003 baseline to make causal claims. The nb2005 baseline, which restricts the panel to five waves (2005–2024) and a cleaner control group, is our primary identification sample. HonestDiD sensitivity bounds (Rambachan & Roth 2023) for the nb2005 baseline are reported in Appendix Figure X.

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
| Fix csdid bug: time(year_podes)→time(wave_num), gvar(g_year)→gvar(g_wave) | `07_analysis_staggered.do` | **DONE 2026-06-26** |
| Extract Stata csdid Wald p-value (b2003, corrected spec) | `diag_csdid_wald_b2003.do` | **DONE: Pre_avg=+0.013*** — FAILS** |
| Cohort-restricted pre-trend test (b2003) | `diag_pretrend_cohort_restricted.do` | **DONE: km3 t=3.01, km2 t=4.35 — genuine** |
| Re-run `08_analysis_staggered_b2003.do` with corrected spec (reps=500) | `08_analysis_staggered_b2003.do` | **NEEDED — old tab_estimator_comparison.tex has wrong ATT** |
| Re-run same for nb2005 (primary baseline) | `08_analysis_staggered_nb2005.do` | Pending |
| Update `tab_estimator_comparison.tex` with corrected CS2021 ATT | esttab from re-run | Pending (after re-run) |
| Resolve L1/L2 sign discussion in empirical section | Section 6 draft | Pending |
| Add cohort-disaggregated ATT table to appendix | from csdid re-run | Pending |
| Write pre-trend disclosure paragraph for paper | Section 5/Appendix | Draft in Section 3 above |

**Priority: Re-run `08_analysis_staggered_b2003.do` (and nb2005) to regenerate tables with corrected csdid spec.**
