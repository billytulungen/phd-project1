********************************************************************************
* balance_krb.do
* Balance test: KRB Medium/High (in_sample==1) vs KRB Low/None (in_sample==0)
* Output: 5. output/tables/tab_balance_krb.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/balance_krb.log", replace text

di _dup(70) "="
di "BALANCE TEST: KRB MEDIUM/HIGH vs KRB LOW/NONE  $S_DATE  $S_TIME"
di _dup(70) "="

* ── A. Load panel, keep baseline wave ─────────────────────────────────────────
di ""
di "A. Load panel — baseline wave (year_podes==2002)"
use "4. cleandata/podes_mmi_b2003.dta", clear
keep if year_podes == 2002
di "  Baseline obs: " _N
drop if mi(in_sample)
di "  After drop mi(in_sample): " _N

count if in_sample == 1
local n_krb = r(N)
count if in_sample == 0
local n_nonkrb = r(N)
di "  KRB medium/high (in_sample==1): `n_krb'"
di "  KRB low/none   (in_sample==0): `n_nonkrb'"

* ── B. Summary statistics ──────────────────────────────────────────────────────
di ""
di "B. Summary statistics by group"

* Variables for balance table (mblphn excluded — not in PODES 2003)
local balvars pop n_hh any_hh_elec rd_asph internet police ///
    n_puskesmas n_schl_prm dist_district_cap conflict_intergroup

* Variable labels for LaTeX
local lbl_pop              "Population"
local lbl_n_hh             "Number of households"
local lbl_any_hh_elec      "Electrification rate (\%)"
local lbl_rd_asph          "Paved road access (=1)"
local lbl_internet         "Internet access (=1)"
local lbl_police           "Police post (=1)"
local lbl_n_puskesmas      "No. of puskesmas"
local lbl_n_schl_prm       "No. of primary schools"
local lbl_dist_district_cap "Distance to district capital (km)"
local lbl_conflict_intergroup "Intergroup conflict (=1)"

