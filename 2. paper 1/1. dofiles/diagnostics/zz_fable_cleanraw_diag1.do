********************************************************************************
* zz_fable_cleanraw_diag1.do
* FABLE AUDIT 2026-07-31: raw-cleaning segment — checks on EXISTING outputs
* Output: none (diagnostics only)
********************************************************************************
version 19
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_fable_cleanraw_diag1.log", replace text

di "===== A. PREAGGREGATE: N, waves, ids ====="
use "3. temp/podes_full_preaggregate.dta", clear
count
tab year_podes, missing

di "--- A2. duplicates of id_raw_str x year_podes ---"
duplicates report id_raw_str year_podes

di "--- A3. invalid/empty id_raw_str by wave ---"
gen byte bad_id = (mi(id_raw_str) | id_raw_str == "" | strlen(id_raw_str) != 10)
tab year_podes bad_id, missing

di "--- A4. unmatched (mi id_parent_2003) by wave ---"
gen byte unm = mi(id_parent_2003)
tab year_podes unm

di "--- A5. conflict vars: nonmissing and mean by wave ---"
foreach v in conflict_intergroup conflict_warga conflict_desa conflict_suku {
    di "== `v' =="
    tabstat `v', by(year_podes) stat(n mean) format(%12.4f)
    tab year_podes if mi(`v')
}

di "--- A6. conflict var value range check (must be 0/1/.) ---"
foreach v in conflict_intergroup conflict_warga conflict_desa conflict_suku {
    qui count if !inlist(`v', 0, 1) & !mi(`v')
    di "`v': non-binary nonmissing values = " r(N)
}

di "--- A7. covariates: nonmissing count + mean by wave ---"
foreach v in pop n_hh n_puskesmas pusk_avail n_schl_prm any_hh_elec rd_asph internet mblphn police dist_district_cap {
    di "== `v' =="
    tabstat `v', by(year_podes) stat(n mean min max) format(%14.3f)
}

di "--- A8. zero-value shares (fabricated-zero screen) ---"
foreach v in pop n_hh {
    di "== `v'==0 by wave =="
    gen byte _z = (`v' == 0) if !mi(`v')
    tab year_podes _z
    drop _z
}

di "===== B. MATCH RATE TABLE vs preaggregate ====="
preserve
import delimited "5. output/tables/matchrate_stage1.csv", clear varnames(1)
list, noobs
restore

di "===== C. HARMONIZED BALANCED PANEL ====="
use "4. cleandata/podes_panel_harmonized.dta", clear
count
tab year_podes, missing
codebook village_code, compact
bysort village_code: gen _nw = _N
tab _nw
drop _nw
di "--- C2. conflict rates by wave (balanced) ---"
foreach v in conflict_any conflict_intergroup conflict_warga conflict_desa conflict_suku {
    tabstat `v', by(year_podes) stat(n mean) format(%12.4f)
}
di "--- C3. pop: missing and zero by wave (balanced) ---"
gen byte pop_miss = mi(pop)
gen byte pop_zero = (pop == 0) if !mi(pop)
tab year_podes pop_miss
tab year_podes pop_zero
di "--- C4. n_raw_villages sanity ---"
tabstat n_raw_villages, by(year_podes) stat(n mean max)

di "===== D. UNBALANCED PANEL ====="
use "4. cleandata/podes_panel_unbalanced.dta", clear
count
tab year_podes, missing
di "--- D2. empty-string parent check ---"
count if id_parent_2003 == ""
count if mi(id_parent_2003)
di "--- D3. n_waves distribution ---"
tab n_waves

di "===== E. p2005 HARMONIZED (primary vintage) ====="
use "4. cleandata/podes_panel_p2005_harmonized.dta", clear
count
tab year_podes, missing
foreach v in conflict_any conflict_intergroup {
    cap tabstat `v', by(year_podes) stat(n mean) format(%12.4f)
}

di "===== F. b2005 HARMONIZED ====="
use "4. cleandata/podes_panel_b2005_harmonized.dta", clear
count
tab year_podes, missing

log close
