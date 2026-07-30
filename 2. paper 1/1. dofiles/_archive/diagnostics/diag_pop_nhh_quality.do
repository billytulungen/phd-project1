********************************************************************************
* diag_pop_nhh_quality.do
* After the n_puskesmas bug, sanity-check the PODES population and household
* controls: are pop / n_hh clean across all waves (no all-zero, no wave-wide
* missing, plausible ranges)? Output: 2. log/diag_pop_nhh_quality.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_pop_nhh_quality.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear

di as text "==== which pop / hh variables exist? ===="
foreach v in pop population n_pop n_hh n_households hh L_pop L_n_hh {
    capture confirm variable `v'
    if !_rc di as text "   present: `v'"
}

foreach v in pop n_hh {
    capture confirm variable `v'
    if !_rc {
        di as text ""
        di as text "==== `v': by wave (Nnonmiss / mean / sd / share0 / min / max) ===="
        foreach y in 2005 2008 2011 2014 2018 2021 2024 {
            quietly summarize `v' if year_podes==`y', detail
            local n=r(N)
            local m=r(mean)
            local s=r(sd)
            local mn=r(min)
            local mx=r(max)
            quietly count if year_podes==`y' & `v'==0 & !missing(`v')
            local z0=r(N)
            di as text "  `y': N=" `n' "  mean=" %9.1f `m' "  sd=" %9.1f `s' "  N0=" `z0' "  min=" `mn' "  max=" `mx'
        }
    }
}

* plausibility: pop per household should be ~3-5 (sanity)
capture confirm variable pop
capture confirm variable n_hh
if !_rc {
    di as text ""
    di as text "==== pop / n_hh ratio (should be ~3-5 persons/hh) ===="
    gen double pph = pop / n_hh if n_hh>0 & !missing(pop,n_hh)
    tabstat pph, by(year_podes) stat(p50 mean min max) columns(stat)
}

* lag versions used as controls
di as text ""
di as text "==== L_pop / L_n_hh nonmissing by wave (in_sample) ===="
foreach v in L_pop L_n_hh {
    capture confirm variable `v'
    if !_rc {
        di as text "  --- `v' ---"
        table year_podes if in_sample==1, statistic(count `v') nototals
    }
}

di as text ""
di as text "==== DONE ===="
log close
