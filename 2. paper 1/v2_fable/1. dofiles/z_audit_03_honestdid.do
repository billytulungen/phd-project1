********************************************************************************
* z_audit_03_honestdid.do  (v2_fable, independent estimator audit, 13 Nov 2026)
* Re-run of HonestDiD on (b, V) rebuilt by z_audit_03_pratren.py (exact enumeration), next to the pipeline's
* (b, V); variants that test the inputs: raw (uncentred) b, reversed pre-period order, one lead only.
* Argument: crosswalk label (CAS26 or CW2).
* Output: 5. output/tables/z_audit_03_honestdid_`cw'.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
args cw
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/z_audit_03_honestdid_`cw'.log", replace text
which honestdid

import delimited using "5. output/tables/z_audit_03_bV_`cw'.csv", clear varnames(1)
assert _N == 4
list koef b b_terpusat b_pipeline b_terpusat_pipeline
mkmat b_terpusat, matrix(bx)
matrix bx = bx'
mkmat b, matrix(braw)
matrix braw = braw'
mkmat b_terpusat_pipeline, matrix(bp)
matrix bp = bp'
mkmat vx_lead_m4 vx_lead_m3 vx_lead_m2 vx_tau_lead7, matrix(Vx)
mkmat vp_lead_m4 vp_lead_m3 vp_lead_m2 vp_tau_lead7, matrix(Vp)
* reversed pre-period order (m2, m3, m4, tau): a wrong ordering must change the answer
matrix P = (0,0,1,0 \ 0,1,0,0 \ 1,0,0,0 \ 0,0,0,1)
matrix brev = bx * P'
matrix Vrev = P * Vx * P'
* one lead only: (m2, tau)
matrix b2 = (bx[1,3], bx[1,4])
matrix V2 = (Vx[3,3], Vx[3,4] \ Vx[4,3], Vx[4,4])

tempname ph
tempfile res
postfile `ph' str30 varian double mbar lb ub using `res', replace
local i = 0
foreach v in pipeline eksak mentah terbalik satu_lead {
    if "`v'" == "pipeline"  local opt "pre(1/3) post(4/4) b(bp) vcov(Vp)"
    if "`v'" == "eksak"     local opt "pre(1/3) post(4/4) b(bx) vcov(Vx)"
    if "`v'" == "mentah"    local opt "pre(1/3) post(4/4) b(braw) vcov(Vx)"
    if "`v'" == "terbalik"  local opt "pre(1/3) post(4/4) b(brev) vcov(Vrev)"
    if "`v'" == "satu_lead" local opt "pre(1/1) post(2/2) b(b2) vcov(V2)"
    honestdid, `opt' delta(rm) mvec(0 0.5 1 1.5 2) gridPoints(2000)
    mata: st_matrix("CI", `s(HonestEventStudy)'.CI)
    forvalues r = 1/`=rowsof(CI)' {
        post `ph' ("`v'") (CI[`r',1]) (100 * CI[`r',2]) (100 * CI[`r',3])
    }
}
postclose `ph'
use `res', clear
export delimited using "5. output/tables/z_audit_03_honestdid_`cw'.csv", replace
list, sepby(varian)
log close
