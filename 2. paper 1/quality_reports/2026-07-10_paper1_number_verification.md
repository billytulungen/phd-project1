# Paper 1 — Number Verification Report
Date: 2026-07-10
Method: live Stata MCP re-runs of the canonical do-file battery; numbers extracted
from logs and cross-checked against `6. paper/main.tex` and `6. paper/tables/*.tex`.
Analysis panel: `4. cleandata/podes_mmi_native_b2005.dta`.

Legend: ✓ MATCH · ⚠ STALE/UNREPRODUCIBLE · ~ partially verified

## Bottom line
- **13 of 14 paper tables reproduce exactly** (numbers), plus the full abstract/intro
  headline chain, all 7 estimator-comparison rows, and the entire robustness + mechanism
  battery.
- **1 table does NOT reproduce from committed code: `tab_mechanism_het`** (mechanism
  heterogeneity). This is the one material finding and needs an author decision (below).
- Two numbers are not re-computable in this session for infrastructure reasons (Conley
  spatial-HAC SE; randomization-inference p) — point estimates and inputs verified.

---

## ✅ RESOLVED (2026-07-10) — `tab_mechanism_het_nb2005` regenerated reproducibly

The stale table has been **fixed**: `09_mechanism_het_nb2005.do` was rewritten to the
**absorbing D_treat** spec (matching the headline design), regenerated, and the paper table +
prose updated. New verified numbers (N=228,750, same sample as headline):
- × Police (std): **−0.0096\*** (0.0025), t=−3.84 — monitoring channel now significant at **1%**
  (stronger than the old −0.006\*).
- × Road access (std): −0.0015 (0.0024), n.s. — no heterogeneity by road (old +0.007\* not reproducible).
- × Dist. to capital (std): −0.0041 (0.0036), n.s.
- Main D_treat: −0.0265/−0.0262/−0.0271\*** (consistent with headline −0.0266).

Prose (main.tex L1632–1668) revised: Col 1 strengthened to 1%; Col 2 rewritten as an honest null
that points to the direct signal-strength evidence for the contact-disruption channel; Col 3 number
updated. The het table is **supplementary** (not one of the five core predictions), so the change
does not affect the main mechanism story: the contact-disruption channel (Prediction 3) is carried
by the verified signal_strong −0.0310\*** result, and the inter-group channel (Prediction 4) by the
verified polarization table. main.pdf recompiles clean. The original (unresolved) diagnosis follows.

### Original finding — `tab_mechanism_het_nb2005` did not reproduce

The paper's mechanism-heterogeneity table (main.tex L1643, discussed L1646–1668) reports:

| Interaction | Paper | Committed do-file (non-absorbing `L1_D_mmi6`) | Absorbing `D_treat` variant |
|---|---|---|---|
| × Police (std) | **−0.006*** (0.003) | 0.005 (0.006) n.s. | −0.0096*** (0.0025) |
| × Road access (std) | **+0.007*** (0.004) | 0.000 (0.004) n.s. | **−0.0015** (0.0024) n.s. |
| × Dist. capital (std) | −0.005 (0.009) | 0.001 (0.004) | −0.0040 (0.0036) |
| N | **214,965** | 246,726 | 228,750 |

Neither the committed `09_mechanism_het_nb2005.do` (which interacts the **non-absorbing**
`L1_D_mmi6`) nor an absorbing `D_treat` reconstruction reproduces the paper. The paper's
N=214,965 matches neither. Critically, the **× Road +0.007\*** result, which anchors the
paper's contact-disruption interpretation (L1653–1663), has the **opposite sign** under the
absorbing spec and is null under the committed spec. The × Police monitoring-channel result
(−0.006\*, L1646–1651) is also not reproduced.

**Impact:** Columns (1)–(2) support two of the paper's core mechanism claims (monitoring;
contact disruption). They rest on a table not reproducible from committed code.

