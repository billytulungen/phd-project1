********************************************************************************
* AUDIT_22_onset_agg_riskset_nb2005.do
* Melengkapi tabel 2x2 inferensi tingkat gempa untuk margin onset:
*   prosedur   = {agregasi per gempa + block bootstrap} x {wild cluster bootstrap}
*   sampel     = {semua gelombang (paper sekarang)} x {himpunan berisiko}
* Wild bootstrap sudah dikerjakan di AUDIT_21. Di sini agregasi per gempa,
* mengikuti PERSIS prosedur 70_onset_shocklevel_nb2005.do, termasuk sel pemadanan
* yang lebih kasar yang dipakai di sana, supaya angkanya sebanding dengan +0,0078
* yang tercetak di paper.
* EKSPLORASI. Belum masuk paper. Tidak menulis tabel.
* Output: 2. log/AUDIT_22_onset_agg_riskset_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_22_onset_agg_riskset_nb2005.log", replace text
di _dup(78) "="
di "AUDIT_22_onset_agg_riskset_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated mmi
tempfile mem
save `mem'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num conflict_any pop rd_asph police dist_district_cap
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
gen byte D = treated * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
gen _prefl = conflict_any if rel < 0
bysort sv: egen ever_pre = max(_prefl)
replace ever_pre = 0 if missing(ever_pre)
gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
egen cell = group(stack_id pre_conf_m1)
bysort cell: egen has_t = max(treated)
bysort cell: egen has_c = max(1 - treated)
gen byte matched = (has_t == 1 & has_c == 1)
sort sv rel
by sv: gen int cum_prior = sum(conflict_any) - conflict_any
gen byte atrisk = (cum_prior == 0)

keep if matched == 1 & ever_pre == 0
tempfile BASE
save `BASE', replace

*-------------------------------------------------------------------------------
* Prosedur agregasi, dijalankan dua kali dengan definisi sampel berbeda.
*-------------------------------------------------------------------------------
foreach v in 1 2 {
    use `BASE', clear
    if `v' == 1 local lab "SAMPEL PAPER SEKARANG (semua gelombang)"
    if `v' == 2 {
        keep if atrisk == 1
        local lab "SAMPEL RISK SET (buang gelombang pasca-konflik pertama)"
    }
    di _n _dup(78) "="
    di "V`v'. `lab'"
    di _dup(78) "="
    qui count
    di as text "    V`v'_N baris = " r(N)
    qui levelsof stack_id, local(SL)
    di as text "    V`v'_events_in_design = " wordcount("`SL'")

    tempfile MD
    save `MD', replace
    tempname EB
    postfile `EB' double sid double b_e double n_treat using "3. temp/onset_event_a22_`v'.dta", replace
    foreach s of local SL {
        use `MD', clear
        keep if stack_id == `s'
        qui count if treated == 1 & post == 0
        local nt = r(N)
        if `nt' < 10 continue
        capture reghdfe conflict_any D, absorb(sv sw) vce(cluster village_code)
        if _rc continue
        post `EB' (`s') (_b[D]) (`nt')
    }
    postclose `EB'

    use "3. temp/onset_event_a22_`v'.dta", clear
    qui count
    local nev = r(N)
    di as text "    V`v'_events_estimated = `nev'"

    qui summ b_e [aw=n_treat]
    local wtd = r(mean)
    di as text "    V`v'_A treated_weighted_mean = " %8.5f `wtd'
    qui summ b_e
    di as text "    V`v'_B equal_event_mean      = " %8.5f r(mean)
    qui ttest b_e == 0
    di as text "    V`v'_C equal_event_p         = " %6.4f r(p)
    qui count if b_e > 0
    di as text "    V`v'_D events_positive       = " r(N) "/`nev'"

    local lomin = 99
    local lomax = -99
    forvalues i = 1/`nev' {
        qui summ b_e [aw=n_treat] if _n != `i'
        if r(mean) < `lomin' local lomin = r(mean)
        if r(mean) > `lomax' local lomax = r(mean)
    }
    di as text "    V`v'_E leave_one_out_range   = [" %8.5f `lomin' ", " %8.5f `lomax' "]"

    tempfile bd
    tempname bpf
    postfile `bpf' double tb using `bd', replace
    set seed 42
    local B = 2000
    forvalues b = 1/`B' {
        preserve
            bsample
            qui summ b_e [aw=n_treat]
            post `bpf' (r(mean))
        restore
    }
    postclose `bpf'
    use `bd', clear
    qui summ tb
    di as text "    V`v'_F block_bootstrap_SE    = " %8.5f r(sd) "   (B=`B')"
    _pctile tb, p(2.5 97.5)
    di as text "    V`v'_G block_bootstrap_CI    = [" %8.5f r(r1) ", " %8.5f r(r2) "]"
    qui count if tb <= 0
    local pb = 2*min(r(N)/`B', 1 - r(N)/`B')
    di as text "    V`v'_H block_bootstrap_p     = " %6.4f `pb'
}

di _n _dup(78) "="
di "AUDIT_22_onset_agg_riskset_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
