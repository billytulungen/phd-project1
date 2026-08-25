********************************************************************************
* zz_fable2c_diag2.do
* Fable-2c audit Part B: controls coverage, treated-cluster counts, outcome
* definition dependence (2008+ restriction), rel==-2 retention.
* Mirrors 06_analysis_main_windowed_nb2005.do build exactly. READ-ONLY.
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_fable2c_diag2.log", replace text

global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* ── build exactly as 06_analysis_main_windowed_nb2005.do ─────────────────────
import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
tempfile expo
save `expo'

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1 {
    replace `v' = 0 if missing(`v')
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

*=======================================================================
di as res _n "===== S1. sample and treated-cluster counts ====="
*=======================================================================
count
di "  in_sample rows: " r(N)
count if d6_w1 == 1
di "  treated village-waves (d6_w1==1): " r(N)
count if D_treat == 1
di "  treated village-waves (D_treat==1): " r(N)
preserve
    bys village_code: egen byte ever_d6 = max(d6_w1)
    bys village_code: egen byte ever_Dt = max(D_treat)
    keep if wave_num == 2
    count
    di "  villages: " r(N)
    count if ever_d6 == 1
    di "  villages ever d6_w1==1: " r(N)
    count if ever_Dt == 1
    di "  villages ever D_treat==1: " r(N)
restore
tab g_wave, m

*=======================================================================
di as res _n "===== S2. outcome definitions by wave ====="
*=======================================================================
tabstat conflict_any conflict_intergroup conflict_warga, by(year_podes) stat(mean n) format(%9.4f)
count if conflict_any != conflict_intergroup & !mi(conflict_any) & !mi(conflict_intergroup)
di "  rows where conflict_any != conflict_intergroup: " r(N)

*=======================================================================
di as res _n "===== S3. baseline-control coverage (missing-b0 deletion) ====="
*=======================================================================
gen byte miss_b0 = mi(b0_rd_asph) | mi(b0_any_hh_elec) | mi(b0_internet) | ///
                   mi(b0_police) | mi(b0_pusk_avail) | mi(b0_n_schl_prm) | ///
                   mi(b0_dist_district_cap)
count if miss_b0
di "  rows with ANY missing b0 control: " r(N) " of " _N
tab wave_num miss_b0, m
preserve
    keep if wave_num == 2
    count if miss_b0
    di "  villages missing b0: " r(N)
    count if miss_b0 & g_wave > 0
    di "  EVER-TREATED villages missing b0 (dropped from controlled ES/CS): " r(N)
    count if g_wave > 0
    di "  ever-treated villages total: " r(N)
restore
* rel = -2 retention under controls
gen rel = wave_num - g_wave if g_wave > 0
count if rel == -2
local n_rel2 = r(N)
count if rel == -2 & miss_b0
di "  rel==-2 obs: `n_rel2' ; of which dropped by missing b0: " r(N)
count if rel == -2 & wave_num == 2
di "  rel==-2 obs that sit in wave 2005 (first wave): " r(N)

*=======================================================================
di as res _n "===== S4. replicate headline (full sample) ====="
*=======================================================================
reghdfe conflict_any d6_w1 $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di "  [FULL ctrl]   d6_w1: " %8.5f _b[d6_w1] " (" %7.5f _se[d6_w1] ")  N=" e(N)
reghdfe conflict_any d6_w1, absorb(village_code wave_num) vce(cluster village_code)
di "  [FULL noctrl] d6_w1: " %8.5f _b[d6_w1] " (" %7.5f _se[d6_w1] ")  N=" e(N)
reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di "  [FULL ctrl]   D_treat: " %8.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  N=" e(N)
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di "  [FULL noctrl] D_treat: " %8.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  N=" e(N)

*=======================================================================
di as res _n "===== S5. 2008+ ONLY (homogeneous outcome definition) ====="
*=======================================================================
reghdfe conflict_any d6_w1 $ctrl_bxw if year_podes >= 2008, absorb(village_code wave_num) vce(cluster village_code)
di "  [2008+ ctrl]   d6_w1: " %8.5f _b[d6_w1] " (" %7.5f _se[d6_w1] ")  N=" e(N)
reghdfe conflict_any d6_w1 if year_podes >= 2008, absorb(village_code wave_num) vce(cluster village_code)
di "  [2008+ noctrl] d6_w1: " %8.5f _b[d6_w1] " (" %7.5f _se[d6_w1] ")  N=" e(N)
reghdfe conflict_any D_treat $ctrl_bxw if year_podes >= 2008, absorb(village_code wave_num) vce(cluster village_code)
di "  [2008+ ctrl]   D_treat: " %8.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  N=" e(N)
reghdfe conflict_any D_treat if year_podes >= 2008, absorb(village_code wave_num) vce(cluster village_code)
di "  [2008+ noctrl] D_treat: " %8.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  N=" e(N)
reghdfe conflict_warga d6_w1 $ctrl_bxw if year_podes >= 2008, absorb(village_code wave_num) vce(cluster village_code)
di "  [2008+ ctrl]   warga d6_w1: " %8.5f _b[d6_w1] " (" %7.5f _se[d6_w1] ")  N=" e(N)
reghdfe conflict_warga d6_w1 $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
di "  [FULL  ctrl]   warga d6_w1: " %8.5f _b[d6_w1] " (" %7.5f _se[d6_w1] ")  N=" e(N)

*=======================================================================
di as res _n "===== S6. 2008+ with always-treated dropped (mirror robust_extra) ====="
*=======================================================================
reghdfe conflict_any D_treat $ctrl_bxw if g_wave != 2, absorb(village_code wave_num) vce(cluster village_code)
di "  [FULL ctrl dropG2]  D_treat: " %8.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  N=" e(N)
reghdfe conflict_any D_treat $ctrl_bxw if g_wave != 2 & year_podes >= 2008, absorb(village_code wave_num) vce(cluster village_code)
di "  [2008+ ctrl dropG2] D_treat: " %8.5f _b[D_treat] " (" %7.5f _se[D_treat] ")  N=" e(N)

log close
