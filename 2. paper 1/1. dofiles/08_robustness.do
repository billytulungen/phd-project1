********************************************************************************
* 08_robustness.do
* Robustness checks: MMI thresholds, PGA, kabupaten cluster,
*   Conley spatial SEs, ACLED, Bacon decomposition
* Output: 5. output/tables/tab_robust_*.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness.log", replace text

di as text "08_robustness.do  START  $S_DATE  $S_TIME"

* ── Package setup ───────────────────────────────────────────────────────────
capture which bacondecomp
if _rc != 0 {
    di as text "  Installing bacondecomp from SSC..."
    capture ssc install bacondecomp, replace
    if _rc != 0 di as error "  bacondecomp install failed — Part 6 will skip"
    else di as text "  bacondecomp installed"
}
else di as text "  bacondecomp: ready"

capture which acreg
if _rc == 0 di as text "  acreg: ready"
else di as error "  acreg NOT found — Part 4 will skip"

* ── Baseline definitions ────────────────────────────────────────────────────
local b_tags    "nb2005 nb2008 nb2011 b2003"
local file_nb2005 "4. cleandata/podes_mmi_native_b2005.dta"
local file_nb2008 "4. cleandata/podes_mmi_native_b2008.dta"
local file_nb2011 "4. cleandata/podes_mmi_native_b2011.dta"
local file_b2003  "4. cleandata/podes_mmi_b2003.dta"

* Controls (exact names from 07b_analysis_staggered_dcdh.do)
local ctrl_nb2005 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2008 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2011 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_b2003  "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_police L_n_puskesmas"

* Treatment variable names (confirmed from inspection)
* L_D_mmi6 exists; L_D_mmi5/L_D_mmi7 MISSING → use L1_D_mmi5/L1_D_mmi6/L1_D_mmi7
local mmi5_nb2005 "L1_D_mmi5"
local mmi5_nb2008 "L1_D_mmi5"
local mmi5_nb2011 "L1_D_mmi5"
local mmi5_b2003  "L1_D_mmi5"
local mmi6_nb2005 "L_D_mmi6"
local mmi6_nb2008 "L_D_mmi6"
local mmi6_nb2011 "L_D_mmi6"
local mmi6_b2003  "L_D_mmi6"
local mmi7_nb2005 "L1_D_mmi7"
local mmi7_nb2008 "L1_D_mmi7"
local mmi7_nb2011 "L1_D_mmi7"
local mmi7_b2003  "L1_D_mmi7"
local pga_nb2005  "L_D_pga_mmi6"
local pga_nb2008  "L_D_pga_mmi6"
local pga_nb2011  "L_D_pga_mmi6"
local pga_b2003   "L_D_pga_mmi6"

local enote "SE clustered at village level in parentheses. All specs include village and year FE. * p\$<\$0.1 ** p\$<\$0.05 *** p\$<\$0.01"

********************************************************************************
* PART 1: Alternative MMI Thresholds (MMI >= V and MMI >= VII)
********************************************************************************
di as text _newline "========================================================"
di as text "PART 1: Alternative MMI Thresholds"
di as text "========================================================"

