*===============================================================================
* 68_cs_province_cluster_nb2005.do
* Paper mengklaim "pooled CS(2021) ATT does not reject under the same bootstrap
* (p = 0.16)". Audit menemukan angka itu hardcoded di string exporter dan tidak
* pernah dihitung. Do-file ini menghitung inferensi tingkat provinsi untuk ATT
* CS yang benar-benar bisa dihitung: klaster provinsi pada csdid.
*===============================================================================
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/68_cs_province_cluster_nb2005.log", replace text
di _dup(70) "="
di "68_cs_province_cluster_nb2005.do  START  $S_DATE $S_TIME"
di _dup(70) "="

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen byte wave_num = .
forvalues k = 1/7 {
    local yr : word `k' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `k' + 1 if year_podes == `yr'
}
drop if mi(wave_num)
preserve
    import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1) varnames(1)
    keep id_parent_2005 onset_wave
    keep if inrange(onset_wave, 2, 8)
    duplicates drop id_parent_2005, force
    tempfile E
    save `E'
restore
merge m:1 id_parent_2005 using `E', keep(master match) nogen
gen byte g_wave = cond(mi(onset_wave), 0, onset_wave)
drop if g_wave == 2
egen long vid = group(id_parent_2005)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen provg = group(prov2)
xtset vid wave_num
qui levelsof provg, local(PL)
di as text "  provinsi = " `: word count `PL''

global CB "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

foreach y in conflict_any conflict_warga {
    di _n _dup(70) "-"
    di as text "  `y'"
    * (i) baseline: klaster desa (bawaan csdid)
    capture noisily csdid `y' $CB, ivar(vid) time(wave_num) gvar(g_wave) method(dripw) notyet long2
    if !_rc {
        qui csdid_estat simple
        matrix S = r(table)
        di as text "    RESULT `y' klaster-desa  ATT=" %9.5f S[1,1] " (SE " %8.5f S[2,1] ") p=" %6.4f S[4,1]
    }
    * (ii) klaster provinsi
    capture noisily csdid `y' $CB, ivar(vid) time(wave_num) gvar(g_wave) method(dripw) notyet long2 cluster(provg)
    if _rc {
        di as error "    csdid cluster(provg) GAGAL rc=" _rc
    }
    else {
        qui csdid_estat simple
        matrix S2 = r(table)
        di as text "    RESULT `y' klaster-PROVINSI ATT=" %9.5f S2[1,1] " (SE " %8.5f S2[2,1] ") p=" %6.4f S2[4,1]
    }
}

di _n _dup(70) "="
di "68_cs_province_cluster_nb2005.do  DONE  $S_DATE $S_TIME"
log close
