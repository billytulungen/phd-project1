# Adversarial Re-verification (fable2b): Match-Rate Audit and IPE Validation Claims

Date: 2026-07-31
Scope: claims in `quality_reports/2026-07-31_match_rate_audit_REPORT.md` and
`quality_reports/2026-07-31_ipe_vs_shakemap_VALIDATION.md`.
Method: independent recomputation with fresh scripts (`1. dofiles/diagnostics/zz_fable2b_*`),
never re-running the originals. All data READ-ONLY.

STATUS: COMPLETE. Scripts: `zz_fable2b_crosswalk_claims.py`,
`zz_fable2b_claim1_subset.py`, `zz_fable2b_ipe_reverify.py`,
`zz_fable2b_gap_bybin.py` (logs of the same names in `2. log/`).

Bottom line: the match-rate audit is solid — claims 1–4 replicate essentially
exactly from independent code, and the merger/renumbering alternative to the
crosswalk defect is refuted by direct name-across-wave checks. The rebuild
case (claim 1) stands and is, if anything, conservative (broad count 1,385).
The IPE report's design and conclusion hold, but two quantitative statements
should not be quoted as-is: the 64.0%/37.1% "ceiling" (beaten by a logistic:
68.7%/37.5%) and the 18–87 (1–5%) gap bound (a per-bin calibration gives up
to ~139, i.e. up to ~7.6%).

## Verdict table (updated as work completes)

| # | Claim | Verdict | Their number | My number |
|---|---|---|---|---|
| 1 | Crosswalk defect (1,071 / 936 / 0 survive / 390 fused / 688 orphaned / 359 carriers 5.61% vs 2.49%) | **CONFIRMED** (understated if anything; fused/orphaned counts overlap by 21) | 1,071 / 936 / 0 / 390 / 688 / 359 / 5.61 vs 2.49 | 1,072 / 937 / 0 / 402 / 691 (overlap 21) / 369 / 5.61 vs 2.49; broad count without the same-name filter is **1,385** |
| 2 | Four match rates 97.80 / 87.79 (90.84) / 99.40 / 50.94 (55.95) | **CONFIRMED** (all five figures exact) | 97.80 / 87.79 / 90.84 / 99.40 / 50.94 / 55.95 | 97.80 / 87.79 / 90.84 / 99.40 / 50.94 / 55.95 |
| 3 | Balance rate 62,744 = 91.51% of 68,566; 62,283 = 90.84% | **CONFIRMED**, incl. denominator choice | 62,744 / 68,566 / 91.51% / 461 quality-rule gap | identical, recomputed from the unbalanced panel |
| 4 | Selective attrition 93.92% vs 18.87% | **CONFIRMED**, with a caveat the report omits | 61,751/65,747 and 532/2,819 | identical; but absent villages are smaller (median pop 1,279 vs 2,022), 8.9% nagari (vs 0.4%), and 38.8% appear in only one PODES wave ever |
| 5 | IPE cannot reproduce D_mmi6; ceiling 64.0% sens @ 37.1% prec; 64.3% per-event offset; split honest | **PARTIALLY WRONG** (conclusion holds; the "ceiling" is not a ceiling) | 64.0% @ 37.1% is "the best any point-source predictor can do" | a richer logistic reaches **68.7% @ 37.5%** and 62.9% @ 45.8% — better, still unusable as treatment. Split honest (0 overlap, 0 near-duplicate leakage); decomposition 64.3% replicates and survives an unbiased split-half check (64.0%) |
| 6 | Pre-2013 gap = 18–87 treated village-waves (1–5% of 1,824) | **PARTIALLY WRONG** (range too tight at the top; direction and "minor" verdict hold) | 18–87 (global calibration scalars 0.48 / 0.70) | raw ≈ 9 / 66; global-corrected ≈ 18 / 95; **per-magnitude-bin corrected ≈ 139** (7.6% of treated). Calibration is unidentified exactly where the missing events live (M<5.5: 1 and 0 treated holdout rows) |

