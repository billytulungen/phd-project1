# Plan: fix the catalogue and shaking model, rebuild G, N, L, audit the design (23 Nov 2026)

Status: DRAFT, awaiting Billy's go-ahead. No conflict data are used in steps 1–3.

## Goal
Measure exposure correctly before any further estimation. The candidate measure is chosen by a measurement-quality rule fixed BEFORE regressions; then the design is audited, and only then is the model re-estimated.

## Step 1. Catalogue and shaking model (no conflict data). D104, logged before code.
1a. Download ComCat M ≥ 4.5 again with the box widened by 5° on each side (lat −17..12, lon 89..147). Keep the original files, store hashes, and list the new events that give MMI ≥ V on sample units (Allen and ShakeMap).
1b. Independent validation set: observed intensities (instrumental station and DYFI points in ShakeMap stationlist files where available; `n_point` is non-missing for 790 maps). These are observations, not model output. Only 4 of the 73 ShakeMaps for M ≥ 7 since 2000 have status RELEASED, so ShakeMap grids are not ground truth.
1c. Candidates:
- (A) Allen Rhyp as now;
- (B) Allen with M capped at 7.9 and R ≤ 300 km;
- (C) hybrid: ShakeMap grid where a map exists, Allen otherwise;
- (D) Allen expected exceedance with sigma.
Optional (E): an IPE for subduction or large events, only if one is found and verified in the literature.
1d. Selection rule, fixed before computing it:
- Primary criterion: lowest mean absolute error against the observed points.
- Tie-breaker 1: stock-level correlation with the observed-point-based stock on the subset with points.
- Tie-breaker 2: uniform measurement rule across quake sizes. This penalises (C) unless it is clearly better.
- Results are reported by magnitude class (5–5.9, 6–6.9, 7–7.9, ≥8), by regime, and by distance band.

## Step 2. Rebuild G, N, L on the chosen measure (no conflict data). Same D-row or D105.
- Rerun the chain p14 (sequences, zones), kernel, then the Allen/hybrid index.
- Checks:
  - G = N + L to 1e-12;
  - distribution of dose;
  - share of the index from each sequence;
  - share of identifying variation after FE from pre-2011 sequences;
  - effective number of sequences.
- Add a repeated-exposure FREQUENCY measure alongside dose: the decayed count of DISTINCT Gardner–Knopoff sequences with MMI ≥ V. Aftershocks then do not count as separate experiences.

## Step 3. Design audit (no outcome beyond pre-period data). D106.
- Recentring under S3, S1, S2 and S4.
- Size check of RI for G and for (N, L), not only for (F, S, H); size under S4.
- Exchangeability diagnostics per zone: dispersion, inter-sequence times, Luen–Stark style tests.
- Balance test (Borusyak–Hull): regress pre-determined village characteristics on recentred G, N and L. If Billy allows, these include PODES 2005/2008 conflict and pre-2011 covariates.
- Leave-one-sequence-out for G and (N, L).

## Step 4. Re-estimation (conflict data), then freeze PAP v6. D107.
- Main model: G.
- Supporting: (N, L) with the formal test of equality per raw unit. The test uses joint RI with a restricted plug-in (common beta imposed), reported with its confidence set. Wording if imprecise: "the data cannot distinguish", never "equal".
- Exploratory: N × L interaction, centred.
- Placebo equivalence gate for G, (N, L) and the interaction; full sensitivity list.
- Report confidence sets whatever the result.

## Files touched
- New scripts p73+ (no edits to frozen p40–p47, p62, p71 or PAP v2–v5).
- New 00. input catalogue folder (versioned, hashes).
- 4. cleandata index files with new names.
- log_deviasi_v3.md rows D104–D107.
- Session log.

## Risks
- The ShakeMap stationlist files may sit on the BILLY drive or in Drive.
- DYFI coverage in Indonesia may be thin.
- Rebuilding mu (2,000) and RI (5,000) takes hours: run in the background.
- A hybrid measure correlated with magnitude needs the by-class validation above.
