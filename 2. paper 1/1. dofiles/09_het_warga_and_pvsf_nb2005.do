* [2026-07-28] ctrl_base -> kontrol BASELINE; data -> analysis_panel_nb2005.
* Lihat quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 09_het_warga_and_pvsf_nb2005.do
* Two theory-directed heterogeneity exercises, both on the ABSORBING windowed
* first-exposure treatment (D_treat), headline design (village + wave FE):
*
*  PART A  WARGA SALVAGE. The pooled CS/TWFE effect on the definition-stable
*          warga outcome is imprecise. Bellemare (2020, sec 6.3): an average null
*          can mask heterogeneity. We re-run the two surviving composite
*          moderators -- police monitoring (village cluster) and religious
*          polarization (kabupaten cluster) -- on conflict_warga, side by side
*          with conflict_any, to see whether the warga effect concentrates where
*          the mechanism binds.
*
*  PART B  POLARIZATION vs FRACTIONALIZATION (Esteban-Mayoral-Ray 2012). For a
*          PUBLIC prize (group dominance), conflict weights POLARIZATION above
*          FRACTIONALIZATION; both indices enter, P carries more weight. We
*          interact D_treat with ethnic/religious polarization AND
*          fractionalization (Bazzi All2000Kab; IPUMS 2000), separately and in a
*          religious horse-race. Kabupaten-clustered. Framing is RELATIVE weight,
*          not P-binds/F-null. This is a standalone test, NOT folded into the
*          5-moderator MHT family (would dilute the FDR correction).
*
* Moderators: 3. temp/polarization_kab.csv (kab = first 4 digits of id_parent_2003).
* Output: 5. output/tables/tab_het_warga_nb2005.tex
*         5. output/tables/tab_het_pvsf_nb2005.tex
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
log using "2. log/09_het_warga_and_pvsf_nb2005.log", replace text

di _dup(70) "="
di "09_het_warga_and_pvsf_nb2005.do  START  $S_DATE  $S_TIME"
di _dup(70) "="

* Controls (2026-07-17): pop/n_hh dropped; puskesmas -> binary pusk_avail. See session log.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* ── polarization/fractionalization moderators (kabupaten level) ────────────────
preserve
import delimited "3. temp/polarization_kab.csv", clear stringcols(1)
tempfile pol
save `pol'
restore

* ── panel + absorbing windowed first-exposure treatment (headline design) ──────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2                       // drop 2008 pilot cohort (as in headline)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

gen kab = substr(id_parent_2003,1,4)
merge m:1 kab using `pol', keep(master match) nogenerate
egen kabid = group(kab)                   // moderators vary at kabupaten level

* ── standardize moderators (mean zero, unit SD over non-missing) ───────────────
* [2026-09-11] MODERATOR DIGANTI KE NILAI BASELINE.
*
* Versi sebelumnya memakai L_police, yaitu pos polisi TER-LAG dan TIME-VARYING,
* sebagai moderator. Itu nilai PASCA-perlakuan, dan berkas saudara
* 09_mechanism_het_nb2005.do sudah mendokumentasikan serta memperbaiki cacat yang
* sama pada 2026-07-28: uji tahap-pertamanya membuktikan gempa MENGGERAKKAN
* variabel itu (police -0,0131, p=0,002). Moderator yang dipengaruhi perlakuan
* tidak bisa menjawab pertanyaan "apakah efeknya berbeda menurut kondisi AWAL",
* dan suplemen menyebutnya "pre-treatment village characteristic", yang tidak
* benar. Perbaikannya dilakukan di satu berkas dan tidak ikut ke berkas ini.
* Sekarang memakai b0_police, yaitu nilai PODES 2003 yang dicacah Agustus 2002,
* penamaan z_L_police dipertahankan supaya sisa berkas tidak perlu diubah.
capture confirm variable b0_police
if _rc {
    di as error "ERROR: b0_police tidak ada di panel; jalankan 00b lebih dulu."
    exit 111
}
quietly summarize b0_police
gen double z_L_police = (b0_police - r(mean))/r(sd)
di as text "  std b0_police (baseline 2002): mean=" %8.4f r(mean) " sd=" %8.4f r(sd) " N=" r(N)
foreach x in eth_polar00 eth_frac00 rel_polar00 rel_frac00 {
    quietly summarize `x'
    gen double z_`x' = (`x' - r(mean))/r(sd)
    di as text "  std `x': mean=" %8.4f r(mean) " sd=" %8.4f r(sd) " N=" r(N)
}

