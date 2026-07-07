# Session Log: JDE-Readiness Push — 20-Stage A/B-List + External Review Must-Haves
Date: 2026-07-07
Plan: quality_reports/plans/2026-07-07_jde-readiness-alist.md

## Goal
Execute all outstanding pre-submission items for Paper 1: the 2026-07-07 20-stage
evaluation A-list (5) + B-list (4) + C10, plus the user-supplied external JDE
review must-haves (all except Susenas, which is pending at BPS).

## Approach
Contractor mode ("jalankan, maksimalkan"): empirics first (Stata MCP verified),
then paper text, then compile + report. Every number from actual tool output.

## Work Items
A1 treated-cohort baseline mean; A2 reporting-artifact placebo (kades age/sex,
6 waves, 2011 excluded — coding unverifiable); A3 clogit/xtlogit; A4 theft wave
gap disclosure; A5 novelty audit; B6 G6 Lombok; B7 mean-reversion; B8 nb2005
boundary sentence; B9 Conley in table notes; C10 external validity.
R1 motive-vs-mobilization reframe + G·C·M·(1−S) framework + new title;
R2 alt-MMI constructions; R3 maps/timeline; R4 boundary appendix + exact-match
+ drop-pemekaran re-runs; R5 low-intensity consistency + RI/boottest softening;
R6 ACLED trim + event appendix; R7 covariate pre-trends; R8 de-defensiveness.

## Decisions Log
- [start] Placebo outcome choice: village-head age + female (same reporter, same
  form, no earthquake channel). Aggregation to id_parent_2003 by MEAN
  (split-robust; max/sum would load on pemekaran). 2011 excluded: desa-file
  apparatus block (r1401ak2-k4) fails value-distribution sanity check.
- [start] Susenas excluded per user (BPS request pending).
- [start] Title decision: adopt review's "Motive Without Mobilization:
  Earthquakes, Economic Stress, and Communal Conflict in Indonesia" (theft
  +6.1pp already documents the motive side without Susenas). Reversible.

- [23:00] A1 verified: treated pre-mean 4.76% (g−1 4.41%), counterfactual 4.83% → ATT = ~60% reduction; 10yr risk 39%→18%. Fixed abstract/intro/results/conclusion/descriptives.
- [23:00] A2 verified: csdid placebo nulls (kades_female −0.0001 p=.98; kades_age −0.22 p=.22, PT clean); TWFE placebos move (trending outcomes → staggered bias demo). Para + appendix table added.
- [23:00] A3 verified: clogit OR 0.50 any (z −6.7), 0.43 w/ctrl; warga 0.56/0.47; xtpoisson IRR 0.53. New subsection.
- [23:05] R7 verified MIXED: ln_pop/ln_hh Pre +0.04***, puskesmas −0.067***, rd_asph +0.017**; internet/schools/police clean. Post rd_asph −0.061*** (contact-disruption evidence). Honest subsection + appendix table.
- [23:20] KEY CORRECTION: 20-stage eval premise wrong — G6 = Aceh Pidie Jaya Dec-2016 cohort (633/736 in Aceh), NOT Lombok (Lombok/Palu = G7, −5.1***). G6 explanation = floor effect (g−1 rate 0.16%) + post-Helsinki Aceh reporting floor. Verified from mmi_event_raw.
- [23:30] ACLED 24 events re-extracted+coded: V=11, E=3, IG=8 (4 Lombok–Mataram), O=2 → "two-thirds not inter-group" holds; "almost entirely Lombok" softened to "half". Appendix event table added.
- [23:35] R4 verified: never-split TWFE −0.0172***/csdid −0.0163*** but subsample Pre_avg +0.011 (p=.001, selection of growing villages, conservative direction — disclosed); no-fallback identical −0.0203. Boundary appendix written.
- [23:40] A5 novelty audit (web): no prior village-level causal earthquake→communal-conflict estimate for Indonesia found (nearest: De Juan Nepal aid-conflict; Barron PODES correlational; Aceh-2016 welfare DiD). Claim kept with "To our knowledge".
- [23:45] R3 maps+timeline generated, visually inspected, Okabe-Ito validated; modal cohort events verified: Yogya06/Padang09/Singkil11/PidieJaya16/Lombok18/Cianjur22.