eststo clear
foreach tag of local b_tags {
    di as text _newline "--- `tag' ---"
    use "`file_`tag''", clear
    keep if in_sample == 1
    local ctrl "`ctrl_`tag''"
    local v5 "`mmi5_`tag''"
    local v6 "`mmi6_`tag''"
    local v7 "`mmi7_`tag''"

    * MMI VI (baseline)
    capture quietly reghdfe conflict_any `v6' `ctrl', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_mmi6
        local b6_`tag'  = _b[`v6']
        local se6_`tag' = _se[`v6']
        local N6_`tag'  = e(N)
        di as text "  MMI VI: b=" %9.6f `b6_`tag'' "  se=" %8.6f `se6_`tag'' "  N=" `N6_`tag''
    }
    else {
        di as error "  MMI VI failed (rc=" _rc ")"
        local b6_`tag' = .  ;  local se6_`tag' = .  ;  local N6_`tag' = .
        quietly eststo `tag'_mmi6
    }

    * MMI V
    capture quietly reghdfe conflict_any `v5' `ctrl', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_mmi5
        local b5_`tag'  = _b[`v5']
        local se5_`tag' = _se[`v5']
        local N5_`tag'  = e(N)
        di as text "  MMI V : b=" %9.6f `b5_`tag'' "  se=" %8.6f `se5_`tag'' "  N=" `N5_`tag''
    }
    else {
        di as error "  MMI V failed (rc=" _rc ")"
        local b5_`tag' = .  ;  local se5_`tag' = .  ;  local N5_`tag' = .
        quietly eststo `tag'_mmi5
    }

    * MMI VII
    capture quietly reghdfe conflict_any `v7' `ctrl', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_mmi7
        local b7_`tag'  = _b[`v7']
        local se7_`tag' = _se[`v7']
        local N7_`tag'  = e(N)
        di as text "  MMI VII: b=" %9.6f `b7_`tag'' "  se=" %8.6f `se7_`tag'' "  N=" `N7_`tag''
    }
    else {
        di as error "  MMI VII failed (rc=" _rc ")"
        local b7_`tag' = .  ;  local se7_`tag' = .  ;  local N7_`tag' = .
        quietly eststo `tag'_mmi7
    }

    capture esttab `tag'_mmi5 `tag'_mmi6 `tag'_mmi7 ///
        using "5. output/tables/tab_robust_mmi_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("MMI\$\geq\$V" "MMI\$\geq\$VI" "MMI\$\geq\$VII") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
        nonotes addnotes("`enote'")
    if _rc == 0 di as text "  Saved: tab_robust_mmi_`tag'.tex"
}

di as text _newline "  SUMMARY PART 1 — MMI Thresholds"
di as text "  Tag    | MMI V          | MMI VI         | MMI VII"
foreach tag of local b_tags {
    di as text "  `tag'  | " ///
        %8.5f `b5_`tag'' " (" %7.5f `se5_`tag'' ")  | " ///
        %8.5f `b6_`tag'' " (" %7.5f `se6_`tag'' ")  | " ///
        %8.5f `b7_`tag'' " (" %7.5f `se7_`tag'' ")"
}

********************************************************************************
* PART 2: PGA-Derived MMI Treatment
********************************************************************************
di as text _newline "========================================================"
di as text "PART 2: PGA-Derived MMI (Wald et al. 1999)"
di as text "========================================================"

eststo clear
foreach tag of local b_tags {
    di as text _newline "--- `tag' ---"
    use "`file_`tag''", clear
    keep if in_sample == 1
    local ctrl "`ctrl_`tag''"
    local v6  "`mmi6_`tag''"
    local vpga "`pga_`tag''"

    * ShakeMap MMI VI (baseline)
    capture quietly reghdfe conflict_any `v6' `ctrl', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_shakemap
        local bsm_`tag'  = _b[`v6']
        local sesm_`tag' = _se[`v6']
        local Nsm_`tag'  = e(N)
        di as text "  ShakeMap MMI VI: b=" %9.6f `bsm_`tag'' "  se=" %8.6f `sesm_`tag'' "  N=" `Nsm_`tag''
    }
    else {
        local bsm_`tag' = .  ;  local sesm_`tag' = .  ;  local Nsm_`tag' = .
        quietly eststo `tag'_shakemap
    }

    * PGA-derived MMI VI
    capture quietly reghdfe conflict_any `vpga' `ctrl', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_pga
        local bpga_`tag'  = _b[`vpga']
        local sepga_`tag' = _se[`vpga']
        local Npga_`tag'  = e(N)
        di as text "  PGA MMI VI:      b=" %9.6f `bpga_`tag'' "  se=" %8.6f `sepga_`tag'' "  N=" `Npga_`tag''
    }
    else {
        di as error "  PGA regression failed (rc=" _rc ")"
        local bpga_`tag' = .  ;  local sepga_`tag' = .  ;  local Npga_`tag' = .
        quietly eststo `tag'_pga
    }

    capture esttab `tag'_shakemap `tag'_pga ///
        using "5. output/tables/tab_robust_pga_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("ShakeMap MMI" "PGA-derived MMI") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
        nonotes addnotes("`enote' PGA-MMI: Wald et al. (1999) conversion.")
    if _rc == 0 di as text "  Saved: tab_robust_pga_`tag'.tex"
}

