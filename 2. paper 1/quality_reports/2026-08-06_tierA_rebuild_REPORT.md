# Tier-A From-Raw Rebuild — Report
Date: 2026-08-06
Session log: `quality_reports/session_logs/2026-08-06_tierA_rebuild.md`
Master used: `1. dofiles/00_master_tierA_only_20260806.do`
Baseline archive: `4. cleandata/_baseline_20260806/`, `3. temp/_baseline_20260806/`
Manifest (sha256 + size, recorded before anything moved): `quality_reports/2026-08-06_baseline_manifest.csv`

## Headline

The canonical analysis panel **reproduces from raw data**. Every outcome, treatment,
and control variable in `podes_mmi_p2005_b2005.dta` is identical to the baseline,
value for value, across all 441,805 rows.

The GIS legs reproduce byte-for-byte. One real defect surfaced: `clean_podes_0024.do`
sorts without `stable` and without a `sortseed`, so tied fuzzy-match scores and tied
`(firstnm)` selections resolve differently per run. Measured effect between the two
vintages: **one village reassigned between neighbouring parents** (62,803 parents on
both sides, symmetric difference 2), **one outcome cell flipped**, ~20 covariate cells,
and unstable representative-label selection in 5.4% of rows. Negligible for estimation,
disqualifying for byte-level reproducibility of the b2003-anchored panel.

## 1. Execution

Ran 2026-08-06, 10:07:48 → 12:52:41 = **2 h 45 min**. Result: **11 of 11 steps OK,
0 failures, 0 `r(NNN)` error codes** anywhere in the master log. All nine headline
outputs confirmed present.

| Tag | Step | Duration |
|-----|------|----------|
| A.0 | `build_chain_crosswalk.do` (NEW — see §4) | 1 m 53 s |
| A.1 | `clean_podes_0024.do` | **1 h 57 m 40 s** |
| A.2 | `02_build_crosswalk_nb2005.do` | 3 s |
| A.3 | `03_clean_podes_nb2005.do` (guard skip, correct) | < 1 s |
| A.4 | `04b_build_peta_nb2005.do` | 1 m 38 s |
| A.5a | `04a_mmi_spatial_join_native.py` | 33 m 35 s |
| A.5b / A.6b | MMI + KRB join wrappers | < 1 s each |
| A.6a | `04b_krb_spatial_join_native.py` | 8 m 53 s |
| A.7 | `07b_merge_nb2005.do` | 27 s |
| A.8 | `10_build_event_assignment.py` | 4 s |
| A.9–A.11 | p2005 collapse, MMI merge, first exposure | 40 s total |

The do-file comment estimating A.1 at "~45 min" is wrong by a factor of 2.6; it took
1 h 58 m. The pre-run benchmark estimating A.5a at ~145 min was also wrong, in the
other direction: it assumed all 2,102 rasters would be processed, but most USGS
catalogue events have no ShakeMap raster (2023: 3,369 events, 80 processed, 3,289
skipped), so the true cost was 33.5 min. **A per-event rate is not a valid basis for
extrapolation unless the skip rate is modelled.**

## 2. Reproduction results

Checksums, not file sizes. Several files below are identical in size and different in
content, so size proves nothing (see §5).

| Output | Result |
|--------|--------|
| `3. temp/chain_crosswalk_to_2003.csv` | **byte-identical** — sha256 `d935a1ca5d7142eb…`, 621,925 lines |
| `3. temp/mmi_annual_raster_native_b2005.csv` | **byte-identical** — sha256 `9dcd5040f36e6aa1…`, 966,200 lines |
| `4. cleandata/krb_flag_native_b2005.csv` | **byte-identical** — sha256 `597a1a3c591d6552…`, 72,745 lines |
| `3. temp/mmi_skipped_no_raster_b2005.csv` | **byte-identical** — same 7 events |
| `3. temp/mmi_event_native_b2005.csv` | content-identical; row order only (sorted sha256 both `b53aa35ce581d18e76ac`) |
| `3. temp/peta_desa_2005.gpkg` | hash differs — GeoPackage is SQLite and carries internal timestamps |
| `4. cleandata/podes_mmi_p2005_b2005.dta` | **all 29 measured metrics identical**; see §3 |
| `4. cleandata/podes_panel_b2005_harmonized.dta` | 46 of 50 variables differ; see §4 |
| `4. cleandata/podes_mmi_native_b2005.dta` | N = 436,198 — the documented stale path; see §6 |

**The treatment variable is fully reproducible.** Village-year MMI, the seismic-hazard
sample flag, and the event-level exposure records all came back identical from the raw
2,102 ShakeMap rasters and the KRB vector layer.

