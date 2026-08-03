# Paper 2 — Research Design

**Working title:** Faith after the Shock: Earthquakes, Religious Expenditure, and the Insurance Value of
Religion in Indonesia

**Date:** 2026-08-03 (rev. 2, after questionnaire verification) · **Status:** design, pre-data.

**Supersedes:** liquefaction → property prices (Palu, Zone 4L). Retired: no transaction-price data, only four
affected kelurahan.

---

## 1. Central question

> I am studying **household religious expenditure after earthquakes** because I want to find out **whether
> religion functions as informal insurance against uninsured risk**, so that we can understand **how
> communities absorb shocks where formal insurance and state capacity are weak**.

## 2. The theoretical tension — why the sign is ambiguous

| Channel | Anchor | Prediction |
|---|---|---|
| **Income effect** | consumption theory | shock destroys income → all discretionary ceremonial spending **falls** |
| **Club good / informal insurance** | Chen (2010, JPE, Indonesia); Ager & Ciccone (2018, JEEA); Auriol et al. (2020, QJE) | shock raises the value of membership in a mutual-support institution → contributions **rise** |
| **Coping / "acts of God"** | Bentzen (2019, EJ) | religiosity rises as response to salient mortal risk → rises, but through *personal* devotion |

## 3. Contribution

Bentzen measures **stated religiosity** at **district** level. Chen uses IFLS (13 provinces) with an
**aggregate** shock. Neither observes what households *pay*. This design adds:

1. **Revealed preference** — expenditure in rupiah, from the module used for official poverty statistics.
2. **Village-level treatment** — MMI on 2005 boundaries, via the crosswalk validated for Paper 1.
3. **A within-block placebo** that isolates the income effect (§6.2) — absent from this literature.
4. **A continuous exposure-share variable** from exact event timestamps against a 12-month recall (§5.3).
5. **Separation of the club-good channel from the coping channel** (§8).

---

## 4. VERIFIED DATA FACTS

*(Everything in this section was checked against the questionnaires and BPS metadata on 2026-08-03.)*

### 4.1 Outcome — Susenas KP, Blok IV.2, sub-block F

Always six items, order stable since 1999: perkawinan · khitanan+ulang tahun · **hari raya agama** ·
**haji/umroh** · **upacara agama/adat lainnya** · pemakaman.

| Survey year | Block header | Hari raya agama | Haji/umroh | Verified from |
|---|---|---|---|---|
| 1999 | 333 | 336 | 337 | questionnaire (English) |
| 2002 | — | — | — | **scanned image, 0 chars extractable** |
| 2005 | 337 | 340 | 341 | questionnaire |
| 2008 | 337 | 340 | 341 | questionnaire |
| 2011–2014 | 337 | 340 | 341 | questionnaire |
| 2015–2016 | *(243–248, inferred)* | 245 | 246 | questionnaire |
| 2017 | *(353–358, inferred)* | 355 | 356 | questionnaire |
| 2018–2021 | 304 | 307 | 308 | BPS metadata |
| 2022–2023 | 314 | 317 | 318 | BPS metadata |

⚠️ For 2015–2017 only the two religious items were extracted directly; the surrounding four are inferred from
the fixed ordering. The 2017 layout header states *"FILE PENGELUARAN BUKAN MAKANAN (KODE 237-358)"*, which
corroborates 353–358 as the final block. **Confirm all six codes for 2015–2017 when the data arrive.**

### 4.2 Recall period — the binding constraint on sample window

| Era | Block title in questionnaire | Max recall | Usable? |
|---|---|---|---|
| 2005, 2008 | "…SELAMA SEBULAN DAN **12 BULAN**…" | 12 months | ✓ |
| **2011–2014** | "…SELAMA **1 SAMPAI 3 BULAN** TERAKHIR" | **3 months** | **✗** |
| 2015–2023 | "…SELAMA SEBULAN DAN **SETAHUN TERAKHIR**" | 12 months | ✓ |

**2011–2014 is unusable.** No annual column exists, and the questionnaire instructs the enumerator to write the
actual reference dates per commodity — so the recall window itself varies across households and items.

**Sub-block F sits in the ANNUAL column.** Verified geometrically on the 2019 questionnaire by comparing
answer-box positions against column headers:

