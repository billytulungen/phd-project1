# Match-Rate Audit: Raw PODES → Crosswalk → MMI → Analysis Panel

Date: 2026-07-31
Baseline: nb2005 / p2005 (`id_parent_2005`)
All figures below come from live Stata MCP and Python runs on 2026-07-31, not
from earlier logs. Diagnostic do-files:
`1. dofiles/diagnostics/zz_diag_matchrate_p2005.do`, `1. dofiles/diagnostics/zz_diag_cw_attrition_p2005.do`
(logs of the same name in `2. log/`).

---

## 1. Headline answer

The pipeline has four distinct match rates, and they are very different from
each other. Quoting a single "match rate" for the paper is misleading.

| Stage | Matched | Total | Rate |
|---|---|---|---|
| Raw PODES village-wave → `id_parent_2005` crosswalk | 544,873 | 557,115 | **97.80%** |
| Parent-wave cells surviving into the balanced panel | 435,981 | 496,613 | **87.79%** |
| Raw 2005 villages surviving as balanced-panel villages | 62,283 | 68,566 | **90.84%** |
| Panel village → `peta_desa_2005` polygon (and KRB `in_sample`) | 433,384 | 435,981 | **99.40%** |
| Panel village-wave → real ShakeMap record at the L1 lag year | 222,106 | 435,981 | **50.94%** |
| ... same, restricted to the estimation sample (`in_sample==1`) | 167,402 | 299,201 | **55.95%** |

The last row is the one most likely to be misread. It is **not** a failed merge:
a village-year with no ShakeMap footprint genuinely experienced no measured
shaking, and zero is the right value. But it means that just over 44% of the
estimation sample carries an *imputed* zero rather than a *measured* one, and
until this audit nothing in the panel let a robustness check separate the two.

---

### 1a. The balance rate specifically (village observed in all 7 waves)

Verified live in `1. dofiles/diagnostics/zz_diag_balance_rate_p2005.do`.

| | Villages | Rate vs 80,933 | Rate vs 68,566 |
|---|---|---|---|
| Observed in **all 7 waves** | 62,744 | 77.53% | **91.51%** |
| ... after the pop / `conflict_intergroup` quality rule | 62,283 | 76.96% | **90.84%** |

Two denominators, and the choice matters:

- **80,933** = every `id_parent_2005` that appears anywhere in the unbalanced
  panel. It is inflated by short-lived units: 8,232 of them (10.2%) appear in a
  single wave, largely the later-wave rows the crosswalk could not map and that
  `12a` self-assigns as their own parent.
- **68,566** = villages actually present at the 2005 anchor wave. Since the panel
  is anchored on 2005 boundaries, this is the real universe, and **91.51%** is
  the honest statement of "observed in every wave". All 62,744 all-7-wave
  villages are present at the anchor, as they must be.

Wave-count distribution across the 80,933 parents: 7 waves 77.53%, 6 waves 7.60%,
1 wave 10.17%, 2–5 waves 4.70% combined. The gap between 91.51% and 90.84% is
461 villages that are observed in all seven waves but fail the key-variable
quality rule (missing `pop` through 2011, or missing `conflict_intergroup` from
2008 on).

## 2. Crosswalk, wave by wave

`3. temp/chain_crosswalk_to_2005.csv`, 553,108 entries.

| Wave | Raw rows | Matched | Rate |
|---|---|---|---|
| 2005 | 68,635 | 65,814 | 95.89% |
| 2008 | 75,378 | 73,375 | 97.34% |
| 2011 | 78,609 | 77,957 | 99.17% |
| 2014 | 82,190 | 81,100 | 98.67% |
| 2018 | 83,931 | 82,727 | 98.57% |
| 2021 | 84,096 | 81,973 | 97.48% |
| 2024 | 84,276 | 81,927 | 97.21% |

Anchor method among matched rows: `direct_mfd` 83.37%, `self_2005` 12.54%,
`infer_unique_child` 2.70%, `fallback_2003` 1.40%.

The 12,242 unmatched rows split into two cases with very different consequences:

- **2,821 rows at the 2005 anchor wave.** `12a` assigns the village its own id as
  its 2005 parent, which for the anchor year is exactly right. No harm.
- **9,421 rows at a later wave.** These manufacture a parent that exists in only
  one wave and is therefore removed by the 7-wave balance rule. Verified: the
  balanced panel contains **zero** villages that are not genuine raw PODES-2005
  villages, so no phantom unit reaches the analysis.

Unmatched rows concentrate in the pemekaran-heavy provinces: Papua (94) 20.1%,
East Kalimantan (64) 13.4%, North Maluku (81) 8.4%, West Sumatra (13) 7.6%.

