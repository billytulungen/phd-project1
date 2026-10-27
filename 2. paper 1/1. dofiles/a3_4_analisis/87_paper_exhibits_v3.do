********************************************************************************
* 87_paper_exhibits_v3.do
* Paper exhibits for the PAP v3 results (presentation only; no specification beyond those frozen in PAP v3):
*   tab_design_v3.tex     episode map with the per-stack k = 0 estimate of the primary regression (same as 82_)
*   tab_desc_v3.tex       k = -1 means, treated vs comparison units (primary sample)
*   tab_h1_v3.tex         H1 headline estimates (from h1_main_v3.csv) and robustness (h1_robust_v3.csv)
*   tab_h2_v3.tex         positive controls (h2_main_v3.csv)
*   tab_h34_v3.tex        first stage and response (h3h4_quake_v3.csv) with k = -1 treated means
*   fig_forest_v3.pdf     per-stack k = 0 estimates with district-clustered 95% CI
*   fig_placebo_v3.pdf    placebo-footprint distribution of the n-weighted k = 0 statistic and the estimate
*   fig_es_v3.pdf         n-weighted event-time coefficients, shaken and felt units
* Refuses to run before PAP v3 is frozen (it re-estimates the primary regression on real data).
* Output: 5. output/tables/tab_*_v3.tex, h1_stack_detail_v3.csv, desc_v3.csv; 5. output/figures/fig_*_v3.pdf
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/87_paper_exhibits_v3.log", replace text
set varabbrev off
adopath ++ "1. dofiles/ado"

capture confirm file "quality_reports/PAP_v3_FROZEN_stata.txt"
if _rc {
    di as error "PAP v3 not frozen: exhibits are built only from the frozen-run results."
    exit 601
}

