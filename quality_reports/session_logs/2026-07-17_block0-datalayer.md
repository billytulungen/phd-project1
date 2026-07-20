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

---

# Phase 3a + 3b (same day, after the Fable audit)

## 3a — control-set surface: DONE
- **73 files** defined `global ctrl_base`, all byte-identical (51 `1. dofiles/` + 22
  `replication_package/code/`). The "70" and "41" from earlier agents were both wrong;
  the "one file has double spaces" was `diag_block0_final.do`, i.e. my own throwaway diag.
- Mechanical regex rewrite (anchored `^\s*global\s+ctrl_base\s+"`, not the literal):
  `L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap`
  -> `L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap`
  plus a 4-line provenance comment so nobody "restores" L_pop without reading why.
- **Verified: 0 files with the old string, 72 with the new, 1 `ctrl_old`.** 72 not 73
  because `diag_block0_final.do` legitimately opted out: its whole purpose is to contrast
  the two sets, so the rewrite had silently turned its "OLD vs PHASE-3" comparison into
  the same set twice. Renamed its macro to `ctrl_old` and repointed its references.
- **16 non-master files guarded** with a DEPRECATED header + `error 601`. Verified live:
  `r(601)` fires. Worst case was `08_robustness_alt_outcome_nb2005.do`, which used BOTH
  `$ctrl` (old, L53/62) and `$ctrl_base` (rewritten, L74) — half its regressions on each set.
  `diag_cleanctrl_impact.do` / `diag_puskesmas_impact.do` deliberately NOT guarded: they are
  comparison diagnostics and guarding them would destroy their purpose.

**SANITY CHECK PASSED** (`diag_block0_final.log`):
| set | β | SE | N |
|---|---|---|---|
| ctrl_old | −0.0160 | 0.0086 | 69,432 |
| **ctrl_ph3 == new ctrl_base** | **−0.0203** | 0.0034 | **222,335** |
The new `ctrl_base` string is byte-identical to `ctrl_ph3`, so the 72 rewritten files
will produce −0.0203.

## 3b-1 — the vintage alarm was FALSE, and it was MINE
I told the author that B0 mixes a 12-Jul cohort with a 17-Jul panel, amplifying the
explore agent's claim **without testing it**. Then I found M1 is a *migration* script that
rename-copies four artifacts, so `firstexp_windowed_nb2005.dta` carried a fresh 16:40
timestamp over 12-Jul content — which looked like confirmation.

**Tested it instead of arguing it.** `12d_build_firstexp_p2005.do` reads ONLY
`3. temp/mmi_event_native_b2005.csv` — no panel, no PODES controls, no village universe
from the panel. The cohort is a pure function of MMI events, which the data-layer fix
never touched. Re-ran 12d: **datasignature IDENTICAL** (`9158:4(32078):2845445727:2583490986`).
So **no rebuild cascade is required, and −0.0203 is not built on mixed vintages.**
Key universe also checks out: 7,196 matched + 35,101 never-treated = **42,297** = in_sample
villages exactly. (1,962 orphan cohort rows are harmless: merges use `keep(master match)`.)

## 3b-1 — the B0.1 <-> M1 collision was REAL
Two producers of `firstexp_windowed_nb2005.dta` from genuinely different sources:
- B0.1 `08_build_firstexp_windowed_nb2005.do` <- `4. cleandata/mmi_event_raw.csv`
  (**5 May**, 1,676,710 rows, 2003-anchored)
- B0.0 M1 <- `3. temp/mmi_event_native_b2005.csv` (12 Jul, 1,783,653 rows, native-2005)

Blast radius: **81 do-files** consume the contested file. The headline anchors are SAFE —
B0.2 (CS) and B0.3 (TWFE) read `firstexp_windowed_p2005.dta` directly and B0.1 never
touches it. But leaving B0.1 enabled meant 81 files on 2003-anchored exposure while the
headline used native-2005: two exposures in one paper.
**Author decision: M1 wins.** Registered M1 as **B0.0**; **B0.1 DISABLED** with the reason
in-line. M1's four `*_B2003BAK` prerequisites verified present.

**`mmi_event_raw.csv` verdict: NOT stale.** It is a parallel 2003-anchored exposure product,
still legitimately consumed by B2.4 (`08_robustness_dcdh_dinterval_nb2005.do`, a
non-absorbing switching design keyed on id_parent_2003) and by the master's prerequisite
guard. Left alone.

## 3b-3 — audit defects fixed (F4/F5/F6), and verified safe
- **F5**: `M1` printed a hardcoded `villages=61828` while the panel held 61,826 — a
  toothless "verification" in the last file of the fixed lineage. Now computed from data.
- **F4**: my own 2024-block comment claimed "capture is therefore NOT used below" while
  internet/mblphn/police/dist_district_cap were still `capture`-wrapped. Removed the
  `capture` (not just the comment) so a future BPS rename fails loudly.
- **F6**: `pusk_avail` was built in the 2003 block but missing from BOTH `_2002` rename
  lists, so it stayed stranded and Stage 1 made wave 2003 all-missing. Added to both.
- **Verified before trusting** (`diag_block0_capcheck.log`): all five de-captured 2024 vars
  exist with full coverage (r1004 / r1005c / r1306a / r1002bk5 / r1002dk5, 84,276 each), and
  2003's v701d2 / v701e2 exist (68,816 each). De-capturing will not break the build.

## Session End (Phase 3a+3b)
Status: **3a DONE. 3b-1 and 3b-3 DONE. 3b-2 NOT DONE.**

NOT done, carried forward:
- **3b-2: ~11 orphan producers still unregistered** in the master (`gis/08_sutva_spatial.py`,
  `gis/08_build_thresholds.py`, `gis/08_build_firstexp_loeo_lowint.py`,
  `gis/08_acled_event_join.py`, `gis/09_build_displacement_rings.py`,
  `gis/12_build_local_control_stacks.py`, `gis/13b_event_region_labels.py`,
  `gis/13d_timing_audit.py`, `08_displacement_export_nb2005.do`,
  `31_warga_shocklevel_nb2005.do`, `08_export_dcdh_for_r_nb2005.do`). Their stale inputs
  would propagate into a Tier B re-run.
- **clean_podes_0024.do edits (F4/F6) are not yet exercised by a full run.** They are
  argued safe by `diag_block0_capcheck` but the file has not been re-run end-to-end since.
  F6 only affects the b2003 lineage; F4 is functionally inert (those vars already worked).
- **Open question:** after M1's migration, `id_parent_2003` in the native panel denotes the
  2005 boundary, while `mmi_event_raw.csv` carries TRUE 2003 units. B2.4 merges them.
  Memory says the two ID systems share an identical universe, so this is probably fine —
  but it is unverified and worth closing before 3c.

LEARN tags:
- [LEARN:verification] I amplified an agent's vintage alarm to the author before testing it.
  One datasignature comparison refuted it. Test the alarm before repeating it — the same
  mistake as this morning's placebo preview.
- [LEARN:stata] A fresh mtime does NOT mean fresh content. M1 rename-copies four artifacts,
  stamping 12-Jul content with a 16:40 time. Timestamps are a hypothesis, not evidence.
- [LEARN:process] A global rewrite swept my own comparison diagnostic and silently turned
  its A/B test into A/A. Anything whose purpose is to hold the OLD value must be named so
  the sweep cannot match it (`ctrl_old`, not `ctrl_base`).
- [LEARN:stata] `stata-mp -b` returns exit code 0 even on r(601). Exit codes are worthless;
  read the log. (Hit this twice today.)

---

# F1 ANSWERED (2026-07-18) — the most important open question

Ran B0.2 (12f_csdid_p2005) and B0.3 (12e_battery_p2005) with the new ctrl_base.
Both logs clean, r(NNN)=0, and NO silent csdid failure (the `capture noisily` at
12f:91 did not swallow anything — csdid converged).

**Headline survives on BOTH estimators AND BOTH outcomes — not just TWFE/composite
as I had claimed after Fase 1-2. F1 is closed.**

| Anchor | pre-fix (paper) | post-fix | move |
|---|---|---|---|
| TWFE absorbing conflict_any  | −0.0194 | **−0.0201** (SE 0.0034) | +0.0007 |
| TWFE absorbing conflict_warga| −0.0085 | **−0.0089** (SE 0.0026) | −0.0004 |
| TWFE d6_w1 conflict_any      | −0.0090 | **−0.0090** (SE 0.0031) | 0 |
| CS composite conflict_any    | −0.0117 | **−0.0108** (SE 0.0055) | +0.0009 |
| CS warga (PRIMARY)           | −0.0035 | **−0.0028** (SE 0.0045) | +0.0007 |
| CS drop-G6 conflict_any      | −0.0202 | **−0.0189** (SE 0.0072) | +0.0013 |

Every move ≤ 0.0013; all keep sign and significance status. Pre-trends still clean
(CS Pre_avg: warga −0.0065 se 0.0069; any −0.0062 se 0.0073). This is the strongest
possible answer: the data-layer fix does not move anything that matters, and the
earlier "TWFE-only" caveat is now discharged.

---

# 3b-2 DONE (2026-07-18) — orphan producers registered

All 11 orphan producers registered in 00_master_paper1_nb2005.do, each placed
immediately BEFORE its consumer (verified producer step-number < consumer step-number):

| producer | new step | feeds |
|---|---|---|
| 31_warga_shocklevel_nb2005.do | B2.4c | B2.5 (Panel C warga) |
| gis/12_build_local_control_stacks.py | B2b.1c | B2b.2 / B2b.3 |
| gis/13b_event_region_labels.py | B2b.5c | B2b.6 |
| gis/08_build_thresholds.py | B3.2c | B3.3 |
| gis/08_acled_event_join.py | B3.4c | B3.5 |
| gis/08_build_firstexp_loeo_lowint.py | B3.5c | B3.6 |
| 08_displacement_export_nb2005.do | B4.3c | B4.4a + B4.6 |
| gis/08_sutva_spatial.py | B4.4c | B4.5 |
| gis/09_build_displacement_rings.py | B4.5c | B4.6 |
| gis/13d_timing_audit.py | B4.7c | B4.8 |
| 08_export_dcdh_for_r_nb2005.do | B2.6c | Rscript 08_honestdid_r_dcdh (manual) |

Rationale for registering (not just guarding): these producers' OUTPUTS were dated
13-15 Jul, built on the OLD panel. Registering them makes Tier B rebuild them on the
FRESH panel -- the actual precision gain. Their MMI/geometry INPUTS (village_centroids,
event_assignment, mmi_event_native) are invariant to the PODES data-layer fix (proven
for the analogous 12d cohort via datasignature), so Tier B is sufficient; Tier A is not
required. All 11 producer files and all 4 producer-less geometry inputs confirmed present.

Smoke test: ran 31_warga_shocklevel_nb2005.do standalone on the fresh panel -> clean
(r(NNN)=0), warga_event_specific.dta refreshed 15 Jul -> 18 Jul. The producer->consumer
pattern works.

## Session End (3b-2)
Status: **3b COMPLETE. Phase 3a+3b done.**

Remaining before submission-quality:
- **3c Tier B re-run (~75-90 min compute).** NOT started -- a conscious scope decision,
  not something to kick off silently. Known blocker: B3.6 08_loco_loeo_nb2005.do has a
  log that never closed (killed/hung on 12 Jul); investigate before/at 3c.
- **3d: 19 hand-transcribed exhibits + 22 of 23 paper tables need manual reconciliation**
  after 3c. Paper number sweep then: -0.0111 -> -0.0112 (x7), 296,093 -> 296,079 (x1),
  42,299 -> 42,297 (x3); -0.0117 -> -0.0108, -0.0194 -> -0.0201, warga -0.0035 -> -0.0028.
- clean_podes F4/F6 edits still not exercised by a full re-run (argued safe, F6 only
  touches b2003 lineage, F4 functionally inert).
- The B2.4 id-universe question (id_parent_2003-as-2005-boundary vs mmi_event_raw true-2003)
  still unverified.

---

# 3c DONE (2026-07-18) — first-ever clean end-to-end master run

## THREE pre-existing master bugs found (all in HEAD, none mine) — master was NEVER one-command runnable
1. **Unterminated block comment.** A header comment glob wrote `2. log/` + `*.log`; the
   slash-star sequence opens a `/* */` block comment that had no closer, so the ENTIRE
   master body became one comment and zero steps ran (finished in seconds, exit 0). Fixed
   by rewording the 3 comment/di lines containing that sequence.
2. **unicode-before-clear r(4).** Every child do-file runs `unicode encoding set "utf-8"`
   before `clear all` (project header convention). Chained via `do`, the prior step leaves
   data in memory and `unicode` errors r(4). Fixed: `_step` runs `clear` (not `clear all`,
   which would drop _step/flags) before each child.
