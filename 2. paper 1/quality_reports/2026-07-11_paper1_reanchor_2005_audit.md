# Paper 1 — 2005 Re-anchor: Full Build + Battery Comparison (Phases A & B)

Date: 2026-07-11 (Phase A), 2026-07-12 (Phase B, full native rebuild)
All numbers are from actual Stata MCP / Python logs.

## What prompted this

Paper 1's analysis begins in 2005, but the panel unit is the **2003 parent village**
(`podes_mmi_native_b2005.dta` = hybrid: PODES outcome/controls at `id_parent_2003`,
MMI/KRB exposure native-2005 rolled UP to the 2003 parent). The cleaner documents this
as an unmet TODO (`clean_podes_0024.do:18379-18384`). We built the "true b2005" panel
anchored to `id_parent_2005` and re-ran the analysis to test whether conclusions hold.

## What was built (all additive; existing panel + paper untouched)

`1. dofiles/12_reanchor2005/`:
`12a` collapse PODES→id_parent_2005; `12b` direct native MMI/KRB merge; `12c/12c2` audit;
`12d` native window-aligned cohort; `12e` TWFE battery; `12f` CS staggered; `12g` mechanism.
GIS: added event-level dump to `gis/04a_mmi_spatial_join_native.py`, re-ran for 2005
(47 min) → `mmi_event_native_b2005.csv` (1.78M event-rows; 11,637 MMI≥VI hitting 9,158
villages); `06_build_exposure_windowed_p2005.py` → native survey-windowed exposure;
`09_build_mech_fresh_p2005.py` → mechanism panel at 2005.

Panels: `podes_panel_p2005_harmonized.dta`, `podes_mmi_p2005_b2005.dta`
(61,828 villages × 7 = 432,796; hybrid was 62,314 × 7). Build 0 errors; crosswalk match
97.7%; KRB missing 0.63%, MMI missing 0%. Within the KRB seismic (in_sample) subsample the
two anchors have nearly identical villages: **42,299 (2005) vs 42,254 (2003)**.

## Full comparison (2003 published vs 2005 native)

### A. Reduced-form main table (TWFE windowed, conflict_any) — INVARIANT
| Coefficient | 2003 published | 2005 native |
|---|---|---|
| `mmi_w1` (continuous) | +0.0004 | +0.0003 |
| **`d6_w1`** (MMI≥VI, t−1) | **−0.0078\*\*** | **−0.0085\*\*** |
| `d5_w1` (MMI≥V) | +0.0027 | +0.0031 |
| `d7_w1` (MMI≥VII) | −0.0093\*\*\* | −0.0096\*\*\* |
| `d6_w2` (distributed lag) | −0.0425\*\*\* | −0.0325\*\*\* |
| `d6_w1` on conflict_warga | (neg) | −0.0061\*\* |
| **`D_interval`** (full sample) | **−0.0200\*\*\*** | **−0.0193\*\*\*** |
| Oster: b(no ctrl)→b(ctrl) | stable | −0.0096 → −0.0085 (R² .21→.24) |
| Dose V / VI / VII | monotone | +0.008 / −0.008 / −0.010 |
| Drop-Aceh `d6_w1` | (neg) | −0.0090 (t−1.8) |

The reduced-form headline is invariant to the anchor.

### B. Staggered CS(2021) — ATTENUATES at native resolution (still negative)
| Estimate | 2003 published | 2005 native |
|---|---|---|
| CS ATT conflict_any (full) | −0.0288\*\*\* (0.0087) | **−0.0117\*\* (0.0055)** |
| CS ATT conflict_any (drop G6) | — | −0.0202\*\*\* (0.0072) |
| CS ATT conflict_warga | −0.0120 (0.0075) | −0.0035 (0.0046) ns |
| CS Pre_avg (parallel-trends) | −0.0029 ns | −0.0020 ns (any), −0.0024 ns (warga) |
| Estimable ever-treated villages | 2,959 (bridged) | **3,503** (native) |

The native-2005 cohort identifies MORE ever-treated villages (3,503) at finer resolution;
the additional marginally-exposed villages have weaker responses, diluting the pooled CS ATT
(≈ half the 2003 value). Dropping the G6 (Aceh Pidie Jaya 2016) cohort restores −0.0202,
in line with the invariant `D_interval` (−0.020). Sign and clean pre-trends are unchanged;
statistical strength weakens (5% not 1%; warga insignificant).

### C. Mechanism (theft/crime, no controls) — INVARIANT
| Estimate | 2003 published | 2005 native |
|---|---|---|
| crime_theft, TWFE D_treat | +0.061\*\*\* | **+0.0539\*\*\* (0.0075), t 7.2** |
| crime_theft, CS ATT | +0.061\*\*\* | +0.0704\*\*\* (0.0111) |
| crime_theft, CS Pre_avg | ns (p≈.99) | +0.0024 ns |
| crime_assault, TWFE | flat | +0.0016 ns |
| crime_robbery, TWFE | — | −0.0077\*\* |

Theft rises sharply while communal conflict falls; assault flat. The collective-vs-individual
discrimination mechanism is fully robust to the anchor.

## Verdict

- **Core reduced-form claim (strong shaking lowers communal conflict): robust.** Windowed
  `d6_w1` (−0.008) and full-sample interval TWFE (−0.019/−0.020) match the 2003 anchor.
- **Mechanism (theft up, assault flat): robust.** +0.054–0.070, clean pre-trend.
- **Staggered CS pooled magnitude: resolution-sensitive.** Native 2005 gives −0.012 (full)
  / −0.020 (drop-G6) vs published −0.029, because finer exposure adds marginal treated
  villages. Direction and pre-trends hold; significance weakens.
- **Parallel trends hold under both anchors.** Base rates and seismic-sample size ~identical.

**Implication.** No conclusion reverses. The paper's reduced-form and mechanism results are
boundary-invariant; the staggered ATT's exact magnitude depends on exposure resolution, which
is an honest robustness caveat (and consistent with the paper's existing G6-outlier
discussion). Recommended integration: a robustness subsection + appendix table reporting the
2005 re-anchor, rather than switching the primary anchor (which is unnecessary and would churn
a freeze-ready manuscript for numbers that, on the reduced form and mechanism, do not move).

## Files
Panels/inputs in `4. cleandata/` + `3. temp/`; do-files in `1. dofiles/12_reanchor2005/`;
result matrices `3. temp/p2005_battery_twfe.dta`, `p2005_csdid.dta`, `p2005_mech.dta`,
`reanchor2005_audit_results.dta`.
