********************************************************************************
* 07b_analysis_staggered_dcdh-csdd-bjs.do
* Staggered DiD — TWFE + de Chaisemartin & D'Haultfoeuille (2024) dCdH estimator
*
* Treatment definition (Definition 1 — non-absorbing interval exposure):
*   D_interval_{i,t} = 1 if village i experienced MMI ≥ VI in the inter-PODES
*                        interval [enum_date(t-1)+1mo, enum_date(t)−1yr−1mo]
*                      0 otherwise (including wave 1, no prior interval exists)
*
* Source for D_interval: mmi_event_raw.csv (event-level, raster-only) → monthly
* Bulan enumerasi: PODES 2002=Agustus, PODES 2005=Mei, PODES 2008–2024=Mei
* Boundary months EXCLUDED to avoid straddle:
*   Wave 2008: Jun2005–Apr2007 (23 mo) | Wave 2011: Jun2008–Apr2010 (23 mo)
*   Wave 2014: Jun2011–Apr2013 (23 mo) | Wave 2018: Jun2014–Apr2017 (35 mo)
*   Wave 2021: Jun2018–Apr2020 (23 mo) | Wave 2024: Jun2021–Apr2023 (23 mo)
*   Wave 2005 (b2003 only): Sep2002–Apr2004 (20 mo)
*
* Time variable:
*   wave_num = ordinal wave counter (1…N per baseline) — required by did_multiplegt_dyn
*
* Estimators:
*   [1] TWFE  — reghdfe, D_interval, absorb(village_code year_podes), cluster(village_code)
*   [2] dCdH  — did_multiplegt_dyn, wave_num, cluster(village_code), no bootstrap needed
*
* Annual MMI lags (L_mmi_mean, L_D_mmi6) remain in dataset — do not drop
*
* Sample : in_sample == 1 (KRB Medium/High seismic hazard zone, PVMBG 2010)
* Outcome: conflict_any (union of all PODES intergroup conflict measures)
*
* Baselines:
*   nb2005  podes_mmi_native_b2005.dta  ← PRIMARY (7 waves: 2005–2024)
*   nb2008  podes_mmi_native_b2008.dta  (6 waves: 2008–2024)
*   nb2011  podes_mmi_native_b2011.dta  (5 waves: 2011–2024)
*   b2003   podes_mmi_b2003.dta         (8 waves: 2002–2024)
*
* Output:
*   5. output/tables/tab_dcdh_{tag}.tex
*   5. output/tables/tab_dcdh_summary.tex
*   5. output/figures/fig_eventstudy_dcdh_{tag}.pdf
*   2. log/07b_analysis_staggered_dcdh-csdd-bjs.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/07b_analysis_staggered_dcdh-csdd-bjs.log", replace text

di as text _dup(60) "="
di as text "07b_analysis_staggered_dcdh-csdd-bjs.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

capture mkdir "5. output/tables"
capture mkdir "5. output/figures"

* ── Package check: did_multiplegt_dyn ────────────────────────────────────────
capture which did_multiplegt_dyn
if _rc != 0 {
    di as text "  did_multiplegt_dyn not found — installing from SSC..."
    ssc install did_multiplegt_dyn, replace
}
which did_multiplegt_dyn


* ==============================================================================
* PART 0: Construct D_interval — monthly MMI aggregation
*
* Source: 4. cleandata/mmi_event_raw.csv (219 MB, event-level, all sources)
*         produced by 04a_mmi_spatial_join.py (step [5] in 00_master.do)
*
* Strategy:
*   1. Load event-level data, filter to raster-only (consistent with annual spec)
*   2. Keep: id_parent_2003, mmi_mean_event, mmi_source, event_date
*   3. Parse month-year (ym) from event_date (YYYY-MM-DD)
*   4. Gen D_mmi6_evt = (mmi_mean_event >= 6)
*   5. Collapse to village × ym: max D_mmi6 per month
*   6. Map ym ranges → PODES wave year_podes (excluding boundary months)
*   7. Collapse to village × year_podes: max D_interval across months in interval
*
* Boundary month convention: EXCLUDE bulan enum(t-1) and bulan endpoint
*   → Start = month AFTER enum_month(t-1)  (Juni for Mei-enum waves)
*   → End   = month BEFORE endpoint month  (April for endpoint Mei)
*   Rationale: boundary months straddle the enumeration date; annual raster cannot
*   distinguish exposure before vs. after the enumeration within the month.
* ==============================================================================