di "  Variable | KRB Mean (SD) | Non-KRB Mean (SD)"
foreach v of local balvars {
    capture confirm variable `v'
    if _rc di "  `v': NOT FOUND — skipping"
    if _rc continue
    qui sum `v' if in_sample == 1
    local m1 = r(mean)
    local s1 = r(sd)
    qui sum `v' if in_sample == 0
    local m0 = r(mean)
    local s0 = r(sd)
    di "  `v': KRB=" %7.3f `m1' " (" %7.3f `s1' ") | Non-KRB=" %7.3f `m0' " (" %7.3f `s0' ")"
}

* ── C. T-tests and standardized differences ────────────────────────────────────
di ""
di "C. T-tests (Welch, unequal variances)"

* Build balanced variable list (skip missing)
local testvars ""
foreach v of local balvars {
    capture confirm variable `v'
    if _rc continue
    qui count if !mi(`v') & in_sample == 1
    local chk1 = r(N)
    qui count if !mi(`v') & in_sample == 0
    local chk0 = r(N)
    if `chk1' > 0 & `chk0' > 0 local testvars "`testvars' `v'"
}
di "  Testing: `testvars'"

* Collect into matrix
local nvars : word count `testvars'
matrix R = J(`nvars', 7, .)
local rnames ""
local j = 0

foreach v of local testvars {
    local ++j
    qui sum `v' if in_sample == 1
    local m1 = r(mean)
    local s1 = r(sd)
    qui sum `v' if in_sample == 0
    local m0 = r(mean)
    local s0 = r(sd)
    qui ttest `v', by(in_sample) unequal
    local tdiff = r(mu_1) - r(mu_2)
    local tse   = r(se)
    local tt    = r(t)
    local tdf   = r(df_t)
    local tp    = 2 * ttail(`tdf', abs(`tt'))
    local ps    = sqrt((`s1'^2 + `s0'^2) / 2)
    local sd_   = cond(`ps' > 0, (`m1' - `m0') / `ps', 0)

    matrix R[`j', 1] = `m1'
    matrix R[`j', 2] = `m0'
    matrix R[`j', 3] = `tdiff'
    matrix R[`j', 4] = `tse'
    matrix R[`j', 5] = `tp'
    matrix R[`j', 6] = `sd_'
    matrix R[`j', 7] = `s1'
    local rnames "`rnames' `v'"
}
matrix rownames R = `rnames'
matrix colnames R = m_krb m_nonkrb diff se p stddiff sd_krb
matrix list R, format(%9.3f)

* ── D. Print results ───────────────────────────────────────────────────────────
di ""
di "D. Balance table (printed)"
di "  Variable              | KRB Mean  | NonKRB    |  Diff     | SE      | p     | StdDiff"
di "  " _dup(90) "-"

local j = 0
foreach v of local testvars {
    local ++j
    di "  " %-22s "`v'" " |" %9.3f R[`j',1] " |" %9.3f R[`j',2] ///
        " |" %9.3f R[`j',3] " |" %7.3f R[`j',4] ///
        " |" %6.3f R[`j',5] " |" %8.3f R[`j',6]
}

* ── E. Export LaTeX table ──────────────────────────────────────────────────────
di ""
di "E. Exporting LaTeX balance table"

local fn "5. output/tables/tab_balance_krb.tex"
file open fh using "`fn'", write replace

file write fh "\begin{table}[htbp]" _n
file write fh "\centering" _n
file write fh "\caption{Balance Test: KRB Medium/High vs.\ KRB Low/None (Baseline 2003)}" _n
file write fh "\label{tab:balance_krb}" _n
file write fh "\small" _n
file write fh "\begin{tabular}{lcccccc}" _n
file write fh "\toprule" _n
file write fh "& \multicolumn{1}{c}{KRB High} & \multicolumn{1}{c}{KRB Low} & \multicolumn{1}{c}{Diff.} & \multicolumn{1}{c}{SE} & \multicolumn{1}{c}{\emph{p}} & \multicolumn{1}{c}{Std.~Diff.} \\" _n
file write fh "\midrule" _n

local j = 0
foreach v of local testvars {
    local ++j
    local m1_   = string(R[`j',1], "%9.3f")
    local m0_   = string(R[`j',2], "%9.3f")
    local diff_ = string(R[`j',3], "%9.3f")
    local se_   = string(R[`j',4], "%9.3f")
    local p_    = string(R[`j',5], "%9.3f")
    local sd_   = string(R[`j',6], "%9.3f")
    local pval  = R[`j',5]
    local star ""
    if `pval' < 0.01 local star "***"
    if `pval' >= 0.01 & `pval' < 0.05 local star "**"
    if `pval' >= 0.05 & `pval' < 0.10 local star "*"
    local lbl "``lbl_`v'''"
    if "`lbl'" == "" local lbl "`v'"
    file write fh "`lbl' & `m1_' & `m0_' & `diff_'`star' & `se_' & `p_' & `sd_' \\" _n
}

file write fh "\midrule" _n
file write fh "\emph{N} & `n_krb' & `n_nonkrb' & & & & \\" _n
file write fh "\bottomrule" _n
file write fh "\end{tabular}" _n
file write fh "\begin{tablenotes}" _n
file write fh "  \small" _n
file write fh "  \item \textit{Notes:} Baseline wave: PODES 2003 (enumerated August 2002). KRB High = KRB Medium or High seismic hazard zone (PVMBG 2010); KRB Low = KRB Low or unclassified. Difference = KRB High mean $-$ KRB Low mean. Standard errors from Welch two-sample $t$-test (unequal variances). Standardized difference $= (\bar{x}_{H} - \bar{x}_{L}) / \sqrt{(s_H^2 + s_L^2)/2}$. $^*p<0.10$, $^{**}p<0.05$, $^{***}p<0.01$." _n
file write fh "\end{tablenotes}" _n
file write fh "\end{table}" _n
file close fh
di "  Saved: `fn'"

* ── F. Joint significance — logit ─────────────────────────────────────────────
di ""
di "F. Joint significance: logit of in_sample on baseline characteristics"
logit in_sample `testvars'
local lrchi2 = e(chi2)
local dfm    = e(df_m)
local pjoint = chi2tail(`dfm', `lrchi2')
di ""
di "  LR chi2(`dfm') = " %8.2f `lrchi2' ",  p = " %6.4f `pjoint'
di "  (H0: all covariates jointly insignificant in predicting KRB zone)"

* Store logit results
estimates store logit_balance

local fn2 "5. output/tables/tab_balance_krb_logit.tex"
esttab logit_balance using "`fn2'", replace ///
    b(3) se(3) star(* 0.1 ** 0.05 *** 0.01) ///
    booktabs label ///
    title("Logit: KRB Zone Status on Baseline Village Characteristics") ///
    stats(N chi2 p, fmt(%9.0fc %9.2f %9.4f) ///
          labels("Observations" "LR chi2" "p-value (joint)")) ///
    addnotes( ///
        "Outcome: \texttt{in\_sample}==1 (KRB Medium/High seismic hazard zone)." ///
        "Baseline wave: PODES 2003 (enumerated August 2002)." ///
        "A joint p-value $> 0.10$ is consistent with balance on observables." ///
        "$^*p<0.10$, $^{**}p<0.05$, $^{***}p<0.01$.")
di "  Saved: `fn2'"

di ""
di _dup(70) "="
di "SELESAI  $S_DATE  $S_TIME"
di _dup(70) "="
log close
