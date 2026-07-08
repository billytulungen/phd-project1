version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/exploratory_kab_welfare_thr.log", replace text
foreach f in thr25 thr0 {
    di as text " "
    di as text "======== threshold file: `f' ========"
    use "3. temp/kab_welfare_`f'.dta", clear
    egen kabid = group(kab)
    destring gvar, replace force
    gen double ln_pcexp = ln(pc_exp)
    foreach y in pov_rate ln_pcexp {
        set seed 42
        capture noisily csdid `y', ivar(kabid) time(year) gvar(gvar) method(dripw) notyet
        if !_rc {
            csdid_estat simple
            matrix S=r(table)
            csdid_estat event
            matrix E=r(table)
            di as text "  RESULT `f' `y': ATT= " %8.4f S[1,1] " p= " %6.4f S[4,1] "  Pre_avg= " %8.4f E[1,1] " p= " %6.4f E[4,1] "  Post= " %8.4f E[1,2] " p= " %6.4f E[4,2]
        }
    }
}
di as text "==== DONE ===="
log close
