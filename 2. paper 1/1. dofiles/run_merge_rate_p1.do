********************************************************************************
* run_merge_rate_p1.do
* Hitung merge rate Paper 1 mengikuti metode Cassidy
* Jalankan SETELAH wide-format panel tersedia di dataset sementara
* Input: dataset wide format (setelah merge semua wave, sebelum keep if)
* Output: angka mean dan median merge_rate ke log
********************************************************************************

version 19
set more off
capture log close
log using "/Users/billytulungen/PhD Project/2. paper 1/2. log/merge_rate_p1.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1/"

* ============================================================
* Opsi A: Load dari podes_full_preaggregate.dta (long format)
* Hitung merge_rate dalam long format, diadaptasi
* ============================================================

use "3. temp/podes_full_preaggregate.dta", clear

di "=== DATASET INFO ==="
di "N obs total: " _N
tab year_podes

* --- Cek coverage id_parent_2003 per wave ---
di "=== COVERAGE id_parent_2003 PER WAVE ==="
gen has_parent = (id_parent_2003 != "")
tabstat has_parent, by(year_podes) stat(sum mean) columns(statistics)

* --- Untuk setiap (parent × wave): ada pop? ---
bys id_parent_2003 year_podes: egen has_pop_wave = max(!mi(pop) & pop > 0)

* --- Satu baris per (parent × wave) ---
bys id_parent_2003 year_podes: gen wave_first = (_n == 1)

* --- Hitung berapa wave yang tercakup per parent ---
gen wave_covered = has_pop_wave * wave_first
bys id_parent_2003: egen n_waves_covered = total(wave_covered)

* --- Satu baris per parent ---
bys id_parent_2003: gen first = (_n == 1)

di ""
di "=== DISTRIBUSI WAVE COVERAGE PER PARENT VILLAGE ==="
di "Total unique parent villages: " .
count if first
tab n_waves_covered if first

* --- merge_success: tercakup di SEMUA 8 wave ---
gen merge_success_8 = (n_waves_covered == 8)

* --- merge_success: tercakup di SETIDAKNYA 4 core wave (2003,2005,2008,2011) ---
*     proxy jika crosswalk ke 2014-2024 belum lengkap
gen merge_success_4 = (n_waves_covered == 4)

* --- merge_rate per kabupaten ---
* (bps di dataset ini = 4-digit kabupaten code)
bys bps: egen merge_rate_8  = mean(merge_success_8)  if first
bys bps: egen merge_rate_4  = mean(merge_success_4)  if first
bys bps: gen  distr_level   = (first & bps != .)

* --- Excluded provinces ---
gen excluded = inrange(bps,3400,3499) | ///
               inrange(bps,3100,3199) | ///
               inrange(bps,1100,1199) | ///
               inrange(bps,9100,9199) | ///
               inrange(bps,9400,9499)

di ""
di "============================================================"
di "MERGE RATE — ALL DISTRICTS"
di "============================================================"
di "--- Merge rate: tercakup semua 8 wave ---"
sum merge_rate_8 if distr_level, detail

di "--- Merge rate: tercakup 4 core wave (2003,2005,2008,2011) ---"
sum merge_rate_4 if distr_level, detail

di ""
di "============================================================"
di "MERGE RATE — ANALYSIS SAMPLE (excl. 5 provinces)"
di "============================================================"
di "--- 8 wave coverage ---"
sum merge_rate_8 if distr_level & !excluded, detail

di "--- 4 core wave coverage ---"
sum merge_rate_4 if distr_level & !excluded, detail

di ""
di "=== Kabupaten dengan merge_rate_8 < 50% (analysis sample) ==="
list bps merge_rate_8 if distr_level & !excluded & merge_rate_8 < .5

log close
di "SELESAI — lihat log: 2. log/merge_rate_p1.log"
