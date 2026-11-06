********************************************************************************
* 92_measure_validation.do
* EXPLORATORY (not in PAP v3; see quality_reports/PAP_v3_deviations.md): does the PODES mass-brawl report
* (conflict_gate) move with conflict recorded by news-based sources?
*   (a) ACLED, unit level, waves 2018, 2021, 2024: any ACLED event inside the same 12-month recall window
*       (acled_unit_wave_a3.csv from 90_acled_stack_v3_a3.py). Province x wave FE (across villages) and unit +
*       province x wave FE (changes within villages).
*   (b) SNPK, 2005 subdistrict level, waves 2008, 2011, 2014: share of units reporting a brawl against any SNPK
*       conflict incident (and identity conflict) in calendar year t-1, which covers 8 of the 12 recall-window
*       months, and in t-1 or t. SNPK provinces only (snpk_kec_year_a3.csv). Province x wave FE and subdistrict +
*       province x wave FE, weighted by the number of units.
*   Clusters: 2005 districts. Associations, not causal effects. All panel units (not only the earthquake sample).
* Output: 5. output/tables/validation_v3.csv, tab_validation_v3.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/92_measure_validation.log", replace text
set varabbrev off

* ── PAP v3 freeze guard ─────────────────────────────────────────────────────
local pap "quality_reports/PAP_v3_asset_income_2026-10-19.md"
file open fh using "quality_reports/PAP_v3_FROZEN_stata.txt", read text
file read fh line
file close fh
tokenize "`line'"
checksum "`pap'"
if "`=r(checksum)'" != "`1'" | "`=r(filelen)'" != "`2'" {
    di as error "PAP v3 changed after freezing: stop."
    exit 9
}
di as result "PAP v3 freeze verified: checksum `1', length `2'"

tempname R
postfile `R' str6 src str14 regressor str10 fe double(b se p mean_y mean_y1 mean_y0 share_x) long(N) int(ncl) ///
    using "`c(tmpdir)'/valres.dta", replace