---

## 2a. Deep audit of the crosswalk: is "observed in all 7 waves" real?

"Observed in all 7 waves" only means the same `id_parent_2005` recurs. Under
pemekaran that can be manufactured by the collapse, so the chain was audited
directly. Sources: `1. dofiles/diagnostics/zz_diag_crosswalk_deep_p2005.do`,
`zz_diag_crosswalk_names.py`, `zz_diag_crosswalk_flips.py`.

### What is sound

- `(wave_id, year_podes)` is a **strictly unique key**; no child maps to two
  parents inside a wave.
- Province agreement between child id and parent id is 99.2–99.6% for
  2008–2021. It falls to 94.0% in 2024, which is the 2022–2023 Papua province
  creation, not a defect. Kabupaten agreement declines from 96.0% (2008) to
  86.3% (2024), tracking real kabupaten splits.
- **Name validation is the decisive test, and the chain passes it where it
  matters.** For links where the 2005 parent has exactly one child in that wave,
  the child's name matches the parent's 2005 name with mean similarity **96.3**
  and only **3.5%** unrelated (n=351,652). Where a parent has several children,
  mean similarity is 60.4 and 46.1% are unrelated, which is exactly what genuine
  pemekaran should look like: new villages get new names.

### `self_2005` is not confined to the anchor year

`anchor_method` by wave shows `self_2005` on **2,509 rows outside 2005**
(2011: 867, 2018: 1,529, plus 2008/2014/2021/2024). The builder assigns
`self_2005` twice: once to any row left without a method, and once to the whole
2005 wave. A later-wave village that the chain cannot place is therefore
anchored to **itself**, even though it has no 2005 row. Such a unit can never
reach seven waves, so those rows are structurally guaranteed to be dropped. This
is the same orphaning mechanism quantified below, and the label hides it: the
method name says "self-anchored at 2005" for a village that does not exist in
2005.

### What is not: the panel unit is an area, not a village

- The parent's **own id is present among its children only 81–89%** of the time
  after 2005 (88.7% in 2008, falling to 81.3% in 2024). **18.96% of
  balanced-panel villages lose their own id in at least one wave** and are
  carried by successor ids. Under BPS renumbering this is the crosswalk doing
  its job, but it means continuity rests on the chain being right, not on a
  stable code.
- Children per parent-wave rises from **1.001 (2005) to 1.154 (2024)**; the share
  of parent-waves aggregating 2+ villages rises from 0.1% to 10.4%; the maximum
  reaches 26. **11.08% of balanced villages ever aggregate more than one raw
  village.**
- Because the collapse takes `(max)` over children, a split parent has more
  chances to record a conflict. It shows: conflict rate is **5.43% for
  pemekaran parent-waves against 2.28% for single-child ones**, and the split
  share grows monotonically across waves. Year fixed effects absorb the average
  drift, not the differential. Split villages are also modestly more exposed
  (`in_sample` 73.4% vs 68.5%). The magnitude of this artifact was previously
  bounded at 1.6% of the headline
  (`quality_reports/2026-07-27_clean2005_audit`), and nothing here contradicts
  that, but the drift is real and belongs in the paper.

### A real defect: 1,071 villages are re-anchored away from their own 2005 identity

5,954 raw ids receive **different** `id_parent_2005` values in different waves.
Name comparison splits them: 22.9% carry a different name in the two waves, so
BPS recycled the code and the differing link is correct. But **74.7% carry the
same village name**, meaning the chain re-points the same village.

Narrowing to the unambiguous subset, villages that **have their own PODES 2005
row** and are nonetheless anchored elsewhere later:

| | Villages |
|---|---|
| Have a 2005 row, re-anchored to another 2005 parent later | **1,071** |
| ... of which their own id appears in all 7 waves | **936** |
| ... surviving as their own unit in the balanced panel | **0 (0.0%)** |
| Fused into a *different* 2005 village's unit | 390 |
| Orphaned onto a parent with no 2005 anchor row | 688 |

**Correction, 2026-07-31** (`2026-07-31_fable2b_reverification_REPORT.md`): the
last two rows are **not a partition** of the 1,071, they overlap by about 21
villages (390 + 688 = 1,078 > 1,071). Everything else in this section was
replicated exactly by an independent recomputation, which also found the 1,071
to be a **floor**: relaxing the same-name filter raises it to 1,385, and 87.4%
of these villages appear in all seven waves under their own id with the same
name, which refutes the merger/renumbering explanation directly.

