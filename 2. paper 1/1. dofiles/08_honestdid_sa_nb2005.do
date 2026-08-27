********************************************************************************
* 08_honestdid_sa_nb2005.do
* HonestDiD (Rambachan & Roth 2023) sensitivity on the WINDOW-ALIGNED
* Sun & Abraham event study — nb2005. Option-D safety net for the staggered result.
*
* Uses the SA IW event-study vector (clean e(b_iw)/e(V_iw)):
*   order = g_Tm3 g_Tm2 | g_Tp0 g_Tp1 g_Tp2 g_Tp3  -> numpre(2), numpost(4).
* Target of interest l_vec = Tp0 (immediate effect). RM (relative magnitudes)
* and SD (smoothness) restrictions. Both outcomes.
*
* Reports the "breakdown" M-bar: largest M at which the robust identified set
* still excludes 0.
* Output: 2. log/08_honestdid_sa_nb2005.log
*         5. output/figures/fig_honestdid_rm_sa_{warga,any}_nb2005.pdf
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
log using "2. log/08_honestdid_sa_nb2005.log", replace text

di as text "========================================================"
di as text " HonestDiD on Sun-Abraham (windowed) — nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

capture which honestdid
if _rc {
    di as error "honestdid not installed"
    exit 111
}
capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Missing windowed cohort — run 08_build_firstexp_windowed_nb2005.do"
    exit 601
}

* ── Build SA event-study sample (windowed first exposure) ────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
xtset village_code year_podes
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
gen cohort = g_wave
gen byte never_treat = missing(cohort)
drop if cohort == 2
gen rel_time = wave_num - cohort
gen byte g_Tm3 = (rel_time <= -3) & !never_treat & !missing(rel_time)
gen byte g_Tm2 = (rel_time == -2) & !never_treat
gen byte g_Tp0 = (rel_time == 0)  & !never_treat
gen byte g_Tp1 = (rel_time == 1)  & !never_treat
gen byte g_Tp2 = (rel_time == 2)  & !never_treat
gen byte g_Tp3 = (rel_time >= 3)  & !never_treat & !missing(rel_time)

* l_vec targeting Tp0 (post position 1 of 4) — must be a named matrix
matrix lvec = (1\0\0\0)

* ── HonestDiD per outcome ────────────────────────────────────────────────────
foreach y in conflict_warga conflict_any {
    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " HonestDiD — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"
    eventstudyinteract `y' g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3, ///
        cohort(cohort) control_cohort(never_treat) ///
        absorb(village_code year_podes) vce(cluster village_code)
    tempname bmat vmat
    matrix `bmat' = e(b_iw)
    matrix `vmat' = e(V_iw)
    di as text "  SA Tp0 (target) = " %8.4f `bmat'[1,3] "  SE=" %7.4f sqrt(`vmat'[3,3])

    * RM: relative magnitudes; target l_vec = Tp0 (post position 1 of 4)
    di as text ""
    di as text "  ── RM restriction (relative magnitudes), target Tp0 ──"
    capture noisily honestdid, numpre(2) b(`bmat') vcov(`vmat') ///
        l_vec(lvec) mvec(0(0.5)2) delta(rm)

    * DITAMBAHKAN 2026-08-27. Grid 0(0.5)2 terlalu kasar untuk menyatakan nilai
    * breakdown: pada Mbar=0.5 himpunan sudah memuat nol, sehingga breakdown
    * berada di suatu tempat di (0, 0.5) dan prosa lama keliru menyebut efeknya
    * bertahan sampai setengah deviasi pra-perlakuan. Grid halus di bawah ini
    * memberi angkanya, bukan sekadar batas atas.
    di as text "  ---- grid halus untuk nilai breakdown ----"
    capture noisily honestdid, numpre(2) b(`bmat') vcov(`vmat') ///
        l_vec(lvec) mvec(0(0.05)0.5) delta(rm)
    if _rc {
        di as error "  honestdid RM failed rc=" _rc
    }
    else {
        matrix HS = e(HonestDiD)
        matrix list HS
        capture coefplot e(HonestDiD), vertical yline(0, lcolor(red) lpattern(dash)) ///
            title("HonestDiD RM — SA Tp0, `y'") xtitle("Mbar") ytitle("Identified set")
        capture graph export "5. output/figures/fig_honestdid_rm_sa_`=cond("`y'"=="conflict_warga","warga","any")'_nb2005.pdf", replace
    }

    * SD: smoothness
    di as text ""
    di as text "  ── SD restriction (smoothness), target Tp0 ──"
    capture noisily honestdid, numpre(2) b(`bmat') vcov(`vmat') ///
        l_vec(lvec) mvec(0(0.005)0.03) delta(sd)
    if _rc {
        di as error "  honestdid SD failed rc=" _rc
    }
    else {
        matrix HS2 = e(HonestDiD)
        matrix list HS2
    }
}

di as text ""
di as text "========================================================"
di as text " INTERPRETATION: breakdown Mbar = largest M whose identified set"
di as text "   still EXCLUDES 0. Larger = more robust to pre-trend violations."
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