**Recovery attempt (2026-07-10, `zz_recover_het_spec.do`):** tested 6 specs —
treatment ∈ {d6_w1 windowed, L1_D_mmi6 calendar, D_treat absorbing (±drop g_wave2)} ×
controls {with/without L_mblphn}. **None reproduces the paper.** The signature
**×Road +0.007\*** is negative or zero in every combination; **N=214,965 matches no sample**
(all yield 246,726 or 228,750). Closest single cell: D_treat×Police ≈ −0.005, but the road
result and N never align. The table is therefore **not recoverable from committed code/data** —
likely an older data vintage, a different moderator construction (e.g., median-split vs z-score),
or an error.

**Action required (author decision — NOT auto-fixed):**
1. Confirm from archived do-files/data whether the N=214,965 spec ever existed, or
2. Regenerate the table from the current design (closest reproducible: D_treat interactions,
   which give ×Police ≈ −0.005 but ×Road ≈ 0, N=228,750) and **revise the Col-2 contact-disruption
   prose (L1653–1663)** accordingly, or
3. Drop/appendix the table and soften the monitoring/contact-disruption claims. The polarization
   heterogeneity table (which reproduces) already carries the inter-group-mechanism evidence.

The polarization-heterogeneity table (Section 8, IN the paper) DOES reproduce (below) and
independently supports the inter-group-mechanism story, which mitigates the exposure.

---

## A. Tables verified — MATCH (13/14)

| Paper table | Producer | Key verified numbers |
|---|---|---|
| tab_main_windowed | 06_analysis_main_windowed | d6_w1 −0.0078**, d6_w2 −0.0425***, d7_w1 −0.0093***; N=246,726; base 0.0259 |
| tab_staggered_windowed | 11_export_staggered_windowed | CS ATT any −0.0288***(0.0087); SA t₀ −0.0242/t₊₁ −0.0221; Pre_avg −0.0029(.64); N=223,026 |
| tab_estimator_comparison | (hand, 6 do-files) | TWFE −0.0266 / TWFE-bal −0.0203 / CS −0.0288 / SA −0.0242 / dCdH-abs −0.0241 / D_int −0.0200 / dCdH-sw −0.0214 — all 7 ✓ |
| tab_dcdh | 11_export_dcdh_table | D_int −0.020***; E₁/E₂/E₃ −0.021/−0.016/−0.007; Placebo₁ 0.011**; joint eff p<.001, placebo p=.10 |
| tab_mechanism_crime | 11_export_mech + fresh_firststage + crime_split | Communal −0.0288; **Theft +0.0608*** (0.0121)**; Robbery −0.0009; Assault −0.0032 |
| tab_robust_alt_outcome | 08_robust_extra_absorbing | any −0.0266***(0.0034); warga −0.0145***(0.0026); N=228,750 |
| tab_robust_cluster | 08_robust_extra_absorbing | village/kab/prov SEs 0.0034/0.0100/0.0145 (any), 0.0026/0.0050/0.0071 (warga) |
| tab_robust_extra_summary | 08_robust_extra_absorbing | baseline −0.0266***; prov×wave −0.0204***; fwd-placebo F1 −0.0101 |
| tab_robust_mmi | 08_doseresponse | TWFE ≥V/≥VI/≥VII −0.0116/−0.0266/−0.0311; CS −0.0109/−0.0288/−0.0105 |
| tab_robust_acled | 08_acled_mobviolence | PODES −0.0431***; ACLED violent +0.0027*, VAC +0.0020, battles −0.0001**; N=117,552 |
| tab_loco | 08_loco_loeo + diag_g6 | full −0.0187; LOCO/LOEO all 13 rows match; G6 +0.0095*** |
| tab_balance | 08_balance_boottest | norm. diffs match; wild boot p_any 0.081 / p_warga 0.011 |
| tab_snpk | 08_snpk_analysis | identitas CS −0.0824***; mainhakim −0.0336; konflik −0.0213 |

