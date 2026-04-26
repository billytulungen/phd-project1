---
paths:
  - "**/*.do"
  - "**/*.py"
  - "**/*.tex"
  - "**/*.dta"
---

# Paper 1: Quick Reference

Fast lookup for Paper 1-specific facts. For full conventions, see project-level rules.
**All numbers confirmed from actual Stata MCP runs unless marked TBC.**

---

## Paper Identity

- **Title:** "Crack Beneath and Between: Earthquakes and Communal Conflict in Indonesia's Seismic Zone"
- **Design:** TWFE LPM + CS(2021) staggered DiD
- **Unit:** Village (desa) × PODES wave
- **Estimand:** ITT effect of strong ground shaking (MMI ≥ VI) on conflict probability

---

## Key Identifiers

| Variable | Type | Value / Note |
|----------|------|-------------|
| `village_code` | long | Numeric BPS village code — panel ID |
| `year_podes` | int | Actual field year: **2002** 2005 2008 2011 2014 2018 2021 2024 |
| `field_year` | int | = year_podes (all waves; PODES 2003 BPS label → year_podes=2002) |
| `id_parent_2003` | str10 | 2003 BPS boundary crosswalk key |
| `in_sample` | byte | 1 = KRB Medium/High seismic hazard zone |
| `n_raw_villages` | int | Raw PODES villages collapsed into this parent-wave cell (pemekaran count) |
| `had_pemekaran` | byte | 1 = ≥2 raw villages collapsed (pemekaran occurred in that parent-wave) |
| `match_method` | str20 | Crosswalk method: `chain_bps`, `chain_bps_2013_2018`, `self_2003`, `direct_stable`, `exact_match`, `manual_corrections` |

---

## Confirmed Dataset Sizes (verified via Stata MCP, 2026-04-25)

**NOTE:** Obs counts confirmed pre-pipeline-update. Variables count will increase by 3 (n_raw_villages, had_pemekaran, match_method) after next full pipeline re-run.

| File | All obs | in\_sample==1 | Variables |
|------|---------|--------------|-----------|
| `podes_mmi_b2003.dta` | **443,744** | **301,280** | 62 (TBC after re-run) |
| `podes_mmi_b2005.dta` | **445,795** | **305,480** | 62 (TBC after re-run) |
| `podes_mmi_b2008.dta` | **403,620** | **274,386** | 62 (TBC after re-run) |
| `podes_mmi_b2011.dta` | **340,330** | **231,055** | 62 (TBC after re-run) |

---

## PODES Wave Calendar (CRITICAL)

| Wave Label | Field Month | `field_year` | MMI window |
|------------|------------|-------------|-----------|
| PODES 2003 (BPS label) | August | **2002** → `year_podes=2002` | Aug 2001 – Aug 2002 |
| PODES 2005 | Apr–May | 2005 | May 2004 – May 2005 |
| PODES 2008 | May | 2008 | May 2007 – May 2008 |
| PODES 2011 | May | 2011 | May 2010 – May 2011 |
| PODES 2014 | May | 2014 | May 2013 – May 2014 |
| PODES 2018 | May | 2018 | May 2017 – May 2018 |
| PODES 2021 | May | 2021 | May 2020 – May 2021 |
| PODES 2024 | May | 2024 | May 2023 – May 2024 |

Treatment (MMI) is always assigned to the 12-month window before enumeration.

---

## Canonical Regression Spec

```stata
* Main: continuous treatment
reghdfe conflict_intergroup L_mmi_mean $controls, ///
    absorb(village_code year_podes) vce(cluster village_code)

* Main: dummy treatment (≥ VI)
reghdfe conflict_intergroup L_D_mmi6 $controls, ///
    absorb(village_code year_podes) vce(cluster village_code)

* Staggered DiD (always alongside TWFE)
csdid conflict_intergroup $controls, ///
    ivar(village_code) time(year_podes) gvar(g_year) ///
    method(dripw) reps(500) rseed(42)
```

**Always report continuous and dummy side by side.**
**Always report TWFE and CS(2021) side by side.**

---

## Treatment Variable Rules

- Base variable: `mmi_mean` (mean MMI across pixels per earthquake event, then max across events per year — aggregated in Python)
- **Never use `mmi_mean` directly in regression** — always lagged
- **Primary treatment (use in main tables):**
  - `L_mmi_mean` = alias for `L1_mmi_mean` (1 calendar-year lag = short-term)
  - `L_D_mmi6` = alias for `L1_D_mmi6` (primary dummy: =1 if `L_mmi_mean` ≥ 6)
