********************************************************************************
* 19_mechanism_inputs_7wave_nb2005.do
* -> 5. output/tables/tab_mech_inputs7_nb2005.tex
*
* WHY (2026-09-21). The paper's mechanism section reports the capacity inputs as
* DESCRIPTIVE, on the grounds that "none of the input series PODES offers passes
* its own parallel-trends test". That verdict was reached before the 2011 and
* 2014 waves were recovered. Several inputs are in fact observed in all seven
* waves, so both the effect and its pre-trend can now be estimated with two more
* periods and, for most cohorts, a longer pre-window.
*
* Each input is treated as an outcome in its own right, which is a second causal
* claim needing its own parallel trends, so we report the effect AND the
* endpoint-binned pre-trend test side by side and let the reader see which
* survive.
*
* Inputs, mapped to the framework of Section 3:
*   n_linmas      civil-defence members   -> monitoring / mobilisation capacity
*   siskam_build  community security post -> guardianship (the theft side)
*   n_worship     places of worship       -> inter-group contact venues
*   n_masjid      mosques                 -> contact venues, majority religion
*   n_tki         migrant workers         -> out-migration / absent residents
*   agri_income   agriculture main income -> economic base / grievance
*   gotong_any    any gotong royong       -> collective action (ceiling: mean >0.9)
*
* Input : 4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/mech_fresh_p2005.csv,
*         3. temp/firstexp_windowed_p2005.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/19_mechanism_inputs_7wave_nb2005.log", replace text
di as text "==== 19_mechanism_inputs_7wave  $S_DATE $S_TIME ===="

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes gotong_any siskam_build n_linmas n_masjid n_worship n_tki agri_income ew_disaster
tempfile mech
save `mech'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge 1:1 id_parent_2005 year_podes using `mech', keep(master match) nogenerate

capture drop prov4
gen str4 prov4 = substr(id_parent_2005, 1, 2)
egen _pid = group(prov4)
egen provwave = group(_pid wave_num)

gen int rel = wave_num - g_wave if g_wave > 0
replace rel = -99 if g_wave == 0
gen byte leadfar = (rel <= -5 & rel != -99)
gen byte lead4   = (rel == -4)
gen byte lead3   = (rel == -3)
gen byte lead2   = (rel == -2)
gen byte lag0    = (rel ==  0)
gen byte lag1    = (rel ==  1)
gen byte lag2    = (rel ==  2)
gen byte lag3    = (rel ==  3)
gen byte lagfar  = (rel >=  4 & rel != -99)

local VARS n_linmas siskam_build n_worship n_masjid n_tki agri_income gotong_any ew_disaster
local k = 0
foreach v of local VARS {
    local ++k
    global VN`k' "`v'"
    di as result _n(2) "================ `v' ================"
    quietly count if !missing(`v')
    di as text "  non-missing rows = " r(N)
    quietly levelsof year_podes if !missing(`v')
    local nw : word count `r(levels)'
    global NW`k' = `nw'
    di as text "  waves observed = `nw'"

    quietly summarize `v' if D_treat == 0 & g_wave >= 3
    global MEAN`k' = r(mean)
    di as text "  RESULT `v' pre-exposure mean = " %9.4f r(mean)

    quietly reghdfe `v' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    global BW`k' = _b[D_treat]
    global SW`k' = _se[D_treat]
    di as text "  RESULT `v' waveFE  b=" %10.5f _b[D_treat] " (" %9.5f _se[D_treat] ")  p=" ///
        %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))

    quietly reghdfe `v' D_treat, absorb(village_code provwave) vce(cluster village_code)
    global BP`k' = _b[D_treat]
    global SP`k' = _se[D_treat]
    global PP`k' = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
    di as text "  RESULT `v' provwave b=" %10.5f _b[D_treat] " (" %9.5f _se[D_treat] ")  p=" ///
        %6.4f ${PP`k'}
    global PCT`k' = cond(${MEAN`k'} != 0, 100*(${BP`k'})/(${MEAN`k'}), .)

    * endpoint-binned pre-trend, always-treated dropped
    preserve
        drop if g_wave == 2
        * a short series may not identify every lead; build the list from what
        * actually has support rather than assuming all four exist.
        local LEADS ""
        foreach L in leadfar lead4 lead3 lead2 {
            quietly count if `L' == 1 & !missing(`v')
            if r(N) > 50 local LEADS "`LEADS' `L'"
        }
        capture quietly reghdfe `v' `LEADS' lag0 lag1 lag2 lag3 lagfar, ///
            absorb(village_code provwave) vce(cluster village_code)
        if _rc {
            global PTI`k' = .
            global PTA`k' = .
            di as error "  RESULT `v' pretrend NOT ESTIMABLE (rc=" _rc ")"
        }
        else {
            capture quietly test `LEADS'
            if _rc {
                global PTA`k' = .
                di as error "  RESULT `v' pretrend joint test failed"
            }
            else {
                global PTA`k' = r(p)
                di as result "  RESULT `v' pretrend joint (`LEADS') p=" %6.4f r(p)
            }
        }
    restore
}

tempname fh
file open `fh' using "5. output/tables/tab_mech_inputs7_nb2005.tex", write replace text
file write `fh' "% tab_mech_inputs7_nb2005.tex" _n
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/19_mechanism_inputs_7wave_nb2005.do" _n
file write `fh' "% JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lcccccc}" _n
file write `fh' "\toprule" _n
file write `fh' " & Waves & Pre-exp. & Wave FE & Prov.\(\times\)wave & \% of & Pre-trend \\" _n
file write `fh' " & obs. & mean & & (preferred) & mean & \(p\) \\" _n
file write `fh' "\midrule" _n
local lbl1 "Civil-defence members"
local lbl2 "Security post present"
local lbl3 "Places of worship"
local lbl4 "Mosques"
local lbl5 "Migrant workers"
local lbl6 "Agriculture main income"
local lbl7 "Any \emph{gotong royong}"
local lbl8 "Disaster early-warning system"
forvalues j = 1/8 {
    file write `fh' "`lbl`j''"
    file write `fh' " & " %2.0f (${NW`j'})
    file write `fh' " & " %8.3f (${MEAN`j'})
    file write `fh' " & " %9.4f (${BW`j'})
    file write `fh' " & " %9.4f (${BP`j'})
    file write `fh' " & " %7.1f (${PCT`j'})
    file write `fh' " & " %6.3f (${PTA`j'})
    file write `fh' " \\" _n
    file write `fh' " &  & "
    file write `fh' " & (" %7.4f (${SW`j'}) ")"
    file write `fh' " & (" %7.4f (${SP`j'}) ")"
    file write `fh' " &  &  \\" _n
}
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{7}{p{0.95\textwidth}}{\footnotesize Each row is a separate absorbing regression of the input on first exposure at MMI \(\geq\) VI, with village fixed effects and either wave or province-by-wave effects. \% of mean expresses the preferred-specification coefficient against the pre-exposure mean among villages that are eventually exposed. The final column is the joint test of the pre-exposure leads from an endpoint-binned event study on the preferred specification, with the always-treated cohort dropped; treating an input as an outcome is a second causal claim, and a small \(p\) there means the series was already diverging before exposure and the coefficient should not be read causally. Standard errors clustered at the village.}\\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
di as text _n "  tabel ditulis: 5. output/tables/tab_mech_inputs7_nb2005.tex"
di as text "19_mechanism_inputs_7wave_nb2005.do DONE $S_DATE $S_TIME"
log close
