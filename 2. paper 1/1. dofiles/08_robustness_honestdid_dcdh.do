********************************************************************************
* 08_robustness_honestdid_dcdh.do
* HonestDiD sensitivity analysis after de Chaisemartin & D'Haultfoeuille (2024)
* Rambachan & Roth (2023) — DeltaRM and DeltaSD
*
* Workflow:
*   [1] Part 0: construct D_interval (monthly source, same as 07b)
*   [2] Loop baselines: load panel, merge D_interval, generate wave_num
*   [3] Run did_multiplegt_dyn (same settings as 07b)
*   [4] Reorder e(b) and e(V): [Placebo_nplac,...,Placebo_1, Effect_1,...,Effect_neff]
*   [5] ereturn post reordered matrices → honestdid
*
* e(b) from did_multiplegt_dyn: Effect_1..Effect_n, Placebo_1..Placebo_m
* honestdid wants pre-periods first: Placebo_m..Placebo_1 (reversed), then Effects
*
* Output:
*   5. output/figures/fig_honestdid_{rm,sd}_dcdh_{nb2005,nb2008,nb2011,b2003}.{pdf,png}
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_honestdid_dcdh.log", replace text

di as text _dup(60) "="
di as text "08_robustness_honestdid_dcdh.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

capture mkdir "5. output/figures"

* ── Package checks ───────────────────────────────────────────────────────────
capture which did_multiplegt_dyn
if _rc != 0 {
    di as text "  Installing did_multiplegt_dyn..."
    ssc install did_multiplegt_dyn, replace
}

capture which honestdid
if _rc != 0 {
    di as error "  honestdid not found."
    di as text "  Install: net install honestdid, from(https://raw.githubusercontent.com/asheshrambachan/HonestDiD/master/installation/)"
    exit 1
}

* ── Baseline definitions ─────────────────────────────────────────────────────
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

* effects() and placebo() settings — identical to 07b
* Must satisfy: effects + placebo <= N_waves - 2
local eff_nb2005  = 3
local plac_nb2005 = 2
local eff_nb2008  = 3
local plac_nb2008 = 2
local eff_nb2011  = 2
local plac_nb2011 = 1
local eff_b2003   = 3
local plac_b2003  = 2

* Wave orderings per baseline
local waves_nb2005 "2005 2008 2011 2014 2018 2021 2024"
local waves_nb2008 "2008 2011 2014 2018 2021 2024"
local waves_nb2011 "2011 2014 2018 2021 2024"
local waves_b2003  "2002 2005 2008 2011 2014 2018 2021 2024"


********************************************************************************
* PART 0: Construct D_interval tempfile
*   Same logic as 07b_analysis_staggered_dcdh.do
*   Uses cached monthly temp file if available
********************************************************************************
di as text _newline "--- Part 0: Constructing D_interval ---"

capture confirm file "3. temp/_mmi_monthly_temp.dta"
if _rc == 0 {
    use "3. temp/_mmi_monthly_temp.dta", clear
    di as text "  Using cached: 3. temp/_mmi_monthly_temp.dta"
}
else {
    capture confirm file "4. cleandata/mmi_event_raw.csv"
    if _rc != 0 {
        di as error "  ERROR: mmi_event_raw.csv not found. Run 04a_mmi_spatial_join.py first."
        exit 1
    }
    import delimited "4. cleandata/mmi_event_raw.csv", ///
        clear varnames(1) stringcols(id_parent_2003 mmi_source event_date)
    keep if mmi_source == "raster"
    keep id_parent_2003 mmi_mean_event event_date
    destring mmi_mean_event, replace force

    gen str4 _yr  = substr(event_date, 1, 4)
    gen str2 _mo  = substr(event_date, 6, 2)
    gen int  _year  = real(_yr)
    gen int  _month = real(_mo)
    drop if missing(_year) | missing(_month)
    gen int ym = ym(_year, _month)
    format ym %tm
    drop _yr _mo _year _month event_date

    gen byte D_mmi6_evt = (mmi_mean_event >= 6) if !missing(mmi_mean_event)
    drop mmi_mean_event
    collapse (max) D_mmi6_monthly = D_mmi6_evt, by(id_parent_2003 ym)

    save "3. temp/_mmi_monthly_temp.dta", replace
    di as text "  Cached: 3. temp/_mmi_monthly_temp.dta"
}

* Map months → PODES waves
gen wave_t = .
replace wave_t = 2008 if ym >= ym(2005,6) & ym <= ym(2007,4)
replace wave_t = 2011 if ym >= ym(2008,6) & ym <= ym(2010,4)
replace wave_t = 2014 if ym >= ym(2011,6) & ym <= ym(2013,4)
replace wave_t = 2018 if ym >= ym(2014,6) & ym <= ym(2017,4)
replace wave_t = 2021 if ym >= ym(2018,6) & ym <= ym(2020,4)
replace wave_t = 2024 if ym >= ym(2021,6) & ym <= ym(2023,4)
replace wave_t = 2005 if ym >= ym(2002,9) & ym <= ym(2004,4)
keep if !missing(wave_t)
collapse (max) D_interval = D_mmi6_monthly, by(id_parent_2003 wave_t)
rename wave_t year_podes