di as text _newline "--- Part 0: D_interval (monthly aggregation from mmi_event_raw.csv) ---"

capture confirm file "4. cleandata/mmi_event_raw.csv"
if _rc != 0 {
    di as error "ERROR: 4. cleandata/mmi_event_raw.csv not found."
    di as error "  Run 04a_mmi_spatial_join.py (step [5] in 00_master.do) first."
    exit 1
}

* Load event-level CSV
* stringcols: id_parent_2003(1), mmi_source(4), event_id(6), event_time(7), event_date(8)
*             window_start(13), window_end(14) — alphanumeric or date strings
import delimited "4. cleandata/mmi_event_raw.csv", ///
    clear varnames(1) stringcols(1 4 6 7 8 13 14)

quietly count
di as text "  Rows loaded: " r(N)

keep if mmi_source == "raster"
keep id_parent_2003 mmi_mean_event event_date
quietly count
di as text "  Rows (raster-only): " r(N)

destring mmi_mean_event, replace force

* Parse month-year from event_date (format: YYYY-MM-DD)
gen str4 _yr   = substr(event_date, 1, 4)
gen str2 _mo   = substr(event_date, 6, 2)
gen int  _year  = real(_yr)
gen int  _month = real(_mo)
drop if missing(_year) | missing(_month)
gen int ym = ym(_year, _month)
format ym %tm
label var ym "Event month-year (Stata monthly format)"
drop _yr _mo _year _month event_date

* D_mmi6 indicator per event
gen byte D_mmi6_evt = (mmi_mean_event >= 6) if !missing(mmi_mean_event)
drop mmi_mean_event

* Aggregate to village × month: D_mmi6 = 1 if any event in that month was MMI≥VI
collapse (max) D_mmi6_monthly = D_mmi6_evt, by(id_parent_2003 ym)
quietly count
di as text "  Village-month cells: " r(N)

* Map month ranges → PODES wave (year_podes)
* All baselines: waves 2008–2024 (same boundaries regardless of baseline)
gen int wave_t = .
label var wave_t "Target PODES wave (year_podes)"

replace wave_t = 2008 if ym >= ym(2005,6) & ym <= ym(2007,4)
replace wave_t = 2011 if ym >= ym(2008,6) & ym <= ym(2010,4)
replace wave_t = 2014 if ym >= ym(2011,6) & ym <= ym(2013,4)
replace wave_t = 2018 if ym >= ym(2014,6) & ym <= ym(2017,4)
replace wave_t = 2021 if ym >= ym(2018,6) & ym <= ym(2020,4)
replace wave_t = 2024 if ym >= ym(2021,6) & ym <= ym(2023,4)
* b2003 baseline only: wave 2005 uses interval after Aug2002 enumeration
replace wave_t = 2005 if ym >= ym(2002,9) & ym <= ym(2004,4)

keep if !missing(wave_t)

* D_interval = 1 if any month in interval had D_mmi6=1
collapse (max) D_interval = D_mmi6_monthly, by(id_parent_2003 wave_t)
rename wave_t year_podes

quietly count
di as text "  Village-wave cells in D_interval tempfile: " r(N)
di as text "  D_interval distribution:"
tab D_interval year_podes, missing

