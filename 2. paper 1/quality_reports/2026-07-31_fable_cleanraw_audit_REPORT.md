# Independent Audit: Raw PODES Cleaning Segment (clean_podes_0024.do)

**Auditor:** Fable (independent adversarial pass)
**Date:** 2026-07-31
**Scope:** `00. rawdata/PODES/` → `1. dofiles/clean_raw/clean_podes_0024.do` (+ `1. dofiles/auxiliary/` helpers) → `3. temp/podes_full_preaggregate.dta` → `4. cleandata/podes_panel_*_harmonized.dta`. Everything downstream of the pre-aggregate (crosswalk to id_parent_2005, MMI, KRB, analysis) is out of scope (audited separately 2026-07-31).
**Method:** All numbers below come from Stata MCP executions on 2026-07-31. Diagnostic do-files: `1. dofiles/diagnostics/zz_fable_cleanraw_diag{1..5}.do`; logs: `2. log/zz_fable_cleanraw_diag{1..5}.log`. The production do-file, raw data, and datasets were not modified.

---

## Verdict

The raw-to-harmonized PODES cleaning is **fundamentally sound**: every wave 2003–2024 is read in full and reconciles against raw row counts, every conflict gate and subtype coding was verified against the raw microdata (gates are 1=Ada/2=Tidak in all eight waves, subtypes are incident counts correctly binarized with `>0 & !mi()`), all conflict variables in the pre-aggregate are strictly {0,1,.}, the field-year correction (2003→2002) and the collapse-(sum) fabricated-zero guard are present and verified effective at all three collapse sites, and the Stage-2 balanced filter reproduces the shipped panel exactly (491,944 obs, 61,493 villages). No CRITICAL defect was found. The most serious remaining issue is **known-by-design outcome definition drift between the 2003/2005 waves and 2008+**: in 2003/2005 `conflict_intergroup` equals the raw gate and therefore includes non-communal mass fights (students, vs-security-forces), while from 2008 it is the union of three communal subtypes only, and the share of gate-positive villages excluded by that union grows from 11.3% (2008) to 31.1% (2024). This is partially documented in code comments but must be disclosed in the paper, because the primary p2005 panel's baseline wave (2005) measures a broader concept than every later wave.

---

## Findings

### CRITICAL

None found.

### MAJOR

**M1. Outcome definition drift: 2003/2005 gate-based vs 2008+ communal-union `conflict_intergroup`.**
- Files/lines: `clean_podes_0024.do` 7171–7189 (2003: `conflict_intergroup = (v1703==1)`), 7779–7798 (2005: `= (r1202a==1)`), 10143–10165 (2008: `= max(warga, desa, suku)` from counts), same pattern 11695–11713 (2011), 12061–12079 (2014), 12361–12379 (2018), 12686–12707 (2021), 12896–12917 (2024).
- Evidence (all from raw microdata, diag2/diag3 logs):
  - 2003: gate v1703==1 in 4,872/68,816 villages (7.08%). Of these, subtype v1704a==5 in 1,662 (34%) and v1704a∈{2,3} in 471; only categories 1 (warga) and 4 (suku) are communal, yet all 4,872 are coded `conflict_intergroup==1`.
  - 2005: gate r1202a==1 in 1,588/68,637 (2.31%); the single-choice "most frequent type" r1203a is non-communal (codes 2/3/5) for 302 of them and missing for 69, yet all 1,588 are coded 1.
  - 2008+: gate-positive villages with **no** communal subtype count > 0 are coded `conflict_intergroup==0`: 258/2,278 (11.3%) in 2008; 313/2,522 (12.4%) in 2011; 448/2,779 (16.1%) in 2014; 299/1,553 (19.3%) in 2021; 632/2,031 (31.1%) in 2024.
  - Panel means (balanced): 2002 wave 7.27% vs 2005 2.32% vs 2008 2.84% — the 2002→2005 collapse is partly a question-wording change ("konflik" vs "perkelahian massal"), not only a real decline.
