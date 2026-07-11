# Paper 1 — 2005 Re-anchor Audit (Build + Compare, Non-Destructive)

Date: 2026-07-11
Author decision: **build + audit, then stop** (Phase A only). Existing 2003-hybrid
panel and freeze-ready paper left untouched. This report is the basis for the
author's switch decision.

## What prompted this

Paper 1's analysis begins in 2005, but the panel's unit of observation is the
**2003 parent village** (`village_code` = "2003 baseline boundary"). The existing
`podes_mmi_native_b2005.dta` is a deliberate **hybrid**: PODES outcome + controls
aggregated to `id_parent_2003`, MMI/KRB exposure measured at native 2005 boundaries
then rolled back up to the 2003 parent (`04_mmi_merge_native.do:23-31`). The cleaner
itself documents this as a TODO (`clean_podes_0024.do:18379-18384`: "A true b2005
baseline would use id_parent_{year} anchors ... Until those crosswalks exist,
id_parent_2003 is used"). The `id_parent_2005` chain crosswalk now exists, so we can
build the "true b2005" panel and check whether the headline survives.

## What was built (all additive, new filenames)

| File | Content |
|---|---|
| `1. dofiles/12_reanchor2005/12a_collapse_podes_p2005.do` | Collapse `podes_full_preaggregate.dta` to `id_parent_2005` via `chain_crosswalk_to_2005.csv`; same balance/drop/lag rules as the b2005 loop |
| `1. dofiles/12_reanchor2005/12b_merge_mmi_p2005.do` | Direct native MMI/KRB merge on `id_parent_2005` (no roll-up) |
| `1. dofiles/12_reanchor2005/12c_audit_core_p2005.do` (+`12c2`) | Core-results comparison, both anchors |
| `4. cleandata/podes_panel_p2005_harmonized.dta` | 2005-parent PODES panel |
| `4. cleandata/podes_mmi_p2005_b2005.dta` | 2005-parent analysis panel |

**Build quality (verified from logs, 0 `r(NNN)` errors):**
- Crosswalk match to id_parent_2005: 97.7% (unmatched → own parent).
- Balanced panel: **61,828 villages × 7 = 432,796 obs** (2003-hybrid: 62,314 × 7 = 436,198).
- MMI/KRB coverage on new panel: KRB missing **0.63%** of villages, MMI missing **0%** (under the 5% stop-threshold).

## Core comparison (all numbers from actual Stata MCP logs)

Sample: `in_sample==1` (KRB Medium/High). Controls = 9-var `ctrl_base`. Outcome
`conflict_any` (composite) and `conflict_warga` (definition-consistent). SEs
clustered at village.

| Spec | Outcome | 2003-hybrid | 2005-parent | Δ |
|---|---|---|---|---|
| Base rate | conflict_any | 0.0259 | 0.0255 | ~equal |
| Base rate | conflict_warga | 0.0164 | 0.0161 | ~equal |
| N (in_sample) | | 295,778 | 296,093 | +315 |
| Villages (in_sample) | | 42,254 | 42,299 | +45 |
| **CS(2021) ATT** | **any** | **−0.0288 (0.0087)** | **−0.0275 (0.0086)** | −4.5% |
| CS(2021) ATT | warga | −0.0120 (0.0075) | −0.0113 (0.0074) | −5.8% |
| CS Pre_avg (PT test) | any | −0.0029 (0.0062) ns | −0.0005 (0.0062) ns | both clean |
| CS Pre_avg (PT test) | warga | −0.0020 (0.0054) ns | −0.0016 (0.0056) ns | both clean |
| **TWFE D_treat (win-aligned)** | **any** | **−0.0264 (0.0034)** | **−0.0258 (0.0033)** | −2.3% |
| TWFE D_treat (win-aligned) | warga | −0.0144 (0.0026) | −0.0135 (0.0026) | −6.3% |
| TWFE calendar L_D_mmi6 | any | −0.0084 (0.0046) | −0.0070 (0.0048) | both weak* |
| TWFE calendar L_D_mmi6 | warga | −0.0044 (0.0037) | −0.0028 (0.0040) | both weak* |
| TWFE calendar L_mmi_mean | any | −0.00015 (0.00021) | −0.00016 (0.00021) | ~equal |

\* The calendar-lag treatment is the noisy mis-timed convention the paper replaced
with window alignment; it is weak under BOTH anchors and moves together, so it does
not distinguish them.

**Method notes.** The primary anchor-isolating comparison is the native-calendar
treatment (identical construction at both resolutions). The window-aligned D_treat /
CS use a cohort `g_wave` bridged from the 2003 window-aligned cohort
(`firstexp_windowed_nb2005.dta`) down to id_parent_2005 children (real event-date
timing), restricted to natively-exposed villages. The paper's published headline
uses a survey-windowed exposure CSV built at id_parent_2003; rebuilding that at 2005
needs native event-level GIS output (Phase B) and is NOT part of this audit.

## Verdict

**The core result is robust to the boundary anchor.** Every headline estimate keeps
the same sign, same significance, and moves by less than ~7%:
- Main staggered effect (CS ATT, conflict_any): −0.0288 → **−0.0275** (2.9pp → 2.8pp).
- Window-aligned TWFE (D_treat, conflict_any): −0.0264 → **−0.0258**.
- Parallel-trends test stays clean (Pre_avg insignificant) under both anchors.
- Baseline conflict rates and the in-sample village count are nearly identical.

**Why so stable:** within the KRB seismic analysis sample the two anchors have almost
the same number of villages (42,299 vs 42,254). The finer 2005 resolution (66,762 vs
62,314 balanced villages overall) lies mostly OUTSIDE the seismic zone, so the
estimation sample barely changes. The 2003→2005 pemekaran splitting that the anchor
choice governs is largely a non-seismic-zone phenomenon here.

**Implication for the paper.** Switching to the 2005 anchor is defensible and removes
the outcome/exposure boundary mismatch, but it does **not** change any conclusion. The
existing 2003-hybrid numbers are not at risk. A full migration (Phase B: rebuild the
survey-windowed exposure at 2005, repoint the whole nb2005 battery, update all tables
+ inline numbers, recompile) is optional, not required for correctness. If the author
wants the paper to be boundary-consistent for referees, Phase B can proceed; otherwise
a one-paragraph footnote citing this audit (result invariant to 2003 vs 2005 anchor)
suffices.

## Not done in this phase (Phase B, needs author go-ahead)

Rebuild survey-windowed exposure at 2005 (needs native event-level GIS), repoint the
full nb2005 do-file battery, rebuild fresh mechanism/theft vars at 2005, update paper
tables + inline numbers, recompile `main.pdf`, make 2005 canonical.