tempfile _D_interval_file
save `_D_interval_file'
di as text "  D_interval tempfile ready."


* ==============================================================================
* BASELINE DEFINITIONS
* ==============================================================================

local b_tags "nb2005 nb2008 nb2011 b2003"
if "$B_TAGS_ACTIVE" != "" local b_tags "$B_TAGS_ACTIVE"

local file_nb2005 "4. cleandata/podes_mmi_native_b2005.dta"
local file_nb2008 "4. cleandata/podes_mmi_native_b2008.dta"
local file_nb2011 "4. cleandata/podes_mmi_native_b2011.dta"
local file_b2003  "4. cleandata/podes_mmi_b2003.dta"

local label_nb2005 "Native 2005 (PRIMARY)"
local label_nb2008 "Native 2008"
local label_nb2011 "Native 2011"
local label_b2003  "id\_parent\_2003 (8 waves)"

* Wave sequences per baseline (space-separated, used for wave_num generation)
local waves_nb2005 "2005 2008 2011 2014 2018 2021 2024"        // N=7
local waves_nb2008 "2008 2011 2014 2018 2021 2024"             // N=6
local waves_nb2011 "2011 2014 2018 2021 2024"                  // N=5
local waves_b2003  "2002 2005 2008 2011 2014 2018 2021 2024"   // N=8

* dCdH parameters: effects ≤ N_waves − 2; placebo ≤ N_waves − effects − 1
local eff_nb2005  = 3
local plac_nb2005 = 2
local eff_nb2008  = 3
local plac_nb2008 = 2
local eff_nb2011  = 2
local plac_nb2011 = 1
local eff_b2003   = 3
local plac_b2003  = 2

* Controls — lagged one PODES wave via frames (L_mblphn absent in b2003/PODES2002)
local ctrl_nb2005 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2008 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2011 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_b2003  "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_police L_n_puskesmas"

* Storage for summary table
foreach tag of local b_tags {
    local b_twfe_`tag'  = .
    local se_twfe_`tag' = .
    local N_twfe_`tag'  = .
    local b_dcdh_`tag'  = .
    local se_dcdh_`tag' = .
    local N_dcdh_`tag'  = .
	local b_cs_`tag'    = .
    local se_cs_`tag'   = .
	local se_cs_`tag' 	= .
    local b_bjs_`tag' 	= .  
    local se_bjs_`tag'	= . 
}