- Consequence for estimates: in the **primary p2005 panel**, the baseline wave 2005 outcome includes ~19–23% non-communal incidents that every later wave excludes. Wave fixed effects absorb the level shift, but any treatment-correlated composition (e.g., earthquakes affecting student brawls differently from communal fights) is not absorbed, and event-study coefficients that contrast wave 2005 against later waves mix definitional with real change. `conflict_warga` is the closest to consistent across waves (2005 single-choice 1.70% vs 2008 count-based 1.64%), which supports its use as the robustness outcome, but the 2005 single-choice construction ("most frequent type") mechanically undercounts warga relative to 2008+ any-count when multiple types co-occur.
- Status: the construction itself is intentional and documented in code comments; the defect is a **disclosure/robustness gap**, not a coding bug. Recommend: (i) explicit paper disclosure; (ii) a robustness row restricting to 2008+ waves where the definition is homogeneous.

**M2. `dist_district_cap` wave-2005 measurement break (98/99 top-code heap treated as missing only in 2003/2005).**
- Files/lines: `clean_podes_0024.do` 7808–7815 (2005: `gen dist_district_cap = r902bk21 if r902bk21 < 998 & !inlist(r902bk21,98,99)`), 6086–6093 (2003, same 98/99 exclusion on v314), vs 10176 (2008), 11724 (2011), 12090 (2014), 12390 (2018), 12716 (2021), 12931 (2024), all of which keep 98/99.
- Evidence: raw 2005 `r902bk21` ("jrk ibukota kab. (km)") has **7,963/68,637 obs (11.6%) at exactly 98 or 99** with max 580 and 0 missing — a top-code/heap signature; in the pre-aggregate the other waves show 98/99 at only 0.7–1.3%. Result in the pre-aggregate: 2005 N=60,673 (11.6% missing), p90=66, mean 29.96, versus 2008 N=75,134, p90=99, mean 44.84 (diag1/diag4 logs).
- Consequence: `L_dist_district_cap` for wave-2008 rows is missing for ~12% of villages and right-truncated for the rest, differentially from all other waves. Under a complete-case control set this silently deletes those rows; under the current missing-indicator control handling (2026-07-28 fix) the damage is contained, but the control is measured on a different scale in one wave. Recommend documenting, and either applying the same 98/99 rule in all waves or none.
- BELUM TERVERIFIKASI: whether 98/99 in PODES 2005 are official BPS codes or genuine kilometre values (no codebook confirmation found; the questionnaire PDF was not parsed).

**M3. Duplicate `id_raw_str × wave` rows: 826 rows, dominated by the KalTara Tipe-A recode collision (2014–2024).**
- Files/lines: `clean_podes_0024.do` 17675–17682 (Tipe-A recode 65xx→64xx applied to `id_raw_str` for waves ≥2014); Stage-2 collapse 18252–18262.
- Evidence (diag1/diag3/diag5 logs): 826 duplicate rows in the pre-aggregate: 2005=136 (prefixes 13, 16, 32, 63, 76, 91 — raw shared `iddesa_gab` in podes05, e.g. 1302100001 appears twice with pop 15,612 and 3,652), 2008=2, and 2014/2018/2021/2024 = 184/168/168/168 rows, **all with prefix 64**: KalTara villages recoded 65→64 collide with existing Kaltim villages carrying the same 10-digit ID. 824/826 duplicates resolve to the same `id_parent_2003`. Non-first duplicate rows with non-missing values entering `collapse (sum)`: pop 70 rows (69 in 2005, 1 in 2008); `n_schl_prm` 414 rows (69/1/92/84/84/84 across waves).
- Consequence: (i) for ~92 village-pairs per wave from 2014, two genuinely distinct villages (one KalTara, one Kaltim) are merged into one parent cell, contaminating the `(max)` conflict outcome and doubling `(sum)` school counts for those cells; (ii) ~69 parent cells in 2005 have pop summed over rows that share an ID. Scale: ≤0.3% of parent-wave cells in the affected waves, ~0.15% of villages, so no material effect on headline estimates, but the KalTara collision is a genuine mis-anchoring defect worth a fix or an explicit exclusion flag.

### MINOR

**m1. 2008: 526 villages with missing conflict gate in the raw file.** Raw `r1201a` is blank for 526/75,378 obs (verified raw, diag2); these propagate as missing `conflict_intergroup` (the only wave with nontrivial missing gates) and are removed by the Stage-2 quality filter: 450 eight-wave villages dropped (448 via conflict, 2 via pop; diag4). Correct behavior, previously undocumented magnitude.

