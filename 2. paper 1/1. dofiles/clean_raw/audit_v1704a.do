version 19
set more off
capture log close
log using "/Users/billytulungen/PhD Project/2. paper 1/2. log/audit_v1704a.log", replace text

di "=== PODES 2003: Block 17 conflict variables ==="

use "/Users/billytulungen/PhD Project/2. paper 1/00. rawdata/PODES/PODES 2003/podes03.dta", clear

di "Obs: `=_N'"

di _n "--- All variables matching v17* ---"
ds v17*

* CRITICAL: v1703, v1704a, etc. are STRING in podes03.dta — destring first
destring v1702 v1703 v1704a v1704b v1704d v1704e, replace

di _n "--- tab v1702 (Layout: Kantor Parpol) ---"
tab v1702, m

di _n "--- tab v1703 (Layout: Konflik setahun terakhir) ---"
tab v1703, m

di _n "--- tab v1704a (Layout: Jenis konflik) ---"
tab v1704a, m

di _n "--- tab v1704a if v1703 == 1 (only conflict villages) ---"
tab v1704a if v1703 == 1, m

di _n "--- Cross-tab v1703 x v1704a ---"
tab v1703 v1704a, m

di _n "--- tab v1704b if v1703 == 1 (Konflik baru/lama) ---"
tab v1704b if v1703 == 1, m

di _n "--- summ v1704c if v1703 == 1 (korban meninggal) ---"
cap summ v1704c if v1703 == 1

di _n "--- tab v1704d if v1703 == 1 (Penyelesaian damai) ---"
tab v1704d if v1703 == 1, m

di _n "--- tab v1704e if v1703 == 1 (Yang menyelesaikan) ---"
tab v1704e if v1703 == 1, m

* Check variable labels
di _n "--- Variable labels for v17xx ---"
ds v17*
foreach v in `r(varlist)' {
    local lbl : var label `v'
    di "  `v' : `lbl'"
}

log close