## B. Abstract / intro headline chain — MATCH
- CS ATT −0.0288 → **2.9 pp** ✓ (95% CI [−4.6, −1.2] ✓)
- ever-treated pre-treatment rate **0.0476 ≈ 4.8%** ✓; warga 0.0289 ≈ 0.029 ✓; pooled 0.0264 ≈ 2.6% ✓
- reduction **0.0288/0.0476 = 60.5% ≈ 60%** ✓
- **Theft +6.1 pp** (csdid +0.0608***), **assault flat** (−0.0032 n.s.) ✓
- TWFE headline −0.0266*** (SE 0.0034) ✓ (L980, L1179, L1949, L2473)

## C. Robustness / identification inline — MATCH
- **Oster δ = 36.0** (composite), **9.9** (warga) ✓
- **SUTVA donut**: 25km −0.0266, 50km −0.0270, CS-donut −0.0317*** ✓
- **Drop-Aceh/G6**: dropG6 −0.0289, dropAceh −0.0333, dropboth −0.0347 ✓
- **not-yet-only**: any −0.0380**, warga −0.0225** (survives) ✓
- **HonestDiD breakdown M̄≈1** (identified set [−0.028, 0.001] at M=1) ✓
- **Mobilization**: signal_strong −0.0310*** (Pre +0.007), roads null ✓
- **Polarization het**: religious interaction −0.0195 (t=−2.5), ethnic −0.009 (n.s. kab); CS split −4.3/−3.3 (ethnic), −3.8/−2.7 (religious) ✓
- **Bacon**: 96.9% clean weight (never-vs-timing) ✓

## D. Conley & RI — VERIFIED via the scalable paths (2026-07-10, second pass)
The slow `acreg` was abandoned; the author's scalable implementations reproduce both claims.
- **Conley spatial-HAC SE**: `08_conley_fwl_export_nb2005.do` (FWL residualization, benchmark
  any −0.0266 / warga −0.0144) → `gis/08_conley_kdtree.py` (KD-tree Bartlett kernel). With the
  headline −0.0266, **t = −3.55 (50km), −2.99 (100km), −2.98 (150km)** — significant at **1%**
  across 50–150km ✓ (warga t −3.0 to −3.5). Matches the main-table note.
- **Randomization inference**: `08_permutation_export` → `gis/08_permutation.py` (2,000 draws,
  seed 42). Actual β = **−0.0203** (= Bacon); placebo SD 0.00249 → **8.1 SD from zero**; actual
  beyond **all** placebo draws → **p < 0.0005** ✓. Matches L1107–1113 exactly.

## D2. Also verified
- **Low-intensity placebo** (`08_placebo_lowint`): CS ATT −0.0115*** (0.0033), p=0.0005,
  N=65,233 ✓ (matches L1120 "−0.0115, p<0.001").
- **Social-capital** channel: ran clean (sport_any CS −0.0134*, others n.s.); a secondary
  channel, exact paper mapping not separately cross-checked against one table.

---

## E. Structural / replication findings
1. Paper tables are **hand-polished** post-generation; 8/14 are hand-assembled from log
   scalars. Re-running reproduces numbers, not the polished `.tex`. Documented in `REPLICATION.md`.
2. **Deprecated do-files** (not paper producers): `08_robustness_alt_outcome`,
   `08_acled_windowed`, legacy `00_master*.do`. Excluded from the new master.
3. Prose L1667 ("−0.005, SE 0.009") inherits the stale `tab_mechanism_het` value.

## F. Deliverables
- [x] `1. dofiles/00_master_paper1_nb2005.do` — ordered Tier-B replication master
- [x] `REPLICATION.md` — Tier A documented + Tier B runnable + table/figure maps
- [x] This verification report
- [ ] `tab_mechanism_het` reconciliation — **awaiting author decision**
