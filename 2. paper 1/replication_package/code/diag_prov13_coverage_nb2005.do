********************************************************************************
* diag_prov13_coverage_nb2005.do
* VERIFICATION of a defect reported by a separate audit
* (quality_reports/2026-07-27_clean2005_pipeline_audit.md): that West Sumatra
* (province 13) is severely under-represented in the analysis panel because the
* PODES 2011 nagari branch of the cleaner renames `year` to `year_2011`.
*
* The mechanical cause is already confirmed by reading the code:
* clean_podes_0024.do orders nagari variables as "... desa_id desa type year
* topog ...", then runs `foreach v of varlist type-conflict_intergroup { ren `v'
* `v'_2011 }`. `year` sits inside that range and is renamed away. The very next
* line is a comment about protecting conflict variables from the same rename, so
* the protection exists but does not cover `year`.
*
* This file checks the CONSEQUENCE in the panel the paper actually estimates on,
* rather than trusting the report: how many villages does each province retain,
* and is province 13 an outlier?
*
* Read-only. Estimates nothing.
* Output: 2. log/diag_prov13_coverage_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

if "$root" == "" {
    global root "/Users/billytulungen/PhD Project/2. paper 1"
}
cd "$root"
log using "2. log/diag_prov13_coverage_nb2005.log", replace text

di as text "============================================================"
di as text " Province coverage check, analysis panel"
di as text " Date: $S_DATE $S_TIME"
di as text "============================================================"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
di as text "Total rows: " _N

* Province code is the first two digits of the village identifier.
capture confirm variable id_parent_2003
if _rc {
    di as error "id_parent_2003 not found"
    log close
    exit 111
}
gen str2 prov = substr(id_parent_2003, 1, 2)
destring prov, gen(prov_num) force

* One row per village, then count by province. `contract` twice in a row fails
* because the first call already creates _freq.
egen byte tag_vill = tag(id_parent_2003)

di as text ""
di as text "==== distinct villages per province (whole panel) ===="
tabulate prov_num if tag_vill

di as text ""
di as text "==== distinct villages per province, in_sample == 1 ===="
egen byte tag_vill_ins = tag(id_parent_2003) if in_sample == 1
tabulate prov_num if tag_vill_ins == 1

di as text ""
di as text "==== province 13 (West Sumatra) detail ===="
count if prov_num == 13
di as text "  rows, province 13: " r(N)
count if prov_num == 13 & tag_vill == 1
di as text "  distinct villages, province 13: " r(N)

di as text ""
di as text "==== how many waves does each province-13 village have? ===="
preserve
    keep if prov_num == 13
    contract id_parent_2003
    tabulate _freq
restore

di as text ""
di as text "==== does conflict_intergroup go missing for province 13 in 2011? ===="
tabulate year_podes if prov_num == 13, missing
di as text ""
di as text "  missing conflict_intergroup by wave, province 13:"
tabulate year_podes if prov_num == 13 & missing(conflict_intergroup), missing

di as text ""
di as text "============================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "============================================================"
log close