**m2. 2003: 43 rows silently dropped with no logged count.** `clean_podes_0024.do` 7218–7259: `drop if dup==1 & unique==0` plus six hand-targeted drops take raw 68,816 → 68,773 in the pre-aggregate. Deliberate dedup, but uncounted and unlogged; add a `count`/`di`.

**m3. 2024 block uses `capture merge`.** Lines 12790–12794: if a merge of `podes2024_desa_02..04` ever fails (type change by BPS), it is silently skipped and the conflict variables (which live in `_03`) would arrive missing. Currently succeeds (2024 conflict N=84,276 full, verified), but this is the exact silent-failure pattern the 2024 block's own header comment warns against. Remove `capture`.

**m4. 2005 `mblphn` lacks a missing guard — verified harmless.** Line 7620 `gen mblphn = inlist(r911,1,2)` would fabricate 0 for missing r911; raw r911 has **0 missing** (68,637/68,637 filled, diag2), so no damage in current data. Add `if !mi(r911)` for safety.

**m5. Pre-aggregate stores the 2003 wave as `year_podes==2003`; the field-year fix to 2002 happens only inside Stage 2 (line 18271, post-collapse).** Any future consumer of `podes_full_preaggregate.dta` that keeps the first wave must re-apply the 2002 replace. Current consumers are safe: Stage 2 applies it; `12a_collapse_podes_p2005.do` and the b2005/b2008/b2011 loops drop the wave via `keep if year_podes >= 2005` (verified: harmonized panel tabulates 2002, p2005/b2005 panels start at 2005).

**m6. Stale documentation.** `.claude/rules/paper1-quickref.md` still says 2011 nagari conflict is "set to MISSING (audit pending)"; the code (11053–11155, 11386–11452) now builds West Sumatra 2011 conflict from the jorong questionnaire with a cross-instrument validation assert (`|gate_nagari − gate_jorong| < 0.02`). Also `clean_podes_0024_DOCUMENTATION.md` still lists Nias dbf inputs that are disabled by the `if 0` guard (line ~9440) and estimates the balanced panel at ~57,924 villages vs the actual 61,493.

**m7. 2008 `n_schl_prm` has 6,531 missing (N=68,847 of 75,378), unique among waves.** Consistent with a missing public/private component in the raw r601b block, but the root cause was not confirmed in the raw file. BELUM TERVERIFIKASI.

---

## What was VERIFIED (tool-executed)