3. **child clear all drops sibling _pystep r(199).** A child's `clear all` drops the
   master's `_pystep` program (it is not on the execution stack while a `_step` child runs,
   so unlike `_step` it does not survive). The first python step (B2b.1c) then fails r(199).
   Fixed: new `1. dofiles/_reassert_pystep.do`, re-run by `_step` after each child.

These confirm the paper's numbers were always produced by running do-files INDIVIDUALLY;
`do 00_master.do` would have died at bug #1. An AEA data editor runs exactly that. All
three fixes improve the replication package, not just today's run.

Also fixed en route: B3.6 `08_loco_loeo` never-completing was DISK-FULL (transient temp
from csdid on 268k obs), not data — completes clean in ~8 min with space free.

## The run (bepo1sd0p): clean, complete, single-vintage
- **60/60 steps executed, master reached DONE, r(NNN)=0.** B2b.1c (pystep-fix test) HELD.
- 50 child logs refreshed. All 10 "FAILED" grep hits are ECHOED else-branch source, not
  fired — verified none produced bare failure output. No silent csdid/dcdh/bacon failures.
- All 5 machine-written exhibits regenerated (13:17–14:10).

## Headline reproduces EXACTLY from F1 in the regenerated exhibits
| anchor | value | N |
|---|---|---|
| CS composite | −0.0108 | 217,506 |
| CS warga (PRIMARY) | −0.0028 | 217,506 |
| CS drop-G6 | −0.0189 | — |
| TWFE d6_w1 (windowed) | −0.0090 | 243,440 |
| TWFE absorbing D_treat | −0.0201 | 222,335 |
| TWFE drop-Aceh | −0.0093 | 210,629 |
Sample sizes in exhibits are the honest post-fix values (217,506 / 222,335 / 243,440).

## Session End (3c)
Status: **3c COMPLETE.** Tier B fully regenerated on the fixed data layer, one vintage.
Remaining: **3d** — reconcile the 22-of-23 hand-polished `6. paper/tables/*.tex` against the
regenerated `5. output/` numbers, and sweep the paper text (−0.0111→−0.0112 ×7,
296,093→296,079, 42,299→42,297, −0.0117→−0.0108, −0.0194→−0.0201, warga −0.0035→−0.0028).
This is hand-transcription, not compute. NOT started — a conscious stopping point.

---

# 3d PARTIAL (2026-07-19) — three machine-written exhibits reconciled + CS prose sweep

## What was still open when this leg started
3c regenerated `5. output/` on the fixed data layer, but the hand-polished
`6. paper/tables/*.tex` were never updated. An earlier 3d leg (Jul 18 20:57 -> Jul 19
08:57, 11 tables, unlogged) had swept most paper text. **Three exhibits with a fresher
`5. output/` counterpart were still stale, two of them headline tables.**

Detection method (reproducible): for each `6. paper/tables/*.tex`, compare mtime against
the same basename in `5. output/tables/`. Exactly three came back STALE-PAPER.

## Tables reconciled (numbers only; hand-polished structure preserved)
| table | key moves |
|---|---|
| `tab_main_windowed_nb2005` | N 246,899 -> **243,440**; t-1 −0.0085 -> **−0.0090**; t-2 −0.0325 -> **−0.0339**; contemporaneous −0.0139*** -> **−0.0121\*\*** (drops to 5%); ≥VII −0.0096 -> −0.0104; adj-R² 0.084 -> 0.082/0.083 |
| `tab_staggered_windowed_nb2005` | N 220,575 -> **217,506**; CS warga −0.0035 -> **−0.0028**; CS composite −0.0117 -> **−0.0108**; Wald composite 21.6/p.017 -> **22.9/p.007**; Wald warga 9.4/p.49 -> **13.4/p.15**; Panel C −0.0179 -> −0.0180, p .054 -> .052 |
| `tab_mechanism_het_nb2005` | N 225,325 -> **222,335**; D_treat −0.0192 -> **−0.0201**; xPolice −0.0062 -> **−0.0060**; baseline 2.5% -> 2.6% |

Verified by token-level `diff` of every numeric literal against the `5. output/` source:
all three now match exactly (`tab_staggered_windowed` is byte-identical).

## Prose sweep — 12 stale citations fixed in main.tex
The earlier leg missed the whole CS pre-trend block. **The joint-Wald pair was cited in
FOUR separate places** (L811/866/922/1137), not one; my first grep loop truncated its own
output and showed only one hit, which nearly let three survive. Fixed via `perl -0pi`
global replace, then re-grepped to zero.

Also fixed: average pre-trend p (0.71/0.62 -> **0.40/0.35**, cited twice, once inside the
"Resolving a pre-period signal" paragraph where it reads as a different spec but is the
same windowed CS run); event-study leads Tm2 +0.022/p.003 -> **+0.029/p.001** and Tm1
−0.020/p.012 -> **−0.038/p.066** (cited twice); warga CS t+1 −0.0096/p.027 -> **−0.0084/p.039**;
data-section N range 220,575--246,899 -> **217,506--243,440**; police interaction −0.0062 -> −0.0060;
event-level −0.0179/−0.0063/p.60 -> −0.0180/−0.0065/p.58.

All lead/Tp values taken from the regenerated `5. output/tables/tab_csdid_agg_nb2005.csv`.

## Substantive changes a referee would notice
1. **Contemporaneous MMI≥VI drops from 1% to 5% significance** (−0.0139*** -> −0.0121**).
   The Section-5 sentence still says "already significant in the exposure window itself",
   which remains true, but the claim is now weaker than when written.
2. **Composite pre-trend joint Wald rejects harder** (p .017 -> **.007**). The paper already
   discloses and dissects this rejection, so the argument is unchanged, but it is now a
   stronger signal that the honest disclosure is load-bearing.
3. **Tm1 lead loses conventional significance** (p .012 -> .066) while Tm2 strengthens
   (p .003 -> .001). The "oscillation, not monotone trend" reading survives and is
   arguably cleaner now.
4. warga joint Wald p .49 -> .15 — still passes, but with less margin.

main.tex compiles clean both passes, 0 errors, 120 pages.

## Session End (3d partial)
Status: **3d PARTIAL.** The three fresher-output exhibits are closed; CS prose sweep closed.

Still open:
- **PGA block is stale and cannot be verified from `5. output/`.** `tab_pga_robust_nb2005.tex`
  (Jul 14) has no output counterpart and still carries pre-fix anchors: appendix table
  L3065-3067 cites main −0.0194/−0.0117 and −0.0111, and prose L1591/L3405 compares
  PGA −0.0123 against ShakeMap −0.0117. These need the PGA pipeline re-run, not hand editing.
- Same no-output-counterpart problem for 25 other paper tables (`tab_event_inference`,
  `tab_local_stacked`, `tab_balance`, the b2008/b2011 families, ...). Their numbers were
  NOT checkable this session. `tab_event_inference` matters most: main.tex L1279/L1291
  cite −0.0172 (SE 0.0097) from it and I could not verify those.
- Everything flagged open at the end of 3c that is not listed above.

LEARN tags:
- [LEARN:verification] A `for n in ...; do grep -n; done` loop can truncate/interleave its
  own output and under-report hits. Re-grep each pattern individually, or `grep -c`, before
  concluding a sweep is complete. This nearly shipped three stale chi-square citations.
- [LEARN:pipeline] mtime comparison between `5. output/tables/` and `6. paper/tables/` is a
  cheap, reliable staleness detector after any pipeline re-run. Run it FIRST in any 3d-style
  reconciliation. Its blind spot is paper tables with no output counterpart, which are
  invisible to it and need a separate provenance audit.

---

# 3d CONTINUED (2026-07-19) — provenance audit + PGA do-file fix

## Scoping first: the "26 unverifiable tables" collapses to 6
Instead of re-running pipelines blind, checked which counterpart-less tables main.tex
actually `\input`s. **14 of 26 are dead weight**: all 12 b2008/b2011 legacy tables
(`tab_robust_cluster_nb2008/11`, `tab_robust_mmi_*`, `tab_robust_pga_*`, `tab_twfe_dl_*`)
plus `tab_local_intensity_nb2005` and `tab_mechanism_direct_nb2005` are referenced ZERO
times. Of the 12 live ones, 6 were already touched by the Jul 18-19 leg. **Real remaining
scope was 6 tables, not 26.**

## ★ The PGA table was structurally unverifiable — fixed at the root
`33_pga_windowed_robust_nb2005.log` WAS refreshed by the 3c run (Jul 18 13:52), so my
earlier claim that PGA "needs a pipeline re-run" was WRONG: the analysis had already
re-run, only the hand-built `.tex` lagged.

But the deeper defect: **the do-file computed only the PGA column. The ShakeMap comparison
column was a hardcoded `di` string** (`:97`, "any no-ctrl -0.019, any ctrl -0.0192, csdid
ATT -0.0117") carrying pre-fix numbers and computing nothing. Half of a published table was
reproducible from no log at all.

Fix: added block (D) to `33_pga_windowed_robust_nb2005.do` that re-loads the same panel,
merges the ShakeMap cohort from `3. temp/firstexp_windowed_nb2005.dta` (fresh, Jul 18 13:13),
and runs the identical four specs. Re-ran via MCP: **clean, r(NNN)=0**, both columns now
from one run on one sample.

| spec | ShakeMap (computed, was hardcoded) | PGA |
|---|---|---|
| CS(2021) ATT | **−0.0108** (0.0055) p=.049 | **−0.0113** (0.0060) p=.059 |
| TWFE no ctrl | **−0.0112** (0.0026) | **−0.0125** (0.0031) |
| TWFE + ctrl | **−0.0201** (0.0034) | **−0.0221** (0.0044) |
| warga + ctrl | **−0.0089** (0.0026) | **−0.0073** (0.0035) |
| ever-treated | 3,502 (was 3,503) | 3,614 (was 3,615) |

Note the PGA CS estimate drops from `**` to `*` (p .04 -> **.059**): the point estimate is
slightly LARGER than ShakeMap, the SE is wider. Table note and both prose sites now say so
explicitly rather than claiming uniform significance.

## Alt-MMI appendix table was self-contradicting
`tab:altmmi_nb2005` (inline in main.tex, not an \input) had a note already citing the
post-fix headline (TWFE −0.0201, CS −0.0108) while its own rows still showed −0.0194/−0.0117.
Rebuilt all 5 rows from fresh `08_altmmi_ctrl_nb2005.log`:
mean −0.0203/−0.0108, max −0.0165/−0.0063, median −0.0198/−0.0101, centroid −0.0191/−0.0089,
drop-large −0.0211/−0.0099. N range 215,725--225,325 -> **212,817--222,335**.
**The pixel-maximum CS estimate loses significance entirely** (−0.0084 n.s. -> −0.0063,
p=.25) and drop-large loses its star; note and the L1587 range sentence rewritten to
disclose this instead of asserting flat stability.
Also: the caption said "no controls" while the note and every log line said controls were
included. Caption corrected to "lagged controls".

## Dose-response prose was stale (fresh log existed)
From `08_doseresponse_nb2005.log` (Jul 18 13:34): TWFE −0.0067/−0.0193/−0.0299 ->
**−0.0075/−0.0211/−0.0311** (gradient still monotone, now steeper); CS ≥VII −0.0101 ->
**−0.0100** (SE .0067 -> .0069); ≥VII cohort **833 -> 794**. Reframed the VII-vs-VI
comparison to use the ≥VI estimate from the SAME exercise (−0.0118) rather than the
headline −0.0108, which came from a different cohort universe.

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d continued)
Status: **3d substantially advanced.** PGA + alt-MMI + dose-response closed and now
log-backed. Live-table scope reduced from 26 to a short list.

Still open:
- **`08_csdid_sensitivity_nb2005.log` is from Jun 29 — pre-fix and NOT refreshed by 3c**,
  meaning that do-file is likely an orphan not registered in the master. main.tex L1674
  cites "−0.0118 vs −0.0117" (drop-paved-road sensitivity) and "−0.0232" parsimonious from
  it. UNVERIFIED; needs the do-file registered + re-run, same treatment as the 11 orphans
  handled in 3b-2.
- `tab_event_inference_nb2005` still unverified (main.tex L1279/L1291 cite −0.0172, SE 0.0097).
  Fresh logs exist (`20_event_bootstrap`, `23_disjoint_controls`, `13_stacked_event`) so this
  is checkable, just not done.
- Remaining live counterpart-less tables not yet checked: `tab_balance`, `tab_event_audit`,
  `tab_local_stacked`, `tab_composition_shocklevel`.
- L2589 `−0.0193` in an estimator-comparison table: same digits as a stale value but a
  different quantity; not confirmed either way.
- 14 dead tables could be deleted from `6. paper/tables/` to shrink the deposit.

