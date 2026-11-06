********************************************************************************
* 84_rain_positive_control.do
* PAP v3, H2 positive controls (commodity prices and rainfall), their lead placebos and secondary versions, plus the rainfall side of H3 (district
* agricultural GDP; NDVI) and H4 (preparedness, transfers). Randomization inference uses the placebo-season
* distribution of 84a_rain_mde_sim.py.
* Freeze guard: while PAP v3 is NOT frozen (quality_reports/PAP_v3_FROZEN_stata.txt absent) the file runs in DRY-RUN
* mode: every real rainfall variable is replaced by placebo rainfall (base years of placebo replication 1 for the
* village waves; years shuffled within district or unit for the annual first stages), so the code can be tested without
* any regression on real rainfall. Once frozen, it checks that the PAP is unchanged and runs for real.
* Output: 5. output/tables/h2_main_v3.csv, tab_h2_main_v3.tex (suffix _DRYRUN in dry-run mode)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/84_rain_positive_control.log", replace text
set varabbrev off

local pap "quality_reports/PAP_v3_asset_income_2026-10-19.md"
capture confirm file "quality_reports/PAP_v3_FROZEN_stata.txt"
local dry = (_rc != 0)
local sfx = cond(`dry', "_DRYRUN", "")
if `dry' di as error "PAP v3 is not frozen: DRY RUN with placebo rainfall only."
if !`dry' {
    file open fh using "quality_reports/PAP_v3_FROZEN_stata.txt", read text
    file read fh line
    file close fh
    tokenize "`line'"
    checksum "`pap'"
    if "`=r(checksum)'" != "`1'" | "`=r(filelen)'" != "`2'" {
        di as error "PAP v3 changed after freezing (checksum `=r(checksum)' vs frozen `1'): stop."
        exit 9
    }
    di as result "PAP v3 freeze verified: checksum `1', length `2'"
}

* ── village-wave data ────────────────────────────────────────────────────────
import delimited using "4. cleandata/unit_treat_v3_a3.csv", clear stringcols(1)
keep unit main_sample
rename unit id_parent_2005
tempfile ms
save `ms'
import delimited using "4. cleandata/rainfed2005_unit_a3.csv", clear stringcols(1)
keep id_parent_2005 rainfed_sh05
tempfile rf
save `rf'
use "4. cleandata/mech_extra_poly2005_a3.dta", clear
keep id_parent_2005 wave_num mit_evac rev_central rev_province rev_foreign rev_private
tempfile mx
save `mx'
use "4. cleandata/mech_poly2005_a3.dta", clear
keep id_parent_2005 wave_num mit_equip
tempfile mc
save `mc'

