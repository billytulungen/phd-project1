********************************************************************************
* diag_puskesmas_2008.do
* Is n_puskesmas==0 in 2008 a Nias-only quirk or a broader wave-2008 data gap?
* n_puskesmas enters as a lagged control (L_n_puskesmas), so a wave-wide zero
* would matter for the main regressions. Check mean/sd/share-zero by wave,
* full sample and in_sample, plus Nias vs non-Nias in 2008.
* Output: 2. log/diag_puskesmas_2008.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_puskesmas_2008.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
gen str4 kab = substr(id_parent_2003,1,4)
gen byte nias = inlist(kab,"1204","1214","1224","1225","1275")
gen byte pz = (n_puskesmas==0) if !missing(n_puskesmas)

di as text "==== (1) n_puskesmas by wave — FULL sample (mean/sd/share-zero/N) ===="
foreach y in 2005 2008 2011 2014 2018 2021 2024 {
    quietly summarize n_puskesmas if year_podes==`y'
    local m = r(mean)
    local s = r(sd)
    local n = r(N)
    quietly summarize pz if year_podes==`y'
    di as text "  `y': mean=" %6.3f `m' "  sd=" %6.3f `s' "  share0=" %5.3f r(mean) "  Nnonmiss=" `n'
}

di as text ""
di as text "==== (2) n_puskesmas by wave — in_sample==1 only ===="
capture confirm variable in_sample
if !_rc {
    foreach y in 2005 2008 2011 2014 2018 2021 2024 {
        quietly summarize n_puskesmas if year_podes==`y' & in_sample==1
        local m = r(mean)
        local s = r(sd)
        quietly summarize pz if year_podes==`y' & in_sample==1
        di as text "  `y': mean=" %6.3f `m' "  sd=" %6.3f `s' "  share0=" %5.3f r(mean)
    }
}

di as text ""
di as text "==== (3) 2008 wave: share n_puskesmas==0, Nias vs non-Nias ===="
tab nias pz if year_podes==2008, row

di as text ""
di as text "==== (4) does the LAGGED control L_n_puskesmas exist, and its wave pattern? ===="
capture confirm variable L_n_puskesmas
if !_rc {
    gen byte lpz = (L_n_puskesmas==0) if !missing(L_n_puskesmas)
    foreach y in 2005 2008 2011 2014 2018 2021 2024 {
        quietly summarize L_n_puskesmas if year_podes==`y' & in_sample==1
        local m=r(mean)
        local n=r(N)
        quietly summarize lpz if year_podes==`y' & in_sample==1
        di as text "  `y': L_n_puskesmas mean=" %6.3f `m' "  share0=" %5.3f r(mean) "  Nnonmiss=" `n'
    }
}
else di as text "  L_n_puskesmas not present"

di as text ""
di as text "==== DONE ===="
log close
