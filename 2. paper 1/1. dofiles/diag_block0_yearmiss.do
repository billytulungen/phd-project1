********************************************************************************
* diag_block0_yearmiss.do
* Correction + follow-up. diag_block0_post reported "648 non-missing pop at 2014+".
* That was a false alarm in the DIAGNOSTIC, not the data: in Stata `year_podes >=
* 2014` is TRUE when year_podes is MISSING, so the count caught missing-year rows.
* Re-check pop with an explicit !mi(year_podes) guard, then characterise the 648
* missing-year rows themselves (all prov_id 13 = West Sumatra, the nagari province).
* Read-only, aggregate only.
* Output: 2. log/diag_block0_yearmiss.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_yearmiss.log", replace text

di as text "==== year_podes missing-row audit — $S_DATE $S_TIME ===="

use year_podes pop n_hh prov_id id_raw_str id_parent_2003 ///
    using "3. temp/podes_full_preaggregate.dta", clear
di as text "  preaggregate N = " _N

di as text _newline "==================== (A) THE REAL pop CHECK ===================="
count if !mi(pop) & year_podes >= 2014 & !mi(year_podes)
di as text "  pop non-missing at 2014-2024 (want 0): " r(N)
count if pop == 0 & !mi(pop) & !mi(year_podes)
di as text "  pop fabricated zeros, any wave (want 0): " r(N)
di as text "  --> if both 0, the collapse fix is confirmed and 'pop is honest'"

di as text _newline "==================== (B) missing-year rows ===================="
count if mi(year_podes)
di as text "  rows with MISSING year_podes: " r(N)
count if mi(year_podes) & !mi(pop)
di as text "    of which pop non-missing:   " r(N)
di as text _newline "  province breakdown:"
tabulate prov_id if mi(year_podes), missing
di as text _newline "  do they carry a parent id (would they reach the panel)?"
count if mi(year_podes) & !mi(id_parent_2003) & id_parent_2003 != ""
di as text "    with id_parent_2003: " r(N)
count if mi(year_podes) & (mi(id_parent_2003) | id_parent_2003 == "")
di as text "    without id_parent_2003: " r(N)

di as text _newline "  sample of their id_raw_str prefixes (kab-level, no full IDs):"
preserve
    keep if mi(year_podes)
    gen str4 _kab = substr(id_raw_str, 1, 4)
    contract _kab
    list in 1/10, noobs
restore

di as text _newline "==================== (C) do they survive into 12a? ============"
di as text "  12a collapses by (id_parent_2005, year_podes) then requires"
di as text "  n_waves == 7. A missing-year cell cannot match any of the 7 waves,"
di as text "  so these rows should be dropped by the balance filter, not silently"
di as text "  merged into a real wave. Confirm the p2005 panel has no missing year:"
capture use year_podes using "4. cleandata/podes_panel_p2005_harmonized.dta", clear
if !_rc {
    count if mi(year_podes)
    di as text "    p2005 panel rows with missing year_podes (want 0): " r(N)
    tabulate year_podes, missing
}
else di as error "    p2005 panel not found (12a not yet re-run)"

di as text _newline "==== diag_block0_yearmiss.do DONE $S_DATE $S_TIME ===="
log close
