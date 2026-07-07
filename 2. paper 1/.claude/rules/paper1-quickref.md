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

- **Title:** "Motive Without Mobilization: Earthquakes, Economic Stress, and Communal Conflict in Indonesia" (retitled 2026-07-07; formerly "Crack Beneath and Between")
- **Design:** TWFE LPM + CS(2021) staggered DiD
- **Unit:** Village (desa) × PODES wave
- **Estimand:** ITT effect of strong ground shaking (MMI ≥ VI) on conflict probability

---

## Key Identifiers

| Variable | Type | In analysis file? | Value / Note |
|----------|------|------------------|-------------|
| `village_code` | long | ✓ | Numeric BPS village code — panel ID |
| `year_podes` | int | ✓ | Actual field year: **2002** 2005 2008 2011 2014 2018 2021 2024 |
| `id_parent_2003` | str10 | ✓ | 2003 BPS boundary crosswalk key |
| `in_sample` | byte | ✓ (podes_mmi_b2003 only) | 1 = KRB Medium/High seismic hazard zone |
| `n_raw_villages` | int | ✓ | Raw PODES villages collapsed into this parent-wave cell |
| `had_pemekaran` | byte | ✓ | 1 = ≥2 raw villages collapsed (pemekaran occurred) |
| `match_method` | str20 | ✓ | Crosswalk method: `chain_bps`, `self_2003`, `direct_stable`, `exact_match`, `manual_corrections` |
| `field_year` | int | **NOT in podes_mmi_b2003.dta** | = year_podes (alias, available in podes_panel_harmonized.dta only) |

---

## Confirmed Dataset Sizes (verified via Stata MCP, 2026-06-22)

Active baselines: **b2003** (canonical) and **nb2005** (primary analysis). b2008/b2011 dropped.

| File | All obs | in\_sample==1 | Notes |
|------|---------|--------------|-------|
| `podes_mmi_b2003.dta` | **489,824** | **298,704** | 61,228 villages × 8 waves (balanced) |
| `podes_panel_harmonized.dta` | **489,824** | — | PODES-only panel (no MMI/KRB merge, no `in_sample`) |
| `podes_panel_unbalanced.dta` | **547,370** | — | before balance enforcement |
| `podes_mmi_native_b2005.dta` | TBC | TBC | nb2005 — re-run 00_master_nb2005.do |

---

## PODES Wave Calendar (CRITICAL)

| Wave Label | Field Month | `field_year` | MMI window |
|------------|------------|-------------|-----------|
| PODES 2003 (BPS label) | August | **2002** → `year_podes=2002` | Aug 2001 – Aug 2002 |
| PODES 2005 | May | 2005 | May 2004 – May 2005 |
| PODES 2008 | May | 2008 | May 2007 – May 2008 |
| PODES 2011 | May | 2011 | May 2010 – May 2011 |
| PODES 2014 | May | 2014 | May 2013 – May 2014 |
| PODES 2018 | May | 2018 | May 2017 – May 2018 |
| PODES 2021 | May | 2021 | May 2020 – May 2021 |
| PODES 2024 | May | 2024 | May 2023 – May 2024 |

Treatment (MMI) is always assigned to the 12-month window before enumeration.
MMI window dates are encoded in `clean_podes_0024.do` via `conflict_start`/`conflict_end` variables
and matched against USGS ShakeMap event dates.

---

## PODES Conflict Variable Crosswalk (CRITICAL — comparability issue)

`conflict_intergroup` definition **changes at 2008** — acknowledge in paper and robustness.

| Wave | `year_podes` | Gate var | Source var(s) | Construction |
|------|-------------|----------|---------------|--------------|
| 2003 | 2002 | `v1703` | `v1703` | `= 1` if v1703==1 (mass brawl question, direct) |
| 2005 | 2005 | `r1202a` | `r1202a` | `= 1` if r1202a==1 (mass brawl question, direct) |
| 2008 | 2008 | `r1201a` | `r1201ba_`, `r1201bb_`, `r1201bf_` | `max(warga, desa, suku)` — count-based subtypes |
| 2011 (desa) | 2011 | `r1301a` | `r1301a` series | `max(warga, desa, suku)` |
| 2011 (nagari) | 2011 | PLACEHOLDER | `r1101` series | **`= .`** — layout audit PENDING for West Sumatra nagari |
| 2014–2024 | 2014–2024 | `r1301a` | `r1301a` series | `max(warga, desa, suku)` |

**Comparability warning:** 2003/2005 capture mass brawl only (narrower). 2008+ capture
any of warga+desa+suku (broader composite). This may affect conflict rates across waves.
Paper must acknowledge the definition change. Robustness: restrict to `conflict_warga` subtype
(warga-only indicator, available in all waves, missing=1 only) for a comparability check.

**`conflict_warga` rates (verified MCP 2026-06-26):** 2002=3.75%, 2005=1.71%, 2008-2024=1.1–2.0%.
The 2002–2005 drop likely reflects post-Reformasi conflict decline AND the gate-variable change.
Paper should present `conflict_warga` trends with caution — do not attribute entirely to one factor.

**PODES 2011 nagari:** West Sumatra nagari use questionnaire r1101 (different from desa r1301).
Layout audit pending → `conflict_intergroup = .` for nagari obs. After crosswalk collapse
to `id_parent_2003`, this results in **1 missing** in the final balanced panel (verified MCP 2026-06-22).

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