di as text _newline "  SUMMARY PART 2 — PGA vs ShakeMap"
di as text "  Tag    | ShakeMap       | PGA-MMI"
foreach tag of local b_tags {
    di as text "  `tag'  | " ///
        %8.5f `bsm_`tag'' " (" %7.5f `sesm_`tag'' ")  | " ///
        %8.5f `bpga_`tag'' " (" %7.5f `sepga_`tag'' ")"
}

********************************************************************************
* PART 3: Kabupaten-Level Clustering
********************************************************************************
di as text _newline "========================================================"
di as text "PART 3: Kabupaten-Level Clustering (region_id)"
di as text "========================================================"

eststo clear
foreach tag of local b_tags {
    di as text _newline "--- `tag' ---"
    use "`file_`tag''", clear
    keep if in_sample == 1
    local ctrl "`ctrl_`tag''"
    local v6   "`mmi6_`tag''"

    * Village cluster (baseline)
    capture quietly reghdfe conflict_any `v6' `ctrl', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_vclust
        local bvc_`tag'  = _b[`v6']
        local sevc_`tag' = _se[`v6']
        local Nvc_`tag'  = e(N)
        di as text "  Village cluster: b=" %9.6f `bvc_`tag'' "  se=" %8.6f `sevc_`tag'' "  N=" `Nvc_`tag''
    }
    else {
        di as error "  Village cluster failed (rc=" _rc ")"
        local bvc_`tag' = .  ;  local sevc_`tag' = .  ;  local Nvc_`tag' = .
        quietly eststo `tag'_vclust
    }

    * Kabupaten cluster
    capture quietly reghdfe conflict_any `v6' `ctrl', ///
        absorb(village_code year_podes) vce(cluster region_id)
    if _rc == 0 {
        eststo `tag'_kclust
        local bkc_`tag'  = _b[`v6']
        local sekc_`tag' = _se[`v6']
        local Nkc_`tag'  = e(N)
        di as text "  Kab. cluster:    b=" %9.6f `bkc_`tag'' "  se=" %8.6f `sekc_`tag'' "  N=" `Nkc_`tag''
    }
    else {
        di as error "  Kabupaten cluster failed (rc=" _rc ")"
        local bkc_`tag' = .  ;  local sekc_`tag' = .  ;  local Nkc_`tag' = .
        quietly eststo `tag'_kclust
    }

    capture esttab `tag'_vclust `tag'_kclust ///
        using "5. output/tables/tab_robust_cluster_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("Village Cluster" "Kabupaten Cluster") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
        nonotes addnotes("`enote' Alternative: kabupaten cluster (region\_id).")
    if _rc == 0 di as text "  Saved: tab_robust_cluster_`tag'.tex"
}

di as text _newline "  SUMMARY PART 3 — Kabupaten Clustering"
di as text "  Tag    | Village SE     | Kabupaten SE"
foreach tag of local b_tags {
    di as text "  `tag'  | " ///
        %8.5f `bvc_`tag'' " (" %7.5f `sevc_`tag'' ")  | " ///
        %8.5f `bkc_`tag'' " (" %7.5f `sekc_`tag'' ")"
}

********************************************************************************
* PART 4: Conley Spatial HAC SEs (acreg, nb2005 + b2003)
********************************************************************************
di as text _newline "========================================================"
di as text "PART 4: Conley Spatial HAC SEs (acreg)"
di as text "========================================================"

