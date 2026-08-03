# Paper 2 — Design Document

**Working title:** Faith after the Shock: Earthquakes, Religious Expenditure, and the Insurance Value of Religion in Indonesia

**Date:** 2026-08-03 · **Status:** design, pre-data. Susenas request to BPS pending; village ID assumed available.

**Supersedes:** the liquefaction → property price topic (Palu, Zone 4L). Retired because transaction-price data
for Palu is unavailable and the case gives only four affected kelurahan.

---

## 1. Central question

> I am studying **household religious expenditure after earthquakes** because I want to find out **whether
> religion functions as informal insurance against uninsured risk**, so that we can understand **how communities
> absorb shocks where formal insurance and state capacity are weak**.

One central question, one contribution. Everything else is mechanism or robustness.

## 2. Why the sign is ambiguous — the theoretical tension

Three channels give three different predictions. This is what makes it an economics paper rather than a
measurement exercise.

| Channel | Anchor | Prediction |
|---|---|---|
| **Income effect** | standard consumption theory | shock destroys assets/income → all discretionary ceremonial spending **falls** |
| **Club good / informal insurance** | Chen (2010, JPE) on Indonesia; Ager & Ciccone (2018, JEEA); Auriol et al. (2020, QJE) | shock raises the value of membership in a mutual-support institution → religious contributions **rise** |
| **Coping / "acts of God"** | Bentzen (2019, EJ) | religiosity rises as psychological response to salient mortal risk, independent of any insurance motive → **rises**, but through *personal* devotion rather than communal contribution |

## 3. Contribution relative to the literature

Bentzen (2019) measures **stated religiosity** in **subnational districts**. Chen (2010) uses IFLS (13 provinces)
and an **aggregate** shock (the 1998 crisis) with no spatial variation. Neither observes what households *pay*.

Four things this design adds:

1. **Revealed preference, not attitudes.** Expenditure in rupiah, from the consumption module used to construct
   official poverty statistics.
2. **Village-level treatment.** MMI aggregated to 2005 village boundaries — orders of magnitude finer than
   districts, using the crosswalk already validated for Paper 1.
3. **A within-block placebo that isolates the income effect.** See §5.2. No paper in this literature has this.
4. **Decomposition by cost and by communal-vs-personal character**, which separates the club-good channel from
   the coping channel (§7).

## 4. Data

| Source | Role | Status |
|---|---|---|
| **Susenas Modul Konsumsi (KP), Blok 4.2, items 304–310** | outcome | requested from BPS; **assume available with village ID** |
| Susenas Kor | household covariates, aid receipt, demographics | same request |
| **USGS event catalogue: 571 events, MMI > 5, 2000–2024, exact timestamps** | treatment timing | in hand |
| ShakeMap MMI/PGA → village aggregation | treatment intensity | pipeline exists (Paper 1) |
| **PODES 12 waves (1990–2024)** | village covariates, religious composition, places of worship, R1302B | in hand |
| KRB village-level (`KRB - desa.dta`), VS30 | hazard-zone controls | in hand |
| GHS-BUILT-S | physical damage proxy | in hand |
| 2005-boundary crosswalk | merge key | in hand, validated |

### 4.1 The outcome, exactly

Susenas KP Blok 4.2, item 304 *"KEPERLUAN PESTA DAN UPACARA/KENDURI"*:

| Item | Content | Classification |
|---|---|---|
| 305 | Perkawinan | non-religious |
| 306 | Khitanan dan ulang tahun | mixed → excluded from both indices in the main spec |
| **307** | **Perayaan hari raya agama** | religious, **communal** |
| **308** | **Ibadah haji (BPIH), umroh, perjalanan rohani** | religious, **personal, costly, lumpy** |
| **309** | **Upacara agama atau adat lainnya** | religious/customary, **communal** |
| 310 | Biaya Pemakaman | non-religious |

Constructed variables:

```
R  = 307 + 308 + 309                    religious ceremonial spending
N  = 305 + 310                          non-religious ceremonial spending  (306 excluded: mixed)
S  = R / (R + N)                        religious share of ceremonial spending
R_communal = 307 + 309
R_personal = 308
```

Years: 2010–2023 (14 annual cross-sections), plus `_sebelum 2010` if the layout harmonizes.

## 5. Identification

### 5.1 Core specification

Susenas is a repeated cross-section: households are not tracked and villages rotate in and out of the sample.
The design therefore does **not** rely on a village panel.

**Primary — within-kabupaten, within-year comparison:**

```
y_ivkt = α_kt + β·MMI_vt + X_i'θ + Z_v'δ + ε_ivkt
```

for household `i` in village `v`, kabupaten `k`, year `t`, with **kabupaten × year fixed effects** `α_kt`.

