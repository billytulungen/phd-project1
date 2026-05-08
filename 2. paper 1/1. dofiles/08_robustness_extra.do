********************************************************************************
* 08_robustness_extra.do
* Additional robustness: Province×wave FE, Balanced panel,
*   Drop always-treated, Forward-treatment placebo (F1_D_interval)
* Output: 5. output/tables/tab_robust_extra_*.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_extra.log", replace text

di as text _dup(60) "="
di as text "08_robustness_extra.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

capture mkdir "5. output/tables"

* ── Baseline definitions ──────────────────────────────────────────────────────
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

* Controls (mobile phone unavailable in b2003 first wave)
local ctrl_nb2005 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2008 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2011 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_b2003  "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_police L_n_puskesmas"

* Expected number of waves per baseline (for balanced panel)
local nwaves_nb2005 = 7   // 2005 2008 2011 2014 2018 2021 2024
local nwaves_nb2008 = 6   // 2008 2011 2014 2018 2021 2024
local nwaves_nb2011 = 5   // 2011 2014 2018 2021 2024
local nwaves_b2003  = 8   // 2002 2005 2008 2011 2014 2018 2021 2024

local enote "SE clustered at village level in parentheses. Village and year FE in all specs. * p\$<\$0.1 ** p\$<\$0.05 *** p\$<\$0.01"


********************************************************************************
* PART 0: Construct g_year — for drop-always-treated (same as 07_analysis_staggered.do)
********************************************************************************
di as text _newline "--- Part 0: Constructing g_year from annual MMI raster ---"

capture confirm file "3. temp/_mmi_annual_temp.dta"
if _rc == 0 {
    use "3. temp/_mmi_annual_temp.dta", clear
    di as text "  Source: 3. temp/_mmi_annual_temp.dta"
}
else {
    capture confirm file "4. cleandata/mmi_annual_raster_only.csv"
    if _rc != 0 {
        di as error "  ERROR: Neither _mmi_annual_temp.dta nor mmi_annual_raster_only.csv found."
        exit 1
    }
    import delimited "4. cleandata/mmi_annual_raster_only.csv", ///
        clear varnames(1) stringcols(_all)
    destring year mmi_mean D_mmi5 D_mmi6 D_mmi7, replace force
    gen str10 _id = string(real(id_parent_2003), "%010.0f")
    replace id_parent_2003 = _id if !missing(real(id_parent_2003))
    drop _id
}

keep if D_mmi6 == 1
collapse (min) g_year = year, by(id_parent_2003)

quietly count
di as text "  Villages ever exposed (D_mmi6==1): " r(N)

tempfile _g_year_file
save `_g_year_file'


********************************************************************************
* PART 0b: Construct D_interval tempfile — for forward placebo (Part 4)
*   Uses cached monthly temp file if available to avoid re-reading 219 MB CSV
********************************************************************************
di as text _newline "--- Part 0b: Constructing D_interval (monthly approach) ---"

capture confirm file "3. temp/_mmi_monthly_temp.dta"
if _rc == 0 {
    use "3. temp/_mmi_monthly_temp.dta", clear
    di as text "  Using cached monthly MMI data: 3. temp/_mmi_monthly_temp.dta"
}
else {
    capture confirm file "4. cleandata/mmi_event_raw.csv"
    if _rc != 0 {
        di as text "  WARNING: mmi_event_raw.csv not found — Part 4 (fwd placebo) will skip"
        local skip_fwd = 1
    }
    else {
        import delimited "4. cleandata/mmi_event_raw.csv", ///
            clear varnames(1) stringcols(1 4 8)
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
        di as text "  Cached to 3. temp/_mmi_monthly_temp.dta"
    }
}

* Map month ranges → PODES waves (identical to 07b)
if missing(`"`skip_fwd'"') {
    local skip_fwd = 0
}
if `skip_fwd' == 0 {
    gen wave_t = .
    replace wave_t = 2008 if ym >= ym(2005,6) & ym <= ym(2007,4)
    replace wave_t = 2011 if ym >= ym(2008,6) & ym <= ym(2010,4)
    replace wave_t = 2014 if ym >= ym(2011,6) & ym <= ym(2013,4)
    replace wave_t = 2018 if ym >= ym(2014,6) & ym <= ym(2017,4)
    replace wave_t = 2021 if ym >= ym(2018,6) & ym <= ym(2020,4)
    replace wave_t = 2024 if ym >= ym(2021,6) & ym <= ym(2023,4)
    replace wave_t = 2005 if ym >= ym(2002,9) & ym <= ym(2004,4)   // b2003 baseline only
    keep if !missing(wave_t)
    collapse (max) D_interval = D_mmi6_monthly, by(id_parent_2003 wave_t)
    rename wave_t year_podes

    quietly count
    di as text "  D_interval villages × waves: " r(N)

    tempfile _D_interval_file
    save `_D_interval_file'
}


