********************************************************************************
* zz_diag_dose_reversal.do
* Is the dose reversal real, or an artefact?
*
* The battery reports mutually exclusive MMI bands on the episodic window-1
* exposure: band_V (5<=MMI<6) = +0.0062 (t=+2.75), band_VI = -0.0049 (t=-1.51),
* band_VII = -0.0052. Weak shaking appears to RAISE conflict while strong shaking
* lowers it. If real, that is the paper's story: motive without mobilisation.
* Before building on it, three things have to be ruled out.
*
*   1. CLUSTERING. Those t-stats use village clustering. The 2026-07-31 audit
*      found village clustering understates SEs by roughly 2.2x against kabupaten
*      clustering. A t of 2.75 becomes about 1.25 under that correction, i.e.
*      nothing. This is the single most likely way the reversal evaporates.
*   2. ACEH. The bands are built on mmi_w1, the SAME episodic family as d6_w1,
*      and d6_w1 is the specification that collapses once Aceh is removed while
*      the absorbing D_treat does not. The reversal may inherit that fragility.
*   3. THE REFERENCE GROUP. The omitted category is mmi_w1 < 5, which pools
*      villages with genuinely no shaking (0) together with villages that felt
*      something. If the pooled reference is heterogeneous, a positive band_V may
*      be a statement about the reference, not about weak shaking.
*
* Read-only. Output: log only.
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_diag_dose_reversal.log", replace text

global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

import delimited "3. temp/exposure_windowed_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
tempfile expo
save `expo'

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 {
    capture replace `v' = 0 if missing(`v')
    if _rc gen byte `v' = 0
}
gen str2 _p  = substr(id_parent_2005, 1, 2)
gen str4 _k  = substr(id_parent_2005, 1, 4)
gen long kab = real(_k)
gen byte aceh = (_p == "11")
gen byte nias = inlist(_k, "1204", "1214")

gen byte band_V   = (mmi_w1 >= 5 & mmi_w1 < 6)
gen byte band_VI  = (mmi_w1 >= 6 & mmi_w1 < 7)
gen byte band_VII = (mmi_w1 >= 7)

di _dup(76) "="
di "0. HOW MUCH DATA IS IN EACH BAND?  $S_DATE $S_TIME"
di _dup(76) "="
foreach b in band_V band_VI band_VII {
    qui count if `b' == 1
    di "  `b' = 1 : " %8.0fc r(N)
}
qui count if mmi_w1 < 5
di "  reference (mmi_w1 < 5) : " %8.0fc r(N)
qui count if mmi_w1 == 0
di "    of which exactly 0    : " %8.0fc r(N)

*───────────────────────────────────────────────────────────────────────────────
di _newline _dup(76) "="
di "1. CLUSTERING — the most likely way the reversal evaporates"
di _dup(76) "="
foreach cl in village_code kab _p {
    qui reghdfe conflict_any band_V band_VI band_VII $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster `cl')
    di as text "  cluster " %-13s "`cl'" "  nclust=" %6.0fc e(N_clust) ///
       "   V=" %8.5f _b[band_V] " (t=" %5.2f _b[band_V]/_se[band_V] ")" ///
       "   VI=" %8.5f _b[band_VI] " (t=" %5.2f _b[band_VI]/_se[band_VI] ")" ///
       "   VII=" %8.5f _b[band_VII] " (t=" %5.2f _b[band_VII]/_se[band_VII] ")"
}

*───────────────────────────────────────────────────────────────────────────────
di _newline _dup(76) "="
di "2. IS THE REVERSAL AN ACEH ARTEFACT? (bands share d6_w1's episodic family)"
di _dup(76) "="
foreach s in "" "if aceh==0" "if aceh==0 & nias==0" {
    local lab = cond("`s'"=="", "full sample", subinstr("`s'", "if ", "", 1))
    qui reghdfe conflict_any band_V band_VI band_VII $ctrl_base `s', ///
        absorb(village_code wave_num) vce(cluster village_code)
    di as text "  " %-24s "`lab'" "  V=" %8.5f _b[band_V] " (t=" %5.2f _b[band_V]/_se[band_V] ")" ///
       "   VI=" %8.5f _b[band_VI] " (t=" %5.2f _b[band_VI]/_se[band_VI] ")" ///
       "   N=" %9.0fc e(N)
}

*───────────────────────────────────────────────────────────────────────────────
di _newline _dup(76) "="
di "3. THE REFERENCE GROUP — split the pooled 'mmi_w1 < 5' baseline"
di _dup(76) "="
gen byte b_none = (mmi_w1 == 0)
gen byte b_1_4  = (mmi_w1 > 0 & mmi_w1 < 4)
gen byte b_4_5  = (mmi_w1 >= 4 & mmi_w1 < 5)
* omitted category is now b_none: truly no measured shaking that window
qui reghdfe conflict_any b_1_4 b_4_5 band_V band_VI band_VII $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
di as text "  reference = no measured shaking (mmi_w1 == 0)"
foreach v in b_1_4 b_4_5 band_V band_VI band_VII {
    di as text "    " %-10s "`v'" "  b=" %8.5f _b[`v'] "  se=" %7.5f _se[`v'] ///
       "  t=" %6.2f _b[`v']/_se[`v']
}

*───────────────────────────────────────────────────────────────────────────────
di _newline _dup(76) "="
di "4. FINER BANDS — is the reversal a shape, or two noisy points?"
di _dup(76) "="
qui reghdfe conflict_any b_1_4 b_4_5 band_V band_VI band_VII $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kab)
di as text "  same, but clustered at kabupaten:"
foreach v in b_1_4 b_4_5 band_V band_VI band_VII {
    di as text "    " %-10s "`v'" "  b=" %8.5f _b[`v'] "  t=" %6.2f _b[`v']/_se[`v']
}

*───────────────────────────────────────────────────────────────────────────────
di _newline _dup(76) "="
di "5. DOES THE REVERSAL SURVIVE IN THE ABSORBING FAMILY? (the primary design)"
di _dup(76) "="
* absorbing analogue: once a village first crosses a band, it stays crossed
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
bysort village_code (wave_num): gen byte ever_V = sum(band_V) > 0
bysort village_code (wave_num): gen byte ever_hi = sum(band_VI + band_VII) > 0
gen byte A_V  = ever_V  & !ever_hi
qui reghdfe conflict_any D_treat A_V $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat=" %8.5f _b[D_treat] " (t=" %5.2f _b[D_treat]/_se[D_treat] ")" ///
   "   absorbing weak-only=" %8.5f _b[A_V] " (t=" %5.2f _b[A_V]/_se[A_V] ")"

di _newline "  READING: the reversal is a finding only if the positive weak-shaking"
di "  coefficient survives kabupaten clustering AND the removal of Aceh. If it"
di "  fails either, it is not a mechanism, and the 'placebo' label was right."

log close
