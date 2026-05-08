********************************************************************************
* 08_robustness_honestdid_cs.do
* HonestDiD sensitivity analysis after Callaway & Sant'Anna (2021)
* Rambachan & Roth (2023) — DeltaRM and DeltaSD
*
* Workflow: csdid → estat event → honestdid
* Identifies pre/post split from e(b) column names after estat event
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

* ── Package checks ───────────────────────────────────────────────────────────
capture which csdid
if _rc != 0 {
    di as error "  csdid not found. Install from SSC: ssc install csdid"
    exit 1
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

local ctrl_nb2005 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2008 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2011 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_b2003  "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_police L_n_puskesmas"


********************************************************************************
* PART 0: Construct g_year (same logic as 07_analysis_staggered.do)
********************************************************************************
di as text _newline "--- Part 0: Constructing g_year ---"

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
di as text "  Villages ever treated (D_mmi6==1): " r(N)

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

    * Merge first-treatment year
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

    * ── Step 1: Run csdid ────────────────────────────────────────────────────
    di as text _newline "  Running csdid (method=dripw, reps=500, notyet)..."
    set seed 42
    capture noisily csdid conflict_any `ctrl_use', ///
        ivar(village_code) time(year_podes) gvar(g_year) ///
        method(dripw) reps(500) rseed(42) notyet

    if _rc != 0 {
        di as text "  dripw failed — trying drimp fallback..."
        capture noisily csdid conflict_any `ctrl_use', ///
            ivar(village_code) time(year_podes) gvar(g_year) ///
            method(drimp) reps(200) rseed(42) notyet
        if _rc != 0 {
            di as error "  csdid failed with both methods — skipping `tag'"
            continue
        }
    }

    * ── Step 2: Event study ──────────────────────────────────────────────────
    di as text _newline "  Running estat event..."
    capture estat event
    if _rc != 0 {
        di as error "  estat event failed (rc=" _rc ") — skipping honestdid for `tag'"
        continue
    }

    * ── Step 3: Parse e(b) to identify pre/post split ────────────────────────
    matrix _B_cs = e(b)
    matrix _V_cs = e(V)
    local N_cs = colsof(_B_cs)

    * Column names from csdid estat event are typically: Tm3 Tm2 Tp0 Tp1 Tp2 ...
    * (Tm = negative relative time, Tp = positive/zero relative time)
    * t_-1 is excluded (reference period)
    local cnames_cs : colnames _B_cs
    di as text "  e(b) column names: `cnames_cs'"
    di as text "  Total coefficients in event study: `N_cs'"

    local n_pre_cs = 0
    foreach cn of local cnames_cs {
        local _is_pre = 0
        * Pattern 1: "Tm1", "Tm2", "Tm3" etc. (most common in recent csdid)
        if regexm("`cn'", "^[Tt]m[1-9]") local _is_pre = 1
        * Pattern 2: "t_-1", "t_-2" explicit negative
        if regexm("`cn'", "^t_-[1-9]") local _is_pre = 1
        * Pattern 3: column name contains "pre" (some csdid versions)
        if regexm(lower("`cn'"), "^pre[0-9]") local _is_pre = 1
        * Pattern 4: negative number in name
        if regexm("`cn'", "^[-][0-9]") local _is_pre = 1
        if `_is_pre' local n_pre_cs = `n_pre_cs' + 1
    }

    local n_post_cs = `N_cs' - `n_pre_cs'
    di as text "  Pre-periods identified: `n_pre_cs'"
    di as text "  Post-periods identified: `n_post_cs'"

    if `n_pre_cs' < 1 {
        di as text "  WARNING: No pre-periods identified from column names."
        di as text "  Attempting heuristic: assuming first half = pre, rest = post..."
        local n_pre_cs = max(1, int(`N_cs'/2))
        local n_post_cs = `N_cs' - `n_pre_cs'
        di as text "  Heuristic: n_pre=`n_pre_cs', n_post=`n_post_cs'"
    }

    if `n_post_cs' < 1 {
        di as text "  WARNING: No post-periods — skipping honestdid for `tag'"
        continue
    }

    local pre_spec  "1/`n_pre_cs'"
    local post_spec "`=`n_pre_cs'+1'/`N_cs'"
    di as text "  honestdid spec: pre(`pre_spec') post(`post_spec')"

    * 95% standard CI for reference
    local _b_cs  = _B_cs[1, `=`n_pre_cs'+1']   // coefficient at t=0 (first post)
    local _se_cs = sqrt(_V_cs[`=`n_pre_cs'+1', `=`n_pre_cs'+1''])
    di as text "  CS ATT at t=0: b=" %7.4f `_b_cs' "  SE=" %7.4f `_se_cs'
    di as text "  Standard 95% CI: [" %7.4f (`_b_cs' - 1.96*`_se_cs') ", " %7.4f (`_b_cs' + 1.96*`_se_cs') "]"

    * ── Step 4: HonestDiD — DeltaRM (Relative Magnitudes) ───────────────────
    di as text _newline "  --- DeltaRM (Relative Magnitudes) ---"
    capture honestdid, pre(`pre_spec') post(`post_spec') ///
        delta(rm) mvec(0(0.25)2) alpha(0.05) ///
        coefplot ///
        xtitle("M-bar (relative magnitude bound)", size(small)) ///
        ytitle("95% Robust CI: P(Conflict)", size(small)) ///
        title("DeltaRM CS(2021) — `tag'", size(medsmall)) ///
        note("Rambachan & Roth (2023). CS(2021), dripw, notyet.", size(vsmall)) ///
        yline(0, lcolor(black) lwidth(thin)) ///
        graphregion(color(white)) bgcolor(white)

    if !_rc {
        graph export "5. output/figures/fig_honestdid_rm_cs_`tag'.pdf", replace
        graph export "5. output/figures/fig_honestdid_rm_cs_`tag'.png", replace width(1600)
        di as text "  Exported: fig_honestdid_rm_cs_`tag'.pdf/png"
    }
    else {
        di as error "  honestdid DeltaRM failed (rc=" _rc ") — trying with smaller mvec..."
        capture honestdid, pre(`pre_spec') post(`post_spec') ///
            delta(rm) mvec(0(0.5)2) alpha(0.05) coefplot ///
            xtitle("M-bar", size(small)) ytitle("95% Robust CI", size(small)) ///
            title("DeltaRM CS(2021) — `tag'", size(medsmall)) ///
            yline(0, lcolor(black)) graphregion(color(white))
        if !_rc {
            graph export "5. output/figures/fig_honestdid_rm_cs_`tag'.pdf", replace
            di as text "  Exported (coarse mvec): fig_honestdid_rm_cs_`tag'.pdf"
        }
        else di as error "  DeltaRM still failed — skipped for `tag'"
    }

    * ── Step 5: HonestDiD — DeltaSD (Smoothness Deviation, FLCI) ────────────
    di as text _newline "  --- DeltaSD (Smoothness Deviation, FLCI) ---"
    capture honestdid, pre(`pre_spec') post(`post_spec') ///
        delta(sd) mvec(0(0.01)0.05) alpha(0.05) ///
        coefplot ///
        xtitle("M (max slope change)", size(small)) ///
        ytitle("95% Robust CI: P(Conflict)", size(small)) ///
        title("DeltaSD CS(2021) — `tag'", size(medsmall)) ///
        note("Rambachan & Roth (2023). CS(2021), dripw, notyet.", size(vsmall)) ///
        yline(0, lcolor(black) lwidth(thin)) ///
        graphregion(color(white)) bgcolor(white)

    if !_rc {
        graph export "5. output/figures/fig_honestdid_sd_cs_`tag'.pdf", replace
        graph export "5. output/figures/fig_honestdid_sd_cs_`tag'.png", replace width(1600)
        di as text "  Exported: fig_honestdid_sd_cs_`tag'.pdf/png"
    }
    else {
        di as error "  honestdid DeltaSD failed (rc=" _rc ")"
    }

}   // end foreach tag


di as text _newline _dup(60) "="
di as text "08_robustness_honestdid_cs.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "Outputs:"
di as text "  fig_honestdid_{rm,sd}_cs_{nb2005,nb2008,nb2011,b2003}.{pdf,png}"

log close
