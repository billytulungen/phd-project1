********************************************************************************
* 09_mechanism_het_nb2005.do
* Mechanism heterogeneity: interaction of the ABSORBING treatment (windowed
* first exposure, D_treat) with pre-treatment moderators, matching the paper's
* headline design (absorbing TWFE LPM, village + wave FE, cluster village).
* Channels: monitoring (police), contact disruption (road), state capacity (distance).
* Output: 5. output/tables/tab_mechanism_het_nb2005.tex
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
log using "2. log/09_mechanism_het_nb2005.log", replace text

di _dup(70) "="
di "09_mechanism_het_nb2005.do  START  $S_DATE  $S_TIME"
di "Mechanism heterogeneity (absorbing D_treat) -- nb2005 baseline"
di _dup(70) "="

* Baseline control set (matches headline absorbing spec; no L_mblphn)
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
* DIPERBAIKI 2026-07-28. Dua cacat sekaligus di versi lama:
*  (a) MODERATOR IKUT JADI KONTROL. Regresi memakai c.D_treat##c.z_L_police
*      sementara $ctrl_base memuat L_police, jadi variabel yang sama masuk dua
*      kali. Sama untuk rd_asph dan dist_district_cap.
*  (b) MODERATOR TERKONTAMINASI. z_L_police dan z_L_rd_asph dibangun dari nilai
*      PASCA-perlakuan, dan uji tahap-pertama membuktikan gempa menggerakkan
*      keduanya (police -0.0131 p=0.002; rd_asph +0.0379 p<0.001). Moderator yang
*      dipengaruhi perlakuan tidak bisa menjawab "apakah efeknya berbeda menurut
*      kondisi awal".
* Perbaikan: moderator dan kontrol sama-sama memakai nilai BASELINE 2002
* (pra-perlakuan), dan baseline milik moderator dikeluarkan dari vektor kontrol.
* Lihat quality_reports/2026-07-28_primary_spec_RESOLUTION.md.

use "4. cleandata/analysis_panel_nb2005.dta", clear

