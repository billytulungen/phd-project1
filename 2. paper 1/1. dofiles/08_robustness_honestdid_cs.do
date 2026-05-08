********************************************************************************
* 08_robustness_honestdid_cs.do
* HonestDiD sensitivity analysis (Rambachan & Roth 2023) — CS(2021)-aligned
*
* Approach:
*   Uses g_year (first calendar year with MMI≥VI, the CS2021 treatment timing)
*   to define PODES-wave event time, then runs TWFE event study regression,
*   then applies honestdid. This matches the treatment definition in CS(2021)
*   (07_analysis_staggered.do) rather than the L3_D_mmi6 lagged indicator.
*
*   Note: honestdid cannot directly consume csdid+estat event output because
*   that version stores group×time ATTs (150 columns), not relative-time ATTs.
*   The g_year approach here gives event-time ATTs directly usable by honestdid.
*
* Output:
*   5. output/figures/fig_honestdid_{rm,sd}_cs_{nb2005,nb2008,nb2011,b2003}.{pdf,png}
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_honestdid_cs.log", replace text

di as text _dup(60) "="
di as text "08_robustness_honestdid_cs.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

capture mkdir "5. output/figures"

capture which honestdid
if _rc != 0 {
    di as error "  honestdid not found."
    di as text "  Install: net install honestdid, from(...)"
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

local ctrl_nb2005 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2008 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2011 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_b2003  "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_police L_n_puskesmas"


********************************************************************************
* PART 0: Construct g_year (same as 07_analysis_staggered.do)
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
di as text "  Villages ever treated: " r(N)

tempfile _g_year_file
save `_g_year_file'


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

    use "`bfile'", clear
    keep if in_sample == 1

    * Merge first-treatment year (CS2021 treatment timing definition)
    merge m:1 id_parent_2003 using `_g_year_file', ///
        nogen keepusing(g_year) keep(master match)
    replace g_year = 0 if missing(g_year)

    * Check available controls
    local ctrl_raw "`ctrl_`tag''"
    local ctrl_use ""
    foreach v of local ctrl_raw {
        capture confirm variable `v'
        if _rc == 0 local ctrl_use "`ctrl_use' `v'"
    }

    quietly count
    local N_tot = r(N)
    di as text "  N (in_sample): " `N_tot'
    quietly count if g_year == 0
    di as text "  Never-treated obs: " r(N)
    quietly count if g_year > 0
    di as text "  Ever-treated obs:  " r(N)

    * ── Ordinal wave number ───────────────────────────────────────────────────
    bysort village_code (year_podes): gen byte wave_num = _n

    * ── First treated PODES wave: first wave where year_podes >= g_year ───────
    gen byte _in_tw = (year_podes >= g_year & g_year > 0)
    gen int  _fw_yr = year_podes if _in_tw
    bysort village_code: egen int fw_podes_yr = min(_fw_yr)
    drop _in_tw _fw_yr

    gen int _fw_wnum = wave_num if year_podes == fw_podes_yr & !missing(fw_podes_yr)
    bysort village_code: egen int fwn = min(_fw_wnum)
    replace fwn = 9999 if missing(fwn) | g_year == 0   // never-treated
    drop _fw_wnum fw_podes_yr

    * ── Event time dummies (relative to first treated PODES wave) ────────────
    gen int k = wave_num - fwn if fwn != 9999
    replace k = -3 if !missing(k) & k < -3
    replace k =  4 if !missing(k) & k >  4

    gen byte km3 = (k == -3) & !missing(k)
    gen byte km2 = (k == -2) & !missing(k)
    gen byte kp0 = (k ==  0) & !missing(k)
    gen byte kp1 = (k ==  1) & !missing(k)
    gen byte kp2 = (k ==  2) & !missing(k)
    gen byte kp3 = (k ==  3) & !missing(k)
    gen byte kp4 = (k ==  4) & !missing(k)

    * Diagnostics
    di as text "  Event time distribution (treated villages):"
    tab k if fwn != 9999 & !missing(k), missing

    * ── Event study regression (TWFE with g_year-based event time) ───────────
    * k=-1 is reference; never-treated (k=.) serve as control group
    di as text _newline "  Running TWFE event study (g_year-aligned)..."
    qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)

    di as text "  Event study estimates (CS2021-aligned):"
    di as text "  Pre:  km3=" %7.4f _b[km3] "  km2=" %7.4f _b[km2]
    di as text "  Post: kp0=" %7.4f _b[kp0] "  kp1=" %7.4f _b[kp1]
    di as text "  Standard 95% CI [kp0]: [" ///
        %7.4f (_b[kp0] - 1.96*_se[kp0]) ", " %7.4f (_b[kp0] + 1.96*_se[kp0]) "]"

    * ── HonestDiD: DeltaRM (Relative Magnitudes) ─────────────────────────────
    di as text _newline "  --- DeltaRM (Relative Magnitudes) ---"
    capture honestdid, pre(1/2) post(3/7) ///
        delta(rm) mvec(0(0.25)2) alpha(0.05) ///
        coefplot ///
        xtitle("M-bar (relative magnitude bound)", size(small)) ///
        ytitle("95% Robust CI: P(Conflict)", size(small)) ///
        title("DeltaRM — CS(2021) treatment timing — `tag'", size(medsmall)) ///
        note("Rambachan & Roth (2023). Event time from g\_year (first MMI{superscript:≥}VI).", size(vsmall)) ///
        yline(0, lcolor(black) lwidth(thin)) ///
        graphregion(color(white)) bgcolor(white)

    if !_rc {
        graph export "5. output/figures/fig_honestdid_rm_cs_`tag'.pdf", replace
        graph export "5. output/figures/fig_honestdid_rm_cs_`tag'.png", replace width(1600)
        di as text "  Exported: fig_honestdid_rm_cs_`tag'.pdf/png"
    }
    else {
        di as error "  DeltaRM failed (rc=" _rc ")"
    }

    * ── HonestDiD: DeltaSD (Smoothness Deviation) ────────────────────────────
    di as text _newline "  --- DeltaSD (Smoothness Deviation, FLCI) ---"
    capture honestdid, pre(1/2) post(3/7) ///
        delta(sd) mvec(0(0.01)0.05) alpha(0.05) ///
        coefplot ///
        xtitle("M (max slope change)", size(small)) ///
        ytitle("95% Robust CI: P(Conflict)", size(small)) ///
        title("DeltaSD — CS(2021) treatment timing — `tag'", size(medsmall)) ///
        note("Rambachan & Roth (2023). Event time from g\_year (first MMI{superscript:≥}VI).", size(vsmall)) ///
        yline(0, lcolor(black) lwidth(thin)) ///
        graphregion(color(white)) bgcolor(white)

    if !_rc {
        graph export "5. output/figures/fig_honestdid_sd_cs_`tag'.pdf", replace
        graph export "5. output/figures/fig_honestdid_sd_cs_`tag'.png", replace width(1600)
        di as text "  Exported: fig_honestdid_sd_cs_`tag'.pdf/png"
    }
    else {
        di as error "  DeltaSD failed (rc=" _rc ")"
    }

    drop wave_num fwn k km3 km2 kp0 kp1 kp2 kp3 kp4

}   // end foreach tag


di as text _newline _dup(60) "="
di as text "08_robustness_honestdid_cs.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "Outputs: fig_honestdid_{rm,sd}_cs_{nb2005,nb2008,nb2011,b2003}.{pdf,png}"

log close
