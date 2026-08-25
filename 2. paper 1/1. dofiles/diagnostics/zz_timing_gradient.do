********************************************************************************
* zz_timing_gradient.do
* EXPOSURE-TIMING GRADIENT: the one source of variation this project has not used.
*
* THE IDEA. PODES is triennial with a 12-month recall window, so the design can
* never observe the acute phase directly. But that same rigidity creates usable
* variation: earthquakes strike at a random point relative to a FIXED survey
* calendar, so among villages that were all shaken, the gap between the shock and
* the enumeration ranges from 7.6 to 40.9 months (median 19.0). Conditional on
* being hit, WHEN you were hit relative to the survey is as good as random.
*
* The windowed exposure file already encodes it: d6_w0..d6_w3 are MMI>=VI in each
* successive 12-month window back from the enumeration date E:
*     w0 = (E-1yr, E]      the shock lands INSIDE the conflict recall year
*     w1 = (E-2yr, E-1yr]  recall year entirely post-shock  <- cleanest acute read
*     w2 = (E-3yr, E-2yr]
*     w3 = (E-4yr, E-3yr]
*
* Entering all four at once with village + wave FE gives a DECAY PROFILE
* identified from within-village contrasts between recent and distant shocks.
* No never-treated comparison group, no cohort assignment, no absorbing
* treatment: every threat that killed the earlier designs is structurally absent.
*
* WHY THIS DISCRIMINATES. The estimated absorbing effect does not decay: it peaks
* at rel=+1 (~4.6 years) and is still full strength at ~13.6 years. Genuine
* disruption of mobilisation cannot behave that way, but an unabsorbed level
* difference can. This design separates the two:
*     decay present  -> consistent with a real, transient disruption effect
*     flat profile   -> the "effect" is not disruption, and the level
*                       interpretation is in serious trouble
*
* w0 is reported but flagged: the shock falls inside the recall year, so part of
* that year precedes it and the coefficient is attenuated BY CONSTRUCTION. w1 is
* the cleanest acute estimate.
*
* Output: 5. output/tables/tab_timing_gradient.csv
********************************************************************************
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
log using "2. log/zz_timing_gradient.log", replace text

di as text "==== Exposure-timing gradient — $S_DATE $S_TIME ===="

import delimited "3. temp/exposure_windowed_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
destring year_podes mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3, replace force
keep id_parent_2005 year_podes mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3
tempfile expo
save `expo'

* lead placebo: this wave's outcome against the NEXT wave's w1 exposure, i.e. a
* shock that happens AFTER the interview. It cannot cause current conflict.
use `expo', clear
keep id_parent_2005 year_podes d6_w1 d6_w0
rename d6_w1 F_d6_w1
rename d6_w0 F_d6_w0
gen prev = .
replace prev = 2005 if year_podes == 2008
replace prev = 2008 if year_podes == 2011
replace prev = 2011 if year_podes == 2014
replace prev = 2014 if year_podes == 2018
replace prev = 2018 if year_podes == 2021
replace prev = 2021 if year_podes == 2024
drop if missing(prev)
rename year_podes _drop
rename prev year_podes
drop _drop
tempfile lead
save `lead'

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2005 year_podes using `expo', keep(master match) nogenerate
merge m:1 id_parent_2005 year_podes using `lead', keep(master match) nogenerate
foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 {
    replace `v' = 0 if missing(`v')
}

di as text _newline "  exposure frequencies (in_sample):"
foreach v in d6_w0 d6_w1 d6_w2 d6_w3 {
    qui count if `v' == 1
    di as text "    `v' == 1 : " %8.0fc r(N)
}

