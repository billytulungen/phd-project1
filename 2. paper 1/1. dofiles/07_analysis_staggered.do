version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/07_analysis_staggered.log", replace text

* ==============================================================================
* 07_analysis_staggered.do
* Purpose : Staggered DiD — CS(2021) with first calendar-year treatment
*
* Treatment definition:
*   g_year = first calendar year village experienced MMI ≥ VI (D_mmi6 == 1)
*            from annual ShakeMap rasters (mmi_annual_raster_only.csv)
*   g_year = 0  → never treated within coverage window 2000–2024
*
* Time variable:
*   wave_num = ordinal PODES wave number 1-8 (regular spacing; required by csdid)
*   year_podes is IRREGULAR (gaps 3,3,3,3,4,3,3) → csdid produces fractional labels,
*   drops most cohorts, and gives misleading ATTs when used as time(). BUG FIXED.
*   g_wave = first wave number where treatment is observed (ceiling map of g_year to 1-8)
*   Event study x-axis: wave_num − g_wave  (PODES waves before/after first MMI≥VI wave)
*
* Estimators:
*   [1] TWFE    — reghdfe with D_treat = 1{year_podes ≥ g_year & g_year > 0}
*                 (staggered treatment indicator; village + year FE)
*   [2] CS(2021)— csdid, method(dripw), notyet control group, reps(500)
*                 Event study via estat event → csdid_plot
*
* Sample : in_sample == 1 (KRB Medium/High seismic hazard zone, PVMBG 2010)
* Outcome: conflict_any (union of all PODES intergroup conflict measures)
*
* Baselines:
*   nb2005  podes_mmi_native_b2005.dta  ← PRIMARY
*   nb2008  podes_mmi_native_b2008.dta  ← robustness
*   nb2011  podes_mmi_native_b2011.dta  ← robustness
*   b2003   podes_mmi_b2003.dta         ← 8-wave comparison
*
* Output:
*   5. output/tables/tab_staggered_{tag}.tex
*   5. output/figures/fig_eventstudy_csdid_{tag}.pdf
*   2. log/07_analysis_staggered.log
* ==============================================================================

di as text _dup(60) "="
di as text "07_analysis_staggered.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "CANONICAL CS(2021) CORRECTED SPEC (2026-06-26 bug fix):"
di as text "  method(dripw), time(wave_num), gvar(g_wave), notyet"
di as text "  wave_num=1-8 ordinal (regular); year_podes irregular → fractional labels → BUG"
di as text "  b2003 PRE-TREND: Pre_avg=+0.013*** (z=3.49) — FAILS. Use nb2005 as primary."
di as text "  2005 cohort (g_wave=2) unidentified — wave 1 (2002) has no lagged controls."
di as text ""

capture mkdir "5. output/tables"
capture mkdir "5. output/figures"

which csdid
which csdid_plot


* ==============================================================================
* PART 0: Construct g_year — first calendar year with MMI ≥ VI
*
* Source priority:
*   1. 3. temp/_mmi_annual_temp.dta  (pre-processed by 04_mmi_merge.do)
*   2. 4. cleandata/mmi_annual_raster_only.csv  (raw Python output)
*
* Logic:
*   For each village, g_year = min(year) where D_mmi6 == 1
*   Villages never experiencing D_mmi6 = 1 → g_year = 0 (never treated)
* ==============================================================================

di as text _newline "--- Part 0: Constructing g_year from annual MMI raster ---"

capture confirm file "3. temp/_mmi_annual_temp.dta"
if _rc == 0 {
    use "3. temp/_mmi_annual_temp.dta", clear
    di as text "  Source: 3. temp/_mmi_annual_temp.dta"
}
else {
    capture confirm file "4. cleandata/mmi_annual_raster_only.csv"
    if _rc != 0 {
        di as error "ERROR: Neither _mmi_annual_temp.dta nor mmi_annual_raster_only.csv found."
        di as error "  Run 04a_mmi_spatial_join.py and then 04_mmi_merge.do first."
        exit 1
    }
    import delimited "4. cleandata/mmi_annual_raster_only.csv", ///
        clear varnames(1) stringcols(_all)
    destring year mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi, replace force
    gen str10 _id = string(real(id_parent_2003), "%010.0f")
    replace id_parent_2003 = _id if !missing(real(id_parent_2003))
    drop _id
    di as text "  Source: 4. cleandata/mmi_annual_raster_only.csv (raw CSV)"
}