* Panel analisis sengaja TIDAK membawa wave_num/g_wave/D_treat (lihat 00b):
* do-file hilir membangunnya sendiri agar tidak bertabrakan r(110).
gen wave_num = .
forvalues i = 2/8 {
    local yr : word `=`i'-1' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if mi(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

drop if g_wave == 2                       // drop 2008 pilot cohort (as in headline)

local CTRL "any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap"

* ── Baseline mean ─────────────────────────────────────────────────────────────
summarize conflict_any
scalar baseline_mean = r(mean)
di "Baseline conflict mean: " baseline_mean "   N: " _N
* [2026-09-14] Catatan tabel dulu mengetik "2.6\%" secara tetap sementara nilai
* yang benar-benar dihitung di baris atas adalah 0.0279, yaitu 2.8 persen. Angka
* itu sekarang diambil dari scalar, jadi tidak bisa lagi menyimpang dari data.
local bmean_pct : di %3.1f 100*baseline_mean
di "Baseline conflict incidence untuk catatan tabel: `bmean_pct' persen"

* ── Standardize moderators, dari nilai BASELINE (pra-perlakuan) ───────────────
foreach v in police rd_asph dist_district_cap {
    quietly summarize b0_`v'
    gen z_L_`v' = (b0_`v' - r(mean)) / r(sd)
    label var z_L_`v' "Baseline `v', standardised"
    di "Standardized baseline `v': mean=" r(mean) " sd=" r(sd)
}

* ── Vektor kontrol per moderator: baseline x gelombang, KECUALI milik moderator
capture program drop _ctrlx
program define _ctrlx, rclass
    args own
    local CTRL "any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap"
    local out ""
    foreach c of local CTRL {
        if "`c'" != "`own'" {
            forvalues w = 3/8 {
                local out "`out' bxw_`c'_`w'"
            }
        }
    }
    return local ctrl "`out'"
end

* ── Column 1: Police presence x D_treat (monitoring channel) ──────────────────
di ""
di "--- COL 1: D_treat x z_L_police (monitoring/coordination) ---"
_ctrlx police
reghdfe conflict_any c.D_treat##c.z_L_police `r(ctrl)', ///
    absorb(village_code wave_num) vce(cluster village_code)
eststo het1
di "N col1: " e(N)
di "b(D_treat):     " _b[D_treat]   " SE=" _se[D_treat]
di "b(interact):    " _b[c.D_treat#c.z_L_police] " SE=" _se[c.D_treat#c.z_L_police] ///
   " t=" _b[c.D_treat#c.z_L_police]/_se[c.D_treat#c.z_L_police]

* ── Column 2: Road access x D_treat (contact disruption channel) ──────────────
di ""
di "--- COL 2: D_treat x z_L_rd_asph (contact disruption) ---"
_ctrlx rd_asph
reghdfe conflict_any c.D_treat##c.z_L_rd_asph `r(ctrl)', ///
    absorb(village_code wave_num) vce(cluster village_code)
eststo het2
di "N col2: " e(N)
di "b(D_treat):     " _b[D_treat]   " SE=" _se[D_treat]
di "b(interact):    " _b[c.D_treat#c.z_L_rd_asph] " SE=" _se[c.D_treat#c.z_L_rd_asph] ///
   " t=" _b[c.D_treat#c.z_L_rd_asph]/_se[c.D_treat#c.z_L_rd_asph]

* ── Column 3: Distance to capital x D_treat (state capacity channel) ──────────
di ""
di "--- COL 3: D_treat x z_L_dist_district_cap (state capacity / reach) ---"
_ctrlx dist_district_cap
reghdfe conflict_any c.D_treat##c.z_L_dist_district_cap `r(ctrl)', ///
    absorb(village_code wave_num) vce(cluster village_code)
eststo het3
di "N col3: " e(N)
di "b(D_treat):     " _b[D_treat]   " SE=" _se[D_treat]
di "b(interact):    " _b[c.D_treat#c.z_L_dist_district_cap] " SE=" _se[c.D_treat#c.z_L_dist_district_cap] ///
   " t=" _b[c.D_treat#c.z_L_dist_district_cap]/_se[c.D_treat#c.z_L_dist_district_cap]

* ── esttab to LaTeX ───────────────────────────────────────────────────────────
di ""
di "--- EXPORTING TABLE ---"
esttab het1 het2 het3 ///
    using "5. output/tables/tab_mechanism_het_nb2005.tex", ///
    replace booktabs ///
    keep(D_treat c.D_treat#c.z_L_police c.D_treat#c.z_L_rd_asph c.D_treat#c.z_L_dist_district_cap) ///
    order(D_treat c.D_treat#c.z_L_police c.D_treat#c.z_L_rd_asph c.D_treat#c.z_L_dist_district_cap) ///
    coeflabels( ///
        D_treat                             "\$D_{\text{treat}}\$" ///
        "c.D_treat#c.z_L_police"            "\$D_{\text{treat}}\$ \$\times\$ Police (std.)" ///
        "c.D_treat#c.z_L_rd_asph"           "\$D_{\text{treat}}\$ \$\times\$ Road access (std.)" ///
        "c.D_treat#c.z_L_dist_district_cap" "\$D_{\text{treat}}\$ \$\times\$ Dist. to capital (std.)") ///
    b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
    mtitles("Monitoring" "Contact disruption" "State capacity") ///
    nonotes addnotes( ///
        "Standard errors clustered at village level in parentheses." ///
        "Absorbing windowed first-exposure treatment; village and wave fixed effects" ///
        "throughout. Controls are the 2002 baseline covariates interacted with wave," ///
        "not lagged covariates, and each column omits the baseline level of its own" ///
        "moderator so that the same variable never enters twice. Moderators are the" ///
        "2002 baseline values, standardized to mean zero and unit standard deviation." ///
        "Baseline conflict incidence: `bmean_pct'\%." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")

di "Table saved to: 5. output/tables/tab_mechanism_het_nb2005.tex"
di ""
di "09_mechanism_het_nb2005.do  DONE  $S_TIME"
log close
