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

The GIS legs reproduce byte-for-byte. One real defect surfaced: the PODES cleaning
step assigns a different `id_parent_2003` to 8,980 of 62,803 villages (14.30%)
depending on state left by the previous run. That defect does **not** reach the
canonical panel's analysis variables, but it is live and its cause is not yet
established.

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

## 4. Live defect: non-deterministic village-to-parent assignment

In `podes_panel_b2005_harmonized.dta` (439,621 rows, 62,803 villages — dimensions
identical to baseline, keys unique and identical), **46 of 50 variables carry different
values**, led by `id_parent_2003` in 62,860 rows = **8,980 villages × 7 waves = 14.30%
of all villages**.

It is a permutation, not a level change:

- `conflict_intergroup`: 1,038 rows flip 0→1, 1,037 flip 1→0. Total `conflict==1`:
  11,130 vs 11,129, a net difference of **one observation**.
- Mean `pop`: 3,494.9 vs 3,494.8.
- **100% of changed outcome rows (2,074 of 2,075) belong to villages whose
  `id_parent_2003` shifted**; for `pop`, 99.9%.

The same values attach to different villages. Affected provinces (old `id_parent_2003`
prefix): 16 (2,374), 18 (2,122), 32 (1,337), 15 (1,173), 17 (1,061), 14 (329), 19 (310),
31 (266). Not West Sumatra, so unrelated to the 2026-07-27 nagari fix.

The shift is index-shaped, not random: village 12071 gets `1409040001` (new) vs
`1409030015` (old); village 12072 gets `1409040002` vs `1409040001` — the value that in
the new run went to 12071.

**Why it matters.** Under village fixed effects, if village *v*'s record actually
belongs to village *v±1*, the fixed effect absorbs the wrong unit and geographically
assigned MMI attaches to another village's outcome. The aggregate distributions barely
move, which is exactly why this is invisible in summary statistics.

### Cause: NOT established

Two hypotheses were tested and largely rejected:

1. **Unstable tiebreakers.** `clean_podes_0024.do` contains 10+ `bys X: keep if _n == 1`
   patterns (lines 2333, 4427, 5591, 5779, 6523, 8015, 9723, 13228, 13238, 13247) whose
   result depends on row order, and `district_crosswalk.dta` does contain ties (103
   `bps_2001` values, 58 `bps_2005` values). But on inspection of tie contents: line 8015
   has **zero** tie groups whose kept columns differ, and line 6523 has exactly **one** —
   `bps_2001 = 9400` (Papua, `bps_1999` 9100 vs 9300). One Papua district cannot produce
   8,980 villages across Sumatra and Java. Real bug, wrong scale.
2. **Circular dependency.** `3. temp/crosswalk_all_waves_to_2003.dta` is read at
   A.1:13415 *before* A.1 rewrites it at 17517, so it carries state from the previous
   run. This remains the leading suspect because it is the one input that differs by
   construction between runs, but it has not been isolated.

**Next step:** re-run A.1 twice from an identical starting state, varying only
`crosswalk_all_waves_to_2003.dta`, and check whether the 8,980-village set reproduces.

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

## 7. Recommendation

**Do not swap the baseline yet.** The canonical panel's analysis variables are identical
either way, so nothing is gained by swapping, and the §4 defect should be understood
before the pipeline's output is blessed as canonical.

Priority order:

1. Isolate the §4 cause (test described there). Until then, treat the village-to-parent
   assignment as run-dependent for 14.30% of villages.
2. Decide whether `id_parent_2003` still matters. The b2003 vintage is retired and the
   primary panel is anchored on `id_parent_2005`, which reproduced exactly — if nothing
   live consumes `id_parent_2003`, §4 is a latent defect rather than an active one.
3. Add `clean_district_crosswalk.do` to the master as step A.-1, or commit its output.
4. Give `manual_corrections_to_2003.csv` a hard `confirm file` instead of `cap {}`.
5. Re-run the regressions. Every N in `2. paper 1/CLAUDE.md` §8 was computed on a
   435,981-row panel that no longer exists; the panel on disk has 441,805 rows.
