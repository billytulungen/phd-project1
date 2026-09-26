********************************************************************************
* 111_dcdh_episodic_history_nb2005.do   (baru, 2026-09-26)
* Estimand episodik (non-absorbing) untuk naskah World Development.
* Perlakuan: D_exposure_interval = 1 bila ada guncangan MMI >= VI dalam interval
* (pencacahan sebelumnya, pencacahan ini], di luar tahun ingatan (versi yang
* diperbaiki 2026-08-15 di 12b_merge_mmi_p2005.do). Bisa menyala lalu mati.
*   (A) dCdH (did_multiplegt_dyn), gelombang 2008-2024 (D teramati), efek 1-3
*       dan plasebo 1-2, klaster kabupaten; tanpa dan dengan tren provinsi
*       (trends_nonparam). Varian (A2): gelombang 2005 diisi D = 0 seperti
*       naskah lama.
*   (B) Selisih pra-guncangan: rata-rata Y_{t-1} pada sel D = 1 lawan D = 0
*       dalam gelombang dan provinsi yang sama (seleksi pada konflik lampau).
*   (C) Regresi episodik gelombang 2011-2024: FE desa + provinsi x gelombang,
*       lalu ditambah FE pola (Y_{t-1}, Y_{t-2}) x gelombang, dan versi tanpa
*       FE desa (pengondisian riwayat saja; pengapit Angrist-Pischke).
* Lag lewat indeks gelombang berurutan wave_num (bukan tahun), jadi L. aman.
* Tanpa bintang. Output: 2. log/111_dcdh_episodic_history_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/111_dcdh_episodic_history_nb2005.log", replace text
which did_multiplegt_dyn

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
keep village_code id_parent_2005 year_podes D_exposure_interval conflict_gate conflict_any
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
egen provwave = group(prov_g wave_num)
xtset village_code wave_num
rename D_exposure_interval D
tab year_podes D, missing

* ── (A) dCdH ────────────────────────────────────────────────────────────────
* Gelombang 2005 tidak punya interval teramati di panel (D hilang), jadi
* spesifikasi utama memakai 2008-2024.
foreach y in conflict_gate conflict_any {
    foreach tr in none prov {
        if "`tr'" == "none" local opt ""
        else local opt "trends_nonparam(prov_g)"
        capture noisily did_multiplegt_dyn `y' village_code wave_num D if wave_num >= 3, ///
            effects(3) placebo(2) cluster(kab_g) `opt' graph_off
        if _rc {
            di as text "  RESULT dcdh `y' tr=`tr' GAGAL rc=" _rc
            continue
        }
        forvalues k = 1/3 {
            di as text "  RESULT dcdh `y' tr=`tr' Effect_`k' = " %8.4f e(Effect_`k') " (" %6.4f e(se_effect_`k') ")  N_switch " e(N_switchers_effect_`k')
        }
        forvalues k = 1/2 {
            capture di as text "  RESULT dcdh `y' tr=`tr' Placebo_`k' = " %8.4f e(Placebo_`k') " (" %6.4f e(se_placebo_`k') ")"
        }
        capture di as text "  RESULT dcdh `y' tr=`tr' p_jointplacebo = " %6.4f e(p_jointplacebo)
        capture di as text "  RESULT dcdh `y' tr=`tr' Av_tot_effect = " %8.4f e(Av_tot_effect) " (" %6.4f e(se_avg_total_effect) ")"
    }
}
* (A2) seperti naskah lama: D = 0 di 2005
gen byte D0 = D
replace D0 = 0 if wave_num == 2   // asumsi naskah lama; tidak teramati
foreach y in conflict_gate conflict_any {
    capture noisily did_multiplegt_dyn `y' village_code wave_num D0, ///
        effects(3) placebo(2) cluster(kab_g) graph_off
    if _rc {
        di as text "  RESULT dcdh0 `y' GAGAL rc=" _rc
        continue
    }
    di as text "  RESULT dcdh0 `y' Effect_1 = " %8.4f e(Effect_1) " (" %6.4f e(se_effect_1) ")  Placebo_1 = " %8.4f e(Placebo_1) " (" %6.4f e(se_placebo_1) ")"
}

* ── (B) konflik lampau pada sel yang baru terguncang ────────────────────────
foreach y in conflict_gate conflict_any {
    gen l1_`y' = L.`y'
    gen l2_`y' = L2.`y'
    quietly summarize l1_`y' if D == 1 & wave_num >= 3
    local m1 = r(mean)
    local n1 = r(N)
    quietly summarize l1_`y' if D == 0 & wave_num >= 3
    di as text "  RESULT prelag `y': mean Y(t-1) D=1 " %6.4f `m1' " (N " `n1' ")  D=0 " %6.4f r(mean) " (N " r(N) ")"
    quietly reghdfe l1_`y' D if wave_num >= 3, absorb(provwave) vce(cluster kab_g)
    di as text "  RESULT prelag `y' within prov x wave: diff = " %8.4f _b[D] " (" %6.4f _se[D] ")"
}

* ── (C) regresi episodik dengan dan tanpa riwayat ───────────────────────────
foreach y in conflict_gate conflict_any {
    egen hw_`y' = group(l1_`y' l2_`y' wave_num)
    egen hpw_`y' = group(l1_`y' l2_`y' prov_g wave_num)
    local s "wave_num >= 4 & !missing(l1_`y', l2_`y', D)"
    quietly reghdfe `y' D if `s', absorb(village_code provwave) vce(cluster kab_g)
    di as text "  RESULT epi `y' fe=village+provwave hist=none = " %8.4f _b[D] " (" %6.4f _se[D] ")  N " e(N)
    quietly reghdfe `y' D if `s', absorb(village_code provwave hw_`y') vce(cluster kab_g)
    di as text "  RESULT epi `y' fe=village+provwave hist=2 = " %8.4f _b[D] " (" %6.4f _se[D] ")  N " e(N)
    quietly reghdfe `y' D if `s', absorb(hpw_`y') vce(cluster kab_g)
    di as text "  RESULT epi `y' fe=none hist=2xprov = " %8.4f _b[D] " (" %6.4f _se[D] ")  N " e(N)
    quietly reghdfe `y' D if `s', absorb(provwave) vce(cluster kab_g)
    di as text "  RESULT epi `y' fe=provwave only = " %8.4f _b[D] " (" %6.4f _se[D] ")  N " e(N)
}
log close
