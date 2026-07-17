# Session Log: Block0 Fase 1-2 — PODES Data Layer
Date: 2026-07-17
Plan: /Users/billytulungen/.claude/plans/partitioned-dreaming-waffle.md
Prior session same day: 2026-07-17_block1-spatial-placebo.md (S1-4 CLOSED)

## Goal
Make the PODES data layer honest: variables BPS never collected must be MISSING,
not fabricated zeros; repairable wave mappings must be repaired; the build must
fail loudly rather than silently.

## Headline outcome
**The all-zero bug did NOT drive the result.** With honest data and the Phase-3
control set, the headline moves −0.0194 → **−0.0203** (SE 0.0034, N=222,335 vs
225,325). The contaminated controls were inert, as the earlier robustness check
had suggested. Identification is unaffected.

**But the pipeline is now in a BROKEN intermediate state** (see Session End).

## Decisions Log

- [12:52] Step-0 diagnostics resolved BOTH items the layout audit could not settle:
  - **2008 n_schl_prm 0.399**: missing-propagation. r601b_3 is 35.9% blank; the
    pub+prv sum propagates missing; collapse (sum) turns it into 0. Sum-missing =
    28,674 (38.0%) matches the panel's 0.399 almost exactly.
  - **2018 n_puskesmas = exactly 1.000**: NOT the predicted ~0.945. r704ck3 is the
    DISTANCE, asked only of villages WITHOUT a facility, so it is missing precisely
    where the gate `k2==1` fires. n_pusk became missing (not a km value), and
    collapse (sum) then zeroed everything. The auditor's range-based prediction was
    wrong about the mechanism.
- [12:55] **Corrected two claims I had given the user earlier**, both from inference
  rather than source:
  - "2008 puskesmas is fixable (r604d_3/e_3 unread)" — FALSE. Those columns do not
    exist. BPS 2008 asked ada/tidak + jarak only. A 2008 count is impossible.
  - "2008 SD may have the wrong letter" — FALSE. r601b_2/b_3 = SD negeri/swasta is
    correct. Do not touch.
- [12:58] 2008 SD blank-vs-zero settled by cross-wave comparison (decisive):
  private-component missing is 0.000 in 2005/2011/2014/2018 and 0.359 in 2008 alone;
  2008's explicit-zero share (0.367) + blank (0.359) = 0.726 ≈ the ~0.71 explicit-zero
  share of every other wave. The same "no private SD" group is split in half by coding.
  Author approved: blank private + public reported -> 0; whole block blank -> missing.
- [13:58] **Step 1 verified as a true no-op** via datasignature (identical, both
  panels). This was the point of doing the filter first: with pop still fabricated
  as 0, `mi(pop)` is already false everywhere, so the guard cannot change anything.
- [14:02] **The new assert immediately caught a real error — mine.** I asserted L_pop
  exists only at 2008/2011; wave 2014 lags pop 2011, which is real. 61,826 violations
  = exactly the 2014 wave. The old `di ... "(should be 0)"` would have printed a large
  number and carried on, which is precisely how the original bug survived for years.
- [15:06] **First rebuild FAILED r(111)**: `first_wave not found` after the b2005
  Stage-2 loop deleted ALL 478,597 obs. There are **THREE** balance filters, not two;
  I had fixed 12a:136 and clean_podes:18226 but missed the b2005 loop at :18535.
  This is the exact trap documented in the plan, hit in the file I did not check.
- [15:10] Stage 1 had succeeded before the failure, so the mapping repairs were
  verifiable immediately without waiting for a re-run. All matched predictions:
  pusk 2018 0.463 (pred ~0.46), pusk 2024 0.427 (~0.43), schl 2021 2.114 (~2.12),
  schl 2024 2.100 (~2.10), schl 2008 2.414 (~2.41).
- [15:14] **FALSE ALARM, mine**: reported "648 non-missing pop at 2014+". In Stata
  `year_podes >= 2014` is TRUE when year_podes is MISSING. Re-checked with an
  explicit `!mi(year_podes)`: **0** non-missing pop at 2014-2024, **0** fabricated
  zeros anywhere. The 657 missing-year rows (648 West Sumatra/nagari, 9 Papua) are
  PRE-EXISTING (git confirms my only year_podes edits are the two `_key_miss` guards)
  and are correctly excluded (p2005 panel has 0 missing-year rows).
