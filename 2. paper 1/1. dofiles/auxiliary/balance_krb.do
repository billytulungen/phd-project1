********************************************************************************
* balance_krb.do
* Balance test: KRB Medium/High (in_sample==1) vs KRB Low/None (in_sample==0)
* Output: 5. output/tables/tab_balance_krb.tex
*         5. output/tables/tab_balance_krb_logit.tex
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
di _newline "A. Load panel — baseline wave (year_podes==2002)"
use "4. cleandata/podes_mmi_b2003.dta", clear
keep if year_podes == 2002
di "  Baseline obs: " _N

* Drop villages with missing in_sample (shouldn't happen but guard)
count if mi(in_sample)
drop if mi(in_sample)
di "  After drop mi(in_sample): " _N

* ── B. Verify groups ──────────────────────────────────────────────────────────
di _newline "B. Group sizes"
count if in_sample == 1
local n_krb = r(N)
count if in_sample == 0
local n_nonkrb = r(N)
di "  KRB medium/high (in_sample==1): `n_krb'"
di "  KRB low/none   (in_sample==0): `n_nonkrb'"

* ── C. Variable list ──────────────────────────────────────────────────────────
* Contemporaneous baseline characteristics (not lagged — 2003 wave values).
* NOTE: mblphn excluded — mobile phone data not collected in PODES 2003.
*       conflict_any excluded — identical to conflict_intergroup in this wave.
local balvars ///
    pop            ///  village population
    n_hh           ///  number of households
    any_hh_elec    ///  =1 if any HH has electricity
    rd_asph        ///  =1 if paved road to village
    internet       ///  =1 if internet access available
    police         ///  =1 if police post present
    n_puskesmas    ///  number of puskesmas (health facilities)
    n_schl_prm     ///  number of primary schools
    dist_district_cap  /// distance to district capital (km)
    conflict_intergroup  // primary outcome at baseline (=1 if intergroup conflict)

* ── D. Summary statistics by group ───────────────────────────────────────────
di _newline "D. Summary statistics by in_sample"
foreach v of local balvars {
    capture confirm variable `v'
    if _rc {
        di as error "  MISSING variable: `v'"
    }
    else {
        qui sum `v' if in_sample == 1
        local m1  = string(r(mean), "%9.3f")
        local sd1 = string(r(sd),   "%9.3f")
        qui sum `v' if in_sample == 0
        local m0  = string(r(mean), "%9.3f")
        local sd0 = string(r(sd),   "%9.3f")
        di "  `v': KRB=`m1' (`sd1') | Non-KRB=`m0' (`sd0')"
    }
}

* ── E. Balance table — manual ttest loop ──────────────────────────────────────
di _newline "E. T-tests — KRB vs Non-KRB"

