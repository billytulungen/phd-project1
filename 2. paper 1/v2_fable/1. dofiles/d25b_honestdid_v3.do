********************************************************************************
* d25b_honestdid_v3.do
* Deviation D9(b) (logged before the run): HonestDiD (Rambachan & Roth 2023) for the A1 main specification,
* dCdH with province x wave comparison, KRB class 3-4, MMI >= VI. Event-time vector (-3, -2, 0, 1) =
* (placebo 2, placebo 1, effect 1, effect 2) with jackknife (leave-one-earthquake-out) covariance from
* d24_spesifikasi_utama_v3.py. Run for design fe and ab, overlap rule 0 (all cells) and 30.
* Restrictions: relative magnitudes (Mbar 0 to 2) and smoothness (M 0 to 0.02); post = l = 0 and l = 1 separately.
* honestdid uses normal critical values (the CV3 t(E*-1) intervals in d24 are wider).
* Input : 5. output/tables/d24_bV_dcdh_P_v3.csv
* Output: 5. output/tables/d25b_honestdid_v3.csv ; log 2. log/d25b_honestdid_v3.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/d25b_honestdid_v3.log", replace text
which honestdid

tempfile hasil
local ada = 0
foreach d in fe ab {
    foreach o in 0 30 {
        import delimited using "5. output/tables/d24_bV_dcdh_P_v3.csv", clear varnames(1) asdouble
        keep if desain == "`d'" & aturan_overlap == `o'
        sort t
        assert _N == 4
        mkmat b, matrix(bt)
        matrix b = bt'
        mkmat v1 v2 v3 v4, matrix(V)
        matrix list b
        matrix list V
        foreach p in 3 4 {
            foreach r in rm sd {
                if "`r'" == "rm" local opt "delta(rm) mvec(0(0.25)2)"
                if "`r'" == "sd" local opt "delta(sd) mvec(0 0.0025 0.005 0.01 0.02)"
                capture noisily honestdid, pre(1/2) post(`p'/`p') b(b) vcov(V) `opt' gridPoints(2000)
                if _rc {
                    di as err "honestdid failed: `d' overlap `o' post `p' `r' (rc " _rc ")"
                    continue
                }
                mata: st_matrix("CI", `s(HonestEventStudy)'.CI)
                preserve
                clear
                svmat double CI
                rename (CI1 CI2 CI3) (m lb ub)
                gen byte selang_asli = missing(m)
                gen desain = "`d'"
                gen aturan_overlap = `o'
                gen horizon = cond(`p' == 3, "l=0", "l=1")
                gen batasan = "`r'"
                if `ada' append using `hasil'
                save `hasil', replace
                local ada = 1
                restore
            }
        }
    }
}
use `hasil', clear
sort desain aturan_overlap horizon batasan m
foreach v in lb ub {
    replace `v' = 100 * `v'      // percentage points
}
export delimited using "5. output/tables/d25b_honestdid_v3.csv", replace
list, sepby(desain aturan_overlap horizon batasan) noobs
log close
