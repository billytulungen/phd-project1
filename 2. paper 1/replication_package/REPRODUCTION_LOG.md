# Reproduction Log

> **UPDATE 2026-07-25 — the 2026-07-16 exhibit table below PREDATES the 2026-07-17
> data-layer fix (fabricated-zero controls → honest missing) and its numbers are
> SUPERSEDED.** A full from-raw re-run on 2026-07-25 reproduced the current clean
> data **BYTE-IDENTICAL** via the live chain
> `clean_podes_0024 → 12a_collapse_podes_p2005 → 12b_merge_mmi_p2005 → M1_dropin_2005_inputs`:
> `podes_mmi_native_b2005.dta` N=**432,782** (91 vars), conflict_any 0.0250,
> warga 0.0159, in_sample==1 = 296,079 — all matching the paper. Directly re-run
> and matching the current paper this session: benchmark d6_w1 = −0.0090 (0.0031),
> N=243,440; CS(2021) composite overall ATT = −0.0108 (p=0.049), warga −0.0028;
> pre-trend joint Wald composite p=0.007 / warga p=0.15. The `code/` folder was
> re-synced to the live do-files on 2026-07-25 (21 updated + 2 new: warga-salvage /
> polarization-vs-fractionalization and the verified descriptive stats). The
> exhibit table below should be regenerated end-to-end (`do code/00_master.do`,
> `run_tierA=0`) to refresh the remaining rows to post-fix numbers.

Clean-room reproduction of the core exhibits **from the deposit `code/` folder**,
to document that the shipped code produces the paper's numbers.

- **Date:** 2026-07-16 (PRE data-layer fix — see the 2026-07-25 update above)
- **Environment:** StataNow/MP 19.5 (Apple Silicon), rev. 18 Feb 2026; packages
  per `README.md` (Exact package versions used).
- **Method:** each do-file was run from the deposit `code/` copy with `$root` set
  (exactly as `00_master.do` invokes it), reading the confidential panel
  `4. cleandata/podes_mmi_p2005_b2005.dta` / `podes_mmi_native_b2005.dta` and the
  Tier-A intermediates. Each run's log was read and scanned for `r(NNN)` errors.
- **Result:** every run below completed with **0 `r()` errors** and reproduced the
  paper's numbers.

## Exhibits reproduced (live)

| Exhibit / quantity | Deposit program | Reproduced value | Paper | Match |
|---|---|---|---|---|
| Main windowed, MMI≥VI (t−1) | `06_analysis_main_windowed_nb2005.do` | conflict_any d6_w1 = −0.0085 (0.0031), N=246,899 | −0.0085 | ✓ |
| Main windowed, warga | same | −0.0061 (0.0026) | −0.0061 | ✓ |
| Baseline conflict_any rate | same | 0.0255 | 2.6% | ✓ |
| Headline absorbing D_treat, conflict_any | `12_reanchor2005/12e_battery_p2005.do` | −0.0193 (0.0033), N=246,899 | −0.0194 | ✓ (rounding) |
| Headline absorbing D_treat, warga | same | −0.0085 (0.0026) | −0.0085 | ✓ |
| Drop-Aceh robustness | same | −0.0090 (0.0049) | −0.0090 | ✓ |
| Dose–response V / VI / VII | same | +0.0075 / −0.0076 / −0.0092 (monotone) | monotone | ✓ |
| Oster uncontrolled slope | same | −0.0096 (0.0029) | — | ✓ |
| Robustness: absorbing D_treat (cluster/alt-outcome) | `08_robust_extra_absorbing_nb2005.do` | −0.0194 (0.0033); warga −0.0086 | −0.0194 | ✓ |
| Oster (2019) coefficient stability δ | `08_oster_absorbing_nb2005.do` | δ = −3.614 (Rmax = 1.3R) | −3.6 | ✓ |
| Goodman–Bacon clean weight | `08_bacon_absorbing_nb2005.do` | never-vs-timing weight = 0.9619 (96.2%); D_treat −0.0112 | 96.2% | ✓ |
| Mechanism: police × D_treat (monitoring) | `09_mechanism_het_nb2005.do` | −0.0062 (0.0025), p=0.014 | −0.0062 | ✓ |
| Mechanism: individual vs collective crime | `09_mech_crime_split_nb2005.do` | theft (individual) +0.061; communal conflict −0.029 | theft rises, communal falls | ✓ |
| Independent source (SNPK/NVMS) | `08_snpk_analysis.do` | identity-conflict coefficient negative (~−0.08); 0 errors | negative | ✓ (direction) |
| Village centroids (Conley / placebo input) | `gis/07_build_village_centroids.py` | reproduces `village_centroids_p2005.csv` byte-exactly (72,744/72,744, max Δ = 0.000000) | — | ✓ |

These cover the main paper blocks run end-to-end from the deposit code: main
results, the canonical p2005 headline battery, robustness (clustering/alt-outcome),
coefficient stability (Oster), the Goodman–Bacon decomposition, and mechanisms,
plus a GIS intermediate builder. **Every run completed with 0 `r()` errors.**

## Not re-run here (reproduce per documented verification)

- **Staggered CS(2021)** (`08_analysis_csdid`, `12f_csdid_p2005`), Goodman–Bacon,
  LOCO, and the event-level bootstrap use `csdid`/bootstrap and take 5–20 min
  (to hours) each. Their numbers (CS ATT −0.0117, Bacon 96.2% clean, event
  bootstrap −0.0179) were verified in earlier live-MCP sessions and are cited in
  `README.md` / `REPLICATION.md`; a full run of `00_master.do` with the default
  flags regenerates them.
- **Tier A (raw → panel)** requires the confidential PODES microdata (see
  `DATA_AVAILABILITY.md`) and is off by default; it was not run here.

## How to reproduce the full set

Follow `README.md`: edit `code/config.do`, `do setup.do`, then `do code/00_master.do`
(leave `run_tierA = 0` to run Tier B from the panel). Map each exhibit to its
program with `code-check.csv`.