Identification comes from **variation in shaking intensity across villages within the same kabupaten in the
same year**. This differences out everything that operates at the kabupaten-year level: prices, aid programmes,
administrative response, provincial policy, and the position of Islamic holidays in the Gregorian calendar.

This is a stronger design than it first appears. Earthquakes produce steep MMI gradients over short distances,
so within-kabupaten variation is real. **Verify before committing** (§10, check 2).

**Secondary — village fixed effects** on the subsample of villages sampled in ≥ 2 years, as a robustness check
that within-village dynamics agree with the cross-village comparison.

### 5.2 The within-block placebo — the heart of the design

`R` and `N` sit in the **same consumption block**, share the **same recall period**, and are subject to the
**same reporting behaviour**. Estimate the identical equation for each:

- Income effect predicts **β_R < 0 and β_N < 0**, with similar elasticities.
- Insurance or coping predicts **β_R > 0 (or ≈ 0) while β_N < 0**.

The cleanest single parameter is the effect on the **share** `S = R/(R+N)`, which differences the income effect
out almost mechanically. Report `β_R`, `β_N`, and `β_S` together; `β_S` is the headline.

### 5.3 Estimator

Ceremonial spending has **many zeros** in any given recall period.

- **Main: PPML** (`ppmlhdfe`) on levels of `R` and `N`, absorbing kabupaten × year.
- **Share `S`:** estimated on households with `R + N > 0`, with the selection into that set reported as an
  outcome in its own right (extensive margin of ceremonial participation).
- ⚠️ **Do not lead with `log(1 + x)`** — the elasticity is not identified independently of the units when zeros
  are frequent (Chen & Roth 2024). Report it only as a robustness check, and state the caveat.

### 5.4 Dynamics

Event timestamps are exact and Susenas is fielded in **March**, so exposure can be defined by **months elapsed
between the earthquake and the survey window**. This gives a dynamic response profile at far finer resolution
than PODES's three-year waves — and finer than anything in the existing literature.

Estimate an event study in months-since-shock bins, with leads for the pre-trend test.

### 5.5 Treatment definition — and where the Stata manual becomes useful

Earthquakes **recur** and MMI is **continuous**, so Paper 1's absorbing binary construction
(`D_treat = wave_num ≥ g_wave`) is not the natural choice here.

