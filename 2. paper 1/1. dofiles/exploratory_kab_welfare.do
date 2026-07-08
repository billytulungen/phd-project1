version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/exploratory_kab_welfare.log", replace text
di as text "==== EXPLORATORY: district welfare vs earthquake exposure ===="
use "3. temp/kab_welfare_panel.dta", clear
egen kabid = group(kab)
destring gvar, replace force
xtset kabid year
di as text "N kab-year: " _N
count if !missing(pov_rate)
di as text "poverty non-missing: " r(N)
tab gvar if year==2010, missing

* ---- Poverty Rate (% pop): expect POSITIVE (earthquake raises poverty) ----
di as text " "
di as text "==== POVERTY RATE ===="
set seed 42
capture noisily csdid pov_rate, ivar(kabid) time(year) gvar(gvar) method(dripw) notyet
if !_rc {
    csdid_estat simple
    matrix S=r(table)
    di as text "  RESULT pov_rate ATT= " %8.4f S[1,1] " SE= " %7.4f S[2,1] " p= " %6.4f S[4,1]
    csdid_estat event
    matrix E=r(table)
    di as text "  pov_rate Pre_avg= " %8.4f E[1,1] " p= " %6.4f E[4,1] "  Post_avg= " %8.4f E[1,2] " p= " %6.4f E[4,2]
}

* ---- log per-capita expenditure: expect NEGATIVE (earthquake lowers spending) ----
di as text " "
di as text "==== LN PER-CAPITA EXPENDITURE ===="
gen double ln_pcexp = ln(pc_exp)
set seed 42
capture noisily csdid ln_pcexp, ivar(kabid) time(year) gvar(gvar) method(dripw) notyet
if !_rc {
    csdid_estat simple
    matrix S2=r(table)
    di as text "  RESULT ln_pcexp ATT= " %8.4f S2[1,1] " SE= " %7.4f S2[2,1] " p= " %6.4f S2[4,1]
    csdid_estat event
    matrix E2=r(table)
    di as text "  ln_pcexp Pre_avg= " %8.4f E2[1,1] " p= " %6.4f E2[4,1] "  Post_avg= " %8.4f E2[1,2] " p= " %6.4f E2[4,2]
}
di as text "==== DONE ===="
log close