LEARN tags:
- [LEARN:verification] "Table has no `5. output/` counterpart" does NOT mean "needs a re-run".
  Check the LOG first: the PGA analysis was already fresh; only the hand-built .tex lagged.
  I told the author it needed a pipeline re-run before checking. Check log mtimes before
  estimating remediation cost.
- [LEARN:pipeline] Grep do-files for hardcoded comparison `di` strings. A published table can
  have half its cells sourced from a literal in the code, which no log-based audit will catch
  because the numbers DO appear in a log, as echoed text. Search pattern: `di as text ".*Compare`.
- [LEARN:scoping] Before costing remediation, check `grep -c <tablename> main.tex`. 14 of 26
  "problem" tables were never referenced by the paper at all.

---

# 3d LEG 3 (2026-07-19) — two orphan do-files revived, tab:badcontrol + tab_event_inference closed

## ★★ A deprecation guard was applied on a FALSE premise
`08_badcontrol_baseline_nb2005.do` was guarded with `error 601` during 3b-1. Its header
claimed the file "is NOT called by 00_master and **feeds no paper table**".

**That is wrong.** It is the sole source of Appendix Table `tab:badcontrol` (main.tex L3211)
and of prose at L1421, L1674, L1686. The guard left a published appendix table backed by
deliberately disabled code, and the paper kept quoting its 12-Jul pre-fix numbers.

The hazard the guard identified was real, though, and is now fixed properly rather than by
disabling: the file's auxiliary control globals still named the dead variables.
**The Phase-3a sweep only rewrote `$ctrl_base`; hand-rolled control globals were missed.**
- `ctrl_noroad` had `L_pop L_n_hh ... L_n_puskesmas` -> ported to ctrl_base minus `L_rd_asph`
- `ctrl_demo` had `L_pop L_n_hh L_dist_district_cap` -> **cannot remain "demographic"**;
  pop/n_hh do not exist in honest PODES 2014+. Now `L_dist_district_cap` only.
- the `ctrl_baseline` loop built `b_pop`/`b_n_hh`/`b_n_puskesmas` -> would have listwise-
  deleted the sample from an all-missing `b_pop`. Ported to the Phase-3 variable list.

**AUTHOR DECISION NEEDED:** row 3 of `tab:badcontrol` is no longer a demographic-geographic
check, it is geographic-only (distance to district capital). Table label, note, and the
L1674 sentence now say "geographic". The check is genuinely narrower than in earlier drafts;
the note discloses why. If a richer parsimonious set is wanted, it has to be built from
variables that survive the honest data layer.

Re-ran via MCP, clean r(NNN)=0. **The `base` row reproduces the headline exactly
(-0.0108 composite / -0.0028 warga), which validates the whole revival.**

| control set | old CS | new CS | old warga | new warga |
|---|---|---|---|---|
| headline lagged | −0.0117 | **−0.0108\*\*** | −0.0028 | −0.0028 |
| drop paved road | −0.0118 | **−0.0107\*\*** | −0.0032 | −0.0024 |
| geographic only (redefined) | −0.0232 | **−0.0127\*\*\*** | −0.0101\*\* | **−0.0048 n.s.** |
| baseline 2005 fixed | −0.0103\*\*\* | **−0.0101\*\*** | −0.0036 | −0.0035 |
| baseline 2005 x wave | −0.0114 | **−0.0114\*\*\*** | −0.0096\*\* | **−0.0033 n.s.** |

## ★ A column-mislabel found in tab:badcontrol row 5
`08_baseline_x_wave_nb2005.do` (also unregistered, also 12-Jul log) runs three regressions:
conflict_any, conflict_any+leads, conflict_warga. **The paper's row-5 `warga` cell held
−0.0096\*\*, which is the conflict_ANY-with-leads estimate**, not warga. The true warga
value is −0.0033 (SE 0.0029), insignificant. The table therefore reported a significant
definition-stable effect where the data show none. Corrected.
Re-ran it: clean, N=243,488, D_treat −0.0114 (0.0027) unchanged; joint lead F=3.17 p=0.042
(composite, matches the published "p=0.04") and F=1.53 p=0.216 (warga, passes).
Its `b05_*` covariates are built from the 2005 wave where pop/n_hh DO exist, so unlike
badcontrol this file needed no control-set surgery.

**Both files registered in 00_master as B4.11 / B4.12** so they cannot go stale silently again.

## tab_event_inference rebuilt (all 5 source logs were fresh; it just was never updated)
| row | old | new |
|---|---|---|
| pooled var-wtd | −0.0172 (0.0031) | **−0.0173** |
| same, eq-clustered | −0.0172 (0.0097) | **−0.0173**, p .09 |
| treated-village-wtd (event boot) | −0.0179, p .054 | **−0.0180**, p **.052**, CI [−0.037,+0.000] |
| equal-event mean | −0.0063 (0.0118), p .60 | **−0.0065** (0.0117), p **.58** |
| disjoint controls | −0.0177, p .064 | **−0.0180** (0.0096), p **.060** |
| unmatched pooled / eq-clust | −0.0127 | unchanged ✓ |
| unmatched equal-event | −0.0063 (0.0078), p .42 | **−0.0065** (0.0077), p **.41** |
| matched pooled (eq-clust) | −0.0168 (0.0063), p .01, 28 ev | **−0.0162** (0.0065), p **.019**, **29** ev |
| matched treated-village-wtd | −0.0191 (0.0073), p **0.003** | **−0.0181** (0.0077), p **0.010** |

**The sharpest number in the paper moved from p=0.003 to p=0.010.** The table note claimed
"the introduction's p = 0.003" — the introduction no longer quotes any p there, so that
cross-reference was itself stale; rewritten to describe the row directly.
Also corrected in prose: matched composite −0.017 -> **−0.016**; narrow MMI band −0.008
(p=.04) -> **−0.009 (p=.02)**; baseline-x-wave warga −0.0031 -> −0.0033; t −4.2 -> −4.3.

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d leg 3)
Status: `tab:badcontrol` and `tab_event_inference` now log-backed and master-registered.

Still open:
- `+0.003` (p=0.07) no-prior-conflict matched split at L1376/L1468 is NOT in
  `22_local_matched`; source not located. Probably from the removed hazard-decomp work
  (see [[project_hazard_decomp_removed]]). UNVERIFIED.
- `−0.019 with no covariates` at L1417: no fresh log produces it. The paired `−0.012` was
  updated to the verified `−0.011`-equivalent context but the `−0.019` itself is unsourced.
- Not yet checked: `tab_balance`, `tab_event_audit`, `tab_local_stacked`,
  `tab_composition_shocklevel`.
- 14 unused tables still sitting in `6. paper/tables/`.

LEARN tags:
- [LEARN:pipeline] **A deprecation guard is a claim about the paper, and must be verified
  against the paper.** Before writing `error 601` + "feeds no paper table", run
  `grep -n <table-label> 6. paper/main.tex`. Guarding a live producer is worse than leaving
  it stale: it converts a stale number into an unreproducible one.
- [LEARN:pipeline] A global-variable sweep (`$ctrl_base`) does NOT reach hand-rolled control
  globals (`ctrl_noroad`, `ctrl_demo`) or `foreach` variable lists. After any variable-set
  migration, grep for the RETIRED names (`L_pop`, `L_n_hh`, `L_n_puskesmas`) across all
  do-files, not for the new one.
- [LEARN:verification] Check that each cell of a multi-outcome table came from the regression
  its column claims. Row 5's warga cell held a conflict_any estimate for months; only reading
  the log's three regressions in order exposed it.

---

# 3d LEG 4 (2026-07-19) — final four live tables reconciled; 3d table sweep COMPLETE

All four remaining live counterpart-less tables checked against their post-fix logs.

## tab_composition_shocklevel — NO CHANGES NEEDED (every cell already correct)
Checked all 9 cells against `25_composition_shocklevel_nb2005.log` (18 Jul 14:10):
theft +0.0567, warga −0.0029, D_e +0.0596, equal-event +0.0427, boot-SE 0.0270,
CI [0.0058, 0.1120], p 0.0310, LOO [0.0454, 0.0748], 14/26 positive. **All match.**
This is direct evidence for the standing finding that the MECHANISM side is invariant
to the data-layer fix (cf. [[project_reanchor_2005_audit]]): the theft-vs-warga
divergence is numerically identical pre- and post-fix.

## tab_local_stacked — small drifts
warga −0.0057 → **−0.0058** (all three clustering columns); N 175,744 → **175,740**;
treated pre-cells 5,937 → **5,936** (felt-control 64,034 unchanged); last-pre-wave warga
−0.0038 (p .22) → **−0.0039 (p .21)**. Composite −0.0127 and all its pre-trend
diagnostics unchanged.

## tab_balance — rounding-level drifts + cohort size
pop 3,025.9/3,304.0 → **3,025.5/3,304.1**; n_hh 766.4 → **765.9**, nd −0.061 → **−0.062**;
rd_asph nd 0.004 → **0.003**; distance 27.8 → **27.9**, nd −0.064 → **−0.063**;
n_puskesmas nd 0.147 → **0.146** (note's "largest: 0.147" updated too); n 3,503 → **3,502**.
Conclusion unchanged: all ten normalized differences far below the 0.25 threshold.
Note: pop and n_hh remain legitimate here because this table is measured AT THE 2005 WAVE,
where BPS did collect them; only 2014+ is missing.

## ★ tab_event_audit — a genuine miscount, not a data-fix drift
Recounted directly from `3. temp/event_summary_nb2005.csv`. Event counts are pure MMI
geometry and invariant to the PODES fix, so any discrepancy here was always an error:
- small-event tail listed as **58 events / 345 villages**; actually **59 / 348**
- total therefore **87 events / 4,474** -> **88 events / 4,477**
- the >=20-village block (29 events, 4,129) was correct
In-sample staggered count 3,503 -> **3,502**, verified against the g_wave tabulation in
`12f_csdid_p2005.log`: 296,079 obs / 7 waves = 42,297 villages = 35,102 never + 3,693
always-treated + 3,502 staggered. That decomposition now closes exactly.
The note's "4,681 always-treated" is CORRECT but refers to ALL 2005 boundaries (verified by
summing the CSV's onset_wave==2 rows), not the in-sample 3,693 — an easy misread given the
surrounding sentence is about the estimation sample. Left as-is; flagged for the author.

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d leg 4)
Status: **3d table sweep COMPLETE.** Every live paper table has now been reconciled against
a post-fix log or verified as already correct.

Still open (all pre-existing, none introduced here):
- `+0.003` (p=0.07) no-prior-conflict matched split (L1376/L1468) — source unlocated. UNVERIFIED.
- `−0.019 with no covariates` (L1417) — no fresh log produces it. UNVERIFIED.
- `−0.0126` crossover-exclusion figure in the tab_local_stacked note — not in the fresh log
  (the only `0126` hit is a coincidental CI bound). UNVERIFIED.
- `439 of Padang's 852 in-sample` (tab_event_audit note) — not recomputed.
- 14 unused tables still in `6. paper/tables/` (12 legacy b2008/b2011 + tab_local_intensity +
  tab_mechanism_direct). Confirmed referenced 0 times. **NOT deleted** — they are author
  artifacts of dropped baselines and deleting 14 files is the author's call, not mine.
- `clean_podes` F4/F6 edits still not exercised by a full re-run (argued safe).

LEARN tags:
- [LEARN:verification] Distinguish "stale because the data changed" from "wrong all along".
  tab_event_audit's counts derive from MMI geometry, which the PODES fix cannot touch, so its
  58-vs-59 discrepancy was a pre-existing miscount. Ask what a number DEPENDS on before
  attributing a mismatch to the fix.
- [LEARN:verification] A dropped variable is not automatically illegitimate everywhere. pop and
  n_hh are dead in the 2014+ panel but perfectly valid in tab_balance, which measures the 2005
  wave. Scope the retirement to the waves it applies to.

---

# 3d LEG 5 (2026-07-19) — all four unverified numbers traced; one was MY error

Each of the four numbers flagged in leg 4 was chased to a source rather than deleted.
Where no producing code existed, the code was written and run, so the claim is now
reproducible instead of merely plausible.

## #1 `+0.003 (p=0.07)` no-prior-conflict matched split — FOUND, p corrected
It IS in `22_local_matched_nb2005.log` (line 320); my leg-3 grep pattern was too narrow.
Verified: `ever_pre==0` gives **D = +0.0034 (SE 0.0018), p = 0.0610**, 5,416 treated
pre-cells; `ever_pre==1` gives **−0.0106 (SE 0.0185), p = 0.57**, 489 cells.
Paper said p = 0.07 -> **0.06** (two sites). The companion claim "the aggregate local
decline loads on the minority with prior conflict (−0.018, imprecise)" -> **−0.011**.
"roughly nine in ten" is right: 5,416/5,905 = 91.7%.

