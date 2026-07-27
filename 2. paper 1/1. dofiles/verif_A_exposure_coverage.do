********************************************************************************
* verif_A_exposure_coverage.do
* VERIFIKASI A (independen, Opus): apakah 457 desa West Sumatra yang baru
* pulih benar-benar punya catatan exposure, atau di-fill 0 secara diam-diam?
* 35,244 dari 299,201 baris in_sample gagal match ke exposure_windowed_nb2005.csv
* dan langsung di-set 0. Siapa mereka?
* Output: log saja
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/verif_A_exposure_coverage.log", replace text

di _dup(78) "="
di "VERIF A: cakupan exposure vs panel pasca-perbaikan   $S_DATE $S_TIME"
di _dup(78) "="

* ---------------------------------------------------------------- exposure key
import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
di "exposure rows = " _N
gen byte in_expo = 1
keep id_parent_2003 year_podes in_expo
duplicates drop
di "exposure unique id x year = " _N
tempfile e2
save `e2', replace

* ------------------------------------------------------------------- panel
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
gen prov = substr(id_parent_2003, 1, 2)
gen byte p13 = prov == "13"

merge m:1 id_parent_2003 year_podes using `e2', keep(master match) nogenerate
replace in_expo = 0 if missing(in_expo)

di _newline as text "=== A1. match rate keseluruhan ==="
tab in_expo, m

di _newline as text "=== A2. prov 13 vs sisa Indonesia ==="
tab p13 in_expo, row

di _newline as text "=== A3. per wave ==="
tab wave_num in_expo, row

di _newline as text "=== A4. per provinsi, 15 terburuk ==="
preserve
    gen byte miss = (in_expo == 0)
    collapse (mean) share_miss = miss (count) n = miss, by(prov)
    gsort -share_miss
    list prov share_miss n in 1/15, sep(0) noobs
restore

di _newline as text "=== A5. APAKAH desa yang tak-match itu SELALU tak-match? ==="
di "  (kalau ya = desa itu tidak ada di peta/exposure sama sekali)"
bysort id_parent_2003: egen byte ever_expo = max(in_expo)
bysort id_parent_2003: egen byte all_expo  = min(in_expo)
preserve
    keep id_parent_2003 ever_expo all_expo p13
    duplicates drop
    di "  desa unik in_sample = " _N
    tab ever_expo, m
    di "  -- desa yang TIDAK PERNAH punya exposure --"
    count if ever_expo == 0
    di "  -- di antaranya, prov 13 --"
    count if ever_expo == 0 & p13 == 1
    di "  -- desa dengan cakupan SEBAGIAN (sumber bias terbesar) --"
    count if ever_expo == 1 & all_expo == 0
restore

di _newline as text "=== A6. konsekuensi: treatment di desa tak-tercakup ==="
di "  Kalau desa tak ada di exposure, d6_w1 dipaksa 0 -> dihitung KONTROL."
di "  Cek: berapa treated village-wave hilang kalau mereka dibuang?"

log close
di "==== VERIF A SELESAI ===="
