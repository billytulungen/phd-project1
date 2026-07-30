* diag_podes2000_idmatch.do — v2
cap log close

use "2. paper 1/00. rawdata/PODES/PODES 2000/podes99.dta", clear
di "N podes99: " _N

* Construct iddesa_gab
gen str10 iddesa_gab = string(prop,"%02.0f") + string(kab,"%02.0f") + ///
                       string(kec,"%03.0f") + string(desa,"%03.0f")

* Gen conflict variable (1=yes, 2=no → recode)
gen conflict_1999 = (b12r1f2 == 1) if b12r1f2 != .
sum conflict_1999
di "Conflict rate 1999 (all villages): " %5.3f r(mean)*100 "%"

* ── Match to id_parent_2003 panel ────────────────────────────────────────
di ""
di "=== Overlap dengan id_parent_2003 ==="
preserve
    use "2. paper 1/4. cleandata/podes_mmi_b2003.dta", clear
    keep id_parent_2003
    duplicates drop id_parent_2003, force
    rename id_parent_2003 iddesa_gab
    gen in_panel = 1
    tempfile p2003ids
    save `p2003ids'
restore

merge m:1 iddesa_gab using `p2003ids'

di ""
count if _merge == 3
local n_match = r(N)
count if _merge == 1
local n_only00 = r(N)
count if _merge == 2
local n_only03 = r(N)

di "Matched (in both P2000 and P2003 panel): " `n_match' " (" %5.1f `n_match'/_N*100 "%)"
di "P2000 only (no 2003 parent):              " `n_only00' " (" %5.1f `n_only00'/_N*100 "%)"
di "P2003 only (not in P2000):                " `n_only03'

di ""
di "=== Conflict rate: matched villages only ==="
sum conflict_1999 if _merge == 3
di "Mean conflict 1999 (matched to panel): " %5.3f r(mean)*100 "%"

di ""
di "=== Province: unmatched P2000 villages ==="
tab prop if _merge == 1, sort miss

di ""
di "=== B12R1F3 trend (matched villages, conflict_1999==1) ==="
tab b12r1f3 if conflict_1999 == 1 & _merge == 3, miss

di "=== DONE ==="
