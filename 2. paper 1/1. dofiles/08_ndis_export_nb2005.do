********************************************************************************
* 08_ndis_export_nb2005.do
* Step 1 of the NDIS neighbour-treatment spillover test (Amarasinghe et al. 2026,
* EER 181, Table B.12). Exports the treatment panel + centroids for Python
* KD-tree construction of NDIS = "at least one OTHER village within r km is
* treated at this wave", r in {10, 25, 50, 100}.
*
* Unlike 08_sutva_export_nb2005.do this KEEPS the always-treated g_wave==2 cohort
* (Aceh/Nias 2004-05). Those villages are treated NEIGHBOURS whose spillover onto
* others is exactly what the test must measure; dropping them would understate
* NDIS in every wave.
*
* Two treatment definitions are carried so the estimate step can build both:
*   absorbing  -> derived downstream from g_wave (0 < g_wave <= wave_num)
*   episodic   -> d6_w1, window-aligned MMI>=VI in this wave's own window
*
* The two conflict outcomes are carried as well so the Python step can build the
* neighbour-conflict spatial lag (Amarasinghe's NConflict), which their Table 1
* columns (3)-(4) include alongside NDIS.
*
* Input:  4. cleandata/podes_mmi_native_b2005.dta
*         3. temp/firstexp_windowed_nb2005.dta   (g_wave)
*         3. temp/exposure_windowed_nb2005.csv   (d6_w1)
*         3. temp/village_centroids_p2005.csv    (lat/lon, id_parent_2005)
* Output: 3. temp/ndis_input_nb2005.csv
*         (id_parent_2003, wave_num, g_wave, d6_w1, conflict_any, conflict_desa,
*          lat, lon)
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
log using "2. log/08_ndis_export_nb2005.log", replace text

di as text "==== NDIS input export (stable key, keeps g_wave==2) — $S_DATE $S_TIME ===="

* ---- centroids -------------------------------------------------------------
* [2026-08-03 fix, inherited] the panel's `id_parent_2003` is a LEGACY NAME for
* the native-2005 boundary (renamed by M1_dropin_2005_inputs.do:39). Merging
* 2003-keyed centroids onto it compares two different universes and silently
* drops ~16% of rows. Use the p2005 centroids and rename to the legacy name.
import delimited "3. temp/village_centroids_p2005.csv", clear varnames(1) stringcols(1)
rename id_parent_2005 id_parent_2003
destring lon lat, replace force
di as text "  centroids loaded: " _N
tempfile cent
save `cent'

* ---- episodic exposure (window-aligned) ------------------------------------
import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
keep id_parent_2003 year_podes d6_w1
tempfile expo
save `expo'

* ---- panel -----------------------------------------------------------------
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di as text "  in_sample village-waves: " _N

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if missing(wave_num)   // wave 2002 is not part of the p2005 panel window

* cohort
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)   // never-treated

* episodic exposure
merge m:1 id_parent_2003 year_podes using `expo', keep(master match) nogenerate
replace d6_w1 = 0 if missing(d6_w1)     // zero-fill, as in 06_analysis_main_windowed:48-50

* centroids
merge m:1 id_parent_2003 using `cent', keep(master match) keepusing(lat lon)
count if _merge == 3
di as text "  centroid merge matched: " r(N)
count if _merge == 1
local nomatch = r(N)
di as text "  centroid merge master-only (dropped, cannot be placed): " `nomatch'
drop if _merge == 1
drop _merge
drop if missing(lat) | missing(lon)

di as text ""
di as text "==== composition checks ===="
di as text "  g_wave at wave 2 (0 = never-treated):"
tab g_wave if wave_num == 2
di as text "  d6_w1 mean by wave:"
tabstat d6_w1, by(wave_num) stat(mean sum n) format(%9.4f)

di as text ""
di as text "  outcome availability by wave (conflict_desa is absent in wave 2:"
di as text "  inter-village conflict is not in the 2005 questionnaire):"
tabstat conflict_any conflict_desa, by(wave_num) stat(mean n) format(%9.4f)

keep id_parent_2003 wave_num g_wave d6_w1 conflict_any conflict_desa lat lon
order id_parent_2003 wave_num g_wave d6_w1 conflict_any conflict_desa lat lon
sort id_parent_2003 wave_num

export delimited using "3. temp/ndis_input_nb2005.csv", replace
di as text "  exported rows: " _N

capture confirm file "3. temp/ndis_input_nb2005.csv"
if _rc {
    di as error "  GAGAL: ndis_input_nb2005.csv tidak terbentuk"
}
else {
    di as text "  file terkonfirmasi: 3. temp/ndis_input_nb2005.csv"
}

di as text "08_ndis_export_nb2005.do DONE $S_DATE $S_TIME"
log close