********************************************************************************
* PART 1: Province × Wave Fixed Effects
*   Standard TWFE + province×year FE (in addition to village FE)
*   Tests whether results hold controlling for province-level time shocks
********************************************************************************
di as text _newline(2) _dup(60) "="
di as text "PART 1: Province x Wave Fixed Effects"
di as text _dup(60) "="

eststo clear

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text "  [`tag'] file not found — skipping"
        continue
    }

    di as text _newline "--- `tag' ---"
    use "`bfile'", clear
    keep if in_sample == 1

    * Province ID from first 2 chars of id_parent_2003 (10-digit BPS code)
    * Use temporary name _prov to avoid conflict with existing prov_id variable
    gen int _prov = int(real(substr(id_parent_2003, 1, 2)))

    local ctrl_raw "`ctrl_`tag''"
    local ctrl_use ""
    foreach v of local ctrl_raw {
        capture confirm variable `v'
        if _rc == 0 local ctrl_use "`ctrl_use' `v'"
    }

    * Baseline: village + year FE
    capture quietly reghdfe conflict_any L_D_mmi6 `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo prov_base_`tag'
        local b_base_`tag'  = _b[L_D_mmi6]
        local se_base_`tag' = _se[L_D_mmi6]
        local N_base_`tag'  = e(N)
        di as text "  Baseline:     b=" %9.6f `b_base_`tag'' "  se=" %8.6f `se_base_`tag'' "  N=" `N_base_`tag''
    }
    else {
        di as error "  Baseline TWFE failed (rc=" _rc ")"
        local b_base_`tag' = .  ;  local se_base_`tag' = .  ;  local N_base_`tag' = .
        quietly eststo prov_base_`tag'
    }

    * Province × year FE (replaces year FE with prov_id#year_podes)
    capture quietly reghdfe conflict_any L_D_mmi6 `ctrl_use', ///
        absorb(village_code _prov#year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo prov_fe_`tag'
        local b_provfe_`tag'  = _b[L_D_mmi6]
        local se_provfe_`tag' = _se[L_D_mmi6]
        local N_provfe_`tag'  = e(N)
        di as text "  Prov×Year FE: b=" %9.6f `b_provfe_`tag'' "  se=" %8.6f `se_provfe_`tag'' "  N=" `N_provfe_`tag''
    }
    else {
        di as error "  Province×year FE failed (rc=" _rc ")"
        local b_provfe_`tag' = .  ;  local se_provfe_`tag' = .  ;  local N_provfe_`tag' = .
        quietly eststo prov_fe_`tag'
    }

    capture esttab prov_base_`tag' prov_fe_`tag' ///
        using "5. output/tables/tab_robust_provfe_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("Village+Year FE" "Village+Prov\$\times\$Year FE") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
        nonotes addnotes("`enote' Prov\$\times\$Year FE absorbs province-specific time shocks.")
    if _rc == 0 di as text "  Saved: tab_robust_provfe_`tag'.tex"

    drop _prov

}

di as text _newline "  SUMMARY PART 1 — Province×Wave FE"
di as text "  Tag    | Baseline       | Prov×Year FE"
foreach tag of local b_tags {
    di as text "  `tag'  | " ///
        %8.5f `b_base_`tag'' " (" %7.5f `se_base_`tag'' ")  | " ///
        %8.5f `b_provfe_`tag'' " (" %7.5f `se_provfe_`tag'' ")"
}


********************************************************************************
* PART 2: Balanced Panel
*   Keep only villages present in ALL waves of a baseline
*   Tests whether results are driven by panel entry/exit
********************************************************************************
di as text _newline(2) _dup(60) "="
di as text "PART 2: Balanced Panel"
di as text _dup(60) "="

