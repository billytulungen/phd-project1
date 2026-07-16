********************************************************************************
* 08_snpk_analysis.do
* SNPK/NVMS companion analysis: kabupaten x year, 2005-2014, 18 coverage-
* constant provinces. Treatment = first exposure to MMI>=VI (absorbing),
* kabupaten-level (2003-vintage codes), from event dates. Outcomes: SNPK
* "Konflik Identitas" (communal analogue) and "Konflik Main Hakim Sendiri"
* (vigilante/mob justice) — independent newspaper-based source, tests both
* the direction of the main result AND the mechanism gradient (identitas down,
* main hakim sendiri up) at annual frequency with a multi-year pre-period.
*
* Padang (West Sumatra, 2009) is OUT of SNPK's pre-2012 coverage — this
* analysis cannot validate that specific episode; it validates OTHER
* earthquake-exposed kabupaten within the covered provinces and years.
*
* (Brace-free — stata-mcp mishandles foreach+nested-if.)
* Output: 2. log/08_snpk_analysis.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_snpk_analysis.log", replace text

di as text "==== SNPK companion analysis: kabupaten x year, 2005-2014 ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/snpk_panel_kab_2005_2014.csv", clear
gen byte d_konflik = (n_konflik_total > 0)
label var d_konflik "Any social conflict (Bazzi-Gudgeon 2021 definition: jenis_kek==Konflik, excl. domestic violence/crime/law enforcement)"
di as text "  N (kabupaten x year): " _N
di as text "  N kabupaten: "
quietly levelsof kab2003, local(kl)
di as text "  " `: word count `kl''

* ── Treatment: absorbing first exposure, drop always-treated (g_year<2005) ──
gen byte g_valid = !missing(g_year) & g_year >= 2005 & g_year <= 2014
gen g_use = g_year if g_valid
replace g_use = 0 if !g_valid
count if !missing(g_year) & g_year < 2005
di as text "  Kabupaten dropped (always-treated, first exposure pre-2005): " r(N)/10
drop if !missing(g_year) & g_year < 2005

gen byte D_treat = (year >= g_use & g_use > 0)
count if g_use > 0 & year == 2005
di as text "  Ever-treated kabupaten (in-window first exposure): " r(N)

di as text ""
di as text "  D_treat distribution by year:"
tab year D_treat

* ── Baseline means ──────────────────────────────────────────────────────────
quietly summarize d_identitas
di as text "  base d_identitas = " %6.4f r(mean)
quietly summarize d_mainhakim
di as text "  base d_mainhakim = " %6.4f r(mean)
quietly summarize d_konflik
di as text "  base d_konflik (Bazzi-Gudgeon def) = " %6.4f r(mean)
quietly summarize n_identitas
di as text "  mean n_identitas = " %6.3f r(mean)
quietly summarize n_mainhakim
di as text "  mean n_mainhakim = " %6.3f r(mean)

* ── TWFE (kab + year FE, cluster kabupaten) ──────────────────────────────────
di as text ""
di as text "==== TWFE: kabupaten + year FE, cluster kabupaten ===="
reghdfe d_identitas D_treat, absorb(kab2003 year) vce(cluster kab2003)
di as text "  [d_identitas] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe d_mainhakim D_treat, absorb(kab2003 year) vce(cluster kab2003)
di as text "  [d_mainhakim] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe n_identitas D_treat, absorb(kab2003 year) vce(cluster kab2003)
di as text "  [n_identitas] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe n_mainhakim D_treat, absorb(kab2003 year) vce(cluster kab2003)
di as text "  [n_mainhakim] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe d_konflik D_treat, absorb(kab2003 year) vce(cluster kab2003)
di as text "  [d_konflik, Bazzi-Gudgeon def] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

* ── csdid (heterogeneity-robust + pre-trends) ────────────────────────────────
di as text ""
di as text "==== csdid: d_identitas ===="
set seed 42
capture noisily csdid d_identitas, ivar(kab2003) time(year) gvar(g_use) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text ""
di as text "==== csdid: d_mainhakim ===="
set seed 42
capture noisily csdid d_mainhakim, ivar(kab2003) time(year) gvar(g_use) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text ""
di as text "==== csdid: d_konflik (Bazzi-Gudgeon 'any social conflict' definition) ===="
set seed 42
capture noisily csdid d_konflik, ivar(kab2003) time(year) gvar(g_use) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text ""
di as text "==== DONE $S_DATE $S_TIME ===="
log close
