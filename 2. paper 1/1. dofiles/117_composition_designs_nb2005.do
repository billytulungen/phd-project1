********************************************************************************
* 117_composition_designs_nb2005.do   (baru, 2026-09-26)
* Uji ulang "komposisi kekacauan" naskah lama dengan pembanding naskah WD.
* Lima luaran (gate, komposit, pencurian, perampokan, penganiayaan) x empat
* desain: (1) stacked standar, (2) stacked + riwayat penuh luaran itu sendiri,
* (3) jejak gempa yang sama (MMI >= VI lawan MMI 4-6, seperti 108b),
* (4) jejak gempa yang sama + riwayat. Plus selisih pencurian dikurangi gate di
* tiap desain (data panjang, FE dan riwayat per luaran). SE klaster kabupaten;
* p wild cluster bootstrap klaster provinsi (FWL + boottest, Webb, 9.999, seed 42).
* Tanpa bintang.
* Output: 5. output/tables/tab_wd_composition_nb2005.tex,
*         2. log/117_composition_designs_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/117_composition_designs_nb2005.log", replace text

local Y "conflict_gate conflict_any crime_theft crime_robbery crime_assault"
tempname R
postfile `R' str8 design str16 outcome double b se p using "3. temp/composition_designs.dta", replace

* ── program: estimasi satu luaran atau selisih pada data di memori ─────────
capture program drop cmp_est
program define cmp_est, rclass
    * args: y  absorb  cluster-prov
    syntax varname, ab(string)
    quietly reghdfe `varlist' post, absorb(`ab') vce(cluster kab_g)
    return scalar b = _b[post]
    return scalar se = _se[post]
    capture drop _ry _rp
    quietly reghdfe `varlist', absorb(`ab') resid(_ry)
    quietly reghdfe post, absorb(`ab') resid(_rp)
    quietly regress _ry _rp, noconstant vce(cluster prov_g)
    quietly boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
    return scalar p = r(p)
    drop _ry _rp
end

capture program drop cmp_contrast
program define cmp_contrast, rclass
    * selisih pencurian - gate: data panjang dua luaran, FE per luaran
    syntax, fe(string) [hist]
    preserve
    gen long _obs = _n
    keep _obs post kab_g prov_g sv `fe' conflict_gate crime_theft hw_conflict_gate hw_crime_theft
    expand 2
    bysort _obs: gen byte _o = _n
    gen y = cond(_o == 1, conflict_gate, crime_theft)
    gen byte pc = post * (_o == 1)
    gen byte pt = post * (_o == 2)
    gen _h = cond(_o == 1, hw_conflict_gate, hw_crime_theft)
    egen _f1 = group(_o sv)
    egen _f2 = group(_o `fe')
    local ab "_f1 _f2"
    if "`hist'" != "" {
        egen _f3 = group(_o _h), missing   // riwayat x gelombang, per luaran
        local ab "_f1 _f2 _f3"
    }
    quietly reghdfe y pc pt, absorb(`ab') vce(cluster kab_g)
    quietly lincom pt - pc
    return scalar b = r(estimate)
    return scalar se = r(se)
    quietly reghdfe y, absorb(`ab') resid(_ry)
    quietly reghdfe pc, absorb(`ab') resid(_rcv)
    quietly reghdfe pt, absorb(`ab') resid(_rtv)
    quietly regress _ry _rcv _rtv, noconstant vce(cluster prov_g)
    capture quietly boottest (_rtv = _rcv), cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
    if _rc capture quietly boottest _rtv = _rcv, cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
    return scalar p = cond(_rc, ., r(p))
    restore
end

* ── data dasar ──────────────────────────────────────────────────────────────
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft) ///
    | missing(crime_robbery) | missing(crime_assault)   // sampel bersama lima luaran (sama dengan 103)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
keep id_parent_2005 village_code wave_num prov_g kab_g `Y'
tempfile panel
save `panel'

* ── (1)-(2) desain stacked ──────────────────────────────────────────────────
use `panel', clear
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // always-treated: tanpa pra-periode
tempfile base
save `base'
tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    gen byte post = (g_wave == `g' & wave_num >= `g')
    foreach v of local Y {
        local sS ""
        forvalues w = 2/`=`g'-1' {
            gen _t = `v' if wave_num == `w'
            bysort village_code: egen _h`w' = max(_t)
            drop _t
            local sS "`sS' _h`w'"
        }
        egen hh_`v' = group(`sS'), missing
        drop _h*
    }
    if `first' {
        save `stacks'
        local first = 0
    }
    else {
        append using `stacks'
        save `stacks', replace
    }
}
use `stacks', clear
egen sv  = group(stack village_code)
egen spw = group(stack prov_g wave_num)
foreach v of local Y {
    egen h_`v' = group(stack hh_`v'), missing
    egen hw_`v' = group(stack hh_`v' wave_num), missing
}
count
di as text "  RESULT N stacked = " r(N)
foreach v of local Y {
    quietly summarize `v' if post == 0 & g_wave == stack
    di as text "  RESULT premean `v' = " %6.4f r(mean)
    post `R' ("premean") ("`v'") (r(mean)) (.) (.)
    cmp_est `v', ab(sv spw)
    post `R' ("std") ("`v'") (r(b)) (r(se)) (r(p))
    di as text "  RESULT std `v' = " %8.4f r(b) " (" %6.4f r(se) ") WCBp " %6.4f r(p)
    cmp_est `v', ab(sv spw hw_`v')
    post `R' ("hist") ("`v'") (r(b)) (r(se)) (r(p))
    di as text "  RESULT hist `v' = " %8.4f r(b) " (" %6.4f r(se) ") WCBp " %6.4f r(p)
}
cmp_contrast, fe(spw)
post `R' ("std") ("theft_gate") (r(b)) (r(se)) (r(p))
di as text "  RESULT std theft-gate = " %8.4f r(b) " (" %6.4f r(se) ") WCBp " %6.4f r(p)
cmp_contrast, fe(spw) hist
post `R' ("hist") ("theft_gate") (r(b)) (r(se)) (r(p))
di as text "  RESULT hist theft-gate = " %8.4f r(b) " (" %6.4f r(se) ") WCBp " %6.4f r(p)