* ==============================================================================
* MAIN LOOP
* ==============================================================================

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text _newline "  [`tag'] `bfile' not found — skipping"
        continue
    }

    di as text _newline(2) _dup(60) "="
    di as text "BASELINE: `tag'  (`label_`tag'')"
    di as text _dup(60) "="

    * ── Load panel and sample restriction ────────────────────────────────────
    use "`bfile'", clear
    keep if in_sample == 1

    * ── Generate wave_num (ordinal counter, required by did_multiplegt_dyn) ──
    gen int wave_num = .
    label var wave_num "Ordinal wave counter (1=first wave in this baseline)"
    local wn = 1
    foreach yr of local waves_`tag' {
        replace wave_num = `wn' if year_podes == `yr'
        local ++wn
    }
    local N_waves = `wn' - 1

    quietly count if missing(wave_num)
    if r(N) > 0 {
        di as text "  WARNING: " r(N) " obs with missing wave_num — dropping"
        drop if missing(wave_num)
    }

    * ── Merge D_interval ──────────────────────────────────────────────────────
    merge m:1 id_parent_2003 year_podes using `_D_interval_file', ///
        nogen keepusing(D_interval) keep(master match)

    * Wave 1 has no prior interval by construction — force missing then set to 0
    replace D_interval = . if wave_num == 1
    * Unmatched (no earthquake in interval) = 0; never-treated = 0
    replace D_interval = 0 if missing(D_interval)
    label var D_interval "1=any MMI≥VI in inter-PODES interval (monthly, non-absorbing)"

    * ── Diagnostics ──────────────────────────────────────────────────────────
	* --- [0b] Construct First Exposure Cohort (g_wave) ---
    * Identify the first wave where a village experienced MMI>=VI
    gen _w_temp = wave_num if D_interval == 1
    bysort village_code: egen g_wave = min(_w_temp)
    replace g_wave = 0 if missing(g_wave)
    label var g_wave "Cohort: Wave of first MMI>=VI exposure"
    drop _w_temp
	
    quietly count
    local N_tot = r(N)
    quietly bysort village_code (wave_num): gen byte _v1 = (_n == 1)
    quietly count if _v1
    local N_vill = r(N)
    drop _v1

    quietly count if D_interval == 1
    local N_treated = r(N)
    quietly bysort village_code: egen byte _ever_treated = max(D_interval)
    quietly count if _ever_treated & wave_num == 1
    local N_vill_ever = r(N)
    drop _ever_treated

    di as text ""
    di as text "  Total obs:                    " `N_tot'
    di as text "  Villages:                     " `N_vill'
    di as text "  Waves in this baseline:       " `N_waves'
    di as text "  Ever-treated villages:        " `N_vill_ever'
    di as text "  D_interval==1 obs:            " `N_treated' ///
               "  (" %4.1f 100*`N_treated'/`N_tot' "%)"
    di as text ""
    di as text "  D_interval by wave (year_podes):"
    tab year_podes D_interval

    * Controls — runtime verification
    local ctrl_raw "`ctrl_`tag''"
    local ctrl_use ""
    foreach v of local ctrl_raw {
        capture confirm variable `v'
        if _rc == 0 local ctrl_use "`ctrl_use' `v'"
        else di as text "  NOTE: control `v' not found — excluded"
    }
    di as text "  Controls: `ctrl_use'"


    * ── [1] TWFE — D_interval treatment indicator ────────────────────────────
    di as text _newline "--- [1] TWFE ---"
    di as text "  reghdfe conflict_any D_interval `ctrl_use'"
    di as text "  absorb(village_code year_podes) vce(cluster village_code)"

    capture quietly reghdfe conflict_any D_interval `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if !_rc {
        local b_twfe_`tag'  = _b[D_interval]
        local se_twfe_`tag' = _se[D_interval]
        local N_twfe_`tag'  = e(N)
        estimates store twfe_`tag'
        di as text "  D_interval: b=" %9.6f `b_twfe_`tag'' ///
                   "  se=" %8.6f `se_twfe_`tag'' ///
                   "  N=" `N_twfe_`tag''
    }
    else {
        di as error "  TWFE failed (rc=" _rc ")"
    }


    * ── [1b] TWFE Distributed-Lag — D_interval + L1 + L2 ────────────────────
    * Strategy: tsset on wave_num (sequential 1..N), then L. operator
    * L1_D_interval_t = D_interval_{t-1}: shaking in interval one PODES wave ago
    * L2_D_interval_t = D_interval_{t-2}: shaking in interval two PODES waves ago
    * Wave 1 → D_interval missing → L1 at wave 2 = missing; L2 at wave 3 = missing
    * (correct: no prior-interval information for first wave)
    di as text _newline "--- [1b] TWFE Distributed-Lag (D_interval + L1 + L2) ---"

    quietly xtset village_code wave_num
    quietly gen byte L1_D_interval = L.D_interval
    quietly gen byte L2_D_interval = L2.D_interval
    label var L1_D_interval "L1 D\_interval (one PODES wave lag)"
    label var L2_D_interval "L2 D\_interval (two PODES waves lag)"

    quietly count if !missing(D_interval)
    di as text "  D_interval obs (non-missing):    " r(N)
    quietly count if !missing(L1_D_interval)
    di as text "  L1_D_interval obs (non-missing): " r(N)
    quietly count if !missing(L2_D_interval)
    di as text "  L2_D_interval obs (non-missing): " r(N)

    capture quietly reghdfe conflict_any D_interval L1_D_interval L2_D_interval `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if !_rc {
        estimates store twfe_dl_`tag'
        di as text "  D_interval:    b=" %9.6f _b[D_interval] ///
                   "  se=" %8.6f _se[D_interval]
        di as text "  L1_D_interval: b=" %9.6f _b[L1_D_interval] ///
                   "  se=" %8.6f _se[L1_D_interval]
        di as text "  L2_D_interval: b=" %9.6f _b[L2_D_interval] ///
                   "  se=" %8.6f _se[L2_D_interval]
        di as text "  N=" e(N)

        esttab twfe_dl_`tag' using ///
            "5. output/tables/tab_twfe_dl_interval_`tag'.tex", replace ///
            booktabs label                                               ///
            b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)                   ///
            keep(D_interval L1_D_interval L2_D_interval)               ///
            stats(N r2_a, fmt(%9.0fc %9.3f)                            ///
                  labels("Observations" "Adj. R-squared"))             ///
            nonotes addnotes(                                           ///
                "SE clustered at village level. Village + year FE absorbed." ///
                "D\_interval: =1 if MMI>=VI in inter-PODES interval (monthly, non-absorbing)." ///
                "L1/L2: lagged 1/2 PODES waves via xtset(village\_code wave\_num)." ///
                "* p<0.1, ** p<0.05, *** p<0.01")
        di as text "  Saved: tab_twfe_dl_interval_`tag'.tex"
    }
    else {
        di as error "  TWFE DL failed (rc=" _rc ")"
    }

    drop L1_D_interval L2_D_interval


    * ── [1c] Robustness TWFE DL: Kabupaten Clustering ───────────────────────
    di as text _newline "--- [1c] Robustness: Kabupaten Cluster ---"

    quietly xtset village_code wave_num
    quietly gen byte L1_D_interval = L.D_interval
    quietly gen byte L2_D_interval = L2.D_interval

    capture quietly reghdfe conflict_any D_interval L1_D_interval L2_D_interval `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster region_id)
    if !_rc {
        estimates store twfe_dl_kab_`tag'
        di as text "  Kabupaten cluster — D_interval: b=" %9.6f _b[D_interval] ///
                   "  se=" %8.6f _se[D_interval]
        di as text "  L1: b=" %9.6f _b[L1_D_interval] "  se=" %8.6f _se[L1_D_interval]
        di as text "  L2: b=" %9.6f _b[L2_D_interval] "  se=" %8.6f _se[L2_D_interval]
        di as text "  N=" e(N)

        esttab twfe_dl_`tag' twfe_dl_kab_`tag' ///
            using "5. output/tables/tab_twfe_dl_cluster_`tag'.tex", replace ///
            booktabs label                                                    ///
            b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)                        ///
            keep(D_interval L1_D_interval L2_D_interval)                    ///
            mtitles("Village Cluster" "Kabupaten Cluster")                  ///
            stats(N r2_a, fmt(%9.0fc %9.3f)                                 ///
                  labels("Observations" "Adj. R-squared"))                  ///
            nonotes addnotes(                                                ///
                "Cols (1): clustered di level desa. Cols (2): level kabupaten (region\_id)." ///
                "D\_interval + L1 + L2: TWFE distributed-lag, non-absorbing interval treatment." ///
                "* p<0.1, ** p<0.05, *** p<0.01")
        di as text "  Saved: tab_twfe_dl_cluster_`tag'.tex"
    }
    else {
        di as error "  Kabupaten cluster DL failed (rc=" _rc ")"
    }

    * ── [1d] Robustness TWFE DL: Tanpa Kontrol ──────────────────────────────
    di as text _newline "--- [1d] Robustness: No Controls ---"

    capture quietly reghdfe conflict_any D_interval L1_D_interval L2_D_interval, ///
        absorb(village_code year_podes) vce(cluster village_code)
    if !_rc {
        estimates store twfe_dl_noctl_`tag'
        di as text "  No controls — D_interval: b=" %9.6f _b[D_interval] ///
                   "  se=" %8.6f _se[D_interval]
        di as text "  L1: b=" %9.6f _b[L1_D_interval] "  se=" %8.6f _se[L1_D_interval]
        di as text "  L2: b=" %9.6f _b[L2_D_interval] "  se=" %8.6f _se[L2_D_interval]

        esttab twfe_dl_noctl_`tag' twfe_dl_`tag' ///
            using "5. output/tables/tab_twfe_dl_noctl_`tag'.tex", replace ///
            booktabs label                                                   ///
            b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)                       ///
            keep(D_interval L1_D_interval L2_D_interval)                   ///
            mtitles("Tanpa Kontrol" "Dengan Kontrol")                      ///
            stats(N r2_a, fmt(%9.0fc %9.3f)                                ///
                  labels("Observations" "Adj. R-squared"))                 ///
            nonotes addnotes(                                               ///
                "SE clustered di level desa. Village + year FE absorbed."  ///
                "D\_interval + L1 + L2: TWFE distributed-lag, non-absorbing interval treatment." ///
                "* p<0.1, ** p<0.05, *** p<0.01")
        di as text "  Saved: tab_twfe_dl_noctl_`tag'.tex"
    }
    else {
        di as error "  No-controls DL failed (rc=" _rc ")"
    }

    drop L1_D_interval L2_D_interval


    * ── [2] dCdH — did_multiplegt_dyn (no controls; main spec) ───────────────
    di as text _newline "--- [2] dCdH (did_multiplegt_dyn) ---"
    di as text "  Y=conflict_any  G=village_code  T=wave_num  D=D_interval"
    di as text "  effects(" `eff_`tag'' ")  placebo(" `plac_`tag'' ")  cluster(village_code)"
    di as text "  Treatment: non-absorbing (D_interval can switch 0→1→0)"

    set seed 42
    capture noisily did_multiplegt_dyn conflict_any village_code wave_num D_interval, ///
        effects(`eff_`tag'') placebo(`plac_`tag'') cluster(village_code)

    if !_rc {
        * Extract Effect_1 (ATT 1 wave after first switch-on)
        capture {
            matrix _b_dcdh  = e(b)
            matrix _V_dcdh  = e(V)
            local b_dcdh_`tag'  = el(_b_dcdh, 1, 1)
            local se_dcdh_`tag' = sqrt(el(_V_dcdh, 1, 1))
            local N_dcdh_`tag'  = e(N)
        }
        if _rc di as text "  WARNING: could not extract Effect_1 from e(b)"
        di as text "  Effect_1: b=" %9.6f `b_dcdh_`tag'' ///
                   "  se=" %8.6f `se_dcdh_`tag'' ///
                   "  N=" `N_dcdh_`tag''

        * Export event study graph (graph created automatically unless graph_off used)
        capture {
            graph export ///
                "5. output/figures/fig_eventstudy_dcdh_`tag'.pdf", replace
            di as text "  Saved: fig_eventstudy_dcdh_`tag'.pdf"
		* --- Honest DiD untuk dCdH (Halaman 13) ---
        * Indeks: Placebo (1-2), Effects (3-5)
        capture noisily honestdid, pre(1/2) post(3/5) mvec(0.5(0.5)2.0) ///
            delta(rm) coefplot xtitle("M-bar (dCdH)")
        if !_rc graph export "5. output/figures/fig_honest_dcdh_`tag'.pdf", replace
        }
        if _rc di as text "  Graph export failed (rc=" _rc ")"
    }
	
	
    else {
        di as text "  dCdH failed (rc=" _rc "). Check N_switchers and package version."
    }
	
	* --- [3] CS(2021) CSDID (Universal Baseline t-1) ---
    di as text _newline "--- [3] CS(2021) CSDID (Long Difference) ---"
    
    set seed 42
    capture noisily csdid conflict_any `ctrl_use', ///
        ivar(village_code) time(wave_num) gvar(g_wave) ///
        method(dripw) reps(500) rseed(42) notyet long2

    if !_rc {
        * Save Simple ATT for the summary table
        capture estat simple
        if !_rc {
            mat _s = r(table)
            local b_cs_`tag'  = _s[1, 1]
            local se_cs_`tag' = _s[2, 1]
        }

        * Event study plot (Falsification check)
        capture estat event
        if !_rc {
            csdid_plot, title("Event Study: `label_`tag'' (First Exposure)") ///
                xtitle("Waves relative to first earthquake") ///
                ytitle("ATT on P(any conflict)") ///
                name(csdid_`tag', replace)
            graph export "5. output/figures/fig_eventstudy_csdid_`tag'.pdf", replace
		* --- Honest DiD untuk CSDID (Halaman 13) ---
        * Indeks disesuaikan dengan hasil estat event
        capture noisily honestdid, pre(1/4) post(5/8) mvec(0.5(0.5)2.0) ///
            delta(rm) coefplot xtitle("M-bar (CSDID)")
        if !_rc graph export "5. output/figures/fig_honest_csdid_`tag'.pdf", replace	
        }
    }
        
    * --- [4] BJS (2023) did_imputation ---
     di as text _newline "--- [4] BJS (2023) did_imputation ---"
        replace g_wave = . if g_wave == 0 // Menyesuaikan format Ei untuk BJS
        
        capture noisily did_imputation conflict_any village_code wave_num g_wave, ///
            horizons(0/3) pretrends(2) autosample cluster(village_code)
            
        if !_rc {
            local b_bjs_`tag' = _b[tau]
            local se_bjs_`tag' = _se[tau]
            
            * Grafik Event Study BJS
            event_plot, default_look graph_opt(title("BJS: `label_`tag''") ///
                xtitle("Waves since earthquake") ytitle("ATT")) ///
                stub_lag(tau#) stub_lead(pre#) together
            graph export "5. output/figures/fig_eventstudy_bjs_`tag'.pdf", replace
       
		* --- Honest DiD for BJS ---
        * Indeks: pre1-pre2 (1-2), tau0-tau3 (3-6)
        capture noisily honestdid, pre(1/2) post(3/6) mvec(0.5(0.5)2.0) ///
            delta(rm) coefplot xtitle("M-bar (BJS)")
        if !_rc graph export "5. output/figures/fig_honest_bjs_`tag'.pdf", replace
        replace g_wave = 0 if missing(g_wave) // Kembalikan ke 0 untuk CSDID di iterasi berikutnya
		 }


    * ── Export TWFE table (per baseline) ────────────────────────────────────
    capture {
        esttab twfe_`tag' using "5. output/tables/tab_dcdh_`tag'.tex", replace ///
            booktabs label                                                       ///
            b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)                            ///
            keep(D_interval)                                                    ///
            stats(N r2_a, fmt(%9.0fc %9.3f)                                    ///
                  labels("Observations" "Adj. R-squared"))                     ///
            nonotes addnotes(                                                   ///
                "SE clustered at village level."                                ///
                "Village and year FE absorbed."                                 ///
                "D\_interval: binary, monthly MMI$\geq$VI in [enum(t-1)+1mo, enum(t)$-$1yr$-$1mo]." ///
                "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")
        di as text "  Saved: tab_dcdh_`tag'.tex"
    }

    eststo clear
    drop wave_num D_interval

}   // end foreach tag