## 3. Canonical panel: `podes_mmi_p2005_b2005.dta`

Verified independently in R (`haven` + `data.table`), never reading Stata's own diff.

All 29 metrics identical: 441,805 rows, 63,115 villages × 7 waves, balanced, 0 duplicate
keys, `in_sample` = 303,457, `has_geometry` = 439,124, `L1_has_mmi_record` = 253,778,
`L1_D_mmi6` = 4,090. Mean `conflict_intergroup` = 0.0250359321420636 on both sides, to
the last decimal. Mean `L1_mmi_mean` = 1.93813685135165 on both sides. All seven
wave-level outcome means identical.

Row-level comparison after aligning on `village_code × year_podes` (keys verified
unique and identical on both sides), all 82 columns:

| Differing column | Rows | Share of 441,805 |
|---|---|---|
| `desa` | 193 | 0.044% |
| `kec` | 188 | 0.043% |
| `bps`, `province`, `region`, `prov_id` | 163 each | 0.037% |
| `region_id` | 132 | 0.030% |
| `type`, `kec_id` | 25 each | 0.006% |
| `desa_id` | 5 | 0.001% |

Every differing column is an administrative name or code. **No outcome, no treatment,
no control, no sample flag differs.** These are the tail of the §4 defect reaching
label fields.

## 4. Live defect: non-deterministic sort order in the PODES cleaner

> **CORRECTED 2026-08-06, after this section first circulated.** The original version
> reported "8,980 villages (14.30%) permuted" and "2,075 outcome rows changed". Both
> figures were wrong. They came from aligning the two vintages on `village_code`, which
> `clean_podes_0024.do:18692-18694` builds as `gen village_code = sum(first_obs)` after
> `sort id_parent_2003 year_podes` — a **sequential position index**, labelled in the
> code itself as "Sequential village ID". It is not a stable identifier: change one
> parent anywhere in the sorted order and every village_code after it shifts by one, so
> a comparison keyed on it reports a whole band of spurious differences. The corrected
> figures below come from re-aligning on `id_parent_2003 × year_podes`. **Lesson: never
> diff two vintages on a derived index.**

### What actually differs

Parent set: **62,803 in both vintages, symmetric difference exactly 2.** One parent left
(`1409030015`, Riau), one arrived (`3204200021`, West Java). Seven cells appear only in
the rebuild and seven only in the baseline: one parent × seven waves each.

Realigned on `id_parent_2003 × year_podes` over the 439,614 shared cells:

| Variable | Rows differing | Share |
|---|---|---|
| `village_code` | 62,853 | 14.3% — **artifact of the sequential index** |
| `desa` | 23,599 | 5.4% |
| `desa_id` | 23,166 | 5.3% |
| `kec` / `kec_id` | 2,463 / 2,301 | 0.6% |
| `type` | 1,028 | 0.23% |
| `region`, `region_id`, `bps`, `province`, `prov_id` | 210–509 | ≤0.12% |
| `n_schl_prm`, `pop`, `n_hh` (and their lags) | 21–22 each | 0.005% |
| `dist_district_cap`, `n_puskesmas`, `n_schl_sec`, `mblphn`, `police`, `rd_asph` … | 2–12 each | ≤0.003% |
| **`conflict_intergroup`** | **1** | **0.0002%** |

The single outcome difference is parent `1409030010`, wave 2008, 0 → 1 — the same
kecamatan as the swapped parent `1409030015`. Total `conflict==1` on the stable key:
11,130 vs 11,129. Mean 0.0253176650 vs 0.0253153903.

So the real divergence is: **one village reassigned between two neighbouring parents**,
plus unstable selection of which child village supplies the representative label in
pemekaran cells.

### Cause

`sort` in Stata without `stable` does not preserve the order of tied observations, and
`clean_podes_0024.do` sets no `sortseed` anywhere; `sort … , stable` appears only at
line 7216 and inside dead blocks. Two runs on byte-identical inputs can therefore
diverge. Two mechanisms carry it:

1. **Tie-breaking on equal fuzzy-match scores.** Lines 17833, 17875, 17963, 17970 do
   `bysort _uid (score_tN): keep if _n == _N`. The sort key is only (`_uid`, score), so
   two candidate parents with an identical reclink2 score are separated by the random
   tie order — a coin flip per run. Tier 5 (village name alone, ≥0.92, within kabupaten)
   is where equal scores are most likely, common Indonesian village names being what
   they are. One flip moves one village between parents, which is exactly the observed
   single swap.
