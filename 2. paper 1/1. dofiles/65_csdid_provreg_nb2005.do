*===============================================================================
* 65_csdid_provreg_nb2005.do
* CS(2021) dengan trajectory regional di conditioning set.
* 63_* menunjukkan 32 dummy provinsi membuat dripw tidak selesai. Conditional
* parallel trends C&S tidak menuntut provinsi penuh: yang dibutuhkan adalah X
* yang menangkap perbedaan trajectory. Pulau/isl6 menangkap itu dengan 5
* parameter, bukan 32, dan dukungan untreated-nya jauh lebih tebal.
* Varian: (1) isl6 + baseline, dripw   (2) provinsi penuh, method(reg) lebih ringan
* EKSPLORASI: belum masuk paper.
*===============================================================================
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/65_csdid_provreg_nb2005.log", replace text
di _dup(70) "="
di "65_csdid_provreg_nb2005.do  START  $S_DATE $S_TIME"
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
drop if g_wave == 2
egen long vid = group(id_parent_2005)
xtset vid wave_num

* kode provinsi BPS dari dua digit pertama, lalu isl6 pulau
capture drop prov_s2
gen str2 prov_s2 = substr(id_parent_2005, 1, 2)
capture drop pc
destring prov_s2, gen(pc) force
capture drop isl6
gen byte isl6 = .
replace isl6 = 1 if inrange(pc,11,21)      // Sumatera
replace isl6 = 2 if inrange(pc,31,36)      // Jawa + Banten
replace isl6 = 3 if inrange(pc,51,53)      // Bali + Nusa Tenggara
replace isl6 = 4 if inrange(pc,61,64)      // Kalimantan
replace isl6 = 5 if inrange(pc,71,76)      // Sulawesi
replace isl6 = 6 if inrange(pc,81,94)      // Maluku + Papua
label define ISL6 1 "Sumatera" 2 "Jawa" 3 "Bali-NT" 4 "Kalimantan" 5 "Sulawesi" 6 "Maluku-Papua"
label values isl6 ISL6
di _n as text "  sebaran isl6:"
tab isl6 if wave_num == 2

* dukungan untreated dalam isl6, per kohort
di _n _dup(70) "="
di "  DUKUNGAN UNTREATED DALAM REGION, PER KOHORT"
di _dup(70) "="
preserve
    keep if wave_num == 2
    forvalues g = 3/8 {
        qui count if g_wave == `g'
        local nt = r(N)
        if `nt' == 0 continue
        qui levelsof isl6 if g_wave == `g', local(RL)
        local nc = 0
        foreach r of local RL {
            qui count if isl6 == `r' & g_wave == 0
            local nc = `nc' + r(N)
        }
        di as text "    G`g' | terpapar " %6.0f `nt' " | never-treated se-isl6 " %8.0f `nc' " | rasio " %7.2f `nc'/`nt'
    }
restore

global CB "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
capture drop _rg*
qui tab prov_id, gen(_rg)
qui ds _rg*
local RG `r(varlist)'
local REF "_rg1"
local RG : list RG - REF
di _n as text "  dummy provinsi dalam X: " wordcount("`RG'")

foreach y in conflict_any conflict_warga {
    di _n _dup(70) "-"
    di as text "  `y' | CS + dummy PROVINSI (method reg)"
    capture noisily csdid `y' $CB `RG', ivar(vid) time(wave_num) gvar(g_wave) ///
        method(reg) notyet long2
    if _rc {
        di as error "    GAGAL rc=" _rc
        continue
    }
    local NN = e(N)
    qui csdid_estat simple
    matrix S = r(table)
    di as text "    RESULT `y' isl6 ATT = " %9.5f S[1,1] " (SE " %8.5f S[2,1] ") p=" %6.4f S[4,1] " N=`NN'"
    capture noisily csdid_estat event, window(-4 3)
    if !_rc {
        matrix E = r(table)
        local cn : colnames E
        local k : word count `cn'
        forvalues j = 1/`k' {
            local nm : word `j' of `cn'
            if inlist("`nm'","Pre_avg","Post_avg","Tp0","Tp1") {
                di as text "      RESULT `y' isl6 `nm' = " %9.5f E[1,`j'] " (SE " %8.5f E[2,`j'] ") p=" %6.4f E[4,`j']
            }
        }
    }
    capture noisily estat pretrend
}

di _n _dup(70) "="
di "65_csdid_provreg_nb2005.do  DONE  $S_DATE $S_TIME"
log close
