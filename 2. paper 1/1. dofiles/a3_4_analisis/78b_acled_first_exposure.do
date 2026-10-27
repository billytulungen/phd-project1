* 78b_acled_first_exposure.do  (2026-10-07)
* Varian "first exposure" dari 78: perlakuan = desa yang PERTAMA KALI terguncang MMI>=VI pada 2015-2025 (tidak pernah
* VI+ 1990-2014); pembanding = desa yang tidak pernah VI+ 1990-2025. Semua desa dengan riwayat VI+ sebelum 2015 dibuang
* (baik yang terguncang lagi maupun tidak). Panel, urutan waktu, dan FE sama dengan 78.
* Output: 2. log/78b_acled_first_exposure.log, 5. output/tables/78b_acled_first_exposure.csv

clear all
set more off
set linesize 200
global ROOT "/Users/billytulungen/PhD Project/2. paper 1"
cap log close
log using "$ROOT/2. log/78b_acled_first_exposure.log", replace text

use "$ROOT/4. cleandata/acled_unit_month_a3.dta", clear
keep if pre2015_shaken == 0
destring prov2 kab4, replace
gen prov_m = prov2 * 1000 + mnum
gen isl_m  = island * 1000 + mnum
gen kab_m  = kab4 * 1000 + mnum

gen b_m24 = treated & k < -24
gen b_m19 = treated & inrange(k, -24, -19)
gen b_m13 = treated & inrange(k, -18, -13)
gen b_m7  = treated & inrange(k, -12, -7)
gen b_p0  = treated & inrange(k, 0, 5)
gen b_p6  = treated & inrange(k, 6, 11)
gen b_p12 = treated & inrange(k, 12, 17)
gen b_p18 = treated & inrange(k, 18, 23)
gen b_p24 = treated & inrange(k, 24, 35)
gen b_p36 = treated & k >= 36 & k < .
local bins b_m24 b_m19 b_m13 b_m7 b_p0 b_p6 b_p12 b_p18 b_p24 b_p36

di _n "=== sampel first exposure ==="
tab treated if mnum == 1
tab mmi_bin if mnum == 1 & treated
preserve
    keep if mnum == 1 & treated
    gen ym = substr(treat_date, 1, 7)
    tab ym
restore
bys treated: sum any_viol any_riot any_mob any_protest n_viol n_riot
* jumlah kejadian di unit terguncang, pra vs pasca
table post if treated, stat(sum n_viol n_riot n_mob n_protest)

tempname H
postfile `H' str12 outcome str10 spec str6 term double b se N using "$ROOT/3. temp/78b_est.dta", replace

foreach y in any_viol any_riot any_mob any_protest {
    foreach fe in prov isl {
        if "`fe'" == "prov" local absorb "unit_num prov_m"
        if "`fe'" == "isl"  local absorb "unit_num isl_m"
        di _n "=== `y' | FE `fe' | first exposure ==="
        qui reghdfe `y' post, absorb(`absorb') vce(cluster kab4)
        post `H' ("`y'") ("`fe'") ("post") (_b[post]) (_se[post]) (e(N))
        di "post: " %8.5f _b[post] " (" %8.5f _se[post] ")  N=" e(N)
        reghdfe `y' `bins', absorb(`absorb') vce(cluster kab4)
        foreach v of local bins {
            post `H' ("`y'") ("`fe'") ("`v'") (_b[`v']) (_se[`v']) (e(N))
        }
        test b_m24 b_m19 b_m13 b_m7
        di "pre-trend joint p = " %6.3f r(p)
    }
}

* tahunan (padanan 77): unit-tahun, event-time dalam tahun
preserve
    gen ty = real(substr(treat_date, 1, 4))
    collapse (max) any_viol any_riot any_mob any_protest (sum) n_viol n_riot n_protest ///
             (first) treated ty prov2 kab4 island unit_num, by(unit_id2005 year)
    gen ky = year - ty
    gen posty = treated & ky >= 0
    gen prov_y = prov2 * 10000 + year
    foreach y in any_viol any_riot any_mob any_protest {
        di _n "=== TAHUNAN `y' | FE prov x tahun | first exposure ==="
        reghdfe `y' posty, absorb(unit_num prov_y) vce(cluster kab4)
        post `H' ("`y'") ("year_prov") ("posty") (_b[posty]) (_se[posty]) (e(N))
        reghdfe `y' posty, absorb(unit_num year) vce(cluster kab4)
        post `H' ("`y'") ("year_fe") ("posty") (_b[posty]) (_se[posty]) (e(N))
    }
restore

foreach y in n_viol n_riot {
    di _n "=== ppmlhdfe `y' | first exposure ==="
    cap noi ppmlhdfe `y' post, absorb(unit_num prov_m) vce(cluster kab4)
    if _rc == 0 post `H' ("`y'") ("ppml") ("post") (_b[post]) (_se[post]) (e(N))
}

postclose `H'
use "$ROOT/3. temp/78b_est.dta", clear
gen t = b / se
format b se %9.5f
list, sepby(outcome spec) noobs
export delimited using "$ROOT/5. output/tables/78b_acled_first_exposure.csv", replace
log close