| Sub-block | box@ | Sebulan@ | Setahun@ | Column used |
|---|---|---|---|---|
| A. Perumahan | 79 | 80 | 113 | (4) Sebulan |
| B. Aneka barang dan jasa | 83 | 85 | 118 | (4) Sebulan |
| C. Pakaian | 110 | — | — | (5) Setahun |
| D. Barang tahan lama | 108 | 84 | 115 | (5) Setahun |
| E. Pajak, pungutan, asuransi | 108 | — | — | (5) Setahun |
| **F. Pesta dan upacara** | **116** | 91 | **121** | **(5) Setahun** |

⇒ **Use `B42K5` (Nilai Pengeluaran Setahun Terakhir), not `B42K4`.**

⚠️ For 2005/2008 the annual column exists but the placement of block F could not be resolved geometrically
(messy PDF render). Confirm on arrival; these years are anchors, not the main window.

### 4.3 Sample window

**Main: 2015–2023, nine annual waves.** Anchors: 2005, 2008 (gap 2009–2014).

Major events inside the main window: Lombok (2018), Palu–Donggala (2018), Ambon (2019), Mamuju (2021),
Cianjur (2022).

### 4.4 Geography — the unresolved gate

The disseminated KP file contains **only**:

- `R101` Provinsi
- `R102` Kabupaten/kota
- `R105` — **not** a village ID. Labelled "Klasifikasi desa/kelurahan" in 2018/2021, but relabelled
  **"Klasifikasi perkotaan/perdesaan"** in 2023: it is the urban/rural dummy.

**No kecamatan code, no village code.** Lowest public geography is kabupaten/kota.