2. **`(firstnm)` over an unstable order.** The `sort id_parent_2003 year_podes` at 18205
   is not unique within a parent×wave cell when pemekaran put several raw villages in it,
   so `(firstnm) type bps province region kec desa …` (18259-18260, 18604-18605; also
   `12a:91`) picks a different sibling per run. This explains the 23,599 `desa`
   differences, the 10 label columns that differ in the canonical panel (§3), and why
   `podes_full_preaggregate.dta` has identical size but a different checksum.

Hypotheses tested and **rejected**:

- **Unstable `bys X: keep if _n == 1` on `district_crosswalk`.** Real pattern (10+
  occurrences), but on inspecting tie contents, line 8015 has zero tie groups whose kept
  columns differ and line 6523 has exactly one (`bps_2001 = 9400`, Papua). Wrong scale
  and wrong geography.
- **Circular dependency on `crosswalk_all_waves_to_2003.dta`.** Traced through the code:
  the file is read at 13415, Nias-dropped, saved at 13423, and then **never read again**
  before being rebuilt from scratch at 17493-17517 out of four tempfiles, none of which
  descends from it. Its only role is existing so line 13415 does not fail. **Content has
  no path to the final `id_parent_2003`.** This was the leading suspect; it is dead.

### Why it matters, and how much

Under village fixed effects a genuinely misassigned village would put the wrong unit's
outcome against geographically assigned MMI. At the measured scale — one parent, one
outcome cell, ~20 covariate cells — the estimation impact is negligible. What is not
negligible is reproducibility: without `set sortseed` or deterministic tie-breakers,
**two runs of A.1 on byte-identical inputs will not produce a byte-identical
b2003-anchored panel**, by construction.

### Fixes worth making

1. `set sortseed` at the top of `clean_podes_0024.do`, or add a deterministic
   tie-breaker column to every `bysort … : keep if _n == 1 / _n == _N`.
2. Have Tier 3-5 write `match_method` (currently left empty at 17851, 17892, 17977), so
   fuzzy-assigned villages are identifiable in the output.
3. Break `(firstnm)` ties explicitly, e.g. by sorting on `id_raw_str` within the cell.

## 5. Method corrections made during this work

Recorded because each produced a wrong intermediate conclusion.

**Byte size is not content.** `podes_full_preaggregate.dta` is 153,368,328 bytes in both
vintages and has different sha256 (`63b81269…` vs `0c6b7969…`). A permutation does not
change file size. An early conclusion that the defect was confined to the retired native
path rested on a size comparison and was wrong. Every reproduction claim in this report
uses checksums.

**The GIS cross-check script had a nodata bug.** `zz_crosscheck_mmi_sample.py` hard-coded
`nodata = -999.0`, but ShakeMap `.flt` grids declare `nodata = 999.0` (positive). Passing
-999 masked nothing, so nodata pixels were averaged in as ground shaking: one probe
returned mean MMI **667.108** where the truth is **3.324**. The pipeline was never
affected — `04a_mmi_spatial_join_native.py:180` reads the value off the raster. Fixed;
after the fix, max disagreement fell from 663.78 to 2.38 and mean from 12.02 to 0.0497,
with 89 of 93 pairs agreeing exactly.

**Scope of the GIS cross-check, stated honestly.** The four residual disagreements are
tiny polygons where plain `zonal_stats(all_touched=False)` and a `geometry_mask` average
select different pixels. Neither is the pipeline's method: `sample_raster_zonal_stats`
was rewritten 2026-07-31 to use supersampling plus `all_touched=True` plus a
representative-point fallback. This cross-check therefore compares two simplified
implementations and does **not** validate the pipeline's aggregation rule. The real
evidence for the MMI leg is that its output reproduced byte-identically from raw rasters.

**The R diff reported a present file as absent.** Its "REBUILD FILE ABSENT" branch fired
whenever *any* metric was NA on one side, which happens when a file's column set changes.
Fixed to distinguish a missing file from a changed column set.

## 6. Pre-existing issues confirmed

- **`4. cleandata/district_crosswalk.dta` was missing from disk** and is read without a
  guard by A.1 at lines 6521, 8013, 9722. A from-raw rebuild would have died at 6521 with
  r(601). Rebuilt from `District_Proliferation_Crosswalk_Revised_YearEndBPS_v2.xlsx` via
  `_archive/helpers_unused/clean_raw/clean_district_crosswalk.do`; 548 obs, and
  `bps_1998`–`bps_2005` plus `year_est` match `district_crosswalk_complete_2025.dta`
  exactly. **That builder is in no master** — a replication-package gap.
