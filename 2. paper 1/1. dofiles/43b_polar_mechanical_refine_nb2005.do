********************************************************************************
* 43b_polar_mechanical_refine_nb2005.do
*
* LANJUTAN 43. Do-file 43 memberi tiga hasil dan satu cacat.
*   Hasil : (i) premis keberatan mekanis TERBUKTI, konflik dasar naik 2,3 kali
*                dari tersil 1 ke tersil 3, korelasi kabupaten 0,368;
*           (ii) interaksi polarisasi turun dari -0.0175 ke -0.0070 (p=0.14)
*                setelah D_treat x kecenderungan konflik dasar dimasukkan;
*           (iii) Poisson FE tidak menolak proporsionalitas, tetapi kehilangan
*                85 persen sampel sehingga presisinya rendah.
*   Cacat : PART 4 di 43 memakai rata-rata dasar SELURUH desa dalam tersil
*           sebagai penyebut, padahal efek DiD diidentifikasi dari desa
*           TERPAPAR. Rasio tersil 3 keluar -1.28, mustahil untuk tafsiran
*           proporsional. Rasio itu tidak dapat dipakai dan diganti di sini.
*
* YANG DIKERJAKAN DI SINI
*   PART 1  Penyebut yang benar: rata-rata pra-perlakuan desa yang PERNAH
*           terpapar, per tersil polarisasi.
*   PART 2  Uji proporsional berdaya penuh: outcome dinormalkan tingkat konflik
*           dasar kabupaten (leave-one-out DAN versi never-treated saja).
*           Efek proporsional seragam => interaksi NOL, tanpa kehilangan sampel
*           seperti Poisson.
*   PART 3  Horse-race fleksibel: D_treat x dummy tersil basis (tanpa memaksa
*           linearitas dalam basis) + D_treat x polarisasi.
*   PART 4  Presisi: selang keyakinan Poisson dan korelasi basis-polarisasi
*           di dalam sampel estimasi.
*
* Output: 2. log/43b_polar_mechanical_refine_nb2005.log
*         5. output/polar_mechanical_refine.csv
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/43b_polar_mechanical_refine_nb2005.log", replace text

di _dup(78) "="
di "43b_polar_mechanical_refine_nb2005.do  START  $S_DATE  $S_TIME"
di _dup(78) "="

global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* ============================ SAMPEL: replika 09 =============================
preserve
import delimited "3. temp/polarization_kab.csv", clear stringcols(1)
tempfile pol
save `pol'
restore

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
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
gen byte ever_tr = (g_wave > 0)

gen kab = substr(id_parent_2003,1,4)
merge m:1 kab using `pol', keep(master match) nogenerate
egen kabid = group(kab)

quietly summarize rel_polar00
gen double z_rel_polar00 = (rel_polar00 - r(mean))/r(sd)

* rata-rata pra-perlakuan tingkat desa
gen double _pre_obs = conflict_any if D_treat == 0
bysort village_code: egen double pre_v = mean(_pre_obs)
drop _pre_obs

* tersil polarisasi di tingkat kabupaten
preserve
    bysort kab: keep if _n == 1
    keep kab rel_polar00
    quietly drop if missing(rel_polar00)
    xtile terc_k = rel_polar00, nq(3)
    tempfile terc
    quietly save `terc'
restore
merge m:1 kab using `terc', keepusing(terc_k) keep(master match) nogenerate