capture which acreg
if _rc != 0 {
    di as error "  acreg not found — Part 4 SKIPPED"
    foreach tag in nb2005 b2003 {
        local bcon_`tag' = .  ;  local secon_`tag' = .
        local bvc_c_`tag' = .  ;  local sevc_c_`tag' = .
    }
}
else {
    * Load centroids (id_parent_2003, lon, lat)
    import delimited "3. temp/village_centroids_2003.csv", ///
        clear varnames(1) stringcols(1)
    * id_parent_2003 is string "5103050009" etc.
    keep id_parent_2003 lat lon
    rename id_parent_2003 id_parent_2003
    tempfile centroids
    save `centroids'
    di as text "  Centroids: " _N " villages loaded"

    foreach tag in nb2005 b2003 {
        di as text _newline "--- `tag' ---"
        use "`file_`tag''", clear
        keep if in_sample == 1
        local ctrl "`ctrl_`tag''"
        local v6   "`mmi6_`tag''"

        * Merge centroids
        merge m:1 id_parent_2003 using `centroids', ///
            keepusing(lat lon) nogen keep(master match)
        quietly count if missing(lat)
        di as text "  Missing centroid: " r(N) " obs"
        drop if missing(lat)

        * Village cluster (reference)
        capture quietly reghdfe conflict_any `v6' `ctrl', ///
            absorb(village_code year_podes) vce(cluster village_code)
        if _rc == 0 {
            local bvc_c_`tag'  = _b[`v6']
            local sevc_c_`tag' = _se[`v6']
            di as text "  Village cluster: b=" %9.6f `bvc_c_`tag'' "  se=" %8.6f `sevc_c_`tag''
        }
        else {
            local bvc_c_`tag' = .  ;  local sevc_c_`tag' = .
        }

        * Conley HAC via acreg (pfe for two-way FE)
        di as text "  Running acreg (100km cutoff)..."
        capture noisily acreg conflict_any `v6' `ctrl', ///
            lat(lat) lon(lon) dist(100) lag(3) ///
            pfe1(village_code) pfe2(year_podes)
        if _rc == 0 {
            eststo `tag'_conley
            local bcon_`tag'  = _b[`v6']
            local secon_`tag' = _se[`v6']
            local Ncon_`tag'  = e(N)
            di as text "  Conley 100km: b=" %9.6f `bcon_`tag'' "  se=" %8.6f `secon_`tag'' "  N=" `Ncon_`tag''
        }
        else {
            di as error "  acreg lag=3 failed (rc=" _rc "), trying lag=0..."
            capture noisily acreg conflict_any `v6' `ctrl', ///
                lat(lat) lon(lon) dist(100) ///
                pfe1(village_code) pfe2(year_podes)
            if _rc == 0 {
                eststo `tag'_conley
                local bcon_`tag'  = _b[`v6']
                local secon_`tag' = _se[`v6']
                local Ncon_`tag'  = e(N)
                di as text "  Conley 100km (lag=0): b=" %9.6f `bcon_`tag'' "  se=" %8.6f `secon_`tag''
            }
            else {
                di as error "  acreg failed entirely (rc=" _rc ")"
                local bcon_`tag' = .  ;  local secon_`tag' = .
                quietly eststo `tag'_conley
            }
        }

        capture esttab `tag'_conley ///
            using "5. output/tables/tab_robust_conley_`tag'.tex", replace ///
            booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
            mtitles("Conley 100km") ///
            stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
            nonotes addnotes("`enote' Conley: acreg, 100km bandwidth, 3-lag.")
        if _rc == 0 di as text "  Saved: tab_robust_conley_`tag'.tex"
    }

    di as text _newline "  SUMMARY PART 4 — Conley SEs"
    di as text "  Tag    | Village SE     | Conley 100km"
    foreach tag in nb2005 b2003 {
        di as text "  `tag'  | " ///
            %8.5f `bvc_c_`tag'' " (" %7.5f `sevc_c_`tag'' ")  | " ///
            %8.5f `bcon_`tag'' " (" %7.5f `secon_`tag'' ")"
    }
}

********************************************************************************
* PART 5: ACLED Alternative Outcome (2018, 2021, 2024 waves)
********************************************************************************
di as text _newline "========================================================"
di as text "PART 5: ACLED Alternative Outcome"
di as text "========================================================"

