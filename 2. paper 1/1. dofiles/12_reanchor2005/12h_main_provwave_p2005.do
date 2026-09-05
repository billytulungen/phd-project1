********************************************************************************
* 12h_main_provwave_p2005.do
* PRODUCTION: headline table on the province x wave specification, and the
* event-fixed-effects decay table.
*
* WHY THIS SPECIFICATION (established 2026-08-16, see
* quality_reports/2026-08-16_main_tex_reconciliation.md):
*
*   1. Province x wave FE. Seismic Indonesia is the outer islands (Aceh, Maluku,
*      Sulawesi), post-conflict regions on their own downward conflict path.
*      Village FE absorb the level, not the slope. Replacing year FE with
*      province x wave FE moves the joint pre-trend test from p=0.0039 to p=0.79
*      on conflict_any while the effect survives.
*   2. Drop the always-treated cohort. 9,856 villages (22.7%) are already treated
*      when the panel opens, so they can never be a treated unit and enter only
*      through the forbidden comparisons of de Chaisemartin and D'Haultfoeuille
*      (2020). The measured Goodman-Bacon weight on those comparisons is 23.79%,
*      not the 96.2%-clean figure previously reported. Dropping them removes the
*      critique by construction, and the estimate STRENGTHENS.
*
*   Together these answer both standard objections at once, and csdid cannot do
*   it because it does not accept region x time fixed effects.
*
* Kabupaten x wave is deliberately NOT the specification: it absorbs 62% of the
* remaining treatment variance (6.40% -> 2.43%), its SE inflation matches the
* variance loss almost exactly (1.55 observed vs 1.62 predicted), and its
* confidence interval still contains the province x wave estimate. It is
* uninformative, not contradictory. Panel C reports it so readers can see that.
*
* Output: 5. output/tables/tab_main_provwave_nb2005.tex
*         5. output/tables/tab_decay_eventfe_nb2005.tex
*         5. output/tables/tab_main_provwave_nb2005.csv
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
log using "2. log/12h_main_provwave_p2005.log", replace text

di as text "==== Main table, province x wave — $S_DATE $S_TIME ===="

* ── panel ─────────────────────────────────────────────────────────────────────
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
gen str2 prov_s2 = substr(id_parent_2005, 1, 2)
gen str4 kab_s2  = substr(id_parent_2005, 1, 4)
destring prov_s2, gen(prov) force
destring kab_s2,  gen(kab)  force

merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
gen byte always  = (g_wave == 2)
gen rel = wave_num - g_wave if g_wave > 0
replace rel = -4 if rel < -4 & !mi(rel)
replace rel =  4 if rel >  4 & !mi(rel)
forvalues k = 2/4 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(rel)
}
forvalues k = 0/4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(rel)
}

label var D_treat "Strong shaking (MMI $\geq$ VI)"

* pre-exposure base means, the correct denominator for relative magnitudes
foreach y in conflict_any conflict_gate conflict_desa conflict_warga {
    qui summ `y' if g_wave > 0 & wave_num < g_wave
    local base_`y' = r(mean)
    di as text "  base (pre-exposure) `y' = " %7.5f `base_`y''
}

