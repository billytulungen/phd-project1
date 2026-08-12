# NDIS Neighbour-Treatment Spillover Test, 10/25/50/100 km
Date: 2026-08-12
Do-files: `08_ndis_export_nb2005.do`, `gis/09b_build_ndis.py`, `09_ndis_spillover_nb2005.do`
Master steps: B4.6b, B4.6c, B4.6d
Logs: `2. log/08_ndis_export_nb2005.log`, `2. log/09_ndis_spillover_nb2005.log`
MCP verified: YES — every number below is transcribed from those logs. No estimates.

Design follows Amarasinghe, Raschky, Zenou & Zhou (2026, *EER* 181, 105194), Tables 1 and
B.12: own treatment and neighbour treatment enter the same equation, one column per
distance cut-off.

---

## 1. Construction (verified)

| Quantity | Value |
|---|---|
| Villages | 43,351 |
| Village-waves | 303,457 (7 waves, balanced) |
| Ever-treated villages | 13,063 |
| Never-treated villages | 30,288 |
| Centroid match | 303,457 / 303,457 (0 unplaceable) |
| NDIS output | 303,457 rows × 28 cols |

Neighbour density, which is what makes the radii comparable to the source paper:

| Radius | Mean other villages within r | Median | Max |
|---|---|---|---|
| 10 km | 56.1 | 36 | 504 |
| 25 km | 214.5 | 158 | 779 |
| 50 km | 587.5 | 450 | 1,861 |
| 100 km | 1,639.8 | 1,400 | 4,483 |

Amarasinghe's average district has 518 neighbours at their 500 km cut-off. Our 50 km
cut-off (587) is the closest match on connectivity, not our 500 km analogue. Indonesian
desa are roughly an order of magnitude denser in space than African ADM2 districts.

## 2. Pre-flight gate: PASSED

The risk was that NDIS saturates to 1 and is absorbed by wave fixed effects, in which case
a null would mean "no variation", not "no spillover". It does not saturate:

`ndis_abs` wave means rise from 0.2721 / 0.3118 / 0.3728 / 0.4667 (wave 2, r = 10/25/50/100)
to 0.3641 / 0.4486 / 0.5834 / 0.7931 (wave 8). Within-village SD after demeaning is
0.126 / 0.154 / 0.188 / 0.235 (absorbing) and 0.117 / 0.145 / 0.198 / 0.282 (episodic).
Every indicator retains identifying variation.

## 3. Reference reproduction: EXACT

`A0`, the no-neighbour column, returns **D_treat = −0.020236 (0.003284), N = 292,712**,
matching the Tier-B 2026-08-09 anchor of −0.0202359 (0.0032841), N = 292,712 to every
reported digit. The spillover columns are therefore perturbations of the true primary
specification, not of a lookalike.

## 4. Results

### Panel A — `conflict_any`, absorbing exposure (N = 292,712)

| Column | D_treat | SE | NDIS | SE | Shift in D_treat |
|---|---|---|---|---|---|
| No neighbour control | −0.020236 | 0.003284 | — | — | — |
| 10 km | −0.012732 | 0.004638 | **−0.009142** | 0.004086 | −37.1% |
| 25 km | −0.015793 | 0.003632 | **−0.006391** | 0.002403 | −21.9% |
| 50 km | −0.017627 | 0.003374 | **−0.004906** | 0.001845 | −12.9% |
| 100 km | −0.016749 | 0.003296 | **−0.011027** | 0.001518 | −17.2% |

The neighbour coefficient is **negative and significant at every radius**. Conflict falls in
nearby villages too. This is the opposite sign to Amarasinghe's displacement result.

### Panel B — `conflict_any`, episodic exposure (N = 292,712)

| Column | d6_w1 | SE | NDIS | SE |
|---|---|---|---|---|
| No neighbour control | −0.005499 | 0.002558 | — | — |
| 10 km | −0.015816 | 0.005963 | **+0.010576** | 0.005401 |
| 25 km | −0.012722 | 0.003812 | **+0.007504** | 0.002945 |
| 50 km | −0.009193 | 0.002921 | **+0.004195** | 0.001657 |
| 100 km | −0.005619 | 0.002675 | +0.000153 | 0.001052 |

Here the neighbour coefficient is **positive, decaying monotonically with distance, and
indistinguishable from zero by 100 km**, while own exposure becomes almost three times more
negative. That is the Amarasinghe displacement pattern, reproduced at village scale.

### Panel C — `conflict_desa`, absorbing exposure, waves 3–8 (N = 250,896)

| Column | D_treat | SE | NDIS | SE |
|---|---|---|---|---|
| No neighbour control | −0.019142 | 0.003231 | — | — |
| 10 km | −0.021335 | 0.004308 | +0.002800 | 0.003623 |
| 25 km | −0.019009 | 0.003462 | −0.000218 | 0.002038 |
| 50 km | −0.019673 | 0.003260 | +0.001290 | 0.001568 |
| 100 km | −0.017963 | 0.003237 | **−0.005624** | 0.001436 |