**Structural missing values in controls (verified MCP 2026-06-26, in_sample==1 = 298,704):**

| Variable | Missing | Reason |
|----------|---------|--------|
| All controls except L_mblphn | 37,338 (12.5%) | Wave 2002 has no lag (first wave) |
| `L_rd_asph` | 38,868 | Wave 2002 + some additional |
| `L_mblphn` | **74,676 (25%)** | **Waves 2002 + 2005** — mobile phone not in PODES 2003/2005 questionnaire |
| `L_dist_district_cap` | 40,276 | Wave 2002 + some additional |

⚠️ **`L_mblphn` drops 2 waves (2002+2005) = 25% of in_sample if included in regression.**
Recommendation: exclude `L_mblphn` from baseline `$controls` or include only as robustness column.
Decision pending — document in footnote when finalized.

---

## Outcome Variables

| Variable | Definition | Missing | Source |
|----------|-----------|---------|--------|
| `conflict_intergroup` | Binary: any intergroup/mass brawl conflict (see crosswalk below) | 1 (nagari 2011) | PODES (primary) |
| `conflict_warga` | Binary: civilian-vs-civilian conflict | 1 | PODES |
| `conflict_desa` | Binary: inter-village conflict | **122,456** (waves 2002+2005 — not in questionnaire) | PODES |
| `conflict_suku` | Binary: ethnic/tribal conflict | 1 | PODES |
| `conflict_any` | Binary: any communal conflict composite | 1 | PODES |
| ACLED indicator | Binary: any communal event in village-year | — | ACLED (robustness only, 2018–2024) |

`in_sample` distribution (verified MCP 2026-06-26): 1=298,704 / 0=139,400 / .=51,720 (no KRB record)

---

## Pipeline Step Reference

Run `00_master_b2003.do` (canonical) or `00_master_nb2005.do` (primary analysis).
Each step has paired `_b2003.do` / `_nb2005.do` variants unless noted.

| Step | Do-file | Output | b2003 | nb2005 |
|------|---------|--------|-------|--------|
| [0] Raw PODES | — | `00. rawdata/` | Done | Done |
| [1] Build crosswalk | `02_build_crosswalk_b2003.do` | `chain_crosswalk_to_2003.csv` | Done | Done |
| [2] Clean PODES | `clean_raw/clean_podes_0024.do` → `03_clean_podes_b2003.do` | `podes_panel_harmonized.dta` | Done | Done |
| [3] Build peta | `04_build_peta_b2003.do` | `map_baseline_*.gpkg` (in temp) | Done | Done |
| [4] GIS: MMI join | `gis/04a_mmi_spatial_join.py` + `05_mmi_join_b2003.do` | `mmi_annual_raster_only.csv` | Done | Done |
| [4b] GIS: PGA join | `gis/04a_pga_spatial_join.py` + `05b_pga_join_b2003.do` | `pga_annual_raster_only.csv` | Done | — |
| [5] GIS: KRB join | `gis/04b_krb_spatial_join.py` + `06_krb_join_b2003.do` | `krb_flag_b2003.csv` | Done | Done |
| [6] Merge panel | `07_merge_b2003.do` | `podes_mmi_b2003.dta` | Done | Done |
| [7] Mechanisms | `09_generate_mechanism_variables.do` (shared) | `mechanism_podes_b2003.dta` | In progress | In progress |
| [8] Main analysis | `08_analysis_main_b2003.do` | `tab_main_b2003.tex` | Done | Done |
| [9] Staggered DiD | `08_analysis_staggered_b2003.do` | `tab_dcdh_b2003.tex` | Done | Done |
| [10] Robustness | `08_robustness_placebo_b2003.do` | `tab_robust_*_b2003.tex` | Done | Done |
| [11] HonestDiD | `08_robustness_honestdid_b2003.do` | `fig_honestdid_*_b2003.pdf` | Done | Done |
| [12] ACLED | `08_robustness_acled_b2003.do` | `tab_robust_acled_b2003.tex` | Done | Done |
| [13] Figures | `10_figures_b2003.do` | `fig_eventstudy_b2003.pdf` | Done | Done |
| [13b] Figures (year) | `10b_figures_year_b2003.do` | `fig_eventstudy_year_b2003.pdf` | Done | — |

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

All outputs use `_b2003` or `_nb2005` suffix. No suffix = old/deprecated.

| Output | File pattern | Location |
|--------|-------------|---------|
| Main regression table | `tab_main_b2003.tex` | `5. output/tables/` |
| Staggered DiD (dCdH) | `tab_dcdh_b2003.tex` | `5. output/tables/` |
| CS(2021) aggregates | `tab_csdid_agg_b2003.csv` | `5. output/tables/` |
| Robustness tables | `tab_robust_[name]_b2003.tex` | `5. output/tables/` |
| ACLED robustness | `tab_robust_acled_b2003.tex` | `5. output/tables/` |
| HonestDiD figures | `fig_honestdid_[rm\|sd]_[cs\|dcdh]_b2003.pdf` | `5. output/figures/` |
| Event study figure | `fig_eventstudy_b2003.pdf` | `5. output/figures/` |
| Event study (year) | `fig_eventstudy_year_b2003.pdf` | `5. output/figures/` |
| Paper figures | `6. paper/figures/` | Copy of above after verification |
