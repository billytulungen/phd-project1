*===============================================================================
* 63_csdid_province_nb2005.do
* CS(2021) dengan PROVINSI di conditioning set (conditional parallel trends).
* Referee: C&S memperbolehkan X menangani covariate-specific trends, jadi tidak
* perlu meninggalkan CS hanya karena csdid tak bisa absorb(prov#wave).
* Uji: (A) ATT keseluruhan, (B) dinamika t0/t1, (C) pre-trend gabungan,
*      (D) DIAGNOSTIK WAJIB: dukungan untreated dalam provinsi per kohort.
* EKSPLORASI: belum masuk paper.
*===============================================================================
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/63_csdid_province_nb2005.log", replace text
di _dup(70) "="
di "63_csdid_province_nb2005.do  START  $S_DATE $S_TIME"
di _dup(70) "="

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1

gen byte wave_num = .
forvalues k = 1/7 {
    local yr : word `k' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `k' + 1 if year_podes == `yr'
}
drop if mi(wave_num)

preserve
    import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1) varnames(1)
    keep id_parent_2005 onset_wave
    keep if inrange(onset_wave, 2, 8)
    duplicates drop id_parent_2005, force
    tempfile E
    save `E'
restore
merge m:1 id_parent_2005 using `E', keep(master match) nogen
gen byte g_wave = cond(mi(onset_wave), 0, onset_wave)
drop if g_wave == 2                       // selalu-terpapar: tidak punya pra-periode
egen long vid = group(id_parent_2005)
xtset vid wave_num

global CB "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

*── (D) DIAGNOSTIK OVERLAP ────────────────────────────────────────────────────
di _n _dup(70) "="
di "  (D) DUKUNGAN UNTREATED DALAM PROVINSI, PER KOHORT"
di _dup(70) "="
preserve
    keep if wave_num == 2
    di as text "  kohort | terpapar | provinsi | never-treated di provinsi sama | rasio"
    forvalues g = 3/8 {
        qui count if g_wave == `g'
        local nt = r(N)
        if `nt' == 0 continue
        qui levelsof prov_id if g_wave == `g', local(PL)
        local np : word count `PL'
        local nc = 0
        foreach p of local PL {
            qui count if prov_id == `p' & g_wave == 0
            local nc = `nc' + r(N)
        }
        di as text "    G`g'  | " %7.0f `nt' "  | " %5.0f `np' "    | " %8.0f `nc' "  | " %7.2f `nc'/`nt'
    }
    local nobad = 0
    qui levelsof prov_id, local(ALLP)
    foreach p of local ALLP {
        qui count if prov_id == `p' & g_wave == 0
        local ncc = r(N)
        qui count if prov_id == `p' & g_wave > 0
        if `ncc' == 0 & r(N) > 0 {
            local nobad = `nobad' + 1
            di as error "    provinsi `p': " r(N) " terpapar, NOL never-treated"
        }
    }
    di as text "  provinsi terpapar tanpa never-treated: `nobad'"
restore

*── dummy provinsi ────────────────────────────────────────────────────────────
qui tab prov_id, gen(_pv)
qui ds _pv*
local PROV `r(varlist)'
local REF "_pv1"
local PROV : list PROV - REF
di _n as text "  dummy provinsi dalam X: " wordcount("`PROV'")

*── (A)-(C) ───────────────────────────────────────────────────────────────────
foreach y in conflict_any {
  foreach spec in base prov {
    if "`spec'" == "base" {
        local X "$CB"
        local LAB "CS baseline"
    }
    else {
        local X "$CB `PROV'"
        local LAB "CS + dummy provinsi"
    }
    di _n _dup(70) "-"
    di as text "  `y' | `LAB'"
    capture noisily csdid `y' `X', ivar(vid) time(wave_num) gvar(g_wave) ///
        method(dripw) notyet long2
    if _rc {
        di as error "    csdid GAGAL rc=" _rc
        continue
    }
    local NN = e(N)
    qui csdid_estat simple
    matrix S = r(table)
    di as text "    RESULT `y' `spec' ATT = " %9.5f S[1,1] " (SE " %8.5f S[2,1] ") p=" %6.4f S[4,1] " N=`NN'"
    capture noisily csdid_estat event, window(-4 3)
    if !_rc {
        matrix E = r(table)
        local cn : colnames E
        local k : word count `cn'
        forvalues j = 1/`k' {
            local nm : word `j' of `cn'
            if inlist("`nm'","Pre_avg","Post_avg","Tp0","Tp1") {
                di as text "      RESULT `y' `spec' `nm' = " %9.5f E[1,`j'] " (SE " %8.5f E[2,`j'] ") p=" %6.4f E[4,`j']
            }
        }
    }
    capture noisily estat pretrend
    if !_rc di as text "    RESULT `y' `spec' JOINT PRETREND: chi2=" %8.3f r(chi2) " df=" r(df) " p=" %6.4f r(p)
  }
}

di _n _dup(70) "="
di "63_csdid_province_nb2005.do  DONE  $S_DATE $S_TIME"
log close
