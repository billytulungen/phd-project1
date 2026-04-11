version 19
unicode encoding set "utf-8"
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/"

di "================================================================"
di "CHECK: Match rate per wave + desa yang ada di semua wave"
di "================================================================"

use "3. temp/podes_full_preaggregate.dta", clear

di _newline "Total obs: " _N
count if mi(year_podes)
di "Obs dengan year_podes missing: " r(N)

* --- 1. Match rate per wave ---
di _newline "--- MATCH RATE PER WAVE ---"
gen byte matched = !mi(id_parent_2003)
tabstat matched, by(year_podes) stat(sum count mean) format(%9.0fc)

* --- 2. Distribusi n_waves per desa ---
di _newline "--- DISTRIBUSI N_WAVES (berapa wave per id_parent_2003) ---"
preserve
    keep if !mi(id_parent_2003)
    bysort id_parent_2003: gen n_waves = _N
    * Unique per desa (parent 2003)
    bysort id_parent_2003: keep if _n == 1
    di "Total desa unik (id_parent_2003): " _N
    tab n_waves
restore

* --- 3. Desa yang muncul di SEMUA 8 wave ---
di _newline "--- DESA YANG ADA DI SEMUA 8 WAVE ---"
preserve
    keep if !mi(id_parent_2003)
    * Hitung berapa wave unik per id_parent_2003
    bysort id_parent_2003 year_podes: keep if _n == 1   // 1 obs per desa-wave
    bysort id_parent_2003: gen n_waves_uniq = _N
    bysort id_parent_2003: keep if _n == 1
    di "Desa dengan n_waves = 8 (balanced): " `: di %9.0fc sum(n_waves_uniq == 8)'
    count if n_waves_uniq == 8
    di "  → " r(N) " desa hadir di semua 8 wave"
    count if n_waves_uniq >= 7
    di "  → " r(N) " desa hadir di >= 7 wave"
    count if n_waves_uniq >= 6
    di "  → " r(N) " desa hadir di >= 6 wave"
    tab n_waves_uniq
restore

* --- 4. Ringkasan per wave: total, matched, unmatched ---
di _newline "--- RINGKASAN LENGKAP ---"
preserve
    gen byte _m = !mi(id_parent_2003)
    collapse (count) total = _m (sum) matched = _m, by(year_podes)
    gen unmatched = total - matched
    gen match_pct = matched / total * 100
    format match_pct %6.2f
    format total matched unmatched %9.0fc
    list year_podes total matched unmatched match_pct, noobs sep(0)
    * Total row
    qui sum total
    local tot_tot = r(sum)
    qui sum matched
    local tot_mat = r(sum)
    local tot_unm = `tot_tot' - `tot_mat'
    local tot_pct = `tot_mat' / `tot_tot' * 100
    di "TOTAL: " %9.0fc `tot_tot' " obs | matched: " %9.0fc `tot_mat' " | unmatched: " %9.0fc `tot_unm' " | " %6.2f `tot_pct' "%"
restore

di _newline "================================================================"
di "SELESAI"
di "================================================================"
