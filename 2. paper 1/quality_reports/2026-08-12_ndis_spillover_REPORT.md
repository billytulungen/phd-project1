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

## 8. Files produced

- `3. temp/ndis_input_nb2005.csv` — 303,457 rows
- `3. temp/ndis_spatial_nb2005.csv` — 303,457 × 28, 42.0 MB
- `5. output/tables/tab_ndis_spillover_nb2005.tex` — 4 panels, 8,756 bytes
- Master registration B4.6b / B4.6c / B4.6d in `00_master_paper1_nb2005.do`