* ── per-stack k = 0 and stack-level pre-trend tests (primary regression of 82_) ─
use "4. cleandata/stack_v3_a3.dta", clear
egen sidx = group(stack)
egen us = group(stack unit)
egen spw = group(stack pool_g year_podes)
summarize sidx, meanonly
local S = r(max)
forvalues j = 1/`S' {
    quietly summarize h_le12 if sidx == `j', meanonly
    global hle12_`j' = r(mean)
}
gen byte s_A = cls != 1
h1est conflict_gate, grp(treated) fe(spw) touse(s_A) pfx(qA)
local J "`r(J)'"
foreach j of local J {
    local n`j' = r(n`j')
}
local b0w = r(b0w_b)
tempname P
postfile `P' int sidx double(b0 se0 pre_p bm3 sem3 bm2 sem2 b1 se1 b2 se2) long(n) using "`c(tmpdir)'/stk.dta", replace
foreach j of local J {
    foreach kn in m3 m2 1 2 {
        local b`kn' = .
        local s`kn' = .
        capture local b`kn' = _b[qA`j'_`kn']
        capture local s`kn' = _se[qA`j'_`kn']
    }
    local pre ""
    foreach kn in m3 m2 {
        capture confirm variable qA`j'_`kn'
        if !_rc local pre "`pre' qA`j'_`kn'"
    }
    local pp = .
    if "`pre'" != "" {
        quietly test `pre'
        local pp = r(p)
    }
    post `P' (`j') (_b[qA`j'_0]) (_se[qA`j'_0]) (`pp') (`bm3') (`sm3') (`bm2') (`sm2') (`b1') (`s1') (`b2') (`s2') (`n`j'')
}
postclose `P'
* comparison units inside districts that hold shaken units, at k = -1 (within-district specification), and the
* number of such districts; k = -1 treated means (pre-shock rate) for all stacks and without the 2018-19 stacks
preserve
keep if k == -1
gen byte cin = cls == 0 & kab_touched == 1
egen tagk = tag(sidx kab4) if cin
gen double gate_t = conflict_gate if cls >= 2
collapse (sum) n_ctrl_touched = cin n_kab_ctrl_touched = tagk (mean) pre_mean_t = gate_t, by(sidx)
tempfile wd
save `wd'
restore
quietly summarize conflict_gate if cls >= 2 & k == -1
local base_all = r(mean)
quietly summarize conflict_gate if cls >= 2 & k == -1 & !inlist(stack, 201807281, 201809281, 201909251)
local base_no19 = r(mean)
di as result "pre-shock rate (treated, k = -1): all stacks " %6.4f `base_all' "; without 2018-19 stacks " %6.4f `base_no19'
file open bf using "5. output/tables/h1_baselines_v3.csv", write replace text
file write bf "sample,pre_shock_rate_treated" _n "all_stacks," %8.6f (`base_all') _n "without_2018_19," %8.6f (`base_no19') _n
file close bf
keep sidx stack
duplicates drop
merge 1:1 sidx using "`c(tmpdir)'/stk.dta", nogen
merge 1:1 sidx using `wd', nogen
tostring stack, gen(stack_s) format(%12.0f)
tempfile stk
save `stk'
import delimited using "4. cleandata/episode_map_v3_a3.csv", clear
tostring stack, gen(stack_s) format(%12.0f)
merge 1:1 stack_s using `stk', assert(match) nogen
sort start
gen w = n / r(N)
quietly summarize n
replace w = n / r(sum)
export delimited stack label start n_treated n_vii n_felt n_control months_to_post n_pre_waves fe_level im_group b0 se0 pre_p w ///
    bm3 sem3 bm2 sem2 b1 se1 b2 se2 n_ctrl_touched n_kab_ctrl_touched pre_mean_t ///
    using "5. output/tables/h1_stack_detail_v3.csv", replace

* Table: design map
file open tf using "5. output/tables/tab_design_v3.tex", write replace text
file write tf "\begin{tabular}{lrrrrrcrrr}" _n "\toprule" _n
file write tf "Earthquake episode & Shaken & VII+ & Felt & Comparison & Months to & Pre & Weight & \(k=0\) & (SE) \\" _n
file write tf " & (VI+) & & (IV--V) & (\(<\)IV) & window & waves & & & \\" _n "\midrule" _n
forvalues i = 1/`=_N' {
    file write tf (label[`i']) " & " %6.0fc (n_treated[`i']) " & " %5.0fc (n_vii[`i']) " & " %6.0fc (n_felt[`i']) ///
        " & " %6.0fc (n_control[`i']) " & " %4.1f (months_to_post[`i']) " & " %1.0f (n_pre_waves[`i']) " & " ///
        %4.2f (w[`i']) " & " %7.3f (b0[`i']) " & (" %5.3f (se0[`i']) ") \\" _n
}
quietly summarize n_treated
local tt = r(sum)
file write tf "\midrule" _n "All 11 episodes & " %6.0fc (`tt') " & & & & & & 1.00 & " %7.3f (`b0w') " & \\" _n
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf

* Figure: forest plot
gen ord = _n
gen lo = b0 - 1.96 * se0
gen hi = b0 + 1.96 * se0
labmask ord, values(label)
twoway (rcap lo hi ord, horizontal lcolor(gs8)) (scatter ord b0 [aw = w], msymbol(O) mcolor(black)), ///
    xline(0, lpattern(dash) lcolor(gs10)) xline(`b0w', lcolor(black) lpattern(solid)) ylabel(1(1)`=_N', valuelabel angle(0) labsize(small)) ///
    yscale(reverse) ytitle("") xtitle("Effect on probability of a reported mass brawl, first post-shock window") legend(off) ///
    note("Markers sized by stack weight (shaken units); bars: 95% CI, district clusters. Solid line: n-weighted estimate; dashed line: zero.", size(vsmall))
graph export "5. output/figures/fig_forest_v3.pdf", replace

* ── placebo distribution ─────────────────────────────────────────────────────
import delimited using "4. cleandata/placebo_null_agg_v3_a3.csv", clear
twoway (histogram b0_w, width(0.0015) color(gs12) lcolor(gs8)), xline(`b0w', lcolor(black) lwidth(medthick) lpattern(solid)) ///
    xline(0, lpattern(dash) lcolor(gs8)) xtitle("n-weighted k = 0 statistic, 1,000 placebo footprints") ytitle("Density") ///
    note("Vertical solid line: estimate from the real footprints.", size(vsmall))
graph export "5. output/figures/fig_placebo_v3.pdf", replace

* ── descriptives at k = -1 (primary sample plus felt units) ──────────────────
use "4. cleandata/stack_v3_a3.dta", clear
keep if k == -1
gen grp = cond(cls >= 2, 1, cond(cls == 1, 2, 3))
local vars "conflict_gate conflict_warga conflict_desa crime_theft crime_assault dis_quake_rep mit_equip police agri05 ln_pop05 coastal forest_in"
tempname D
postfile `D' str24 var double(m1 m2 m3) long(n1 n2 n3) using "`c(tmpdir)'/desc.dta", replace
foreach v of local vars {
    forvalues g = 1/3 {
        quietly summarize `v' if grp == `g'
        local m`g' = r(mean)
        local c`g' = r(N)
    }
    post `D' ("`v'") (`m1') (`m2') (`m3') (`c1') (`c2') (`c3')
}
postclose `D'
use "`c(tmpdir)'/desc.dta", clear
export delimited using "5. output/tables/desc_v3.csv", replace
local lab_conflict_gate "Mass brawl, past 12 months"
local lab_conflict_warga "\quad between residents"
local lab_conflict_desa "\quad between villages (2008+)"
local lab_crime_theft "Theft reported"
local lab_crime_assault "Assault reported"
local lab_dis_quake_rep "Earthquake loss or damage, past 3 years"
local lab_mit_equip "Disaster safety equipment (2008+)"
local lab_police "Police post in village"
local lab_agri05 "Main income agriculture (2005)"
local lab_ln_pop05 "Log population (2005)"
local lab_coastal "Coastal village"
local lab_forest_in "Inside forest area"
file open tf using "5. output/tables/tab_desc_v3.tex", write replace text
file write tf "\begin{tabular}{lccc}" _n "\toprule" _n
file write tf " & Shaken (MMI VI+) & Felt (IV--V) & Comparison (\(<\)IV) \\" _n "\midrule" _n
forvalues i = 1/`=_N' {
    local v = var[`i']
    file write tf "`lab_`v''" " & " %6.3f (m1[`i']) " & " %6.3f (m2[`i']) " & " %6.3f (m3[`i']) " \\" _n
}
file write tf "\midrule" _n "Unit-stacks & " %6.0fc (n1[1]) " & " %6.0fc (n2[1]) " & " %6.0fc (n3[1]) " \\" _n
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf

* ── H1 table: headline estimates and robustness ──────────────────────────────
import delimited using "5. output/tables/h1_main_v3.csv", clear stringcols(_all)
destring b se lo hi p_cl nstacks, replace force
keep if outcome == "gate"
tempfile h1
save `h1'
import delimited using "5. output/tables/h1_robust_v3.csv", clear stringcols(1)
tempfile rb
save `rb'
use `h1', clear
file open tf using "5. output/tables/tab_h1_v3.tex", write replace text
file write tf "\begin{tabular}{lccccc}" _n "\toprule" _n
file write tf " & Estimate & SE & 95\% CI & \(p\) & Episodes \\" _n "\midrule" _n
file write tf "\multicolumn{6}{l}{\emph{A. Pre-specified estimates}} \\" _n
foreach row in "A primary|b0w|Shaken, \(k=0\), n-weighted; district clusters" ///
               "A primary RI|b0w|\quad placebo-footprint inference" ///
               "A no 2018-19 RI|b0w|\quad without 2018--19 episodes; placebo-footprint inference" ///
               "A primary|b0eq|Shaken, \(k=0\), equal-weighted; district clusters" ///
               "A primary RI|b0le12|Window opens \(\le\)12 months after shock; placebo footprints" ///
               "A primary RI|b0gt12|Window opens \(>\)12 months after shock; placebo footprints" ///
               "A primary|b1w|Shaken, \(k=1\)" "A primary|bm2w|Shaken, \(k=-2\) (pre-period)" ///
               "C within district|b0w|Within districts holding shaken units, \(k=0\) (identified stacks only)" ///
               "B felt|b0w|Felt (MMI IV--V), \(k=0\)" "F class VI|b0w|MMI VI only, \(k=0\)" "F class VII|b0w|MMI VII+ only, \(k=0\)" {
    tokenize "`row'", parse("|")
    quietly count if spec == "`1'" & stat == "`3'"
    if r(N) == 0 continue
    quietly summarize b if spec == "`1'" & stat == "`3'", meanonly
    local b_ = r(mean)
    quietly summarize lo if spec == "`1'" & stat == "`3'", meanonly
    local l_ = r(mean)
    quietly summarize hi if spec == "`1'" & stat == "`3'", meanonly
    local h_ = r(mean)
    quietly summarize p_cl if spec == "`1'" & stat == "`3'", meanonly
    local p_ = r(mean)
    quietly summarize se if spec == "`1'" & stat == "`3'", meanonly
    local se_ = cond(missing(r(mean)), "", string(r(mean), "%6.4f"))
    local sp2 = cond("`1'" == "A primary RI", "A primary", "`1'")
    quietly summarize nstacks if spec == "`sp2'" & stat == "`3'", meanonly
    local n_ = cond(missing(r(mean)), "", string(r(mean), "%2.0f"))
    if "`1'" == "A no 2018-19 RI" local n_ "8"
    file write tf "`5' & " %7.4f (`b_') " & `se_' & [" %7.4f (`l_') ", " %7.4f (`h_') "] & " %5.3f (`p_') " & `n_' \\" _n
}
file write tf "\midrule" _n "\multicolumn{6}{l}{\emph{B. Pre-specified robustness (n-weighted \(k=0\), district clusters unless noted)}} \\" _n
use `rb', clear
forvalues i = 1/`=_N' {
    local s = spec[`i']
    if strpos("`s'", "Leave out stack") continue
    if "`s'" == "Primary (reference)" continue
    local s = subinstr("`s'", "Poisson PML, log points", "Poisson pseudo-ML (log points)", 1)
    local s = subinstr("`s'", "No treated units shaken again before k =", "No shaken units re-shaken before \(k=0\)", 1)
    local s = subinstr("`s'", "No comparison units within 25 km of trea", "No comparison units within 25 km of shaken units", 1)
    local s = subinstr("`s'", "Comparison without units shaken before A", "Comparison without units shaken before April 2004", 1)
    local s = subinstr("`s'", "EXPLORATORY: no units shaken before Apr ", "Exploratory: no units shaken before April 2004", 1)
    local s = subinstr("`s'", "Comparison never shaken VI+ (1990-2024)", "Comparison never shaken at VI+ (1990--2024)", 1)
    local s = subinstr("`s'", "No post-conflict provinces (72, 81, 82)", "Without Central Sulawesi, Maluku, North Maluku", 1)
    local s = subinstr("`s'", "Aceh stacks alone, subdistrict clusters", "Aceh episodes (2008 baseline), subdistrict clusters", 1)
    local s = subinstr("`s'", "Main and Aceh pooled (weighted)", "Main and Aceh episodes pooled", 1)
    local ns = cond(missing(nstacks[`i']), "", string(nstacks[`i'], "%2.0f"))
    file write tf "`s' & " %7.4f (b[`i']) " & " %6.4f (se[`i']) " & [" %7.4f (lo[`i']) ", " %7.4f (hi[`i']) "] & " %5.3f (p[`i']) " & `ns' \\" _n
}
quietly count if strpos(spec, "Leave out stack")
if r(N) > 0 {
    quietly summarize b if strpos(spec, "Leave out stack")
    file write tf "Leave one episode out: range of estimates & \multicolumn{3}{c}{[" %7.4f (r(min)) ", " %7.4f (r(max)) "]} & & 10 \\" _n
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf

* ── H2 table ─────────────────────────────────────────────────────────────────
import delimited using "5. output/tables/h2_main_v3.csv", clear stringcols(1 2 3)
gen str70 lab = ""
gen str40 shock = ""
gen ord = .
local i = 0
foreach r in "Price primary (export tree)|log price|Export tree crops: world price (primary, H2a)|log price, recall window" ///
             "Price lead placebo|lead log price|\quad lead placebo|log price, next 12 months" ///
             "Price previous 12 months|lag log price|\quad previous 12 months|log price, previous 12 months" ///
             "Price inter-village|log price|\quad outcome: fights between villages|log price, recall window" ///
             "Price secondary (all priced)|log price|All priced commodities (secondary)|log price, recall window" ///
             "H2 primary|z x rainfed|Rainfall \(\times\) rain-fed share (H2b)|wet-season \(z\) \(\times\) rain-fed" ///
             "H2 primary, grid clusters|z x rainfed|\quad 1-degree grid clusters|wet-season \(z\) \(\times\) rain-fed" ///
             "H2 lead placebo|lead z x rainfed|\quad lead placebo|next season \(z\) \(\times\) rain-fed" ///
             "H2 previous season|lag z x rainfed|\quad previous season|previous season \(z\) \(\times\) rain-fed" ///
             "H2 drought dummy|drought x rainfed|\quad drought indicator|\(z<-1\) \(\times\) rain-fed" ///
             "H2 inter-village|z x rainfed|\quad outcome: fights between villages|wet-season \(z\) \(\times\) rain-fed" ///
             "H2 secondary|z|Rainfall, all villages (secondary)|wet-season \(z\)" {
    local ++i
    tokenize "`r'", parse("|")
    quietly replace lab = "`5'" if spec == "`1'" & strpos("`3'", substr(coef, 1, 8)) == 1
    quietly replace shock = "`7'" if spec == "`1'" & strpos("`3'", substr(coef, 1, 8)) == 1
    quietly replace ord = `i' if spec == "`1'" & strpos("`3'", substr(coef, 1, 8)) == 1
}
keep if !missing(ord)
sort ord
file open tf using "5. output/tables/tab_h2_v3.tex", write replace text
file write tf "\begin{tabular}{llcccc}" _n "\toprule" _n
file write tf "Specification & Shock & Estimate & SE & \(p\), clusters & \(p\), RI \\" _n "\midrule" _n
forvalues i = 1/`=_N' {
    local pr = cond(missing(p_ri[`i']), "", string(p_ri[`i'], "%5.3f"))
    file write tf (lab[`i']) " & " (shock[`i']) " & " %8.4f (b[`i']) " & " %7.4f (se[`i']) " & " %5.3f (p_cl[`i']) " & `pr' \\" _n
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf

* ── H3/H4 table with k = -1 treated means ────────────────────────────────────
use "4. cleandata/stack_v3_a3.dta", clear
gen double ln1_disab = ln(1 + disab_physical_n)
gen double ln1_qdeaths = ln(1 + dis_quake_deaths)
tempname M
postfile `M' str24 outcome double(mean_t) using "`c(tmpdir)'/m1.dta", replace
foreach v in dis_quake_rep ln1_qdeaths ln1_disab office_unfit sport_field_damaged rev_central rev_province rev_foreign ///
    rev_private dis_aid_central dis_aid_kab agri_income mit_evac mit_equip mit_ews police kades_vacant kades_female kades_highsch dis_affected_n {
    quietly summarize `v' if cls >= 2 & k == -1
    post `M' ("`v'") (r(mean))
}
postclose `M'
import delimited using "5. output/tables/h3h4_quake_v3.csv", clear stringcols(1 2 3)
preserve
keep if stat == "bm2w"
keep block outcome b
rename b bm2
tempfile km2
save `km2'
restore
keep if stat == "b0w"
merge 1:1 block outcome using `km2', keep(master match) nogen
merge 1:1 outcome using "`c(tmpdir)'/m1.dta", keep(master match) nogen
local L_dis_quake_rep "Earthquake loss or damage reported (3-year recall)"
local L_ln1_qdeaths "Log(1 + earthquake deaths), 2008+"
local L_ln1_disab "Log(1 + residents with physical disability)"
local L_office_unfit "Village office unfit for use, 2018+"
local L_sport_field_damaged "Sports field damaged, 2018+"
local L_rev_central "Village received central-government funds, 2008--14"
local L_rev_province "Village received provincial funds, 2008--14"
local L_rev_foreign "Village received foreign funds, 2008--14"
local L_rev_private "Village received private funds, 2008--14"
local L_dis_aid_central "Central-government disaster aid, 2008/2011"
local L_dis_aid_kab "District disaster aid, 2008/2011"
local L_agri_income "Main income source agriculture"
local L_mit_evac "Evacuation signs or routes, 2014+"
local L_mit_equip "Disaster safety equipment, 2008+"
local L_mit_ews "Early-warning system, 2014+"
local L_police "Police post"
local L_kades_vacant "Village head post vacant"
local L_kades_female "Village head female"
local L_kades_highsch "Village head completed senior high school"
local L_dis_affected_n "Residents affected by disasters (persons), 2021/24"
file open tf using "5. output/tables/tab_h34_v3.tex", write replace text
file write tf "\begin{tabular}{lcccccc}" _n "\toprule" _n
file write tf "Outcome & \(k=0\) & (SE) & \(k=-2\) & Pre-trend \(p\) & Episodes & Mean, shaken, \(k=-1\) \\" _n "\midrule" _n
foreach blk in assets transfers production response reporting {
    local hd = cond("`blk'" == "assets", "A. Damage", cond("`blk'" == "transfers", "B. Transfers", ///
        cond("`blk'" == "production", "C. Production", cond("`blk'" == "response", "D. Response", "E. Reporting checks"))))
    file write tf "\multicolumn{7}{l}{\emph{`hd'}} \\" _n
    forvalues i = 1/`=_N' {
        if block[`i'] != "`blk'" continue
        local o = outcome[`i']
        local pre = cond(missing(pre_p[`i']), "", string(pre_p[`i'], "%5.3f"))
        local k2 = cond(missing(bm2[`i']), "", string(bm2[`i'], "%7.3f"))
        file write tf "\quad `L_`o''" " & " %7.3f (b[`i']) " & (" %5.3f (se[`i']) ") & `k2' & `pre' & " %2.0f (nstacks[`i']) ///
            " & " %6.3f (mean_t[`i']) " \\" _n
    }
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf

* ── district table: distributed-lag coefficients (86_) ───────────────────────
import delimited using "5. output/tables/h3h4_quake_v3.csv", clear stringcols(1 2 3)
keep if block == "district"
file open tf using "5. output/tables/tab_district_v3.tex", write replace text
file write tf "\begin{tabular}{lcccc}" _n "\toprule" _n
file write tf " & Log agricultural GDP, & Log agricultural GDP, & Log unforeseen & Log capital \\" _n
file write tf " & 2000 base, 2003--13 & 2010 base, 2010--18 & spending, 2011--18 & spending, 2011--18 \\" _n "\midrule" _n
foreach v in shF2 shF1 sh_any shL1 shL2 shL3 {
    local lab = cond("`v'" == "shF2", "Share shaken, \(t+2\)", cond("`v'" == "shF1", "Share shaken, \(t+1\)", ///
        cond("`v'" == "sh_any", "Share shaken, \(t\)", cond("`v'" == "shL1", "Share shaken, \(t-1\)", ///
        cond("`v'" == "shL2", "Share shaken, \(t-2\)", "Share shaken, \(t-3\)")))))
    file write tf "`lab'"
    foreach y in lagri_old lagri_sna lbtt lcap {
        quietly summarize b if outcome == "`y'" & stat == "`v'", meanonly
        local bb = r(mean)
        quietly summarize se if outcome == "`y'" & stat == "`v'", meanonly
        file write tf " & " %6.3f (`bb') " (" %5.3f (r(mean)) ")"
    }
    file write tf " \\" _n
}
file write tf "\midrule" _n "Leads jointly zero, \(p\)"
foreach y in lagri_old lagri_sna lbtt lcap {
    quietly summarize pre_p if outcome == "`y'", meanonly
    file write tf " & " %5.3f (r(mean))
}
file write tf " \\" _n "Observations"
foreach y in lagri_old lagri_sna lbtt lcap {
    quietly summarize n if outcome == "`y'", meanonly
    file write tf " & " %6.0fc (r(mean))
}
file write tf " \\" _n "\bottomrule" _n "\end{tabular}" _n
file close tf

* ── pre-registered secondary outcomes (PAP v3 4.4g) and the other rainfall rows ─
import delimited using "5. output/tables/h1_main_v3.csv", clear stringcols(_all)
destring b se lo hi p_cl nstacks, replace force
keep if spec == "G secondary"   // outcome names were stored as str12 in 82_
local L_conflict_desa "Mass brawl between villages (2008+)"
local L_conflict_warga "Mass brawl between residents"
local L_crime_theft "Theft reported"
local L_crime_robbery "Robbery reported"
local L_crime_assault "Assault reported"
file open tf using "5. output/tables/tab_secondary_v3.tex", write replace text
file write tf "\begin{tabular}{lcccccc}" _n "\toprule" _n
file write tf "Outcome & \(k=0\) & (SE) & \(k=1\) & (SE) & \(k=-2\) & Episodes \\" _n "\midrule" _n
foreach y in conflict_desa conflict_warga crime_theft crime_robbery crime_assault {
    foreach s in b0w b1w bm2w {
        quietly summarize b if substr(outcome, 1, 12) == substr("`y'", 1, 12) & stat == "`s'", meanonly
        local b_`s' = r(mean)
        quietly summarize se if substr(outcome, 1, 12) == substr("`y'", 1, 12) & stat == "`s'", meanonly
        local s_`s' = r(mean)
    }
    quietly summarize nstacks if substr(outcome, 1, 12) == substr("`y'", 1, 12) & stat == "b0w", meanonly
    file write tf "`L_`y''" " & " %7.4f (`b_b0w') " & (" %6.4f (`s_b0w') ") & " %7.4f (`b_b1w') " & (" %6.4f (`s_b1w') ") & " ///
        %7.4f (`b_bm2w') " & " %2.0f (r(mean)) " \\" _n
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf
import delimited using "5. output/tables/h2_main_v3.csv", clear stringcols(1 2 3)
keep if inlist(spec, "H4 rain symmetric", "H3 rain first stage", "H3 rain NDVI")
local L_mit_equip "Disaster safety equipment"
local L_mit_evac "Evacuation signs or routes"
local L_rev_central "Central-government funds received"
local L_rev_province "Provincial funds received"
local L_rev_foreign "Foreign funds received"
local L_rev_private "Private funds received"
local L_lagri_old "Log district agricultural GDP, 2000 base"
local L_lagri_sna "Log district agricultural GDP, 2010 base"
local L_ndvi_max "Maximum NDVI, agricultural villages"
file open tf using "5. output/tables/tab_rain_other_v3.tex", write replace text
file write tf "\begin{tabular}{llccc}" _n "\toprule" _n "Outcome & Regressor & Estimate & SE & \(p\) \\" _n "\midrule" _n
forvalues i = 1/`=_N' {
    local o = outcome[`i']
    local c = coef[`i']
    local c = cond("`c'" == "z x rainfed", "\(z \times\) rain-fed share", cond("`c'" == "district z", "district mean \(z\)", "\(z\)"))
    file write tf "`L_`o''" " & `c' & " %8.4f (b[`i']) " & " %7.4f (se[`i']) " & " %5.3f (p_cl[`i']) " \\" _n
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf

* ── designs figure: from staggered designs to the pre-specified stacked design ─
* Staggered estimates are pre-plan, exploratory results disclosed in PAP v3 section 1.1, as logged in
* 2. log/50_poly_a3_estimates.log (5 Oct 2026): TWFE event study e0 -0.01631 (0.00645); BJS e0 -0.01551 (0.00599).
import delimited using "5. output/tables/h1_main_v3.csv", clear stringcols(_all)
destring b se lo hi, replace force
keep if outcome == "gate" & stat == "b0w" & inlist(spec, "A primary", "A primary RI", "A no 2018-19 RI")
gen ord = cond(spec == "A primary", 3, cond(spec == "A primary RI", 4, 5))
set obs `=_N + 2'
replace ord = 1 in `=_N - 1'
replace b = -0.01631 in `=_N - 1'
replace lo = -0.01631 - 1.96 * 0.00645 in `=_N - 1'
replace hi = -0.01631 + 1.96 * 0.00645 in `=_N - 1'
replace ord = 2 in l
replace b = -0.01551 in l
replace lo = -0.01551 - 1.96 * 0.00599 in l
replace hi = -0.01551 + 1.96 * 0.00599 in l
label define ordl 1 "Staggered TWFE event study (pre-plan)" 2 "Staggered imputation, BJS (pre-plan)" ///
    3 "Stacked episodes, district clusters" 4 "Stacked episodes, placebo footprints" 5 "Stacked, without 2018-19, placebo footprints"
label values ord ordl
twoway (rcap lo hi ord, horizontal lcolor(gs6)) (scatter ord b, msymbol(O) mcolor(black)), ///
    xline(0, lpattern(dash) lcolor(gs10)) ylabel(1(1)5, valuelabel angle(0) labsize(small)) yscale(reverse) ytitle("") ///
    xscale(range(-0.033 0.017)) xlabel(-0.03(0.01)0.01, format(%4.2f)) graphregion(margin(r+6)) ///
    xtitle("Change in probability of a reported mass brawl, k = 0") legend(off) ///
    note("Bars: 95% intervals (district clusters; placebo-footprint intervals where noted).", size(vsmall))
graph export "5. output/figures/fig_designs_v3.pdf", replace

* ── sample construction table ────────────────────────────────────────────────
import delimited using "4. cleandata/unit_treat_v3_a3.csv", clear stringcols(1 2 3)
replace prov2 = substr("0" + prov2, -2, 2)
quietly count
local n_all = r(N)
quietly count if prov2 == "11"
local n_aceh = r(N)
quietly count if prov2 != "11" & base_contam == 1
local n_cont = r(N)
quietly count if main_sample == 1
local n_main = r(N)
quietly count if treated == 1
local n_tr = r(N)
quietly count if treated == 1 & main_sample == 1
local n_trm = r(N)
use "4. cleandata/stack_v3_a3.dta", clear
egen tg = tag(stack unit) if cls >= 2
quietly count if tg == 1
local n_st = r(N)
file open tf using "5. output/tables/tab_sample_v3.tex", write replace text
file write tf "\begin{tabular}{lr}" _n "\toprule" _n "Step & Village units \\" _n "\midrule" _n
file write tf "Panel: polygon, medium/high seismic hazard zone, brawl item in all seven waves & " %7.0fc (`n_all') " \\" _n
file write tf "\quad less: Aceh & " %7.0fc (`n_aceh') " \\" _n
file write tf "\quad less: shaken at MMI VI+ between April 2004 and June 2005, outside Aceh & " %7.0fc (`n_cont') " \\" _n
file write tf "Main sample & " %7.0fc (`n_main') " \\" _n "\midrule" _n
file write tf "First shaken at MMI VI+ after July 2005, all units & " %7.0fc (`n_tr') " \\" _n
file write tf "\quad of which in the main sample & " %7.0fc (`n_trm') " \\" _n
file write tf "\quad of which in the eleven episodes with at least 60 shaken main-sample units & " %7.0fc (`n_st') " \\" _n
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf

* ── event-time figure: shaken and felt, n-weighted ───────────────────────────
import delimited using "5. output/tables/h1_main_v3.csv", clear stringcols(_all)
destring b lo hi, replace force
keep if inlist(spec, "A primary", "B felt") & inlist(stat, "bm3w", "bm2w", "b0w", "b1w") & outcome == "gate"
gen k = cond(stat == "bm3w", -3, cond(stat == "bm2w", -2, cond(stat == "b0w", 0, 1)))
gen grp = cond(spec == "A primary", 1, 2)
local n0 = _N
set obs `=`n0' + 2'
replace k = -1 in `=`n0' + 1'/`=`n0' + 2'
replace b = 0 in `=`n0' + 1'/`=`n0' + 2'
replace grp = 1 in `=`n0' + 1'
replace grp = 2 in `=`n0' + 2'
replace k = k - 0.08 if grp == 2
twoway (rcap lo hi k if grp == 1, lcolor(black)) (connected b k if grp == 1, sort mcolor(black) lcolor(black)) ///
    (rcap lo hi k if grp == 2, lcolor(gs10)) (connected b k if grp == 2, sort mcolor(gs10) lcolor(gs10) msymbol(T)), ///
    yline(0, lpattern(dash)) xlabel(-3(1)1) xtitle("Waves relative to the first full post-shock recall window") ///
    ytitle("Probability of a reported mass brawl") legend(order(2 "Shaken (MMI VI+)" 4 "Felt (MMI IV-V)") rows(1) position(6))
graph export "5. output/figures/fig_es_v3.pdf", replace
* ── appendix: pre-shock coefficients by episode (from the PAP run: 82_/87_ detail and 88_ placebo p) ───────
import delimited using "5. output/tables/ri_pretrend_stack_v3.csv", clear
keep stack p_bm2 p_bm3
tempfile rip
save `rip'
import delimited using "5. output/tables/h1_stack_detail_v3.csv", clear
merge 1:1 stack using `rip', nogenerate assert(match)
sort stack
file open tf using "5. output/tables/tab_pretrend_episode_v3.tex", write replace
file write tf "\begin{tabular}{lccccccc}" _n "\toprule" _n
file write tf "Episode & Pre waves & \(k=-3\) & (SE) & \(p\), placebo & \(k=-2\) & (SE) & \(p\), placebo \\" _n "\midrule" _n
forvalues i = 1/`=_N' {
    local lab = label[`i']
    file write tf "`lab' & " %1.0f (n_pre_waves[`i'])
    foreach kk in 3 2 {
        if missing(bm`kk'[`i']) file write tf " & & & "
        else file write tf " & " %7.3f (bm`kk'[`i']) " & (" %5.3f (sem`kk'[`i']) ") & " %5.3f (p_bm`kk'[`i'])
    }
    file write tf " \\" _n
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf

* ── appendix: Aceh episodes one by one (same specification as the Aceh row of 85_, subdistrict clusters) ──
import delimited using "4. cleandata/episode_map_v3_aceh_a3.csv", clear
keep stack start n_treated months_to_post
tempfile acmap
save `acmap'
use "4. cleandata/stack_v3_aceh_a3.dta", clear
keep if cls != 1
egen sidx = group(stack)
egen us = group(stack unit)
egen spw = group(stack pool_g year_podes)
summarize sidx, meanonly
local SA = r(max)
forvalues j = 1/`SA' {
    quietly summarize h_le12 if sidx == `j', meanonly
    global hle12_`j' = r(mean)
    quietly summarize stack if sidx == `j', meanonly
    local ast_`j' = r(mean)
}
gen kec7 = substr(unit, 1, 7)
gen byte s = 1
h1est conflict_gate, grp(treated) fe(spw) touse(s) pfx(qR) cl(kec7)
di as result "  RESULT Aceh n-weighted b0w (check against 85_: -0.01411) = " %9.5f r(b0w_b)
local aJ "`r(J)'"
tempname AE
postfile `AE' double stack double(b0 se0 bm2 sem2) using "`c(tmpdir)'/aceh_ep.dta", replace
foreach j of local aJ {
    local b0 = .
    local s0 = .
    local b2 = .
    local s2 = .
    capture local b0 = _b[qR`j'_0]
    capture local s0 = _se[qR`j'_0]
    capture local b2 = _b[qR`j'_m2]
    capture local s2 = _se[qR`j'_m2]
    post `AE' (`ast_`j'') (`b0') (`s0') (`b2') (`s2')
}
postclose `AE'
use "`c(tmpdir)'/aceh_ep.dta", clear
merge 1:1 stack using `acmap', nogenerate keep(master match)
sort stack
list, noobs
export delimited using "5. output/tables/aceh_episode_v3.csv", replace
file open tf using "5. output/tables/tab_aceh_episode_v3.tex", write replace
file write tf "\begin{tabular}{lccccc}" _n "\toprule" _n
file write tf "Episode (start) & Shaken & Months to window & \(k=0\) & (SE) & \(k=-2\) \\" _n "\midrule" _n
forvalues i = 1/`=_N' {
    local lab = "Aceh, " + start[`i']
    file write tf "`lab' & " %5.0f (n_treated[`i']) " & " %4.1f (months_to_post[`i']) " & " %7.3f (b0[`i']) " & (" %5.3f (se0[`i']) ") & "
    if missing(bm2[`i']) file write tf " \\" _n
    else file write tf %7.3f (bm2[`i']) " \\" _n
}
file write tf "\bottomrule" _n "\end{tabular}" _n
file close tf
log close
