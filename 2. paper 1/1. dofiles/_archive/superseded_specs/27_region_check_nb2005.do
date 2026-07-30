********************************************************************************
* 27_region_check_nb2005.do
* Author question: are the "prior-conflict" villages that carry the recurrence
* effect clustered in specific regions (Aceh/Maluku/Sulawesi), and does controlling
* for region trends change the finding? Village fixed effects already absorb region
* LEVELS, so the meaningful test is province x wave fixed effects (region-specific
* TRENDS). We (1) map where ever-conflict villages are by province, and (2) re-run
* the onset/recurrence split adding province x wave FE.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/firstexp_windowed_nb2005.dta
* Output: 2. log/27_region_check_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/27_region_check_nb2005.log", replace text

di as text "==== Region check for the recurrence finding — $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
gen str2 prov = substr(id_parent_2003, 1, 2)
egen provgrp = group(prov)

xtset village_code wave_num
gen L_conf = L.conflict_any
by village_code (wave_num): gen _cum = sum(conflict_any)
gen byte ever_prior = (_cum - conflict_any) > 0
by village_code: egen byte ever_conf_vill = max(conflict_any)
by village_code: egen byte treated_vill = max(D_treat)

* =====================================================================
di as text ""
di as text "==== (1) WHERE are the ever-conflict villages? (village level) ===="
* build a one-row-per-village file (avoids nested preserve)
preserve
    bysort village_code: keep if _n == 1
    keep village_code prov ever_conf_vill
    tempfile vl
    save `vl'
restore

preserve
    use `vl', clear
    count
    local NV = r(N)
    count if ever_conf_vill == 1
    local NC = r(N)
    di as text "  villages total = `NV'  ever-conflict = `NC'  (" %4.1f 100*`NC'/`NV' "%)"
restore

di as text ""
di as text "  --- ever-conflict villages by province (top provinces) ---"
di as text "  (BPS codes: 11=Aceh, 12-13=N/W.Sumatra, 51-53=Bali/NTB/NTT, 71-76=Sulawesi, 81-82=Maluku)"
preserve
    use `vl', clear
    keep if ever_conf_vill == 1
    contract prov, freq(n_everconf)
    gsort -n_everconf
    egen tot = total(n_everconf)
    gen share = 100*n_everconf/tot
    gen cumsh = sum(share)
    list prov n_everconf share cumsh in 1/12, noobs
    di as text "  top-5 provinces = " %4.1f cumsh[5] "%  top-10 = " %4.1f cumsh[10] "% of ever-conflict villages"
restore

di as text ""
di as text "  --- within-province share of villages EVER reporting conflict (top by count) ---"
preserve
    use `vl', clear
    contract prov ever_conf_vill, freq(nn)
    reshape wide nn, i(prov) j(ever_conf_vill)
    replace nn0 = 0 if missing(nn0)
    replace nn1 = 0 if missing(nn1)
    gen rate = 100*nn1/(nn0+nn1)
    gen tot = nn0+nn1
    gsort -nn1
    list prov nn1 tot rate in 1/12, noobs
restore

* =====================================================================
di as text ""
di as text "==== (2) onset/recurrence split WITH province x wave FE (region trends) ===="
egen prov_wave = group(provgrp wave_num)

di as text "  -- village + wave FE (baseline, from do-file 26) vs + province x wave FE --"
foreach spec in "village_code wave_num" "village_code prov_wave" {
    local tag = cond("`spec'"=="village_code wave_num", "vill+wave", "vill+provXwave")
    di as text "  [`tag']"
    quietly reghdfe conflict_any D_treat if L_conf==0, absorb(`spec') vce(cluster village_code)
    di as text "    onset all:            D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
    quietly reghdfe conflict_any D_treat if L_conf==0 & ever_prior==0, absorb(`spec') vce(cluster village_code)
    di as text "    onset never-prior:    D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
    quietly reghdfe conflict_any D_treat if L_conf==0 & ever_prior==1, absorb(`spec') vce(cluster village_code)
    di as text "    onset older-history:  D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
    quietly reghdfe conflict_any D_treat if L_conf==1, absorb(`spec') vce(cluster village_code)
    di as text "    recurrence:           D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
}

di as text "27_region_check_nb2005.do DONE $S_DATE $S_TIME"
log close