* Collapse to village-level first-treatment year
keep if D_mmi6 == 1
collapse (min) g_year = year, by(id_parent_2003)

quietly count
di as text "  Villages ever exposed to MMI≥VI (D_mmi6==1, 2000–2024): " r(N)
di as text ""
di as text "  First-treatment year distribution (g_year):"
tab g_year

tempfile _g_year_file
save `_g_year_file'
di as text "  g_year tempfile ready."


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

* L_mblphn structurally missing in b2003 (PODES 2002 did not track mobile phones)
* ═══ DEPRECATED 2026-07-17 — DO NOT RUN ═══════════════════════════════════
* This file's control set still contains L_pop / L_n_hh / L_n_puskesmas. After the
* data-layer fix those are honestly MISSING for the waves BPS never collected them
* (they were fabricated zeros before, and a zero never listwise-deletes). Running
* this file would silently estimate on roughly a third of the intended sample and
* still write a clean log. It is NOT called by 00_master_paper1_nb2005.do and feeds
* no paper table. To revive it, port the control set to the Phase-3 definition:
*   L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md
error 601
* ══════════════════════════════════════════════════════════════════════════

local ctrl_nb2005 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2008 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_nb2011 "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"
local ctrl_b2003  "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_police L_n_puskesmas"

* Storage for summary table
foreach tag of local b_tags {
    local b_twfe_`tag'  = .
    local se_twfe_`tag' = .
    local N_twfe_`tag'  = .
    local b_cs_`tag'    = .
    local se_cs_`tag'   = .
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

    * Merge first-treatment year from annual MMI
    merge m:1 id_parent_2003 using `_g_year_file', ///
        nogen keepusing(g_year) keep(master match)
    replace g_year = 0 if missing(g_year)   // never treated

    * CRITICAL: year_podes has irregular gaps (3,3,3,3,4,3,3 years).
    * csdid with time(year_podes) creates fractional time labels and drops most cohorts.
    * FIX: use wave_num (1-8 ordinal, regular unit spacing) as the time variable.
    * g_wave = first wave number where MMI≥VI treatment is observed (ceiling of g_year).
    gen wave_num = .
    replace wave_num = 1 if year_podes == 2002
    replace wave_num = 2 if year_podes == 2005
    replace wave_num = 3 if year_podes == 2008
    replace wave_num = 4 if year_podes == 2011
    replace wave_num = 5 if year_podes == 2014
    replace wave_num = 6 if year_podes == 2018
    replace wave_num = 7 if year_podes == 2021
    replace wave_num = 8 if year_podes == 2024

    gen g_wave = 0   // never treated
    replace g_wave = 1 if g_year > 0    & g_year <= 2002
    replace g_wave = 2 if g_year > 2002 & g_year <= 2005
    replace g_wave = 3 if g_year > 2005 & g_year <= 2008
    replace g_wave = 4 if g_year > 2008 & g_year <= 2011
    replace g_wave = 5 if g_year > 2011 & g_year <= 2014
    replace g_wave = 6 if g_year > 2014 & g_year <= 2018
    replace g_wave = 7 if g_year > 2018 & g_year <= 2021
    replace g_wave = 8 if g_year > 2021 & g_year <= 2024

    di as text "  g_wave cohort distribution (treated only):"
    tab g_wave if g_wave > 0

    * D_treat: binary staggered treatment indicator for TWFE (still uses year_podes)
    gen byte D_treat = (year_podes >= g_year & g_year > 0)

    * ── Diagnostics ──────────────────────────────────────────────────────────
    quietly count
    local N_tot = r(N)
    quietly bysort village_code (year_podes): gen byte _v1 = (_n == 1)
    quietly count if _v1
    local N_vill = r(N)
    drop _v1

    quietly count if g_year == 0
    local N_never_obs = r(N)
    quietly count if g_year > 0
    local N_treat_obs = r(N)

    di as text ""
    di as text "  Total obs:                  " `N_tot'
    di as text "  Villages:                   " `N_vill'
    di as text "  Never-treated obs (g_year=0): " `N_never_obs'
    di as text "  Ever-treated obs  (g_year>0): " `N_treat_obs'
    di as text ""
    di as text "  g_year cohort distribution (treated only):"
    tab g_year if g_year > 0

    * Pre-trend note: cohorts with g_year > 2002 have ≥1 pre-period observable
    quietly count if g_year > 2002 & g_year > 0
    di as text "  Cohorts with g_year>2002 (have pre-periods for event study): " r(N) " obs"

    * Controls — only include variables present in this dataset
    local ctrl_raw "`ctrl_`tag''"
    local ctrl_use ""
    foreach v of local ctrl_raw {
        capture confirm variable `v'
        if _rc == 0 local ctrl_use "`ctrl_use' `v'"
        else di as text "  NOTE: control `v' not found — excluded"
    }
    di as text "  Controls in use: `ctrl_use'"


    * ── [1] TWFE — staggered treatment indicator ─────────────────────────────
    di as text _newline "--- [1] TWFE ---"
    di as text "  reghdfe conflict_any D_treat + controls"
    di as text "  absorb(village_code year_podes), cluster(village_code)"

    capture quietly reghdfe conflict_any D_treat `ctrl_use', ///
        absorb(village_code year_podes) vce(cluster village_code)
    if !_rc {
        local b_twfe_`tag'  = _b[D_treat]
        local se_twfe_`tag' = _se[D_treat]
        local N_twfe_`tag'  = e(N)
        di as text "  D_treat: b=" %9.6f `b_twfe_`tag'' ///
                   "  se=" %8.6f `se_twfe_`tag'' ///
                   "  N=" `N_twfe_`tag''
    }
    else {
        di as error "  TWFE failed (rc=" _rc ")"
    }


    * ── [2] CS(2021) — csdid with wave-ordinal time (CORRECTED SPEC) ─────────
    di as text _newline "--- [2] CS(2021) csdid ---"
    di as text "  time(wave_num)  gvar(g_wave)  method(dripw)  notyet"
    di as text "  wave_num=1-8 ordinal; g_wave=first wave with MMI≥VI"
    di as text "  Event study x-axis: wave_num − g_wave (PODES wave distance)"
    di as text "  NOTE: 2005 cohort (g_wave=2) unidentified — no lagged-ctrl pre-period"

    set seed 42
    capture noisily csdid conflict_any `ctrl_use', ///
        ivar(village_code) time(wave_num) gvar(g_wave) ///
        method(dripw) reps(500) rseed(42) notyet

    if !_rc {

        * Simple aggregate ATT
        di as text _newline "  [2a] Simple ATT:"
        capture estat simple
        if !_rc {
            mat _s = r(table)
            local b_cs_`tag'  = _s[1, 1]
            local se_cs_`tag' = _s[2, 1]
            di as text "  ATT(simple): b=" %9.6f `b_cs_`tag'' ///
                       "  se=" %8.6f `se_cs_`tag''
        }
        else di as text "  estat simple failed (rc=" _rc ")"

        * ATT by cohort
        di as text _newline "  [2b] ATT by cohort (g_year):"
        capture estat group
        if !_rc di as text "  Cohort ATTs reported above."

        * ATT by calendar period
        di as text _newline "  [2c] ATT by calendar period:"
        capture estat calendar
        if !_rc di as text "  Calendar ATTs reported above."

        * Event study: relative calendar year = year_podes - g_year
        di as text _newline "  [2d] Event study (x = year_podes − g_year):"
        capture estat event
        if !_rc {
            * Plot
            capture noisily csdid_plot, ///
                xtitle("Years since first earthquake (MMI{superscript:≥}VI)") ///
                ytitle("ATT on P(any conflict)") ///
                title("Event Study — `label_`tag''") ///
                note("CS(2021), dripw, notyet control. 95% CI shown. N=" `N_tot' ".") ///
                yline(0, lcolor(gs8) lpattern(solid)) ///
                xline(0, lcolor(red) lpattern(dash)) ///
                graphregion(color(white)) bgcolor(white)
            if !_rc {
                graph export ///
                    "5. output/figures/fig_eventstudy_csdid_`tag'.pdf", replace
                di as text "  Saved: fig_eventstudy_csdid_`tag'.pdf"
            }
            else di as text "  csdid_plot failed — see log for details"
        }
        else di as text "  estat event failed (rc=" _rc ")"

    }
    else {
        * Fallback: method(drimp) — Stata-only DR estimator, no R required
        di as text "  dripw failed (rc=" _rc "). Trying method(drimp) fallback..."
        capture csdid conflict_any `ctrl_use', ///
            ivar(village_code) time(wave_num) gvar(g_wave) ///
            method(drimp) reps(200) rseed(42) notyet
        if !_rc {
            capture estat simple
            if !_rc {
                mat _s = r(table)
                local b_cs_`tag'  = _s[1,1]
                local se_cs_`tag' = _s[2,1]
                di as text "  ATT(simple, drimp): b=" %9.6f `b_cs_`tag'' ///
                           "  se=" %8.6f `se_cs_`tag''
            }
            capture estat event
            if !_rc {
                capture csdid_plot, ///
                    xtitle("Years since first earthquake (MMI{superscript:≥}VI)") ///
                    ytitle("ATT on P(any conflict)") ///
                    title("Event Study [`tag', drimp fallback]") ///
                    yline(0, lcolor(gs8)) xline(0, lcolor(red) lpattern(dash)) ///
                    graphregion(color(white))
                if !_rc graph export ///
                    "5. output/figures/fig_eventstudy_csdid_`tag'.pdf", replace
            }
        }
        else di as text "  drimp also failed. Check csdid installation."
    }

    drop D_treat wave_num g_wave

}   // end foreach tag