* Load ACLED (already crosswalked to id_parent_2003)
use "3. temp/_acled_crosswalked.dta", clear
di "  ACLED raw: " _N " obs, years: " r(min) "-" r(max)
rename year year_podes
keep id_parent_2003 year_podes conflict_acled
tempfile acled_data
save `acled_data'

eststo clear
foreach tag in nb2005 b2003 {
    di as text _newline "--- `tag' ---"
    use "`file_`tag''", clear
    keep if in_sample == 1
    keep if inlist(year_podes, 2018, 2021, 2024)
    local ctrl "`ctrl_`tag''"
    local v6   "`mmi6_`tag''"

    * Merge ACLED
    merge m:1 id_parent_2003 year_podes using `acled_data', ///
        keepusing(conflict_acled) nogen keep(master match)
    replace conflict_acled = 0 if missing(conflict_acled)

    quietly count
    di as text "  N after subsetting to 2018-2024: " r(N)
    quietly count if conflict_acled == 1
    di as text "  N with ACLED conflict==1: " r(N)

    * PODES sub-sample (reference)
    capture quietly reghdfe conflict_any `v6' `ctrl', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_podes_sub
        local bpd_`tag'  = _b[`v6']
        local sepd_`tag' = _se[`v6']
        local Npd_`tag'  = e(N)
        di as text "  PODES (2018-2024): b=" %9.6f `bpd_`tag'' "  se=" %8.6f `sepd_`tag'' "  N=" `Npd_`tag''
    }
    else {
        di as error "  PODES sub-sample failed (rc=" _rc ")"
        local bpd_`tag' = .  ;  local sepd_`tag' = .  ;  local Npd_`tag' = .
        quietly eststo `tag'_podes_sub
    }

    * ACLED outcome
    capture quietly reghdfe conflict_acled `v6' `ctrl', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_acled
        local bac_`tag'  = _b[`v6']
        local seac_`tag' = _se[`v6']
        local Nac_`tag'  = e(N)
        di as text "  ACLED outcome:     b=" %9.6f `bac_`tag'' "  se=" %8.6f `seac_`tag'' "  N=" `Nac_`tag''
    }
    else {
        di as error "  ACLED regression failed (rc=" _rc ")"
        local bac_`tag' = .  ;  local seac_`tag' = .  ;  local Nac_`tag' = .
        quietly eststo `tag'_acled
    }

    capture esttab `tag'_podes_sub `tag'_acled ///
        using "5. output/tables/tab_robust_acled_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("PODES Conflict" "ACLED Conflict") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
        nonotes addnotes("`enote' Sample: 2018, 2021, 2024 only. ACLED: contemporaneous year.")
    if _rc == 0 di as text "  Saved: tab_robust_acled_`tag'.tex"
}

di as text _newline "  SUMMARY PART 5 — ACLED"
di as text "  Tag    | PODES 2018-2024 | ACLED 2018-2024"
foreach tag in nb2005 b2003 {
    di as text "  `tag'  | " ///
        %8.5f `bpd_`tag'' " (" %7.5f `sepd_`tag'' ")  | " ///
        %8.5f `bac_`tag'' " (" %7.5f `seac_`tag'' ")"
}

********************************************************************************
* PART 6: Bacon Decomposition (nb2005 only — absorbing D_treat)
********************************************************************************
di as text _newline "========================================================"
di as text "PART 6: Bacon Decomposition (nb2005)"
di as text "========================================================"