* ── (3)-(4) jejak gempa yang sama ───────────────────────────────────────────
import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated own_onset
rename id_parent_2003 id_parent_2005   // kunci berisi nilai native-2005 (CLAUDE.md Paper 1)
joinby id_parent_2005 using `panel'
gen rel = wave_num - e_onset
keep if rel >= -4 & rel <= 2   // jendela tumpukan (sama dengan 108b)
drop if treated == 0 & !missing(own_onset) & own_onset <= e_onset + 2   // pembanding terpapar sebelum akhir jendela
gen byte post = treated & rel >= 0
egen stack = group(event_id)
egen sv = group(stack village_code)
egen sw = group(stack wave_num)
foreach v of local Y {
    local pat ""
    forvalues k = 4(-1)1 {
        gen _t = `v' if rel == -`k'
        bysort sv: egen _h`k' = max(_t)
        drop _t
        local pat "`pat' _h`k'"
    }
    egen hh_`v' = group(`pat'), missing
    drop _h*
    egen h_`v' = group(stack hh_`v'), missing
    egen hw_`v' = group(stack hh_`v' wave_num), missing
}
count
di as text "  RESULT N local = " r(N)
local Nlocal = strtrim(string(r(N), "%12.0fc"))
foreach v of local Y {
    cmp_est `v', ab(sv sw)
    post `R' ("local") ("`v'") (r(b)) (r(se)) (r(p))
    di as text "  RESULT local `v' = " %8.4f r(b) " (" %6.4f r(se) ") WCBp " %6.4f r(p)
    cmp_est `v', ab(sv sw hw_`v')
    post `R' ("localh") ("`v'") (r(b)) (r(se)) (r(p))
    di as text "  RESULT localh `v' = " %8.4f r(b) " (" %6.4f r(se) ") WCBp " %6.4f r(p)
}
cmp_contrast, fe(sw)
post `R' ("local") ("theft_gate") (r(b)) (r(se)) (r(p))
di as text "  RESULT local theft-gate = " %8.4f r(b) " (" %6.4f r(se) ") WCBp " %6.4f r(p)
cmp_contrast, fe(sw) hist
post `R' ("localh") ("theft_gate") (r(b)) (r(se)) (r(p))
di as text "  RESULT localh theft-gate = " %8.4f r(b) " (" %6.4f r(se) ") WCBp " %6.4f r(p)
postclose `R'

* ── tabel ────────────────────────────────────────────────────────────────────
use "3. temp/composition_designs.dta", clear
tempname fh
do "1. dofiles/auxiliary/wd_tabfmt.do"
file open `fh' using "5. output/tables/tab_wd_composition_nb2005.tex", write replace text
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/117_composition_designs_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lccccc}" _n "\toprule" _n
file write `fh' " & Pre-exposure & \multicolumn{2}{c}{Province comparison} & \multicolumn{2}{c}{Same-earthquake footprint} \\" _n
file write `fh' "\cmidrule(lr){3-4}\cmidrule(lr){5-6}" _n
file write `fh' "Outcome & mean & No history & Full history & No history & Full history \\" _n " & & (1) & (2) & (3) & (4) \\" _n "\midrule" _n
local L_conflict_gate "Mass-brawl gate"
local L_conflict_any  "Subtype composite"
local L_crime_theft   "Theft"
local L_crime_robbery "Robbery"
local L_crime_assault "Assault"
local L_theft_gate    "Theft minus mass-brawl gate"
foreach v in conflict_gate conflict_any crime_theft crime_robbery crime_assault theft_gate {
    if "`v'" == "theft_gate" file write `fh' "\addlinespace" _n
    quietly summarize b if design == "premean" & outcome == "`v'"
    local mu = cond(r(N), string(r(mean), "%5.3f"), "")
    local l1 "`L_`v'' & `mu'"
    local l2 " & "
    local l3 " & "
    foreach d in std hist local localh {
        quietly summarize b if design == "`d'" & outcome == "`v'"
        local bb = r(mean)
        quietly summarize se if design == "`d'" & outcome == "`v'"
        local ss = r(mean)
        quietly summarize p if design == "`d'" & outcome == "`v'"
        local pp = r(mean)
        wdnum `bb'
        local l1 "`l1' & `r(s)'"
        wdse `ss'
        local l2 "`l2' & `r(s)'"
        local l3 "`l3' & [`: di %5.3f `pp'']"
    }
    file write `fh' "`l1' \\" _n "`l2' \\" _n "`l3' \\" _n
}
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{6}{p{0.97\textwidth}}{\footnotesize Effect of first exposure to MMI VI or above on the probability that the village head reports each act. Province comparison: stacked design with village-by-stack and province-by-wave-by-stack effects, against never-exposed villages. Same-earthquake footprint: villages shaken at MMI VI or above against villages in the same earthquake's footprint shaken at MMI IV to VI, with village-by-stack and wave-by-stack effects. Full history adds effects for each outcome's own pre-exposure history by stack and wave. The last row estimates the difference between the theft and mass-brawl effects, with outcome-specific fixed effects and histories. Standard errors clustered by district in parentheses; wild cluster bootstrap p-values clustered by province (Webb weights, 9,999 replications) in brackets. All columns use the village-waves with reports on all five acts, so the footprint sample (`Nlocal' observations) is slightly smaller than the one used for conflict alone in the Online Appendix, and its estimates differ slightly from those reported there.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
log close