* ==============================================================================
* SUMMARY TABLE (LaTeX)
* ==============================================================================

di as text _newline(2) _dup(60) "="
di as text "SUMMARY — TWFE + dCdH Effect_1 (all baselines)"
di as text _dup(60) "="
di as text ""
di as text "  Baseline   | TWFE D_interval        | dCdH Effect_1"
di as text "  -----------|-----------------------|--------------------"
foreach tag of local b_tags {
    di as text "  `tag'      | " ///
        %8.5f `b_twfe_`tag'' " (" %7.5f `se_twfe_`tag'' ")  | " ///
        %8.5f `b_dcdh_`tag'' " (" %7.5f `se_dcdh_`tag'' ")"
}

* Write LaTeX summary table
local TeX "5. output/tables/tab_dcdh_summary.tex"
capture file close _tex
file open _tex using "`TeX'", write replace

file write _tex "\begin{table}[htbp]" _n
file write _tex "\centering" _n
file write _tex "\caption{Staggered DiD (dCdH): Effect of Interval Earthquake Exposure (MMI$\geq$VI) on Conflict}" _n
file write _tex "\label{tab:dcdh_did}" _n
file write _tex "\begin{tabular}{lcccc}" _n
file write _tex "\toprule" _n
file write _tex " & \multicolumn{4}{c}{Baseline} \\" _n
file write _tex "\cmidrule(lr){2-5}" _n
file write _tex "Estimator & nb2005 & nb2008 & nb2011 & b2003 \\" _n
file write _tex "\midrule" _n