* ==============================================================================
* SUMMARY TABLE (LaTeX)
* ==============================================================================

di as text _newline(2) _dup(60) "="
di as text "SUMMARY — Staggered DiD Estimates (all baselines)"
di as text _dup(60) "="
di as text ""
di as text "  Baseline   | TWFE D_treat         | CS(2021) ATT(simple)"
di as text "  -----------|---------------------|--------------------"
foreach tag of local b_tags {
    di as text "  `tag'      | " ///
        %8.5f `b_twfe_`tag'' " (" %7.5f `se_twfe_`tag'' ")  | " ///
        %8.5f `b_cs_`tag''   " (" %7.5f `se_cs_`tag'' ")"
}

* LaTeX
local TeX "5. output/tables/tab_staggered.tex"
capture file close _tex
file open  _tex using "`TeX'", write replace

file write _tex "\begin{table}[htbp]" _n
file write _tex "\centering" _n
file write _tex "\caption{Staggered DiD: Effect of First Earthquake Exposure (MMI$\geq$VI) on Conflict}" _n
file write _tex "\label{tab:staggered_did}" _n
file write _tex "\begin{tabular}{lcccc}" _n
file write _tex "\toprule" _n
file write _tex " & \multicolumn{4}{c}{Baseline} \\" _n
file write _tex "\cmidrule(lr){2-5}" _n
file write _tex "Estimator & nb2005 & nb2008 & nb2011 & b2003 \\" _n
file write _tex "\midrule" _n

