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
    di as text "  Installing bacondecomp..."
    capture ssc install bacondecomp, replace
    if _rc != 0 di as error "  bacondecomp install failed — Part 6 will skip"
}
capture which acreg
if _rc == 0 di as text "  acreg: ready"
else di as error "  acreg NOT found — Part 4 will skip"

* ── Baseline definitions ────────────────────────────────────────────────────
local b_tags    "nb2005 nb2008 nb2011 b2003"
local file_nb2005 "4. cleandata/podes_mmi_native_b2005.dta"
local file_nb2008 "4. cleandata/podes_mmi_native_b2008.dta"
local file_nb2011 "4. cleandata/podes_mmi_native_b2011.dta"
local file_b2003  "4. cleandata/podes_mmi_b2003.dta"
local label_nb2005 "Native 2005"
local label_nb2008 "Native 2008"
local label_nb2011 "Native 2011"
local label_b2003  "id\_parent\_2003"

* Controls (L_mblphn structurally missing in b2003)
local ctrl_nb2005 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2008 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2011 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_b2003  "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_police L_n_puskesmas"

* esttab note
local enote "SE clustered at village level in parentheses. All specs include village and year FE. * p\$<\$0.1 ** p\$<\$0.05 *** p\$<\$0.01"

********************************************************************************
* PART 1: Alternative MMI Thresholds (MMI >= V and MMI >= VII)
********************************************************************************
di as text _newline "============================================================"
di as text "PART 1: Alternative MMI Thresholds"
di as text "============================================================"

eststo clear
foreach tag of local b_tags {
    di as text _newline "--- `tag' ---"
    use "`file_`tag''", clear
    keep if in_sample == 1

    quietly count
    local N_tot = r(N)
    di as text "  N (in_sample): " `N_tot'

    * Baseline (MMI VI): L_D_mmi6 or L1_D_mmi6
    capture confirm variable L_D_mmi6
    if _rc == 0 local mmi6var "L_D_mmi6"
    else        local mmi6var "L1_D_mmi6"

    * MMI V
    capture confirm variable L_D_mmi5
    if _rc == 0 local mmi5var "L_D_mmi5"
    else        local mmi5var "L1_D_mmi5"

    * MMI VII
    capture confirm variable L_D_mmi7
    if _rc == 0 local mmi7var "L_D_mmi7"
    else        local mmi7var "L1_D_mmi7"

    local ctrl_use "`ctrl_`tag''"

    * Baseline (MMI VI)
    capture quietly reghdfe conflict_any ``mmi6var'' `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_mmi6
        local b6_`tag'  = _b[``mmi6var'']
        local se6_`tag' = _se[``mmi6var'']
        local N6_`tag'  = e(N)
        di as text "  MMI VI: b=" %9.6f `b6_`tag'' "  se=" %8.6f `se6_`tag'' "  N=" `N6_`tag''
    }
    else {
        di as error "  Baseline MMI VI failed (rc=" _rc ")"
        eststo `tag'_mmi6
    }

    * MMI V
    capture quietly reghdfe conflict_any ``mmi5var'' `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_mmi5
        local b5_`tag'  = _b[``mmi5var'']
        local se5_`tag' = _se[``mmi5var'']
        local N5_`tag'  = e(N)
        di as text "  MMI V : b=" %9.6f `b5_`tag'' "  se=" %8.6f `se5_`tag'' "  N=" `N5_`tag''
    }
    else {
        di as error "  MMI V failed (rc=" _rc ")"
        eststo `tag'_mmi5
    }

    * MMI VII
    capture quietly reghdfe conflict_any ``mmi7var'' `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_mmi7
        local b7_`tag'  = _b[``mmi7var'']
        local se7_`tag' = _se[``mmi7var'']
        local N7_`tag'  = e(N)
        di as text "  MMI VII: b=" %9.6f `b7_`tag'' "  se=" %8.6f `se7_`tag'' "  N=" `N7_`tag''
    }
    else {
        di as error "  MMI VII failed (rc=" _rc ")"
        eststo `tag'_mmi7
    }
}

