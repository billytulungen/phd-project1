********************************************************************************
* 20_event_bootstrap_nb2005.do
* Referee (main51): the treated-village-weighted stacked ATT (-0.0192) must not
* be reported with an "independent-events" approximate SE (~0.003); the assignment
* unit is the earthquake, and event-level inference gives SE ~0.010. The two-way
* event x village VCV was non-positive-definite (26 event clusters), so we follow
* the referee's fallback: an EVENT-LEVEL block bootstrap that resamples whole
* earthquakes (with replacement, bsample over the 26 event rows) and recomputes the
* treated-village weights each draw. Delivers a proper small-G SE and p for -0.0192.
* Input:  3. temp/stacked_event_specific.dta (b_event, se_event, n_treat_event; 26 events)
* Output: 2. log/20_event_bootstrap_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/20_event_bootstrap_nb2005.log", replace text

di as text "==== Event-level block bootstrap of treated-village-weighted ATT — $S_DATE $S_TIME ===="

use "3. temp/stacked_event_specific.dta", clear
drop if missing(b_event) | missing(n_treat_event)
count
local NE = r(N)
di as text "  number of earthquake events (clusters) = `NE'"

* ---- point estimate: treated-village-weighted mean of per-event effects ----
quietly summ b_event [aw=n_treat_event]
local theta = r(mean)
di as text "  treated-village-weighted ATT (theta_hat) = " %8.5f `theta'

* ---- naive 'independent events' SE (the number the referee says is too small) ----
egen double _sumw    = total(n_treat_event)
gen  double _w2se2   = (n_treat_event^2)*(se_event^2)
egen double _sumw2se2 = total(_w2se2)
local se_indep = sqrt(_sumw2se2[1])/_sumw[1]
di as text "  naive independent-events SE = " %7.5f `se_indep' "  (too optimistic)"
drop _sumw _w2se2 _sumw2se2

* ---- EVENT-LEVEL block bootstrap: resample the 26 events, recompute weighted mean ----
set seed 42
tempfile draws
postfile bpf double theta_b using `draws', replace
local B = 9999
forvalues r = 1/`B' {
    preserve
        bsample
        quietly summ b_event [aw=n_treat_event]
        post bpf (r(mean))
    restore
}
postclose bpf

use `draws', clear
quietly summ theta_b
local se_boot = r(sd)
_pctile theta_b, p(2.5 97.5)
local lo = r(r1)
local hi = r(r2)
quietly count if theta_b >= 0
local p_ge0 = r(N)/`B'
quietly count if theta_b <= 0
local p_le0 = r(N)/`B'
local pval = 2*min(`p_ge0', `p_le0')
if `pval' > 1 local pval = 1

di as text ""
di as text "==== RESULT event-level block bootstrap (9,999 draws, resample 26 events) ===="
di as text "  theta_hat (treated-village-weighted ATT) = " %8.5f `theta'
di as text "  bootstrap SE                             = " %8.5f `se_boot'
di as text "  95% percentile CI                        = [" %8.5f `lo' ", " %8.5f `hi' "]"
di as text "  two-sided bootstrap p-value              = " %6.4f `pval'
di as text "  (compare naive independent-events SE     = " %7.5f `se_indep' ")"

di as text "20_event_bootstrap_nb2005.do DONE $S_DATE $S_TIME"
log close
