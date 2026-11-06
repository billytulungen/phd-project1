********************************************************************************
* 86_stack_v3_firststage.do
* PAP v3, earthquake side of H3 (assets, transfers, production) and H4 (preparedness, district emergency spending),
* plus the reporting checks of section 8.9: stacked design v3 for village outcomes (h1est, primary specification), and
* the district distributed-lag design of script 70 (population share shaken, leads t+2..t+1, lags t..t-3; district
* and island x year FE; district clusters) for agricultural GDP and DJPK spending.
* Freeze guard: while PAP v3 is NOT frozen the file runs in DRY-RUN mode (real treated and felt units dropped, placebo
* draw 1 as pseudo-treated; district exposure shuffled within district).
* Output: 5. output/tables/h3h4_quake_v3.csv (suffix _DRYRUN in dry-run mode)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/86_stack_v3_firststage.log", replace text
set varabbrev off
adopath ++ "1. dofiles/ado"

local pap "quality_reports/PAP_v3_asset_income_2026-10-19.md"
capture confirm file "quality_reports/PAP_v3_FROZEN_stata.txt"
local dry = (_rc != 0)
local sfx = cond(`dry', "_DRYRUN", "")
if `dry' di as error "PAP v3 is not frozen: DRY RUN on placebo units only."
if !`dry' {
    file open fh using "quality_reports/PAP_v3_FROZEN_stata.txt", read text
    file read fh line
    file close fh
    tokenize "`line'"
    checksum "`pap'"
    if "`=r(checksum)'" != "`1'" | "`=r(filelen)'" != "`2'" {
        di as error "PAP v3 changed after freezing (checksum `=r(checksum)' vs frozen `1'): stop."
        exit 9
    }
}

* ── village outcomes, stacked design ─────────────────────────────────────────
if `dry' {
    import delimited using "4. cleandata/placebo_draw1_v3_a3.csv", clear stringcols(2)
    keep stack unit ptreat
    duplicates drop
    tempfile pd
    save `pd'
}
use "4. cleandata/stack_v3_a3.dta", clear
if `dry' {
    drop if cls >= 1
    merge m:1 stack unit using `pd', keep(master match) nogen
    replace ptreat = 0 if missing(ptreat)
    replace cls = 2 if ptreat == 1
    replace treated = cls >= 2
    drop ptreat
}
egen sidx = group(stack)
egen us = group(stack unit)
egen spw = group(stack pool_g year_podes)
summarize sidx, meanonly
forvalues j = 1/`r(max)' {
    quietly summarize h_le12 if sidx == `j', meanonly
    global hle12_`j' = r(mean)
}
gen byte s_A = cls != 1
gen double ln1_disab = ln(1 + disab_physical_n)
gen double ln1_qdeaths = ln(1 + dis_quake_deaths)
* dis_affected_n (PAP v3 8.9) was omitted from the first run and added on 2026-10-19 (see PAP_v3_deviations.md)

tempname R
postfile `R' str22 block str20 outcome str10 stat double(b se lo hi p) int(nstacks) long(N) double(pre_p) ///
    using "`c(tmpdir)'/h34res.dta", replace
local assets "dis_quake_rep ln1_qdeaths ln1_disab office_unfit sport_field_damaged"
local transfers "rev_central rev_province rev_foreign rev_private dis_aid_central dis_aid_kab"
local production "agri_income"
local response "mit_evac mit_equip mit_ews police"
local reporting "kades_vacant kades_female kades_highsch dis_affected_n"
foreach blk in assets transfers production response reporting {
    foreach y of local `blk' {
        capture noisily h1est `y', grp(treated) fe(spw) touse(s_A) pfx(qF)
        if _rc | r(nJ) == 0 continue
        local prep = cond(missing(r(pre_p)), ., r(pre_p))
        foreach s in b0w b1w bm2w {
            capture post `R' ("`blk'") ("`y'") ("`s'") (r(`s'_b)) (r(`s'_se)) (r(`s'_lo)) (r(`s'_hi)) (r(`s'_p)) ///
                (r(`s'_n)) (r(N)) (`prep')
        }
        capture drop qF*_*
    }
}

* ── district distributed lag (design of script 70) ───────────────────────────
use "4. cleandata/district_agri_rain_a3.dta", clear
merge 1:1 kab05 year using "4. cleandata/district_year_a3.dta", keepusing(djpk_btt djpk_exp_cap) keep(master match) nogen
if `dry' {
    set seed 9
    gen double u_ = runiform()
    preserve
    keep kab05 year sh_any u_
    bys kab05 (u_): gen int pos = _n
    keep kab05 pos sh_any
    rename sh_any sh_perm
    tempfile shp
    save `shp'
    restore
    bys kab05 (year): gen int pos = _n
    merge 1:1 kab05 pos using `shp', nogen
    replace sh_any = sh_perm
    drop u_ pos sh_perm
}
gen island = real(substr(prov2, 1, 1))
egen iy = group(island year)
xtset kab05 year
foreach l in 1 2 3 {
    gen double shL`l' = L`l'.sh_any
}
foreach f in 1 2 {
    gen double shF`f' = F`f'.sh_any
}
gen double lagri_old = ln(agri_old)
gen double lagri_sna = ln(agri_sna)
gen double lbtt = ln(djpk_btt) if djpk_btt > 0
gen double lcap = ln(djpk_exp_cap) if djpk_exp_cap > 0
foreach y in lagri_old lagri_sna lbtt lcap {
    capture noisily reghdfe `y' shF2 shF1 sh_any shL1 shL2 shL3, absorb(kab05 iy) vce(cluster kab05)
    if _rc continue
    quietly test shF2 shF1
    local pre = r(p)
    foreach v in shF2 shF1 sh_any shL1 shL2 shL3 {
        post `R' ("district") ("`y'") ("`v'") (_b[`v']) (_se[`v']) (_b[`v'] - invttail(e(df_r), .025) * _se[`v']) ///
            (_b[`v'] + invttail(e(df_r), .025) * _se[`v']) (2 * ttail(e(df_r), abs(_b[`v'] / _se[`v']))) (.) (e(N)) (`pre')
    }
}
postclose `R'
use "`c(tmpdir)'/h34res.dta", clear
format b se lo hi p pre_p %9.5f
list, noobs sep(0) abbreviate(12)
export delimited using "5. output/tables/h3h4_quake_v3`sfx'.csv", replace
log close