- [15:58] clean_podes runs clean end-to-end. b2003 panel 61,226 villages (was 61,228;
  −2 = the villages with genuinely missing pop in 2008). b2005 loop no longer empties.
- [16:10] 12a clean, all 3 L_pop asserts pass. Collapse restoration counts dropped
  sharply, confirming the repairs: n_puskesmas 170,479 → 70,554; n_schl_prm 97,711 →
  5,190. pop/n_hh unchanged at 286,370 (genuinely absent).
- [16:40] 12b + M1 clean. M1 re-run is mandatory: native is `use`+`rename`+`save` of
  p2005, so skipping it silently diverges the two panels with no test in between.
- [16:41] **Corrected the plan's own premise.** The plan said the headline must not
  move because $ctrl_base was untouched. WRONG: the macro is unchanged but its
  CONTENTS changed meaning. Fabricated zeros never triggered listwise deletion;
  honest missings do. Measured below.

## Verified Numbers (source: 2. log/diag_block0_final.log)

**Data layer now honest**
- in_sample = **296,079** (anchor 296,093; −14 = 2 villages × 7 waves, honest drop)
- pop / n_hh fabricated zeros: **0**. pop real 2005/08/11 (42,297 each), MISSING 2014+
- n_puskesmas by wave: 0.432, [2008 MISSING — correct, no count exists], 0.439,
  0.495, 0.522, 0.492, 0.483  (was: 2008/2018/2024 all-zero)
- n_schl_prm: ~2.1–2.4 throughout (was 0.45 in 2021, 0.00 in 2024, 1.84 in 2008)
- **pusk_avail non-missing in ALL 7 waves incl. 2008**: 0.406, 0.418, 0.410, 0.438,
  0.447, 0.427, 0.428 — the binary harmonization works as intended

**Listwise damage of the OLD $ctrl_base (wave>=3 total = 253,782)**
- L_pop missing **126,891** (3 waves × 42,297) ; L_n_hh 126,892
- L_n_puskesmas missing **42,297** (= wave 2011, the lag of 2008) — as predicted
- L_n_schl_prm 3,530 ; L_rd_asph 3,187 ; L_dist_district_cap 3,987 ; L_internet 3

**Headline (absorbing windowed, conflict_any)**
| Spec | β | SE | N |
|---|---|---|---|
| no controls | −0.0113 | 0.0026 | 270,228 |
| OLD $ctrl_base | −0.0160 | 0.0086 | **69,432** ← collapsed |
| **Phase-3 ctrl set** | **−0.0203** | 0.0034 | **222,335** |
| (pre-fix anchor) | −0.0194 | — | 225,325 |

Phase-3 set = `L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm
L_dist_district_cap` (pop/n_hh dropped; count -> binary).

## Fable adversarial audit (2026-07-17, post-closeout)
All 10 core claims independently re-derived; every number matched. Findings against me:

- **F1 (S2) — "headline survives" is OVERBROAD (my claim).** Proven for **TWFE on
  conflict_any only**. Paper's primary is **CS(2021)**, and `conflict_warga` is marked
  "(PRIMARY)" at `08_analysis_csdid_nb2005.do:88`; both **UNPROVEN post-fix** (CS −0.0117
  was estimated with contaminated controls). `:91` uses `capture noisily csdid` -> a
  post-fix failure prints and continues. Cannot be tested until Phase 3.
- **F2 (S2) — damage direction was wrong (my claim).** Surviving waves are **2008+2014**
  (34,784+38,047=69,432), not "2018/2021/2024 drop". `08_displacement_nb2005.do` panel (B)
  collapses to **wave 2008 only** -> all village-FE singletons. 41 do-files carry L_pop.
- **F3 (S3)** 2018 non-puskesmas health vars (n_hosp/n_poskesdes/n_polindes/n_posyandu)
  still have distance-as-count + letter shift. Dormant (Stage 1 `keep` drops them).