- Continuous MMI in the main specification.
- **`xtswitchdid`** (de Chaisemartin & D'Haultfœuille 2026) for a heterogeneity-robust event study that
  accommodates **multivalued and non-absorbing** treatment — exactly the structure of recurring shaking.
  See §57 of the CAUSAL manual study notes.
- `xthdidregress` / `csdid` on a binarized absorbing version as the bridge to Paper 1's specification.

## 6. Threats to identification

| Threat | Why it matters | Test / remedy |
|---|---|---|
| **Selective migration** | survivors who stay may be poorer and more religious → composition, not behaviour | balance test on Susenas Kor demographics (age, education, household size) against MMI; PODES population change |
| **Sample selection into Susenas** | BPS may under-enumerate devastated villages | regress the probability a village appears in Susenas on MMI. **This is a first-order check, not a footnote.** |
| **Aid inflow** | raises income → could raise all spending | control for aid receipt; the within-block placebo also absorbs it, since aid would lift `R` and `N` together |
| **Reconstruction confound (PODES margin)** | mosques are often rebuilt first with disaster aid, so counts rise for supply reasons | keep Susenas expenditure as the primary outcome; treat PODES infrastructure as supporting evidence only |
| **Islamic calendar drift** | Idul Fitri moves through the Gregorian year, shifting what falls inside the recall window | absorbed by kabupaten × year FE; additionally interact majority religion × year |
| **Item 309 bundles "agama atau adat"** | measurement error | lead with 307 and 308; 309 as robustness |
| **Aftershock sequences** | repeated treatment within a short window | continuous cumulative MMI; `xtswitchdid` |

## 7. Mechanism tests — how to tell the three channels apart

**Test 1 — shaking versus damage.** The sharpest test available, and it needs both measures, which exist.
MMI captures **felt intensity and salience**; GHS-BUILT-S loss captures **material damage**. Include both.

- Response tracks **shaking, holding damage constant** → belief/salience (coping).
- Response tracks **damage, holding shaking constant** → loss and insurance demand.

**Test 2 — communal versus personal.** `R_communal` (307 + 309) is club-good-like: contributions to shared
observance. `R_personal` (308: hajj/umrah) is costly individual devotion with no mutual-support return.

- `R_communal` rises → club good / social insurance.
- `R_personal` rises → coping/belief.

**Test 3 — substitution with formal insurance.** Interact MMI with the presence of formal social protection
(PODES programme presence; Susenas aid receipt). The insurance channel predicts a **larger** response where
formal insurance is absent.

**Test 4 — religious homogeneity.** Herfindahl index from PODES R80101–R80107. A club good functions better in
a cohesive group, so the insurance channel predicts a larger response in homogeneous villages.

**Test 5 — across faiths.** PODES R802 gives the majority religion. Muslim (zakat, hajj) and Christian (tithes,
congregational funds) institutions differ in how they pool risk. Speaks to external validity.

## 8. Relationship to Paper 1 — and how to keep them separate

Paper 1 finds communal conflict **falls** while individual theft **rises**, with larger effects where religious
polarization is higher. Paper 2 offers a candidate account of the *communal* half: religious institutions absorb
and channel collective action.

**PODES R1302B records whether *tokoh agama* act as initiator or mediator in resolving village fights** — so the
link is directly testable in data already in hand.

⚠️ **Guard against Paper 2 being read as Paper 1's mechanism section.** The outcome here is religious
expenditure, and the question is about insurance under risk. The conflict link belongs in the discussion,
in one or two paragraphs, not in the identification.

## 9. Falsification and robustness

- **Placebo timing:** assign counterfactual earthquake dates in years before the actual event.
- **Placebo outcomes:** consumption categories with neither religious content nor insurance role (tobacco,
  transport, communication). Effects there would indicate a general income or reporting artefact.
- **Pre-trends:** annual leads in the event study — feasible because Susenas is annual.
- **Hazard-zone controls:** KRB and VS30, to confirm the effect is the *shock*, not standing exposure to risk.
- **Alternative bandwidths** of MMI thresholds; continuous versus binned treatment.
- **Village FE** on repeatedly-sampled villages.

## 10. Feasibility checks to run the moment data arrives — before any estimation

These determine whether the paper is viable. Run them first and report them honestly.

1. **Power.** How many villages with MMI ≥ 5 appear in Susenas KP in each year? Cross-tabulate sampled villages
   × exposure status × year. This number, not the 300k household sample size, determines the paper.
2. **Within-kabupaten MMI variation.** Distribution of the within-kabupaten standard deviation of MMI in
   affected kabupaten. If it is near zero, the kabupaten × year FE design collapses and the identification must
   move to across-kabupaten comparison with weaker controls.
3. **Village repeat rate.** Share of villages sampled in ≥ 2 years — determines whether the village-FE
   robustness check is available at all.
4. **Zero rates.** Share of households with `R = 0` and with `R + N = 0`, by exposure status. Drives the
   estimator choice in §5.3.
5. **Enumeration selection.** Probability a village appears in Susenas as a function of MMI (§6).

## 11. Pre-registered predictions — commit before seeing data

Following the practice already used in `2026-07-14_susenas_mechanism_analysis_plan.md`.

1. **β_N < 0.** Non-religious ceremonial spending falls after exposure — the income effect is real.
2. **β_S > 0.** The religious share of ceremonial spending rises.
3. **β_R is closer to zero than β_N**, and may be positive. The main claim does not require β_R > 0; it requires
   that religious spending is *defended* relative to non-religious spending.
4. **R_communal responds more than R_personal**, favouring the club-good channel over pure coping. *(Stated as
   the prediction; the reverse would be an equally publishable finding and must be reported as such.)*
5. **The response is larger where formal social protection is absent** and **where the village is religiously
   homogeneous.**
6. **The response tracks damage more than shaking**, once both are included.

If 1 and 2 fail, the paper does not exist in this form and the topic should be reconsidered rather than
respecified.

## 12. Open decisions

- Whether to include pre-2010 Susenas (layout harmonization cost versus longer panel).
- Whether item 306 (khitanan dan ulang tahun) belongs in `N` — circumcision is religiously framed for Muslim
  households. Current choice: exclude from both. Revisit with the data.
- Whether to add a village-level extensive-margin analysis on PODES places of worship as a companion section or
  to hold it out entirely, given the reconstruction confound.

## 13. Amendment needed in the BPS request

The current request file (`2. paper 1/5. output/tables/_unused/susenas_bps_variable_request_mechanisms.csv`)
covers aid and social protection but contains **no religious expenditure items**. The amendment must add:

> **Susenas Modul Konsumsi (KP), Blok 4.2, items 304–310** — full detail, all years 2010–2023, with village
> identifier: 305 Perkawinan; 306 Khitanan dan ulang tahun; 307 Perayaan hari raya agama; 308 Biaya
> penyelenggaraan ibadah haji (BPIH), umroh, perjalanan rohani; 309 Upacara agama atau adat lainnya;
> 310 Biaya Pemakaman.

Item 300 (*pungutan/retribusi*: iuran RT/RW, keamanan, kuburan) is worth adding alongside it as a local
public-good contribution measure.