* Export: per-baseline tables
foreach tag of local b_tags {
    capture esttab `tag'_mmi5 `tag'_mmi6 `tag'_mmi7 ///
        using "5. output/tables/tab_robust_mmi_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("MMI$\geq$V" "MMI$\geq$VI (Baseline)" "MMI$\geq$VII") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$")) ///
        nonotes addnotes("`enote'")
    if _rc == 0 di as text "  Saved: tab_robust_mmi_`tag'.tex"
}

* Combined summary (manually extracted locals into display)
di as text _newline "  SUMMARY — Part 1: Alternative MMI Thresholds"
di as text "  Tag    | MMI V  (se)     | MMI VI (se)     | MMI VII (se)"
foreach tag of local b_tags {
    di as text "  `tag'  | " ///
        %8.5f `b5_`tag'' " (" %7.5f `se5_`tag'' ")  | " ///
        %8.5f `b6_`tag'' " (" %7.5f `se6_`tag'' ")  | " ///
        %8.5f `b7_`tag'' " (" %7.5f `se7_`tag'' ")"
}

********************************************************************************
* PART 2: PGA-Derived MMI Treatment
********************************************************************************
di as text _newline "============================================================"
di as text "PART 2: PGA-Derived MMI (Wald et al. 1999 conversion)"
di as text "============================================================"

eststo clear
foreach tag of local b_tags {
    di as text _newline "--- `tag' ---"
    use "`file_`tag''", clear
    keep if in_sample == 1

    local ctrl_use "`ctrl_`tag''"

    * PGA-derived: L_D_pga_mmi6 or L1_D_pga_mmi6
    capture confirm variable L_D_pga_mmi6
    if _rc == 0 local pgavar "L_D_pga_mmi6"
    else        local pgavar "L1_D_pga_mmi6"

    * Baseline MMI VI (ShakeMap)
    capture confirm variable L_D_mmi6
    if _rc == 0 local mmi6var "L_D_mmi6"
    else        local mmi6var "L1_D_mmi6"

    * ShakeMap MMI
    capture quietly reghdfe conflict_any ``mmi6var'' `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_shakemap
        local bsm_`tag'  = _b[``mmi6var'']
        local sesm_`tag' = _se[``mmi6var'']
        local Nsm_`tag'  = e(N)
        di as text "  ShakeMap MMI VI: b=" %9.6f `bsm_`tag'' "  se=" %8.6f `sesm_`tag'' "  N=" `Nsm_`tag''
    }
    else eststo `tag'_shakemap

    * PGA-derived MMI
    capture quietly reghdfe conflict_any ``pgavar'' `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_pga
        local bpga_`tag'  = _b[``pgavar'']
        local sepga_`tag' = _se[``pgavar'']
        local Npga_`tag'  = e(N)
        di as text "  PGA-MMI VI:      b=" %9.6f `bpga_`tag'' "  se=" %8.6f `sepga_`tag'' "  N=" `Npga_`tag''
    }
    else eststo `tag'_pga
}

foreach tag of local b_tags {
    capture esttab `tag'_shakemap `tag'_pga ///
        using "5. output/tables/tab_robust_pga_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("ShakeMap MMI" "PGA-derived MMI") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$")) ///
        nonotes addnotes("`enote'")
    if _rc == 0 di as text "  Saved: tab_robust_pga_`tag'.tex"
}

di as text _newline "  SUMMARY — Part 2: PGA vs ShakeMap"
di as text "  Tag    | ShakeMap (se)   | PGA-MMI (se)"
foreach tag of local b_tags {
    di as text "  `tag'  | " ///
        %8.5f `bsm_`tag'' " (" %7.5f `sesm_`tag'' ")  | " ///
        %8.5f `bpga_`tag'' " (" %7.5f `sepga_`tag'' ")"
}