eststo clear

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text "  [`tag'] file not found — skipping"
        continue
    }

    di as text _newline "--- `tag' ---"
    use "`bfile'", clear
    keep if in_sample == 1

    local ctrl_raw "`ctrl_`tag''"
    local ctrl_use ""
    foreach v of local ctrl_raw {
        capture confirm variable `v'
        if _rc == 0 local ctrl_use "`ctrl_use' `v'"
    }

    * Baseline (unbalanced)
    capture quietly reghdfe conflict_any L_D_mmi6 `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo bal_base_`tag'
        local b_balbase_`tag'  = _b[L_D_mmi6]
        local se_balbase_`tag' = _se[L_D_mmi6]
        local N_balbase_`tag'  = e(N)
        di as text "  Unbalanced:  b=" %9.6f `b_balbase_`tag'' "  se=" %8.6f `se_balbase_`tag'' "  N=" `N_balbase_`tag''
    }
    else {
        di as error "  Unbalanced TWFE failed (rc=" _rc ")"
        local b_balbase_`tag' = .  ;  local se_balbase_`tag' = .  ;  local N_balbase_`tag' = .
        quietly eststo bal_base_`tag'
    }

    * Balanced panel: restrict to villages with all `nwaves_`tag'' waves observed
    bysort village_code: gen _nwaves_obs = _N
    local expected_waves = `nwaves_`tag''

    quietly count if _nwaves_obs == `expected_waves'
    local N_bal_obs = r(N)
    quietly bysort village_code (_nwaves_obs): gen byte _is_balanced = (_nwaves_obs[1] == `expected_waves')
    keep if _is_balanced == 1
    drop _nwaves_obs _is_balanced

    quietly count
    di as text "  Balanced obs (all `expected_waves' waves): " r(N)

    capture quietly reghdfe conflict_any L_D_mmi6 `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo bal_bal_`tag'
        local b_bal_`tag'  = _b[L_D_mmi6]
        local se_bal_`tag' = _se[L_D_mmi6]
        local N_bal_`tag'  = e(N)
        di as text "  Balanced:    b=" %9.6f `b_bal_`tag'' "  se=" %8.6f `se_bal_`tag'' "  N=" `N_bal_`tag''
    }
    else {
        di as error "  Balanced TWFE failed (rc=" _rc ")"
        local b_bal_`tag' = .  ;  local se_bal_`tag' = .  ;  local N_bal_`tag' = .
        quietly eststo bal_bal_`tag'
    }

    capture esttab bal_base_`tag' bal_bal_`tag' ///
        using "5. output/tables/tab_robust_balanced_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("Unbalanced" "Balanced (`expected_waves' waves)") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
        nonotes addnotes("`enote' Balanced: villages with all `expected_waves' waves present.")
    if _rc == 0 di as text "  Saved: tab_robust_balanced_`tag'.tex"

}

di as text _newline "  SUMMARY PART 2 — Balanced Panel"
di as text "  Tag    | Unbalanced     | Balanced"
foreach tag of local b_tags {
    di as text "  `tag'  | " ///
        %8.5f `b_balbase_`tag'' " (" %7.5f `se_balbase_`tag'' ")  | " ///
        %8.5f `b_bal_`tag'' " (" %7.5f `se_bal_`tag'' ")"
}


********************************************************************************
* PART 3: Drop Always-Treated Units
*   Remove villages where g_year <= first_wave (treated since first observable period)
*   Tests whether results are identified by late-adopters only
********************************************************************************
di as text _newline(2) _dup(60) "="
di as text "PART 3: Drop Always-Treated Units"
di as text _dup(60) "="

