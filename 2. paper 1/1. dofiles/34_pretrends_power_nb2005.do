* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* ############################ SUPERSEDED 2026-07-25 ###########################
* DO NOT RUN THIS COPY. The live version is
*   replication_package/code/34_pretrends_power_nb2005.do
* registered as master step B4.14. This file was an orphan: it produced the
* Roth (2022) power numbers cited in main.tex but sat outside the replication
* package and outside 00_master.do. The package copy adds the 80% power slope,
* the README-style visualisation, and fixes a silent bug that discarded the
* Bayes factor and likelihood ratio on every run made from this file.
* Kept only so the 2026-07-20 log remains traceable to the code that wrote it.
* ##############################################################################
* 34_pretrends_power_nb2005.do
* ROTH (2022, "Pretest with Caution") power analysis of the pre-trend test.
*
* Created 2026-07-20. The paper's identification defence leans on the fact that
* the definition-stable WARGA outcome passes its pre-trend test while the
* composite does not. Roth's point is that PASSING a pre-trend test is weak
* evidence when the test has little power: conditioning on passing both selects
* on noise and biases the post-treatment estimate. HonestDiD (already in the
* paper) answers a different question, namely how large a violation the sign can
* survive; it does not say whether the test could have detected one.
*
* This file supplies, for each outcome:
*   (1) the linear pre-trend slope against which the pre-test has 50% power;
*   (2) the distortion from conditioning on passing, evaluated at that slope
*       (expected post-treatment bias, and the probability of passing).
*
* Event study: Sun-Abraham interaction-weighted (heterogeneity-robust), the same
* estimator as 08_analysis_sunab_nb2005.do, but with the leads UNBINNED so that
* pretrends sees evenly spaced pre-periods, which its linear-trend model assumes.
*
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/firstexp_windowed_nb2005.dta
* Output: 2. log/34_pretrends_power_nb2005.log
*         5. output/tables/tab_pretrends_power_nb2005.csv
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
log using "2. log/34_pretrends_power_nb2005.log", replace text

di as text "==== Roth (2022) pretrends power analysis — $S_DATE $S_TIME ===="

capture which pretrends
if _rc {
    di as error "pretrends not installed — net install pretrends, from(...)"
    log close
    exit 199
}
capture which eventstudyinteract
if _rc {
    di as error "eventstudyinteract not installed"
    log close
    exit 199
}

* ---- panel + windowed first-exposure cohort (same construction as the paper) ----
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

* always-treated (first exposure at or before the 2005 baseline wave) are not
* identified under this design and are dropped, exactly as elsewhere
drop if g_wave == 2

gen cohort = g_wave
replace cohort = . if g_wave == 0
gen byte never_treat = (g_wave == 0)
xtset village_code year_podes

gen rel_time = wave_num - cohort

* ---- UNBINNED leads so the pre-periods are evenly spaced ----
* pretrends models a LINEAR pre-trend across consecutive pre-periods; a binned
* endpoint ("<= -3") is not a single period and would misstate the spacing.
gen byte g_Tm3 = (rel_time == -3) & !never_treat
gen byte g_Tm2 = (rel_time == -2) & !never_treat
gen byte g_Tp0 = (rel_time ==  0) & !never_treat
gen byte g_Tp1 = (rel_time ==  1) & !never_treat
gen byte g_Tp2 = (rel_time ==  2) & !never_treat
gen byte g_Tp3 = (rel_time >=  3) & !never_treat & !missing(rel_time)

di as text ""
di as text "Event-time cell sizes (reference period is rel_time == -1):"
foreach v in g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3 {
    quietly count if `v' == 1
    di as text "  `v': " r(N)
}