The restricted variables (per BPS *"Variabel yang tidak didiseminasikan"*, 2022 and 2023) are
**`XNKS`/`R107` Nomor Kode Sampel** and **`R109` Nomor Urut Sampel`**. NKS is the **census-block** code, nested
within village. **There is no variable named "kode desa" even on the restricted list.**

### 4.5 Storage format

Non-food consumption is stored **long**: one row per commodity, with `KODE` (No urut Rincian Komoditi) plus
value columns. Extraction must filter `KODE` **per year** using the table in §4.1 — no single uniform script.
Layouts for 2013–2016 carry file structure only, not item labels.

### 4.6 Other data (all in hand)

571 earthquake events MMI > 5, 2000–2024, exact timestamps · ShakeMap → village MMI pipeline (Paper 1) ·
PODES 12 waves (religious infrastructure R803A–I, composition R80101–07, majority R802, pesantren/madrasah
R701KK3/LK3, **R1302B tokoh agama as conflict mediator**) · KRB village-level · VS30 · GHS-BUILT-S ·
2005-boundary crosswalk.

---

## 5. Treatment

### 5.1 Intensity

`MMI_v` — village-level modified Mercalli intensity from ShakeMap, on 2005 boundaries. Continuous; binarized
versions only for the bridge to Paper 1's specification.

### 5.2 Not absorbing

Earthquakes recur and intensity is multivalued, so Paper 1's `D_treat = (wave_num ≥ g_wave)` construction is
not the natural choice. Use continuous MMI, and **`xtswitchdid`** (de Chaisemartin & D'Haultfœuille 2026) for a
heterogeneity-robust event study that accommodates multivalued, non-absorbing treatment.

### 5.3 Exposure share — the variable the recall structure buys us

The March survey in year `t` records spending over roughly **[April t−1, March t]**. Event timestamps are exact
to the day. Define

```
Share_vt = fraction of the 12-month recall window of survey t that falls AFTER the earthquake in village v
```

Continuous in [0, 1]. Example — a village struck in June 2018: `Share = 0` for survey 2018, **≈ 0.77** for
survey 2019, `= 1` for survey 2020 onward.

This replaces a crude post-dummy and gives a finer dynamic profile than anything in the literature. It also
softens the "March snapshot" objection: **the recall window covers the whole preceding year**, so a shock at
any point in the year falls inside a measured window.

---

## 6. Outcome and identification

### 6.1 Constructed variables

```
R  = hari raya agama + haji/umroh + upacara agama/adat lainnya      (religious ceremonial)
N  = perkawinan + pemakaman                                         (non-religious ceremonial)
S  = R / (R + N)                                                    (religious share)
R_communal = hari raya + upacara lainnya
R_personal = haji/umroh
```
Khitanan+ulang tahun excluded from both (religiously framed for Muslim households). All from `B42K5`.

### 6.2 The within-block placebo — the heart of the design

`R` and `N` are in the **same block**, **same recall period**, **same reporting behaviour**.

- Income effect ⇒ **β_R < 0 and β_N < 0**, similar elasticities.
- Insurance or coping ⇒ **β_R > 0 or ≈ 0 while β_N < 0**.

`β_S` is the headline: it differences the income effect out almost mechanically.

### 6.3 Core specification

```
y_ivkt = α_kt + β·(MMI_v × Share_vt) + γ·Share_vt + X_i'θ + Z_v'δ + ε_ivkt
```

with **kabupaten × year fixed effects** `α_kt`. Identification: **variation in shaking intensity across
villages within the same kabupaten in the same year.** This differences out prices, aid programmes,
administrative response, provincial policy, and the drift of Islamic holidays through the Gregorian calendar.

⚠️ **`Z_v` must include KRB (long-run seismic hazard zone) and VS30 in the CORE specification, not as
robustness.** They proxy the unobserved history of past shaking, which is correlated with current `MMI_v`
through fault proximity. Omitting them biases `β` upward. See §7.1.

**Clustering.** See §7.2 — the level is not obvious and is itself a research decision.

**Secondary:** village fixed effects on villages sampled in ≥ 2 waves.

### 6.4 Event study

```
y_ivkt = α_kt + Σ_h β_h · D^h_vt + X_i'θ + ε_ivkt
```
with `D^h_vt` indicating bins of **months elapsed** between the shock and the midpoint of the recall window.
Leads for the pre-trend test; annual resolution is available because Susenas is annual from 2015.

### 6.5 Estimator

Ceremonial spending has many zeros even at 12-month recall.

- **Main: PPML** (`ppmlhdfe`) on levels of `R` and `N`, absorbing kabupaten × year.
- **`S`:** OLS on households with `R + N > 0`; selection into that set reported as its own outcome
  (extensive margin of ceremonial participation).
- ⚠️ **Do not lead with `log(1+x)`** — with frequent zeros the elasticity is not identified independently of
  units (Chen & Roth 2024). Robustness only, with the caveat stated.

---

## 7. Threats to identification

| Threat | Test / remedy |
|---|---|
| **Enumeration selection** — BPS may under-sample devastated villages | regress P(village appears in Susenas) on MMI. **First-order check, not a footnote.** |
| **Selective migration** — stayers may be poorer and more religious | balance test on Kor demographics against MMI; PODES population change |
| **Aid inflow** raising all spending | control for aid receipt; the within-block placebo also absorbs it |
| **Islamic calendar drift** | absorbed by kabupaten × year FE; additionally interact majority religion × year |
| **"Upacara agama atau adat"** bundles religious and customary | lead with hari raya and haji; treat the third item as robustness |
| **Aftershock sequences** | continuous cumulative MMI; `xtswitchdid` |
| **Reconstruction confound** (PODES places of worship rebuilt with aid) | keep Susenas expenditure primary; PODES infrastructure supporting only |

## 8. Mechanism tests

**1 — Shaking versus damage.** MMI captures felt intensity and salience; GHS-BUILT-S loss captures material
damage. Include both. Response tracking **shaking** holding damage constant ⇒ belief/salience. Tracking
**damage** ⇒ loss and insurance demand. *The sharpest test available, and both measures exist.*

**2 — Communal versus personal.** `R_communal` is club-good-like; `R_personal` (haji/umroh) is costly
individual devotion with no mutual-support return. Communal rises ⇒ club good. Personal rises ⇒ coping.

**3 — Substitution with formal insurance.** Interact MMI with formal social-protection presence (PODES) and
receipt (Susenas). Insurance channel ⇒ **larger** response where formal insurance is absent.

**4 — Religious homogeneity.** Herfindahl from PODES R80101–R80107. Club goods work better in cohesive groups.

**5 — Across faiths.** PODES R802. Muslim (zakat, hajj) versus Christian (tithes) risk-pooling institutions
differ. External validity.

## 9. Falsification

Placebo timing (counterfactual event dates in earlier years) · placebo outcomes (tobacco, transport,
communication) · pre-trend leads · KRB and VS30 controls to separate the shock from standing risk exposure ·
alternative MMI thresholds · village FE on repeat-sampled villages.

## 10. Feasibility checks — run before any estimation

1. **Power.** Villages with MMI ≥ 5 appearing in Susenas KP, by year. *This number, not the 300k household
   sample, determines the paper.*
2. **Within-kabupaten MMI variation.** If near zero, §6.3 collapses.
3. **Village repeat rate** — determines whether the village-FE check exists.
4. **Zero rates** for `R` and `R + N`, by exposure status.
5. **Enumeration selection** (§7).
6. **Confirm the six item codes for 2015–2017** (§4.1).

## 11. Pre-registered predictions — commit before seeing data

1. **β_N < 0** — the income effect is real.
2. **β_S > 0** — the religious share of ceremonial spending rises.
3. **β_R closer to zero than β_N**, possibly positive. The claim requires religious spending to be *defended*
   relative to non-religious, not necessarily to rise.
4. **R_communal responds more than R_personal** — club good over pure coping. *(The reverse is equally
   publishable and must be reported as such.)*
5. Response **larger where formal social protection is absent** and **where the village is religiously
   homogeneous**.
6. Response tracks **damage more than shaking** once both are included.

**If 1 and 2 fail, the paper does not exist in this form.** Reconsider the topic rather than respecify.

## 12. Relationship to Paper 1

Paper 1: communal conflict falls, individual theft rises, larger where religious polarization is higher.
Paper 2 offers a candidate account of the *communal* half — religious institutions absorb collective action —
and **PODES R1302B** records whether *tokoh agama* mediate village fights, so it is directly testable.

⚠️ Keep this to one or two paragraphs in the discussion. The outcome here is religious expenditure and the
question is insurance under risk. Letting the conflict link into the identification turns Paper 2 into Paper
1's mechanism section.

---

## 13. BPS request — what to ask for

**The gate.** The whole of §6.3 depends on obtaining geography below kabupaten. Send the request and wait for
the answer before investing further.

**Do not ask for "ID desa"** — no such variable exists, and the request risks being refused as
non-existent. Ask for one of:

1. **`kode desa` appended from the master sampling frame**, or
2. **`NKS` / census-block code plus the census-block → village correspondence table.**

Option 2 is more likely to be granted, since NKS is a variable BPS actually holds — but **without the
correspondence table, NKS alone cannot be merged to PODES.**

**Variables to request, Susenas Maret KP, 2015–2023** (plus 2005, 2008 if available):

> **Blok IV.2 sub-block F, all six items, column `B42K5` (Nilai Pengeluaran Setahun Terakhir):**
> 2015–2016 codes 243–248 · 2017 codes 353–358 · 2018–2021 codes 305–310 · 2022–2023 codes 315–320.
> Item order: perkawinan; khitanan dan ulang tahun; perayaan hari raya agama; biaya penyelenggaraan ibadah
> haji (BPIH)/umroh/perjalanan rohani; upacara agama atau adat lainnya; biaya pemakaman.
>
> Plus **item "Pungutan/retribusi (iuran RT/RW, sampah, keamanan, kuburan)"** — local public-good contribution,
> a natural companion to the club-good argument.
>
> Plus Kor: household demographics, aid/social-protection receipt, weights (`WERT`, `WEIND`).

**If the gate closes:** treatment falls back to kabupaten level. Averaging MMI over a kabupaten attenuates
badly and destroys the within-kabupaten design, leaving something close to Bentzen (2019) with expenditure
data. Publishable, but not at the target. In that case switch to the long-run recovery topic (PODES 1990–2024
plus GHS-BUILT-S), which needs no Susenas at all.

## 14. Work that is safe to do now

Independent of the BPS answer, and useful under either outcome:

- Village-level MMI aggregation for 2015–2023.
- Religious composition and fractionalization indices from PODES R80101–R80107.
- GHS-BUILT-S damage measures.

**Not** worth starting yet: theory framing and literature review — that work is lost if the gate closes.