- **Distributed-lag robustness (use L1/L2/L3 directly):**
  - `L1_mmi_mean`, `L2_mmi_mean`, `L3_mmi_mean` (1-, 2-, 3-year calendar lags)
  - `L1_D_mmi6`, `L2_D_mmi6`, `L3_D_mmi6` (corresponding dummies)
- Lags constructed via **merge against annual MMI frame** (never `L.varname` — PODES waves are unequally spaced AND the calendar-year lag is correct here)
- `L3_mmi_mean` is missing for PODES 2003 wave (lookup year 1999, before coverage window)

---

## Key Controls ($controls global)

All lagged one PODES wave:
`L_pop` `L_n_hh` `L_any_hh_elec` `L_rd_asph` `L_internet` `L_police`
`L_n_puskesmas` `L_n_schl_prm` `L_mblphn` `L_dist_district_cap`

---

## Outcome Variables

| Variable | Definition | Source |
|----------|-----------|--------|
| `conflict_intergroup` | Binary: any mass brawl / intergroup conflict in past 12 months | PODES (primary) |
| `conflict_any` | Binary: any communal conflict, composite | PODES |
| ACLED indicator | Binary: any communal event in village-year | ACLED (robustness only, 2018–2024) |

---

## Pipeline Step Reference

| Step | Do-file | Output | Status |
|------|---------|--------|--------|
| [0] Raw PODES | — | `00. rawdata/` | Done |
| [1] Clean PODES | `clean_raw/clean_podes_0024.do` | `podes_panel_harmonized.dta` | In progress |
| [2] Clean ACLED | `03_clean_acled.do` | `acled_clean.dta` | — |
| [3] Harmonize panel | `02_harmonize_podes.do` | `podes_harmonized.dta` | — |
| [4] GIS: MMI overlay | `gis/04a_mmi_overlay.do` | `mmi_panel.dta` | Done |
| [5] GIS: KRB overlay | `gis/04b_krb_overlay.do` | `krb_desa.dta` | Done |
| [6] Merge panel | `gis/04_mmi_merge.do` | `podes_mmi_b2003.dta` | Done |
| [7] Susenas merge | `05_susenas_merge.do` | `analysis_panel.dta` | — |
| [8] Main analysis | `06_analysis_main.do` | `tab_main.tex` | — |
| [9] Staggered DiD | `07_analysis_staggered.do` | `tab_staggered.tex` | — |
| [10] Robustness: placebo | `08_robustness_placebo.do` | `tab_placebo.tex` | — |
| [11] Robustness: HonestDiD | `08_robustness_honestdid.do` | `tab_honestdid.tex` | — |
| [12] Robustness: ACLED | `08_robustness_acled.do` | `tab_acled.tex` | — |
| [13] Figures | `10_figures_eventstudy.do` | `fig_eventstudy.pdf` | — |

---

## Identification Assumptions (always verify, never assume)

1. **Parallel trends:** Event study pre-period estimates must cluster near zero — verify from log
2. **Exogeneity of MMI:** Tectonic parameters quasi-random; check: no correlation with pre-treatment conflict trends
3. **No anticipation:** Villages do not adjust behavior before earthquake — standard DiD assumption
4. **SUTVA:** Validate with volcanic hazard placebo; spatial spillovers discussed in robustness

---

## Key References (cite correctly)

| Concept | Citation |
|---------|---------|
| Clustering standard | Abadie et al. (2023) |
| Staggered DiD | Callaway & Sant'Anna (2021) |
| Coefficient stability | Oster (2019) |
| Kinky Least Squares | Kripfganz & Kiviet (2021) |
| Spatial HAC SEs | Conley (1999) |
| MMI-PGA conversion | Wald et al. (1999) |
| Opportunity cost channel | Dube & Vargas (2013), Becker (1968) |
| DiD review | Roth et al. (2023) |

---

## Output Naming Convention

| Output | File | Location |
|--------|------|---------|
| Main regression table | `tab_main.tex` | `5. output/tables/` |
| Staggered DiD table | `tab_staggered.tex` | `5. output/tables/` |
| Robustness tables | `tab_robust_[name].tex` | `5. output/tables/` |
| Event study figure | `fig_eventstudy.pdf` | `5. output/figures/` |
| Map figure | `fig_map_mmi.pdf` | `5. output/figures/` |
