********************************************************************************
* 20_event_bootstrap_nb2005.do
* Referee (main51): the treated-village-weighted stacked ATT (-0.0192) must not
* be reported with an "independent-events" approximate SE (~0.003); the assignment
* unit is the earthquake, and event-level inference gives SE ~0.010. The two-way
* event x village VCV was non-positive-definite (19 event clusters), so we follow
* the referee's fallback: an EVENT-LEVEL block bootstrap that resamples whole
* earthquakes (with replacement, bsample over the 19 event rows) and recomputes the
* treated-village weights each draw. Delivers a proper small-G SE and p for -0.0192.
* Input:  3. temp/stacked_event_specific.dta (b_event, se_event, n_treat_event; 19 events)
* Output: 2. log/20_event_bootstrap_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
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

* ---- EVENT-LEVEL block bootstrap: resample the 19 events, recompute weighted mean ----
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
* `NE' is the count actually resampled. This line used to hardcode 26 while the
* bootstrap ran on 19, and that label is where main.tex's "26 events" came from
* (fixed 2026-08-12).
di as text "==== RESULT event-level block bootstrap (9,999 draws, resample `NE' events) ===="
di as text "  theta_hat (treated-village-weighted ATT) = " %8.5f `theta'
di as text "  bootstrap SE                             = " %8.5f `se_boot'
di as text "  95% percentile CI                        = [" %8.5f `lo' ", " %8.5f `hi' "]"
di as text "  two-sided bootstrap p-value              = " %6.4f `pval'
di as text "  (compare naive independent-events SE     = " %7.5f `se_indep' ")"

