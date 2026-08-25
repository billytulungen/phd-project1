********************************************************************************
* 09_mech_ctrlvars_firststage_nb2005.do
* Efek gempa pada variabel yang SELAMA INI dipakai sebagai kontrol.
*
* Berbeda dari 09_mech_firststage_nb2005.do, yang menguji variabel mekanisme
* bentukan (mech_*). Di sini outcome-nya adalah tujuh variabel $ctrl_base itu
* sendiri. Alasannya: uji tahap-pertama 2026-07-28 menunjukkan empat di antaranya
* DIGERAKKAN gempa, sehingga mengondisikan padanya adalah bad control. Responsnya
* bukan gangguan yang harus dibuang, melainkan hasil yang layak dilaporkan:
*   rekonstruksi (sekolah, jalan, listrik) NAIK; kehadiran polisi TURUN.
*
* Catatan: 09_mech_firststage_nb2005.do (4 Juli) sudah menuliskan di headernya
* "NO controls (ctrl_base contains lagged versions of these infrastructure vars)"
* -- masalahnya sudah dikenali di sisi mekanisme, tetapi tidak pernah dirambatkan
* ke persamaan utama. Do-file ini menutup celah itu dan mengekspor tabelnya.
*
* Kontrol memakai baseline 2002 x gelombang (pra-perlakuan), sehingga uji bad
* control tidak memperkenalkan bad control baru. Kontrol baseline untuk outcome
* itu sendiri dikeluarkan agar variabel tidak diregresikan pada dirinya sendiri.
*
* Input : 4. cleandata/analysis_panel_nb2005.dta
* Output: 5. output/tables/tab_mech_ctrlvars_nb2005.tex
********************************************************************************
version 19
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
log using "2. log/09_mech_ctrlvars_firststage_nb2005.log", replace text

di _dup(78) "="
di "09: gempa -> variabel kontrol (tahap pertama)   $S_DATE $S_TIME"
di _dup(78) "="

use "4. cleandata/analysis_panel_nb2005.dta", clear
di "  panel: N=" _N

* Panel analisis sengaja TIDAK membawa wave_num/g_wave/D_treat: do-file hilir
* membangunnya sendiri, dan kalau panel ikut membawanya `gen` gagal r(110).
* Jadi bangun di sini, sama persis seperti spesifikasi utama.
gen wave_num = .
forvalues i = 2/8 {
    local yr : word `=`i'-1' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if mi(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
qui count if D_treat == 1
di "  village-waves terpapar: " r(N)

local CTRL "n_schl_prm rd_asph any_hh_elec police pusk_avail internet dist_district_cap"

label var L_n_schl_prm        "Primary schools"
label var L_rd_asph           "Asphalt road"
label var L_any_hh_elec       "HH electricity"
label var L_police            "Police post"
label var L_pusk_avail        "Health centre"
label var L_internet          "Internet"
label var L_dist_district_cap "Dist. to capital"

di _newline "  " %-22s "outcome" %11s "b" %11s "SE" %9s "p" %14s "rata2 kontrol"
di "  " _dup(68) "-"

eststo clear
foreach v of local CTRL {
    * kontrol baseline x gelombang, KECUALI milik outcome ini sendiri
    local ctrl_y ""
    foreach c2 of local CTRL {
        if "`c2'" != "`v'" {
            forvalues w = 3/8 {
                local ctrl_y "`ctrl_y' bxw_`c2'_`w'"
            }
        }
    }
    eststo m_`v': reghdfe L_`v' D_treat `ctrl_y', ///
        absorb(village_code wave_num) vce(cluster village_code)
    qui summarize L_`v' if D_treat == 0
    estadd scalar basemean = r(mean)
    local b  = _b[D_treat]
    local se = _se[D_treat]
    local p  = 2*ttail(e(df_r), abs(`b'/`se'))
    di "  " %-22s "L_`v'" %11.5f `b' %11.5f `se' %9.4f `p' %14.4f r(mean)
}

esttab m_* using "5. output/tables/tab_mech_ctrlvars_nb2005.tex", replace ///
    booktabs label nomtitles ///
    keep(D_treat) b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(basemean N, fmt(%9.4f %9.0fc) ///
        labels("Untreated mean" "Observations")) ///
    nonotes addnotes( ///
        "Each column is a separate regression of a village characteristic on absorbing earthquake exposure." ///
        "All specifications include village and survey-wave fixed effects, plus baseline covariates" ///
        "(PODES 2003, enumerated August 2002) interacted with wave dummies; the baseline term for the" ///
        "dependent variable itself is excluded. Standard errors clustered at the village level." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")

capture confirm file "5. output/tables/tab_mech_ctrlvars_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tabel tidak terbentuk"
}
else {
    di _newline "  tabel terkonfirmasi: 5. output/tables/tab_mech_ctrlvars_nb2005.tex"
}

di _newline(2) "==== SELESAI  $S_TIME ===="
log close