* basis kabupaten leave-one-out (seperti 43) dan versi never-treated saja
preserve
    quietly {
        bysort village_code: keep if _n == 1
        keep village_code kab pre_v ever_tr
        bysort kab: egen double spre = total(pre_v)
        bysort kab: egen long   nk   = count(pre_v)
        gen double base_loo = (spre - pre_v)/(nk - 1) if !missing(pre_v) & nk > 1
        replace   base_loo  = spre/nk                 if  missing(pre_v) & nk > 0
        gen double _pn = pre_v if ever_tr == 0
        bysort kab: egen double base_nt = mean(_pn)
        keep village_code base_loo base_nt
        tempfile bfile
        save `bfile'
    }
restore
merge m:1 village_code using `bfile', keep(master match) nogenerate

quietly summarize base_loo
gen double z_base = (base_loo - r(mean))/r(sd)

* ================= PART 1: penyebut yang benar (desa pernah terpapar) ========
di _n _dup(78) "-"
di "PART 1: konflik dasar per tersil, DESA YANG PERNAH TERPAPAR saja"
di _dup(78) "-"
di as text "  tersil   N desa terpapar   basis (pernah terpapar)   basis (semua desa)"
forvalues t = 1/3 {
    quietly {
        preserve
        keep if terc_k == `t'
        bysort village_code: keep if _n == 1
        summarize pre_v if ever_tr == 1
        local btr`t' = r(mean)
        local ntr`t' = r(N)
        summarize pre_v
        local ball`t' = r(mean)
        restore
    }
    di as text "    " %1.0f `t' "      " %9.0fc `ntr`t'' "              " ///
        %6.4f `btr`t'' "                " %6.4f `ball`t''
}

di as text ""
di as text "  efek D_treat per tersil dengan penyebut yang benar"
di as text "  tersil    efek D_treat        SE      basis terpapar   efek/basis"
forvalues t = 1/3 {
    quietly reghdfe conflict_any D_treat $ctrl_base if terc_k == `t', ///
        absorb(village_code wave_num) vce(cluster kabid)
    local eb`t' = _b[D_treat]
    local es`t' = _se[D_treat]
    local rr`t' = `eb`t''/`btr`t''
    di as text "    " %1.0f `t' "     " %9.4f `eb`t'' "     (" %6.4f `es`t'' ")   " ///
        %10.4f `btr`t'' "       " %7.3f `rr`t''
}
local rr31 = `rr3'/`rr1'
di as text "  rasio (efek/basis) tersil 3 / tersil 1 = " %6.3f `rr31'

* ============ PART 2: uji proporsional berdaya penuh (outcome dinormalkan) ===
di _n _dup(78) "-"
di "PART 2: outcome dinormalkan basis kabupaten. Proporsional seragam => nol"
di _dup(78) "-"

foreach v in loo nt {
    local lbl = cond("`v'"=="loo","leave-one-out semua desa","never-treated saja")
    quietly count if base_`v' >= 0.005 & !missing(base_`v')
    local nkeep = r(N)
    quietly count
    local ntot = r(N)
    di as text ""
    di as text "  basis = `lbl'   (obs dipakai " %9.0fc `nkeep' " dari " %9.0fc `ntot' ")"
    capture drop cnorm
    gen double cnorm = conflict_any/base_`v' if base_`v' >= 0.005 & !missing(base_`v')
    quietly reghdfe cnorm c.D_treat##c.z_rel_polar00 $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster kabid)
    local nb = _b[c.D_treat#c.z_rel_polar00]
    local ns = _se[c.D_treat#c.z_rel_polar00]
    local nt_ = `nb'/`ns'
    local np = 2*ttail(e(df_r), abs(`nt_'))
    di as text "    D_treat (efek proporsional dasar) = " %8.4f _b[D_treat] " (" %6.4f _se[D_treat] ")"
    di as text "    interaksi polarisasi              = " %8.4f `nb' " (" %6.4f `ns' ")" ///
        "  t = " %6.2f `nt_' "  p = " %6.4f `np'
    if "`v'" == "loo" {
        local norm_b = `nb'
        local norm_p = `np'
    }
    else {
        local normnt_b = `nb'
        local normnt_p = `np'
    }
}
capture drop cnorm

* ================ PART 3: horse-race fleksibel (dummy tersil basis) ==========
di _n _dup(78) "-"
di "PART 3: D_treat x dummy tersil basis (tanpa linearitas) + D_treat x polar"
di _dup(78) "-"
preserve
    quietly {
        bysort village_code: keep if _n == 1
        keep village_code base_loo
        drop if missing(base_loo)
        xtile bterc = base_loo, nq(3)
        keep village_code bterc
        tempfile bt
        save `bt'
    }
restore
merge m:1 village_code using `bt', keep(master match) nogenerate

quietly reghdfe conflict_any c.D_treat##c.z_rel_polar00 i.bterc#c.D_treat $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)
local f_b = _b[c.D_treat#c.z_rel_polar00]
local f_s = _se[c.D_treat#c.z_rel_polar00]
local f_t = `f_b'/`f_s'
local f_p = 2*ttail(e(df_r), abs(`f_t'))
di as text "  interaksi polarisasi = " %8.4f `f_b' " (" %6.4f `f_s' ")" ///
    "  t = " %6.2f `f_t' "  p = " %6.4f `f_p'
di as text "  N = " e(N)

* ==================== PART 4: presisi dan kolinearitas =======================
di _n _dup(78) "-"
di "PART 4: presisi Poisson dan korelasi basis-polarisasi di sampel estimasi"
di _dup(78) "-"
capture noisily quietly ppmlhdfe conflict_any c.D_treat##c.z_rel_polar00 $ctrl_base, ///
    absorb(village_code wave_num) cluster(kabid)
if _rc == 0 {
    local q_b = _b[c.D_treat#c.z_rel_polar00]
    local q_s = _se[c.D_treat#c.z_rel_polar00]
    local q_lo = `q_b' - 1.96*`q_s'
    local q_hi = `q_b' + 1.96*`q_s'
    di as text "  Poisson interaksi = " %8.4f `q_b' "  95% CI [" %7.4f `q_lo' ", " %7.4f `q_hi' "]"
    di as text "  D_treat Poisson   = " %8.4f _b[D_treat] ///
        "  => penurunan proporsional " %5.1f 100*(1-exp(_b[D_treat])) " persen"
    di as text "  Batas bawah CI setara tambahan " %5.1f 100*(1-exp(`q_lo')) ///
        " persen per SD; batas atas " %5.1f 100*(1-exp(`q_hi')) " persen."
    di as text "  Selebar ini artinya Poisson TIDAK MENOLAK proporsionalitas"
    di as text "  tetapi juga tidak menyingkirkan gradien proporsional besar."
}
else {
    local q_b = .
    local q_lo = .
    local q_hi = .
    di as error "  ppmlhdfe gagal, rc = " _rc
}

quietly correlate z_base z_rel_polar00
local corr_est = r(rho)
di as text "  korelasi (basis kabupaten, polarisasi) di sampel = " %6.3f `corr_est'

* ============================== ringkasan CSV ================================
preserve
    clear
    set obs 10
    gen str32 item = ""
    gen double value = .
    replace item = "base_treated_t1"     in 1
    replace value = `btr1'               in 1
    replace item = "base_treated_t3"     in 2
    replace value = `btr3'               in 2
    replace item = "ratio_effbase_t3_t1" in 3
    replace value = `rr31'               in 3
    replace item = "norm_loo_interaction" in 4
    replace value = `norm_b'             in 4
    replace item = "norm_loo_p"          in 5
    replace value = `norm_p'             in 5
    replace item = "norm_nt_interaction" in 6
    replace value = `normnt_b'           in 6
    replace item = "norm_nt_p"           in 7
    replace value = `normnt_p'           in 7
    replace item = "flex_interaction"    in 8
    replace value = `f_b'                in 8
    replace item = "flex_p"              in 9
    replace value = `f_p'                in 9
    replace item = "corr_base_polar"     in 10
    replace value = `corr_est'           in 10
    export delimited "5. output/polar_mechanical_refine.csv", replace
restore

di _n _dup(78) "="
di "43b_polar_mechanical_refine_nb2005.do  DONE  $S_DATE  $S_TIME"
di _dup(78) "="
log close