tempname pf
postfile `pf' str18 spec str16 outcome str10 term double b se p n ///
    using "3. temp/_timing.dta", replace

* ── 1. decay profile, all four windows at once ────────────────────────────────
di as text _newline _dup(74) "="
di as text "1. PROFIL PELURUHAN  (FE desa + FE gelombang, klaster desa)"
di as text _dup(74) "="
foreach y in conflict_any conflict_gate conflict_desa conflict_warga {
    qui count if !mi(`y')
    if r(N) == 0 continue
    qui summ `y'
    local base = r(mean)
    reghdfe `y' d6_w0 d6_w1 d6_w2 d6_w3, ///
        absorb(village_code year_podes) vce(cluster village_code)
    local NN = e(N)
    di as text _newline "  `y'  (basis = " %6.4f `base' ")"
    foreach t in d6_w0 d6_w1 d6_w2 d6_w3 {
        post `pf' ("1_decay") ("`y'") ("`t'") (_b[`t']) (_se[`t']) ///
            (2*normal(-abs(_b[`t']/_se[`t']))) (`NN')
        di as text "    " %-6s "`t'" " b=" %10.6f _b[`t'] " se=" %9.6f _se[`t'] ///
            " p=" %6.4f 2*normal(-abs(_b[`t']/_se[`t'])) ///
            "   %basis=" %7.1f 100*_b[`t']/`base'
    }
    qui test d6_w1 = d6_w3
    di as text "    UJI PELURUHAN w1 = w3 : F=" %6.3f r(F) "  p=" %6.4f r(p)
    post `pf' ("1_decay") ("`y'") ("test_w1w3") (.) (.) (r(p)) (`NN')
    qui test d6_w2 = d6_w3
    post `pf' ("1_decay") ("`y'") ("test_w2w3") (.) (.) (r(p)) (`NN')
}

* ── 2. lead placebo ───────────────────────────────────────────────────────────
di as text _newline _dup(74) "="
di as text "2. PLASEBO: guncangan SESUDAH wawancara"
di as text _dup(74) "="
foreach y in conflict_any conflict_gate conflict_desa {
    capture confirm variable F_d6_w1
    if _rc continue
    qui reghdfe `y' d6_w1 d6_w2 F_d6_w1, ///
        absorb(village_code year_podes) vce(cluster village_code)
    post `pf' ("2_placebo") ("`y'") ("F_d6_w1") (_b[F_d6_w1]) (_se[F_d6_w1]) ///
        (2*normal(-abs(_b[F_d6_w1]/_se[F_d6_w1]))) (e(N))
    post `pf' ("2_placebo") ("`y'") ("d6_w1") (_b[d6_w1]) (_se[d6_w1]) ///
        (2*normal(-abs(_b[d6_w1]/_se[d6_w1]))) (e(N))
    di as text "  `y': F_d6_w1(plasebo) b=" %9.6f _b[F_d6_w1] " p=" %6.4f ///
        2*normal(-abs(_b[F_d6_w1]/_se[F_d6_w1])) ///
        "   | d6_w1 b=" %9.6f _b[d6_w1] " p=" %6.4f 2*normal(-abs(_b[d6_w1]/_se[d6_w1]))
}

* ── 3. continuous dose version ────────────────────────────────────────────────
di as text _newline _dup(74) "="
di as text "3. VERSI DOSIS KONTINU (MMI)"
di as text _dup(74) "="
foreach y in conflict_any conflict_desa {
    qui reghdfe `y' mmi_w0 mmi_w1 mmi_w2 mmi_w3, ///
        absorb(village_code year_podes) vce(cluster village_code)
    di as text _newline "  `y'"
    foreach t in mmi_w0 mmi_w1 mmi_w2 mmi_w3 {
        post `pf' ("3_continuous") ("`y'") ("`t'") (_b[`t']) (_se[`t']) ///
            (2*normal(-abs(_b[`t']/_se[`t']))) (e(N))
        di as text "    " %-7s "`t'" " b=" %10.6f _b[`t'] " p=" %6.4f ///
            2*normal(-abs(_b[`t']/_se[`t']))
    }
}

* ── 4. province x wave FE version ─────────────────────────────────────────────
di as text _newline _dup(74) "="
di as text "4. DENGAN FE PROVINSI x GELOMBANG"
di as text _dup(74) "="
gen str2 prov_s2 = substr(id_parent_2005, 1, 2)
destring prov_s2, gen(prov) force
foreach y in conflict_any conflict_gate conflict_desa {
    qui reghdfe `y' d6_w0 d6_w1 d6_w2 d6_w3, ///
        absorb(village_code prov#year_podes) vce(cluster village_code)
    di as text _newline "  `y'"
    foreach t in d6_w0 d6_w1 d6_w2 d6_w3 {
        post `pf' ("4_provwave") ("`y'") ("`t'") (_b[`t']) (_se[`t']) ///
            (2*normal(-abs(_b[`t']/_se[`t']))) (e(N))
        di as text "    " %-6s "`t'" " b=" %10.6f _b[`t'] " p=" %6.4f ///
            2*normal(-abs(_b[`t']/_se[`t']))
    }
    qui test d6_w1 = d6_w3
    di as text "    UJI PELURUHAN w1 = w3 : p=" %6.4f r(p)
    post `pf' ("4_provwave") ("`y'") ("test_w1w3") (.) (.) (r(p)) (e(N))
}

postclose `pf'
use "3. temp/_timing.dta", clear
format b se %10.6f
format p %8.4f
list, sepby(spec outcome) noobs
export delimited using "5. output/tables/tab_timing_gradient.csv", replace

log close
