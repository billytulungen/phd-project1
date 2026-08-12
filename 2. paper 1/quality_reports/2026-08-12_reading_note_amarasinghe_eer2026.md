# Reading Note: Amarasinghe, Raschky, Zenou & Zhou (2026)
## "How natural disasters spread conflict," *European Economic Review* 181, 105194

Date: 2026-08-12
Source read: full text, 64 pp (16-pp article + 48-pp online appendix), via Docling extraction.
All numbers below are transcribed from the paper's own tables, not restated from the abstract.

---

## 1. Design

| Element | Detail |
|---|---|
| Unit | ADM2 district × year |
| Panel | 5,944 districts, 53 African countries, 1989–2020 |
| Outcome | `Conflict` = 1 if ≥1 fatal UCDP-GED event in district-year |
| Treatment | `DIS` = 1 if EM-DAT natural disaster in district-year (droughts excluded from baseline) |
| Spillover treatment | `NDIS` = 1 if ≥1 neighbour had a disaster |
| Network | Altitude-adjusted inverse geodesic distance, row-normalised, truncated at 500 km |
| Estimator | Spatial Durbin Model (SDM), LPM, district FE + country×year FE |
| SEs | Conley (1999), 500 km spatial / 1 period temporal; also country×year clustered |
| Software | `reg2hdfespatial` (Stata 18); impacts via `spxtregress` + `impact` (Stata 19) |

Descriptives (Table A.2, N = 190,208): mean `Conflict` = 0.0367; `DIS` = 0.0580;
`NDIS` = **0.4526**. Raw conflict rate is 3.09% when `DIS`>0 vs 3.70% when `DIS`=0.

Disaster composition (Table A.1, n = 1,326): floods 886 (67%), droughts 174, storms 141,
landslides 52, **earthquakes 27 (2.0%)**, wildfires 25, extreme temp 13, volcano 5, wave/surge 3.

**Average district has 518 neighbours** under the 500 km cut-off (max 1,478).

---

## 2. Headline results

### Table 1, column (3) — preferred specification
| Term | Coefficient | Conley SE |
|---|---|---|
| `DIS_{i,t}` | −0.0027 | (0.0035) ns |
| `DIS_{i,t−1}` | **−0.0056**\*\* | (0.0030) |
| `NDIS_{i,t}` | **+0.0057**\* | (0.0035) |
| `NDIS_{i,t−1}` | **+0.0105**\*\*\* | (0.0037) |
| `NConflict_{i,t}` | +0.0049\*\* | (0.0025) |
| `NConflict_{i,t−1}` | +0.0080\*\*\* | (0.0025) |

N = 184,264. Against a 3.67% base, −0.56 pp ≈ **−15%** local decline.

Droughts (column 4) run the other way: `DIS_{t−1}` = **+0.0227**\*\*, with spillovers
+0.0116\* and +0.0234\*\*\*. Droughts raise conflict both locally and next door.

### Table 2 — LeSage–Pace decomposition
| | Coeff. | SE |
|---|---|---|
| Direct, `DIS_{t−1}` | −0.0058\*\*\* | (0.0022) |
| Indirect, `NDIS_t` | **+0.0899**\*\* | (0.0400) |
| Indirect, `NDIS_{t−1}` | **+0.1788**\*\*\* | (0.0494) |
| Total, `NDIS_t` | +0.0943\*\* | (0.0417) |
| Total, `NDIS_{t−1}` | +0.1877\*\*\* | (0.0508) |

This is the "net increase" claim. Note the indirect effect is **15–30× the direct effect**
in absolute size — because it aggregates the marginal effect across ~518 neighbours. The
net-positive conclusion is arithmetically driven by the breadth of the network, not by a
large per-neighbour effect.

---

## 3. What survives robustness, and what does not

Holds up:
- de Chaisemartin & D'Haultfœuille (2024) dynamic estimator (Table B.1): direct
  −0.0067\*\* / −0.0070\*, avg −0.0122\*\*; spillover +0.0082\*\* / +0.0089\*, avg +0.0120\*.
  Same signs, slightly larger than baseline.