The focal outcome is the most robust of the four: D_treat moves by at most 11% and stays
significant, and the neighbour term is insignificant at 10, 25 and 50 km.

### Panel D — `conflict_desa`, episodic exposure, waves 3–8 (N = 250,896)

| Column | d6_w1 | SE | NDIS | SE |
|---|---|---|---|---|
| No neighbour control | −0.002743 | 0.001633 | — | — |
| 10 km | −0.011599 | 0.004398 | **+0.009077** | 0.004123 |
| 25 km | −0.008404 | 0.002663 | **+0.005897** | 0.002174 |
| 50 km | −0.006584 | 0.001944 | **+0.004425** | 0.001230 |
| 100 km | −0.003778 | 0.001736 | +0.001338 | 0.000754 |

Same displacement pattern as Panel B, same distance decay to zero.

## 5. Secondary specifications

**Kabupaten clustering** (`conflict_any`, absorbing): D_treat t = −1.48 (10 km), −2.21
(25 km), −2.64 (50 km), −2.59 (100 km). At the 10 km radius the direct effect is **no longer
significant** once SEs are clustered at kabupaten.

**Continuous neighbour share instead of the binary indicator** — the result that matters
most, and it is adverse:

| Radius | D_treat | SE | Share | SE |
|---|---|---|---|---|
| 10 km | −0.000554 | 0.008689 | **−0.023201** | 0.009520 |
| 25 km | −0.001079 | 0.006465 | **−0.025945** | 0.007572 |
| 50 km | −0.003528 | 0.005189 | **−0.027260** | 0.006712 |
| 100 km | −0.006169 | 0.004537 | **−0.029432** | 0.006668 |

With the continuous treated-share of neighbours in the equation, **own treatment collapses
to insignificance at every radius** while the neighbour share carries a large, significant
negative coefficient.

**Neighbour-conflict lag** (endogenous, reported for completeness): D_treat falls to
−0.0083 to −0.0089; the NConflict coefficient is 0.38 to 0.68, which is mechanical spatial
correlation in the outcome, not a causal channel.

## 6. Interpretation

Three findings, in order of importance.

**(a) The threat is real but has the opposite sign to the source paper.** Under the
absorbing specification the neighbour effect is *negative*: conflict falls near treated
villages as well as in them. Earthquake exposure appears to diffuse suppression rather than
displace violence. That reinforces "Motive Without Mobilization" substantively, but it also
means untreated comparison villages are contaminated in the *same direction* as the treated,
so the true local effect is smaller than the headline −0.0202. The 13–37% attenuation in
Panel A is the size of that contamination.

**(b) Displacement does exist, but only for episodic shocks and only at short range.**
Panels B and D reproduce Amarasinghe's pattern exactly: positive neighbour coefficient,
monotone decay, zero by 100 km. Their own Table B.12 found no spillover at their shortest
cut-off (100 km) and attributed it to scale. At village scale we find the mirror image:
spillover at 10–50 km, gone by 100 km. The two results are consistent once the difference in
spatial units is taken into account.

**(c) The continuous-share specification does not support a village-level interpretation.**
When neighbour exposure enters continuously, the own-treatment coefficient is
indistinguishable from zero at all four radii. This says most identifying variation is
regional rather than village-specific. It is the single most serious result in this exercise
and should not be buried. Two readings are possible and this test cannot separate them:
the effect is genuinely regional (an earthquake suppresses conflict across a whole area,
and assigning it to individual desa is a misattribution), or the share variable is close to
collinear with own treatment and is absorbing it mechanically. **Resolving this is the
required next step**, most directly by re-running with province × wave fixed effects and by
reporting the partial correlation between `D_treat` and `nshare_abs_r*`.

## 7. Bottom line

SUTVA is **not** cleanly defended. The binary-NDIS test passes in the sense that D_treat
keeps its sign, significance and rough magnitude, and `conflict_desa` (Panel C) is
noticeably the most robust outcome, which is good news for the current focal-outcome
decision. But the continuous-share specification and the 10 km kabupaten-clustered column
both put the direct effect at zero. The honest statement for the paper is that the local
effect survives neighbour controls in the specification closest to Amarasinghe's, and that
the estimate is not separable from a regional effect under a continuous exposure measure.

---

# ADDENDUM — Regional resolution, same day

Do-file: `1. dofiles/diagnostics/zz_ndis_regional_resolution_20260812.do`
Log: `2. log/zz_ndis_regional_resolution_20260812.log`. Diagnostic, not master-registered.
28 provinces, 361 kabupaten, 303,457 rows.

## A1. The continuous-share collapse was COLLINEARITY, not regionality

Partial correlation between `D_treat` and `nshare_abs_r*`, both residualised on village +
wave FE and the baseline-by-wave controls:

| Radius | Partial corr | Shared variance |
|---|---|---|
| 10 km | 0.9262 | 85.8% |
| 25 km | 0.8766 | 76.8% |
| 50 km | 0.8016 | 64.3% |
| 100 km | 0.7261 | 52.7% |

