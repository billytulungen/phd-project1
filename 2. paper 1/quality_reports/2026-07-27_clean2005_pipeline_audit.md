# Audit: Raw → Clean Pipeline at the 2005 Baseline

Date: 2026-07-27
Scope: `clean_podes_0024.do` → `12a_collapse_podes_p2005.do` → `12b_merge_mmi_p2005.do` → `M1_dropin_2005_inputs.do`
Method: read-only. Every number below comes from a live Stata MCP run.
Logs: `2. log/audit_clean2005_{A,B,C,D,E}.log`
Do-files: `1. dofiles/audit_clean2005_{A,B,C,D,E}.do`

---

## Verdict

The 2005-baseline panel is **structurally sound and reproduces the published main
table to the digit**. Two defects are material and both trace to the same place:
the PODES 2011 *nagari* branch of the cleaner. One additional construction
artifact (pemekaran aggregation) is real in the data but, when tested, moves the
headline by 1.6% and does not threaten it.

| | |
|---|---|
| Balanced panel | 61,826 villages × 7 waves = **432,782** obs, no duplicates, no missing outcome |
| Retention from the PODES 2005 universe | **90.17%** (61,826 / 68,566) |
| Published headline reproduced | `d6_w1` = **−0.0090*** (0.0031), N = 243,440** — matches `tab_main_windowed_nb2005.tex` exactly |
| Drop-in file integrity | `podes_mmi_native_b2005` vs `podes_mmi_p2005_b2005`: **0 mismatches** on all 432,782 rows |

---

## C1 — West Sumatra is 67% absent from the panel (CRITICAL)

Province 13 holds **292 of its 893** 2005-universe villages in the balanced
panel (32.7%). Every other large province retains 85–99%. All 292 are
`in_sample == 1`, so this is a loss inside the seismic estimation sample, in the
province containing the Padang 2009 M7.6 earthquake.

Two chained defects cause it.

**Defect 1 — `year` is renamed away in the nagari branch.**
`clean_podes_0024.do:11322` orders the nagari variables as
`... desa_id desa type year topog ...`, then line 11340 runs

