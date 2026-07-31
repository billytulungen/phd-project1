# Independent Audit 2c: Open Verification Items + Analysis Layer

**Auditor:** Fable-2c (independent adversarial pass)
**Date:** 2026-07-31
**Scope:** (A) Close the four BELUM TERVERIFIKASI items from `2026-07-31_fable_cleanraw_audit_REPORT.md`; (B) audit the analysis layer (specification, controls, inference, outcome choice).
**Method:** All numbers from tool executions on 2026-07-31. Diagnostics: `1. dofiles/diagnostics/zz_fable2c_diag*.do`, logs `2. log/zz_fable2c_diag*.log`. Read-only on all data and production scripts.

---

## PART A — Open items from the clean-raw audit

### A1. PODES 2003 `v1704a` category 5 — SETTLED. It is "Keamanan Lainnya" (other security, write-in), NOT "pelajar".

- **Source:** `00. rawdata/PODES/PODES 2003/Kuesioner Podes 2003.pdf`, page 19 (parsed with pdfplumber). Question 1704a prints the codes on the form:
  - 1 = Perkelahian antar kelompok warga
  - 2 = Perkelahian warga dengan aparat
  - 3 = Perkelahian pelajar
  - 4 = Perkelahian antar suku
  - 5 = **Keamanan Lainnya** (Tuliskan / write-in)
- **Raw distribution among gate-positive (v1703==1, N=4,872)** (zz_fable2c_diag1.log): 1 = 2,583 (53.0%), 2 = 349 (7.2%), 3 = 122 (2.5%), 4 = 155 (3.2%), **5 = 1,662 (34.1%)**, missing = 1.
- **Verdict:** The earlier audit's inference ("pelajar, from later-wave ordering") is **refuted** — 2003 uses a different category order than 2008+ (pelajar is code 3 in 2003, and only 2.5% of cases). The production code's own comment (`clean_podes_0024.do:7155-7160`) already had the correct labels; no coding bug, since the outcome uses only the gate and subtypes use codes 1 and 4, both correct.
- **Consequence:** 34% of 2003 conflict-positive villages report an *unclassifiable "other security"* type — a broader residual than student brawls. This makes the 2002 wave's gate-based outcome even less comparable to 2008+ than previously described. Severity contained because the 2002 wave is **not** in the primary p2005 panel (waves 2005–2024). Any b2003-anchored or full-1993/2002 analysis must disclose it. Rating: **MINOR** (documentation), upgrade to MAJOR only if the 2002 wave re-enters an estimation sample.

### A2. PODES 2005 `dist_district_cap` 98/99 heap — SETTLED empirically: right-censored genuine large distances (top-code behavior), not ordinary missing codes. Official-BPS-documentation confirmation remains BELUM TERVERIFIKASI.

Evidence (zz_fable2c_diag1.log, all from raw `podes05.dta` r902bk21 unless noted):

