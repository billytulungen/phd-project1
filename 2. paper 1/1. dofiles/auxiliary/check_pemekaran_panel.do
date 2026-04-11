version 19
unicode encoding set "utf-8"
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

di "================================================================"
di "CHECK: Balanced panel via pemekaran crosswalk"
di "================================================================"

use "3. temp/podes_full_preaggregate.dta", clear
keep if !mi(id_parent_2003)

* ── 1. Hitung n_waves unik per id_parent_2003 ─────────────────────────────
* (pemekaran A→A+A1 keduanya crosswalk ke parent sama → dihitung 1 desa per wave)
bysort id_parent_2003 year_podes: gen n_raw_per_wave = _N   // raw IDs per parent×wave
bysort id_parent_2003 year_podes: keep if _n == 1           // 1 obs per parent×wave
bysort id_parent_2003: gen n_waves_uniq = _N

di _newline "--- DISTRIBUSI N_WAVES PER PARENT (setelah pemekaran di-collapse) ---"
tab n_waves_uniq

count if n_waves_uniq == 8
local n_bal = r(N)
di _newline "Desa parent 2003 yang hadir di SEMUA 8 wave: " %9.0fc `n_bal'
count if n_waves_uniq >= 7
di "Desa parent 2003 yang hadir di >= 7 wave:     " %9.0fc r(N)

* ── 2. Di antara yang balanced (8 wave): berapa yang punya pemekaran? ──────
di _newline "--- PEMEKARAN DALAM BALANCED SAMPLE (n_waves=8) ---"

* Simpan list parent yang balanced
preserve
    keep if n_waves_uniq == 8
    keep id_parent_2003
    duplicates drop
    tempfile balanced_parents
    save `balanced_parents'
restore

* Kembali ke data raw (sebelum deduplikasi)
use "3. temp/podes_full_preaggregate.dta", clear
keep if !mi(id_parent_2003)
merge m:1 id_parent_2003 using `balanced_parents', keep(3) nogen

* Hitung n_raw = berapa id_raw_str unik per parent×wave
bysort id_parent_2003 year_podes: gen n_raw = _N

* Collapse ke level parent×wave untuk lihat distribusi
bysort id_parent_2003 year_podes: keep if _n == 1

di "Obs di balanced sample (parent×wave): " _N

* Berapa parent yang pernah punya > 1 raw ID dalam satu wave (pemekaran)?
bysort id_parent_2003: egen max_raw = max(n_raw)
bysort id_parent_2003: keep if _n == 1

di _newline "Di antara " %9.0fc `n_bal' " balanced parents:"
count if max_raw == 1
di "  - Strictly 1:1 (tidak ada pemekaran):  " %9.0fc r(N)
count if max_raw > 1
di "  - Punya pemekaran (max n_raw > 1):     " %9.0fc r(N)
count if max_raw == 2
di "    → max_raw = 2 (split jadi 2):        " %9.0fc r(N)
count if max_raw == 3
di "    → max_raw = 3 (split jadi 3):        " %9.0fc r(N)
count if max_raw >= 4
di "    → max_raw >= 4 (split jadi 4+):      " %9.0fc r(N)

di _newline "Distribusi max_raw per balanced parent:"
tab max_raw if max_raw <= 10, miss

* ── 3. Ringkasan total raw obs di balanced panel ────────────────────────────
use "3. temp/podes_full_preaggregate.dta", clear
keep if !mi(id_parent_2003)
merge m:1 id_parent_2003 using `balanced_parents', keep(3) nogen

di _newline "--- TOTAL RAW OBS DALAM BALANCED PANEL ---"
di "Total raw obs (semua wave, semua raw IDs): " _N
bysort id_parent_2003 year_podes: keep if _n == 1
di "Total parent×wave obs (after collapse):    " _N

di _newline "================================================================"
di "SELESAI"
di "================================================================"
