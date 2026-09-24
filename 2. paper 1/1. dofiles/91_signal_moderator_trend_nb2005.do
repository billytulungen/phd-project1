********************************************************************************
* 91_signal_moderator_trend_nb2005.do   (baru, 2026-09-24)
* Tindak lanjut audit. Model moderator 76 (reghdfe y c.D_treat##c.sig05,
* absorb(desa, prov x gelombang)) tidak memuat tren sig05 x gelombang, sehingga
* tren diferensial desa bersinyal bisa terbaca sebagai interaksi D x sig05.
* Berkas ini menambahkan (i) sig05 x gelombang, (ii) sig05 x provinsi x
* gelombang, dan (iii) horse race dengan tren gelombang untuk tiap moderator.
* Persiapan data disalin persis dari 76. Output: 2. log/91_signal_moderator_trend_nb2005.log
********************************************************************************
version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/91_signal_moderator_trend_nb2005.log", replace text

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 3

* moderator pra-perlakuan: sinyal seluler pada gelombang 2005
gen _s05 = mblphn if wave_num == 2
bysort id_parent_2005: egen sig05 = max(_s05)
drop if missing(sig05)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen prov_id2 = group(prov2)
egen pw = group(prov_id2 wave_num)

quietly summarize sig05 if wave_num == 2
local share05 = r(mean)
local nvill   = r(N)
di as text _n "  RESULT share_signal_2005 = " %6.4f `share05' "   desa = " `nvill'

* moderator infrastruktur pembanding, semua dipatok pada 2005
foreach v in rd_asph police dist_district_cap {
    gen _b`v' = `v' if wave_num == 2
    bysort id_parent_2005: egen b_`v' = max(_b`v')
}
quietly summarize b_dist_district_cap
replace b_dist_district_cap = (b_dist_district_cap - r(mean))/r(sd)
gen byte b_road = (b_rd_asph > 0) if !missing(b_rd_asph)
gen byte b_pol  = (b_police  > 0) if !missing(b_police)

egen pws = group(prov_id2 wave_num sig05)

capture program drop _rep
program define _rep
    args tag
    local bi = _b[c.D_treat#c.sig05]
    local si = _se[c.D_treat#c.sig05]
    di as text "    RESULT `tag' main   = " %8.4f _b[D_treat] " (" %6.4f _se[D_treat] ")  p = " %6.4f 2*normal(-abs(_b[D_treat]/_se[D_treat]))
    di as text "    RESULT `tag' inter  = " %8.4f `bi' " (" %6.4f `si' ")  p = " %6.4f 2*normal(-abs(`bi'/`si'))
    quietly lincom D_treat + c.D_treat#c.sig05
    di as text "    RESULT `tag' withsig= " %8.4f r(estimate) " (" %6.4f r(se) ")  p = " %6.4f r(p) "   N = " e(N)
end

foreach y in conflict_any conflict_warga conflict_gate {
    di _n _dup(78) "="
    di "OUTCOME `y'"
    di _dup(78) "="
    di as text "  [0] replika 76: absorb(desa, prov x gelombang)"
    quietly reghdfe `y' c.D_treat##c.sig05, absorb(id_parent_2005 pw) vce(cluster id_parent_2005)
    _rep `y'_base
    di as text "  [1] + tren sig05 x gelombang"
    quietly reghdfe `y' c.D_treat##c.sig05, absorb(id_parent_2005 pw i.wave_num#c.sig05) vce(cluster id_parent_2005)
    _rep `y'_sigwave
    di as text "  [2] sig05 x provinsi x gelombang"
    quietly reghdfe `y' c.D_treat##c.sig05, absorb(id_parent_2005 pws) vce(cluster id_parent_2005)
    _rep `y'_sigprovwave
    di as text "  [3] horse race + tren gelombang tiap moderator"
    quietly reghdfe `y' c.D_treat##c.sig05 c.D_treat##c.b_road c.D_treat##c.b_pol ///
        c.D_treat##c.b_dist_district_cap, ///
        absorb(id_parent_2005 pw i.wave_num#c.sig05 i.wave_num#c.b_road ///
        i.wave_num#c.b_pol i.wave_num#c.b_dist_district_cap) vce(cluster id_parent_2005)
    _rep `y'_horse
    di as text "    RESULT `y'_horse road = " %8.4f _b[c.D_treat#c.b_road] " (" %6.4f _se[c.D_treat#c.b_road] ")  p = " %6.4f 2*normal(-abs(_b[c.D_treat#c.b_road]/_se[c.D_treat#c.b_road]))
}
log close
