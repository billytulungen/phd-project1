* p50_oster.do  (v2_fable; deviation D88b, logged before this code; exploratory)
* Oster (2019) coefficient stability, psacalc 2.1, PODES B11 sample of p49 (15,304 units x 5 waves).
* Treatment: recentred index zt (per SD). Unit effects absorbed (areg); wave dummies in both short and long regressions
* (mcontrol). Long controls: (a) C00 x wave (good controls, PODES 2000); (b) D83 set C x wave (comparison).
* Rmax = min(1.3 * R~, 1) (Oster rule) and Rmax = 1. R2 is the areg R2 (includes unit effects).
* Input: 3. temp/p50_oster_input.dta (from p50_oster.py; deleted after the run by the caller). Output: 5. output/tables/p50_oster.csv
version 19
clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
capture log close
log using "2. log/p50_oster.log", replace text
use "3. temp/p50_oster_input.dta", clear
count
tab wave, gen(w_)
foreach v in k00 lpop00 urb00 k05 k08 log_pop urban {
    forvalues j = 2/5 {
        gen double c_`v'_`j' = `v' * w_`j'
    }
}
local wd w_2 w_3 w_4 w_5
local C00 c_k00_* c_lpop00_* c_urb00_*
local D83 c_k05_* c_k08_* c_log_pop_* c_urban_*
tempname H
postfile `H' str8 set str8 rmaxrule double(b_short r_short b_long r_long rmax delta_b0 beta_d1) using "3. temp/p50_hasil.dta", replace
foreach s in C00 D83 {
    quietly areg y zt `wd', absorb(uid) vce(cluster kab)
    local bs = _b[zt]
    local rs = e(r2)
    areg y zt `wd' ``s'', absorb(uid) vce(cluster kab)
    local bl = _b[zt]
    local rl = e(r2)
    foreach rule in oster one {
        if "`rule'" == "oster" local rm = min(1.3 * `rl', 1)
        else local rm = 1
        psacalc delta zt, mcontrol(`wd') rmax(`rm') beta(0)
        local d = r(delta)
        psacalc beta zt, mcontrol(`wd') rmax(`rm') delta(1)
        local bb = r(beta)
        post `H' ("`s'") ("`rule'") (`bs') (`rs') (`bl') (`rl') (`rm') (`d') (`bb')
    }
}
postclose `H'
use "3. temp/p50_hasil.dta", clear
list, noobs abbreviate(12)
export delimited using "5. output/tables/p50_oster.csv", replace
log close