if `dry' {
    * placebo rainfall: wet-season z of the base years drawn in placebo replication 1 (z_ws, z_ws_lag and z_ws_lead)
    import delimited using "4. cleandata/rain_mde_sim_a3.csv", clear
    keep if rep == 1
    foreach t in 2005 2008 2011 2014 2018 2021 2024 {
        local by`t' = by`t'[1]
    }
    tempfile pz
    local first = 1
    foreach t in 2005 2008 2011 2014 2018 2021 2024 {
        local st = cond(inlist(`t', 2011, 2014), "novmar", "novapr")
        use "4. cleandata/rain_baseyear_z_a3.dta" if base_year == `by`t'' & season_type == "`st'", clear
        gen year_podes = `t'
        keep id_parent_2005 year_podes z_sim
        if !`first' append using `pz'
        save `pz', replace
        local first = 0
    }
}

use "4. cleandata/panel_poly2005_a3.dta", clear
merge 1:1 id_parent_2005 wave_num using "4. cleandata/rain_shock_wave_a3.dta", keep(master match)
count if _merge == 1
assert _merge == 3
drop _merge
foreach f in ms rf {
    merge m:1 id_parent_2005 using ``f'', keep(master match)
    count if _merge == 1
    if "`f'" == "ms" assert _merge == 3
    drop _merge
}
merge m:1 id_parent_2005 using "4. cleandata/cov2005_poly_a3.dta", keepusing(agri05 c_lat c_lon) keep(master match)
assert _merge == 3
drop _merge
foreach f in mx mc {
    merge 1:1 id_parent_2005 wave_num using ``f'', keep(master match)
    assert _merge == 3
    drop _merge
}
merge 1:1 id_parent_2005 wave_num using "4. cleandata/price_shock_wave_a3.dta", keepusing(comm05 comm_group s_win s_lead s_lag) ///
    keep(master match)
assert _merge == 3
drop _merge

if `dry' {
    merge 1:1 id_parent_2005 year_podes using `pz', keep(master match)
    assert _merge == 3
    drop _merge
    replace z_ws = z_sim
    replace z_ws_lag = z_sim
    replace z_ws_lead = z_sim
    replace drought_ws = z_sim < -1
    drop z_sim
    di as error "DRY RUN: rainfall replaced by placebo base-year rainfall"
    * placebo price paths: each commodity's seven wave values re-ordered at random (same rule as 84c)
    preserve
    import delimited using "4. cleandata/price_commodity_wave_a3.csv", clear
    keep comm05 year_podes s_win s_lead s_lag
    set seed 12
    gen double u_ = runiform()
    bys comm05 (u_): gen int pos = _n
    tempfile pv
    save `pv'
    bys comm05 (year_podes): gen int pos0 = _n
    keep comm05 year_podes pos0
    rename pos0 pos
    merge 1:1 comm05 pos using `pv', keepusing(s_win s_lead s_lag) nogen
    rename (s_win s_lead s_lag) (p_win p_lead p_lag)
    keep comm05 year_podes p_win p_lead p_lag
    tempfile perm
    save `perm'
    restore
    merge m:1 comm05 year_podes using `perm', keep(master match) nogen
    replace s_win = p_win if inlist(comm_group, "export_tree", "other_priced")
    replace s_lead = p_lead if inlist(comm_group, "export_tree", "other_priced")
    replace s_lag = p_lag if inlist(comm_group, "export_tree", "other_priced")
    drop p_win p_lead p_lag
    di as error "DRY RUN: commodity prices replaced by re-ordered placebo price paths"
}

egen id = group(id_parent_2005)
egen kw = group(kab4 year_podes)
egen pw = group(prov2 year_podes)
gen int gx = floor(c_lon)
gen int gy = floor(c_lat)
egen grid = group(gx gy)
gen byte s_sec = main_sample == 1 & rain_far == 0
gen byte s_pri = s_sec & agri05 == 1 & !missing(rainfed_sh05)
gen double zxr = z_ws * rainfed_sh05
gen double dxr = drought_ws * rainfed_sh05
gen double leadxr = z_ws_lead * rainfed_sh05
gen double lagxr = z_ws_lag * rainfed_sh05
count if s_pri
count if s_sec

tempname R
postfile `R' str28 spec str14 outcome str12 coef double(b se lo hi p_cl p_ri ri_lo ri_hi) long(N) ///
    using "`c(tmpdir)'/h2res.dta", replace

* randomization inference against the placebo-season distribution (column of 84a)
frame create pl
frame pl: import delimited using "4. cleandata/rain_mde_sim_a3.csv", clear
capture program drop ri
program define ri, rclass
    args b col
    frame pl {
        quietly count
        local nd = r(N)
        quietly count if `col' <= `b'
        local lo = r(N) / `nd'
        quietly count if `col' >= `b'
        local hi = r(N) / `nd'
        _pctile `col', p(2.5 97.5)
        local q025 = r(r1)
        local q975 = r(r2)
    }
    return scalar p = min(1, 2 * min(`lo', `hi'))
    return scalar lo = `b' - `q975'
    return scalar hi = `b' - `q025'
    return scalar nd = `nd'
end

* ── H2 primary: z x rainfed, unit + district x wave FE ───────────────────────
reghdfe conflict_gate z_ws zxr if s_pri, absorb(id kw) vce(cluster kab4)
local b = _b[zxr]
local se = _se[zxr]
local N = e(N)
ri `b' b_int
local p_ri = r(p)
local ri_lo = r(lo)
local ri_hi = r(hi)
post `R' ("H2 primary") ("gate") ("z x rainfed") (`b') (`se') (`b' - invttail(e(df_r), .025) * `se') ///
    (`b' + invttail(e(df_r), .025) * `se') (2 * ttail(e(df_r), abs(`b' / `se'))) (`p_ri') (`ri_lo') (`ri_hi') (`N')
post `R' ("H2 primary") ("gate") ("z (main)") (_b[z_ws]) (_se[z_ws]) (.) (.) (2 * ttail(e(df_r), abs(_b[z_ws] / _se[z_ws]))) (.) (.) (.) (`N')
di as result "H2: z x rainfed = " %9.6f `b' " (" %9.6f `se' "); RI p = " %6.4f `p_ri' " [" %9.6f `ri_lo' ", " %9.6f `ri_hi' "]"
* same, 1-degree grid clusters
reghdfe conflict_gate z_ws zxr if s_pri, absorb(id kw) vce(cluster grid)
post `R' ("H2 primary, grid clusters") ("gate") ("z x rainfed") (_b[zxr]) (_se[zxr]) (.) (.) ///
    (2 * ttail(e(df_r), abs(_b[zxr] / _se[zxr]))) (.) (.) (.) (e(N))

* ── lead placebo (season after enumeration) ──────────────────────────────────
reghdfe conflict_gate z_ws_lead leadxr if s_pri, absorb(id kw) vce(cluster kab4)
local b = _b[leadxr]
ri `b' b_int
post `R' ("H2 lead placebo") ("gate") ("lead z x rainfed") (`b') (_se[leadxr]) (.) (.) ///
    (2 * ttail(e(df_r), abs(`b' / _se[leadxr]))) (r(p)) (r(lo)) (r(hi)) (e(N))

* ── secondary: z alone, unit + province x wave FE, all main-sample units ─────
reghdfe conflict_gate z_ws if s_sec, absorb(id pw) vce(cluster kab4)
local b = _b[z_ws]
ri `b' g_prov
post `R' ("H2 secondary") ("gate") ("z") (`b') (_se[z_ws]) (.) (.) (2 * ttail(e(df_r), abs(`b' / _se[z_ws]))) ///
    (r(p)) (r(lo)) (r(hi)) (e(N))

* drought dummy, previous season, inter-village fights
reghdfe conflict_gate drought_ws dxr if s_pri, absorb(id kw) vce(cluster kab4)
post `R' ("H2 drought dummy") ("gate") ("drought x rainfed") (_b[dxr]) (_se[dxr]) (.) (.) ///
    (2 * ttail(e(df_r), abs(_b[dxr] / _se[dxr]))) (.) (.) (.) (e(N))
reghdfe conflict_gate z_ws_lag lagxr if s_pri, absorb(id kw) vce(cluster kab4)
post `R' ("H2 previous season") ("gate") ("lag z x rainfed") (_b[lagxr]) (_se[lagxr]) (.) (.) ///
    (2 * ttail(e(df_r), abs(_b[lagxr] / _se[lagxr]))) (.) (.) (.) (e(N))
reghdfe conflict_desa z_ws zxr if s_pri, absorb(id kw) vce(cluster kab4)
post `R' ("H2 inter-village") ("conflict_desa") ("z x rainfed") (_b[zxr]) (_se[zxr]) (.) (.) ///
    (2 * ttail(e(df_r), abs(_b[zxr] / _se[zxr]))) (.) (.) (.) (e(N))

* ── commodity-price positive control (export tree crops; unit + province x wave FE) ─
frame create plp
frame plp: import delimited using "4. cleandata/price_mde_sim_a3.csv", clear
capture program drop rip
program define rip, rclass
    args b col
    frame plp {
        quietly count
        local nd = r(N)
        quietly count if `col' <= `b'
        local lo = r(N) / `nd'
        quietly count if `col' >= `b'
        local hi = r(N) / `nd'
        _pctile `col', p(2.5 97.5)
        local q025 = r(r1)
        local q975 = r(r2)
    }
    return scalar p = min(1, 2 * min(`lo', `hi'))
    return scalar lo = `b' - `q975'
    return scalar hi = `b' - `q025'
end
gen byte s_tree = main_sample == 1 & agri05 == 1 & inlist(comm_group, "export_tree", "unpriced")
gen byte s_allp = main_sample == 1 & agri05 == 1 & inlist(comm_group, "export_tree", "unpriced", "other_priced")
count if s_tree
reghdfe conflict_gate s_win if s_tree, absorb(id pw) vce(cluster kab4)
local b = _b[s_win]
rip `b' b_tree
post `R' ("Price primary (export tree)") ("gate") ("log price") (`b') (_se[s_win]) ///
    (`b' - invttail(e(df_r), .025) * _se[s_win]) (`b' + invttail(e(df_r), .025) * _se[s_win]) ///
    (2 * ttail(e(df_r), abs(`b' / _se[s_win]))) (r(p)) (r(lo)) (r(hi)) (e(N))
di as result "Price primary: b = " %9.6f `b' " (" %9.6f _se[s_win] "); RI p = " %6.4f r(p)
reghdfe conflict_gate s_lead if s_tree, absorb(id pw) vce(cluster kab4)
local b = _b[s_lead]
rip `b' b_tree
post `R' ("Price lead placebo") ("gate") ("lead log price") (`b') (_se[s_lead]) (.) (.) ///
    (2 * ttail(e(df_r), abs(`b' / _se[s_lead]))) (r(p)) (r(lo)) (r(hi)) (e(N))
reghdfe conflict_gate s_win if s_allp, absorb(id pw) vce(cluster kab4)
local b = _b[s_win]
rip `b' b_all
post `R' ("Price secondary (all priced)") ("gate") ("log price") (`b') (_se[s_win]) (.) (.) ///
    (2 * ttail(e(df_r), abs(`b' / _se[s_win]))) (r(p)) (r(lo)) (r(hi)) (e(N))
reghdfe conflict_gate s_lag if s_tree, absorb(id pw) vce(cluster kab4)
post `R' ("Price previous 12 months") ("gate") ("lag log price") (_b[s_lag]) (_se[s_lag]) (.) (.) ///
    (2 * ttail(e(df_r), abs(_b[s_lag] / _se[s_lag]))) (.) (.) (.) (e(N))
reghdfe conflict_desa s_win if s_tree, absorb(id pw) vce(cluster kab4)
post `R' ("Price inter-village") ("conflict_desa") ("log price") (_b[s_win]) (_se[s_win]) (.) (.) ///
    (2 * ttail(e(df_r), abs(_b[s_win] / _se[s_win]))) (.) (.) (.) (e(N))

* ── H4 symmetric check: preparedness and transfers on rainfall (prediction ~ 0) ─
foreach y in mit_equip mit_evac rev_central rev_province rev_foreign rev_private {
    capture noisily reghdfe `y' z_ws if s_sec, absorb(id pw) vce(cluster kab4)
    if !_rc post `R' ("H4 rain symmetric") ("`y'") ("z") (_b[z_ws]) (_se[z_ws]) (.) (.) ///
        (2 * ttail(e(df_r), abs(_b[z_ws] / _se[z_ws]))) (.) (.) (.) (e(N))
}

* ── H3 rainfall first stage: district agricultural GDP ───────────────────────
use "4. cleandata/district_agri_rain_a3.dta", clear
if `dry' {
    * shuffle the rainfall years within district
    set seed 7
    preserve
    keep kab05 year z_ws_d
    gen double u_ = runiform()
    bys kab05 (u_): gen int ord = _n
    bys kab05 (year): gen int pos = _n
    tempfile sh
    keep kab05 ord z_ws_d
    rename ord pos
    rename z_ws_d z_perm
    save `sh'
    restore
    bys kab05 (year): gen int pos = _n
    merge 1:1 kab05 pos using `sh', nogen
    replace z_ws_d = z_perm
    drop z_perm pos
}
gen double lagri_old = ln(agri_old)
gen double lagri_sna = ln(agri_sna)
egen py = group(prov2 year)
foreach y in lagri_old lagri_sna {
    reghdfe `y' z_ws_d, absorb(kab05 py) vce(cluster kab05)
    post `R' ("H3 rain first stage") ("`y'") ("district z") (_b[z_ws_d]) (_se[z_ws_d]) (.) (.) ///
        (2 * ttail(e(df_r), abs(_b[z_ws_d] / _se[z_ws_d]))) (.) (.) (.) (e(N))
}

* ── H3 rainfall first stage: NDVI maximum in agricultural villages (secondary) ─
import delimited using "4. cleandata/raster_unit_year_a3.csv", clear stringcols(1)
rename unit_id2005 id_parent_2005
keep id_parent_2005 year ndvi_max
merge 1:1 id_parent_2005 year using "4. cleandata/unit_year_rainz_a3.dta", keep(match) nogen
merge m:1 id_parent_2005 using "4. cleandata/cov2005_poly_a3.dta", keepusing(agri05) keep(match) nogen
merge m:1 id_parent_2005 using `ms', keep(match) nogen
merge m:1 id_parent_2005 using `rf', keep(master match) nogen
gen prov2 = substr(id_parent_2005, 1, 2)
gen kab4 = substr(id_parent_2005, 1, 4)
if `dry' {
    set seed 8
    gen double u_ = runiform()
    preserve
    keep id_parent_2005 year z_ws_y u_
    bys id_parent_2005 (u_): gen int pos = _n
    keep id_parent_2005 pos z_ws_y
    rename z_ws_y z_perm
    tempfile shu
    save `shu'
    restore
    bys id_parent_2005 (year): gen int pos = _n
    merge 1:1 id_parent_2005 pos using `shu', nogen
    replace z_ws_y = z_perm
    drop u_ pos z_perm
}
egen id = group(id_parent_2005)
egen py = group(prov2 year)
gen double zyxr = z_ws_y * rainfed_sh05
reghdfe ndvi_max z_ws_y zyxr if agri05 == 1 & main_sample == 1, absorb(id py) vce(cluster kab4)
post `R' ("H3 rain NDVI") ("ndvi_max") ("z") (_b[z_ws_y]) (_se[z_ws_y]) (.) (.) ///
    (2 * ttail(e(df_r), abs(_b[z_ws_y] / _se[z_ws_y]))) (.) (.) (.) (e(N))
post `R' ("H3 rain NDVI") ("ndvi_max") ("z x rainfed") (_b[zyxr]) (_se[zyxr]) (.) (.) ///
    (2 * ttail(e(df_r), abs(_b[zyxr] / _se[zyxr]))) (.) (.) (.) (e(N))
postclose `R'

* ── outputs ──────────────────────────────────────────────────────────────────
use "`c(tmpdir)'/h2res.dta", clear
format b se lo hi p_cl p_ri ri_lo ri_hi %10.6f
list spec outcome coef b se p_cl p_ri ri_lo ri_hi N, noobs sep(0) abbreviate(14)
export delimited using "5. output/tables/h2_main_v3`sfx'.csv", replace
file open tf using "5. output/tables/tab_h2_main_v3`sfx'.tex", write replace text
file write tf "\begin{tabular}{llcccc}" _n "\toprule" _n
file write tf "Specification & Coefficient & Estimate & SE & \(p\) (clusters) & \(p\) (RI) \\" _n "\midrule" _n
forvalues i = 1/`=_N' {
    local p_ri_txt = cond(missing(p_ri[`i']), "", string(p_ri[`i'], "%5.3f"))
    file write tf (spec[`i']) " (" (outcome[`i']) ") & " (coef[`i']) " & " %9.5f (b[`i']) " & " %8.5f (se[`i']) ///
        " & " %5.3f (p_cl[`i']) " & `p_ri_txt' \\" _n
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf
log close