- **KRB path mismatch, fixed.** `04b_krb_spatial_join_native.py:207` writes to
  `4. cleandata/`, while `06c_krb_join_nb2005.do` lines 21 and 28 guarded and confirmed
  `3. temp/`. The guard never matched, so every pass re-ran the ~3-minute Python join and
  then died r(601), tagging A.6b FAILED although the join had succeeded. Both lines now
  point at `4. cleandata/`; A.6b completed in under a second this run.
- **Master step order contradicts data dependencies.** A.1 reads
  `chain_crosswalk_to_2003.csv` at line 17434, but its only producer,
  `auxiliary/build_chain_crosswalk.do`, is reached via A.2 — after A.1. On a machine that
  has run before, A.1 silently consumes the previous run's crosswalk. The Tier-A master
  adds step **A.0** to build it first; the result was byte-identical to baseline, so this
  ordering fix costs nothing and removes a silent dependency.
- **`podes_mmi_native_b2005.dta` came back with N = 436,198**, exactly as
  `07b_merge_nb2005.do:20` warns for the `04_mmi_merge_native.do` path. In a full run,
  B0.0/M1 overwrites it with a drop-in copy of the p2005 panel. Tier B was not run here,
  so it stayed stale. Expected, not a new defect.
- **Six chain links have no live producer** and were seeded, not rebuilt:
  `crosswalk_all_waves_to_2003.dta`, `manual_corrections_to_2003.csv`,
  `peta_desa_2003.gpkg`, `peta_desa_2005_OLD_2011shp.gpkg.bak`,
  `chain_crosswalk_to_2005.csv`, `podes_mmi_b2005.dta`. Of these,
  `manual_corrections_to_2003.csv` is read inside `cap {}`: if it disappears, the
  crosswalk silently loses roughly 9,981 villages with no error raised.
- **Baseline vintage is older than assumed.** `podes_panel_b2005_harmonized.dta` in the
  archive is dated **27 July 15:39**, not 4 August — consistent with the skip-guards
  meaning A.1 had not actually run since late July.

## 7. Does `id_parent_2003` still matter? One live consumer.

The b2003 vintage is retired and the primary panel is anchored on `id_parent_2005`, so
the natural question is whether §4 touches anything live. Traced through the corpus:

**Yes, exactly one path, and it is in the master.** `00b_build_analysis_panel_nb2005.do`
(master step B0.0b, `00_master_paper1_nb2005.do:172`) reads
`podes_panel_harmonized.dta` at `year_podes == 2002`, collapses the control set by
`id_parent_2003`, bridges to `id_parent_2005` via `chain_crosswalk_to_2005.csv`, and
emits the `b0_*` baseline controls into `analysis_panel_nb2005.dta` — the file nearly
every Tier-B regression loads. So the defect does reach the primary specification, but
only through baseline control values, and only for parents that genuinely moved, diluted
by two successive `collapse (mean)` steps.

Everything else is clear: `12a_collapse_podes_p2005.do` ignores `id_parent_2003`
entirely and keys on `id_raw_str × year_podes` against `chain_crosswalk_to_2005.csv`
(`12a:61`), which is why the canonical panel reproduced. The ~80 Tier-B do-files that
mention a variable named `id_parent_2003` are reading the post-M1 panel, where that
variable holds 2005 content (`M1_dropin_2005_inputs.do:39`). `07b`'s use is transient —
its output is overwritten by M1.

## 8. Recommendation

**Do not swap the baseline yet**, but the reason is no longer "an unexplained 14%
defect". The canonical panel's analysis variables are identical either way, so swapping
buys nothing, while keeping the archive preserves the only comparison point.

Priority order:

1. **Make the cleaner deterministic** — the three fixes at the end of §4. This is the
   real finding: as written, `clean_podes_0024.do` cannot produce a byte-identical
   b2003-anchored panel twice, so any future "reproduced exactly" claim about that path
   is unverifiable. Note this also qualifies the recorded 2026-07-25 byte-identical
   reproduction: it can hold for the p2005 path, but for the b2003 fuzzy tiers it is
   mechanically not guaranteed.
2. **Quantify the `b0_*` impact** from §7, cheaply: the parents that actually changed are
   known (`1409030015` → `3204200021`, plus the ~20 covariate cells), so the effect on
   the baseline controls can be computed from files already on disk without re-running
   anything.
3. Add `clean_district_crosswalk.do` to the master, or commit its output — it is read
   without a guard and was missing from disk.
4. Give `manual_corrections_to_2003.csv` a hard `confirm file` instead of `cap {}`; its
   silent absence drops roughly 9,981 villages from the crosswalk with no error.
5. Re-run the regressions. Every N in `2. paper 1/CLAUDE.md` §8 was computed on a
   435,981-row panel that no longer exists; the panel on disk has 441,805 rows.
