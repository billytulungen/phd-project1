********************************************************************************
* d03_honestdid_v3.do  (v2_fable, PAP v3)
* HonestDiD (Rambachan and Roth 2023) as DESCRIPTIVE sensitivity for PAP v3 section 7: sensitivity of tau to
* post-earthquake violations of parallel trends, on two FIXED episode sets with the episode-jackknife covariance:
*   L1 = episodes with lead -2:        b = (lead -2, tau),                 pre(1/1) post(2/2)
*   L3 = episodes with leads -4..-2:   b = (lead -4, lead -3, lead -2, tau), pre(1/3) post(4/4)
* b is NOT centred on a placebo mean and no RI covariance is used (audit finding B1).
*   relative magnitudes  Mbar in {0, 0.5, 1, 1.5, 2} plus a fine grid 0(0.1)4 for the breakdown values;
*   smoothness           M    in {0, 0.005, 0.01, 0.02} (L3 only; appendix).
* A set is skipped when it has fewer episodes than coefficients + 1 (singular covariance).
* Argument: suffix ("_v3" for actual, "_v3_PLASEBO" for the code test on placebo outputs).
* Output: 5. output/tables/d03_honestdid`suf'.csv, d03_honestdid_titik_patah`suf'.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
args suf
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/d03_honestdid`suf'.log", replace text
which honestdid

tempfile hasil
local ada = 0
foreach hs in L1 L3 {
    import delimited using "5. output/tables/d02_honestdid_bV`suf'.csv", clear varnames(1) asdouble
    keep if himpunan == "`hs'"
    sort urut
    local k = _N
    local nep = n_episode[1]
    if `nep' < `k' + 1 {
        di as txt "set `hs': `nep' episodes for `k' coefficients - skipped (singular covariance)"
        continue
    }
    mkmat b, matrix(bt)
    matrix b = bt'
    local vl ""
    forvalues i = 1/`k' {
        local vl "`vl' v_`i'"
    }
    mkmat `vl', matrix(V)
    matrix list b
    matrix list V
    local kp = `k' - 1
    local daftar "rm rm_halus"
    if "`hs'" == "L3" local daftar "rm rm_halus sd"
    foreach d of local daftar {
        if "`d'" == "rm"       local opt "delta(rm) mvec(0 0.5 1 1.5 2)"
        if "`d'" == "rm_halus" local opt "delta(rm) mvec(0(0.1)4)"
        if "`d'" == "sd"       local opt "delta(sd) mvec(0 0.005 0.01 0.02)"
        capture noisily honestdid, pre(1/`kp') post(`k'/`k') b(b) vcov(V) `opt' gridPoints(2000)
        if _rc {
            di as err "honestdid failed for set `hs', `d' (rc " _rc ")"
            continue
        }
        mata: st_matrix("CI", `s(HonestEventStudy)'.CI)
        preserve
        clear
        svmat double CI
        rename (CI1 CI2 CI3) (mbar lb ub)
        gen byte selang_asli = missing(mbar)   // honestdid's first row: the original (non-robust) interval
        gen himpunan = "`hs'"
        gen delta = "`d'"
        gen n_episode = `nep'
        gen kovarians = "jackknife episode"
        if `ada' append using `hasil'
        save `hasil', replace
        local ada = 1
        restore
    }
}
if `ada' == 0 {
    di as txt "no set could be run"
    clear
    set obs 1
    gen himpunan = "tidak ada himpunan yang dapat dijalankan"
    export delimited using "5. output/tables/d03_honestdid`suf'.csv", replace
    log close
    exit
}
use `hasil', clear
sort himpunan delta mbar
export delimited using "5. output/tables/d03_honestdid`suf'.csv", replace
list, sepby(himpunan delta)

* breakdown value on the fine RM grid: smallest Mbar whose interval contains zero
keep if delta == "rm_halus" & selang_asli == 0   // robust intervals only
gen memuat_nol = (lb <= 0 & ub >= 0)
collapse (min) mbar_patah_nol = mbar if memuat_nol == 1, by(himpunan)
export delimited using "5. output/tables/d03_honestdid_titik_patah`suf'.csv", replace
list
log close
