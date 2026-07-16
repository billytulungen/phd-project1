********************************************************************************
* diag_nias_provenance.do
* Resolve: are Nias 2005 values GENUINE survey data or IMPUTED (constant / carried
* from 2008)? Cassidy says the special Nias 2005 survey lacks health data, yet
* Paper 1 has non-missing n_puskesmas for Nias 2005. Check value distributions +
* carry-forward signature (Nias 2005 == Nias 2008 village-by-village?).
* Output: 2. log/diag_nias_provenance.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_nias_provenance.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
gen str4 kab = substr(id_parent_2003,1,4)
gen byte nias = inlist(kab,"1204","1214","1224","1225","1275")

di as text "==== (A) distributions: do Nias 2005 values VARY? (sd=0 => imputed) ===="
foreach v in n_puskesmas n_schl_prm conflict_intergroup conflict_warga {
    capture confirm variable `v'
    if !_rc {
        di as text "  --- `v' ---"
        di as text "   Nias 2005:"
        quietly summarize `v' if nias==1 & year_podes==2005, detail
        di as text "     mean=" %7.3f r(mean) "  sd=" %7.3f r(sd) "  min=" r(min) "  max=" r(max) "  N=" r(N)
        di as text "   Nias 2008 (comparison):"
        quietly summarize `v' if nias==1 & year_podes==2008, detail
        di as text "     mean=" %7.3f r(mean) "  sd=" %7.3f r(sd) "  min=" r(min) "  max=" r(max) "  N=" r(N)
        di as text "   non-Nias 2005 (benchmark):"
        quietly summarize `v' if nias==0 & year_podes==2005, detail
        di as text "     mean=" %7.3f r(mean) "  sd=" %7.3f r(sd)
    }
}

di as text ""
di as text "==== (B) carry-forward test: is Nias n_puskesmas 2005 identical to 2008 per village? ===="
keep if nias==1
keep id_parent_2003 year_podes n_puskesmas conflict_intergroup n_schl_prm
reshape wide n_puskesmas conflict_intergroup n_schl_prm, i(id_parent_2003) j(year_podes)
gen byte same_pusk_0508 = (n_puskesmas2005 == n_puskesmas2008) if !missing(n_puskesmas2005, n_puskesmas2008)
gen byte same_schl_0508 = (n_schl_prm2005 == n_schl_prm2008) if !missing(n_schl_prm2005, n_schl_prm2008)
gen byte same_conf_0508 = (conflict_intergroup2005 == conflict_intergroup2008) if !missing(conflict_intergroup2005, conflict_intergroup2008)
di as text "  Nias villages (N=" _N "):"
di as text "   n_puskesmas 2005==2008 share:"
quietly summarize same_pusk_0508
di as text "     " %5.3f r(mean) "  (1.000 => perfect carry-forward = imputed)"
di as text "   n_schl_prm 2005==2008 share:"
quietly summarize same_schl_0508
di as text "     " %5.3f r(mean)
di as text "   conflict_intergroup 2005==2008 share:"
quietly summarize same_conf_0508
di as text "     " %5.3f r(mean)

di as text ""
di as text "==== DONE ===="
log close
