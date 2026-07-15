********************************************************************************
* 27_equal_event_nb2005.do
* Referee (main73, #1): report the EQUAL-EVENT mean as a secondary estimand
* alongside the treated-village-weighted ATT, for the earthquake-level panel of
* Table 3. Same 26-event input as 20_event_bootstrap_nb2005.do.
* Output: 2. log/27_equal_event_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/27_equal_event_nb2005.log", replace text

use "3. temp/stacked_event_specific.dta", clear
drop if missing(b_event)
count
local NE = r(N)
di as text "  number of earthquake events = `NE'"

* Equal-event (unweighted) mean of per-event effects + share negative
quietly summ b_event
di as text "  EQUAL-EVENT mean  = " %8.5f r(mean) "   SD = " %8.5f r(sd)
quietly count if b_event < 0
di as text "  events with negative effect = " r(N) " of `NE'"

* Event-level inference on the equal-weighted mean: one-sample t-test (26 events)
ttest b_event == 0
di as text "  equal-event mean t-test: mean=" %8.5f r(mu_1) "  p=" %6.4f r(p)

* Event-level block bootstrap of the equal-weighted mean (comparability with #20)
set seed 42
tempname bpf
tempfile draws
postfile `bpf' double theta_b using `draws', replace
forvalues r = 1/9999 {
    preserve
        bsample
        quietly summ b_event
        post `bpf' (r(mean))
    restore
}
postclose `bpf'
use `draws', clear
quietly summ theta_b
local se_boot = r(sd)
_pctile theta_b, p(2.5 97.5)
local lo = r(r1)
local hi = r(r2)
quietly count if theta_b >= 0
local p_ge0 = r(N)/9999
quietly count if theta_b <= 0
local p_le0 = r(N)/9999
local pval = 2*min(`p_ge0', `p_le0')
if `pval' > 1 local pval = 1
di as text "  EQUAL-EVENT bootstrap SE = " %8.5f `se_boot' "   95% CI [" %8.5f `lo' ", " %8.5f `hi' "]   p=" %6.4f `pval'

di as text "27_equal_event_nb2005.do DONE $S_DATE $S_TIME"
log close
