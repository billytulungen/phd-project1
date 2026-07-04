********************************************************************************
* 09_mech_feasibility_audit.do
* Feasibility audit of generated PODES/Susenas mechanism variables (nb2005):
* the DECISIVE filter is within-village time variation under village FE
* (near-invariant vars cannot be mechanism outcomes in the within design).
* Also checks whether sus_* (Susenas) vars are populated or empty placeholders.
* READ-ONLY on mechanism_podes_nb2005.dta.
* Output: 2. log/09_mech_feasibility_audit.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/09_mech_feasibility_audit.log", replace text

di as text "==== Mechanism feasibility audit (within-village variation) ===="
di as text " Date: $S_DATE $S_TIME"

use "4. cleandata/mechanism_podes_nb2005.dta", clear
di as text "  N obs: " _N "   vars: " c(k)

* panel id check
capture confirm variable village_code
capture confirm variable year_podes
xtset village_code year_podes

* ---- Susenas vars: populated or empty? ----
di as text " "
di as text "==== Susenas mechanism vars: non-missing count (0 => placeholder, needs microdata) ===="
capture confirm variable sus_opp_income
di as text "  sus_opp_income exists rc=" _rc
capture count if !missing(sus_opp_income)
di as text "    non-missing = " r(N)
capture count if !missing(sus_resource_stress)
di as text "  sus_resource_stress non-missing = " r(N)
capture count if !missing(sus_basic_services)
di as text "  sus_basic_services non-missing = " r(N)
capture count if !missing(sus_human_capital)
di as text "  sus_human_capital non-missing = " r(N)

* ---- PODES mechanism vars: within-village variation (xtsum) ----
di as text " "
di as text "==== PODES mechanism vars: xtsum (within SD = time variation under village FE) ===="
xtsum mech_contact_opportunity mech_social_order_proxy mech_state_capacity ///
      mech_opp_overall mech_opp_basic_services mech_opp_connectivity mech_opp_human_capital ///
      mech_has_police mech_has_puskesmas mech_no_electricity mech_no_asphalt_road ///
      mech_no_internet mech_no_mobile_signal mech_dist_district_cap

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
di as text " Rule: within-SD near 0 => absorbed by village FE => NOT a usable mechanism outcome."
log close