capture which bacondecomp
if _rc != 0 {
    di as error "  bacondecomp not available — Part 6 SKIPPED"
}
else {
    use "`file_nb2005'", clear
    keep if in_sample == 1
    local v6 "`mmi6_nb2005'"

    * Construct absorbing g_year: first wave the village had D_mmi6=1
    sort village_code year_podes
    bysort village_code: gen byte _ever_exposed = (`v6' == 1)
    bysort village_code: gen int _first_yr = year_podes if _ever_exposed & ///
        (year_podes == year_podes[1] | `v6'[_n-1] == 0)
    bysort village_code (_first_yr): gen int g_year = _first_yr[1]
    replace g_year = 0 if missing(g_year)
    drop _ever_exposed _first_yr

    * D_treat: absorbing
    gen byte D_treat = (year_podes >= g_year & g_year > 0)

    di as text "  Treatment cohorts:"
    tab g_year if g_year > 0, missing

    di as text "  Running bacondecomp..."
    capture noisily bacondecomp conflict_any D_treat, ///
        ddetail stub(_bd) ddraw
    if _rc == 0 {
        di as text "  Bacon decomp complete."
        capture graph export "5. output/figures/fig_bacon_nb2005.pdf", ///
            replace as(pdf)
        if _rc == 0 di as text "  Saved: fig_bacon_nb2005.pdf"
    }
    else {
        di as error "  bacondecomp failed (rc=" _rc ")"
    }
}

********************************************************************************
* PART 7: Consolidated Summary Tables (LaTeX — actual numbers from locals)
********************************************************************************
di as text _newline "========================================================"
di as text "PART 7: Consolidated Summary Tables"
di as text "========================================================"

* Helper: compute stars from b/se ratio
* (We embed stars manually in the file-write block below)

* ── 7a. Robustness summary for nb2005 ───────────────────────────────────────
file open fh using "5. output/tables/tab_robust_summary_nb2005.tex", write replace
#delimit ;
file write fh
    "\begin{table}[htbp]" _newline
    "\centering" _newline
    "\caption{Uji Robustness: Baseline nb2005 (Utama)}" _newline
    "\label{tab:robust_nb2005}" _newline
    "\footnotesize" _newline
    "\begin{tabular}{lcccc}" _newline
    "\toprule" _newline
    " & $\hat{\beta}$ & SE & N & Keterangan \\" _newline
    "\midrule" _newline
    "\multicolumn{5}{l}{\textit{Panel A: Threshold MMI Alternatif}} \\" _newline ;
#delimit cr

* Macro: star function
cap program drop addstars
program define addstars, rclass
    args b se
    if `se' > 0 & !missing(`b') {
        local t = abs(`b'/`se')
        if `t' > 2.576  return local s "***"
        else if `t' > 1.960 return local s "**"
        else if `t' > 1.645 return local s "*"
        else return local s ""
    }
    else return local s ""
end

foreach row in "MMI\$\geq\$V (L1)" "MMI\$\geq\$VI (baseline)" "MMI\$\geq\$VII (L1)" "PGA-MMI\$\geq\$VI" {
    if "`row'" == "MMI\$\geq\$V (L1)" {
        local bb = `b5_nb2005'
        local ss = `se5_nb2005'
        local nn = `N5_nb2005'
        local kk = "Threshold lebih rendah"
    }
    else if "`row'" == "MMI\$\geq\$VI (baseline)" {
        local bb = `b6_nb2005'
        local ss = `se6_nb2005'
        local nn = `N6_nb2005'
        local kk = "Spesifikasi utama"
    }
    else if "`row'" == "MMI\$\geq\$VII (L1)" {
        local bb = `b7_nb2005'
        local ss = `se7_nb2005'
        local nn = `N7_nb2005'
        local kk = "Threshold lebih tinggi"
    }
    else {
        local bb = `bpga_nb2005'
        local ss = `sepga_nb2005'
        local nn = `Npga_nb2005'
        local kk = "Wald et al. (1999)"
    }
    addstars `bb' `ss'
    local star = r(s)
    file write fh "`row' & " %6.4f (`bb') "`star'" " & (" %6.4f (`ss') ") & " %9.0fc (`nn') " & `kk' \\" _newline
}

file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel B: Standard Error Alternatif}} \\" _newline

foreach row in "Village cluster (baseline)" "Kabupaten cluster" "Conley HAC 100km" {
    if "`row'" == "Village cluster (baseline)" {
        local bb = `bvc_nb2005'
        local ss = `sevc_nb2005'
        local nn = `Nvc_nb2005'
        local kk = "Standar"
    }
    else if "`row'" == "Kabupaten cluster" {
        local bb = `bkc_nb2005'
        local ss = `sekc_nb2005'
        local nn = `Nkc_nb2005'
        local kk = "region\_id"
    }
    else {
        local bb = `bcon_nb2005'
        local ss = `secon_nb2005'
        local nn = `Ncon_nb2005'
        local kk = "acreg, 100km, lag=3"
    }
    addstars `bb' `ss'
    local star = r(s)
    file write fh "`row' & " %6.4f (`bb') "`star'" " & (" %6.4f (`ss') ") & " %9.0fc (`nn') " & `kk' \\" _newline
}

file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel C: Outcome Alternatif}} \\" _newline