1. **Cliff shape.** Frequencies 90…97 run 97–292 per value; 98 = 4,735; 99 = 3,228; 100 = 8; 101–110 = 1–5 each. Values above 99 exist but are extremely rare (largest 315, 421, 535, 580). p90 = p95 = 98. Total at 98/99 = 7,963 of 68,637 (11.60%).
2. **Cross-wave test (decisive).** Via `3. temp/podes_full_preaggregate.dta` collapsed to `id_parent_2003`: parents whose 2005 distance is missing in production (= the heap + ≥998; N=10,885 with a 2008 value) have 2008 distance **median 98, mean 109.0, p25 47, p75 142** — versus overall 2008 median 27 / mean 42.3, and versus median 11 for parents with 2005 distance 1–20. The heap villages are genuinely FAR villages, censored at ~98, not typical villages with an unknown-distance code.
3. **Travel time consistent.** Heap rows: median 250 min (p75 450) vs 180 min for the genuine 90–110 band and 25 min for 1–20 km. Heap villages are farther in time than the 90–110 band — consistent with true distances ≥ 98 km.
4. **Geography.** Heap share by province: Maluku 51.2%, Kaltim 49.5%, Kalteng 43.7%, Papua 40.7%, Sulteng 39.8% — vs Java/Bali ≈ 0–2%. Aligned with true remoteness.
5. **Contamination sliver.** Decimal companion r902bk22 at the heap: 80.1% ".0", but **16.8% ".8" and 2.3% ".9"** (vs 1.2%/0.25% in the 90–110 band) — 1,522 rows whose "98.8/99.8/99.9" pattern is consistent with a keyed "998/999" (don't-know code) split across the two columns. So roughly one-fifth of the heap may be true unknowns.
6. Same heap in r902ck21 (nearest other district capital): 16,522 obs (24.1%) at 98/99.

- **Verdict:** the production rule (`clean_podes_0024.do:7811`, treat 98/99 as missing in 2003/2005 but keep from 2008) is *defensible but mislabeled*: it deletes right-censored true values, not invalid codes. Keeping them as 98 would be equally defensible (and less selectively missing). No BPS pedoman pencacah exists in `00. rawdata/` to confirm official top-coding — that specific documentary claim stays **BELUM TERVERIFIKASI**; the questionnaire (`Kuesioner Podes 2006 Ind.pdf`, q.902) prints an open km field with no code list.
- **Consequence:** `L_dist_district_cap` for wave-2008 rows is missing for ~11.6% of villages, selectively the remotest ones. Under the missing-indicator control handling the estimation sample is unaffected; the residual issue is a control measured on a censored scale in one wave. Rating: **MINOR** (was M2/MAJOR in the earlier report primarily for the complete-case scenario, which no longer applies — see B6).

### A3. PODES 2008 `n_schl_prm` 6,531 missing — SETTLED: dominated by blank-means-zero keying of the PUBLIC column; ~75% recoverable as structural zeros.

Evidence (zz_fable2c_diag1.log, raw `podes08.dta`, N=75,378):

- `mi(r601b_2)` (public SD count) = **6,531** — exactly the harmonized missing count, so the root cause is entirely the raw public column.
- Of these 6,531: 4,918 also blank on the private column; 5,934 blank the whole public block (TK/SD/SMP/SMU); **6,528 of 6,531 DO answer the neighboring health block** (r604d_2) — so these are not lost interviews.
- **Key fact: 4,929 of the 6,531 have the "distance to nearest SD" column filled** (r601b_4, mean 5.8 km). The distance column is only asked when the village has no school. So for these 4,929 villages, blank = "zero public SD", not "unknown". For comparison, 5,709 villages have an explicit 0.
- This is the *same* blank-means-zero keying defect the production code already documents and fixes for the PRIVATE columns (`clean_podes_0024.do:10022-10035`) — but the fix is not applied to the public column.
- Geography: Aceh 1,927 (29.5%) and Papua 1,315 (20.1%) dominate the missing group.
- **Verdict:** root cause identified. A recode `replace n_schl_prm_pub = 0 if mi(r601b_2) & !mi(r601b_4)` would cut 2008 missing from 6,531 to ~1,602.
- **Consequence:** `n_schl_prm` is a control only; L_n_schl_prm missing for wave-2011 rows is absorbed by the missing-indicator machinery. Rating: **MINOR** (data-quality improvement opportunity, not an estimate threat).

### A4. PODES 2024 non-communal subtype columns — SETTLED: they exist, and they fully account for the 31.1%.

Evidence (zz_fable2c_diag1.log, raw `podes2024_desa_03.dta`):

- All seven subtype blocks exist as counts: `r1301b1k2`…`r1301b7k2` (plus k3/k4/k5 casualty columns).
- Gate-positive (r1301a==1): **2,031**. Gate-positive with NO communal subtype (b1/b2/b6 all zero): **632 (31.12%)** — matches the earlier audit exactly.
- Of the 632: **471 have pelajar (b5) counts > 0**, 136 lainnya (b7), 23 vs-security (b3), 14 vs-government (b4); **all 632 have at least one non-communal subtype recorded; zero villages are gate-positive with no subtype at all.**
- **Verdict:** the 2008+ exclusion rule is complete and intentional; the growing gate-positive-but-no-communal share is real compositional change (mostly student brawls by 2024), not lost data. Strengthens the M1 disclosure case: the paper's 2008+-homogeneous definition robustness row is well-defined.

---

## PART B — Analysis layer audit

### B5. Specification vs the project's written standard

Audited: `06_analysis_main_windowed_nb2005.do`, `12_reanchor2005/12e_battery_p2005.do`, `12_reanchor2005/12f_csdid_p2005.do`, `08_*` robustness set, `00b_build_analysis_panel_nb2005.do`. Findings below (see B5 section of the findings table).

*(appended after execution — see below)*

### B6. Controls / missing-indicator fix

*(appended after execution — see below)*

### B7. Clustering and inference

*(appended after execution — see below)*

### B8. Outcome definition: 2008+-only estimate vs full sample

*(appended after execution — see below)*

---

*Evidence log directory: `2. log/zz_fable2c_diag*.log`. This report is appended incrementally; sections marked "appended after execution" are in progress.*
