* 78_acled_unit_month_es.do  (2026-10-07)
* ACLED x ShakeMap, unit-month panel 2015m1-2025m10 (24_acled_unit_month_a3.py). Earthquake first, then conflict:
* treat = first MMI>=VI episode on/after 2015-01-01; post cells count only events dated after the quake day.
* Pembanding: unit yang tidak pernah VI+ 2015-2025 (unit terguncang 2013-14 dibuang di varian). FE unit + provinsi x
* bulan (utama) dan pulau x bulan; klaster kabupaten 2005. Event study dalam bin 6 bulan, acuan k = -6..-1.
* Luaran: any_viol (kerusuhan + pertempuran + kekerasan thd sipil), any_riot, any_mob, any_protest; hitungan dengan
* ppmlhdfe (unit yang selalu nol otomatis keluar).
* Output: 2. log/78_acled_unit_month_es.log, 5. output/tables/78_acled_unit_month_es.csv (estimates long)

clear all
set more off
set linesize 200
global ROOT "/Users/billytulungen/PhD Project/2. paper 1"
cap log close
log using "$ROOT/2. log/78_acled_unit_month_es.log", replace text

use "$ROOT/4. cleandata/acled_unit_month_a3.dta", clear
destring prov2 kab4, replace
gen prov_m = prov2 * 1000 + mnum
gen isl_m  = island * 1000 + mnum
gen kab_m  = kab4 * 1000 + mnum

* event-time bins (never-treated: all zero)
gen b_m24 = treated & k < -24
gen b_m19 = treated & inrange(k, -24, -19)
gen b_m13 = treated & inrange(k, -18, -13)
gen b_m7  = treated & inrange(k, -12, -7)
* acuan: k -6..-1
gen b_p0  = treated & inrange(k, 0, 5)
gen b_p6  = treated & inrange(k, 6, 11)
gen b_p12 = treated & inrange(k, 12, 17)
gen b_p18 = treated & inrange(k, 18, 23)
gen b_p24 = treated & inrange(k, 24, 35)
gen b_p36 = treated & k >= 36 & k < .
local bins b_m24 b_m19 b_m13 b_m7 b_p0 b_p6 b_p12 b_p18 b_p24 b_p36
label var b_p0 "k 0-5"
label var b_p6 "k 6-11"
label var b_p12 "k 12-17"
label var b_p18 "k 18-23"
label var b_p24 "k 24-35"
label var b_p36 "k 36+"

* ringkasan
tab treated if mnum == 1
tab mmi_bin if mnum == 1 & treated
sum any_all any_viol any_riot any_mob any_protest n_viol n_all
bys treated: sum any_viol any_riot any_mob any_protest
tab post if treated

tempname H
postfile `H' str12 outcome str10 spec str8 sample str6 term double b se N using "$ROOT/3. temp/78_est.dta", replace

foreach y in any_viol any_riot any_mob any_protest any_all {
    foreach fe in prov isl {
        foreach smp in all clean {
            local cond ""
            if "`smp'" == "clean" local cond "if shaken_2013_14 == 0"
            if "`fe'" == "prov" local absorb "unit_num prov_m"
            if "`fe'" == "isl"  local absorb "unit_num isl_m"
            di _n "=== `y' | FE `fe' | sample `smp' ==="
            * DiD sederhana
            qui reghdfe `y' post `cond', absorb(`absorb') vce(cluster kab4)
            post `H' ("`y'") ("`fe'") ("`smp'") ("post") (_b[post]) (_se[post]) (e(N))
            di "post: " %8.5f _b[post] " (" %8.5f _se[post] ")  N=" e(N)
            * event study
            reghdfe `y' `bins' `cond', absorb(`absorb') vce(cluster kab4)
            foreach v of local bins {
                post `H' ("`y'") ("`fe'") ("`smp'") ("`v'") (_b[`v']) (_se[`v']) (e(N))
            }
            test b_m24 b_m19 b_m13 b_m7
            di "pre-trend joint p = " %6.3f r(p)
        }
    }
}

* hitungan: Poisson (unit FE + provinsi x bulan)
foreach y in n_viol n_riot n_protest {
    di _n "=== ppmlhdfe `y' ==="
    cap noi ppmlhdfe `y' post, absorb(unit_num prov_m) vce(cluster kab4)
    if _rc == 0 post `H' ("`y'") ("ppml") ("all") ("post") (_b[post]) (_se[post]) (e(N))
    cap noi ppmlhdfe `y' `bins', absorb(unit_num prov_m) vce(cluster kab4)
    if _rc == 0 {
        foreach v of local bins {
            post `H' ("`y'") ("ppml") ("all") ("`v'") (_b[`v']) (_se[`v']) (e(N))
        }
    }
}

* dosis: VII+ vs VI, FE kabupaten x bulan (hanya kabupaten yang punya unit terguncang)
gen post7 = post * (mmi_first >= 7)
gen post6 = post * (mmi_first < 7)
bys kab4: egen kab_tr = max(treated)
di _n "=== dosis dalam kabupaten (any_viol, any_riot) ==="
foreach y in any_viol any_riot {
    reghdfe `y' post6 post7 if kab_tr == 1, absorb(unit_num kab_m) vce(cluster kab4)
    post `H' ("`y'") ("dose") ("kabtr") ("post6") (_b[post6]) (_se[post6]) (e(N))
    post `H' ("`y'") ("dose") ("kabtr") ("post7") (_b[post7]) (_se[post7]) (e(N))
    test post6 = post7
}

postclose `H'
use "$ROOT/3. temp/78_est.dta", clear
gen t = b / se
format b se %9.5f
list, sepby(outcome spec sample) noobs
export delimited using "$ROOT/5. output/tables/78_acled_unit_month_es.csv", replace
log close
