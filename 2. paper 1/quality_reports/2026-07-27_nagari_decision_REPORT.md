# Decision report: are nagari comparable units, and did the headline actually fall?

Date: 2026-07-27 (evening session)
Follows: `2026-07-27_westsumatra_recovery_RESULT.md`
Do-files: `1. dofiles/verif_A_exposure_coverage.do`, `verif_B_nagari.do`,
`verif_B3_pretrend_nagari.do`, `verif_C_csdid_postfix.do`
Logs: `2. log/verif_{A,B,B3,C}_*.log`

All numbers below come from live Stata MCP execution in this session
(StataNow/MP 19.5), not from prior logs.

---

## Headline correction: the crisis was diagnosed on the wrong specification

The recovery report concluded that restoring West Sumatra "removes the headline's
significance." That conclusion rests on `d6_w1`, the **episodic** exposure dummy
(MMI ≥ VI in the window `t−1` of each wave). But the paper's primary specification
is `D_treat`, the **absorbing** window-aligned first-exposure indicator, which the
master do-file's own header names as the headline (`−0.0203***`, N=222,335), and
whose staggered counterpart CS(2021) supplies the prose estimate.

`D_treat` was never re-estimated after the fix. It survives:

| Specification | Pre-fix | Post-fix (this session) | Verdict |
|---|---|---|---|
| **`D_treat` absorbing (primary)** | −0.0203\*\*\* (0.0034), N=222,335 | **−0.01857\*\*\* (0.00326), p<0.0001, N=245,657** | **holds**, attenuates ~8% |
| `d6_w1` episodic (secondary) | −0.0090\*\*\* (0.0031), p=0.003 | −0.00315 (0.00320), p=0.325 | falls to null |

Both specifications gained the same 457 villages. The divergence is therefore
informative about the specifications, not about the data: the absorbing design
pools all post-exposure waves, so adding a province whose treatment is concentrated
in one wave moves it little; the episodic design identifies off that single wave and
moves a great deal.

**Implication.** The paper's central claim is not dead. What died is a secondary
robustness row. This must be stated plainly rather than quietly relabelled, because
the previous report is on file asserting the opposite.

---

## The nagari question

Province 13's anomaly is not a province effect. It is confined to **nagari** units
(`type == 3`, 457 villages nationally, 446 of them in province 13).

### Decomposition, `conflict_any`, episodic spec

| Group | b | SE | p |
|---|---|---|---|
| Outside province 13 | −0.00851 | 0.00323 | 0.008 |
| Province 13, desa/kelurahan | −0.00675 | 0.00907 | **0.457** |
| Province 13, **nagari** | **+0.03382** | 0.01174 | **0.004** |

Province-13 desa/kelurahan behave like the rest of Indonesia. Dropping all nagari
returns −0.00898 (0.00306), p=0.0033, N=243,377, i.e. the published figure.

### Does the anomaly survive on the absorbing spec?

No. On `D_treat` the nagari differential is **+0.0202, p = 0.126**, not significant,
and the main effect is −0.0201\*\*\* outside nagari versus −0.0186\*\*\* pooled. The
anomaly is specific to the episodic specification.

### Locked decision criteria and what the evidence returned

Criteria were fixed before the tests were run.

| Test | Result | Reading |
|---|---|---|
| Does +0.034 vanish on `conflict_warga` (definition-stable outcome)? | **No.** +0.0190 (SE 0.0090), p=0.036 | anomaly is not an artifact of the composite outcome definition |
| Can max-over-jorong aggregation produce a positive sign? | **No.** All 27 (k, p, d) combinations give a negative difference | aggregation cannot manufacture the sign; it only attenuates |
| Is the nagari pre-trend clean? | **No.** F(1,456) = 6.23, **p = 0.013**, and it rests on a *single* estimable lead | parallel trends not credible for nagari |
| Is the non-nagari pre-trend clean? | **No.** F(2,42285) = 3.54, p = 0.029 | pre-existing problem, not created by this fix |

A structural finding emerged while testing: `$ctrl_base` consists of lagged
covariates, which are missing at wave 2. Conditioning on them **deletes the entire
first wave**, and with it every `rel = −2` observation. Under the controlled
specification nagari therefore have **zero** estimable pre-periods; the single lead
above is recoverable only without controls. Any pre-trend claim made on the
controlled specification is weaker than it appears, for all groups.

### Decision

Evidence is mixed, so the pre-committed conservative branch applies:

1. **The full sample, including nagari, remains the primary sample.** No unit is
   dropped to recover significance. `D_treat` is significant on the full sample
   anyway, so nothing is gained by dropping them.
2. **The nagari decomposition is reported openly**, including that its pre-trend
   fails and that it appears only in the episodic specification. It is not promoted
   to an institutional-heterogeneity finding: a differential whose parallel-trends
   assumption is rejected cannot carry that weight.
3. **The episodic-versus-absorbing divergence becomes a disclosed robustness
   result**, not a hidden one.

---

## Secondary finding: exposure imputation is an undisclosed assumption

Merging the panel to `exposure_windowed_nb2005.csv` leaves **35,244 of 299,201
in-sample rows (11.78%)** unmatched, which the analysis code sets to zero and treats
as untreated controls. The exposure file contains explicit zeros (411,365 rows with
`d6_w1 == 0`), so absence means *not computed*, not *no shaking*.

Root cause traced: USGS ShakeMap availability. Only 1,679 of 59,976 catalogued
events have a ShakeMap; 58,297 are recorded as unavailable at source. All 781
never-covered villages have zero events across 2000–2024. Key-vintage and
zero-padding mismatches were ruled out. The provincial concentration (province 64 =
62.9%, an aseismic region) is consistent with genuine seismicity.

This is therefore a defensible imputation, not a bug, but it is currently
undisclosed. Measured impact is small: restricting to genuinely covered
village-waves gives −0.00397 (p=0.219) against −0.00315 (p=0.325).

**Action:** disclose in the data section, add an `expo_covered` robustness row. Do
not re-run the GIS chain; it cannot close a gap that originates upstream at USGS.

---

## Third finding: the "stale inputs" alarm was cosmetic

`M1_dropin_2005_inputs.do` copies and renames rather than rebuilding, so
`exposure_windowed_nb2005.csv` and `firstexp_windowed_nb2005.dta` carry a fresh
mtime over July-12/17 content. That looked like silent staleness. It is not:

- Rebuilding `06_build_exposure_windowed_p2005.py` reproduces the file
  **byte-identical** (md5 `878ba624cc75a89fa941626e1ea65b48` before and after).
- Rebuilding `12d_build_firstexp_p2005.do` reproduces it with **0 of 9,158 rows
  differing**.

Both builders read `mmi_event_native_b2005.csv`, a GIS product that the West Sumatra
cleaning fix never touched. Province 13 has 711 villages with cohort assignments
(496 in the 2011 wave), so the recovered nagari were correctly assigned throughout.

The mtime is still misleading and should be fixed for replication hygiene, but no
downstream number was ever contaminated by it.

---

## What remains stale

Every analysis output predates the 16:03 panel rebuild, so the full master must
still run. That is unchanged by the above; only the expected direction of the
results changes, since the primary specification survives.
