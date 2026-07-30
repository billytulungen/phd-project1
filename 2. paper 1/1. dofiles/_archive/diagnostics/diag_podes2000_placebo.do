* diag_podes2000_placebo.do
* Cek feasibility PODES 2000 sebagai placebo/pre-period wave
* Verifikasi: (1) variabel konflik ada? (2) distribusi B12R1F2
* (3) ID overlap dengan panel b2003

cap log close
log using "2. paper 1/2. log/diag_podes2000_placebo.log", replace text

di "=== PODES 2000 (podes99.dta) — diagnostic ==="
di "Date: $S_DATE $S_TIME"

* ── 1. Load & describe ────────────────────────────────────────────────────
use "2. paper 1/00. rawdata/PODES/PODES 2000/podes99.dta", clear
di "N podes99: " _N

describe, short

* ── 2. Cek variabel konflik B12R1F2 ──────────────────────────────────────
di ""
di "=== Conflict variable B12R1F2 (Perkelahian masal) ==="
cap confirm variable b12r1f2
if _rc == 0 {
    di "b12r1f2 FOUND"
    tab b12r1f2, miss
    cap tab b12r1f3, miss   // trend variable
    di "b12r1f3 (trend):"
    tab b12r1f3, miss
}
else {
    di "b12r1f2 NOT FOUND — cek nama variabel"
    ds, has(type string)
    local svars `r(varlist)'
    foreach v of local svars {
        cap tab `v' if regexm(`v', "1") & length(`v')<=8, miss
    }
}

* ── 3. ID variables — cek format ─────────────────────────────────────────
di ""
di "=== ID variables ==="
ds, varwidth(20)
cap describe id_desa id_kec id_kab id_prov, simple
cap describe kd_prop kd_kab kd_kec kd_desa, simple
cap describe prop kab kec desa, simple

* ── 4. Try to read iddesa_gab file and merge ────────────────────────────
di ""
di "=== Merge podes99 with podes2000_iddesa_gab ==="
cap {
    * Save current data N for reference
    local N_raw = _N

    * Merge with iddesa_gab to get harmonized ID
    merge 1:1 using "2. paper 1/00. rawdata/PODES/PODES 2000/podes2000_iddesa_gab.dta", keep(1 3)
    tab _merge, miss
    di "Matched (have iddesa_gab): " e(N)
}

* ── 5. After merge: check conflict rates by region if matched ────────────
di ""
di "=== If B12R1F2 exists, mean conflict rate ==="
cap {
    * recode to numeric if string
    gen conflict_2000 = (b12r1f2 == "1") if b12r1f2 != ""
    sum conflict_2000
    di "Mean conflict_2000 (Perkelahian masal): " r(mean)*100 "%"
}

* ── 6. Cross-check with panel b2003 ID universe ─────────────────────────
di ""
di "=== Cross-check: how many podes99 village IDs match id_parent_2003 ==="
cap {
    * Load panel to get list of id_parent_2003
    preserve
        use "2. paper 1/4. cleandata/podes_mmi_b2003.dta", clear
        keep id_parent_2003
        duplicates drop id_parent_2003, force
        rename id_parent_2003 iddesa_gab
        gen in_panel_2003 = 1
        tempfile panel_ids
        save `panel_ids'
    restore

    cap confirm variable iddesa_gab
    if _rc == 0 {
        merge m:1 iddesa_gab using `panel_ids', keep(1 3) nogen
        di "P2000 villages matched to panel id_parent_2003:"
        count if in_panel_2003 == 1
        count if in_panel_2003 == .
        di "Match rate: " r(N)/_N*100 "%"
    }
}

log close
di "=== Done ==="
