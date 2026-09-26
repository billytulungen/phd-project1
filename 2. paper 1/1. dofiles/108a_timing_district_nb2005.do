********************************************************************************
* 108a_timing_district_nb2005.do   (baru, 2026-09-26)
* Menjawab tinjauan kedua, poin 1 dan 6, pada desain stacked (tumpukan = 98).
*   (A) Waktu gempa terhadap jendela ingatan: jarak (bulan) antara tanggal gempa
*       pertama dan awal jendela ingatan 12 bulan gelombang paparan pertama
*       (pencacahan 1 Mei). Kelas: di dalam jendela; 1-12; 13-24; >24 bulan
*       sebelum jendela. Efek per kelas, tanpa dan dengan riwayat seluruh jalur.
*   (B) FE kabupaten x gelombang x tumpukan menggantikan provinsi x gelombang.
* Tanpa bintang. Output: 2. log/108a_timing_district_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/108a_timing_district_nb2005.log", replace text

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
tempfile crime
save `crime'

import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1 2)
gen qdate = date(first_event_date, "YMD")
format qdate %td
keep id_parent_2005 qdate onset_wave
duplicates drop id_parent_2005, force
tempfile assign
save `assign'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // always-treated: tanpa pra-periode
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
merge m:1 id_parent_2005 using `assign', keep(master match) nogenerate
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate crime_theft qdate onset_wave
tempfile base
save `base'

* ── bangun tumpukan ─────────────────────────────────────────────────────────
tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    gen byte post = (g_wave == `g' & wave_num >= `g')
    foreach v in conflict_any conflict_gate crime_theft {
        * pola riwayat penuh (S) dan dua gelombang terakhir (L)
        local sS ""
        local sL ""
        forvalues w = 2/`=`g'-1' {
            gen _t = `v' if wave_num == `w'
            bysort village_code: egen _h`w' = max(_t)
            drop _t
            local sS "`sS' _h`w'"
            if `w' >= `g' - 2 local sL "`sL' _h`w'"
        }
        egen hS_`v' = group(`sS'), missing
        egen hL_`v' = group(`sL'), missing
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
foreach v in conflict_any conflict_gate crime_theft {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
    egen sLw_`v' = group(stack hL_`v' wave_num), missing
}
count
di as text "  RESULT N stacked = " r(N)
tab stack if post == 1 & wave_num == stack


* ── (A) waktu gempa terhadap jendela ingatan ───────────────────────────────
gen wyear = .
local yy = 0
foreach y in 2008 2011 2014 2018 2021 2024 {
    local ++yy
    replace wyear = `y' if stack == `yy' + 2
}
gen wstart = mdy(5, 1, wyear - 1)
gen gapm = (wstart - qdate) / 30.44 if g_wave == stack
gen byte tclass = .
replace tclass = 1 if g_wave == stack & gapm <= 0
replace tclass = 2 if g_wave == stack & gapm > 0  & gapm <= 12
replace tclass = 3 if g_wave == stack & gapm > 12 & gapm <= 24
replace tclass = 4 if g_wave == stack & gapm > 24 & !missing(gapm)
di as text "  cek pemetaan: g_wave vs onset_wave (desa terpapar, satu baris per desa-tumpukan)"
egen byte vt = tag(sv)
tab stack onset_wave if vt & g_wave == stack, missing
tab stack tclass if vt & g_wave == stack, missing
summarize gapm if vt & g_wave == stack, detail
forvalues c = 1/4 {
    gen byte post_c`c' = post & tclass == `c'
}
foreach y in conflict_gate conflict_any {
    foreach h in none S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw sSw_`y'"
        quietly reghdfe `y' post_c1 post_c2 post_c3 post_c4, absorb(`ab') vce(cluster kab_g)
        di as text "  RESULT timing `y' hist=`h': inside " %7.4f _b[post_c1] " (" %6.4f _se[post_c1] ")  1-12m " %7.4f _b[post_c2] " (" %6.4f _se[post_c2] ")  13-24m " %7.4f _b[post_c3] " (" %6.4f _se[post_c3] ")  >24m " %7.4f _b[post_c4] " (" %6.4f _se[post_c4] ")"
    }
}

* ── (B) FE kabupaten x gelombang ────────────────────────────────────────────
egen skw = group(stack kab_g wave_num)
foreach y in conflict_gate conflict_any {
    foreach h in none S {
        if "`h'" == "none" local ab "sv skw"
        else local ab "sv skw sSw_`y'"
        quietly reghdfe `y' post, absorb(`ab') vce(cluster kab_g)
        di as text "  RESULT district `y' hist=`h' = " %8.4f _b[post] " (" %6.4f _se[post] ")  p " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post])) "  N " e(N)
    }
}
log close
