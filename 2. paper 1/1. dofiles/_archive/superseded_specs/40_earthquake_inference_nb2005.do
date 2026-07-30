********************************************************************************
* 40_earthquake_inference_nb2005.do
* Top-field inference determination (Roth, Sant'Anna, Bilinski & Poe 2023,
* J.Econometrics, Sec 5.1-5.2): treatment (earthquake exposure) is assigned at
* the EARTHQUAKE-EVENT level, not the village level, and with only ~26-29
* treated clusters there is no clear large-G asymptotic justification for
* ordinary cluster-robust SEs. Two design-based responses, both computed here
* on the SAME earthquake-cluster design already built for
* 13_stacked_event_nb2005.do (each usable event = one stack; stack_id IS the
* earthquake-event cluster, so this file reuses that stacked sample rather than
* re-deriving a village->earthquake map for control villages, which does not
* exist outside the stacked design):
*   (1) Wild-cluster restricted bootstrap (Cameron-Gelbach-Miller; Webb 6-point
*       weights, the recommended choice for few clusters) on the pooled stacked
*       DiD, cluster(stack_id) = cluster(earthquake event).
*   (2) Effective number of clusters (Carter, Schnepel & Steigerwald 2017,
*       "Asymptotic Behavior of a t-test Robust to Cluster Heterogeneity",
*       Review of Economics and Statistics). Implemented directly (no CSS ado is
*       installed in this environment) via their generalized-Herfindahl
*       construction applied to the FWL-partialled treatment variable: let D~_i
*       be the residual of D on the sv/sw fixed effects (the same partialling
*       reghdfe performs internally), and w_g = sum_{i in g} D~_i^2 the cluster
*       g contribution to the partialled treatment's sum of squares. Then
*         G* = (sum_g w_g)^2 / sum_g w_g^2
*       which is the standard "effective count" (inverse Herfindahl) applied to
*       cluster shares of estimation-relevant variation, and nests the simple
*       size-based approximation (sum N_g)^2/sum N_g^2 as the special case where
*       within-cluster D~ variance is homogeneous. Reported alongside the raw
*       cluster count (26 events) for transparency; this is a diagnostic on the
*       SAME stacked sample as (1), not a re-derivation from the CSS paper's own
*       replication code, so it is labelled as an implementation, not a citation
*       of a packaged command.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/event_assignment_nb2005.csv,
*         3. temp/event_summary_nb2005.csv (same stacked-sample construction as
*         13_stacked_event_nb2005.do, rebuilt here so this file is self-contained)
* Output: 2. log/40_earthquake_inference_nb2005.log
*         5. output/tables/tab_earthquake_inference_nb2005.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/40_earthquake_inference_nb2005.log", replace text

di as text "==== Earthquake-level (design-based) inference — $S_DATE $S_TIME ===="

capture which boottest
if _rc {
    di as error "boottest not installed"
    log close
    exit 199
}

* ---- rebuild the stacked event-by-event sample (identical to 13_stacked_event_nb2005.do) ----
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
rename first_event_id ev_id
keep id_parent_2003 ev_id onset_wave
tempfile assign
save `assign'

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
merge m:1 id_parent_2003 using `assign', keep(master match) nogenerate
gen own_onset = onset_wave
replace own_onset = 99 if missing(own_onset)
keep id_parent_2003 village_code wave_num conflict_any own_onset ev_id
tempfile base
save `base'

preserve
    keep if own_onset >= 3 & own_onset <= 8
    bysort ev_id id_parent_2003: keep if _n == 1
    contract ev_id own_onset, freq(n_treat)
    keep if n_treat >= 20
    sort own_onset n_treat
    tempfile events
    save `events'
    local NEV = _N
restore
di as text "  usable stacked events (>=20 in-sample first-treated) = `NEV'"

tempfile stackacc
local first = 1
levelsof ev_id if own_onset >= 3 & own_onset <= 8, local(evlist)
foreach e of local evlist {
    quietly {
        use `events', clear
        keep if ev_id == "`e'"
        if _N == 0 continue
        local oe = own_onset[1]
    }
    use `base', clear
    gen byte treated = (ev_id == "`e'") & !missing(ev_id)
    keep if treated == 1 | own_onset == 99 | own_onset > `oe'
    drop if treated == 0 & wave_num >= own_onset
    gen rel = wave_num - `oe'
    keep if inrange(rel, -2, 2)
    gen byte post = (wave_num >= `oe')
    gen byte D = treated * post
    gen stack = "`e'"
    keep id_parent_2003 village_code wave_num conflict_any treated post D rel stack
    if `first' == 1 {
        save `stackacc', replace
        local first = 0
    }
    else {
        append using `stackacc'
        save `stackacc', replace
    }
}

use `stackacc', clear
egen stack_id = group(stack)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
quietly levelsof stack_id, local(sids)
local NCLUST : word count `sids'
di as text "  stacked dataset obs=" _N "  distinct earthquake-event clusters (stack_id) = `NCLUST'"

********************************************************************************
* (1) POOLED stacked DiD, cluster at earthquake event, + wild-cluster bootstrap
********************************************************************************
di as text ""
di as text "════════ (1) Pooled stacked DiD, cluster(stack_id) = cluster(earthquake) ════════"
reghdfe conflict_any D, absorb(sv sw) vce(cluster stack_id)
local b_pooled  = _b[D]
local se_pooled = _se[D]
local n_pooled  = e(N)
local nclust_pooled = e(N_clust)
di as text "  RESULT pooled_eclust: D=" %8.4f `b_pooled' "  asymptotic-CRVE SE=" %7.4f `se_pooled' ///
    "  N=" `n_pooled' "  N_clust=" `nclust_pooled'