eststo clear

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text "  [`tag'] file not found — skipping"
        continue
    }

    di as text _newline "--- `tag' ---"
    use "`bfile'", clear
    keep if in_sample == 1

    * Merge first-treatment year
    merge m:1 id_parent_2003 using `_g_year_file', ///
        nogen keepusing(g_year) keep(master match)
    replace g_year = 0 if missing(g_year)

    local ctrl_raw "`ctrl_`tag''"
    local ctrl_use ""
    foreach v of local ctrl_raw {
        capture confirm variable `v'
        if _rc == 0 local ctrl_use "`ctrl_use' `v'"
    }

    * Identify first wave in this baseline
    qui sum year_podes
    local min_wave = r(min)
    di as text "  First wave in sample: `min_wave'"

    * Baseline (all units including always-treated)
    capture quietly reghdfe conflict_any L_D_mmi6 `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo at_base_`tag'
        local b_atbase_`tag'  = _b[L_D_mmi6]
        local se_atbase_`tag' = _se[L_D_mmi6]
        local N_atbase_`tag'  = e(N)
        di as text "  All units:     b=" %9.6f `b_atbase_`tag'' "  se=" %8.6f `se_atbase_`tag'' "  N=" `N_atbase_`tag''
    }
    else {
        di as error "  Baseline (all units) TWFE failed (rc=" _rc ")"
        local b_atbase_`tag' = .  ;  local se_atbase_`tag' = .  ;  local N_atbase_`tag' = .
        quietly eststo at_base_`tag'
    }

    * Count and drop always-treated villages (g_year <= min_wave, g_year > 0)
    bysort village_code: gen int _g_v = g_year[1]
    quietly count if _g_v <= `min_wave' & _g_v > 0 & year_podes == `min_wave'
    local N_always_vill = r(N)
    di as text "  Always-treated villages: " `N_always_vill'

    drop if _g_v <= `min_wave' & _g_v > 0
    drop _g_v

    quietly count
    di as text "  Remaining obs (no always-treated): " r(N)

    capture quietly reghdfe conflict_any L_D_mmi6 `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo at_drop_`tag'
        local b_at_`tag'  = _b[L_D_mmi6]
        local se_at_`tag' = _se[L_D_mmi6]
        local N_at_`tag'  = e(N)
        di as text "  Drop AT:       b=" %9.6f `b_at_`tag'' "  se=" %8.6f `se_at_`tag'' "  N=" `N_at_`tag''
    }
    else {
        di as error "  Drop AT TWFE failed (rc=" _rc ")"
        local b_at_`tag' = .  ;  local se_at_`tag' = .  ;  local N_at_`tag' = .
        quietly eststo at_drop_`tag'
    }

    capture esttab at_base_`tag' at_drop_`tag' ///
        using "5. output/tables/tab_robust_dropat_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("All Units" "Drop Always-Treated") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
        nonotes addnotes("`enote' Drop AT: removes villages with g\_year \$\leq\$ `min_wave'.")
    if _rc == 0 di as text "  Saved: tab_robust_dropat_`tag'.tex"

}

di as text _newline "  SUMMARY PART 3 — Drop Always-Treated"
di as text "  Tag    | All Units      | Drop AT"
foreach tag of local b_tags {
    di as text "  `tag'  | " ///
        %8.5f `b_atbase_`tag'' " (" %7.5f `se_atbase_`tag'' ")  | " ///
        %8.5f `b_at_`tag'' " (" %7.5f `se_at_`tag'' ")"
}


********************************************************************************
* PART 4: Forward-Treatment Placebo (F1_D_interval)
*   Regress current conflict on FUTURE interval treatment (one wave ahead)
*   Under parallel trends + no anticipation, coefficient should be near zero
*   Uses D_interval (monthly MMI, non-absorbing) from Part 0b
********************************************************************************
di as text _newline(2) _dup(60) "="
di as text "PART 4: Forward-Treatment Placebo (F1_D_interval)"
di as text _dup(60) "="