* ---- postfile for the summary table ----
tempname pf
postfile `pf' str24 outcome str24 quantity double value ///
    using "3. temp/pretrends_power_nb2005.dta", replace

foreach y in conflict_any conflict_warga {

    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " Roth (2022) pretrends — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"

    capture noisily eventstudyinteract `y' g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3, ///
        cohort(cohort) control_cohort(never_treat) ///
        absorb(village_code year_podes) vce(cluster village_code)
    if _rc {
        di as error "  eventstudyinteract failed for `y' rc=" _rc
        continue
    }

    matrix b_iw = e(b_iw)
    matrix V_iw = e(V_iw)

    * pretrends expects the event-study vector with the reference period omitted
    * and the pre-periods FIRST. Our ordering is already Tm3, Tm2, Tp0..Tp3.
    local npre = 2

    di as text ""
    di as text "  event-study vector passed to pretrends (numpre = `npre'):"
    local nms "Tm3 Tm2 Tp0 Tp1 Tp2 Tp3"
    local i = 1
    foreach nm of local nms {
        di as text "    `nm' = " %9.5f b_iw[1,`i'] "   SE = " %8.5f sqrt(V_iw[`i',`i'])
        local ++i
    }

    * ---- (1) slope detectable with 50 percent power ----
    di as text ""
    di as text "  ---- (1) linear pre-trend slope with 50% power ----"
    capture noisily pretrends, power(0.50) numpre(`npre') b(b_iw) v(V_iw)
    if !_rc {
        local slope50 = r(slope)
        di as text "    RESULT `y' slope50 = " %9.6f `slope50'
        post `pf' ("`y'") ("slope_power50") (`slope50')

        * ---- (2) distortion from conditioning on passing, at that slope ----
        di as text ""
        di as text "  ---- (2) conditioning on passing the pre-test, at slope50 ----"
        capture noisily pretrends, slope(`slope50') numpre(`npre') b(b_iw) v(V_iw)
        if !_rc {
            di as text ""
            di as text "    -- returned results from pretrends slope() --"
            return list
            * Roth reports: power of the pre-test against this trend, the
            * probability of passing it, and the expected post-treatment
            * coefficients CONDITIONAL on having passed.
            capture confirm matrix r(results)
            if !_rc {
                matrix _pt = r(results)
                matrix list _pt
                * column 6 is meanAfterPretesting: the expected coefficient
                * CONDITIONAL on having passed the pre-test, when the true trend
                * is the slope the test detects only half the time. Row 4 is t=0.
                local bias0 = _pt[4,6]
                local bias1 = _pt[5,6]
                di as text "    RESULT `y' condbias_t0 = " %9.6f `bias0'
                di as text "    RESULT `y' condbias_t1 = " %9.6f `bias1'
                post `pf' ("`y'") ("condbias_t0") (`bias0')
                post `pf' ("`y'") ("condbias_t1") (`bias1')
                * observed t0 for the comparison the paper needs
                local obs0 = _pt[4,2]
                di as text "    RESULT `y' observed_t0 = " %9.6f `obs0'
                post `pf' ("`y'") ("observed_t0") (`obs0')
            }
            foreach s in Power BayesFactor LikelihoodRatio {
                capture confirm scalar r(`s')
                if !_rc {
                    di as text "    RESULT `y' `s' = " %9.6f r(`s')
                    post `pf' ("`y'") ("`s'") (r(`s'))
                }
            }
        }
    }
    else di as error "  pretrends power failed for `y' rc=" _rc
}

* ═══════════════════════════════════════════════════════════════════════════
* SAME ANALYSIS ON THE PRIMARY ESTIMATOR, CS(2021)   [added 2026-07-20]
* ═══════════════════════════════════════════════════════════════════════════
* csdid leaves the raw ATT(g,t) vector in e(b), but csdid_estat event stores the
* AGGREGATED event study in r(bb) / r(vv). Those are what pretrends needs, so the
* power analysis can be run on the estimator the paper actually calls primary.
* This also gives THREE evenly spaced pre-periods (Tm3, Tm2, Tm1) against the
* two the binned Sun-Abraham spec allows, so the linear-trend model is better
* supported here than in the SA version above.

global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