At 10 km the neighbour share and own treatment share 86% of their residual variance. That
specification cannot separate the two regressors, so its null on `D_treat` carries no
information about the design. **Reading (ii) confirmed; the continuous-share column should
be dropped as uninformative rather than reported as adverse evidence.** Adding province ×
wave FE does not rescue it (Block 3: `D_treat` t = −0.14 to −0.94), exactly as collinearity
predicts.

## A2. The effect is partly regional, and the scale can be named

`D_treat` alone, no neighbour variable present, under progressively stronger regional FE:

| Fixed effects | `conflict_any` | t | `conflict_desa` | t |
|---|---|---|---|---|
| village + wave | −0.020236 (0.003284) | −6.16 | −0.019142 (0.003231) | −5.92 |
| village + **province × wave** | **−0.014047 (0.003906)** | **−3.60** | **−0.016974 (0.003833)** | **−4.43** |
| village + kabupaten × wave | −0.007147 (0.004926) | −1.45 | −0.007458 (0.004442) | −1.68 |

Kabupaten-clustered, `conflict_any`: t = −3.18 (wave), −2.31 (province × wave), −1.21
(kabupaten × wave).

The effect **survives province × wave fixed effects for both outcomes** and does not survive
kabupaten × wave. The identifying variation therefore lives at a scale between province and
kabupaten, which is the natural footprint of a large earthquake.

How much variation each FE structure removes from `D_treat` (raw SD = 0.44478, mean 0.2716):

| Absorbed by | Residual SD | Share of raw |
|---|---|---|
| village + wave | 0.11253 | 25.3% |
| village + province × wave | 0.09179 | 20.6% |
| village + kabupaten × wave | 0.06935 | 15.6% |

Kabupaten × wave leaves 62% of the village+wave identifying variation, so its null is not
purely a no-variation artefact. But the SE rises 50% (0.003284 → 0.004926) while the point
estimate falls 65%. Both attenuation and power loss are real; this test cannot apportion
them, and the honest description is that the specification is demanding rather than fatal.

## A3. The "diffusion" reading of Section 6(a) is RETRACTED

Binary NDIS re-run under province × wave FE:

| Radius | `conflict_any`: D_treat | t | NDIS | `conflict_desa`: D_treat | t | NDIS |
|---|---|---|---|---|---|---|
| 10 km | −0.012722 (0.004891) | −2.60 | −0.001807 (ns) | −0.020971 (0.004635) | −4.52 | +0.005545 (ns) |
| 25 km | −0.014207 (0.004111) | −3.46 | +0.000289 (ns) | −0.018518 (0.003983) | −4.65 | +0.002936 (ns) |
| 50 km | −0.015186 (0.003928) | −3.87 | +0.003264 (ns) | −0.019084 (0.003824) | −4.99 | **+0.006887** |
| 100 km | −0.013185 (0.003900) | −3.38 | **−0.005549** | −0.016626 (0.003818) | −4.35 | −0.002433 (ns) |

Once province × wave shocks are absorbed, the **negative** neighbour coefficients at 10–50 km
reported in Section 4 Panel A **disappear**. They were regional co-movement, not a diffusion
of conflict suppression. Section 6(a) overstated the case and is corrected here: there is no
evidence of negative spillover at short range.

What survives is the displacement pattern of Panels B and D, and, for `conflict_desa`, a
positive neighbour coefficient at 50 km (+0.006887). Direction of any short-range spillover
is therefore *positive* (displacement), consistent with Amarasinghe, not negative.

## A4. Revised bottom line

SUTVA is defended more cleanly than Section 7 concluded, and the focal-outcome decision is
vindicated:

1. The continuous-share result is a collinearity artefact and carries no weight.
2. `D_treat` survives province × wave FE for both outcomes, with `conflict_desa` attenuating
   only 11% (−0.019142 → −0.016974) against 31% for `conflict_any`.
3. Under binary NDIS **and** province × wave FE, `conflict_desa` is the strongest result in
   the whole exercise: −0.0166 to −0.0210 with t from −4.35 to −4.99 at every radius.
4. The remaining genuine limitation is that the effect does not survive kabupaten × wave FE
   (t = −1.45 and −1.68). That should be disclosed, with the residual-variation numbers in
   A2 so a referee can judge attenuation against power loss.

Recommended for the paper: report `conflict_desa` with province × wave FE as a robustness
row, disclose the kabupaten × wave result honestly, and drop the continuous-share
specification entirely.

---

## 8. Files produced

- `3. temp/ndis_input_nb2005.csv` — 303,457 rows
- `3. temp/ndis_spatial_nb2005.csv` — 303,457 × 28, 42.0 MB
- `5. output/tables/tab_ndis_spillover_nb2005.tex` — 4 panels, 8,756 bytes
- Master registration B4.6b / B4.6c / B4.6d in `00_master_paper1_nb2005.do`
