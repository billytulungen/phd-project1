********************************************************************************
* 08_export_dcdh_for_r_nb2005.do
* Export dCdH betahat & VCV for R HonestDiD analysis
*
* Output: 3. temp/dcdh_betahat_nb2005.csv
*         3. temp/dcdh_sigma_nb2005.csv
*
* Column order in e(b): Effect_1, Effect_2, Effect_3, Placebo_1, Placebo_2
* HonestDiD R needs:    [pre-most-distant ... pre-1, post-1 ... post-T]
* → Reorder to:          Placebo_2, Placebo_1, Effect_1, Effect_2, Effect_3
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
log using "2. log/08_export_dcdh_for_r_nb2005.log", replace text

di as text "========================================================"
di as text " Export dCdH estimates for R HonestDiD — nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Load data ─────────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

xtset village_code year_podes
bysort id_parent_2003 (year_podes): gen wave_num = _n

merge m:1 id_parent_2003 year_podes using "3. temp/D_interval_nb2005_temp.dta", ///
    keepusing(D_interval) keep(1 3) nogenerate
replace D_interval = 0 if missing(D_interval)

* ── Re-run dCdH (no controls — see 08_robustness_dcdh_dinterval_nb2005.do) ──
di as text "Running did_multiplegt_dyn..."
did_multiplegt_dyn conflict_any village_code wave_num D_interval, ///
    effects(3) placebo(2) ///
    cluster(village_code) ///
    graph_off

mat b_raw = e(b)
mat V_raw = e(V)

di as text ""
di as text "Verified results (must match prior log):"
di as text "  Effect_1  = " %8.4f b_raw[1,1] "  SE=" %8.4f sqrt(V_raw[1,1])
di as text "  Effect_2  = " %8.4f b_raw[1,2] "  SE=" %8.4f sqrt(V_raw[2,2])
di as text "  Effect_3  = " %8.4f b_raw[1,3] "  SE=" %8.4f sqrt(V_raw[3,3])
di as text "  Placebo_1 = " %8.4f b_raw[1,4] "  SE=" %8.4f sqrt(V_raw[4,4])
di as text "  Placebo_2 = " %8.4f b_raw[1,5] "  SE=" %8.4f sqrt(V_raw[5,5])

* ── Reorder for HonestDiD R: [P2, P1, E1, E2, E3] ───────────────────────────
* e(b) column order: 1=E1, 2=E2, 3=E3, 4=P1, 5=P2
* HonestDiD needs: pre-periods first (most distant to closest), then post-periods
* So: P2 (col 5), P1 (col 4), E1 (col 1), E2 (col 2), E3 (col 3)

local reorder = "5 4 1 2 3"
local n = 5

mat b_reord = J(1, `n', .)
mat V_reord = J(`n', `n', .)

* Fill reordered beta
local new_col = 1
foreach old_col of local reorder {
    mat b_reord[1, `new_col'] = b_raw[1, `old_col']
    local new_col = `new_col' + 1
}

* Fill reordered VCV
local new_row = 1
foreach old_row of local reorder {
    local new_col = 1
    foreach old_col of local reorder {
        mat V_reord[`new_row', `new_col'] = V_raw[`old_row', `old_col']
        local new_col = `new_col' + 1
    }
    local new_row = `new_row' + 1
}

di as text ""
di as text "Reordered betahat [P2, P1, E1, E2, E3]:"
di as text "  b_reord[1] = " %8.4f b_reord[1,1] " (Placebo_2)"
di as text "  b_reord[2] = " %8.4f b_reord[1,2] " (Placebo_1)"
di as text "  b_reord[3] = " %8.4f b_reord[1,3] " (Effect_1)"
di as text "  b_reord[4] = " %8.4f b_reord[1,4] " (Effect_2)"
di as text "  b_reord[5] = " %8.4f b_reord[1,5] " (Effect_3)"

* ── Export betahat as CSV ─────────────────────────────────────────────────────
* Transpose 1×5 → 5×1 so svmat gives 5 rows
mat b_reord_T = b_reord'
clear
svmat b_reord_T
gen name = ""
replace name = "Placebo_2" if _n == 1
replace name = "Placebo_1" if _n == 2
replace name = "Effect_1"  if _n == 3
replace name = "Effect_2"  if _n == 4
replace name = "Effect_3"  if _n == 5
rename b_reord_T1 beta
order name beta
export delimited using "3. temp/dcdh_betahat_nb2005.csv", replace
di as text "Exported: 3. temp/dcdh_betahat_nb2005.csv"

* ── Export VCV as CSV (5×5) ───────────────────────────────────────────────────
clear
svmat V_reord
gen row_name = ""
replace row_name = "Placebo_2" if _n == 1
replace row_name = "Placebo_1" if _n == 2
replace row_name = "Effect_1"  if _n == 3
replace row_name = "Effect_2"  if _n == 4
replace row_name = "Effect_3"  if _n == 5
rename (V_reord1 V_reord2 V_reord3 V_reord4 V_reord5) ///
       (Placebo_2 Placebo_1 Effect_1 Effect_2 Effect_3)
order row_name
export delimited using "3. temp/dcdh_sigma_nb2005.csv", replace
di as text "Exported: 3. temp/dcdh_sigma_nb2005.csv"

di as text ""
di as text "========================================================"
di as text " DONE. Files ready for R HonestDiD:"
di as text "   3. temp/dcdh_betahat_nb2005.csv  (5 rows: P2,P1,E1,E2,E3)"
di as text "   3. temp/dcdh_sigma_nb2005.csv    (5x5 VCV, same order)"
di as text "   numPrePeriods  = 2  (Placebo_2, Placebo_1)"
di as text "   numPostPeriods = 3  (Effect_1, Effect_2, Effect_3)"
di as text "   l_vec for E1   = c(1, 0, 0)"
di as text "========================================================"

log close