di as text ""
di as text "════════ (1b) Wild-cluster restricted bootstrap (Webb weights, earthquake cluster) ════════"
di as text "  boottest does not support reghdfe with 2+ absorbed FE sets, so we apply"
di as text "  Frisch-Waugh-Lovell explicitly: partial sv AND sw out of BOTH conflict_any"
di as text "  and D via reghdfe's own residualization, then run the algebraically"
di as text "  equivalent OLS regress on the residualized variables (point estimate and"
di as text "  CRVE SE below should reproduce the two-way-absorbed reghdfe result above),"
di as text "  and apply boottest to THAT regression."
reghdfe D, absorb(sv sw) residuals(Dtilde)
reghdfe conflict_any, absorb(sv sw) residuals(Ytilde)
di as text "  (partialling step done: Dtilde = D, Ytilde = conflict_any, both residualized on sv sw FE)"
regress Ytilde Dtilde, vce(cluster stack_id)
di as text "  FWL check: D=" %8.4f _b[Dtilde] "  SE=" %7.4f _se[Dtilde] ///
    "  (compare two-way-absorbed reghdfe above: D=" %8.4f `b_pooled' "  SE=" %7.4f `se_pooled' ")"

di as text "  Cameron-Gelbach-Miller (2008) wild-cluster bootstrap, restricted (null-imposed),"
di as text "  6-point Webb (2013) weights (recommended for few clusters, here `nclust_pooled')."
set seed 42
boottest Dtilde, reps(9999) weighttype(webb) seed(42) cluster(stack_id) nograph
di as text "  RESULT wildboot: boottest p-value = " %8.5f r(p)
matrix WB_CI = r(CI)
di as text "  RESULT wildboot: 95% wild-bootstrap CI = [" %8.5f WB_CI[1,1] ", " %8.5f WB_CI[1,2] "]"

********************************************************************************
* (2) Effective number of clusters (Carter-Schnepel-Steigerwald 2017 construction)
********************************************************************************
di as text ""
di as text "════════ (2) Effective number of clusters (CSS 2017 construction) ════════"
di as text "  (reusing Dtilde = D partialled on sv sw FE, computed above)"

preserve
    gen double Dtilde2 = Dtilde^2
    collapse (sum) w = Dtilde2, by(stack_id)
    quietly summ w
    local N_g = r(N)
    di as text "  clusters with nonzero partialled-D variation: `N_g'"
    egen double sumw  = total(w)
    egen double sumw2 = total(w^2)
    local sumw  = sumw[1]
    local sumw2 = sumw2[1]
    local Geff = (`sumw'^2) / `sumw2'
    di as text "  RESULT effective_clusters (leverage-weighted, CSS-style): G* = " %8.2f `Geff' ///
        "  (raw cluster count = `nclust_pooled')"
    di as text "  RESULT css_ratio: G*/G_raw = " %5.3f (`Geff'/`nclust_pooled')
    tempfile cssout
    save `cssout'
restore

* size-based comparator (naive Kish-style design effect on raw N_g, NOT weighted
* by D-variation -- reported only as a simple, easily-audited benchmark against
* the leverage-weighted G* above)
preserve
    gen byte one = 1
    collapse (sum) n_g = one, by(stack_id)
    egen double sumn  = total(n_g)
    egen double sumn2 = total(n_g^2)
    local Geff_size = (sumn[1]^2)/sumn2[1]
    di as text "  [comparator, size-only, not leverage-weighted] G*_size = " %8.2f `Geff_size'
restore

********************************************************************************
* (3) VERDICT SUMMARY: naive village-clustered vs. honest earthquake-clustered
********************************************************************************
di as text ""
di as text "════════ (3) Summary: naive village-clustered vs honest earthquake-level inference ════════"
reghdfe conflict_any D, absorb(sv sw) vce(cluster village_code)
di as text "  RESULT pooled_vclust (naive, WRONG assignment-level): D=" %8.4f _b[D] "  SE=" %7.4f _se[D] ///
    "  N_clust=" e(N_clust)
di as text "  RESULT pooled_eclust (honest, TRUE assignment-level, asymptotic CRVE): D=" %8.4f `b_pooled' ///
    "  SE=" %7.4f `se_pooled' "  N_clust=" `nclust_pooled'
di as text "  RESULT pooled_eclust_wildboot (honest, finite-G-corrected): p=" %8.5f r(p) ///
    "  (bootstrap accounts for only `nclust_pooled' raw / " %6.2f `Geff' " effective clusters)"

* ---- write audit-trail CSV ----
file open TB using "5. output/tables/tab_earthquake_inference_nb2005.csv", write replace
file write TB "statistic,value" _n
file write TB "n_clusters_raw,`nclust_pooled'" _n
file write TB "b_pooled_eclust," %9.6f (`b_pooled') _n
file write TB "se_pooled_eclust_crve," %9.6f (`se_pooled') _n
file write TB "n_pooled,`n_pooled'" _n
file write TB "wildboot_p," %9.6f (r(p)) _n
file write TB "wildboot_ci_lo," %9.6f (WB_CI[1,1]) _n
file write TB "wildboot_ci_hi," %9.6f (WB_CI[1,2]) _n
file write TB "effective_clusters_css," %9.4f (`Geff') _n
file write TB "effective_clusters_size_only," %9.4f (`Geff_size') _n
file close TB
di as text "  wrote 5. output/tables/tab_earthquake_inference_nb2005.csv"

di as text ""
di as text "40_earthquake_inference_nb2005.do DONE $S_DATE $S_TIME"
log close