1. **Coverage.** Pre-aggregate N=625,888; per-wave 68,773 / 68,635 / 75,378 / 78,609 / 82,190 / 83,931 / 84,096 / 84,276 (2003…2024), tying exactly to `matchrate_stage1.csv` (total match 99.73%, 1,707 unmatched). Reconciliation to raw: 2003 = 68,816 − 43 dedup; 2005 = 68,637 − 2 (1 targeted dup drop line 9402, 1 `desa_id==0`); 2008/2014/2018/2021/2024 exact; 2011 = 77,961 (desa file) + 648 net West Sumatra jorong→nagari additions (jorong dbf 3,631 rows verified readable). No wave skipped, none double-read. Waves 1986–2000 raw folders are intentionally outside the 2003–2024 panel (2000 block is commented out; 1993/1996 blocks build unused tempfiles).
2. **Conflict construction, wave by wave, against raw microdata.** 2003 v1703∈{1,2,4} (code 4 = 1 obs, correctly set missing); 2005 r1202a∈{1,2}, r1203a single-choice 5 categories; 2008 r1201a∈{1,2,.}, subtype counts r1201ba_/bb_/bf_ ranges 1–8; 2011 truncated names r1301b1k/b2k/b6k confirmed and correctly renamed (b3k = aparat keamanan, correctly excluded; the earlier suku=b3 bug is fixed); 2014 r1301b1_/b2_/b6_ counts 0–9; 2018/2021/2024 r1301*k2 counts (2024 disseminates counts zero-filled for all villages; the gate condition `r1301a==1 &` prevents fabrication). No 1/2-read-as-0/1 and no count-read-as-binary errors. Pre-aggregate conflict vars contain 0 non-binary non-missing values. `destring, force` in 2021/2024 touches already-numeric variables (no observations lost; conflict N full in both waves).
3. **Wave label vs field year.** Harmonized panels store the first wave as 2002 with conflict window 01aug2001–01aug2002 (line 18319–18320); other waves 01may(T−1)–01may(T), verified numerically in the p2005 panel (`conflict_start/end` means match). Lag mapping 2002→2005→…→2024 (18454–18462) consistent.
4. **Fabricated values.** The collapse-(sum) zero-fabrication guard `(count) _nn_* … replace v=. if _nn_v==0` is present at all three collapse sites (18247–18267; b-loop 18596–18611; 12a lines 83–100) and empirically effective: pop==0 and n_hh==0 counts are **zero** in pre-aggregate, unbalanced, balanced, and p2005 panels; 2014–2024 pop is honestly all-missing (structural, BPS stopped disseminating); 2008 n_puskesmas is all-missing (68,586 rows), never zero-filled. 2024 rd_asph skip-pattern zeros are remapped to missing (documented in-code).
5. **Silent drops.** Full accounting: unbalanced 547,411 → balanced 491,944 = 51,867 obs with n_waves<8 (incl. Nias flag group, 34,874 obs at n_waves=7) + 3,600 obs (450 villages) from the quality filter. Reproduced the shipped balanced panel exactly (491,944 / 61,493 villages, all with 8 waves). Unmatched villages (1,707) retain their own ID as parent; no empty-string parent groups exist.
6. **Variable drift spot-checks.** `internet` = warnet presence in **every** wave (layouts verified: 2011 r1009 "warnet"; 2014 R1007B "Keberadaan warung internet", 3=Ada; 2018 R1004 warnet) — the 0.057→0.213 jump at 2011 is a real trend, not a definition change. `mblphn` = "any cellular signal" consistently (2005–2014 inlist(1,2) of 3 categories; 2018+ inlist(1,2,3) of 4 categories, verified 2018 layout R1005C); absent 2003 (structural). `any_hh_elec`, `police`, `pusk_avail`, `n_puskesmas` means smooth across waves (0.92→0.99, 0.10–0.12, 0.39–0.41, 0.41–0.46). The one genuine drift found is `dist_district_cap` 2005 (finding M2). `mblphn_strng` is defined inconsistently across waves (2005 ==1; 2011/2014 ==2; 2018+ inlist(1,2)) but is not used in the analysis control set.
7. **Helpers.** `standardize_nm*.do` files called extension-less from `auxiliary/` contain only string-normalization `replace`s — no drops, merges, or collapses. `def_id2000_agg.do` is reached only from the commented-out 2000 section.

## What could NOT be verified (BELUM TERVERIFIKASI)

- The meaning of 2003 `v1704a` category 5 (1,730 obs): the 2003 layout carries variable labels only ("Jenis konflik"), no value labels. "Antar pelajar" is inferred from the identical category ordering in 2008–2024 questionnaires, not confirmed for 2003.
- Whether the 2005 98/99 distance heap is official BPS top-coding (M2 above).
- Root cause of the 6,531 missing `n_schl_prm` in 2008 (m7 above).
- Whether the 632 gate-positive 2024 villages without communal subtypes have their incidents recorded in the excluded b3/b4/b5/b7 columns (consistent with design; those columns were not loaded).
- The original production run log of `clean_podes_0024.do` (the file in `2. log/` is a 1 KB stub dated Jul 27); in-run Stage-1/Stage-2 counts were instead reproduced independently from the shipped outputs, which is stronger evidence but means the run-time console counts themselves were not inspected.
- Quality of reclink2 Tier 3–5 fuzzy matches (only final match counts were verified; match correctness is a crosswalk-audit topic, out of this segment's scope).

---

*Diagnostic evidence: `2. log/zz_fable_cleanraw_diag1.log` (outputs, match rates, panels), `diag2.log` (raw 2003/2005/2008 codings, raw row counts), `diag3.log` (raw 2011–2024 codings, duplicates), `diag4.log` (Stage-2 reproduction, p2005, fabricated-zero screen, distance drift), `diag5.log` (duplicate provenance by province prefix).*
