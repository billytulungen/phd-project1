********************************************************************************
* AUDIT_06_onset_share_nb2005.do
* Klaim abstrak: "sembilan dari sepuluh desa terpapar tanpa konflik sebelumnya".
* Dihitung ulang pada desain yang menghasilkan angka onset (+0,0070), yaitu
* DiD terpadan dalam-gempa, bukan pada kerangka staggered.
* Output: 2. log/AUDIT_06_onset_share_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_06_onset_share_nb2005.log", replace text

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
keep id_parent_2003 village_code wave_num conflict_any conflict_warga pop rd_asph police dist_district_cap
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)

gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
gen _prefl = conflict_any if rel < 0
bysort sv: egen ever_pre = max(_prefl)
replace ever_pre = 0 if missing(ever_pre)
foreach c in pop rd_asph police dist_district_cap {
    gen _b`c' = `c' if rel == -1
    bysort sv: egen base_`c' = mean(_b`c')
}
drop if missing(pre_conf_m1)
gen byte isbase = (rel == -1)
xtile _pt = base_pop if isbase, nq(3)
bysort sv: egen pop_t = max(_pt)
gen byte road_b = (base_rd_asph > 0) if !missing(base_rd_asph)
gen byte pol_b  = (base_police > 0) if !missing(base_police)
egen mcell = group(stack_id pre_conf_m1 ever_pre pop_t road_b pol_b)
bysort mcell: egen has_t = max(treated == 1)
bysort mcell: egen has_c = max(treated == 0)
gen byte matched = (has_t == 1 & has_c == 1)

di as text _newline "==== PANGSA DESA TERPAPAR TANPA KONFLIK SEBELUMNYA ===="

* (a) pasangan desa x gempa terpadan, sisi terpapar
qui count if matched == 1 & treated == 1 & rel == -1
local den = r(N)
qui count if matched == 1 & treated == 1 & rel == -1 & ever_pre == 0
di as text "  AUDIT onset_treated_pairs = `den'"
di as text "  AUDIT onset_treated_pairs_noprior = " r(N)
di as text "  AUDIT onset_share_pairs = " %6.4f r(N)/`den'

* (b) desa unik (satu desa bisa muncul di lebih dari satu gempa)
preserve
    qui keep if matched == 1 & treated == 1
    bysort village_code: egen byte anyprior = max(ever_pre)
    keep village_code anyprior
    duplicates drop
    qui count
    local dv = r(N)
    qui count if anyprior == 0
    di as text "  AUDIT onset_treated_villages = `dv'"
    di as text "  AUDIT onset_treated_villages_noprior = " r(N)
    di as text "  AUDIT onset_share_villages = " %6.4f r(N)/`dv'
restore

* (c) desa-gelombang pasca-perlakuan, yang jadi dasar N di Panel A
qui count if matched == 1 & ever_pre == 0
local a = r(N)
qui count if matched == 1 & ever_pre == 1
di as text "  AUDIT onset_obs_noprior = `a'"
di as text "  AUDIT onset_obs_prior = " r(N)
di as text "  AUDIT onset_share_obs = " %6.4f `a'/(`a' + r(N))

* (d) jumlah gempa dengan dukungan terpadan
qui levelsof stack_id if matched == 1, local(ms)
di as text "  AUDIT onset_matched_events = " wordcount("`ms'")
log close