- Negative-weight diagnostic (de Chaisemartin & D'Haultfœuille 2020): all direct weights
  positive; negligible share of spillover weights negative.
- Event study (Figure A.4): no pre-trends; local effect significant from t+1; spillovers
  persist to t+3. Roth (2022) power analysis: critical slope 0.00021 with 11 pre-periods
  (0.00043 in the conservative version).
- Including droughts, restricting to 2000–2020, ACLED instead of UCDP, small-district
  subsample, DFO flood data, night-lights controls — spillover pattern intact.
- Not mediated by economic spillovers (Table B.15): disasters have no significant effect
  on neighbours' night-time lights.

Does **not** hold up, and the paper is quieter about this than it should be:

1. **Spillover vanishes at short range.** Table B.12, 100 km cut-off:
   `NDIS_t` = −0.0022 (0.0020), `NDIS_{t−1}` = −0.0007 (0.0019) — both insignificant and
   *negative*. Spillovers only appear from 200 km and rise monotonically to 500 km
   (+0.0057\*, +0.0105\*\*\*). The direct effect, by contrast, is stable across all cut-offs.
2. **Spillover vanishes under contiguity and ethnic networks.** Table B.13:
   contiguity `NDIS_t` = −0.0017, `NDIS_{t−1}` = +0.0025, both ns; ethnic homelands
   −0.0006 and +0.0019, both ns. Only roads (+0.0053\*\*, +0.0040\*) and inverse distance
   reproduce the result. The authors attribute this to few connected-but-untreated
   districts, which is plausible but untested.
3. **The direct effect is fixed-effects fragile.** Table A.6: with district FE only,
   `DIS_t` = −0.0129\*\*\*; adding country×year FE collapses it to −0.0023 (ns). The
   headline negative effect survives only in the lag.
4. **No onset or termination effect** (Table B.11) — disasters shift neither the start
   nor the end of conflict episodes, only incidence.

---

## 4. Mechanisms

- Rent-seeking (Fig. 1 / Table B.16): displacement concentrates in *low-but-positive*
  night-light districts, in moderate-to-high agricultural suitability, and into other
  mining districts. Combatants relocate to neighbours offering comparable prizes.
  High-light districts show insignificant spillovers, read as stronger state capacity.
- Foreign aid (Fig. 2 / Table B.17): **OFDA receipt reverses the whole pattern.** With
  aid, conflict *rises* in the struck district and *falls* in neighbours. Aid restores
  lootable stakes at the epicentre. Echoes Nunn & Qian (2014).
- Theory (Appendix C): Tullock contest over networked battles, star and line topologies.
  Proposition 2: a fall in the prize `v_a` lowers total effort in district a and raises
  total battle intensity in adjacent district b, because efforts are strategic substitutes
  for the central player. Proposition 3 covers the aid reversal.

---

## 5. Critical assessment

- **This is a flood paper.** 67% of events are floods; earthquakes are 27 events (2%).
  Table B.6 column (3), earthquakes only: `DIS_t` = −0.0231 (0.0210) **ns**;
  `DIS_{t−1}` = −0.0061 (0.0255) ns; `NDIS_t` = +0.0290\*\* (0.0136);
  `NDIS_{t−1}` = +0.0107 (0.0111) ns. So for earthquakes specifically the *direct* effect
  is large in point estimate but statistically indistinguishable from zero.
- **Footnote 17 overstates.** It claims Table B.6 shows "earthquakes generate an immediate
  and much larger drop in conflict probability than other hazards." The point estimate is
  indeed ~6× the flood coefficient, but with SE 0.0210 it is not significant at any
  conventional level. The text treats an imprecise estimate as a finding.
- Outcome threshold: UCDP requires a dyad with ≥25 annual battle deaths and ≥1 fatality
  per event. The paper concedes this excludes exactly the low-intensity skirmishes that
  have "not yet spilled over," so diffusion is likely understated — but this also means
  the object is organised armed conflict, not communal disputes.
- EM-DAT treatment is manually geocoded with a precision score; only scores 3–4 retained
  (>96%). Disasters recorded at province level are assigned to *all* districts within,
  which mechanically inflates treated area and blurs the treated/control boundary.
- Binary spatial-lag SDM estimated by OLS: they acknowledge no ML/GMM spatial estimator
  exists for binary outcomes with spatial weights, so the endogenous spatial lag of the
  dependent variable is not instrumented.

---

## 6. Implications for Paper 1

### 6.1 It validates the 2026-08-12 design decision, independently

Section 4.1: "Our context differs: treatment — the occurrence of a natural disaster —
lasts for only one period, and districts may be treated repeatedly. **To our knowledge, no
existing estimator directly tackles negative weights in such a repeated-treatment
framework.**"

That is precisely Paper 1's situation: PODES earthquake exposure is non-absorbing and
recurring, not staggered adoption. A published EER paper stating that the staggered-adoption
toolkit (Callaway–Sant'Anna, Borusyak et al., Goodman-Bacon) does not cover this case is a
citable justification for abandoning the absorbing design — and for the within-event
approach adopted on 2026-08-12. Their fallback is the same one available here:
de Chaisemartin & D'Haultfœuille's weight diagnostic plus the 2024 dynamic estimator.

### 6.2 The SUTVA threat is real but scale-dependent — do not over-react

The naive reading ("spillovers break SUTVA, the whole ATT is biased") is **not** supported
by this paper at village scale. Their own Table B.12 finds *no* spillover at 100 km, and
Table B.13 finds none under contiguity. Indonesian desa are km-scale and the natural
neighbour definition is contiguity — the two settings where this paper finds nothing.

The correct inference is narrower and more useful: if displacement exists in Indonesia, it
should appear at inverse-distance weighting over tens-to-hundreds of km, i.e. across
kecamatan and kabupaten, not between adjacent desa. That is a testable, bounded claim.

### 6.3 Concrete tests worth adding to Paper 1

1. Build `NDIS` analogues at several radii (10 / 25 / 50 / 100 km) using the existing GIS
   layer from the spatial placebo, and add them to the main specification. If the local
   coefficient is stable and the spillover terms are null, SUTVA is defended with evidence
   rather than assertion.
2. Report the contiguity network *and* inverse-distance side by side, as they do — the
   divergence between the two is itself informative.
3. Test the aid moderator. PODES carries post-disaster aid variables; their Fig. 2 result
   predicts a sign flip where aid arrives. If Paper 1 finds the same reversal, that is a
   strong, theory-backed mechanism result rather than a decorative heterogeneity split.
4. Their Table B.11 finds no onset/termination effect. Paper 1 already removed the
   hazard/onset-recurrence decomposition as mean reversion — consistent, and worth one
   sentence citing them.

### 6.4 Magnitudes for the introduction

Their local decline is −0.56 pp on a 3.67% base ≈ **−15%**. Paper 1's verified figures are
−29.8% (gate) and −58.5% (`conflict_any`) of base. Paper 1's effect is 2–4× larger in
relative terms. That difference needs a sentence: plausibly outcome definition (organised
armed conflict with a 25-death dyad threshold vs PODES communal disputes) and unit scale
(ADM2 district vs desa).

### 6.5 Framing

Their paper is the closest published antecedent and it *agrees on the sign of the local
effect*. Citing it strengthens rather than threatens "Motive Without Mobilization" —
provided Paper 1 addresses displacement head-on rather than leaving it as an unexamined
assumption. The honest framing: the local decline is now documented in two independent
settings; what Paper 1 adds is the village-scale mechanism decomposition
(`conflict_desa` carrying 68% of the decline), which their district-level data cannot see
and which their own Section 5 explicitly says they cannot test.