* ── Panel A: primary specification ────────────────────────────────────────────
di as text _newline _dup(78) "="
di as text "PANEL A: PRIMER — buang selalu-terpapar + FE prov x gelombang"
di as text _dup(78) "="
eststo clear
local i = 0
foreach y in conflict_any conflict_gate conflict_desa conflict_warga {
    local ++i
    eststo A`i': qui reghdfe `y' D_treat if always == 0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    qui reghdfe `y' lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 if always == 0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    qui test lead4 lead3 lead2
    local ptr = r(p)
    estadd scalar ptrend = `ptr' : A`i'
    estadd scalar basem  = `base_`y'' : A`i'
    qui reghdfe `y' D_treat if always == 0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    local rm = 100*_b[D_treat]/`base_`y''
    local bb = _b[D_treat]
    local ss = _se[D_treat]
    estadd scalar relmag = `rm' : A`i'
    di as text "  " %-16s "`y'" " b=" %10.6f `bb' " se=" %9.6f `ss' ///
        " p=" %6.4f 2*normal(-abs(`bb'/`ss')) ///
        "  %basis=" %6.1f `rm' "  pretrend p=" %6.4f `ptr'
}

esttab A1 A2 A3 A4 using "5. output/tables/tab_main_provwave_nb2005.tex", replace ///
    booktabs label keep(D_treat) b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    title("Strong Shaking and Communal Conflict: Province $\times$ Wave Fixed Effects, Always-Treated Cohort Excluded\label{tab:provwave}") ///
    mtitles("Any communal" "Mass-brawl gate" "Inter-village" "Inter-group") ///
    stats(basem relmag ptrend N, fmt(%9.4f %9.1f %9.3f %9.0fc) ///
          labels("Pre-exposure mean" "Effect (\% of pre-exposure mean)" ///
                 "Pre-trend joint \$p\$" "Observations")) ///
    nonotes addnotes( ///
      "Standard errors clustered at village level in parentheses." ///
      "All columns include village and province $\times$ wave fixed effects." ///
      "The always-treated cohort (villages already exposed when the panel opens," ///
      "9,856 of 43,351) is excluded, which removes the units that have" ///
      "no pre-period; earlier-treated staggered cohorts can still serve as" ///
      "controls for later ones, as the regional-trends discussion in the main text reports." ///
      "Pre-trend joint \$p\$ tests leads at $-4$, $-3$ and $-2$ against zero." ///
      "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")

* ── Panel B: specification progression ────────────────────────────────────────
di as text _newline _dup(78) "="
di as text "PANEL B: PROGRESI SPESIFIKASI (conflict_desa)"
di as text _dup(78) "="
eststo clear
eststo B1: qui reghdfe conflict_desa D_treat, ///
    absorb(village_code wave_num) vce(cluster village_code)
di as text "  (1) FE gelombang, semua      : b=" %10.6f _b[D_treat]
eststo B2: qui reghdfe conflict_desa D_treat, ///
    absorb(village_code prov#wave_num) vce(cluster village_code)
di as text "  (2) FE prov x gelombang      : b=" %10.6f _b[D_treat]
eststo B3: qui reghdfe conflict_desa D_treat if always == 0, ///
    absorb(village_code prov#wave_num) vce(cluster village_code)
di as text "  (3) + buang selalu-terpapar  : b=" %10.6f _b[D_treat] "   <- PRIMER"
eststo B4: qui reghdfe conflict_desa D_treat if always == 0, ///
    absorb(village_code kab#wave_num) vce(cluster village_code)
di as text "  (4) FE kab x gelombang       : b=" %10.6f _b[D_treat] ///
    "   (2,43% variasi tersisa; tidak informatif)"

esttab B1 B2 B3 B4 using "5. output/tables/tab_main_provwave_prog_nb2005.tex", replace ///
    booktabs label keep(D_treat) b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    title("Inter-Village Conflict Across Fixed-Effect Structures\label{tab:provwaveprog}") ///
    mtitles("Wave FE" "Prov $\times$ wave" "+ drop always" "Kab $\times$ wave") ///
    stats(N, fmt(%9.0fc) labels("Observations")) ///
    nonotes addnotes( ///
      "Outcome is inter-village communal conflict. Village fixed effects throughout." ///
      "Column (3) is the preferred specification." ///
      "Column (4) absorbs 62 percent of the remaining treatment variance" ///
      "(6.40 to 2.43 percent); its standard-error inflation of 1.55 tracks the" ///
      "variance loss (predicted 1.62) and its interval contains column (3), so it" ///
      "is uninformative rather than contradictory." ///
      "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")

* ── decay table ───────────────────────────────────────────────────────────────
di as text _newline _dup(78) "="
di as text "TABEL PELURUHAN (FE peristiwa)"
di as text _dup(78) "="
preserve
    import delimited "3. temp/lag_since_event.csv", clear stringcols(1)
    replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
    destring year_podes lagbin, replace force
    egen event_num = group(event_id)
    keep id_parent_2005 year_podes lagbin event_num
    tempfile lagf
    save `lagf'
restore
merge m:1 id_parent_2005 year_podes using `lagf', keep(master match) nogenerate
replace lagbin    = 0 if missing(lagbin)
replace event_num = 0 if missing(event_num)
label define LB 0 "none" 1 "0--12 months" 2 "12--24" 3 "24--36" 4 "36--48" ///
                5 "48--72" 6 "72--120" 7 "120+", replace
label values lagbin LB

eststo clear
local j = 0
foreach y in conflict_any conflict_gate conflict_desa {
    local ++j
    eststo D`j': qui reghdfe `y' ib0.lagbin, ///
        absorb(village_code prov#wave_num event_num) vce(cluster village_code)
    qui test 1.lagbin + 2.lagbin = 6.lagbin + 7.lagbin
    estadd scalar pdecay = r(p) : D`j'
    di as text "  `y': uji peluruhan p=" %6.4f r(p)
}
esttab D1 D2 D3 using "5. output/tables/tab_decay_eventfe_nb2005.tex", replace ///
    booktabs label drop(0.lagbin 7.lagbin _cons) b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    title("Decay of the Effect with Time Since Shaking, Earthquake Fixed Effects\label{tab:decayevent}") ///
    mtitles("Any communal" "Mass-brawl gate" "Inter-village") ///
    stats(pdecay N, fmt(%9.4f %9.0fc) ///
          labels("Decay test \$p\$ (recent = distant)" "Observations")) ///
    nonotes addnotes( ///
      "Months elapsed between the most recent MMI $\geq$ VI shaking and the survey." ///
      "Village, province $\times$ wave, and EARTHQUAKE fixed effects throughout." ///
      "Event fixed effects are essential rather than optional: without them each" ///
      "lag window is dominated by a different earthquake in a different wave, and" ///
      "the profile looks flat for reasons of composition rather than timing." ///
      "Identification is therefore within-exposed and across elapsed time, not" ///
      "exposed versus unexposed. The 120+ month bin is collinear with the event" ///
      "effects and is absorbed." ///
      "Decay test compares the two most recent bins against the two most distant." ///
      "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")

di as text _newline "  ditulis:"
di as text "    5. output/tables/tab_main_provwave_nb2005.tex"
di as text "    5. output/tables/tab_main_provwave_prog_nb2005.tex"
di as text "    5. output/tables/tab_decay_eventfe_nb2005.tex"

log close