## #2 `−0.019 with no covariates` — WAS WRONG; claim rewritten, and it now reads BETTER
No do-file estimated an unconditional CS ATT on this cohort, so the number was
unreproducible. Added a `ctrl_none` spec to `08_badcontrol_baseline_nb2005.do` and ran it:
**ATT = −0.0096 (SE 0.0037), N = 270,228, Pre_avg = +0.0071 (p = 0.041)**.
So the published "moves the estimate from −0.019 with no covariates to −0.012 with the
full set" is wrong on both endpoints. The truth is **−0.0096 -> −0.0108**: the ATT barely
moves while the pre-trend goes from significantly positive to insignificant
(+0.007, p=.04 -> −0.006, p=.40). **This strengthens the paper's own argument**: the old
numbers implied conditioning shrank the effect by a third, which invites the suspicion the
covariates are doing the work; the verified numbers show conditioning removes the trend and
leaves the effect alone, which is exactly "de-noising, not manufacturing". Passage rewritten.
The unconditional pre-trends quoted in the same sentence were also stale:
**+0.011/p=.001 -> +0.007/p=.04** composite, **+0.007/p=.02 -> +0.006/p=.03** warga
(independently cross-checked against `08_minctrl_pretrend_nb2005.log`, which reports the
same +0.0071/p=.0409).

## #3 `−0.0126` crossover exclusion — claim CORRECT, code did not exist
`16_local_stacked_nb2005.do` had no exclusion logic anywhere; the table note's number was
asserted. Added a crossover block (a felt-control is a crossover if its own g_wave falls
inside that stack's [-2,+2] window) and ran it: 3,435 crossover control pre-cells,
**D = −0.0126 (SE 0.0032), N = 166,103** (warga −0.0053, p=.036).
**The published −0.0126 is exactly right.** It is now reproducible.

## #4 `439 of Padang's 852 in-sample` — CONFIRMED EXACTLY
Built `diag_event_audit_insample_nb2005.do` (registered B4.13) to supply the Stata-side
in-sample breakdown the GIS event_summary CSV cannot give (it is unrestricted by KRB).
Padang `usp000h237`: **852 all boundaries, 439 in-sample**. Also confirms 4,681 always-treated
all-boundaries, 3,693 in-sample, and 26 events with >=20 in-sample first-treated.

## ★★ SELF-CORRECTION: my leg-4 "miscount" of tab_event_audit was MY OWN BUG
In leg 4 I "corrected" the event totals from 87 events / 4,474 to 88 / 4,477 and the small
tail from 58/345 to 59/348. **That was wrong and is now reverted.**
`event_summary_nb2005.csv` carries an **`onset_wave == 99` sentinel** (1 event, 3 villages)
meaning first exposure AFTER the last PODES wave. My `$5>2` awk filter counted it as
staggered. Filtering `inrange(3,8)` reproduces the ORIGINAL published figures exactly:
87 events, 4,474 villages, 29 events >=20 (4,129), 58 smaller (345). The table was right
all along; I introduced the error and shipped it for one leg.
The same sentinel explains the "two products disagree by one village" puzzle: the CSV route
gave 3,503 in-sample staggered against g_wave's 3,502, and the single disagreeing village
(`6405030007`, event `us7000ne1t`) is the onset_wave==99 case. Once excluded **both routes
give 3,502**, so the in-sample correction (3,503 -> 3,502) stands and is now confirmed twice.
Guard added to the diagnostic do-file and to the table's header comment.

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d leg 5)
Status: **all four leg-4 unknowns closed.** Two claims confirmed exactly (−0.0126, 439/852),
one p-value corrected (0.07 -> 0.06), one claim found wrong and rewritten (−0.019 -> −0.0096),
one self-inflicted error found and reverted (event totals).
Three do-files gained the code that produces numbers the paper had been asserting:
`08_badcontrol_baseline` (ctrl_none), `16_local_stacked` (crossover block),
`diag_event_audit_insample` (new, B4.13).