quietly summarize conflict_any
scalar bm_any = r(mean)
quietly summarize conflict_warga
scalar bm_warga = r(mean)
di as text "  baseline mean: any=" %6.4f bm_any "  warga=" %6.4f bm_warga

********************************************************************************
* PART A — WARGA SALVAGE
********************************************************************************
di _n _dup(70) "-"
di "PART A: warga salvage (police monitoring; religious polarization)"
di _dup(70) "-"

* police monitoring — village-clustered (matches paper col 1)
eststo wA_any_pol:   reghdfe conflict_any   c.D_treat##c.z_L_police $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
eststo wA_wrg_pol:   reghdfe conflict_warga c.D_treat##c.z_L_police $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
* religious polarization — kabupaten-clustered
eststo wA_any_rpol:  reghdfe conflict_any   c.D_treat##c.z_rel_polar00 $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)
eststo wA_wrg_rpol:  reghdfe conflict_warga c.D_treat##c.z_rel_polar00 $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)

foreach m in wA_any_pol wA_wrg_pol wA_any_rpol wA_wrg_rpol {
    estimates restore `m'
    local iv = cond(strpos("`m'","pol")>0 & strpos("`m'","rpol")==0, "c.D_treat#c.z_L_police", "c.D_treat#c.z_rel_polar00")
    local t = _b[`iv']/_se[`iv']
    di as text "  RESULT `m': main D_treat=" %8.4f _b[D_treat] " (" %6.4f _se[D_treat] ")" ///
        " | interaction=" %8.4f _b[`iv'] " (" %6.4f _se[`iv'] ") t=" %6.2f `t' ///
        " p=" %6.4f (2*ttail(e(df_r), abs(`t'))) " N=" e(N)
}

esttab wA_any_pol wA_wrg_pol wA_any_rpol wA_wrg_rpol ///
    using "5. output/tables/tab_het_warga_nb2005.tex", replace booktabs ///
    keep(D_treat c.D_treat#c.z_L_police c.D_treat#c.z_rel_polar00) ///
    order(D_treat c.D_treat#c.z_L_police c.D_treat#c.z_rel_polar00) ///
    coeflabels( ///
        D_treat                        "\$D_{\text{treat}}\$" ///
        "c.D_treat#c.z_L_police"       "\$D_{\text{treat}}\$ \$\times\$ Police (std.)" ///
        "c.D_treat#c.z_rel_polar00"    "\$D_{\text{treat}}\$ \$\times\$ Relig.\ polar.\ (std.)") ///
    b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R\$^2\$")) ///
    mgroups("Police (village cluster)" "Relig.\ polar.\ (kab.\ cluster)", ///
        pattern(1 0 1 0) prefix(\multicolumn{@span}{c}{) suffix(}) span ///
        erepeat(\cmidrule(lr){@span})) ///
    mtitles("Composite" "Warga" "Composite" "Warga") ///
    nonotes addnotes( ///
        "Standard errors in parentheses, clustered at village level (police) or" ///
        "kabupaten level (religious polarization). Absorbing windowed first-exposure" ///
        "treatment; village and wave fixed effects throughout. Controls are the 2002" ///
        "baseline covariates interacted with wave, not lagged covariates. Moderators" ///
        "are pre-determined and standardized to mean zero and unit standard deviation." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")
di as text "Saved: tab_het_warga_nb2005.tex"

********************************************************************************
* PART B — POLARIZATION vs FRACTIONALIZATION (Esteban-Mayoral-Ray 2012)
********************************************************************************
di _n _dup(70) "-"
di "PART B: polarization vs fractionalization (kabupaten-clustered)"
di _dup(70) "-"

eststo pf_ethP: reghdfe conflict_any c.D_treat##c.z_eth_polar00 $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)
eststo pf_ethF: reghdfe conflict_any c.D_treat##c.z_eth_frac00  $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)
eststo pf_relP: reghdfe conflict_any c.D_treat##c.z_rel_polar00 $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)
eststo pf_relF: reghdfe conflict_any c.D_treat##c.z_rel_frac00  $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)
* religious horse-race: polarization and fractionalization together
eststo pf_race: reghdfe conflict_any c.D_treat c.z_rel_polar00 c.z_rel_frac00 ///
    c.D_treat#c.z_rel_polar00 c.D_treat#c.z_rel_frac00 $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)

* explicit RESULT echo
estimates restore pf_ethP
di as text "  eth POLAR:  int=" %8.4f _b[c.D_treat#c.z_eth_polar00] " (" %6.4f _se[c.D_treat#c.z_eth_polar00] ") p=" %6.4f (2*ttail(e(df_r),abs(_b[c.D_treat#c.z_eth_polar00]/_se[c.D_treat#c.z_eth_polar00]))) " Nclust=" e(N_clust)
estimates restore pf_ethF
di as text "  eth FRAC:   int=" %8.4f _b[c.D_treat#c.z_eth_frac00]  " (" %6.4f _se[c.D_treat#c.z_eth_frac00]  ") p=" %6.4f (2*ttail(e(df_r),abs(_b[c.D_treat#c.z_eth_frac00]/_se[c.D_treat#c.z_eth_frac00]))) " Nclust=" e(N_clust)
estimates restore pf_relP
di as text "  rel POLAR:  int=" %8.4f _b[c.D_treat#c.z_rel_polar00] " (" %6.4f _se[c.D_treat#c.z_rel_polar00] ") p=" %6.4f (2*ttail(e(df_r),abs(_b[c.D_treat#c.z_rel_polar00]/_se[c.D_treat#c.z_rel_polar00]))) " Nclust=" e(N_clust)
estimates restore pf_relF
di as text "  rel FRAC:   int=" %8.4f _b[c.D_treat#c.z_rel_frac00]  " (" %6.4f _se[c.D_treat#c.z_rel_frac00]  ") p=" %6.4f (2*ttail(e(df_r),abs(_b[c.D_treat#c.z_rel_frac00]/_se[c.D_treat#c.z_rel_frac00]))) " Nclust=" e(N_clust)
estimates restore pf_race
di as text "  HORSE-RACE rel: polar int=" %8.4f _b[c.D_treat#c.z_rel_polar00] " (" %6.4f _se[c.D_treat#c.z_rel_polar00] ")" ///
    "  frac int=" %8.4f _b[c.D_treat#c.z_rel_frac00] " (" %6.4f _se[c.D_treat#c.z_rel_frac00] ") Nclust=" e(N_clust)

esttab pf_ethP pf_ethF pf_relP pf_relF pf_race ///
    using "5. output/tables/tab_het_pvsf_nb2005.tex", replace booktabs ///
    keep(D_treat c.D_treat#c.z_eth_polar00 c.D_treat#c.z_eth_frac00 ///
         c.D_treat#c.z_rel_polar00 c.D_treat#c.z_rel_frac00) ///
    order(D_treat c.D_treat#c.z_eth_polar00 c.D_treat#c.z_eth_frac00 ///
          c.D_treat#c.z_rel_polar00 c.D_treat#c.z_rel_frac00) ///
    coeflabels( ///
        D_treat                        "\$D_{\text{treat}}\$" ///
        "c.D_treat#c.z_eth_polar00"    "\$\times\$ Ethnic polarization (std.)" ///
        "c.D_treat#c.z_eth_frac00"     "\$\times\$ Ethnic fractionalization (std.)" ///
        "c.D_treat#c.z_rel_polar00"    "\$\times\$ Religious polarization (std.)" ///
        "c.D_treat#c.z_rel_frac00"     "\$\times\$ Religious fractionalization (std.)") ///
    b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(N N_clust r2_a, fmt(%9.0fc %9.0fc %9.3f) labels("Observations" "Kabupaten clusters" "Adj. R\$^2\$")) ///
    mtitles("Eth.\ P" "Eth.\ F" "Relig.\ P" "Relig.\ F" "Relig.\ race") ///
    nonotes addnotes( ///
        "Kabupaten-clustered standard errors in parentheses. Absorbing windowed" ///
        "first-exposure treatment; village and wave fixed effects throughout. Controls" ///
        "are the 2002 baseline covariates interacted with wave, not lagged covariates." ///
        "Moderators are pre-determined and standardized to mean zero and unit standard" ///
        "deviation." ///
        "Column 5 is a religious horse-race with polarization and fractionalization jointly." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")
di as text "Saved: tab_het_pvsf_nb2005.tex"

* ── de-escape esttab's underscore in the D_treat math label ($D\_{...}$ -> $D_{...}$)
*    \BS = literal backslash in filefilter's from(). filefilter needs a distinct
*    out-file, so we bounce through a tempfile and back (avoids the copy command).
foreach f in tab_het_warga_nb2005 tab_het_pvsf_nb2005 {
    tempfile t
    filefilter "5. output/tables/`f'.tex" "`t'", from("D\BS_{") to("D_{") replace
    filefilter "`t'" "5. output/tables/`f'.tex", from("D\BS_{") to("D_{") replace
    di as text "  de-escaped D_treat label in `f'.tex"
}

di _n "09_het_warga_and_pvsf_nb2005.do  DONE  $S_TIME"
log close