* TWFE row
file write _tex "TWFE ($D_{interval}$)"
foreach tag of local b_tags {
    local bval = string(`b_twfe_`tag'', "%9.6f")
    file write _tex " & `bval'"
}
file write _tex " \\" _n
file write _tex " "
foreach tag of local b_tags {
    local seval = string(`se_twfe_`tag'', "%9.6f")
    file write _tex " & (`seval')"
}
file write _tex " \\" _n "\addlinespace" _n

* dCdH row
file write _tex "dCdH Effect$_1$"
foreach tag of local b_tags {
    local bval = string(`b_dcdh_`tag'', "%9.6f")
    file write _tex " & `bval'"
}
file write _tex " \\" _n
file write _tex " "
foreach tag of local b_tags {
    local seval = string(`se_dcdh_`tag'', "%9.6f")
    file write _tex " & (`seval')"
}
file write _tex " \\" _n

file write _tex " \\" _n "\addlinespace" _n

* CS(2021) row
file write _tex "CS(2021) Simple ATT"
foreach tag of local b_tags {
    local bval = string(`b_cs_`tag'', "%9.6f")
    file write _tex " & `bval'"
}
file write _tex " \\" _n
file write _tex " "
foreach tag of local b_tags {
    local seval = string(`se_cs_`tag'', "%9.6f")
    file write _tex " & (`seval')"
}

        
* BJS row
file write _tex "BJS Imputation (ATT) "
foreach tag of local b_tags {
	local bval = string(`b_bjs_`tag'', "%9.6f")
	file write _tex " & `bval'"
}
file write _tex " \\" _n
        
