********************************************************************************
* 89_cohort_eventstudy_nb2005.do   (baru, 2026-09-24)
* Tindak lanjut audit.
* (A) Event study per kohort di bawah spesifikasi preferensi (desa + prov x
*     gelombang, kohort vs never-treated), SEMUA kohort termasuk 2014 (G5) yang
*     dihilangkan naskah, lalu HonestDiD RM untuk kohort 2021 (G7) yang memikul
*     estimasi utama. Mempromosikan diagnostics/zz_cohort_pretrends ke pipeline.
* (B) Uji gabungan lag2-lag4 pada event study berkovariat 23_preferred, yang
*     menggantikan "p = 0.38" yang ter-hardcode di build_preferred_table.py.
* Output: 2. log/89_cohort_eventstudy_nb2005.log
********************************************************************************
version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/89_cohort_eventstudy_nb2005.log", replace text

di _n "=============== (A) PER-COHORT EVENT STUDY ==============="
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 0/6 {
    local yr : word `=`i'+1' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `=`i'+2' if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
gen str4 prov4 = substr(id_parent_2005, 1, 2)
egen _pid = group(prov4)
egen provwave = group(_pid wave_num)


preserve
keep if wave_num == 2
tab g_wave
restore

foreach y in conflict_gate conflict_any {
  forvalues g = 3/8 {
    preserve
    keep if g_wave == `g' | g_wave == 0
    quietly count if g_wave == `g' & wave_num == 2
    local nv = r(N)
    gen rel = wave_num - `g' if g_wave == `g'
    replace rel = -1 if g_wave == 0
    quietly levelsof rel if g_wave == `g' & rel != -1, local(RL)
    local terms ""
    local leads ""
    local nL = 0
    local nP = 0
    foreach r of local RL {
        local tag = cond(`r' < 0, "m" + string(abs(`r')), "p" + string(`r'))
        quietly gen byte _d`tag' = (rel == `r') & g_wave == `g'
        local terms "`terms' _d`tag'"
        if `r' < 0 {
            local leads "`leads' _d`tag'"
            local ++nL
        }
        else local ++nP
    }
    quietly reghdfe `y' `terms', absorb(village_code provwave) vce(cluster village_code)
    di as text _n "  ---- `y' | G`g' (desa = `nv') ----"
    foreach t of local terms {
        di as text "    RESULT G`g'_`y' `t' = " %9.5f _b[`t'] " (" %8.5f _se[`t'] ")  p=" %6.4f 2*ttail(e(df_r),abs(_b[`t']/_se[`t']))
    }
    if `nL' > 0 {
        quietly test `leads'
        di as text "    RESULT G`g'_`y' joint_leads F=" %8.3f r(F) "  p=" %6.4f r(p)
    }
    if `g' == 7 {
        local a1 = `nL' + 1
        local a2 = `nL' + `nP'
        matrix lv1 = J(`nP', 1, 0)
        matrix lv1[1,1] = 1
        matrix lv2 = J(`nP', 1, 0)
        matrix lv2[1,1] = 0.5
        matrix lv2[2,1] = 0.5
        di as text "    -- HonestDiD RM G7 `y', target t0 --"
        capture noisily honestdid, pre(1/`nL') post(`a1'/`a2') l_vec(lv1) mvec(0(0.05)0.5) delta(rm)
        di as text "    -- HonestDiD RM G7 `y', target mean(t0,t1) --"
        capture noisily honestdid, pre(1/`nL') post(`a1'/`a2') l_vec(lv2) mvec(0(0.05)0.5) delta(rm)
    }
    restore
  }
}

di _n "=============== (B) LAG2-LAG4 JOINT TEST (23_preferred spec) ==============="
global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

clear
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
gen byte always = (g_wave == 2)
gen byte D_abs = (wave_num >= g_wave & g_wave > 0)
gen rel = wave_num - g_wave if g_wave > 0
foreach k in 4 3 2 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(lead`k')
}
foreach k in 0 1 2 3 4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(lag`k')
}

* DITAMBAHKAN 2026-08-27. Relative time membentang -6..+5, tetapi hanya lead2-4
* dan lag0-4 yang diberi dummy. Akibatnya sel rel=-6, -5 DAN rel=+5 jatuh ke
* kategori referensi bersama rel=-1, sehingga baseline yang jadi pembanding
* seluruh lead memuat observasi PASCA-perlakuan. Uji pra-tren p=0.462 yang
* menjadi dasar pemilihan spesifikasi dihitung terhadap referensi tercemar itu.
* Bin ujung membuat referensi murni rel=-1.
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar  = (rel >= 5)  if !mi(rel)
replace lagfar  = 0 if mi(lagfar)

foreach y in conflict_any conflict_warga {
    qui reghdfe `y' leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar $ctrl_bxw ///
        if always==0, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  RESULT `y' lag0=" %8.5f _b[lag0] "  lag1=" %8.5f _b[lag1] "  N=" e(N)
    qui test lag2 lag3 lag4
    di as text "  RESULT `y' joint lag2-lag4 F=" %7.3f r(F) "  p=" %6.4f r(p)
    qui test lag2 lag3 lag4 lagfar
    di as text "  RESULT `y' joint lag2-lag4+lagfar F=" %7.3f r(F) "  p=" %6.4f r(p)
}
log close
