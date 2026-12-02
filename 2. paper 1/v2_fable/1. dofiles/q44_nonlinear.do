********************************************************************************
* q44_nonlinear.do
* D168: v8 specification (D165) estimated as LPM (reghdfe), Poisson FE (ppmlhdfe) and conditional FE logit (clogit)
* Design: plain TWFE; unit FE + province x wave FE; ln(pop SP2010) x wave controls; exposure gs = G / SD (sp2010 sample);
*         indices 9 (PGA ShakeMap) and 10 (MMI ShakeMap > V); populations PU040 (pu 1) and PU025 (pu 2);
*         SE clustered by kecamatan (main) and kabupaten. LPM gate: b equals q40 (sp2010, population control).
*         Poisson: y 0/1, coefficient = proportional change (exp(b) - 1); always-zero units drop without bias.
*         clogit: log odds; identified only from units whose outcome changes; province x wave as dummies.
*         Separation (D168, decided after the first run failed to converge): province x wave cells in which every
*         remaining observation has the same outcome perfectly predict it; they are dropped iteratively together with
*         units that lose within-unit variation (the limit of the MLE, as ppmlhdfe does). Counts are logged.
*         clogit uses ln(pop) x waves 2014-2024 only (2011 = reference, as q40): with all five interactions their sum
*         equals ln(pop), which the conditioning on the unit removes; clogit does not drop that redundant parameter
*         and fails to converge (diagnosed in q44b_clogit_cek.do). reghdfe/ppmlhdfe drop it automatically.
*         Same for province x wave dummies: 2011 is the reference wave within each province (variable pw).
* Input : 4. cleandata/q44_panel_v8.dta (q44_ekspor.py)
* Output: 5. output/tables/q44/q44_hasil.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/q44_nonlinear.log", replace text

capture mkdir "5. output/tables/q44"
which reghdfe
which ppmlhdfe

tempname H
postfile `H' str6 model byte pu str6 indeks str4 klaster double(b se p n n_unit n_klaster) using "5. output/tables/q44/q44_hasil.dta", replace

use "4. cleandata/q44_panel_v8.dta", clear
* units appear in both populations (PU040 is a subset of PU025): every model is run within one pu
isid pu unit wave
foreach pu in 1 2 {
    foreach g in gs9 gs10 {
        local ix = cond("`g'" == "gs9", "PGA_SM", "MMI_SM")
        foreach cl in kec_id kab_id {
            local cn = cond("`cl'" == "kec_id", "kec", "kab")
            * (1) LPM, y in percentage points
            quietly reghdfe y100 `g' i.wave#c.lnpop if pu == `pu', absorb(unit provwave) vce(cluster `cl')
            post `H' ("LPM") (`pu') ("`ix'") ("`cn'") (_b[`g']) (_se[`g']) (2*ttail(e(df_r), abs(_b[`g']/_se[`g']))) (e(N)) (e(N_full)) (e(N_clust))
            di as res "LPM pu `pu' `ix' `cn': b = " %9.5f _b[`g'] " se = " %8.5f _se[`g'] " N = " e(N)
            * (2) Poisson FE, y 0/1
            quietly ppmlhdfe y01 `g' i.wave#c.lnpop if pu == `pu', absorb(unit provwave) vce(cluster `cl')
            post `H' ("PPML") (`pu') ("`ix'") ("`cn'") (_b[`g']) (_se[`g']) (2*normal(-abs(_b[`g']/_se[`g']))) (e(N)) (e(N_full)) (e(N_clust))
            di as res "PPML pu `pu' `ix' `cn': b = " %9.5f _b[`g'] " se = " %8.5f _se[`g'] " N = " e(N) " (full " e(N_full) ")"
        }
    }
}

* (3) conditional FE logit on the separation-free sample
foreach pu in 1 2 {
    preserve
    keep if pu == `pu'
    local n0 = _N
    local changed = 1
    local it = 0
    while `changed' {
        local it = `it' + 1
        local nb = _N
        bysort unit: egen double v_u = sd(y01)
        drop if v_u == 0                       // units with no within-unit variation carry no information
        bysort provwave: egen double m_c = mean(y01)
        drop if m_c == 0 | m_c == 1            // separated province x wave cells (dummy -> -inf / +inf)
        drop v_u m_c
        local changed = (_N < `nb')
    }
    * province x wave dummies with 2011 as the reference wave in EVERY province: the five dummies of a province sum to
    * a time-invariant province indicator, which the conditioning on the unit removes (redundant parameters otherwise)
    gen int pw = cond(wave == 2011, 0, provwave)
    quietly tab unit
    di as res "CLOGIT pu `pu': separation-free sample " _N " obs, " r(r) " units (from " `n0' " obs; " `it' " passes)"
    foreach g in gs9 gs10 {
        local ix = cond("`g'" == "gs9", "PGA_SM", "MMI_SM")
        foreach cl in kec_id kab_id {
            local cn = cond("`cl'" == "kec_id", "kec", "kab")
            quietly clogit y01 `g' ib0.pw i(2014 2018 2021 2024).wave#c.lnpop, group(unit) vce(cluster `cl') iterate(200)
            local conv = e(converged)
            quietly count if e(sample)
            local nobs = r(N)
            quietly tab unit if e(sample)
            local ng = r(r)
            post `H' ("CLOGIT") (`pu') ("`ix'") ("`cn'") (_b[`g']) (_se[`g']) (2*normal(-abs(_b[`g']/_se[`g']))) (`nobs') (`ng') (e(N_clust))
            di as res "CLOGIT pu `pu' `ix' `cn': b = " %9.5f _b[`g'] " se = " %8.5f _se[`g'] " OR = " %6.4f exp(_b[`g']) " N = " `nobs' " units = " `ng' " converged = " `conv'
        }
    }
    restore
}
postclose `H'

use "5. output/tables/q44/q44_hasil.dta", clear
export delimited using "5. output/tables/q44/q44_hasil.csv", replace
list, sepby(model) noobs abbreviate(10)
log close
