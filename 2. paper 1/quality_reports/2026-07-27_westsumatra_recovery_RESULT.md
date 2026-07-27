# Result: restoring West Sumatra removes the headline's significance

Date: 2026-07-27
Follows: `2026-07-27_clean2005_pipeline_audit.md`, `2026-07-27_r1101_nagari_layout_audit.md`
Logs: `2. log/audit_clean2005_{F,G,H}.log`, `2. log/clean_podes_0024.log`

---

## What was fixed

Three instances of the same latent bug, plus the nagari conflict harmonisation.

| file / line | defect | fix |
|---|---|---|
| `clean_podes_0024.do:11322` (nagari) | `order` put `year` inside the range of `foreach v of varlist type-conflict_intergroup`, so `year` became `year_2011` and was never restored | `year` moved before `type`; `cap ren year_2011 year` + `assert` |
| `clean_podes_0024.do:10924` (infra) | same pattern, range `area-n_mwiv_pusk` | same |
| `clean_podes_0024.do:11782` (infra merge) | `update` with no `keep()` admitted 9 infra-only records as fabricated villages | `keep` master/match, count logged |
| `clean_podes_0024.do:11048` (jorong) | conflict placeholder `= .` pending layout audit | built from `r1101b{a,b,f}k2` per the BPS crosswalk |
| `12a:51` | `keep if year_podes >= 2005` retains missing | `& !mi(year_podes)` + assert |

Cross-validation built into the cleaner: the jorong-aggregated gate and the nagari
questionnaire's own gate must agree. They do, at **0.0617 vs 0.0617, with zero
nagari disagreeing** out of 648.

## Build verification

Cleaner ran 10:23 → 15:40, **0 errors, 0 assertion failures**.

| | before | after |
|---|---|---|
| pre-aggregate rows with missing `year_podes` | 657 | **0** |
| wave 2011 rows | 77,961 | **78,609** (+648) |
| prov-13 2011 rows missing the conflict gate | all | **0** |
| balanced panel | 61,826 × 7 = 432,782 | **62,283 × 7 = 435,981** |
| `in_sample == 1` | 296,079 | **299,201** |
| **province 13 villages** | **292** | **749** |

Every one of the +457 villages is in West Sumatra, which moves from 33% to 84% of
its 2005 universe. This matches the pre-fix simulation (§C1 of the pipeline audit)
exactly: predicted 62,283 and 749, obtained 62,283 and 749.

---

## The consequence: the headline no longer holds

`reghdfe conflict_any d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)`

| sample | d6_w1 | SE | p | N |
|---|---|---|---|---|
| **published (pre-fix)** | **−0.0090** | 0.0031 | **0.003** | 243,440 |
| **full sample (post-fix)** | **−0.0032** | 0.0032 | **0.325** | 245,657 |
| excluding province 13 | −0.0085 | 0.0032 | 0.009 | 241,737 |
| province 13 only | +0.0086 | 0.0104 | 0.409 | 3,920 |

**Nothing in the existing data was corrupted.** Excluding province 13 reproduces
−0.0085 (p = 0.009) against the published −0.0090: the rest of Indonesia is
unchanged. The entire shift is the arrival of West Sumatra.

### Why 1.7% of observations can do this

Province 13 holds **24.6% of all treated village-waves** (722 of 2,937) while
being **1.7% of observations**. Treatment is thin and geographically concentrated,
and West Sumatra is among the most heavily shaken provinces in the country.

Treated village-waves by wave:

| wave | rest of Indonesia | province 13 | prov-13 share |
|---|---|---|---|
| 2008 | 298 | 146 | 33% |
| **2011** | **738** | **570** | **44%** |
| 2024 | 281 | 6 | 2% |

At wave 2011, the single largest treated wave, West Sumatra supplies 44% of all
treatment. The Padang earthquake of September 2009 (M7.6) falls inside the
`w1 = (May 2009, May 2010]` window for that wave. The paper's identifying
variation was therefore missing nearly half of its largest treatment block.

### The difference is statistically significant, not noise

Interacting treatment with a province-13 indicator on the full sample:

```
d6_w1   = -0.0085  (SE 0.0032)  p = 0.008    <- effect outside prov 13
d6_p13  = +0.0229  (SE 0.0092)  p = 0.013    <- prov-13 differential
F(1, 42447) = 6.23,  Prob > F = 0.0126
```

West Sumatra's response is significantly different from the rest of Indonesia,
and of the opposite sign. In prov 13, conflict *rises* in the treated wave:
the conflict rate goes 0.0244 (wave 2008) → **0.0420** (wave 2011).

---

## How much of this is measurement, not behaviour

This must be stated plainly rather than resolved by assertion.

1. **Aggregation.** Nagari conflict is a max over a median of 5 jorong, so the
   prov-13 outcome sits at a higher level (0.0333 vs 0.0255). Village fixed
   effects absorb the level. Note the direction of any residual bias: a union
   over sub-units is *less* responsive to a force that lowers conflict in each
   sub-unit, so aggregation should attenuate a negative effect toward zero, not
   manufacture a positive one. It therefore does not explain the positive sign,
   though it does inflate the standard error.
2. **Unit heterogeneity.** The 292 incumbent prov-13 villages are desa/kelurahan;
   the 457 new ones are nagari. Whether the positive differential comes from the
   new nagari or was already present in the incumbent 292 is not yet tested, and
   should be before any interpretation is written.
3. **`n_raw_villages`** is 1.14 in prov 13 versus 1.11 elsewhere, so the
   2005-parent collapse is not behaving unusually there.

---

## What this means for the paper

The reduced-form headline as currently published rests on a sample that omitted
two thirds of one of Indonesia's most-shaken provinces, for a reason that was a
cleaning defect rather than a data limitation. With the province restored the
point estimate falls by 65% and is no longer distinguishable from zero.

This does not overturn the paper's mechanism work, and it does not mean the
negative effect is absent outside West Sumatra, where it survives at
−0.0085 (p = 0.009). What it means is that the headline claim must be restated,
and the West Sumatra contrast becomes a substantive finding in its own right
rather than an omission.

## Required next steps

1. **Do not** propagate to tables and text yet. First test whether the prov-13
   differential comes from nagari or desa units within the province (§2 above).
2. Re-run the full battery on the new panel: `00_master_paper1_nb2005.do`. Every
   downstream number, including CS(2021), the event study, Oster, Bacon, the
   spatial placebo and all mechanism estimates, is computed on the old sample and
   is now stale.
3. Re-run the pemekaran contamination test (§C2 of the pipeline audit) on the new
   sample, since the added villages are max-aggregated over sub-units.
4. Decide the framing: either the effect is heterogeneous with West Sumatra as a
   genuine exception worth explaining, or the pooled null is the headline. That is
   an authorial call, not a technical one.
