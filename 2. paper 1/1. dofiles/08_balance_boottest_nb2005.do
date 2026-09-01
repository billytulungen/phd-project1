* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_balance_boottest_nb2005.do
* (A) PRE-TREATMENT BALANCE at the 2005 wave: eventually-treated (g_wave 3-8)
*     vs never-treated within KRB Medium/High. Means + normalized difference.
* (B) WILD CLUSTER BOOTSTRAP (boottest, Webb weights) for the province-level
*     clustering of the absorbing TWFE (only 18 clusters).
* (Brace-free.) Output: 2. log/08_balance_boottest_nb2005.log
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
log using "2. log/08_balance_boottest_nb2005.log", replace text

di as text "==== Balance (2005 wave) + wild cluster bootstrap ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2
gen byte evtreat = (g_wave >= 3 & g_wave <= 8)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
gen prov = real(substr(id_parent_2003,1,2))

* ================= (A) balance at the 2005 baseline wave =================
preserve
keep if year_podes == 2005
di as text " "
di as text "==== BALANCE at 2005 wave: evtreat(1) vs never(0) ===="
di as text "  N evtreat: "
count if evtreat == 1
di as text "  N never: "
count if evtreat == 0

* variables measured in levels at the 2005 wave
summarize conflict_any if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize conflict_any if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL conflict_any: T=" %9.4f m1 " C=" %9.4f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

summarize pop if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize pop if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL pop: T=" %9.1f m1 " C=" %9.1f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

summarize n_hh if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize n_hh if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL n_hh: T=" %9.1f m1 " C=" %9.1f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

summarize rd_asph if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize rd_asph if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL rd_asph: T=" %9.4f m1 " C=" %9.4f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

summarize any_hh_elec if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize any_hh_elec if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL any_hh_elec: T=" %9.4f m1 " C=" %9.4f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

summarize dist_district_cap if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize dist_district_cap if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL dist_district_cap: T=" %9.1f m1 " C=" %9.1f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

summarize n_schl_prm if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize n_schl_prm if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL n_schl_prm: T=" %9.2f m1 " C=" %9.2f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

summarize police if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize police if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL police: T=" %9.4f m1 " C=" %9.4f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

summarize n_puskesmas if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize n_puskesmas if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL n_puskesmas: T=" %9.3f m1 " C=" %9.3f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

summarize internet if evtreat == 1
scalar m1 = r(mean)
scalar s1 = r(sd)
summarize internet if evtreat == 0
scalar m0 = r(mean)
scalar s0 = r(sd)
di as text "  BAL internet: T=" %9.4f m1 " C=" %9.4f m0 " nd=" %6.3f (m1-m0)/sqrt((s1^2+s0^2)/2)

* ================================================================
* Export tab_balance_nb2005.tex (added 2026-07-28). esttab is built for
* estimation results, not descriptive balance tables, so this uses
* esttab's own "tabulate a matrix" mode (see help estout, "Tabulating a
* matrix"): matrix rownames are set to the actual dataset variable names
* (conflict_any, pop, ...), and esttab's label option then substitutes
* each variable's `label variable` text for the row stub, exactly as it
* would for a variable name in a regression table.
* ================================================================
quietly count if evtreat == 1
local n_evtreat = r(N)
quietly count if evtreat == 0
local n_never = r(N)

local balvars "conflict_any pop n_hh rd_asph any_hh_elec dist_district_cap n_schl_prm police n_puskesmas internet"
matrix baltab = J(10,3,.)
local i = 0
foreach v of local balvars {
    local ++i
    quietly summarize `v' if evtreat == 1
    local bm1 = r(mean)
    local bs1 = r(sd)
    quietly summarize `v' if evtreat == 0
    local bm0 = r(mean)
    local bs0 = r(sd)
    matrix baltab[`i',1] = `bm1'
    matrix baltab[`i',2] = `bm0'
    matrix baltab[`i',3] = (`bm1' - `bm0')/sqrt((`bs1'^2 + `bs0'^2)/2)
}
matrix rownames baltab = `balvars'
matrix colnames baltab = "Eventually treated" "Never treated" "Norm. diff."

label variable conflict_any      "Communal conflict (binary)"
label variable pop               "Population"
label variable n_hh              "Number of households"
label variable rd_asph           "Paved road access"
label variable any_hh_elec       "Household electricity"
label variable dist_district_cap "Distance to district capital (km)"
label variable n_schl_prm        "Number of primary schools"
label variable police            "Police post present"
label variable n_puskesmas       "Number of health centers"
label variable internet          "Internet available"

esttab matrix(baltab, fmt(%9.3f %9.3f %9.3f)) using "5. output/tables/tab_balance_nb2005.tex", ///
    /// nomtitles: tanpa ini esttab mencetak nama matriks Stata ("baltab")
    /// sebagai baris header di tabel terbit.
    replace booktabs label nomtitles ///
    addnotes( ///
        "Village characteristics measured in levels at the 2005 PODES wave, which pre-dates first" ///
        "exposure for every identified treatment cohort. Eventually treated: villages with" ///
        "window-aligned first MMI\(\geq\)VI exposure in 2008--2024 (n = `n_evtreat'); never treated:" ///
        "villages in the same KRB Medium/High hazard zones with no MMI\(\geq\)VI exposure through 2024" ///
        "(n = `n_never'). Norm.\ diff.\ is the normalized difference of Imbens and Wooldridge (2009)," ///
        "\((m_T - m_C)/\sqrt{(s_T^2 + s_C^2)/2}\), a scale-free measure; the conventional threshold for" ///
        "concern is 0.25. This is a descriptive balance check, not a hypothesis test, so no standard" ///
        "errors or significance stars apply. Numeric formatting here (3 decimal places, no thousands" ///
        "separator) differs cosmetically from the hand-typeset version of this table.")

capture confirm file "5. output/tables/tab_balance_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_balance_nb2005.tex tidak terbentuk"
}
else {
    di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_balance_nb2005.tex"
}
restore

* ================= (B) wild cluster bootstrap, province level =================
di as text " "
di as text "==== BOOTTEST province-level (18 clusters), absorbing TWFE ===="
* boottest does not support reghdfe with 2+ absorbed FEs; use areg + i.wave_num
areg conflict_any D_treat $ctrl_base i.wave_num, absorb(village_code) vce(cluster prov)
di as text "  analytic: b=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " t=" %6.2f _b[D_treat]/_se[D_treat]
boottest D_treat, cluster(prov) weighttype(webb) reps(9999) seed(42) nograph
di as text "  BOOTTEST_ANY p = " r(p)

areg conflict_warga D_treat $ctrl_base i.wave_num, absorb(village_code) vce(cluster prov)
di as text "  analytic: b=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " t=" %6.2f _b[D_treat]/_se[D_treat]
boottest D_treat, cluster(prov) weighttype(webb) reps(9999) seed(42) nograph
di as text "  BOOTTEST_WARGA p = " r(p)

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