* ── (a) ACLED, unit x wave ──────────────────────────────────────────────────
import delimited using "4. cleandata/acled_unit_wave_a3.csv", clear stringcols(1)
rename unit id_parent_2005
tempfile ac
save `ac'
use id_parent_2005 year_podes conflict_gate prov2 kab4 using "4. cleandata/panel_poly2005_a3.dta", clear
keep if inlist(year_podes, 2018, 2021, 2024)
merge 1:1 id_parent_2005 year_podes using `ac'
count if _merge == 1
count if _merge == 2
count if _merge == 3
assert _merge == 3
drop _merge
egen u = group(id_parent_2005)
egen pw = group(prov2 year_podes)
foreach x in any_riot any_viol {
    quietly summarize conflict_gate, meanonly
    local my = r(mean)
    quietly summarize conflict_gate if `x' == 1, meanonly
    local m1 = r(mean)
    quietly summarize conflict_gate if `x' == 0, meanonly
    local m0 = r(mean)
    quietly summarize `x', meanonly
    local sx = r(mean)
    reghdfe conflict_gate `x', absorb(pw) vce(cluster kab4)
    post `R' ("ACLED") ("`x'") ("prov_wave") (_b[`x']) (_se[`x']) (2 * ttail(e(df_r), abs(_b[`x'] / _se[`x']))) ///
        (`my') (`m1') (`m0') (`sx') (e(N)) (e(N_clust))
    di as result "  RESULT ACLED `x' (prov x wave FE): b = " %8.4f _b[`x'] " (" %7.4f _se[`x'] ") | P(brawl | event) = " ///
        %6.3f `m1' " vs " %6.3f `m0' " | share with event = " %7.4f `sx' " | N = " e(N)
    reghdfe conflict_gate `x', absorb(u pw) vce(cluster kab4)
    post `R' ("ACLED") ("`x'") ("unit") (_b[`x']) (_se[`x']) (2 * ttail(e(df_r), abs(_b[`x'] / _se[`x']))) ///
        (`my') (`m1') (`m0') (`sx') (e(N)) (e(N_clust))
    di as result "  RESULT ACLED `x' (unit + prov x wave FE): b = " %8.4f _b[`x'] " (" %7.4f _se[`x'] ") | N = " e(N)
}

* ── (b) SNPK, subdistrict x wave ────────────────────────────────────────────
import delimited using "4. cleandata/snpk_kec_year_a3.csv", clear stringcols(1 9)
keep kec2005 year snpk_conf snpk_ident prov
tempfile sn
save `sn'
use id_parent_2005 year_podes conflict_gate prov2 kab4 using "4. cleandata/panel_poly2005_a3.dta", clear
keep if inlist(year_podes, 2008, 2011, 2014)
gen kec2005 = substr(id_parent_2005, 1, 7)
collapse (mean) brawl_share = conflict_gate (count) n_units = conflict_gate, by(kec2005 year_podes prov2 kab4)
* SNPK in year t-1 and in year t
gen int year = year_podes - 1
merge m:1 kec2005 year using `sn', keepusing(snpk_conf snpk_ident)
count if _merge == 1
count if _merge == 2
keep if _merge == 3                                  // SNPK provinces only (others have no SNPK record)
drop _merge
rename (snpk_conf snpk_ident) (conf_tm1 ident_tm1)
replace year = year_podes
merge m:1 kec2005 year using `sn', keepusing(snpk_conf snpk_ident) keep(master match)
count if _merge == 1
assert _merge == 3
drop _merge
gen byte conf_tm1_t = max(conf_tm1, snpk_conf)
gen byte ident_tm1_t = max(ident_tm1, snpk_ident)
egen kc = group(kec2005)
egen pw = group(prov2 year_podes)
count
quietly levelsof prov2, local(pv) clean
di as result "  RESULT SNPK sample: subdistrict-waves = " _N "; provinces = `pv'"
foreach x in conf_tm1 ident_tm1 conf_tm1_t {
    quietly summarize brawl_share [aw = n_units], meanonly
    local my = r(mean)
    quietly summarize brawl_share [aw = n_units] if `x' == 1, meanonly
    local m1 = r(mean)
    quietly summarize brawl_share [aw = n_units] if `x' == 0, meanonly
    local m0 = r(mean)
    quietly summarize `x', meanonly
    local sx = r(mean)
    reghdfe brawl_share `x' [aw = n_units], absorb(pw) vce(cluster kab4)
    post `R' ("SNPK") ("`x'") ("prov_wave") (_b[`x']) (_se[`x']) (2 * ttail(e(df_r), abs(_b[`x'] / _se[`x']))) ///
        (`my') (`m1') (`m0') (`sx') (e(N)) (e(N_clust))
    di as result "  RESULT SNPK `x' (prov x wave FE): b = " %8.4f _b[`x'] " (" %7.4f _se[`x'] ") | brawl share | incident = " ///
        %6.3f `m1' " vs " %6.3f `m0' " | share with incident = " %6.3f `sx' " | N = " e(N)
    reghdfe brawl_share `x' [aw = n_units], absorb(kc pw) vce(cluster kab4)
    post `R' ("SNPK") ("`x'") ("kec") (_b[`x']) (_se[`x']) (2 * ttail(e(df_r), abs(_b[`x'] / _se[`x']))) ///
        (`my') (`m1') (`m0') (`sx') (e(N)) (e(N_clust))
    di as result "  RESULT SNPK `x' (subdistrict + prov x wave FE): b = " %8.4f _b[`x'] " (" %7.4f _se[`x'] ") | N = " e(N)
}
postclose `R'

use "`c(tmpdir)'/valres.dta", clear
list, noobs abbreviate(10)
export delimited using "5. output/tables/validation_v3.csv", replace

* ── table ───────────────────────────────────────────────────────────────────
file open tf using "5. output/tables/tab_validation_v3.tex", write replace
file write tf "\begin{tabular}{llcccccc}" _n "\toprule" _n
file write tf "Source and regressor & Fixed effects & Coefficient & (SE) & Mean, with event & Mean, without & Share with event & Obs. \\" _n
file write tf "\midrule" _n
file write tf "\multicolumn{8}{l}{\emph{A. Village reports a brawl; ACLED event in the same recall window, 2018--24}} \\" _n
local L_any_riot "Riots"
local L_any_viol "Riots, battles or violence against civilians"
local L_conf_tm1 "Any conflict incident, year \(t-1\)"
local L_ident_tm1 "Identity conflict incident, year \(t-1\)"
local L_conf_tm1_t "Any conflict incident, year \(t-1\) or \(t\)"
local F_prov_wave "Province \(\times\) wave"
local F_unit "Village, province \(\times\) wave"
local F_kec "Subdistrict, province \(\times\) wave"
forvalues i = 1/`=_N' {
    if src[`i'] == "SNPK" & regressor[`i'] == "conf_tm1" & fe[`i'] == "prov_wave" {
        file write tf "\multicolumn{8}{l}{\emph{B. Share of villages reporting a brawl; SNPK incident in the subdistrict, 2008--14}} \\" _n
    }
    local r = regressor[`i']
    local f = fe[`i']
    local lab = cond(fe[`i'] == "prov_wave", "\quad `L_`r''", "")
    if fe[`i'] == "prov_wave" {
        file write tf "`lab' & `F_`f'' & " %7.3f (b[`i']) " & (" %5.3f (se[`i']) ") & " %5.3f (mean_y1[`i']) " & " ///
            %5.3f (mean_y0[`i']) " & " %6.4f (share_x[`i']) " & " %9.0fc (N[`i']) " \\" _n
    }
    else {
        file write tf " & `F_`f'' & " %7.3f (b[`i']) " & (" %5.3f (se[`i']) ") &  &  &  & " %9.0fc (N[`i']) " \\" _n
    }
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf
di as result "  RESULT done"
log close