- **F4 (S3) — my comment lies.** 2024 block says "capture is therefore NOT used below"
  but internet/mblphn/police/dist_district_cap are still `capture`-wrapped.
- **F5 (S3)** `M1_dropin_2005_inputs.do` prints hardcoded `villages=61828`; actual 61,826.
- **F6 (S3)** pusk_avail has 3 missing obs (2008) -> "all 7 waves" off by 3 (tabstat
  `4.2e+04` formatting hid it). 2003 pusk_avail is derivable (`r603dk2+r603ek2` at :7485)
  but never built.
- **F7 (S3)** legacy b2003 toothless `di` at :18400 (disclosed); `03_clean_podes_nb2005.do`
  skips rebuild whenever output exists, with no staleness check.

**Audit stress test (stronger than my own evidence):** ph3 controls on the 69,432 sample
give **−0.0157** (≈ old −0.0160); NO controls on the ph3 sample give **−0.0202** (≈ −0.0203).
The coefficient is set entirely by SAMPLE COMPOSITION; controls are inert both ways. The
Phase-3 set is therefore **not** reverse-engineered through covariate choice.

**C4 verdict:** SOUND but must be **footnoted in the data section with a no-recode (or
2008-excluded) robustness column**. The mean-restoration argument alone would be motivated
reasoning; what carries it is the blank-share complementarity (0.359 blank + 0.367 zero =
0.726 ≈ the ~0.71 zero-share of every other wave).

## Session End
Status: **Fase 1-2 DONE + audited, but the pipeline is left in a BROKEN state on purpose-scope**

⚠️ **URGENT for next session:** every do-file using `$ctrl_base` now silently runs on
**N=69,432 instead of 225,325**, because L_pop/L_n_hh are honestly missing for waves
2018/2021/2024. Nothing errors. Phase 3 (drop L_pop + L_n_hh, swap L_n_puskesmas ->
L_pusk_avail across 70 files) is no longer optional cleanup; it is required to
un-break the pipeline. Do NOT run analysis do-files before Phase 3.

Open questions:
- Phase 3: centralize ctrl_base into config.do first (exists, already sourced by
  00_master.do:44-45, but defines paths only) rather than editing 70 files by hand.
  Note the 48 files in `1. dofiles/` have no config.do and run standalone.
- `08_displacement_nb2005.do` must be re-run AND rewritten: with pop honest, ln(pop)
  now covers 2005-2011 only by construction, and the "+0.042, t=4.0" claim sits on
  the smallest subsample. main.tex L1507-1519 needs rewriting (S1-2).
- pusk_avail is MISSING for wave 2003 (0/68,773) — irrelevant to the p2005 panel
  (starts 2005) but would matter to any b2003 work.
- Legacy b2003 tripwire at clean_podes:18400 is still the toothless `di` form and now
  prints a large count. Harmless noise; not hardened (deprecated path).

LEARN tags:
- [LEARN:stata] `x >= N` is TRUE when x is MISSING. My own diagnostic reported a
  648-row phantom because of it. Always guard wave filters with `& !mi(year)`.
- [LEARN:stata] `collapse (sum)` returns 0 for an all-missing group; (max)/(min)/
  (firstnm) return missing. That asymmetry is the entire bug: it made "never
  collected" indistinguishable from "genuinely zero", and 0 never listwise-deletes,
  so there was no symptom anywhere downstream.
- [LEARN:verification] Fix the filter BEFORE the data layer, and prove the filter fix
  is a no-op first. `_maxmiss` broadcasts one flagged wave to a whole village, so an
  honest `pop` + an unguarded filter empties the entire panel.
- [LEARN:process] Grep-assembled log reading produced two wrong conclusions today
  (the 648 phantom; a bash `&&` that fired on empty grep). Read the log region, not
  fragments stitched from greps.
- [LEARN:audit] An auditor's range-based mechanism prediction (2018 share-zero ~0.945)
  was wrong; the real mechanism (k3 missing exactly where the gate fires) only showed
  up when the raw data was actually queried. Verify mechanisms, not just symptoms.