## Details

### Claim 1 — the crosswalk re-anchoring defect: CONFIRMED

Script: `1. dofiles/diagnostics/zz_fable2b_crosswalk_claims.py`,
`zz_fable2b_claim1_subset.py` (logs of same names in `2. log/`). Written from
scratch; independent of the original `zz_diag_crosswalk_flips.py` logic.

Recomputed from `podes_full_preaggregate.dta` + `chain_crosswalk_to_2005.csv`:

- 2005-roster ids (68,566 distinct) appearing in a later wave: 58,940.
- With >=1 later wave anchored to a parent that is not their own id: **1,385**
  (broad definition, no name filter).
- Restricting to villages that carry the SAME name across waves (sim >= 85,
  the original's implicit definition): **1,072** vs their 1,071 — a one-unit
  tie-break difference in the string similarity, not a substantive gap.
- Of the subset, observed in all 7 waves under their own id: **937** (claim 936).
- Surviving as their own balanced-panel unit: **0** — confirmed even on the
  broader 1,385 set.
- Fused into an existing 2005 village: **402**; orphaned onto a non-2005
  parent: **691**; overlap (both) **21**. Their 390 + 688 = 1,078 > 1,071
  is explained by this overlap — the categories are not disjoint. This is the
  small counting error; it changes nothing material.
- Balanced units carrying a fused different-name village: **369** (their 359;
  the ±10 is definition sensitivity in the name threshold). Their conflict rate
  differential replicates EXACTLY: **5.61% vs 2.49%**.

**The merger/renumbering alternative is refuted for this subset.** Tested
directly: 87.4% of the 1,072 appear in ALL seven PODES waves under their own
id, and 89.1% are still enumerated in 2024, with the same village name
(examples verified by name across waves: TANAH PUTIH anchored to MERDEKA,
NGASO to ALIANTAN, TEMAJUK to SEBUBUS, PANJO to BANCEA — names identical in
every wave). A village genuinely absorbed by another stops being enumerated; a
BPS renumbering changes the name attached to the code. Neither happens here.
The counter-argument in the original report is sound.

Nuances the original underplays:

1. The same-name restriction is conservative: the broad count is 1,385. The
   ~313 different-name cases are plausibly correct re-pointing after code
   recycling, so 1,071 is the right headline, but it is a floor, not a ceiling.
2. Zero villages are re-anchored at the 2005 wave itself (verified: 0), so the
   defect is purely a later-wave phenomenon — consistent with the report's
   "pre-2005 MFD lineage wins" diagnosis.
3. Fused (390) and orphaned (688) overlap by ~21 villages; the report presents
   them as a partition of 1,071. Cosmetic.
4. The "roughly 5% of apparent split cases are crosswalk errors" line checks
   out: 369 fused carriers / 6,903 balanced villages ever `had_pemekaran==1`
   = 5.3%.
5. The flagship example replicates in the raw crosswalk: `1101010012`
   (LABUHAN BAKTI) has no 2005 crosswalk row and every wave 2008–2024 is
   `direct_mfd`-anchored to `1101010002` (LABUHAN BAJAU).

### Claims 2 and 3 — the four match rates and the balance rate: CONFIRMED

Every figure replicates exactly from independent code paths:

| Stage | Mine | Theirs |
|---|---|---|
| Crosswalk raw rows 2005–2024 | 544,873 / 557,115 = 97.80% | same |
| Per-wave rates | 2005 95.89 / 2008 97.34 / 2011 99.17 / 2014 98.67 / 2018 98.57 / 2021 97.48 / 2024 97.21 | same |
| Balanced retention (rows) | 435,981 / 496,613 = 87.79% | same |
| Balanced villages / anchor | 62,283 / 68,566 = 90.84% | same |
| All-7-wave villages | 62,744 = 91.51% of 68,566; quality-rule gap 461 | same |
| Geometry | 371 / 62,283 villages no polygon; 433,384/435,981 = 99.40% village-waves | same |
| in_sample split | 299,201 / 134,057 / 2,723 | same |
| L1 exposure record | 222,106 / 435,981 = 50.94%; in-sample 167,402 / 299,201 = 55.95% | same |
| Treated village-waves | 1,824 | same |

Denominator checks requested: 68,566 is the count of `id_parent_2005` units
with a row at the 2005 wave of the unbalanced panel AND equals the count of
distinct raw ids in PODES 2005 (68,635 raw rows contain 69 duplicate ids).
All 62,744 all-7-wave parents are present at the anchor (0 exceptions), all
62,283 balanced villages are genuine raw-2005 ids (0 phantoms), and the
80,933 denominator is indeed inflated by 10.17% single-wave parents. The
report's preference for 68,566 is defensible. The exposure-record rates were
recomputed directly from `mmi_annual_raster_native_b2005.csv` (not from the
stored flags); the stored `L1_has_mmi_record` and `has_geometry` flags agree
100.000% with the independent reconstruction.

### Claim 4 — selective attrition: CONFIRMED, one caveat

Exact replication: crosswalk-present 2005 villages survive 61,751/65,747 =
**93.92%**; absent survive 532/2,819 = **18.87%**.

Confounding check (new): the absent villages are not a random slice —
median population 1,279 vs 2,022, share nagari 8.9% vs 0.4%, concentrated in
North Sumatra (13.2%), Papua (12.6%), West Sumatra (9.0%). But composition
does not explain the gap: reweighting present-village survival to the absent
province mix moves it only from 93.92% to 90.51%, nowhere near 18.87%.
Also relevant: 38.8% of the absent villages appear in only ONE PODES wave
ever (real disappearance/absorption, not crosswalk failure), while 50.1%
appear in all 7 waves — the latter are lost because later-wave crosswalk rows
re-anchor them, i.e. the same mechanism as claim 1. So "the crosswalk is the
reason" is right for roughly half the absent villages; for the other ~40% the
village genuinely leaves PODES and no crosswalk could save it.

### Context for claims 5-6 — ShakeMap coverage premise: CONFIRMED

Recomputed from `usgs_earthquakes_indonesia.csv` + `download_logs/no_shakemap.csv`:
catalogue 59,976 events (they wrote 59,975), 1,680 with a ShakeMap = 2.80%
(they wrote 1,679; both off-by-one, immaterial). M>=5.5 per-year coverage
2000–2012 runs 40–68% (they wrote 41–68%; 2006 rounds to 40%), and is 100%
in every year 2013–2024. Pre-2013 pooled coverage 53.2% exactly as stated.

### Claim 5 — IPE validation (in progress)

Split check (independent reconstruction, seed 42): 1,423 events, 996 train /
427 holdout, zero overlap; rows 1,311,733 / 471,919; holdout village-events
MMI>=6 = 2,533; holdout village-years 351,456 of which 2,521 treated. All
match the report exactly. Near-duplicate events (same rounded lat/lon/mag/year
under two catalogue ids) straddling the split: **0** — no soft leakage.

**The "non-parametric ceiling" is not a ceiling.** Script
`1. dofiles/diagnostics/zz_fable2b_ipe_reverify.py`. A logistic classifier
P(MMI>=VI) in M, M², lnR, M·lnR, depth, depth·lnR, lnR² — trained on the same
996 training events, evaluated on the same held-out village-years — beats the
report's claimed best operating point (64.0% sensitivity @ 37.1% precision):

| cut | flagged | sensitivity | precision |
|---|---|---|---|
| 0.02 | 15,193 | 93.2% | 15.5% |
| 0.05 | 6,075 | 78.7% | 32.6% |
| 0.10 | 4,617 | **68.7%** | **37.5%** |
| 0.20 | 3,463 | 62.9% | 45.8% |
| 0.30 | 2,678 | 54.8% | 51.6% |
| 0.50 | 1,440 | 36.3% | 63.6% |

The binned lookup the report used as its "model-free ceiling" is actually
worse than a smooth parametric probability model (bins waste data in the
sparse near field), so calling 64.0/37.1 "the best any point-source predictor
can do with this information" is wrong as stated. However, the substantive
verdict survives: even the better frontier never reaches an operating point
usable as treatment (at ~63% sensitivity, 54% of flags are still false; at
~52% precision, a third of true treatments are missed). "IPE cannot replace
ShakeMap for D_mmi6" stands; the specific ceiling numbers do not.

**Residual decomposition: CONFIRMED, and strengthened.** My independent fit
reproduces the per-event-offset share at exactly **64.3%**. Because the
original computes each event's offset from the same holdout rows it then
explains, the share could in principle be inflated for thin events; an
unbiased split-half version (offset estimated on one random half of each
event's rows, variance reduction measured on the other half, 236,359 rows)
gives **64.0%** — the claim is not an artifact of in-sample offsets.

Verdict on claim 5: PARTIALLY WRONG in one specific sentence ("the best any
point-source predictor can do with this information" — false, the binned
lookup is dominated by a smooth logistic in M, R, depth), CONFIRMED in its
design (split honest, zero leakage, all headline counts replicate) and in its
operative conclusion (no usable operating point; do not patch `D_mmi6`).

### Claim 6 — the pre-2013 gap bound: PARTIALLY WRONG (upper end understated)

Scripts: `zz_fable2b_ipe_reverify.py` part 4, `zz_fable2b_gap_bybin.py`.

Replication first: global calibration ratios replicate exactly (bins 0.48 =
1,215/2,533; logistic 0.70 = 1,771/2,533 — all three integers identical to
the original despite an independent logistic optimizer). Missing
pre-2013 events above the screen: 10,234, matching. My raw logistic L1
in-sample count is 66 against their 61 (independent optimizer, same features
— agreement to within 8%), bins raw 8.8 vs their 9.

The attack the prompt asked for — is a single global rescale defensible? —
lands. The calibration ratio is strongly heterogeneous across magnitude:

| M bin | holdout actual treated rows | ratio (expected/actual) |
|---|---|---|
| 4.0–5.0 | 1 | 0.20 (unidentified) |
| 5.0–5.5 | 0 | undefined |
| 5.5–6.0 | 195 | 0.64 |
| 6.0–6.5 | 190 | 2.22 (OVER-predicts) |
| 6.5–7.0 | 78 | 2.84 (OVER-predicts) |
| 7.0+ | 2,069 | 0.48 |

The global 0.70 is dominated by M7+ rows, yet the missing events are
overwhelmingly small (M<5.5: 9,647 of 10,234). Where do the expected counts
come from? L1-years in-sample decomposition (sum-of-p): M<5.5 contributes
33.9 of the 66.3 raw total, M7+ contributes 29.3 — and correcting per bin
instead of globally moves the total from 95 to **139** (the 0.48 ratio in the
well-identified M7+ bin inflates its contribution to 61, and the M4–5 bin's
0.20 ratio — resting on a single treated holdout row — inflates its 7.5 to 37).

So: their 18–87 range is not wrong in direction, but the upper end is not
robust to the functional form of the correction. A defensible statement is
**roughly 9 to 139 additional treated village-waves, i.e. 0.5% to 7.6% of the
1,824 treated**, with the honest caveat that the calibration is essentially
unidentified below M5.5 (where most missing events sit) because the holdout
contains at most one treated village-event there. Their own report does flag
the correction as "order-of-magnitude, not precise", which partially
anticipates this, but the "1% to 5%" sentence and the 87 upper bound should
not be quoted as a bound. The qualitative reading — the gap is minor relative
to 1,824, and the bias direction is attenuation toward zero — survives at 139
just as it does at 87.