********************************************************************************
* PART 3: Kabupaten-Level Clustering
********************************************************************************
di as text _newline "============================================================"
di as text "PART 3: Kabupaten-Level Clustering (region_id)"
di as text "============================================================"

eststo clear
foreach tag of local b_tags {
    di as text _newline "--- `tag' ---"
    use "`file_`tag''", clear
    keep if in_sample == 1

    local ctrl_use "`ctrl_`tag''"
    capture confirm variable L_D_mmi6
    if _rc == 0 local mmi6var "L_D_mmi6"
    else        local mmi6var "L1_D_mmi6"

    * Village cluster (baseline)
    capture quietly reghdfe conflict_any ``mmi6var'' `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_vclust
        local bvc_`tag'  = _b[``mmi6var'']
        local sevc_`tag' = _se[``mmi6var'']
        local Nvc_`tag'  = e(N)
        di as text "  Village cluster: b=" %9.6f `bvc_`tag'' "  se=" %8.6f `sevc_`tag''
    }
    else eststo `tag'_vclust

    * Kabupaten cluster (region_id)
    capture quietly reghdfe conflict_any ``mmi6var'' `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster region_id)
    if _rc == 0 {
        eststo `tag'_kclust
        local bkc_`tag'  = _b[``mmi6var'']
        local sekc_`tag' = _se[``mmi6var'']
        local Nkc_`tag'  = e(N)
        di as text "  Kab. cluster:    b=" %9.6f `bkc_`tag'' "  se=" %8.6f `sekc_`tag''
    }
    else {
        di as error "  Kabupaten cluster failed (rc=" _rc ")"
        eststo `tag'_kclust
    }
}

foreach tag of local b_tags {
    capture esttab `tag'_vclust `tag'_kclust ///
        using "5. output/tables/tab_robust_cluster_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("Village Cluster" "Kabupaten Cluster") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$")) ///
        nonotes addnotes("`enote' Baseline: village cluster. Alternative: kabupaten (region\_id).")
    if _rc == 0 di as text "  Saved: tab_robust_cluster_`tag'.tex"
}

di as text _newline "  SUMMARY — Part 3: Kabupaten Clustering"
di as text "  Tag    | Village SE      | Kabupaten SE"
foreach tag of local b_tags {
    di as text "  `tag'  | " ///
        %8.5f `bvc_`tag'' " (" %7.5f `sevc_`tag'' ")  | " ///
        %8.5f `bkc_`tag'' " (" %7.5f `sekc_`tag'' ")"
}

********************************************************************************
* PART 4: Conley Spatial HAC SEs (acreg)
* Run on nb2005 (PRIMARY) and b2003
********************************************************************************
di as text _newline "============================================================"
di as text "PART 4: Conley Spatial HAC SEs (acreg)"
di as text "============================================================"