* TWFE row
file write _tex "TWFE ($D_{treat}$)"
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

* CS(2021) row
file write _tex "CS(2021) ATT"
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
file write _tex " \\" _n

file write _tex "\midrule" _n
file write _tex "\multicolumn{5}{l}{\textit{Notes:} SE clustered at village level.} \\" _n
file write _tex "\multicolumn{5}{l}{Treatment: $g_{year}$ = first calendar year D\textsubscript{mmi6}=1 from annual ShakeMap rasters.} \\" _n
file write _tex "\multicolumn{5}{l}{TWFE: $D_{treat,it}=\mathbf{1}\{t \geq g_{year,i}\}$; village + year FE.} \\" _n
file write _tex "\multicolumn{5}{l}{CS(2021): \texttt{csdid}, method(dripw), not-yet-treated control group.} \\" _n
file write _tex "\multicolumn{5}{l}{Event study in calendar years relative to first MMI$\geq$VI exposure.} \\" _n
file write _tex "\multicolumn{5}{l}{Sample: KRB Medium/High seismic hazard zones (in\_sample=1).} \\" _n
file write _tex "\multicolumn{5}{l}{* p$<$0.1, ** p$<$0.05, *** p$<$0.01}" _n
file write _tex "\bottomrule" _n
file write _tex "\end{tabular}" _n
file write _tex "\end{table}" _n

file close _tex
di as text "LaTeX: `TeX'"


di as text _newline(2) _dup(60) "="
di as text "07_analysis_staggered.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="

log close
