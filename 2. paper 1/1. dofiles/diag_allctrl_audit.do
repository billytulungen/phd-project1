********************************************************************************
* diag_allctrl_audit.do
* SYSTEMATIC: for every ctrl_base variable (contemporaneous), show mean and
* share-zero by wave, to map the full scope of the later-wave data-loading
* problem (pop, n_hh, n_puskesmas already found all-zero in later waves).
* Output: 2. log/diag_allctrl_audit.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_allctrl_audit.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear

* contemporaneous analogues of ctrl_base + benchmarks
local vars pop n_hh any_hh_elec rd_asph internet police n_puskesmas n_schl_prm dist_district_cap conflict_intergroup
di as text "==== share-ZERO by wave for each control (1.000 = all-zero = broken) ===="
di as text "  var                    2005   2008   2011   2014   2018   2021   2024"
foreach v of local vars {
    capture confirm variable `v'
    if !_rc {
        local line = ""
        foreach y in 2005 2008 2011 2014 2018 2021 2024 {
            quietly count if year_podes==`y' & !missing(`v')
            local nn = r(N)
            quietly count if year_podes==`y' & `v'==0 & !missing(`v')
            local z = r(N)
            if `nn'>0 local sh = `z'/`nn'
            else local sh = .
            local line = "`line' " + string(`sh',"%5.3f")
        }
        di as text "  " %-20s "`v'" " `line'"
    }
    else di as text "  " %-20s "`v'" "  (not present)"
}

di as text ""
di as text "==== mean by wave (to see plausibility) ===="
di as text "  var                    2005      2008      2011      2014      2018      2021      2024"
foreach v of local vars {
    capture confirm variable `v'
    if !_rc {
        local line = ""
        foreach y in 2005 2008 2011 2014 2018 2021 2024 {
            quietly summarize `v' if year_podes==`y'
            local line = "`line' " + string(r(mean),"%9.2f")
        }
        di as text "  " %-20s "`v'" " `line'"
    }
}

di as text ""
di as text "==== DONE ===="
log close