capture which acreg
if _rc != 0 {
    di as error "  acreg not found — Part 4 SKIPPED"
}
else {
    * Load centroids
    import delimited "3. temp/village_centroids_2003.csv", ///
        clear varnames(1) stringcols(1)
    rename id_parent_2003 id_parent_2003_str
    destring id_parent_2003_str, gen(id_parent_2003_num) force
    keep id_parent_2003_str lat lon
    tempfile centroids
    save `centroids'
    di as text "  Centroids loaded: " _N " villages"

    foreach tag in nb2005 b2003 {
        di as text _newline "--- `tag' ---"
        use "`file_`tag''", clear
        keep if in_sample == 1

        local ctrl_use "`ctrl_`tag''"
        capture confirm variable L_D_mmi6
        if _rc == 0 local mmi6var "L_D_mmi6"
        else        local mmi6var "L1_D_mmi6"

        * Merge centroids on id_parent_2003
        merge m:1 id_parent_2003 using `centroids', ///
            keepusing(lat lon) nogen keep(master match)
        quietly count if missing(lat)
        di as text "  Missing centroid: " r(N) " obs"

        * Village cluster (baseline, for comparison)
        capture quietly reghdfe conflict_any ``mmi6var'' `ctrl_use', ///
            absorb(village_code year_podes) vce(cluster village_code)
        if _rc == 0 {
            eststo `tag'_vclust_c
            local bvc_c_`tag'  = _b[``mmi6var'']
            local sevc_c_`tag' = _se[``mmi6var'']
            di as text "  Village cluster: b=" %9.6f `bvc_c_`tag'' "  se=" %8.6f `sevc_c_`tag''
        }
        else eststo `tag'_vclust_c

        * acreg — Conley SEs, 100km cutoff, 3-period lag
        * First demean for FE (acreg works on residuals or supports pfe)
        di as text "  Running acreg (Conley 100km, 3-lag)..."
        capture noisily acreg conflict_any ``mmi6var'' `ctrl_use', ///
            lat(lat) lon(lon) dist(100) lag(3) ///
            pfe1(village_code) pfe2(year_podes)
        if _rc == 0 {
            eststo `tag'_conley
            local bcon_`tag'  = _b[``mmi6var'']
            local secon_`tag' = _se[``mmi6var'']
            local Ncon_`tag'  = e(N)
            di as text "  Conley 100km:    b=" %9.6f `bcon_`tag'' "  se=" %8.6f `secon_`tag'' "  N=" `Ncon_`tag''
        }
        else {
            di as error "  acreg failed (rc=" _rc ") — trying without lag"
            capture noisily acreg conflict_any ``mmi6var'' `ctrl_use', ///
                lat(lat) lon(lon) dist(100) ///
                pfe1(village_code) pfe2(year_podes)
            if _rc == 0 {
                eststo `tag'_conley
                local bcon_`tag'  = _b[``mmi6var'']
                local secon_`tag' = _se[``mmi6var'']
                local Ncon_`tag'  = e(N)
                di as text "  Conley 100km (no lag): b=" %9.6f `bcon_`tag'' "  se=" %8.6f `secon_`tag''
            }
            else {
                di as error "  acreg failed completely (rc=" _rc ")"
                eststo `tag'_conley
                local bcon_`tag' = .
                local secon_`tag' = .
            }
        }

        capture esttab `tag'_vclust_c `tag'_conley ///
            using "5. output/tables/tab_robust_conley_`tag'.tex", replace ///
            booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
            mtitles("Village Cluster" "Conley 100km") ///
            stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$")) ///
            nonotes addnotes("`enote' Conley: acreg, 100km bandwidth, 3-period lag.")
        if _rc == 0 di as text "  Saved: tab_robust_conley_`tag'.tex"
    }

    di as text _newline "  SUMMARY — Part 4: Conley SEs"
    di as text "  Tag    | Village SE      | Conley 100km"
    foreach tag in nb2005 b2003 {
        di as text "  `tag'  | " ///
            %8.5f `bvc_c_`tag'' " (" %7.5f `sevc_c_`tag'' ")  | " ///
            %8.5f `bcon_`tag'' " (" %7.5f `secon_`tag'' ")"
    }
}

********************************************************************************
* PART 5: ACLED Alternative Outcome (2018, 2021, 2024 waves)
********************************************************************************
di as text _newline "============================================================"
di as text "PART 5: ACLED Alternative Outcome"
di as text "============================================================"

* Load ACLED crosswalked data (id_parent_2003 + year)
use "3. temp/_acled_crosswalked.dta", clear
di "ACLED N: " _N
* Rename year to year_podes for merge
rename year year_podes
keep id_parent_2003 year_podes conflict_acled conflict_riots n_events
* We use contemporaneous: acled year = podes wave year (survey in May)
tempfile acled_merge
save `acled_merge'

eststo clear
foreach tag in nb2005 b2003 {
    di as text _newline "--- `tag' ---"
    use "`file_`tag''", clear
    keep if in_sample == 1
    keep if inlist(year_podes, 2018, 2021, 2024)

    local ctrl_use "`ctrl_`tag''"
    capture confirm variable L_D_mmi6
    if _rc == 0 local mmi6var "L_D_mmi6"
    else        local mmi6var "L1_D_mmi6"

    * Merge ACLED
    merge m:1 id_parent_2003 year_podes using `acled_merge', ///
        keepusing(conflict_acled n_events) nogen keep(master match)
    replace conflict_acled = 0 if missing(conflict_acled)

    quietly count if conflict_acled == 1
    di as text "  ACLED conflict events (2018+): " r(N)
    quietly count
    di as text "  Total obs: " r(N)

    * PODES conflict (baseline outcome)
    capture quietly reghdfe conflict_any ``mmi6var'' `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_podes_sub
        local bpd_`tag'  = _b[``mmi6var'']
        local sepd_`tag' = _se[``mmi6var'']
        local Npd_`tag'  = e(N)
        di as text "  PODES conflict (2018-2024): b=" %9.6f `bpd_`tag'' "  se=" %8.6f `sepd_`tag'' "  N=" `Npd_`tag''
    }
    else eststo `tag'_podes_sub

    * ACLED conflict (alternative outcome)
    capture quietly reghdfe conflict_acled ``mmi6var'' `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc == 0 {
        eststo `tag'_acled
        local bac_`tag'  = _b[``mmi6var'']
        local seac_`tag' = _se[``mmi6var'']
        local Nac_`tag'  = e(N)
        di as text "  ACLED conflict (2018-2024): b=" %9.6f `bac_`tag'' "  se=" %8.6f `seac_`tag'' "  N=" `Nac_`tag''
    }
    else {
        di as error "  ACLED regression failed (rc=" _rc ")"
        eststo `tag'_acled
        local bac_`tag' = .
        local seac_`tag' = .
    }

    capture esttab `tag'_podes_sub `tag'_acled ///
        using "5. output/tables/tab_robust_acled_`tag'.tex", replace ///
        booktabs label b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
        mtitles("PODES Conflict" "ACLED Conflict") ///
        stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R$^2$")) ///
        nonotes addnotes("`enote' Sample: in\_sample==1, waves 2018, 2021, 2024. ACLED: contemporaneous year.")
    if _rc == 0 di as text "  Saved: tab_robust_acled_`tag'.tex"
}

