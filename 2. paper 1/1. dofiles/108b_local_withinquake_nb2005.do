********************************************************************************
* 108b_local_withinquake_nb2005.do   (baru, 2026-09-26)
* Menjawab tinjauan kedua, poin 3: perbandingan lokal dalam satu gempa. Untuk
* tiap gempa (tumpukan dari 3. temp/local_control_stacks.csv, sama dengan
* 70/22_local_matched), desa MMI >= VI dibandingkan desa dalam footprint yang
* sama dengan MMI 4-6. Pembanding yang terpapar MMI >= VI sampai dua gelombang
* sesudah onset dibuang. FE desa x tumpukan dan gelombang x tumpukan (dan varian
* provinsi x gelombang x tumpukan), tanpa dan dengan pola riwayat konflik pada
* semua gelombang pra-onset. Luaran gate dan komposit. SE klaster kabupaten.
* Output: 2. log/108b_local_withinquake_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/108b_local_withinquake_nb2005.log", replace text

import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated own_onset mmi
tempfile mem
save `mem'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
gen wave_num = .
forvalues k = 1/7 {
    local yr : word `k' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `k' + 1 if year_podes == `yr'
}
rename id_parent_2005 id_parent_2003
gen str2 prov2 = substr(id_parent_2003, 1, 2)
gen str4 kab4  = substr(id_parent_2003, 1, 4)
keep id_parent_2003 village_code wave_num prov2 kab4 conflict_any conflict_gate
drop if missing(conflict_any) | missing(conflict_gate)   // luaran hilang
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
keep if rel >= -4 & rel <= 2   // jendela tumpukan
* pembanding yang sendiri terpapar MMI>=VI sebelum akhir jendela dibuang
drop if treated == 0 & !missing(own_onset) & own_onset <= e_onset + 2
gen byte post = treated & rel >= 0
egen stack = group(event_id)
egen sv  = group(stack village_code)
egen sw  = group(stack wave_num)
egen spw = group(stack prov2 wave_num)
egen kab_g = group(kab4)
foreach y in conflict_any conflict_gate {
    local pat ""
    forvalues k = 4(-1)1 {
        gen _t = `y' if rel == -`k'
        bysort sv: egen _h`k' = max(_t)
        drop _t
        local pat "`pat' _h`k'"
    }
    egen h_`y' = group(`pat'), missing
    drop _h*
    egen shw_`y' = group(stack h_`y' wave_num), missing
}
quietly levelsof event_id
di as text "  RESULT gempa = " r(r)
egen byte vt = tag(sv)
count if vt & treated
di as text "  RESULT desa-gempa terpapar = " r(N)
count if vt & !treated
di as text "  RESULT desa-gempa pembanding = " r(N)

foreach y in conflict_gate conflict_any {
    foreach fe in sw spw {
        foreach h in none S {
            if "`h'" == "none" local ab "sv `fe'"
            else local ab "sv `fe' shw_`y'"
            quietly reghdfe `y' post, absorb(`ab') vce(cluster kab_g)
            di as text "  RESULT local `y' fe=`fe' hist=`h' = " %8.4f _b[post] " (" %6.4f _se[post] ")  p " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post])) "  N " e(N)
        }
    }
}
log close
