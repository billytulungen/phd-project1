********************************************************************************
* 09_displacement_rings_nb2005.do
* Spatial-displacement test (referee: Amarasinghe et al. 2025). Among
* NEVER-treated villages, does communal conflict RISE after a nearby village is
* first treated (displacement) or not (genuine local suppression)?
* Time-varying proximity rings to the nearest already-treated village:
*   ring0_25 / ring25_50 / ring50_100 (>100 km = pure control, omitted).
* Design: reghdfe conflict_any on ring dummies, village + wave FE.
* Input:  4. cleandata/podes_mmi_native_b2005.dta,
*         3. temp/displacement_rings_nb2005.csv, firstexp_windowed_nb2005.dta
* Output: 2. log/09_displacement_rings_nb2005.log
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
log using "2. log/09_displacement_rings_nb2005.log", replace text

di as text "==== Spatial displacement rings — $S_DATE $S_TIME ===="

* ---- ring exposure (never-treated village x wave) ----
import delimited "3. temp/displacement_rings_nb2005.csv", clear stringcols(1)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
tempfile rings
save `rings'

* ---- outcome panel: never-treated, in-sample villages ----
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

* attach cohort and KEEP ONLY never-treated (guard; do not rely on the CSV)
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
keep if g_wave == 0                       // never-treated villages only
di as text "  never-treated village-waves before ring merge: N=" _N

* merge rings on the STABLE key id_parent_2003 x wave_num
merge 1:1 id_parent_2003 wave_num using `rings'
count if _merge == 1
di as text "  master-only (never-treated, no ring row): " r(N)
count if _merge == 2
di as text "  using-only (ring row, no outcome): " r(N)
count if _merge == 3
di as text "  matched: " r(N)
keep if _merge == 3
drop _merge
di as text "  merged never-treated ring sample: N=" _N

* kabupaten id for clustering (first 4 digits of the 10-digit parent code)
capture confirm string variable id_parent_2003
gen str4 kabu = substr(id_parent_2003, 1, 4)
egen kab_id = group(kabu)

di as text ""
di as text "==== ring exposure means ===="
summ ring0_25 ring25_50 ring50_100 conflict_any
* r(mean) here reflects the LAST variable processed by summ, i.e. conflict_any
scalar basemean_disp = r(mean)

di as text ""
di as text "==== (1) village + wave FE, village-clustered ===="
eststo clear
eststo m1: reghdfe conflict_any ring0_25 ring25_50 ring50_100, ///
    absorb(village_code wave_num) vce(cluster village_code)
estadd scalar basemean = basemean_disp
di as text "  RESULT vclust: r0_25=" %8.4f _b[ring0_25] " (SE " %6.4f _se[ring0_25] ")" ///
    "  r25_50=" %8.4f _b[ring25_50] " (SE " %6.4f _se[ring25_50] ")" ///
    "  r50_100=" %8.4f _b[ring50_100] " (SE " %6.4f _se[ring50_100] ")  N=" e(N)

di as text ""
di as text "==== (2) village + wave FE, kabupaten-clustered ===="
eststo m2: reghdfe conflict_any ring0_25 ring25_50 ring50_100, ///
    absorb(village_code wave_num) vce(cluster kab_id)
estadd scalar basemean = basemean_disp
di as text "  RESULT kclust: r0_25=" %8.4f _b[ring0_25] " (SE " %6.4f _se[ring0_25] ")" ///
    "  r25_50=" %8.4f _b[ring25_50] " (SE " %6.4f _se[ring25_50] ")" ///
    "  r50_100=" %8.4f _b[ring50_100] " (SE " %6.4f _se[ring50_100] ")  N=" e(N)

di as text ""
di as text "==== (3) province x wave FE (absorbs regional shocks) ===="
gen str2 dprov = substr(id_parent_2003, 1, 2)
egen dprov_id = group(dprov)
egen dprov_wave = group(dprov_id wave_num)
eststo m3: reghdfe conflict_any ring0_25 ring25_50 ring50_100, ///
    absorb(village_code dprov_wave) vce(cluster kab_id)
estadd scalar basemean = basemean_disp
di as text "  RESULT provwave: r0_25=" %8.4f _b[ring0_25] " (SE " %6.4f _se[ring0_25] ")" ///
    "  r25_50=" %8.4f _b[ring25_50] " (SE " %6.4f _se[ring25_50] ")" ///
    "  r50_100=" %8.4f _b[ring50_100] " (SE " %6.4f _se[ring50_100] ")  N=" e(N)

di as text ""
di as text "==== (4) control for OWN continuous sub-VI shaking (L_mmi_mean) ===="
* referee-proofing: do the ring effects survive conditioning on the village's
* own (sub-VI) shaking? If they die, the ring effect is own-dose in disguise;
* if they survive, it is a genuine neighbour effect. Either way the net-bound
* claim holds.
capture confirm variable L_mmi_mean
if !_rc {
    summ L_mmi_mean
    reghdfe conflict_any ring0_25 ring25_50 ring50_100 L_mmi_mean, ///
        absorb(village_code wave_num) vce(cluster village_code)
    di as text "  RESULT ownmmi: r0_25=" %8.4f _b[ring0_25] " (SE " %6.4f _se[ring0_25] ")" ///
        "  r25_50=" %8.4f _b[ring25_50] " (SE " %6.4f _se[ring25_50] ")" ///
        "  r50_100=" %8.4f _b[ring50_100] " (SE " %6.4f _se[ring50_100] ")" ///
        "  L_mmi_mean=" %8.4f _b[L_mmi_mean] " (SE " %6.4f _se[L_mmi_mean] ")  N=" e(N)
}
else di as error "  L_mmi_mean not found; skipped own-dose control"

di as text ""
di as text "==== baseline conflict mean (never-treated) ===="
summ conflict_any

* ================================================================
* Export tab_displacement_nb2005.tex (added 2026-07-28)
* ================================================================
label variable ring0_25   "Within 0--25 km"
label variable ring25_50  "25--50 km"
label variable ring50_100 "50--100 km"

esttab m1 m2 m3 using "5. output/tables/tab_displacement_nb2005.tex", replace ///
    booktabs label ///
    mtitles("Village+wave FE (village cl.)" "Village+wave FE (kabupaten cl.)" "Village+prov.\ x wave FE (kabupaten cl.)") ///
    b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(basemean N, fmt(%9.3f %9.0fc) labels("Baseline conflict mean" "Observations")) ///
    nonotes addnotes( ///
        "Sample: never-treated villages in the KRB Medium/High zone (villages whose nearest already-treated" ///
        "village is used to build a time-varying proximity ring). Ring dummies indicate the distance band" ///
        "(0-25, 25-50, 50-100 km) to the nearest treated village (any window-aligned first exposure at or" ///
        "before the current wave, including the always-treated 2005 cohort); rings are mutually exclusive" ///
        "and time-varying. Villages more than 100 km from any treated village are the omitted pure-control" ///
        "group. Column (3) adds province x wave fixed effects, absorbing the regional earthquake-year shock" ///
        "that drives ring exposure. Standard errors clustered as indicated in parentheses." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")

capture confirm file "5. output/tables/tab_displacement_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_displacement_nb2005.tex tidak terbentuk"
}
else {
    di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_displacement_nb2005.tex"
}

di as text "09_displacement_rings_nb2005.do DONE $S_DATE $S_TIME"
log close