if `skip_fwd' != 0 {
    di as text "  Skipping: mmi_event_raw.csv not available"
}
else {

    * wave_num definitions per baseline
    local waves_nb2005 "2005 2008 2011 2014 2018 2021 2024"
    local waves_nb2008 "2008 2011 2014 2018 2021 2024"
    local waves_nb2011 "2011 2014 2018 2021 2024"
    local waves_b2003  "2002 2005 2008 2011 2014 2018 2021 2024"

    eststo clear

    foreach tag of local b_tags {

        local bfile "`file_`tag''"
        capture confirm file "`bfile'"
        if _rc != 0 {
            di as text "  [`tag'] file not found — skipping"
            continue
        }

        di as text _newline "--- `tag' ---"
        use "`bfile'", clear
        keep if in_sample == 1

        * Merge D_interval
        merge m:1 id_parent_2003 year_podes using `_D_interval_file', ///
            nogen keepusing(D_interval) keep(master match)

        local ctrl_raw "`ctrl_`tag''"
        local ctrl_use ""
        foreach v of local ctrl_raw {
            capture confirm variable `v'
            if _rc == 0 local ctrl_use "`ctrl_use' `v'"
        }

        * Generate ordinal wave_num for xtset
        gen byte wave_num = .
        local wnum = 1
        foreach yr of local waves_`tag' {
            replace wave_num = `wnum' if year_podes == `yr'
            local wnum = `wnum' + 1
        }

        * Replace missing D_interval with 0 for non-first-wave obs
        * First wave (wave_num==1) has no D_interval by construction — keep missing
        replace D_interval = 0 if missing(D_interval) & wave_num > 1

        * Forward lead via xtset on wave_num
        xtset village_code wave_num
        gen byte F1_D_interval = F.D_interval
        label var F1_D_interval "F1 D\_interval (future interval treatment, placebo)"

        quietly count if !missing(F1_D_interval) & !missing(conflict_any)
        di as text "  Obs with non-missing F1_D_interval: " r(N)

        * Baseline: current D_interval → conflict_any
        capture quietly reghdfe conflict_any D_interval `ctrl_use', ///
            absorb(village_code year_podes) vce(cluster village_code)
        if _rc == 0 {
            eststo fwd_curr_`tag'
            local b_curr_`tag'  = _b[D_interval]
            local se_curr_`tag' = _se[D_interval]
            local N_curr_`tag'  = e(N)
            di as text "  Current D_interval: b=" %9.6f `b_curr_`tag'' "  se=" %8.6f `se_curr_`tag'' "  N=" `N_curr_`tag''
        }
        else {
            di as error "  Current D_interval TWFE failed (rc=" _rc ")"
            local b_curr_`tag' = .  ;  local se_curr_`tag' = .  ;  local N_curr_`tag' = .
            quietly eststo fwd_curr_`tag'
        }

        * Placebo: future F1_D_interval → conflict_any (should be zero)
        capture quietly reghdfe conflict_any F1_D_interval `ctrl_use', ///
            absorb(village_code year_podes) vce(cluster village_code)
        if _rc == 0 {
            eststo fwd_fwd_`tag'
            local b_fwd_`tag'  = _b[F1_D_interval]
            local se_fwd_`tag' = _se[F1_D_interval]
            local N_fwd_`tag'  = e(N)
            di as text "  Future F1:          b=" %9.6f `b_fwd_`tag'' "  se=" %8.6f `se_fwd_`tag'' "  N=" `N_fwd_`tag''
        }
        else {
            di as error "  Forward placebo TWFE failed (rc=" _rc ")"
            local b_fwd_`tag' = .  ;  local se_fwd_`tag' = .  ;  local N_fwd_`tag' = .
            quietly eststo fwd_fwd_`tag'
        }

        capture esttab fwd_curr_`tag' fwd_fwd_`tag' ///
            using "5. output/tables/tab_robust_fwdplacebo_`tag'.tex", replace ///
            booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
            mtitles("Current Treatment" "Future Treatment (Placebo)") ///
            stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
            nonotes addnotes("`enote' Placebo: F1\_D\_interval = future interval treatment (should be zero).")
        if _rc == 0 di as text "  Saved: tab_robust_fwdplacebo_`tag'.tex"

        drop wave_num F1_D_interval D_interval

    }   // end foreach tag

    di as text _newline "  SUMMARY PART 4 — Forward Placebo"
    di as text "  Tag    | Current β      | Future β (placebo)"
    foreach tag of local b_tags {
        di as text "  `tag'  | " ///
            %8.5f `b_curr_`tag'' " (" %7.5f `se_curr_`tag'' ")  | " ///
            %8.5f `b_fwd_`tag'' " (" %7.5f `se_fwd_`tag'' ")"
    }

}   // end if skip_fwd


********************************************************************************
* PART 5: Summary Table (nb2005 baseline — all extra checks side by side)
********************************************************************************
di as text _newline(2) _dup(60) "="
di as text "PART 5: Summary Table — Extra Robustness (nb2005)"
di as text _dup(60) "="