quietly count
di as text "  D_interval villages × waves: " r(N)

tempfile _D_interval_file
save `_D_interval_file'


********************************************************************************
* MAIN LOOP
********************************************************************************

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text _newline "  [`tag'] `bfile' not found — skipping"
        continue
    }

    di as text _newline(2) _dup(60) "-"
    di as text "BASELINE: `tag'  (`label_`tag'')"
    di as text _dup(60) "-"

    local neff  = `eff_`tag''
    local nplac = `plac_`tag''
    local N_tot_hd = `neff' + `nplac'
    di as text "  effects=`neff'  placebo=`nplac'  total_coef=`N_tot_hd'"

    use "`bfile'", clear
    keep if in_sample == 1

    * Merge D_interval
    merge m:1 id_parent_2003 year_podes using `_D_interval_file', ///
        nogen keepusing(D_interval) keep(master match)

    * Ordinal wave_num
    gen byte wave_num = .
    local wnum = 1
    foreach yr of local waves_`tag' {
        replace wave_num = `wnum' if year_podes == `yr'
        local wnum = `wnum' + 1
    }

    * D_interval = 0 for non-first waves with no match; keep missing for wave 1
    replace D_interval = 0 if missing(D_interval) & wave_num > 1

    quietly count
    local N_tot = r(N)
    di as text "  Total obs: " `N_tot'
    tab D_interval, missing

    * ── Run did_multiplegt_dyn ───────────────────────────────────────────────
    di as text _newline "  Running did_multiplegt_dyn..."
    di as text "  effects(`neff') placebo(`nplac') cluster(village_code) graph_off"

    capture noisily did_multiplegt_dyn conflict_any village_code wave_num D_interval, ///
        effects(`neff') placebo(`nplac') cluster(village_code) graph_off

    if _rc != 0 {
        di as error "  did_multiplegt_dyn failed (rc=" _rc ") — skipping `tag'"
        continue
    }

    * Verify expected number of stored coefficients
    local N_stored = colsof(e(b))
    if `N_stored' != `N_tot_hd' {
        di as text "  WARNING: e(b) has `N_stored' coefficients, expected `N_tot_hd'."
        di as text "  Adjusting: N_stored=`N_stored'"
        local N_tot_hd = `N_stored'
        * Re-determine neff and nplac from stored results
        * Naming: Effect_1...Effect_k then Placebo_1...Placebo_m
        local cnames_dcdh : colnames e(b)
        local neff_actual = 0
        local nplac_actual = 0
        foreach cn of local cnames_dcdh {
            if regexm("`cn'", "^Effect_") local neff_actual = `neff_actual' + 1
            if regexm("`cn'", "^Placebo_") local nplac_actual = `nplac_actual' + 1
        }
        local neff  = `neff_actual'
        local nplac = `nplac_actual'
        di as text "  Adjusted: effects=`neff' placebo=`nplac'"
    }

    if `nplac' < 1 {
        di as text "  No placebo periods — HonestDiD requires ≥1 pre-period. Skipping `tag'."
        continue
    }

    * Save key e() before overwriting
    local _N_dcdh = e(N)
    matrix _B_dcdh = e(b)
    matrix _V_dcdh = e(V)

    di as text _newline "  e(b) structure: Effect_1..Effect_`neff', Placebo_1..Placebo_`nplac'"
    di as text "  Reordering for honestdid: [Placebo_`nplac'..Placebo_1, Effect_1..Effect_`neff']"

    * ── Matrix reordering ────────────────────────────────────────────────────
    * Original positions in e(b):
    *   Effect_j   → column j            (j = 1 to neff)
    *   Placebo_j  → column neff + j     (j = 1 to nplac)
    *
    * honestdid pre-period ordering (t most negative first):
    *   [Placebo_nplac (t=-(nplac)), ..., Placebo_1 (t=-1)]  = pre
    *   [Effect_1 (t=0), Effect_2 (t=1), ...]                = post
    *
    * Build permutation list: original column indices in new order

    local perm ""
    forvalues j = `nplac'(-1)1 {
        local perm "`perm' `=`neff'+`j''"    // Placebo_j at original col neff+j
    }
    forvalues j = 1/`neff' {
        local perm "`perm' `j'"               // Effect_j at original col j
    }
    di as text "  Permutation (original cols in new order): `perm'"

    * Build reordered beta (1 × N_tot_hd)
    matrix _B_hd = J(1, `N_tot_hd', .)
    forvalues new_pos = 1/`N_tot_hd' {
        local orig_pos : word `new_pos' of `perm'
        matrix _B_hd[1, `new_pos'] = _B_dcdh[1, `orig_pos']
    }

    * Build reordered VCV (N_tot_hd × N_tot_hd)
    matrix _V_hd = J(`N_tot_hd', `N_tot_hd', .)
    forvalues new_i = 1/`N_tot_hd' {
        local orig_i : word `new_i' of `perm'
        forvalues new_j = 1/`N_tot_hd' {
            local orig_j : word `new_j' of `perm'
            matrix _V_hd[`new_i', `new_j'] = _V_dcdh[`orig_i', `orig_j']
        }
    }

    * Set column/row names for clarity
    local new_colnames ""
    forvalues j = `nplac'(-1)1 {
        local new_colnames "`new_colnames' Placebo_`j'"
    }
    forvalues j = 1/`neff' {
        local new_colnames "`new_colnames' Effect_`j'"
    }
    matrix colnames _B_hd = `new_colnames'
    matrix rownames _V_hd = `new_colnames'
    matrix colnames _V_hd = `new_colnames'

    di as text "  Reordered e(b) column names: `new_colnames'"

    * ── Post reordered matrices as estimation results ─────────────────────────
    * ereturn post makes e(b) and e(V) available for honestdid
    ereturn post _B_hd _V_hd, obs(`_N_dcdh')

    * ── HonestDiD: DeltaRM ───────────────────────────────────────────────────
    local pre_spec  "1/`nplac'"
    local post_spec "`=`nplac'+1'/`N_tot_hd'"
    di as text _newline "  honestdid spec: pre(`pre_spec') post(`post_spec')"

    di as text "  --- DeltaRM (Relative Magnitudes) ---"
    capture honestdid, pre(`pre_spec') post(`post_spec') ///
        delta(rm) mvec(0(0.25)2) alpha(0.05) ///
        coefplot ///
        xtitle("M-bar (relative magnitude bound)", size(small)) ///
        ytitle("95% Robust CI: P(Conflict)", size(small)) ///
        title("DeltaRM dCdH — `tag'", size(medsmall)) ///
        note("Rambachan & Roth (2023). dCdH (2024), interval treatment.", size(vsmall)) ///
        yline(0, lcolor(black) lwidth(thin)) ///
        graphregion(color(white)) bgcolor(white)

    if !_rc {
        graph export "5. output/figures/fig_honestdid_rm_dcdh_`tag'.pdf", replace
        graph export "5. output/figures/fig_honestdid_rm_dcdh_`tag'.png", replace width(1600)
        di as text "  Exported: fig_honestdid_rm_dcdh_`tag'.pdf/png"
    }
    else {
        di as error "  honestdid DeltaRM failed (rc=" _rc ")"
        di as text "  Trying coarser mvec..."
        capture honestdid, pre(`pre_spec') post(`post_spec') ///
            delta(rm) mvec(0(0.5)2) alpha(0.05) coefplot ///
            xtitle("M-bar", size(small)) ytitle("95% Robust CI", size(small)) ///
            title("DeltaRM dCdH — `tag'", size(medsmall)) ///
            yline(0, lcolor(black)) graphregion(color(white))
        if !_rc {
            graph export "5. output/figures/fig_honestdid_rm_dcdh_`tag'.pdf", replace
            di as text "  Exported (coarse mvec): fig_honestdid_rm_dcdh_`tag'.pdf"
        }
        else di as error "  DeltaRM still failed — skipped for `tag'"
    }

    * ── HonestDiD: DeltaSD ───────────────────────────────────────────────────
    di as text _newline "  --- DeltaSD (Smoothness Deviation, FLCI) ---"
    capture honestdid, pre(`pre_spec') post(`post_spec') ///
        delta(sd) mvec(0(0.01)0.05) alpha(0.05) ///
        coefplot ///
        xtitle("M (max slope change)", size(small)) ///
        ytitle("95% Robust CI: P(Conflict)", size(small)) ///
        title("DeltaSD dCdH — `tag'", size(medsmall)) ///
        note("Rambachan & Roth (2023). dCdH (2024), interval treatment.", size(vsmall)) ///
        yline(0, lcolor(black) lwidth(thin)) ///
        graphregion(color(white)) bgcolor(white)

    if !_rc {
        graph export "5. output/figures/fig_honestdid_sd_dcdh_`tag'.pdf", replace
        graph export "5. output/figures/fig_honestdid_sd_dcdh_`tag'.png", replace width(1600)
        di as text "  Exported: fig_honestdid_sd_dcdh_`tag'.pdf/png"
    }
    else {
        di as error "  honestdid DeltaSD failed (rc=" _rc ")"
    }

    * Clean up temporary matrices
    capture matrix drop _B_dcdh _V_dcdh _B_hd _V_hd

}   // end foreach tag


di as text _newline _dup(60) "="
di as text "08_robustness_honestdid_dcdh.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "Outputs:"
di as text "  fig_honestdid_{rm,sd}_dcdh_{nb2005,nb2008,nb2011,b2003}.{pdf,png}"

log close