These are not village mergers. A merged village stops appearing in PODES; 936 of
these appear under their own id in **every** wave. Example: `1101010012`
LABUHAN BAKTI has its own 2005 row, and from 2008 through 2024 every one of its
waves is assigned to parent `1101010002` LABUHAN BAJAU, a different village.
LABUHAN BAKTI's own unit is then left with one wave and dropped.

Consequences:

- **936 villages are silently deleted** from the panel although they are
  observed in all seven waves. That is 1.5% of the 2005 universe and a
  meaningful share of the 6,283 dropped villages.
- **359 balanced-panel units carry a foreign village fused into them.** Their
  conflict rate is **5.61% against 2.49%** for the rest of the panel, consistent
  with a `(max)` over two unrelated villages. They are also counted as
  "pemekaran" in `had_pemekaran`, so roughly 5% of the apparent split cases are
  crosswalk errors rather than real splits.

**The fix rule is one line of logic:** a `wave_id` that exists in the PODES 2005
roster must anchor to **itself**, and an MFD ancestor must never override a
village's own 2005 identity. The chain currently lets pre-2005 lineage win.

This is **not** applied here. It requires rebuilding
`auxiliary/build_chain_crosswalk.do` and then every downstream stage, and it
would change the panel and every number in the paper. The affected villages are
listed in `5. output/tables/audit_crosswalk_flip_consequences.csv` so the
decision can be taken on the actual cases.

## 3. Attrition is selective, and the crosswalk is the reason

Survival of raw PODES-2005 villages into the balanced panel:

| Crosswalk status at 2005 | Survived | Dropped | Survival rate |
|---|---|---|---|
| Present in `chain_crosswalk_to_2005` | 61,751 | 3,996 | **93.92%** |
| Absent (self-assigned as own parent) | 532 | 2,287 | **18.87%** |

A village the BPS master-file chain cannot track has roughly a one-in-five chance
of reaching the estimation panel, against nineteen-in-twenty for a village it can.
Those 2,287 villages are 36% of all 6,283 dropped villages. This is not a coding
error, it is a coverage limit of the source crosswalk, but it is selective
attrition and the paper should say so rather than report 90.84% as if it were
random.

---

## 4. Boundary geometry

`peta_desa_2005.gpkg` holds 72,744 polygons; at build time it covered
65,794/68,637 = 95.9% of PODES-2005 villages (build log
`2. log/build_peta_2005_from2014.log`).

On the balanced panel: **371 of 62,283 villages (0.60%) have no polygon at all.**
They cannot receive KRB or MMI, so `in_sample` is missing for all 2,597 of their
village-waves and they never enter the estimation sample. Verified directly:
zero rows with `has_geometry==0 & in_sample==1`.

`in_sample`: 299,201 ones, 134,057 zeros, 2,723 missing.

---

## 5. Treatment source: ShakeMap availability

USGS catalog: 59,975 events (M≥4.0, 2000–2024). Of these, **1,679 have a ShakeMap
product (2.80%)**; 58,296 are confirmed by the USGS API to have none; the April
2026 download run recorded **0 failures**, so nothing was lost to network errors.

The availability is not uniform over time. Share of **M≥5.5** events with a
ShakeMap:

| Period | Coverage of M≥5.5 events |
|---|---|
| 2000–2012 | 41% – 68% per year |
| 2013–2024 | **100% every year** |

**Correction, 2026-07-31** (`diagnostics/zz_diag_eq_catalog.py`): "M≥5.5" is not
the same object on both sides of 2013. USGS switched moment-magnitude reporting
from mwc/mwb to mww (W-phase) at exactly this boundary; among M≥5.5 events mwc
fell 58.7%→0.8% while mww rose 8.0%→87.9%, and although the total event count is
flat (29,679 vs 30,297) the whole magnitude distribution shifted down about 0.1
(mean 4.594→4.492). Pre-2013 magnitudes are therefore slightly inflated relative
to the later scale, which inflates the pre-2013 denominator here. At the
scale-equivalent threshold M≥5.6, pre-2013 coverage is **57.0%** rather than
53.2% (60.4% at M≥5.7). The cliff is real and survives the correction, since the
scale shift accounts for only about 4 of the roughly 47 percentage points, but
the honest figure to quote is **53–57%**, not 53.2%.

This is a property of the USGS archive, not of this pipeline: spot checks on the
largest missing events (`usp000d0v4` M7.3 2004, `usp000e8ys` M7.6 2006,
`usp0009y2g` M6.5 2000, `usp000by7z` M6.9 2003, `usp000hz7h` M6.7 2011) confirm
via the ComCat API that no `shakemap` product exists for them today. Nineteen
M≥6.5 events in the window have no ShakeMap, most of them offshore or in the
Philippines/Timor.

