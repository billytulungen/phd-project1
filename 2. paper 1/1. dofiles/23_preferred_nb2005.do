********************************************************************************
* 23_preferred_nb2005.do   (baru, 2026-08-24)
* Spesifikasi preferensi: FE provinsi x gelombang, kohort always-treated dibuang.
* Dipilih dengan kriteria yang ditetapkan lebih dulu -- spesifikasi paling
* sederhana yang memenuhi uji tren paralel bersyarat -- bukan berdasarkan besaran.
* Output: 3. temp/preferred_nb2005.csv
********************************************************************************
version 19
clear all
set more off
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/23_preferred_nb2005.log", replace text
global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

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

tempname pf
postfile `pf' str16 outcome str12 spec double b se p pre_p premean n ///
    using "3. temp/preferred_nb2005.dta", replace
foreach y in conflict_any conflict_warga {
    qui su `y' if rel < 0 & !mi(rel)
    local pm = r(mean)
    * pre-trend jendela preferensi
    qui reghdfe `y' leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar ///
        $ctrl_bxw if always==0, absorb(village_code prov#wave_num) vce(cluster village_code)
    qui test lead4 lead3 lead2
    di as text "  RESULT `y' joint pretrend (bin ujung): F=" %7.3f r(F) "  p=" %6.4f r(p)
    di as text "  RESULT `y' lag0=" %8.5f _b[lag0] "  lag1=" %8.5f _b[lag1]
    local pp = r(p)
    local N  = e(N)
    foreach v in lag0 lag1 {
        post `pf' ("`y'") ("`v'") (_b[`v']) (_se[`v']) ///
            (2*ttail(e(df_r),abs(_b[`v']/_se[`v']))) (`pp') (`pm') (`N')
    }
    * absorbing, dgn dan tanpa kontrol
    qui reghdfe `y' D_abs $ctrl_bxw if always==0, absorb(village_code prov#wave_num) vce(cluster village_code)
    post `pf' ("`y'") ("abs_ctrl") (_b[D_abs]) (_se[D_abs]) ///
        (2*ttail(e(df_r),abs(_b[D_abs]/_se[D_abs]))) (`pp') (`pm') (e(N))
    qui reghdfe `y' D_abs if always==0, absorb(village_code prov#wave_num) vce(cluster village_code)
    post `pf' ("`y'") ("abs_noctrl") (_b[D_abs]) (_se[D_abs]) ///
        (2*ttail(e(df_r),abs(_b[D_abs]/_se[D_abs]))) (`pp') (`pm') (e(N))
}
postclose `pf'
use "3. temp/preferred_nb2005.dta", clear
list, noobs
export delimited using "3. temp/preferred_nb2005.csv", replace
log close