```stata
foreach v of varlist type-conflict_intergroup {
    ren `v' `v'_2011
}
```

`year` sits inside that varlist range, so it becomes `year_2011`. The block
explicitly restores `conflict_intergroup` and `conflict_warga` afterwards but
never restores `year`. After `append using nagari2011`, those rows have
`year == .`, and `gen year_podes = year` (line 17547) yields missing.

The desa branch at line 11665 gets this right and even carries the warning
comment: *"NB: conflict_* HARUS di-order SEBELUM `type` supaya tidak ikut
di-rename."* The same protection was never applied to the nagari branch.

Verified consequence: **657 pre-aggregate rows carry `year_podes == .`**
(648 in province 13, 8 in 91, 1 in 94). All 657 affected 2005 parents are
missing wave **2011** — exactly, 657/657.

**Defect 2 — the nagari conflict gate was never harmonized.**
`clean_podes_0024.do:11048-11065` documents this as a known placeholder: the
nagari questionnaire uses the `r1101` series rather than the desa `r1301`
series, and `conflict_intergroup` is left `= .` pending a layout audit. Verified:
of the 657 rows, `conflict_intergroup`, `conflict_warga` and `police` are
**0/657 non-missing**, while `pop`, `n_hh`, `any_hh_elec`, `internet` are
648/657 present. So the covariates were harmonized and the outcome was not.

**Latent trap.** `12a:51` uses `keep if year_podes >= 2005`. In Stata missing
satisfies `>= 2005`, so the 657 phantom rows pass that filter and enter the
collapse as a phantom wave. They are killed later only because the balance rule
`mi(conflict_intergroup) & year_podes >= 2008` also treats missing as `>= 2008`.
Two bugs happen to cancel. Any change to either rule turns this into silent
corruption.

**What a fix recovers** (simulated on the real pre-aggregate, replicating the
12a balance rule exactly):

| Scenario | Villages balanced | Province 13 |
|---|---|---|
| Current | 61,826 | 292 |
| Repair `year` only | 61,826 | 292 |
| Repair `year` **and** nagari conflict gate | **62,283** | **749** |

The year repair alone buys nothing: without the outcome, the villages still fail
the quality rule. The binding constraint is the `r1101` layout audit. Both must
land together, and they would raise West Sumatra from 33% to 84% of its 2005
universe. Note `police` is also unharmonized for nagari, so `L_police` would be
missing for those villages at wave 2014 and drop those cells from the controlled
spec.

---

## C2 — Pemekaran aggregation inflates conflict (MAJOR, but headline survives)

`12a:82` collapses children to the 2005 parent with `(max)` over the conflict
variables. A parent absorbing *k* children is coded as conflicted if **any** child
reports conflict, so its measured conflict probability is mechanically
`1 − (1 − p)^k`. The data match that formula almost exactly:

| children collapsed | conflict rate | `1−(1−0.0227)^k` |
|---|---|---|
| 1 | 2.27% | 2.27% |
| 2 | 4.84% | 4.49% |
| 3 | 6.26% | 6.66% |
| 4 | 7.93% | 8.78% |
| 5 | 9.92% | 10.85% |

This is not a level effect that village fixed effects absorb, because
`n_raw_villages` **grows over the panel**: 1.001 (2005) → 1.151 (2024). It
therefore generates a differential trend. Villages that ever experience
pemekaran show conflict rising 3.16% → 6.61% between 2005 and 2014, while
never-pemekaran villages move only 2.16% → 2.64%.

It also correlates with treatment. Under the headline spec,
`d6_w1` predicts `n_raw_villages` with coefficient **+0.0102 (SE 0.0023,
p < 0.001)**, and `n_raw_villages` predicts conflict at **+0.0139 (SE 0.0030,
p < 0.001)**. So the ingredients for bias are all present and significant.

**Tested impact on the headline:**

| Specification | `d6_w1` | SE | N |
|---|---|---|---|
| Published headline | −0.00897*** | 0.00306 | 243,440 |
| + `n_raw_villages` control | −0.00911*** | 0.00306 | 243,440 |
| Never-pemekaran villages only | −0.00836*** | 0.00312 | 215,566 |

The shift is **−0.000142, i.e. 1.6% of the estimate**, and it makes the result
slightly *more* negative. The headline is not driven by the artifact. But
`n_raw_villages` belongs in the robustness table as a disclosed row, because a
referee who notices the `(max)` collapse will ask, and "we checked" is a much
better answer than "it should be fine."

*(Note: under the older calendar-lag spec the first stage flips sign,
`L_D_mmi6` → `n_raw_villages` = −0.0566, and the artifact accounts for 13.5% of
that estimate. The windowed spec is materially cleaner on this dimension.)*

---

## C3 — Wave 2008 is the weak wave in the covariate layer (MAJOR)

Non-missing counts in the balanced panel, out of 61,826 per wave:

| variable | 2005 | 2008 | 2011 | 2014+ |
|---|---|---|---|---|
| `n_puskesmas` | 61,826 | **0** | 61,826 | full |
| `n_schl_sec` | 61,826 | **34,491** | 61,826 | full |
| `n_schl_prm` | 61,826 | **57,542** | 61,826 | full |
| `dist_district_cap` | **55,450** | 61,734 | 61,725 | full |
| `pop`, `n_hh` | 61,826 | 61,826 | 61,826 | **0** (structural, BPS stopped disseminating) |

`$ctrl_base` already routes around the worst of this: it uses `L_pusk_avail`
rather than `L_n_puskesmas` (the 2008 hole would otherwise delete wave 2011
entirely) and excludes `pop`/`n_hh`. That decision is documented in
`06_analysis_main_windowed_nb2005.do:24-27` and is correct. `pop`/`n_hh`
missingness is now honest — the fabricated-zero bug is confirmed gone, and the
`L_pop` assertions in `12a:258-266` actively enforce it.

Remaining exposure: `L_n_schl_prm` and `L_dist_district_cap` are in `$ctrl_base`
and carry the 2008/2005 holes, which is most of the gap between 296,079
in-sample obs and the 243,440 estimation N.

---

## C4 — Crosswalk anchor purity (MODERATE, disclose)

The panel unit is not purely a 2005 boundary for a small share of rows:

- **7,454 matched rows (1.37%)** use `anchor_method == "fallback_2003"`, where
  `build_chain_crosswalk_2005.do:404` assigns the 2003 parent id because no 2005
  link could be resolved.
- **9,926 crosswalk rows** point to an `id_parent_2005` that never appears in the
  2005 wave universe (76% of them the fallback rows).
- **12,241 pre-aggregate rows (2.2%)** match no crosswalk entry at all and become
  their own parent via `12a:63`. At wave 2005 this is harmless (the raw id *is* a
  2005 id); at later waves it produces singleton villages that fail balance.

Per-wave crosswalk match: 95.9% (2005), 97.3% (2008), 99.2% (2011), 98.7% (2014),
98.6% (2018), 97.5% (2021), 97.2% (2024).

This is a documented compromise, not an error, but the paper's boundary appendix
should state the 1.37% figure rather than implying a clean 2005 anchor throughout.

---

## C5 — Treatment timing and thinness (MODERATE)

Treated village-waves under the calendar-lag dummy `L_D_mmi6`, `in_sample == 1`:

| wave | 2005 | 2008 | 2011 | 2014 | 2018 | 2021 | 2024 |
|---|---|---|---|---|---|---|---|
| treated | 708 | 535 | 280 | 52 | 49 | 35 | 52 |

The calendar-year L1 only ever reads years 2004, 2007, 2010, 2013, 2017, 2020,
2023 — so it structurally misses Nias 2005, Yogyakarta 2006, Padang 2009 and
Lombok/Palu 2018. **The paper's primary treatment is not this variable**, and the
survey-windowed builder (`06_build_exposure_windowed_p2005.py`) is correct:
`w1(t) = (May[t−2], May[t−1]]`, which does capture Padang 2009 for wave 2011 and
routes Lombok/Palu 2018 into `w2` of wave 2021. Verified sound.

One secondary variable is not sound. `12b:106` builds `D_exposure_interval` over
`_eq_year > _prev_fy & _eq_year <= _wave_year - 1`, so **every wave year is
excluded from every window**: calendar 2005, 2008, 2011, 2014, 2018, 2021 and
2024 belong to no interval at all. Confirmed via `window_length` = 2 for most
waves (3 for 2018, 0 for 2005). For a "cumulative exposure since the last wave"
reading the lower bound should be inclusive, since events after the previous May
enumeration fall in the current reporting window. Either fix the bound or state
the exclusion where the variable is used.

Also worth a footnote: **44.4%** of in-sample `L_mmi_mean` values are exactly 0,
produced by the `missing → 0` fill at `12b:92`. The raster panel covers
2000–2024, matching the fill window exactly, so the fill is legitimate — but the
continuous treatment has a large construction-driven mass point at zero.

---

## C6 — `conflict_any` is not a distinct measure (MINOR)

`conflict_any` and `conflict_intergroup` have identical means at all seven waves.
For 2008+ the cleaner already builds `conflict_intergroup` as the union of the
warga/desa/suku subtypes, so the `(max)` in `12a:102` adds nothing. Do not
present them as separate outcomes.

---

## Confirmed sound

- Balance is strictly enforced: 0 villages with `n_waves != 7`, 0 duplicate
  `village_code × year_podes`, 0 missing `conflict_intergroup`.
- All conflict variables are in {0, 1, .}; `conflict == conflict_any` with 0
  violations.
- `in_sample` is time-invariant within village (0 violations); 296,079 obs
  in-sample, 2,723 with no KRB record.
- MMI lags fully populated, no out-of-range values, 0 outside [0, 10].
- Lag construction uses frames against `prev_wave`, correct for the uneven wave
  spacing; the `L_pop` assertions genuinely fire on fabricated zeros.
- `M1_dropin_2005_inputs.do` produces a byte-equal analysis file.

---

## Recommended order of work

1. **Nagari 2011 harmonization** (`r1101` gate + subtypes + `police`), then the
   `year` rename fix at `clean_podes_0024.do:11340`. They only pay off together.
   Expected: +457 villages, West Sumatra 292 → 749.
2. **Harden `12a:51`** to `keep if year_podes >= 2005 & !mi(year_podes)`, and add
   an `assert !mi(year_podes)` after the pre-aggregate load, so the phantom-row
   path can never silently reopen.
3. **Add `n_raw_villages` as a robustness row** in the main robustness table, with
   the never-pemekaran subsample alongside. Numbers are in §C2 and ready to use.
4. **Fix or document** the `D_exposure_interval` window bound (§C5).
5. **Disclose** the 1.37% `fallback_2003` share in the boundary appendix (§C4).