foreach row in "PODES (2018-2024 saja)" "ACLED communal conflict" {
    if "`row'" == "PODES (2018-2024 saja)" {
        local bb = `bpd_nb2005'
        local ss = `sepd_nb2005'
        local nn = `Npd_nb2005'
        local kk = "Sub-sample untuk ACLED"
    }
    else {
        local bb = `bac_nb2005'
        local ss = `seac_nb2005'
        local nn = `Nac_nb2005'
        local kk = "2018, 2021, 2024 waves"
    }
    addstars `bb' `ss'
    local star = r(s)
    file write fh "`row' & " %6.4f (`bb') "`star'" " & (" %6.4f (`ss') ") & " %9.0fc (`nn') " & `kk' \\" _newline
}

file write fh "\midrule" _newline
file write fh "\multicolumn{5}{p{0.95\textwidth}}{\textit{Catatan:} Semua estimasi TWFE LPM dengan village dan year FE. Variabel dependen: konflik komunal (PODES) atau konflik komunal (ACLED). Sample: KRB Menengah/Tinggi (\texttt{in\_sample}=1). * p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01} \\" _newline
file write fh "\bottomrule" _newline
file write fh "\end{tabular}" _newline
file write fh "\end{table}" _newline
file close fh
di as text "  Saved: tab_robust_summary_nb2005.tex"

* ── 7b. Cross-baseline summary ───────────────────────────────────────────────
file open fh using "5. output/tables/tab_robust_crossbaseline.tex", write replace
file write fh "\begin{table}[htbp]" _newline
file write fh "\centering" _newline
file write fh "\caption{Robustness Lintas Baseline: Berbagai Definisi Treatment}" _newline
file write fh "\label{tab:robust_crossbaseline}" _newline
file write fh "\footnotesize" _newline
file write fh "\begin{tabular}{lcccc}" _newline
file write fh "\toprule" _newline
file write fh " & nb2005 & nb2008 & nb2011 & b2003 \\" _newline
file write fh " & (UTAMA) & & & \\" _newline
file write fh "\midrule" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel A: Threshold MMI Alternatif}} \\" _newline

foreach thresh in 5 6 7 {
    local row "MMI\$\geq\$`=cond(`thresh'==5,"V",cond(`thresh'==6,"VI","VII"))'"
    file write fh "`row' "
    foreach tag of local b_tags {
        addstars `b`thresh'_`tag'' `se`thresh'_`tag''
        local star = r(s)
        file write fh "& " %7.4f (`b`thresh'_`tag'') "`star' "
    }
    file write fh "\\" _newline
    file write fh " "
    foreach tag of local b_tags {
        file write fh "& (" %6.4f (`se`thresh'_`tag'') ") "
    }
    file write fh "\\" _newline
}

file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel B: PGA-Derived MMI}} \\" _newline
file write fh "PGA MMI\$\geq\$VI "
foreach tag of local b_tags {
    addstars `bpga_`tag'' `sepga_`tag''
    local star = r(s)
    file write fh "& " %7.4f (`bpga_`tag'') "`star' "
}
file write fh "\\" _newline
file write fh " "
foreach tag of local b_tags {
    file write fh "& (" %6.4f (`sepga_`tag'') ") "
}
file write fh "\\" _newline

file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel C: Kabupaten Clustering}} \\" _newline
file write fh "MMI\$\geq\$VI (kab. SE) "
foreach tag of local b_tags {
    addstars `bkc_`tag'' `sekc_`tag''
    local star = r(s)
    file write fh "& " %7.4f (`bkc_`tag'') "`star' "
}
file write fh "\\" _newline
file write fh " "
foreach tag of local b_tags {
    file write fh "& (" %6.4f (`sekc_`tag'') ") "
}
file write fh "\\" _newline

file write fh "\midrule" _newline
file write fh "N (baseline) "
foreach tag of local b_tags {
    file write fh "& " %9.0fc (`N6_`tag'') " "
}
file write fh "\\" _newline
file write fh "\midrule" _newline
file write fh "\multicolumn{5}{p{0.95\textwidth}}{\textit{Catatan:} SE clustered di level desa kecuali Panel C (kabupaten). Semua TWFE dengan village dan year FE. * p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01} \\" _newline
file write fh "\bottomrule" _newline
file write fh "\end{tabular}" _newline
file write fh "\end{table}" _newline
file close fh
di as text "  Saved: tab_robust_crossbaseline.tex"

di as text _newline "08_robustness.do  DONE  $S_DATE  $S_TIME"
log close
