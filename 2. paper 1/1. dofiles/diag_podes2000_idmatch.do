* diag_podes2000_idmatch.do
* Cek ID matching: podes99.dta → id_parent_2003 panel
* Juga verifikasi variabel yang tersedia untuk balance check

cap log close

use "2. paper 1/00. rawdata/PODES/PODES 2000/podes99.dta", clear
di "N podes99: " _N

* ── 1. Lihat ID variables yang ada ───────────────────────────────────────
di "=== ID variable format ==="
list prop kab kec desa drh in 1/3, clean
di "prop type: " "`: type prop'"
di "kab  type: " "`: type kab'"
di "kec  type: " "`: type kec'"
di "desa type: " "`: type desa'"

* ── 2. Construct iddesa_gab dari komponen ID ─────────────────────────────
* Format 2003: prov(2)+kab(2)+kec(3)+desa(3) = 10 chars = iddesa_gab
* Try to construct
di ""
di "=== Construct iddesa_gab from prop+kab+kec+desa ==="
gen str10 iddesa_gab = string(prop, "%02.0f") + ///
                       string(kab,  "%02.0f") + ///
                       string(kec,  "%03.0f") + ///
                       string(desa, "%03.0f")

list iddesa_gab in 1/5, clean
di "Unique iddesa_gab constructed: " `: di _N'

* ── 3. Merge dengan podes2000_iddesa_gab.dta ─────────────────────────────
di ""
di "=== Merge dengan podes2000_iddesa_gab to validate ID construction ==="
merge 1:1 iddesa_gab using "2. paper 1/00. rawdata/PODES/PODES 2000/podes2000_iddesa_gab.dta", ///
    keepusing(iddesa_gab) nogen keep(1 3)
tab _merge, miss
* Not available so check directly
di "Matched via constructed iddesa_gab: checking..."

* ── 4. Merge dengan panel b2003 untuk cek overlap ───────────────────────
di ""
di "=== Overlap dengan id_parent_2003 panel ==="
preserve
    use "2. paper 1/4. cleandata/podes_mmi_b2003.dta", clear
    keep id_parent_2003
    duplicates drop id_parent_2003, force
    rename id_parent_2003 iddesa_gab
    gen in_panel = 1
    tempfile p2003ids
    save `p2003ids'
restore

merge m:1 iddesa_gab using `p2003ids', keep(1 3)

di ""
di "=== P2000 match result ==="
count if _merge == 3
local n_matched = r(N)
count if _merge == 1
local n_unmatched = r(N)
di "Matched to id_parent_2003: " `n_matched' " (" %5.1f `n_matched'/_N*100 "% )"
di "Unmatched (no 2003 parent): " `n_unmatched' " (" %5.1f `n_unmatched'/_N*100 "% )"

* ── 5. Conflict rate among matched villages ──────────────────────────────
di ""
di "=== Conflict rate: matched vs unmatched ==="
gen conflict_1999 = (b12r1f2 == 1) if b12r1f2 != .
sum conflict_1999 if _merge == 3
di "Mean conflict 1999 (matched to 2003): " %5.3f r(mean)*100 "%"
sum conflict_1999 if _merge == 1
di "Mean conflict 1999 (unmatched): " %5.3f r(mean)*100 "%"

* ── 6. Province distribution of unmatched ────────────────────────────────
di ""
di "=== Province distribution: unmatched 2000 villages ==="
tab prop if _merge == 1, sort

* ── 7. Trend variable B12R1F3 ────────────────────────────────────────────
di ""
di "=== B12R1F3: trend in conflict (among matched conflict villages) ==="
tab b12r1f3 if conflict_1999 == 1 & _merge == 3, miss

di "=== DONE ==="