foreach y in conflict_any conflict_warga {

    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " Roth (2022) pretrends on CS(2021) — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"

    * [2026-09-12] DIPERBAIKI: ditambahkan long2, dan periode acuan dibuang.
    *
    * Tanpa long2, csdid memakai basis berjalan: untuk t < g, ATT(g,t) adalah
    * selisih t terhadap t-1. Agregat peristiwanya lalu berupa selisih ANTAR
    * PERIODE, bukan simpangan kumulatif dari basis. pretrends (Roth 2022)
    * memodelkan tren linear pada LINTASAN event study, yaitu -3s, -2s, -s pada
    * Tm3, Tm2, Tm1 terhadap basis. Memberi selisih pendek ke model itu salah
    * asup: di bawah tren linear sejati selisih pendek justru konstan sebesar s.
    * Bukti bahwa basisnya berjalan terlihat di log lama, yang memuat Tm1 sebagai
    * koefisien terestimasi padahal ia seharusnya periode acuan.
    *
    * long2 mengunci basis di g-1, sehingga lintasannya kumulatif dan Tm1 menjadi
    * acuan yang dinormalkan. Kolom acuan itu bervarians nol dan harus dibuang
    * sebelum diserahkan ke pretrends, yang mengharapkan acuannya sudah tidak ada
    * dan akan menemui kovarians singular kalau kolom itu ikut.
    set seed 42
    capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) ///
        gvar(g_wave) method(dripw) notyet long2
    if _rc {
        di as error "  csdid failed for `y' rc=" _rc
        continue
    }
    capture noisily csdid_estat event, window(-3 3)
    if _rc {
        di as error "  csdid_estat event failed rc=" _rc
        continue
    }

    matrix bcs_all = r(bb)
    matrix vcs_all = r(vv)
    local cnall : colnames bcs_all
    di as text "  CS event-study vector mentah: `cnall'"

    * buang kolom acuan: varians nol menandai periode yang dinormalkan
    local Kall = colsof(bcs_all)
    local kept ""
    forvalues j = 1/`Kall' {
        if vcs_all[`j',`j'] > 1e-20 local kept "`kept' `j'"
    }
    local first = 1
    foreach j of local kept {
        if `first' {
            matrix bcs = bcs_all[1,`j']
            local first = 0
        }
        else matrix bcs = bcs, bcs_all[1,`j']
    }
    local firstr = 1
    foreach i of local kept {
        local firstc = 1
        foreach j of local kept {
            if `firstc' {
                matrix _vrow = vcs_all[`i',`j']
                local firstc = 0
            }
            else matrix _vrow = _vrow, vcs_all[`i',`j']
        }
        if `firstr' {
            matrix vcs = _vrow
            local firstr = 0
        }
        else matrix vcs = vcs \ _vrow
    }
    capture matrix drop _vrow

    local Kcs = colsof(bcs)
    local cncs ""
    foreach j of local kept {
        local nm : word `j' of `cnall'
        local cncs "`cncs' `nm'"
    }
    matrix colnames bcs = `cncs'
    di as text "  CS event-study vector dipakai (K = `Kcs'): `cncs'"
    * Di bawah long2, csdid_estat event sudah MENGHILANGKAN periode acuan sendiri,
    * jadi tidak adanya kolom bervarians nol memang yang diharapkan. Yang harus
    * diperiksa adalah bahwa Tm1 benar-benar absen: kalau ia muncul, basisnya
    * berjalan dan lintasannya bukan simpangan kumulatif.
    if strpos(" `cncs' ", " Tm1 ") {
        di as error "  Tm1 masih ada: basis berjalan, long2 tidak berlaku. Hentikan."
        exit 459
    }
    di as text "  periode acuan absen seperti seharusnya (long2 aktif)." 

    * count pre-periods from the names rather than assuming
    local npre_cs = 0
    forvalues j = 1/`Kcs' {
        local nm : word `j' of `cncs'
        if strpos("`nm'", "m") local ++npre_cs
    }
    di as text "  detected numpre = `npre_cs'"

    di as text ""
    di as text "  ---- slope with 50% power (CS primary) ----"
    capture noisily pretrends, power(0.50) numpre(`npre_cs') b(bcs) v(vcs)
    if !_rc {
        local s50cs = r(slope)
        di as text "    RESULT CS `y' slope50 = " %9.6f `s50cs'
        post `pf' ("cs_`y'") ("slope_power50") (`s50cs')

        capture noisily pretrends, slope(`s50cs') numpre(`npre_cs') b(bcs) v(vcs)
        if !_rc {
            capture confirm matrix r(results)
            if !_rc {
                matrix ptcs = r(results)
                matrix list ptcs
                * first post-treatment row is numpre+2 (pre rows, then the
                * normalised reference row, then the post rows)
                local r0 = `npre_cs' + 2
                di as text "    RESULT CS `y' condbias_t0 = " %9.6f ptcs[`r0',6]
                di as text "    RESULT CS `y' observed_t0 = " %9.6f ptcs[`r0',2]
                post `pf' ("cs_`y'") ("condbias_t0") (ptcs[`r0',6])
                post `pf' ("cs_`y'") ("observed_t0") (ptcs[`r0',2])
            }
            capture post `pf' ("cs_`y'") ("Power") (r(Power))
        }
    }
    else di as error "  pretrends failed on CS for `y' rc=" _rc
}

postclose `pf'

preserve
    use "3. temp/pretrends_power_nb2005.dta", clear
    list, noobs clean
    export delimited using "5. output/tables/tab_pretrends_power_nb2005.csv", replace
    di as text "  Saved: 5. output/tables/tab_pretrends_power_nb2005.csv"
restore

di as text ""
di as text "34_pretrends_power_nb2005.do DONE $S_DATE $S_TIME"
log close
