# Paper 1 — Number Verification Report
Date: 2026-07-10
Method: live Stata MCP re-runs of canonical do-files; numbers extracted from logs
and cross-checked against `6. paper/main.tex` and `6. paper/tables/*.tex`.
Analysis panel: `4. cleandata/podes_mmi_native_b2005.dta`.

Legend: ✓ MATCH (paper = re-run) · ⚠ STALE (differs, fix needed) · ⏳ pending run

---

## A. Headline / core results — VERIFIED, ALL MATCH

### A1. Main table (`tab_main_windowed_nb2005`) — 06_analysis_main_windowed ✓
N = 246,726; pooled baseline conflict_any = 0.0259 (2.6%).
| Col | Coef (SE) | p |
|--|--|--|
| (1) mmi_w1 continuous | 0.0004 (0.0002) | 0.101 |
| (2) d6_w1 | −0.0078** (0.0031) | 0.013 |
| (3) DL d6_w1 / d6_w2 / d6_w3 | −0.0078** / −0.0425*** / +0.0010 | — |
| (4) d5_w1 (≥V) | 0.0027 (0.0021) | 0.197 |
| (5) d7_w1 (≥VII) | −0.0093*** (0.0035) | 0.008 |
| (6) d6_w0 / d6_w1 | −0.0009 / −0.0078** | — |
| warga d6_w1 | −0.0068*** (0.0026) | 0.009 |
Paper table numbers identical; paper copy adds hand-polish (labels, notes, `\(`). ✓

### A2. Absorbing headline (`08_robust_extra_absorbing`) ✓ — N = 228,750
| Spec | conflict_any | conflict_warga |
|--|--|--|
| D_treat, cluster(village) | **−0.0266*** (0.0034), t=−7.85** | −0.0145*** (0.0026), t=−5.58 |
| cluster(kabupaten) | −0.0266*** (0.0100), t=−2.68 | −0.0145*** (0.0050), t=−2.93 |
| cluster(province) | −0.0266* (0.0145), t=−1.83 | −0.0145** (0.0071), t=−2.05 |
| province×wave FE | −0.0204*** (0.0036), t=−5.68 | — |
| balanced (7 waves) | −0.0266*** (0.0034) | — |
| fwd-lag placebo | D_treat −0.0311*** (0.0042); F1 −0.0101 (0.0057), t=−1.79 | — |
Feeds `tab_robust_cluster` ✓, `tab_robust_extra_summary` ✓, `tab_robust_alt_outcome` ✓ — all cells match.
Confirms prose L980, L1179, L1949, L2473 (−0.0266***, →−0.0204).

### A3. Staggered (`11_export_staggered_windowed`) ✓ — N = 223,026
| | conflict_warga | conflict_any |
|--|--|--|
| CS(2021) Overall ATT | −0.0120 (0.0075), p=.109 | **−0.0288*** (0.0087), p=.001** |
| Pre-trend Pre_avg (p) | −0.0020 (0.71) | −0.0029 (0.64) |
| SA IW effect t₀ | −0.0139*** (0.0035) | −0.0242*** (0.0044) |
| SA IW effect t₊₁ | −0.0137*** (0.0035) | −0.0221*** (0.0046) |
| baseline mean | 0.016 | 0.026 |
Matches `tab_staggered_windowed` and estimator-comparison CS/SA rows. Confirms abstract
2.9 pp (−0.0288) and prose L147/L827. ✓

---

## B. Robustness / mechanisms — pending re-run (⏳)
Estimator comparison remaining rows (TWFE balanced −0.0203, dCdH −0.0241/−0.0214,
D_interval −0.0200), `tab_dcdh`, `tab_robust_mmi`, `tab_robust_acled`, `tab_loco`,
`tab_snpk`, `tab_balance` + wild-bootstrap p, `tab_mechanism_crime` (theft +6.1pp),
`tab_mechanism_het`, and inline Oster δ, Conley p, permutation RI, SUTVA, not-yet-only,
HonestDiD breakdown, mobilization/social-capital/polarization. To be filled as the
csdid/bootstrap battery completes.

Still-to-verify inline denominators: 4.8% pre-treatment ever-treated rate (60% ratio),
2.0% raw pre-treatment rate.

---

## C. Structural findings (affect replication, not numbers)
1. **Paper tables are hand-polished** after generation; 8 of 14 are hand-assembled from
   log scalars. Re-running reproduces numbers, not the polished `.tex`. Documented in
   `REPLICATION.md`; master does not overwrite `6. paper/tables/`.
2. **Deprecated do-files** (`08_robustness_alt_outcome`, `08_acled_windowed`, old
   `00_master*.do`) are NOT the paper's producers; excluded from the new master.
3. New canonical master: `1. dofiles/00_master_paper1_nb2005.do` (Tier B, ordered).

---

## D. Status of deliverables
- [x] Master do-file `00_master_paper1_nb2005.do`
- [x] `REPLICATION.md` (Tier A documented + Tier B runnable + table/figure maps)
- [~] Full number verification (core done; robustness/mechanism battery in progress)