di as text _newline "  SUMMARY — Part 5: ACLED"
di as text "  Tag    | PODES (sub-sample) | ACLED (2018-2024)"
foreach tag in nb2005 b2003 {
    di as text "  `tag'  | " ///
        %8.5f `bpd_`tag'' " (" %7.5f `sepd_`tag'' ")  | " ///
        %8.5f `bac_`tag'' " (" %7.5f `seac_`tag'' ")"
}

********************************************************************************
* PART 6: Bacon Decomposition (nb2005 only — absorbing D_treat)
********************************************************************************
di as text _newline "============================================================"
di as text "PART 6: Bacon Decomposition (nb2005)"
di as text "============================================================"

capture which bacondecomp
if _rc != 0 {
    di as error "  bacondecomp not installed — Part 6 SKIPPED"
}
else {
    use "`file_nb2005'", clear
    keep if in_sample == 1

    * D_treat: absorbing staggered indicator
    * g_year: first year MMI >= VI (already in panel as exposure vars, reconstruct)
    * Reconstruct g_year from D_exposure vars if needed
    capture confirm variable g_year
    if _rc != 0 {
        * Try to derive: first year D_mmi6 ever = 1 for each village
        di as text "  Constructing g_year from D_exposure vars..."
        sort village_code year_podes
        * Use L1_D_mmi6 as exposure indicator per wave
        bysort village_code: gen _mmi6_cumsum = sum(L1_D_mmi6 != 0 & !missing(L1_D_mmi6))
        bysort village_code: gen _first_treat_wave = year_podes if _mmi6_cumsum == 1
        bysort village_code: egen g_year = min(_first_treat_wave)
        replace g_year = 0 if missing(g_year)
        drop _mmi6_cumsum _first_treat_wave
    }

    * D_treat
    gen byte D_treat = (year_podes >= g_year & g_year > 0)

    di as text "  Treatment distribution:"
    tab g_year if g_year > 0, missing

    di as text "  Running bacondecomp..."
    capture noisily bacondecomp conflict_any D_treat, ///
        ddetail stub(_bd) ddraw
    if _rc == 0 {
        di as text "  Bacon decomp complete. Exporting..."
        * Save decomp plot
        capture graph export "5. output/figures/fig_bacon_nb2005.pdf", ///
            replace as(pdf)
        if _rc == 0 di as text "  Saved: fig_bacon_nb2005.pdf"
        * Save decomp data
        capture save "3. temp/_bacon_decomp_nb2005.dta", replace
        if _rc == 0 di as text "  Saved: _bacon_decomp_nb2005.dta"
    }
    else {
        di as error "  bacondecomp failed (rc=" _rc ")"
    }
}

