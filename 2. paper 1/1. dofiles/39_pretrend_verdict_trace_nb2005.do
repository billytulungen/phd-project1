********************************************************************************
* 39_pretrend_verdict_trace_nb2005.do   (baru, 2026-09-23)
*
* MENGAPA ADA. Subseksi "The pre-trend verdict across estimator families" memuat
* sepuluh lebih statistik dari lima keluarga estimator dan DUA struktur FE, tapi
* tidak satu pun tertelusur ke log produser tersendiri: semuanya hanya muncul di
* log master. Itu persis titik buta tempat angka "pernah benar" bertahan setelah
* panel dibangun ulang. Berkas ini MENJALANKAN ULANG setiap klaim supaya bisa
* dicocokkan satu per satu dengan naskah.
*
* Tidak menulis tabel dan tidak menyalin apa pun; keluarannya hanya baris RESULT
* di log, untuk dibandingkan dengan naskah.
********************************************************************************
version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/39_pretrend_verdict_trace_nb2005.log", replace text

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)
egen provwave = group(prov wave_num)
gen byte always = (g_wave == 2)
gen rel = wave_num - g_wave if g_wave > 0
xtset village_code wave_num

di as result _n "############ KLAIM 6: dinamis OLS, prov x wave, p=0.68 / 0.66 ############"
preserve
drop if always == 1
foreach k in 4 3 2 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(lead`k')
}
foreach k in 0 1 2 3 4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(lag`k')
}
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar = (rel >= 5) if !mi(rel)
replace lagfar = 0 if mi(lagfar)
foreach y in conflict_any conflict_warga {
    quietly reghdfe `y' leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar, ///
        absorb(village_code provwave) vce(cluster village_code)
    quietly test leadfar lead4 lead3 lead2
    di as text "  RESULT K6 `y' provwave joint-leads-incl-binned F=" %7.3f r(F) "  p=" %6.4f r(p)
    quietly test lead4 lead3 lead2
    di as text "  RESULT K6 `y' provwave joint-leads-interior F=" %7.3f r(F) "  p=" %6.4f r(p)
}
restore

di as result _n "############ KLAIM 1-2: csdid, FE gelombang, chi2(15) ############"
foreach y in conflict_any conflict_warga {
    capture noisily {
        quietly csdid `y', ivar(village_code) time(wave_num) gvar(g_wave) long2 agg(event)
        estat pretrend
        di as text "  RESULT K12 `y' csdid pretrend chi2=" %8.3f r(chi2) "  df=" r(df) "  p=" %7.5f r(p)
    }
    if _rc di as error "  K12 `y' GAGAL rc=" _rc
}

di as result _n "############ KLAIM 3 & 8: did_imputation (Borusyak dkk.) ############"
gen Ei = g_wave if g_wave >= 3
foreach y in conflict_any {
    capture noisily {
        di as text "  -- `y', FE gelombang --"
        did_imputation `y' village_code wave_num Ei, pretrends(3) minn(0)
        di as text "  RESULT K3 `y' imputation wave-FE pretrends printed above"
        di as text "  -- `y', + FE prov x gelombang --"
        did_imputation `y' village_code wave_num Ei, pretrends(3) minn(0) fe(provwave)
        di as text "  RESULT K8 `y' imputation provwave printed above"
    }
    if _rc di as error "  K3/K8 `y' GAGAL rc=" _rc
}

di as result _n "############ KLAIM 4 & 7: eventstudyinteract (Sun-Abraham) ############"
gen byte nevertreated = (g_wave == 0)
foreach k in 4 3 2 {
    gen byte sa_lead`k' = (rel == -`k') if !mi(rel)
    replace sa_lead`k' = 0 if mi(sa_lead`k')
}
foreach k in 0 1 2 3 4 {
    gen byte sa_lag`k' = (rel == `k') if !mi(rel)
    replace sa_lag`k' = 0 if mi(sa_lag`k')
}
foreach fe in wave_num provwave {
    capture noisily {
        eventstudyinteract conflict_any sa_lead4 sa_lead3 sa_lead2 sa_lag0 sa_lag1 sa_lag2 sa_lag3 sa_lag4, ///
            cohort(g_wave) control_cohort(nevertreated) absorb(village_code `fe') vce(cluster village_code)
        matrix bb = e(b_iw)
        matrix VV = e(V_iw)
        di as text "  RESULT K47 conflict_any SA `fe' lead4=" %9.5f bb[1,1] " lead3=" %9.5f bb[1,2] " lead2=" %9.5f bb[1,3]
        di as text "     se: " %9.5f sqrt(VV[1,1]) " " %9.5f sqrt(VV[2,2]) " " %9.5f sqrt(VV[3,3])
    }
    if _rc di as error "  K4/K7 SA `fe' GAGAL rc=" _rc
}

di as text _newline "39_pretrend_verdict_trace_nb2005.do DONE $S_DATE $S_TIME"
log close