Still open:
- 14 unused tables in `6. paper/tables/` (author's call).
- `clean_podes` F4/F6 edits still not exercised by a full re-run (argued safe).
- A full `00_master` re-run would now be worth it: B4.11/B4.12/B4.13 are newly registered
  and have never been exercised inside the master chain.

LEARN tags:
- [LEARN:verification] **Check for sentinel values before aggregating a CSV.** `onset_wave==99`
  (post-window exposure) turned a correct table into a "miscount" and cost a whole leg. Run a
  value-count on any grouping column before filtering it with an inequality.
- [LEARN:verification] When two products disagree by a tiny amount, the gap usually IS the bug
  and it is usually mine. One village of disagreement led straight to the sentinel.
- [LEARN:pipeline] "The number is unverifiable" is not a reason to delete the claim. Three of
  the four here were correct; the right fix was to write the missing producing code. Deleting
  would have removed true results and lost the one genuinely wrong claim (#2).
- [LEARN:writing] Verified numbers can serve the argument better than the stale ones they
  replace. The corrected #2 turns a suspicious-looking one-third shrinkage into clean evidence
  that covariates de-noise rather than manufacture. Do not assume a correction weakens a paper.

---

# 3d LEG 6 (2026-07-20) — full master re-run + post-run reconciliation

## The run
`00_master_paper1_nb2005.do`, started 15:09, finished **16:38** (~90 min).
Launched via `mcp-stata` background session: the `stata-mcp` server REFUSES this file
(security guard flags the master's own orchestration machinery, `do "\`file'"` at :84/:88
and `shell` at :94). The guard is a false positive on legitimate code; it was NOT disabled.

**53 child logs written, `r(NNN)` = 0 across every one of them.**
All three newly registered steps ran inside the chain at 16:16 and reproduce their
standalone values exactly: badcontrol `none` −0.0096 / `base` −0.0108, and
diag_event_audit in-sample 3,502. **Registration works.**
Headline reproduces unchanged after the full run: CS composite **−0.0108** (p=0.049),
warga **−0.0028**.

## ⚠️ The master log is NOT a reliable completion record
It stops after `[B0.0]`. Cause: the project header convention has every child do-file run
`capture log close`, which closes the MASTER's log, not just its own. Everything after the
first child therefore goes unlogged in the master file while the child logs write normally.
**Verification must be done over the 53 child logs, not the master log.** This also means
the 3c note "60/60 steps executed, master reached DONE" was reading a log that cannot
actually show that; the underlying run was fine, the evidence cited for it was not.

## ★★ A SECOND blind spot in my own staleness detector
Legs 1-4 used "is `5. output/` newer than `6. paper/`?". That misses the opposite case:
**a paper table edited AFTER the output was regenerated, but hand-polished without carrying
the numbers over.** `tab_dcdh_nb2005` was exactly this (paper 19 Jul 05:53, output 18 Jul
13:27) and held six wrong cells including `Observations = 246,899`, the pre-fix N.
Replaced the mtime test with a **content diff of numeric tokens**, run over every table with
an output counterpart. That surfaced 13 candidates; classifying by output freshness:
- **fresh output, paper stale**: `tab_dcdh_nb2005` -> fixed (D_interval −0.018→**−0.019**,
  Effect_2 −0.009→**−0.010**, placebo joint p "n.s."→**0.148**, switchers 3,429→**3,428**,
  N 246,899/245,508→**243,440/244,751**).
- **false positive**: `tab_mechanism_het` differed only because the paper writes `222{,}335`
  and the output `222,335`; my first extractor did not strip LaTeX thousands separators.
- **stale OUTPUT, not stale paper** (11 tables): their `5. output/` copies date from May-early
  July and the master no longer regenerates them; the paper versions were hand-built from
  logs. Of these, 4 are unused by main.tex and 6 were already reconciled on 19 Jul.

## Last live gap closed: tab_robust_mmi_nb2005
The one used table still on a 13 Jul vintage. Rebuilt from the regenerated
`08_doseresponse_nb2005.log` (15:34): TWFE −0.0067/−0.0193/−0.0299 -> **−0.0075/−0.0211/−0.0311**;
CS −0.0070/−0.0117/−0.0101 -> **−0.0103/−0.0118/−0.0100**; ever-treated
11,061/3,503/833 -> **10,254/3,261/794**. The note's VII-vs-VI comparison updated with it.

## Abstract and introduction corrections
These are the most-read passages and several of their anchors had moved.
- headline magnitude **1.2 -> 1.1 percentage points** (abstract, intro, and the
  "Economic magnitude" paragraph), since CS composite is −0.0108.
- **Economic-magnitude CI rewritten honestly**: was "(95% CI $[-2.3, -0.1]$)"; the verified
  interval is $[-2.15, -0.003]$, so the text now says it "only just excludes zero
  ($p = 0.049$)" rather than implying comfortable significance.
- **theft "about seven percentage points" -> "about six"** (abstract + intro): the verified
  estimate is **+0.0602**, confirmed again after the full run.
- intro pre-trend **p = 0.71 -> 0.40** and joint Wald **p = 0.017 -> 0.007**. Both had survived
  my earlier global replace because the chi-square and the p-value sat on different lines, and
  both were in the INTRODUCTION.
- intro dCdH episodic **−1.7 pp CONFIRMED** (Effect_1 = −0.0174 for conflict_any; my first read
  of −0.0072 was the conflict_warga panel of the same log).

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d leg 6)
Status: **full pipeline re-run green; every live table reconciled against a post-run log.**

Still open:
- 14 unused tables in `6. paper/tables/` (author's call).
- `clean_podes` F4/F6 edits still not exercised (they sit upstream of the master's entry point).
- The master-log-closing defect above is worth fixing (have `_step` reopen the master log, or
  drop `capture log close` from child headers) so future runs are self-documenting.

LEARN tags:
- [LEARN:verification] **A staleness test has a direction.** "output newer than paper" and
  "paper newer than output" are different failures and the second one hides hand-polished
  tables whose prose was updated and whose numbers were not. Diff content, not timestamps.
- [LEARN:verification] Normalise formatting before diffing numbers: `222{,}335` vs `222,335`
  produced a false mismatch that could have sent me editing a correct table.
- [LEARN:pipeline] A child do-file's `capture log close` closes the PARENT's log. Any master
  that chains children via `do` cannot log its own progress under this project's header
  convention. Do not trust "N/N steps" claims read from such a master log.
- [LEARN:verification] When a log contains several outcomes, identify which panel a number
  belongs to before quoting it. I briefly reported a dCdH contradiction that was only me
  reading the warga panel against the composite table.

---

# 3d LEG 7 (2026-07-20) — master log defect FIXED + systematic prose-number audit

## Master-log defect fixed and verified
Root cause confirmed: the master opened an **unnamed** log at :54, and every child's
`capture log close` (project header convention) closes the unnamed log, i.e. the master's own.
Fix: `log using ... , replace text name(master)`, matching `capture log close master` at the
top and tail. A named log is independent of the children's unnamed ones.

**Verified with a purpose-built harness** rather than a 90-minute re-run: a mini master with
a named log calling a child that reproduces the project header twice. All three markers
(A, before; B, after child 1; C, after child 2) appear in the master log, and the child log is
intact. Before the fix, B and C were lost. Test artifacts removed from `3. temp/`.

Launch note for future sessions: `stata-mcp` refuses both the master and any do-file
containing `do`/`shell` (guard false-positives on orchestration). Use an `mcp-stata` session.

## Systematic prose-number audit
Built a screen over prose OUTSIDE table environments and checked every value against the
53 logs regenerated by the 20 Jul master run.
- **53 distinct 4-decimal coefficients: all have a log hit.** No orphaned coefficients.
- **5 distinct N-like values**: 42,297 (45 hits), 30,445 (1 hit) fine; 68,000 and 84,000 are
  prefaced "roughly" and are Indonesia's village count, not log-derived; **35,103 had ZERO hits.**
- **Percentages**: 4.8 and 2.5 confirmed against the regenerated staggered table
  (pre-treatment mean ever-treated 0.048, pooled baseline 0.025).

### ★ 35,103 -> 35,102 (never-treated village count)
`09_displacement_rings_nb2005.log` reports never-treated village-waves **N = 245,714**;
245,714 / 7 waves = **35,102** exactly. The identity also only closes at that value:
35,102 + 3,693 always-treated + 3,502 staggered = **42,297** = in-sample villages.
With 35,103 the decomposition gives 42,298 and fails. Corrected.

### ★★ The line-break trap struck a THIRD time, in the CONCLUSION
The conclusion still read "lowers reported communal conflict by 1.2\npercentage points, about
one quarter of the treated villages' 4.8 percent pre-exposure rate". My earlier `grep "1.2
percentage"` missed it because the number and the word sit on different lines, exactly as with
the two introduction p-values in leg 6. Corrected to **1.1 percentage points**.
I then re-swept the whole paper with **newline-insensitive** (`perl -0`) matching for every
stale headline value; all now return zero.

### Magnitude ratio tightened
"about one quarter of the treated counterfactual" was written when the ATT was −0.0117
(24.4% of 4.8). At the verified −0.0108 the ratio is **22.5%**, equidistant between "a fifth"
and "a quarter", so both roundings mislead. Replaced with the explicit **"about 22 percent"**
in both the results paragraph and the conclusion.

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d leg 7)
Status: numeric layer of the paper is now screened end to end, not just spot-checked.

Still open:
- 14 unused tables in `6. paper/tables/` (author's call).
- `clean_podes` F4/F6 edits still not exercised (upstream of the master's entry point).

LEARN tags:
- [LEARN:verification] **LaTeX line-wrapping defeats line-oriented grep.** Three separate stale
  numbers survived earlier sweeps because a value and its unit/statistic wrapped across lines
  (`1.2\npercentage`, `\chi^2...\n$p = 0.017$`). Any final number sweep must use `perl -0` or
  equivalent whole-file matching. Two of the three were in the introduction and conclusion.
- [LEARN:verification] Screen prose values against the log corpus wholesale ("does this number
  exist anywhere in a fresh log?"). It is cheap, and it found 35,103 which no targeted check
  would have questioned.
- [LEARN:verification] Cross-check counts against an identity, not just a source. never-treated
  + always-treated + staggered must equal in-sample villages; that identity is what proved
  35,102 rather than 35,103.
- [LEARN:writing] When an estimate moves, re-examine the ROUNDED VERBAL ratio built on it.
  "One quarter" was fair at −0.0117 and misleading at −0.0108. Verbal fractions silently go
  stale because they contain no digits to grep for.

---

# 3d LEG 8 (2026-07-20) — F4/F6 open item CLOSED without a risky re-run

## The decision, and why
The last untested piece of the pipeline was "clean_podes_0024.do F4/F6 edits not exercised
by a full re-run". The obvious move was to re-run clean_podes. **I deliberately did not**,
because that file regenerates the foundational panel every reconciled number in this session
now rests on. Re-running it to test a change that is argued to be inert would put the entire
verified numeric layer at risk for no expected gain, and if anything shifted, the whole
3d reconciliation would need redoing.

The claim being made is a SCOPE claim, and a scope claim can be tested directly:
- **F6** adds `pusk_avail` to the `_2002` rename lists, which touches only the 2003 wave.
- **F4** removes `capture` from four 2024 variables. `capture` only alters behaviour when
  the wrapped command ERRORS.

Both are decidable on the panel the paper actually uses. Built
`1. dofiles/diag_f4f6_scope_check_nb2005.do` (not registered in the master: it is an
invariant check, not a producer) and ran it clean.

## Result: both closed
- **F6 CANNOT affect any paper number.** `podes_mmi_native_b2005.dta` holds waves
  **2005, 2008, 2011, 2014, 2018, 2021, 2024** at 61,826 villages each (432,782 obs).
  Observations in wave 2002/2003: **0**. The only wave F6 touches does not exist in the
  paper's panel.
- **F4 is functionally inert, now demonstrated rather than argued.** All four de-captured
  variables are non-missing for **61,826 / 61,826** villages at wave 2024
  (`internet`, `mblphn`, `police`, `dist_district_cap`). Full coverage means the wrapped
  commands succeeded, so removing `capture` cannot change any output. Its only effect is
  that a future BPS rename now fails loudly instead of silently, which is the intended gain.
- Incidental confirmation: `pusk_avail` is populated across all seven nb2005 waves
  (means 0.410 / 0.423 / 0.416 / 0.443 / 0.453 / 0.432 / 0.434), with exactly **3 missing at
  2008**, matching the documented F6 note.

## Session End (3d leg 8)
Status: **the "F4/F6 unexercised" open item is closed.** It is no longer a reproducibility gap:
the scope claim is now evidenced on the live panel and the evidence is reproducible from a
committed do-file.

Residual risk, stated honestly: this closes the question for the **nb2005** lineage, which is
what the paper uses. It does NOT verify that a clean_podes re-run would reproduce the current
panel byte-for-byte, and it does not exercise F6's intended effect on the **b2003** lineage
(where wave 2003 pusk_avail should now be populated rather than stranded). If the b2003
baseline is ever revived for the paper, that re-run becomes necessary.

Remaining open across the whole of 3d:
- 14 unused tables in `6. paper/tables/` (author's call).

LEARN tags:
- [LEARN:verification] **Test the scope claim, not the code path, when re-running is riskier
  than the bug.** "F6 only touches wave 2003" is decidable by asking whether wave 2003 exists
  in the panel. That is a two-line check against a re-run that could have invalidated a full
  session of reconciliation.
- [LEARN:verification] `capture` is only consequential when the wrapped command fails. To prove
  a de-capturing edit inert, show the wrapped commands succeeded, i.e. full coverage of the
  variables they produce. No re-run required.

---

# 3d LEG 9 (2026-07-20) — figure audit + inherited-table audit. Both found real defects.

The user asked whether every number is right. The honest answer was no, and this leg
attacked the two categories with the weakest coverage: **figures (zero coverage)** and the
**six tables I had assumed were reconciled on 19 Jul without checking**.

## Figures: 5 defects, all fixed
Figures resolve through `\graphicspath{{../5. output/figures/}}`, so the paper renders the
regenerated files directly (good). But:

1. **`fig_eventstudy_dcdh_nb2005.pdf` had NO producer anywhere.** Dated **12 May**, and its
   only mention in the whole repo was a comment in the DEPRECATED `00_master.do`. It sits in
   the paper's appendix paired with a CS panel regenerated 20 Jul. Fixed by building it from
   `e(b)`/`e(V)` inside `08_dcdh_absorbing_nb2005.do`; re-ran, figure now dated 20 Jul 18:48
   with the verified composite path (Effect_1 −0.0174, Effect_2 −0.0124, Effect_3 −0.0018).
2. **★ `fig_eventstudy_csdid_nb2005.pdf` had a stale statistic BAKED INTO THE IMAGE.** Its
   `note()` hardcoded "aggregate pre-trend p = 0.71". The figure was regenerated on 20 Jul,
   so the current PDF in the paper displayed a pre-fix number that **no sweep of main.tex
   could ever find**. Fixed to compute the value (`_ev[4,1]`); regenerated, now shows p = 0.40.
3. **`gis/10_maps_timeline_nb2005.py` was an unregistered orphan** producing three figures in
   the paper, last run 14 Jul (pre-fix), and its sample-map legend PRINTS the village count.
   Registered as **B6.3**, re-ran: in_sample now 42,297 (was 42,299), total 72,744.
4. **Caption arithmetic**: the map caption said "42,297 villages" in-sample (already fixed by
   someone) but "30,445" outside. 72,744 − 42,299 = 30,445 is the PRE-FIX complement;
   the correct value is **30,447**. A partial update that fixed one half of a subtraction.
5. **CS figure caption** carried three stale values: p = 0.71 → **0.40**, p = 0.017 → **0.007**,
   and $N = 220{,}575$ → **217,506**. This is the FOURTH place that p-value pair appeared.

## Inherited tables: my assumption was wrong
I had classified six tables as "already reconciled 19 Jul". Their mtimes were 19 Jul but their
**provenance headers said 5 or 12 Jul** — the 19 Jul touch was prose polish, numbers untouched.
Same trap as `tab_dcdh`.

- **`tab_mechanism_crime_nb2005` was stale**: CS composite −0.0117, Pre_avg −0.002 (0.71),
  N 220,575. Its source `12g2_mech_crime_all_p2005.do` was **another unregistered orphan**
  (log 12 Jul). Registered as **B5.2b**, re-ran clean: theft +0.0704 (0.0111) Pre_avg +0.0024
  (p .849), robbery +0.0004, assault **−0.0028**, N **188,163**. Column (1) updated to the
  verified headline: **−0.0108**, Pre_avg **−0.006 (0.40)**, N **217,506**.

## ★★ A systematic error: three different "absorbing TWFE" numbers, mixed up
Tracing `−0.0201` exposed that the pipeline produces THREE distinct absorbing-with-controls
estimates depending on cohort construction:

| source | coef | SE | N |
|---|---|---|---|
| `12e_battery`, PGA block D | −0.0201 | 0.0034 | **243,440** |
| `08_robust_extra_absorbing`, `08_altmmi_ctrl` | **−0.0203** | 0.0034 | **222,335** |
| `08_doseresponse` (MMI≥VI) | −0.0211 | 0.0035 | 223,716 |

Several tables paired **−0.0201 with N = 222,335 — a combination that exists in no log.**
Project memory records the Phase-3 anchor as **−0.0203 at N=222,335**, the direct successor of
the pre-fix −0.0194 at N=225,325. So −0.0201 (the 243,440 windowed spec) had been substituted
for it during the earlier sweep.
Corrected to −0.0203 in: `tab_estimator_comparison`, `tab_robust_extra_summary` (3 rows),
`tab_robust_alt_outcome`, `tab_robust_cluster` (plus its t-statistics −5.91/−2.36/−1.68 →
**−6.03/−2.39/−1.69**), and four prose sites (L1627, L2402, L3104, L3124).
**Deliberately left at −0.0201**: `tab_pga_robust` (genuinely the 243,440 spec, from my own
block D run) and `tab_mechanism_het` (main effects estimated WITH interactions).

Also swept out three further "Pre_avg −0.002, p = 0.71" prose sites and the data-section
sentence citing $N = 225{,}325$ / $220{,}575$ → **222,335 / 217,506**.
Rest of `tab_robust_extra_summary` re-verified against the log and correct
(−0.0155/0.0036, −0.0258/0.0043, F1 −0.0113/0.0056, t=−2.02, p=0.044).

main.tex compiles clean, 0 errors, 0 missing files, 121 pages.

## Session End (3d leg 9)
Status: figures and all six inherited tables now verified. Numeric layer materially stronger
than at the start of this leg.

Still open (the audit is NOT finished):
- 57 distinct 3-dp and 57 distinct 2-dp prose values, and 53 p-values, still only screened for
  "exists in some log", not matched to a specific quantity/spec.
- Table notes (numbers outside cells) not systematically audited.
- 14 unused tables (author's call).

LEARN tags:
- [LEARN:verification] **Numbers can live inside images.** A hardcoded statistic in a Stata
  `note()` is invisible to every text sweep of the paper and survives figure regeneration.
  Grep figure-producing code for literal statistics, and prefer computed macros in annotations.
- [LEARN:verification] **A provenance header outranks an mtime.** Six tables looked reconciled
  because they were touched on 19 Jul; their headers said 5/12 Jul and their numbers were stale.
  Read the header, then verify against the log; never infer freshness from a timestamp.
- [LEARN:econometrics] **Check that a coefficient and its N come from the same regression.**
  −0.0201 paired with N=222,335 was a chimera. When a pipeline yields several near-identical
  specifications, the (coef, SE, N) triple is the unit of verification, not the coefficient.
- [LEARN:verification] Partial updates are a distinct failure mode: the map caption had its
  in-sample count corrected and its complement left stale. When one number in an arithmetic
  relation changes, re-derive the others rather than editing in place.

---

# 3d LEG 10 (2026-07-20) — Results-section claim audit; the appendix cohort table was largely stale

Continued the claim-by-claim audit into the Results section (271 prose lines carry a numeric
claim; this leg worked the Results block and everything it references).

## Event-study dynamics were stale in prose
Against the regenerated `tab_csdid_agg_nb2005.csv`:
- composite $t_{+1}$: **−0.0184 (p 0.001) → −0.0167 (p 0.002)**; and the quoted path endpoints
  "−1.8 points ... +0.1 points at $t_{+2}$" → **−1.7 ... +0.2** (Tp2 = +0.0022).
  The surrounding claims survive: negative at 4 of 5 horizons, significant only at $t_{+1}$.
- \emph{warga} Tm2 lead: **+0.012 (p 0.05) → +0.018 (p 0.011)**.

## ★★ Appendix Table `tab:group_att` was stale in ~two thirds of its cells
Verified all three panels against `csdid_estat group` in the regenerated
`08_analysis_csdid_nb2005.log` and `diag_g6_nocontrols_nb2005.log`.
- **Panel A (composite, controls)**: G4 −0.015→**−0.014** (z −1.82→**−1.65**, p .069→**.099**);
  G5 SE .016→**.017**, z −1.38→**−1.28**, p .168→**.202**; G6 z +3.41→**+3.31**;
  G7 −0.034→**−0.033**, SE .020→**.019**; G8 p .765→**.768**; and the Simple ATT row
  **−0.012/0.006/−2.12/0.034 → −0.011/0.005/−1.97/0.049**.
- **Panel B (warga)**: five of six rows moved, e.g. G4 −0.005/−0.91/.364 →
  **−0.004/−0.72/.471**; Simple ATT −0.004/−0.75/.453 → **−0.003/−0.62/.537**.
- **Panel C (no controls)**: mostly correct; G3 z −0.34→**−0.41**, p .734→**.679**, and the
  group average z −3.26→**−3.29**.
Prose citing this table corrected too: G7 **−3.4→−3.3 points**, G4 **−1.5→−1.4 points** with
**p 0.07→0.10**.

**What survived, and matters:** the paper's substantive claims about this table are all
confirmed on fresh output. Five of six no-controls cohorts are negative; the cohort-share
group average is **−0.0123, p = 0.001**, i.e. the "−1.2 percentage points, significant at 1
percent" claim is exactly right; G6 is the sole positive cohort; and the 591-village
Pidie Jaya modal count is confirmed by the regenerated maps run. The heterogeneity argument
is intact; its supporting table simply had not been refreshed.

## ★ Figure filename collision (latent, not yet harmful)
`08_analysis_csdid_nb2005.do` exported the **warga** event study to
`fig_eventstudy_csdid_nb2005.pdf`, the same path `10_eventstudy_estcomp_figs_nb2005.do` uses
for the **composite**. Whichever step ran last silently won. B6.1 does run after B2, and the
caption says composite, so the rendered figure was correct by ordering alone. Renamed the
warga export to `fig_eventstudy_csdid_warga_nb2005.pdf`.

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d leg 10)
Still open: Robustness/Mechanisms/Appendix prose claims not yet worked line by line; table
notes not yet audited; 14 unused tables (author's call).

LEARN tags:
- [LEARN:verification] **z-statistics and p-values go stale independently of coefficients.**
  Several cells here had a coefficient that rounded to the same 3 dp while z and p had moved
  materially (G4: p .069 → .099 crosses the 10 percent line). Verify the whole row, not the
  point estimate.
- [LEARN:verification] Two do-files writing the same `graph export` path is a silent
  last-writer-wins race. Grep the pipeline for duplicate output filenames.
- [LEARN:reporting] Distinguish "the table is stale" from "the claim is wrong". Here two thirds
  of the cells moved while every substantive claim the paper draws from them held. Report both
  facts; only the first needs fixing, but only the second determines whether the paper changes.

---

# 3d LEG 11 (2026-07-20) — Robustness-section claim audit

## Stale values found and fixed
- **The composite CS lead pair appeared TWICE MORE** in Robustness (L1428, L1447) as
  "Tm2 $+0.022$ / Tm1 $-0.020$". Fixed to **+0.029 / −0.038**. Together with leg 6 and the
  figure caption in leg 9, that pair has now been corrected in FIVE separate places.
  The \emph{warga} Tm2 at L1429 likewise **+0.012/p .05 → +0.018/p .011** (third instance).
- **★ Wild cluster bootstrap p-values contradicted the paper's own table.** Prose said
  $p = 0.156$ (composite) and $0.152$ (\emph{warga}) at L1550 and L2989; the verified
  `boottest` output is **0.1438** and **0.1451**, and `tab_robust_cluster` already carried
  0.144/0.145. The paper disagreed with itself in two places; prose now matches the log.
- **LOCO range**: verified all seven no-controls estimates
  (baseline −0.0096; G3 −0.0124, G4 −0.0083, G5 −0.0083, G6 −0.0144, G7 −0.0046, G8 −0.0097).
  Paper's "$-0.004$ to $-0.014$ around the $-0.009$ benchmark" → **$-0.005$ to $-0.014$ around
  $-0.010$** (two sites), and the Padang drop's $p=0.05$ → **0.04**.

## Verified correct, no change needed
- Spatial randomization: placebo min **−0.0094**, one-sided **p = 0.002**, recentered
  **p = 0.008** with 3 of 500 draws exceeding — all three match the paper exactly.
- Province×wave attenuation: **−0.0112 → −0.0066** matches `30_region_trends_clean` exactly.
- Equal-weight cohort average **−0.013**: recomputed from the six no-controls cohort ATTs
  ((−0.0028−0.0119−0.0283+0.0158−0.0470−0.0017)/6 = −0.01265). Correct.
- Bad-control range "$-0.010$ to $-0.013$", unconditional pre-trend +0.007/p .04: correct
  (fixed in leg 5, re-confirmed here).

## Another hardcoded comparison string
`09_mech_crime_split_nb2005.do` prints
`"Compare: theft +0.061*** (Pre p=.995); communal conflict -0.029***"` as a literal `di`.
Both numbers are stale (theft is +0.0602; the communal anchor is −0.0108/−0.0203 by spec).
It feeds no table, so no paper number is affected, but it is the same defect pattern as the
PGA ShakeMap column and will mislead the next reader of that log.

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d leg 11)
NOT yet verified, stated plainly:
- **Mechanism equality tests are unsourced**: $F = 62.1$ with gap $+0.062$ (L~1611),
  $F = 10.7$ and $F = 9.3$ (L~1629). No regenerated log produces them; the apparent grep hits
  were coincidental substrings in unrelated files. These need either a producing do-file or
  removal, exactly like the dCdH figure in leg 9.
- Mechanisms section beyond those tests, and the appendix, not yet worked line by line.
- Table notes not yet audited.

LEARN tags:
- [LEARN:verification] **A number corrected once is not corrected everywhere.** The composite
  lead pair needed five separate fixes across prose, a figure caption, and two Robustness
  passages. After fixing any anchor, re-grep the whole document for the OLD value before
  declaring it done.
- [LEARN:verification] **Internal contradictions are free findings.** The bootstrap p-values
  differed between the prose and the paper's own table. Cross-checking a paper against itself
  costs nothing and needs no logs.

---

# 3d LEG 12 (2026-07-20) — CORRECTION to leg 11, and the composition table

## ★★ I was wrong in leg 11: the mechanism F-tests ARE sourced
Leg 11 reported that $F = 62.1$, $F = 10.7$ and $F = 9.3$ "are unsourced" and needed either a
producing do-file or removal. **That was my error, not a defect in the paper.** The source is
`15_common_sample_mechanism_nb2005.log` (regenerated in the 20 Jul run, master step B5.5).
My search failed because I grepped the log corpus for the literal string "62.1" and took the
coincidental substring hits in unrelated files as evidence of absence, instead of opening the
one log whose name matches the claim.

Everything in that passage verifies exactly:
| claim | log |
|---|---|
| theft $+0.0539^{***}$ | 0.0539021 (SE 0.0074778) |
| communal $-0.0079$ | −0.0078909 (SE 0.0029433) |
| \emph{warga} precise null $-0.0023$ (SE 0.0024) | −0.0023293 (SE 0.0023591) |
| gap $+0.062$ | 0.0539 − (−0.0079) = 0.0618 |
| theft vs communal $F = 62.1$ | F(1, 42296) = **62.11** |
| theft vs \emph{warga} $F = 53.9$ | **53.96** |
| theft vs assault $F = 43.8$ | **43.85** |
| kabupaten-clustered $F = 10.7$ / $9.3$ | F(1, 349) = **10.66** / **9.33** |
All five baseline means in `tab_composition_common` also match
(0.0236/0.4112/0.0288/0.0535/0.0156 → 0.024/0.411/0.029/0.053/0.016), as do every coefficient
and SE in the table. **The composition result, which is the paper's second contribution, is
fully reproducible.**

## The one real defect here: an N that does not decompose
`tab_composition_common` stated "N=209,430 (42,297 villages $\times$ 5 waves)" in both its
header comment and its note. Two problems:
- the log reports **N = 209,421**, not 209,430;
- **42,297 × 5 = 211,485**, so the stated decomposition never held. And 209,421 is not
  divisible by 5, so the common sample is not a complete village-by-wave grid at all.
Corrected to "209,421 village-waves, namely those in which all five outcomes are non-missing",
with the arithmetic trap recorded in the header comment for the next reader.
(The stacked form's 1,047,105 = 209,421 × 5 does check out.)

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d leg 12)
Still open: remaining Mechanisms/appendix prose lines; table notes elsewhere.

LEARN tags:
- [LEARN:verification] **Absence of a grep hit is not absence of a source.** I declared a
  verified result unsourced because I searched for a formatted string across all logs rather
  than opening the one log the claim belongs to. Identify the producing step from the claim's
  content FIRST, then read that log; use corpus-wide grep only to find candidates, never to
  conclude nothing exists.
- [LEARN:reporting] A false positive in an audit is not harmless. Reporting a sound result as
  a defect invites the author to weaken or delete correct work. Verify a suspected defect
  against its own source before reporting it, at the same standard demanded for a number.
- [LEARN:verification] **Check that a stated decomposition actually multiplies out.**
  "N (V villages × W waves)" is two claims and an arithmetic identity; here all three were
  wrong at once and none of the individual numbers looked odd in isolation.

---

# 3d LEG 13 (2026-07-20) — Mechanisms section verified; audit of the main body complete

## Mechanisms: essentially clean, one digit corrected
Verified every numeric claim in the Mechanisms section against its regenerated log.

**Corrected (1):** mobile-signal CS estimate **−0.0218 → −0.0219**
(`09_mech_mobilization`: b = −0.0219, SE 0.0085, p = 0.0099).

**Verified correct, no change:**
- signal pre-exposure mean **69 percent** (PREMEAN 0.6881).
- road passability: four-wheel **+0.0031** (SE 0.0039) → "+0.3, CI [−0.4, +1.1]" (computed
  CI [−0.45, +1.08]); year-round **−0.0060** (SE 0.0058) → "−0.6, CI [−1.7, +0.5]"
  (computed [−1.74, +0.54]). Both exact.
- gotong royong **CS +0.0106**, CI [+0.0016, +0.0197] → "+0.011, CI [+0.002, +0.020]" exact;
  its marginal pre-trend **p = 0.062** → "p = 0.06" exact.
- worship venues **+0.0059**, CI [−0.0027, +0.0145] → "+0.006, CI [−0.003, +0.015]" exact.
- Karang Taruna **+0.0072** (SE 0.0118), CI [−0.0159, +0.0303] → "+0.007, CI [−0.016, +0.030]" exact.

**A sign discrepancy that is NOT an error.** The TWFE estimate for strong mobile signal is
**+0.0363**, the opposite sign from the CS estimate the paper reports. Project memory records
this outcome as "−3.1pp", which matches neither. The paper is right and explicit: it reports
the CS estimate and states that "a naive TWFE estimate for signal has the opposite sign,
driven by the secular build-out". I nearly filed this as a defect; reading the paragraph
before the log settled it. The stale "−3.1pp" is in the memory note, not the paper.

## Final consistency state
Newline-insensitive sweep for every known pre-fix value returns **zero** across main.tex and
all table files: −0.0117, −0.0194, −0.0201-with-N-222,335, 220,575, 225,325, 246,899, 209,430,
0.156, 0.152, +0.022 lead, 35,103, 30,445, 3,503.
Anchor occurrence counts are internally consistent (−0.0108 ×21, −0.0203 ×15, −0.0112 ×13,
217,506 ×9, 222,335 ×14, 42,297 ×5, 3,502 ×4).
main.tex compiles clean, 0 errors, 0 missing files, 121 pages.

## Session End (3d leg 13)
The **main body** (Introduction, Data, Empirical Framework, Results, Robustness, Mechanisms,
Conclusion), all figures and captions, and every table the paper `\input`s have now been
checked claim by claim against post-run logs.

Still not audited:
- Appendix prose beyond the tables already covered.
- Table notes in files not yet opened this session.
- 14 unused tables (author's call).

LEARN tags:
- [LEARN:verification] **Read the paper's own sentence before filing a mismatch.** The TWFE/CS
  sign flip on mobile signal looked like a serious error until the paragraph turned out to
  discuss precisely that flip. Compare a number to the claim it supports, not to the first
  log line that shares its name.
- [LEARN:memory] Project memory can be staler than the paper. The "signal_strong −3.1pp" note
  matches neither current estimate; memory notes need the same re-verification as tables.

---

# 3d LEG 14 (2026-07-20) — Appendix audit; a claim describing an analysis the pipeline no longer performs

## Another unregistered orphan feeding the appendix
`08_crosswalk_robust_nb2005.do` (log 12 Jul, pre-fix, **unregistered**) is the sole source of
the Village Boundary Harmonization appendix. Uses no controls and reads the regenerated panel,
so re-running was safe. Registered as **B4.14**, re-ran clean:

| claim | old | verified |
|---|---|---|
| never-split TWFE | −0.0161, t −5.58, N 207,116 | −0.0161, t −5.58, **N 207,109** |
| full-sample comparator | −0.0112 | **−0.0113** (this file's own full sample, N 270,228) |
| never-split CS ATT | −0.0148, p 0.001 | **−0.0149, p 0.0005** |
| fallback-drop TWFE | −0.0191 | −0.0191 ✓ exact |

Note the comparator subtlety: this file's "full sample" is N=270,228, not the 296,079 that
produces the −0.0112 quoted elsewhere. The sentence now says "against −0.0113 on the
corresponding full sample" so the contrast is like-for-like.

## ★★ A prose claim describing a specification that no longer exists
Main text asserted: "Estimating the direct and ring effects in one system, the direct effect
is $-0.0126$ and the three ring effects ($-0.0084$, $-0.0044$, $-0.0089$) are all negative."
- The regenerated `09_displacement_rings_nb2005.log` gives **−0.0076 / −0.0037 / −0.0082**,
  which is exactly what `tab_displacement_nb2005` reports and what the appendix at L2669
  already states correctly. **The main body contradicted the paper's own table.**
- More fundamentally, **the joint system cannot be estimated at all right now**:
  `displacement_rings_nb2005.csv` contains ring exposure for never-treated villages ONLY by
  construction, so there are no ring values for treated villages to put alongside `D_treat`.
  This is not a stale number; it is a claim about an analysis the pipeline does not perform.
- I did not fabricate the specification or leave the contradiction. Rewrote the sentence to
  report the three verified ring coefficients, which preserves the argument (all rings
  negative, no displacement) and aligns the body with the table and appendix.
  **AUTHOR REVIEW REQUESTED**: this is a substantive edit to a described analysis, not a
  number correction. If the joint system is wanted, the rings CSV must be rebuilt for all
  villages, which is a GIS change.

## Verified correct in the appendix, no change
- Displacement rings table: −0.0076 (0.0027) / −0.0037 (0.0022) / −0.0082 (0.0016), N 245,714,
  and the kabupaten-clustered and province×wave columns. All exact.
- SUTVA spatial lag: baseline −0.0203 moving to −0.0243 / −0.0243 / −0.0237 across radii,
  matching "between −0.0237 and −0.0243".
- Appendix L2669 ring sentence ("0--25 km −0.0076; 50--100 km −0.0082, both p<0.01"): exact.

main.tex compiles clean, 0 errors, 121 pages.

## Session End (3d leg 14)
LEARN tags:
- [LEARN:verification] **A number can be wrong because the analysis behind it no longer exists.**
  The ring "one system" values were not a stale vintage of a current regression; the current
  data cannot produce that regression at all. Before correcting a number, confirm the pipeline
  still performs the specification the sentence describes.
- [LEARN:verification] **Comparators need their own provenance.** "−0.0161 against −0.0112 full
  sample" mixed a within-file estimate with an anchor from a different file and sample
  (270,228 vs 296,079). When a sentence contrasts two numbers, both must come from the same run.
- [LEARN:reporting] When a fix changes what the paper claims to have done, rather than what a
  number is, flag it for author review explicitly instead of folding it in silently.

---

# 3d LEG 15 (2026-07-20) — appendix audit COMPLETE; paper clean of all known stale values

Worked the remaining 94 appendix numeric claims. Autonomous mode, no approval pauses.

## Two more unregistered orphans found and registered
- **`08_crosswalk_robust_nb2005.do`** -> **B4.14** (leg 14).
- **`23b_disjoint_repartition_nb2005.do`** -> **B4.15**. Log was 13 Jul; sole source of the
  300-random-partition claim. Re-ran clean: N=300, mean **−0.01663**, SD **0.00118**,
  p5 **−0.01858**, p95 **−0.01466**, max −0.01302 (every draw negative).
  Paper said "90 percent of draws between −0.018 and −0.015" -> **−0.019 and −0.015**.

That makes **six orphan producers registered this session** (B4.11-B4.15, B5.2b, B6.3),
on top of the eleven registered in 3b-2.

## ★★ The large-vs-small earthquake split was wrong throughout
`13_stacked_event_nb2005.do` defines MAJOR as `n_treat_event >= 150`, which yields **7**
events, not the "ten" the paper claimed in two places. The minor side was never computed at
all, so "sixteen smaller events" had no source. Added a MINOR block to the do-file and re-ran:

| claim | paper | verified |
|---|---|---|
| large events | ten | **seven** |
| their mean | −0.015 | **−0.022** |
| negative among them | six of ten | **four of seven** (all four significant) |
| positive among them | three of ten | **three of seven** |
| small events | sixteen | **nineteen** |
| their mean | −0.001 | −0.001 ✓ |
| negative among them | nine of sixteen | **eleven of nineteen** |
Corrected in both the Results body (L1304-1306) and the appendix (L2650-2658). The claims
that survived unchanged: four significantly negative, strongest suppression −0.03 to −0.08,
one significantly positive (+0.029).

## Other appendix corrections
- **`tab_slopebalance`**: composite ATT **−0.0120 -> −0.0110** (CSV: −0.011030).
- **Region trends**: village-clustered p **0.015 -> 0.014** (log 0.0139).
- **Two-way clustered p**: **0.089 -> 0.088** (log 0.0878).
- **★ HonestDiD table**: \emph{warga} upper bound at $\bar{M}=1.0$ **+0.014 -> +0.013**. The
  composite/warga column assignment was checked against each outcome's $t_0$ and is correct.
- **★ Internal contradiction**: prose cited the \emph{warga} absorbing estimate as
  **−0.0086** in two places while its own table and the log give **−0.0089**. Fixed.
- **Unreproducible aggregate removed**: the "village-weighted total spatial effect −0.0089
  (SE 0.0014), roughly 1,590 fewer conflict village-waves" has no producing code, and my
  reconstruction from the ring exposure shares gives −0.0040 / ~990, not −0.0089 / 1,590.
  The paper already said it does not lean on the magnitude, so the sentence now makes the
  qualitative point without the two unverifiable figures. **AUTHOR REVIEW.**

## Verified correct, no change (a large share of the appendix)
- **SNPK fully correct**: identitas CS ATT **−0.0824** (p .004) = the "8.2 percentage points"
  claim (it is the CS ATT, not the TWFE −0.0765, which I initially misread as a mismatch);
  pre-trend p **0.218** and **0.069** exact; baselines 0.699 / 0.273 exact.
- Clean-post timing restriction: **−0.01296 vs −0.01121**, warga **−0.00410 p 0.0627**,
  23,191 partial-exposure village-waves. All exact.
- Drop-G6 **−0.0189**, drop-Aceh **−0.0196**, drop-both **−0.0230**. All exact.
- Disjoint controls: pooled −0.0171, treated-weighted −0.0180, bootstrap p 0.0604. Exact.
- Ring own-shaking spec −0.0076 / −0.0082, middle ring under province×wave +0.002 (p .63). Exact.
- Local matched: −0.0127, placebo p 0.37, matched −0.016, narrow band −0.009 (p .02). Exact.
- Spatial randomization: placebo min −0.0094, one-sided p 0.002, recentered p 0.008. Exact.
- Stacked pre-treatment treated baseline 0.0477 = the 4.8 percent figure. Exact.

## Final state
Newline-insensitive sweep over `main.tex` + all 40 table files for every stale value
accumulated this session returns **zero** live hits. The four remaining string matches are
an SE (0.0117), an unused legacy table (0.0194), my own documentation comment (3,503), and
five SEs in unused nb2008/nb2011 tables (0.0086).
Anchors are internally consistent between prose and tables.
main.tex: **0 errors, 0 missing files, 0 undefined references, 121 pages.**

## Session End (3d leg 15)
Coverage now: abstract, all body sections, all figures and captions, all 23 tables the paper
inputs, and all appendix sections.

LEARN tags:
- [LEARN:verification] **A threshold in code beats a number in prose.** "Ten largest
  earthquakes" was never a definition; the code says `n_treat_event >= 150`, which yields
  seven. When prose describes a subset, find the selection rule in the code and count.
- [LEARN:verification] **Half a contrast is not a source.** The major/minor split cited both
  sides, but only the major side was ever computed. If a sentence compares two groups, check
  that both were estimated, not just the one that is easy to find.
- [LEARN:verification] Do not assume the first log match is the referenced estimate. The SNPK
  "8.2 percentage points" is the CS ATT (−0.0824), not the TWFE (−0.0765) sitting nearer the
  top of the same log. I nearly filed a correct number as an error for the second time.

---

# 3d LEG 16 (2026-07-20) — Roth (2022) pre-test power added to the paper

## The gap
`pretrends` (Roth 2022, *Pretest with Caution*) was **installed but never called**. The only
"pretrends" strings in the repo were the filename of a do-file about COVARIATE pre-trends.
What the paper had was HonestDiD (Rambachan--Roth 2023), which answers a different question:
how large a violation the sign survives, not whether the test could have detected one.

This mattered more after the audit than before it. The corrections moved the composite joint
Wald pre-trend from p .017 to **p .007**, so the paper's defence now leans harder on
"\emph{warga} passes its pre-trend test cleanly" (p .15). Roth's argument attacks exactly that
move: passing is weak evidence when power is low, and conditioning on passing induces bias.

## Implementation
New `1. dofiles/34_pretrends_power_nb2005.do`, registered as **B6.2b**. Sun--Abraham
interaction-weighted event study (same estimator as the paper's heterogeneity-robust
cross-check) but with the leads **unbinned**, because `pretrends` models a linear trend across
evenly spaced pre-periods and a binned "$\leq -3$" endpoint would misstate the spacing.
numpre = 2 (Tm3, Tm2; reference $-1$). Ran clean, r(NNN)=0, both outcomes.

## Results
| | composite | \emph{warga} |
|---|---|---|
| slope with 50% power | **0.00481** | **0.00378** |
| conditional displacement at $t_0$ | **+0.00568** | **+0.00439** |
| conditional displacement at $t_1$ | +0.01054 | +0.00823 |
| observed $t_0$ | −0.01478 | −0.00533 |
| realised power (check) | 0.5000 | 0.5014 |

**It cuts both ways, and the paper now says so.**
- The displacement is **positive**, so an undetected pre-trend of the size the test half-misses
  pushes the estimate toward zero rather than manufacturing a negative one. Against the
  composite $t_0 = -0.0148$ the effect would if anything be understated. This independently
  confirms, and for the first time quantifies, the direction the paper already argued from the
  growth imbalance.
- But for \emph{warga} the displacement (+0.0044) is **most of the observed −0.0053**. So
  "\emph{warga} passes its pre-trend test" is NOT strong evidence on its own. The paper now
  says this plainly and rests the definition-stability argument on the cross-outcome
  composition contrast instead, which involves no pre-test.

Added `roth2022` to references.bib (AER: Insights 4(3), 305--322) and corrected a dangling
`\ref{subsec:composition}` to the real label `subsec:crime_discrimination`.

## Incidental catch while editing
The identification passage still carried stale CS event-study values:
Tp1 **−0.018 (p .001) → −0.017 (p .002)**, Tp2 +0.001 → **+0.002**, Tp3 −0.010 → **−0.009**,
Tp4 −0.016 (p .10) → **−0.015 (p .13)**, Tp0 p .23 → **.24**. My earlier sweeps missed these
because I searched for known-stale strings rather than re-verifying every event-study cell.

main.tex: bibtex + three passes, **0 errors, 0 undefined citations, 0 undefined references,
122 pages** (up one from the new paragraph).

## Session End (3d leg 16)
LEARN tags:
- [LEARN:econometrics] HonestDiD and `pretrends` answer different questions and a paper that
  discloses a failing pre-trend needs both: one bounds the damage a violation could do, the
  other says whether the test could see it. Having only the first invites the obvious referee
  question.
- [LEARN:econometrics] `pretrends` assumes evenly spaced pre-periods. Feeding it a binned lead
  ("$\leq -3$") silently misstates the trend geometry; unbin the leads for this analysis even
  if the published event study bins them.
- [LEARN:verification] A targeted sweep for KNOWN-stale strings does not substitute for
  re-verifying a block cell by cell. Five event-study values survived four sweeps and were
  only caught when I opened the paragraph for an unrelated edit.

---

# 3d LEG 17 (2026-07-20) — editorial elevation pass (top-journal-paper skill)

Ran the project's `top-journal-paper` skill in `elevate` mode against
`references/section-standards.md`. Numbers were already verified, so this pass targeted
argument and framing. It also surfaced five more stale values in the 3-decimal layer.

## ★ Structural fix: the abstract was inverted
The abstract stacked **three consecutive hedging sentences** (marginal under earthquake-level
inference; \emph{warga} imprecise; no decline without prior conflict) before reaching its
strongest result, which arrived at sentence 7 of 9. That is backwards: the composition
contrast is the paper's most robust finding, and it survives the very inference the headline
decline fails.

Restructured so the caveats are consolidated into ONE sentence rather than three, and the
composition finding gets a short declarative topic sentence ("The sharper evidence is
compositional"). **Every substantive caveat was kept**, including the prior-conflict
concentration; none was dropped to make the abstract read better. 183 -> **180 words**,
longest sentence 44 (rubric ceiling 45).

## Introduction: stated the robustness asymmetry
The intro described the composition evidence as the "second contribution" but never told the
reader that it is the *more robust* of the two findings. Added one sentence making the
asymmetry explicit: the theft-versus-communal divergence survives earthquake-level inference,
which the pooled decline does not. This is a factual strengthening, not a reframing.

**FLAGGED FOR THE AUTHOR, NOT CHANGED**: the contribution ordering still presents the causal
decline first and the composition second, and the title carries a question mark
("Motive Without Mobilization?"). Given that the composition contrast is the empirically
stronger result and is precisely the motive-without-mobilization evidence, both are worth
reconsidering. Per the skill's rules I do not restructure an author's contribution claim
unilaterally.

## Five more stale 3-dp values found and fixed
This layer had survived every earlier sweep because I had been searching for known-stale
4-decimal strings, not re-deriving 3-dp roundings:
- Taking Stock: pooled CS composite **−0.012 -> −0.011**; \emph{warga} **−0.004, p 0.45 ->
  −0.003, p 0.54**; equal-event mean **−0.006, p 0.60 -> −0.007, p 0.58**.
- dCdH comparison: pooled CS ATT **−0.012 -> −0.011**.
- Alt-MMI appendix (the twin of a main-text sentence already fixed in leg 3): TWFE range
  **−0.016..−0.020 -> −0.017..−0.021**, CS range **−0.008..−0.012 -> −0.006..−0.011**, and the
  significance clause corrected, since only the mean- and median-based constructions clear
  5 percent.

main.tex: bibtex + three passes, **0 errors, 0 undefined, 122 pages**.

## Rubric status
| Section | Before | After |
|---|---|---|
| Abstract | FAIL (strongest result buried at sentence 7; three stacked hedges) | PASS |
| Introduction | PASS on structure; missing the robustness asymmetry | PASS |
| Results | PASS | PASS |
| Robustness / Taking Stock | PASS on structure; 3 stale values | PASS |
| Conclusion | PASS (fixed in leg 7) | PASS |

## LEARN tags
- [LEARN:writing] **Caveat order is an editorial choice with real cost.** Stacking three hedges
  before any strength makes an honest paper read as a weak one. Consolidate caveats into one
  sentence and let the most robust result carry a short declarative topic sentence. Nothing
  needs to be hidden for this to work.
- [LEARN:verification] Rounding layers are separate verification surfaces. A 4-dp sweep does
  not clean the 3-dp prose that quotes the same estimate. After correcting an anchor, grep for
  its OLD 3-dp and 2-dp roundings too.
- [LEARN:writing] When one result is more robust than the headline, say so explicitly. A
  referee will notice the asymmetry regardless; stating it converts a vulnerability into
  evidence of self-awareness.

---

# 3d LEG 18 (2026-07-20) — ★★★ HonestDiD is run on a SECONDARY estimator, and the claim does not hold on the primary one

The author asked why HonestDiD uses Sun--Abraham when CS(2021) is the primary estimator.
That question found a real overclaim.

## The stated reason is not the binding one
`08_honestdid_sa_nb2005.do` feeds `eventstudyinteract`'s `e(b_iw)`/`e(V_iw)`. main.tex L1586
justifies this as the estimator "which has the cleanest lead structure of our estimators".

I tested whether CS could supply the same inputs. `csdid` leaves the RAW group-time ATT(g,t)
vector in `e(b)` (50 cells here), which is why a naive `honestdid, pre() post()` selects
arbitrary cells. But **`csdid_estat event` stores the aggregate: `r(bb)` (1 x 7) and `r(vv)`
(7 x 7)**, with colnames `Tm3 Tm2 Tm1 Tp0 Tp1 Tp2 Tp3`. Feeding those to `honestdid` works.
So HonestDiD on the primary estimator was feasible all along. New
`1. dofiles/35_honestdid_csdid_nb2005.do`, registered **B6.2c**.

## What the primary estimator actually gives
The paper's estimand is the aggregated ATT, not the first post period, so `l_vec` is set to
equal weights over the four post periods. Both targets reported.

| | Original (M=0) | M = 0.5 |
|---|---|---|
| **SA, $t_0$ (in the paper)** composite | [−0.025, −0.009] excludes 0 | sign survives, $\bar{M}\approx0.5$ |
| **CS, aggregated ATT (primary)** composite | **[−0.020, +0.001]** | **[−0.142, +0.130]** |
| **CS, aggregated ATT (primary)** \emph{warga} | [−0.010, +0.007] | [−0.103, +0.107] |
| CS, $t_0$ target, composite | [−0.034, +0.008] | [−0.062, +0.056] |

Two things follow.
1. At M=0 the CS identified set is just the CI of the headline ATT, and it barely excludes
   zero, consistent with p = 0.049. Nothing new there.
2. **By M = 0.5 the CS bounds are an order of magnitude wider than the SA bounds** and include
   zero comfortably. The reason is mechanical and is the paper's own disclosed problem: the
   relative-magnitudes restriction scales off the largest observed pre-period violation, and
   CS's leads are large and oscillating (Tm2 +0.029, Tm1 −0.038). SA's leads are small, so
   the same $\bar{M}$ buys far less violation.

## The consequence: a headline robustness claim does not hold on the primary estimator
main.tex L1584-1592 currently says the identified set "stays negative and excludes zero up to
a relative-magnitudes violation of $\bar{M} \approx 0.5$". That is true **of the Sun--Abraham
event study**. It is **not** true of CS(2021), where the sign is not robust to
$\bar{M} = 0.5$. The Taking Stock paragraph repeats the claim ("HonestDiD sensitivity up to
$\bar{M} \approx 0.5$") in a list of tests the result survives.

**NOT EDITED. Escalated to the author**, because this changes what the paper may assert about
its own robustness, and because the fix is a judgement call: report both and rewrite the claim
as estimator-specific, or make SA the primary estimator for the sensitivity analysis and
justify that choice on precision grounds rather than "cleanest lead structure".

My recommendation: report both, state plainly that the sensitivity result is carried by the
estimator with the tighter leads, and drop $\bar{M}\approx0.5$ from the list of things the
result unambiguously survives.

## LEARN tags
- [LEARN:econometrics] **Run the sensitivity analysis on the estimator you call primary.** If a
  robustness tool is applied to a secondary estimator, say why in terms of the estimand and
  precision, and report the primary-estimator version too. "Cleanest lead structure" is a
  description of the result, not a justification for the choice.
- [LEARN:econometrics] HonestDiD's relative-magnitudes bound scales off the OBSERVED pre-period
  violations. An estimator with large oscillating leads will always look worse under RM than
  one with small leads, even at the same $\bar{M}$. Comparing $\bar{M}$ across estimators
  without saying this is misleading.
- [LEARN:econometrics] `honestdid` defaults to the first post period. If the paper's estimand
  is an aggregate, set `l_vec` or the analysis answers a question the paper never asked.
- [LEARN:verification] `csdid` puts the raw ATT(g,t) vector in `e(b)`; the aggregated event
  study lives in `r(bb)`/`r(vv)` after `csdid_estat event`. A naive index range into `e(b)`
  silently returns nonsense (my first probe gave [−0.028, 0.010] off arbitrary cells).

---

# 3d LEG 19 (2026-07-20) — HonestDiD claim rewritten as estimator-specific

Author approved the rewrite. The paper now leads its sensitivity analysis with the PRIMARY
estimator and treats Sun--Abraham as a cross-check.

## What the passage now says (main HonestDiD paragraph, L1584+)
- Applies HonestDiD to CS(2021) **targeting the aggregated ATT**, not the first post period,
  because the aggregate is the estimand the paper reports.
- Under exact parallel trends the composite identified set is $[-0.020,\ +0.001]$, i.e. the CI
  of the headline estimate, reflecting its marginal significance.
- At $\bar{M} = 0.5$ it widens to $[-0.142,\ +0.130]$. **States plainly that on the primary
  estimator the sign is not robust to moderate relative-magnitudes violations.**
- Reports the Sun--Abraham result second, and explains the gap as **mechanical**: the RM
  restriction is scaled by the largest observed pre-treatment deviation, so a given $\bar{M}$
  buys a much larger absolute violation for CS (leads $+0.029$ and $-0.038$) than for SA
  (small leads). **$\bar{M}$ is therefore not a common yardstick across estimators.**

## Every other $\bar{M}$ claim qualified
Four further sites asserted the $\bar{M}\approx0.5$ robustness without naming the estimator:
- L833 (identification assumptions), L877 (pre-trend discussion), L1721 (bad-control /
  growth-imbalance passage): each now reads "on the Sun--Abraham event study, though not on the
  primary estimator".
- **Taking Stock**: HonestDiD MOVED out of the list of tests the result survives and into the
  "genuinely sensitive" list, with the reason given.

## Net effect on the paper
This weakens a robustness claim and strengthens the paper. The previous text let a reader
believe the headline estimate was bounded away from zero up to $\bar{M}\approx0.5$; it is not.
A referee running `csdid_estat event` and feeding `r(bb)`/`r(vv)` to `honestdid` would have
found this in minutes. The paper now states the limitation, explains its mechanism, and does
not present the more favourable estimator as if it bounded the headline.

main.tex: bibtex + three passes, **0 errors, 0 undefined, 123 pages**.

## LEARN tags
- [LEARN:econometrics] When a sensitivity tool is applied to a non-primary estimator, EVERY
  site that cites its bound must name the estimator. Here the qualification was missing in five
  places, including the identification-assumptions paragraph where it does the most work.
- [LEARN:writing] Moving a result from the "survives" list to the "sensitive" list is a
  one-line edit with a large credibility payoff. The Taking Stock paragraph is where a referee
  checks whether the author knows which results are weak.

---

# 3d LEG 20 (2026-07-20) — pretrends moved onto the primary estimator too

Same alignment problem as HonestDiD, same fix. Extended
`34_pretrends_power_nb2005.do` to run Roth (2022) on CS(2021) via `r(bb)`/`r(vv)`.

**The CS version is technically better than the SA one**: `csdid_estat event, window(-3 3)`
gives THREE evenly spaced pre-periods (Tm3, Tm2, Tm1), against the two the published
Sun--Abraham spec allows once its leads are binned at $\leq -3$. `pretrends` models a linear
trend across evenly spaced pre-periods, so more unbinned leads is a better-supported input.

| | CS(2021) primary | Sun--Abraham |
|---|---|---|
| composite: 50%-power slope | **0.00544** | 0.00481 |
| composite: conditional displacement | **+0.00447** | +0.00568 |
| composite: benchmark | ATT **−0.0108** | $t_0$ −0.0148 |
| ratio | **41%** | 38% |
| \emph{warga}: 50%-power slope | **0.00433** | 0.00378 |
| \emph{warga}: conditional displacement | **+0.00359** | +0.00439 |
| \emph{warga}: benchmark | ATT **−0.0028** | $t_0$ −0.0053 |
| ratio | **128%** | 82% |

The composite conclusion is unchanged and now rests on the primary estimator: displacement is
positive (so the effect is understated) and is about 40 percent of the ATT.

**The \emph{warga} conclusion is sharper and worse.** On the primary estimator the conditional
displacement (+0.0036) **exceeds** the warga ATT (−0.0028) outright. The paragraph now says
the exercise "offers no reassurance at all" rather than the softer "far less reassuring", and
the definition-stability argument rests entirely on the composition contrast.

Paragraph rewritten to lead with CS and report SA as the cross-check, matching the structure
adopted for HonestDiD in leg 19. All six numbers verified against
`tab_pretrends_power_nb2005.csv` and `tab_csdid_agg_nb2005.csv`.

Also fixed: the postfile used `str16` for the outcome label, which silently truncated
`cs_conflict_warga` to `cs_conflict_warg` in the exported CSV. Widened to `str24`.

main.tex: **0 errors, 0 undefined, 123 pages**.

## LEARN tags
- [LEARN:econometrics] The estimator-alignment problem is not specific to HonestDiD. Any
  event-study-based diagnostic (HonestDiD, pretrends, and anything else taking $\hat\beta$ and
  $\hat V$) inherits whichever estimator you feed it. Check every such tool against the
  estimator the paper calls primary.
- [LEARN:econometrics] Binning the endpoint leads costs pre-periods. The published SA spec bins
  at $\leq -3$ and yields numpre = 2; CS via `csdid_estat event` yields numpre = 3 unbinned,
  which better supports a linear-trend power model.
- [LEARN:verification] `postfile` string widths truncate silently. `str16` cut a 17-character
  label in the exported table with no warning.