********************************************************************************
* PART 7: Consolidated Robustness Summary Table
********************************************************************************
di as text _newline "============================================================"
di as text "PART 7: Consolidated Summary Tables"
di as text "============================================================"

* Table: All specifications, nb2005 (PRIMARY)
di as text "  Writing tab_robust_summary_nb2005.tex..."
file open fh using "5. output/tables/tab_robust_summary_nb2005.tex", write replace
file write fh "\begin{table}[htbp]" _newline
file write fh "\centering" _newline
file write fh "\caption{Uji Robustness: Spesifikasi Alternatif (Baseline nb2005)}" _newline
file write fh "\label{tab:robust_nb2005}" _newline
file write fh "\footnotesize" _newline
file write fh "\begin{tabular}{lcccc}" _newline
file write fh "\toprule" _newline
file write fh " & \multicolumn{4}{c}{\textit{Variabel Dependen: Konflik Komunal}} \\" _newline
file write fh "\cmidrule(lr){2-5}" _newline
file write fh "Spesifikasi & $\hat{\beta}$ & SE & N & Catatan \\" _newline
file write fh "\midrule" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel A: Definisi Treatment Alternatif}} \\" _newline
* MMI VI baseline
local star6 = cond(`se6_nb2005' > 0 & !missing(`b6_nb2005'), ///
    cond(abs(`b6_nb2005'/`se6_nb2005') > 2.576, "***", ///
    cond(abs(`b6_nb2005'/`se6_nb2005') > 1.960, "**", ///
    cond(abs(`b6_nb2005'/`se6_nb2005') > 1.645, "*", ""))), "")
file write fh "MMI\$\geq\$VI (baseline) & " %6.4f (`b6_nb2005') "`star6'" ///
    " & (" %6.4f (`se6_nb2005') ") & " %9.0fc (`N6_nb2005') " & Dummy, 1-lag \\" _newline
* MMI V
local star5 = cond(`se5_nb2005' > 0 & !missing(`b5_nb2005'), ///
    cond(abs(`b5_nb2005'/`se5_nb2005') > 2.576, "***", ///
    cond(abs(`b5_nb2005'/`se5_nb2005') > 1.960, "**", ///
    cond(abs(`b5_nb2005'/`se5_nb2005') > 1.645, "*", ""))), "")
file write fh "MMI\$\geq\$V & " %6.4f (`b5_nb2005') "`star5'" ///
    " & (" %6.4f (`se5_nb2005') ") & " %9.0fc (`N5_nb2005') " & Threshold lebih rendah \\" _newline
* MMI VII
local star7 = cond(`se7_nb2005' > 0 & !missing(`b7_nb2005'), ///
    cond(abs(`b7_nb2005'/`se7_nb2005') > 2.576, "***", ///
    cond(abs(`b7_nb2005'/`se7_nb2005') > 1.960, "**", ///
    cond(abs(`b7_nb2005'/`se7_nb2005') > 1.645, "*", ""))), "")
file write fh "MMI\$\geq\$VII & " %6.4f (`b7_nb2005') "`star7'" ///
    " & (" %6.4f (`se7_nb2005') ") & " %9.0fc (`N7_nb2005') " & Threshold lebih tinggi \\" _newline
* PGA
local starpga = cond(`sepga_nb2005' > 0 & !missing(`bpga_nb2005'), ///
    cond(abs(`bpga_nb2005'/`sepga_nb2005') > 2.576, "***", ///
    cond(abs(`bpga_nb2005'/`sepga_nb2005') > 1.960, "**", ///
    cond(abs(`bpga_nb2005'/`sepga_nb2005') > 1.645, "*", ""))), "")
file write fh "PGA-derived MMI\$\geq\$VI & " %6.4f (`bpga_nb2005') "`starpga'" ///
    " & (" %6.4f (`sepga_nb2005') ") & " %9.0fc (`Npga_nb2005') " & Wald et al. (1999) \\" _newline
file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel B: Standard Error Alternatif}} \\" _newline
* Kabupaten cluster
local starkc = cond(`sekc_nb2005' > 0 & !missing(`bkc_nb2005'), ///
    cond(abs(`bkc_nb2005'/`sekc_nb2005') > 2.576, "***", ///
    cond(abs(`bkc_nb2005'/`sekc_nb2005') > 1.960, "**", ///
    cond(abs(`bkc_nb2005'/`sekc_nb2005') > 1.645, "*", ""))), "")
file write fh "Kabupaten cluster & " %6.4f (`bkc_nb2005') "`starkc'" ///
    " & (" %6.4f (`sekc_nb2005') ") & " %9.0fc (`Nkc_nb2005') " & region\_id \\" _newline
* Conley
local starcon = cond(`secon_nb2005' != . & `secon_nb2005' > 0, ///
    cond(abs(`bcon_nb2005'/`secon_nb2005') > 2.576, "***", ///
    cond(abs(`bcon_nb2005'/`secon_nb2005') > 1.960, "**", ///
    cond(abs(`bcon_nb2005'/`secon_nb2005') > 1.645, "*", ""))), "")
capture file write fh "Conley HAC (100km) & " %6.4f (`bcon_nb2005') "`starcon'" ///
    " & (" %6.4f (`secon_nb2005') ") & " %9.0fc (`Ncon_nb2005') " & acreg, 3-lag \\" _newline
file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel C: Outcome Alternatif}} \\" _newline
* ACLED
local starac = cond(`seac_nb2005' != . & `seac_nb2005' > 0, ///
    cond(abs(`bac_nb2005'/`seac_nb2005') > 2.576, "***", ///
    cond(abs(`bac_nb2005'/`seac_nb2005') > 1.960, "**", ///
    cond(abs(`bac_nb2005'/`seac_nb2005') > 1.645, "*", ""))), "")
capture file write fh "ACLED conflict (2018-2024) & " %6.4f (`bac_nb2005') "`starac'" ///
    " & (" %6.4f (`seac_nb2005') ") & " %9.0fc (`Nac_nb2005') " & Robustness outcome \\" _newline
file write fh "\midrule" _newline
file write fh "\multicolumn{5}{p{0.9\textwidth}}{\textit{Catatan:} Semua estimasi menggunakan TWFE dengan village dan year FE. Standar error dalam kurung. MMI = Modified Mercalli Intensity. PGA = Peak Ground Acceleration, dikonversi ke MMI menggunakan Wald et al. (1999). Sampel: zona KRB Menengah/Tinggi (\texttt{in\_sample}=1). * p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01} \\" _newline
file write fh "\bottomrule" _newline
file write fh "\end{tabular}" _newline
file write fh "\end{table}" _newline
file close fh
di as text "  Saved: tab_robust_summary_nb2005.tex"

* Cross-baseline robustness summary (all 4 baselines, key specs)
file open fh using "5. output/tables/tab_robust_crossbaseline.tex", write replace
file write fh "\begin{table}[htbp]" _newline
file write fh "\centering" _newline
file write fh "\caption{Robustness Lintas Baseline: MMI VI sebagai Treatment}" _newline
file write fh "\label{tab:robust_crossbaseline}" _newline
file write fh "\footnotesize" _newline
file write fh "\begin{tabular}{lcccc}" _newline
file write fh "\toprule" _newline
file write fh " & nb2005 & nb2008 & nb2011 & b2003 \\" _newline
file write fh " & (UTAMA) & & & \\" _newline
file write fh "\midrule" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel A: MMI Threshold Alternatif}} \\" _newline
file write fh "MMI\$\geq\$V & " %7.4f (`b5_nb2005') " & " %7.4f (`b5_nb2008') " & " %7.4f (`b5_nb2011') " & " %7.4f (`b5_b2003') " \\" _newline
file write fh " & (" %6.4f (`se5_nb2005') ") & (" %6.4f (`se5_nb2008') ") & (" %6.4f (`se5_nb2011') ") & (" %6.4f (`se5_b2003') ") \\" _newline
file write fh "MMI\$\geq\$VI (baseline) & " %7.4f (`b6_nb2005') " & " %7.4f (`b6_nb2008') " & " %7.4f (`b6_nb2011') " & " %7.4f (`b6_b2003') " \\" _newline
file write fh " & (" %6.4f (`se6_nb2005') ") & (" %6.4f (`se6_nb2008') ") & (" %6.4f (`se6_nb2011') ") & (" %6.4f (`se6_b2003') ") \\" _newline
file write fh "MMI\$\geq\$VII & " %7.4f (`b7_nb2005') " & " %7.4f (`b7_nb2008') " & " %7.4f (`b7_nb2011') " & " %7.4f (`b7_b2003') " \\" _newline
file write fh " & (" %6.4f (`se7_nb2005') ") & (" %6.4f (`se7_nb2008') ") & (" %6.4f (`se7_nb2011') ") & (" %6.4f (`se7_b2003') ") \\" _newline
file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel B: PGA-Derived MMI}} \\" _newline
file write fh "PGA MMI\$\geq\$VI & " %7.4f (`bpga_nb2005') " & " %7.4f (`bpga_nb2008') " & " %7.4f (`bpga_nb2011') " & " %7.4f (`bpga_b2003') " \\" _newline
file write fh " & (" %6.4f (`sepga_nb2005') ") & (" %6.4f (`sepga_nb2008') ") & (" %6.4f (`sepga_nb2011') ") & (" %6.4f (`sepga_b2003') ") \\" _newline
file write fh "\addlinespace" _newline
file write fh "\multicolumn{5}{l}{\textit{Panel C: Kabupaten Clustering}} \\" _newline
file write fh "MMI\$\geq\$VI (kab. SE) & " %7.4f (`bkc_nb2005') " & " %7.4f (`bkc_nb2008') " & " %7.4f (`bkc_nb2011') " & " %7.4f (`bkc_b2003') " \\" _newline
file write fh " & (" %6.4f (`sekc_nb2005') ") & (" %6.4f (`sekc_nb2008') ") & (" %6.4f (`sekc_nb2011') ") & (" %6.4f (`sekc_b2003') ") \\" _newline
file write fh "\midrule" _newline
file write fh "N (village cluster) & " %9.0fc (`N6_nb2005') " & " %9.0fc (`N6_nb2008') " & " %9.0fc (`N6_nb2011') " & " %9.0fc (`N6_b2003') " \\" _newline
file write fh "\midrule" _newline
file write fh "\multicolumn{5}{p{0.9\textwidth}}{\textit{Catatan:} Semua estimasi TWFE LPM dengan village dan year FE. SE dalam kurung, clustered di level desa kecuali Panel C. * p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01} \\" _newline
file write fh "\bottomrule" _newline
file write fh "\end{tabular}" _newline
file write fh "\end{table}" _newline
file close fh
di as text "  Saved: tab_robust_crossbaseline.tex"

di as text _newline "08_robustness.do  DONE  $S_DATE  $S_TIME"
log close