cap program drop addstars
program define addstars, rclass
    args b se
    if !missing(`b') & !missing(`se') & `se' > 0 {
        local t = abs(`b'/`se')
        if `t' > 2.576  return local s "***"
        else if `t' > 1.960 return local s "**"
        else if `t' > 1.645 return local s "*"
        else return local s ""
    }
    else return local s ""
end

file open fh using "5. output/tables/tab_robust_extra_summary.tex", write replace

file write fh "\begin{table}[htbp]" _newline
file write fh "\centering" _newline
file write fh "\caption{Robustness Tambahan: Baseline nb2005 (Utama)}" _newline
file write fh "\label{tab:robust_extra_nb2005}" _newline
file write fh "\footnotesize" _newline
file write fh "\begin{tabular}{lcccc}" _newline
file write fh "\toprule" _newline
file write fh "Spesifikasi & \$\hat{\beta}\$ & SE & N & Keterangan \\" _newline
file write fh "\midrule" _newline

file write fh "\multicolumn{5}{l}{\textit{Panel A: Province \$\times\$ Wave Fixed Effects}} \\" _newline
foreach row in "Village + Year FE (baseline)" "Village + Prov$\times$Year FE" {
    if "`row'" == "Village + Year FE (baseline)" {
        local bb = `b_base_nb2005'
        local ss = `se_base_nb2005'
        local nn = `N_base_nb2005'
        local kk "Spesifikasi utama"
    }
    else {
        local bb = `b_provfe_nb2005'
        local ss = `se_provfe_nb2005'
        local nn = `N_provfe_nb2005'
        local kk "Kontrol shok provinsi"
    }
    addstars `bb' `ss'
    file write fh "`row' & " %6.4f (`bb') r(s) " & (" %6.4f (`ss') ") & " %9.0fc (`nn') " & `kk' \\" _newline
}

file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel B: Panel Seimbang}} \\" _newline
foreach row in "Unbalanced (baseline)" "Balanced (7 waves)" {
    if "`row'" == "Unbalanced (baseline)" {
        local bb = `b_balbase_nb2005'
        local ss = `se_balbase_nb2005'
        local nn = `N_balbase_nb2005'
        local kk "Semua desa"
    }
    else {
        local bb = `b_bal_nb2005'
        local ss = `se_bal_nb2005'
        local nn = `N_bal_nb2005'
        local kk "Hanya desa dengan 7 wave"
    }
    addstars `bb' `ss'
    file write fh "`row' & " %6.4f (`bb') r(s) " & (" %6.4f (`ss') ") & " %9.0fc (`nn') " & `kk' \\" _newline
}

file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel C: Hilangkan Unit Selalu-Diperlakukan}} \\" _newline
foreach row in "Semua unit (baseline)" "Hapus selalu-diperlakukan" {
    if "`row'" == "Semua unit (baseline)" {
        local bb = `b_atbase_nb2005'
        local ss = `se_atbase_nb2005'
        local nn = `N_atbase_nb2005'
        local kk "Termasuk selalu-diperlakukan"
    }
    else {
        local bb = `b_at_nb2005'
        local ss = `se_at_nb2005'
        local nn = `N_at_nb2005'
        local kk "Hapus g\_year \$\leq\$ 2005"
    }
    addstars `bb' `ss'
    file write fh "`row' & " %6.4f (`bb') r(s) " & (" %6.4f (`ss') ") & " %9.0fc (`nn') " & `kk' \\" _newline
}

if `skip_fwd' == 0 {
    file write fh "\addlinespace" _newline
    file write fh "\multicolumn{5}{l}{\textit{Panel D: Plasebo Treatment Masa Depan}} \\" _newline
    foreach row in "D\_interval (current)" "F1\_D\_interval (future, placebo)" {
        if regexm("`row'", "current") {
            local bb = `b_curr_nb2005'
            local ss = `se_curr_nb2005'
            local nn = `N_curr_nb2005'
            local kk "Treatment interval saat ini"
        }
        else {
            local bb = `b_fwd_nb2005'
            local ss = `se_fwd_nb2005'
            local nn = `N_fwd_nb2005'
            local kk "Harus nol (plasebo)"
        }
        addstars `bb' `ss'
        file write fh "`row' & " %6.4f (`bb') r(s) " & (" %6.4f (`ss') ") & " %9.0fc (`nn') " & `kk' \\" _newline
    }
}

file write fh "\midrule" _newline
file write fh "\multicolumn{5}{p{0.95\textwidth}}{\textit{Catatan:} TWFE LPM dengan village dan year FE (kecuali Panel A yang mengganti year FE dengan province$\times$year FE). Variabel dependen: konflik komunal biner. Sample: KRB Menengah/Tinggi. * p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01} \\" _newline
file write fh "\bottomrule" _newline
file write fh "\end{tabular}" _newline
file write fh "\end{table}" _newline

file close fh
di as text "  Saved: tab_robust_extra_summary.tex"


di as text _newline _dup(60) "="
di as text "08_robustness_extra.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="

log close