* Baris Standard Error BJS
foreach tag of local b_tags {
	local seval = string(`se_bjs_`tag'', "%9.6f")
    file write _tex " & (`seval')"
}

file write _tex " \\" _n "\addlinespace" _n
file write _tex "\midrule" _n
file write _tex "\multicolumn{5}{p{0.9\textwidth}}{\textit{Notes:} SE clustered at village level. $D_{interval,it}=1$ if village experienced MMI$\geq$VI in [enum$(t{-}1)+1$mo, enum$(t)-1$yr$-1$mo]. Monthly aggregation from event-level ShakeMap rasters (mmi\_event\_raw.csv, raster-only). Wave 1 per baseline: $D_{interval}=0$ (no prior interval). TWFE: village + year FE; controls included. dCdH: \texttt{did\_multiplegt\_dyn}, non-absorbing treatment, no controls (main spec); \texttt{wave\_num} as time. Effect$_1$ = ATT 1 wave after first switch. Sample: KRB Medium/High seismic hazard zones (in\_sample=1). * p$<$0.1, ** p$<$0.05, *** p$<$0.01} \\" _n
file write _tex "\bottomrule" _n
file write _tex "\end{tabular}" _n
file write _tex "\end{table}" _n

file close _tex
di as text "LaTeX summary: `TeX'"