* ================================================================
* Contribution to tab_event_inference_nb2005.tex, Panel A row 3 (added
* 2026-07-28). Saved alongside the sibling contributions from
* 13/16/22/23_*.do; this file assembles all of them (it is the last
* do-file in the master's B2b block, step B2b.5) into the final table.
* ================================================================
preserve
    clear
    set obs 1
    gen byte roworder = 3
    gen str48 rowlabel = "Treated-village-weighted (event bootstrap)"
    gen double estimate = `theta'
    gen double se       = `se_boot'
    gen double cilo      = `lo'
    gen double cihi      = `hi'
    gen double p         = `pval'
    gen double events    = `NE'
    save "3. temp/tab_evinf_panelA_bootstrap.dta", replace
    di as text "  Saved: 3. temp/tab_evinf_panelA_bootstrap.dta (1 row)"
restore

* ---- Assemble tab_event_inference_nb2005.tex from all 5 contributor files ----
capture confirm file "3. temp/tab_evinf_panelA_stacked.dta"
local have_stacked = (_rc == 0)
capture confirm file "3. temp/tab_evinf_panelA_disjoint.dta"
local have_disjoint = (_rc == 0)
capture confirm file "3. temp/tab_evinf_panelB_local.dta"
local have_local = (_rc == 0)
capture confirm file "3. temp/tab_evinf_panelB_matched.dta"
local have_matched = (_rc == 0)

if !`have_stacked' | !`have_disjoint' | !`have_local' | !`have_matched' {
    di as error _newline "  tab_event_inference_nb2005.tex SKIPPED: a contributor file is missing."
    di as error "  Run (in any order, before this file) 13_stacked_event_nb2005.do," ///
        " 23_disjoint_controls_nb2005.do, 16_local_stacked_nb2005.do, and" ///
        " 22_local_matched_nb2005.do, then re-run this do-file."
}
else {
    preserve
        use "3. temp/tab_evinf_panelA_stacked.dta", clear
        append using "3. temp/tab_evinf_panelA_bootstrap.dta"
        append using "3. temp/tab_evinf_panelA_disjoint.dta"
        append using "3. temp/tab_evinf_panelB_local.dta"
        append using "3. temp/tab_evinf_panelB_matched.dta"
        sort roworder
        count
        if r(N) != 10 {
            di as error "  WARNING: expected 10 rows in the assembled event-inference table, got " r(N)
        }

        gen str14 estr  = "\(" + string(estimate, "%6.4f") + "\)"
        gen str10 sestr = cond(missing(se),   "---", string(se,   "%6.4f"))
        gen str28 cistr = cond(missing(cilo) | missing(cihi), "---", ///
            "\([" + string(cilo,"%6.3f") + ",\," + string(cihi,"%6.3f") + "]\)")
        gen str12 pstr  = cond(missing(p), "---", cond(p < 0.001, "\$<\$0.001", string(p, "%4.2f")))
        gen str6  evstr = string(events, "%3.0f")

        capture file close ftab2
        file open ftab2 using "5. output/tables/tab_event_inference_nb2005.tex", write text replace
        file write ftab2 "\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}" _n
        file write ftab2 "\begin{tabular}{lccccc}" _n
        file write ftab2 "\toprule" _n
        file write ftab2 " & Estimate & \multicolumn{2}{c}{Inference} & \(p\) & Events \\" _n
        file write ftab2 "\cmidrule(lr){3-4}" _n
        file write ftab2 " & & SE & 95\% CI & & \\" _n
        file write ftab2 "\midrule" _n
        file write ftab2 "\multicolumn{6}{l}{\emph{Panel A. Global staggered design (treated vs never/not-yet-treated controls)}} \\" _n
        file write ftab2 "\midrule" _n
        forvalues i = 1/5 {
            local rl  = rowlabel[`i']
            local es  = estr[`i']
            local ses = sestr[`i']
            local cis = cistr[`i']
            local ps  = pstr[`i']
            local evs = evstr[`i']
            file write ftab2 "`rl' & `es' & `ses' & `cis' & `ps' & `evs' \\" _n
        }
        file write ftab2 "\midrule" _n
        file write ftab2 "\multicolumn{6}{l}{\emph{Panel B. Same-earthquake local design (treated vs felt-controls, MMI \(\in[4,6)\))}} \\" _n
        file write ftab2 "\midrule" _n
        forvalues i = 6/10 {
            local rl  = rowlabel[`i']
            local es  = estr[`i']
            local ses = sestr[`i']
            local cis = cistr[`i']
            local ps  = pstr[`i']
            local evs = evstr[`i']
            file write ftab2 "`rl' & `es' & `ses' & `cis' & `ps' & `evs' \\" _n
        }
        file write ftab2 "\bottomrule" _n
        file write ftab2 "\multicolumn{6}{p{0.96\textwidth}}{\footnotesize \textit{Notes:} Each row is a" _n
        file write ftab2 " distinct way of aggregating and pricing uncertainty in the same effect." _n
        file write ftab2 " \emph{Event bootstrap} resamples whole earthquakes with replacement (9,999 draws," _n
        file write ftab2 " seed 42) and recomputes the unique-village cohort weights each draw. The" _n
        file write ftab2 " treated-village-weighted average weights each earthquake by its number of" _n
        file write ftab2 " unique first-treated villages; the equal-event mean weights every earthquake" _n
        file write ftab2 " alike; the pooled row up-weights the large, sharply-identified shocks. Panel A" _n
        file write ftab2 " compares treated villages to never- and not-yet-treated controls (the total" _n
        file write ftab2 " effect of exposure); Panel B compares them to villages that felt the \emph{same}" _n
        file write ftab2 " earthquake at sub-damaging intensity (the incremental effect of crossing the" _n
        file write ftab2 " damage threshold), and its \emph{Matched} rows additionally exact-match treated" _n
        file write ftab2 " to felt-control villages on pre-treatment conflict and coarsened geography." _n
        file write ftab2 " Outcome is the composite communal-conflict indicator throughout. Village- and" _n
        file write ftab2 " wave (or event-relative-wave) fixed effects and village-clustered standard" _n
        file write ftab2 " errors unless noted; \emph{same, earthquake clustered} rows use the identical point" _n
        file write ftab2 " estimate with the standard error re-clustered at the earthquake-event level." _n
        file write ftab2 " Source do-files: 13\_stacked\_event, 20\_event\_bootstrap, 23\_disjoint\_controls," _n
        file write ftab2 " 16\_local\_stacked, 22\_local\_matched (all \_nb2005.do).}\\" _n
        file write ftab2 "\end{tabular}" _n
        file close ftab2

        capture confirm file "5. output/tables/tab_event_inference_nb2005.tex"
        if _rc {
            di as error _newline "  GAGAL: tab_event_inference_nb2005.tex tidak terbentuk"
        }
        else {
            di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_event_inference_nb2005.tex"
        }
    restore
}

di as text "20_event_bootstrap_nb2005.do DONE $S_DATE $S_TIME"
log close
