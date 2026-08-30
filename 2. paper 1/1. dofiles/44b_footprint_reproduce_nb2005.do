version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/44b_footprint_reproduce.log", replace text
di "44b START $S_DATE $S_TIME"

use "3. temp/stacked_event_specific_lowthr.dta", clear
rename evid event_id
merge 1:1 event_id using "3. temp/event_footprint_nb2005.dta", keep(master match) nogenerate
gen double prec = 1/(se_event^2)
gen double lfoot = ln(footprint)
gen tstat = b_event/se_event
gen double lntre = ln(n_treat_event)

di _n "==== A. korelasi dua ukuran ukuran-gempa ===="
correlate footprint n_treat_event
correlate lfoot lntre

di _n "==== B. reproduksi kontras paper: n_treat>=150 ===="
gen byte major = n_treat_event >= 150
tab major
foreach g in 1 0 {
    quietly summarize b_event if major==`g'
    local n`g' = r(N)
    local m`g' = r(mean)
    local s`g' = r(sd)/sqrt(r(N))
    di as text "  major==`g': n=" r(N) "  mean b=" %8.4f r(mean) "  SE(mean)=" %7.4f `s`g''
}
di as text "  paper melaporkan: enam gempa besar mean -0.038, tiga belas kecil -0.004"

di _n "==== C. batasi ke 19 gempa paper (n_treat>=20) ===="
preserve
    keep if n_treat_event >= 20
    di as text "  event = " _N
    gen byte major19 = n_treat_event >= 150
    tab major19
    foreach g in 1 0 {
        quietly summarize b_event if major19==`g'
        di as text "  major19==`g': n=" r(N) "  mean b=" %8.4f r(mean) "  SD=" %8.4f r(sd)
    }
    quietly count if major19 & tstat < -1.64
    di as text "  besar & t<-1.64: " r(N)
    quietly summarize b_event if major19
    di as text "  paling kuat di antara yang besar: " %8.4f r(min)
    di as text ""
    di as text "  gradien jejak pada 19 gempa saja:"
    quietly regress b_event lfoot [aw=prec], robust
    di as text "    slope = " %8.4f _b[lfoot] " (" %6.4f _se[lfoot] ")" ///
        "  p = " %6.4f (2*ttail(e(df_r), abs(_b[lfoot]/_se[lfoot])))
    quietly regress b_event lfoot, robust
    di as text "    tanpa bobot: " %8.4f _b[lfoot] " (" %6.4f _se[lfoot] ")" ///
        "  p = " %6.4f (2*ttail(e(df_r), abs(_b[lfoot]/_se[lfoot])))
restore

di _n "==== D. sebaran: 10 gempa berjejak terluas ===="
gsort -footprint
list event_id footprint n_treat_event b_event se_event tstat in 1/10, noobs
di _n "==== E. 10 gempa berjejak tersempit ===="
gsort footprint
list event_id footprint n_treat_event b_event se_event tstat in 1/10, noobs

di _n "44b DONE $S_DATE $S_TIME"
log close