* ── Summary table: TWFE DL across baselines ─────────────────────────────────
di as text _newline "--- Summary: TWFE Distributed-Lag (D_interval) ---"
capture estimates dir twfe_dl_*
if !_rc {
    quietly local dl_avail ""
    foreach tag of local b_tags {
        capture estimates restore twfe_dl_`tag'
        if !_rc local dl_avail "`dl_avail' twfe_dl_`tag'"
    }
    if "`dl_avail'" != "" {
        esttab `dl_avail' ///
            using "5. output/tables/tab_twfe_dl_summary.tex", replace ///
            booktabs label                                              ///
            b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)                  ///
            keep(D_interval L1_D_interval L2_D_interval)              ///
            mtitles("nb2005" "nb2008" "nb2011" "b2003")               ///
            stats(N r2_a, fmt(%9.0fc %9.3f)                           ///
                  labels("Observations" "Adj. R-squared"))            ///
            nonotes addnotes(                                          ///
                "SE clustered di level desa. Village + year FE absorbed." ///
                "D\_interval: =1 jika MMI>=VI dalam interval antar PODES (bulanan, non-absorbing)." ///
                "L1/L2: dilag 1/2 gelombang PODES via xtset(village\_code wave\_num)." ///
                "* p<0.1, ** p<0.05, *** p<0.01")
        di as text "  Saved: tab_twfe_dl_summary.tex"
    }
}

drop wave_num D_interval g_wave


di as text _newline(2) _dup(60) "="
di as text "07b_analysis_staggered_dcdh-csdd-bjs.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="

log close