The consequence is real and belongs in the paper: exposure is systematically
under-measured for the 2005, 2008 and 2011 waves and fully measured from the
2014 wave onward. False negatives in early waves attenuate the reduced-form
coefficient and push first-exposure cohort assignment later than the truth,
which matters specifically for the staggered (CS) estimates.

---

## 6. Defects found and fixed

### 6.1 Seven downloaded events were silently dropped from exposure

`04a_mmi_spatial_join_native.py` reads `mmi_mean.flt` only, and counted three
different failures under one `skipped` tally. Seven 2013 events
(`usc000gwpr`, `usc000f6jp`, `us2013lndj`, `usb000ij2v`, `usc000f2p0`,
`usb000h5zp`, `usb000i0ye`) were downloaded but hold no raster, because USGS
published `shape.zip` and `grid.xml` for them and no `raster.zip` (verified
against the API). They were therefore absent from exposure with nothing in the
log to show it. `PIPELINE.md` documents `mi.shp` as a secondary fallback; that
fallback was never implemented.

**Materiality, measured before deciding to act.** Overlaying the seven events'
MMI contour polygons on `peta_desa_2005` (script in the session scratchpad):
4,132 villages are touched, and the largest village-level area-weighted mean MMI
any of them produces is **4.30**. Both thresholds are far above that:

- villages crossing into `D_mmi6` = **0**
- villages crossing into `D_mmi5` = **0**

So the primary dummy treatment and the absorbing `D_treat` specification are
unaffected. Only the continuous `mmi_mean` for calendar 2013 would move, which
is the L1 lag of the 2014 wave alone.

**Fix applied:** the three skip reasons are now counted separately, the
downloaded-but-rasterless case is logged as a pipeline gap with each event named,
and an audit file `3. temp/mmi_skipped_no_raster_b2005.csv` is written whenever
the case occurs. The exposure data itself is deliberately left unchanged, since
recovering these seven events cannot move any treatment indicator and mixing
contour-polygon values with raster zonal means would break the comparability of
the exposure measure across events.

### 6.2 Zero-filled MMI was indistinguishable from measured zero

`12b_merge_mmi_p2005.do` replaced every missing lag value with 0 inside the
2000–2024 window. That is correct for a village whose polygon simply saw no
shaking, and wrong for a village with no polygon, which could never have had a
record in the first place. Nothing in the code separated the two, and nothing in
the saved panel recorded which rows were imputed.

**Fix applied:**

- new `has_geometry` flag (village has a `peta_desa_2005` polygon);
- new `L1_has_mmi_record`, `L2_has_mmi_record`, `L3_has_mmi_record` flags
  (a real ShakeMap record existed for that lag year, versus zero-filled);
- a hard `assert` that no row with `has_geometry==0` is ever `in_sample==1`,
  so a fabricated zero can never enter the estimation sample unnoticed;
- coverage lines added to the log.

These four variables carry through `M1_dropin_2005_inputs.do` into
`podes_mmi_native_b2005.dta` and `analysis_panel_nb2005.dta`. They give the
robustness row that `CLAUDE.md` §8 flags as still owed ("11.78% baris in-sample
tidak punya catatan exposure ... Perlu disclosure + baris robustness"): the
sample can now be split on measured versus imputed exposure.

### 6.3 Verification that nothing else moved

`12b` re-run: N=435,981, `in_sample==1`=299,201, treated=1,824, windowed
exposed=3,899 — every figure identical to the 2026-07-27 run, `k` 78 → 82 for
the four new flags. `M1` re-run: N=435,981, villages=62,283, unchanged.

---

## 7. Open items for the author (not fixed here)

0. **Apply the self-anchor rule to the crosswalk** (§2a). 1,071 villages with
   their own 2005 row are re-anchored elsewhere; 936 of them are observed in all
   7 waves yet none survives, and 359 panel units carry a fused foreign village
   whose conflict rate is more than double the panel average. This is the
   clearest defect found, and unlike the others it is a correctness issue rather
   than a coverage limit. It requires a full rebuild.
1. **Recover the 2,821 crosswalk-missing 2005 villages.** They are the single
   largest identified source of selective attrition (36% of dropped villages).
   Recovery needs name-based fuzzy matching plus manual verification, and would
   change every number in the paper. This is a decision, not a bug fix.
2. **Disclose the pre-2013 ShakeMap gap** in the data section, and consider a
   robustness column restricted to the 2014–2024 waves where M≥5.5 coverage is
   complete, using the new `L1_has_mmi_record` flag.
3. **Decide whether the paper reports the 50.94% figure at all.** If it does, it
   must be framed as measured-versus-imputed exposure, not as a merge failure.