* Filter to variables with non-missing obs in BOTH groups
local existing_vars ""
foreach v of local balvars {
    capture confirm variable `v'
    if _rc { continue }
    qui count if !mi(`v') & in_sample == 1
    local n1 = r(N)
    qui count if !mi(`v') & in_sample == 0
    local n0 = r(N)
    if `n1' > 0 & `n0' > 0 {
        local existing_vars "`existing_vars' `v'"
    }
    else {
        di "  Skipping `v' (no obs in one group)"
    }
}
di "  Variables in balance table: `existing_vars'"

* Collect results into matrix: rows=vars, cols=mean1 sd1 n1 mean0 sd0 n0 diff se p stddiff
local nvars : word count `existing_vars'
matrix B = J(`nvars', 10, .)     // 10 cols per variable

local i = 0
local rownames ""
foreach v of local existing_vars {
    local ++i
    qui sum `v' if in_sample == 1
    local m1 = r(mean)
    local sd1 = r(sd)
    local n1 = r(N)
    qui sum `v' if in_sample == 0
    local m0 = r(mean)
    local sd0 = r(sd)
    local n0 = r(N)

    * Welch t-test
    qui ttest `v', by(in_sample) unequal
    local diff = r(mu_1) - r(mu_2)   // KRB(=1) - NonKRB(=0)
    local se_d = r(se)
    local t    = r(t)
    local df_t = r(df_t)
    local pval = 2 * ttail(`df_t', abs(`t'))

    * Standardized difference (normalized by pooled SD)
    local pooled = sqrt((`sd1'^2 + `sd0'^2) / 2)
    local stddiff = cond(`pooled' > 0, (`m1' - `m0') / `pooled', 0)

    matrix B[`i', 1]  = `m1'
    matrix B[`i', 2]  = `sd1'
    matrix B[`i', 3]  = `n1'
    matrix B[`i', 4]  = `m0'
    matrix B[`i', 5]  = `sd0'
    matrix B[`i', 6]  = `n0'
    matrix B[`i', 7]  = `diff'
    matrix B[`i', 8]  = `se_d'
    matrix B[`i', 9]  = `pval'
    matrix B[`i', 10] = `stddiff'

    local rownames "`rownames' `v'"
}
matrix rownames B = `rownames'
matrix colnames B = mean_krb sd_krb n_krb mean_nonkrb sd_nonkrb n_nonkrb diff se p stddiff

* ── F. Print balance table ──────────────────────────────────────────────────
di _newline "F. Balance table results"
di "  Variable              | KRB Mean (SD)       | Non-KRB Mean (SD)   |  Diff   |  SE   |  p    | Std.Diff"
di "  " _dup(100) "-"

local i = 0
foreach v of local existing_vars {
    local ++i
    local m1   = B[`i', 1]
    local sd1  = B[`i', 2]
    local m0   = B[`i', 4]
    local sd0  = B[`i', 5]
    local diff = B[`i', 7]
    local se_d = B[`i', 8]
    local pval = B[`i', 9]
    local std  = B[`i', 10]
    di "  " %-22s "`v'" " | " %8.3f `m1' " (" %8.3f `sd1' ") | " ///
        %8.3f `m0' " (" %8.3f `sd0' ") | " ///
        %7.3f `diff' " | " %5.3f `se_d' " | " %5.3f `pval' " | " %7.3f `std'
}

* ── G. Export balance table as LaTeX ────────────────────────────────────────
di _newline "G. Export LaTeX balance table"

* Build LaTeX manually for clean format
local fn "5. output/tables/tab_balance_krb.tex"
file open fh using "`fn'", write replace

file write fh "\begin{table}[htbp]" _n
file write fh "  \centering" _n
file write fh "  \caption{Balance Test: KRB Medium/High vs KRB Low/None (Baseline 2003)}" _n
file write fh "  \label{tab:balance_krb}" _n
file write fh "  \begin{tabular}{lccccccc}" _n
file write fh "  \toprule" _n
file write fh "  & \multicolumn{2}{c}{KRB High} & \multicolumn{2}{c}{KRB Low} & & & \\" _n
file write fh "  \cmidrule(lr){2-3} \cmidrule(lr){4-5}" _n
file write fh "  Variable & Mean & SD & Mean & SD & Difference & \emph{p}-value & Std.~Diff. \\" _n
file write fh "  \midrule" _n

local i = 0
foreach v of local existing_vars {
    local ++i
    local m1   = string(B[`i',1], "%9.3f")
    local sd1  = string(B[`i',2], "%9.3f")
    local m0   = string(B[`i',4], "%9.3f")
    local sd0  = string(B[`i',5], "%9.3f")
    local diff = string(B[`i',7], "%9.3f")
    local pval = string(B[`i',9], "%9.3f")
    local std  = string(B[`i',10], "%9.3f")
    * Add star to diff if p < 0.1
    local star ""
    if B[`i',9] < 0.01       local star "***"
    else if B[`i',9] < 0.05  local star "**"
    else if B[`i',9] < 0.10  local star "*"
    file write fh "  `v' & `m1' & `sd1' & `m0' & `sd0' & `diff'`star' & `pval' & `std' \\" _n
}

* N row
file write fh "  \midrule" _n
file write fh "  \emph{N (villages)} & \multicolumn{2}{c}{`n_krb'} & \multicolumn{2}{c}{`n_nonkrb'} & & & \\" _n
file write fh "  \bottomrule" _n
file write fh "  \end{tabular}" _n
file write fh "  \begin{tablenotes}" _n
file write fh "    \small" _n
file write fh "    \item \textit{Notes:} Baseline wave: PODES 2003 (enumerated August 2002). KRB High: KRB Medium or High seismic hazard zone (PVMBG 2010). KRB Low: KRB Low or no seismic hazard zone. Difference = KRB High mean $-$ KRB Low mean. Standard errors from Welch two-sample \emph{t}-test. Standardized difference computed as (mean\textsubscript{KRB High} $-$ mean\textsubscript{KRB Low}) / pooled SD. * $p<0.10$, ** $p<0.05$, *** $p<0.01$." _n
file write fh "  \end{tablenotes}" _n
file write fh "\end{table}" _n

file close fh
di "  Saved: `fn'"

* ── H. Joint significance: logit of KRB status on all covariates ─────────────
di _newline "H. Joint significance — logit of in_sample on covariates"
di "  If p < 0.05 on F-test: groups differ jointly on observables"

logit in_sample `existing_vars'
local chi2 = e(chi2)
local df   = e(df_m)
local pval = chi2tail(`df', `chi2')
di "  Logit LR chi2(`df') = " %8.2f `chi2' ",  p = " %6.4f `pval'

* Export logit table
local fn2 "5. output/tables/tab_balance_krb_logit.tex"
esttab . using "`fn2'", replace ///
    b(3) se(3) star(* 0.1 ** 0.05 *** 0.01) ///
    booktabs label ///
    title("Logit: KRB Zone Status on Baseline Village Characteristics") ///
    stats(N ll chi2, fmt(%9.0fc %9.1f %9.2f) labels("Observations" "Log-Likelihood" "LR chi2")) ///
    addnotes( ///
        "Outcome: in\_sample==1 (KRB Medium/High zone)." ///
        "Baseline wave: PODES 2003 (enumerated August 2002)." ///
        "A joint p-value $>$ 0.1 supports balance across observable characteristics." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")

di "  Saved: `fn2'"

* ── I. Region-level check: is KRB concentrated in specific provinces? ─────────
di _newline "I. Province-level distribution of KRB"
gen str2 prov_str = string(prov_id, "%02.0f")
di "  Top provinces by KRB share:"
preserve
    collapse (mean) in_sample (count) n_obs=in_sample, by(prov_str)
    sort prov_str
    list prov_str in_sample n_obs if n_obs >= 100, noobs
restore
drop prov_str

di _newline _dup(70) "="
di "SELESAI  $S_DATE  $S_TIME"
di _dup(70) "="
log close
