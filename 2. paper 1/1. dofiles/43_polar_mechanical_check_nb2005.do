********************************************************************************
* 43_polar_mechanical_check_nb2005.do
*
* PERTANYAAN. Tabel het_pvsf melaporkan interaksi D_treat x polarisasi agama
* sebesar -0.0175 (kolom 3). Bacaan mekanisme: guncangan memutus input kontak
* antar-kelompok, jadi efeknya paling dalam di mana kontestasi antar-kelompok
* hidup. TETAPI ada bacaan tandingan yang mekanis: kabupaten berpolarisasi
* tinggi punya tingkat konflik dasar lebih tinggi, sehingga di dalam LPM efek
* PROPORSIONAL yang seragam pun menghasilkan efek ABSOLUT lebih besar di sana.
* Gradien itu lalu bukan bukti mekanisme diferensial, melainkan artefak skala.
*
* UJI. Tiga lapis, dari deskriptif ke formal.
*   PART 1  Premis. Apakah konflik dasar memang naik dengan polarisasi agama?
*           Kalau tidak, keberatan ini gugur sejak awal.
*   PART 2  Horse-race. Tambahkan D_treat x (tingkat konflik dasar kabupaten,
*           leave-one-out) ke dalam spesifikasi. Kalau interaksi polarisasi
*           bertahan setelah kecenderungan dasar diserap, gradien bukan skala.
*           Versi kedua memakai rata-rata pra-perlakuan desa sendiri; ini
*           sengaja over-control karena membawa mean reversion, jadi dibaca
*           sebagai batas bawah.
*   PART 3  Uji formal proporsionalitas. Poisson FE (ppmlhdfe): koefisiennya
*           semi-elastisitas, sehingga efek proporsional seragam memberi
*           interaksi NOL secara konstruksi. Interaksi yang tetap negatif dan
*           signifikan di sini adalah bukti gradien diferensial sejati.
*   PART 4  Deskriptif pendukung: efek dan rasio efek/basis per tersil.
*
* TIDAK MENGUBAH apa pun. Semua keluaran memakai nama baru.
* Spesifikasi mengikuti 09_het_warga_and_pvsf_nb2005.do persis.
* Output: 2. log/43_polar_mechanical_check_nb2005.log
*         5. output/polar_mechanical_check.csv
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/43_polar_mechanical_check_nb2005.log", replace text

di _dup(78) "="
di "43_polar_mechanical_check_nb2005.do  START  $S_DATE  $S_TIME"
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

gen kab = substr(id_parent_2003,1,4)
merge m:1 kab using `pol', keep(master match) nogenerate
egen kabid = group(kab)

foreach x in rel_polar00 rel_frac00 eth_polar00 {
    quietly summarize `x'
    gen double z_`x' = (`x' - r(mean))/r(sd)
}

* ------- benchmark: replikasi persis kolom 3 tabel het_pvsf sebagai jangkar ---
di _n _dup(78) "-"
di "BENCHMARK: replikasi kolom 3 (harus -0.0175)"
di _dup(78) "-"
quietly reghdfe conflict_any c.D_treat##c.z_rel_polar00 $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)
local bench_b = _b[c.D_treat#c.z_rel_polar00]
local bench_s = _se[c.D_treat#c.z_rel_polar00]
di as text "  BENCHMARK interaksi = " %8.4f `bench_b' " (" %6.4f `bench_s' ")" ///
    "  D_treat = " %8.4f _b[D_treat] "  N = " e(N)

* ===================== PART 1: premis (konflik dasar vs polarisasi) ===========
di _n _dup(78) "-"
di "PART 1: apakah konflik dasar naik dengan polarisasi agama?"
di _dup(78) "-"

* rata-rata pra-perlakuan tingkat desa (D_treat==0 = belum/tidak pernah terpapar)
gen double _pre_obs = conflict_any if D_treat == 0
bysort village_code: egen double pre_v = mean(_pre_obs)
drop _pre_obs

* tersil polarisasi dihitung di tingkat kabupaten (bukan tertimbang jumlah desa)
preserve
    bysort kab: keep if _n == 1
    keep kab rel_polar00
    quietly drop if missing(rel_polar00)
    xtile terc_k = rel_polar00, nq(3)
    tempfile terc
    quietly save `terc'
restore
merge m:1 kab using `terc', keepusing(terc_k) keep(master match) nogenerate

di as text ""
di as text "  tersil polarisasi agama (kabupaten) x konflik dasar"
di as text "  tersil   N desa    mean rel_polar00   konflik dasar (pra)"
forvalues t = 1/3 {
    quietly {
        preserve
        keep if terc_k == `t'
        bysort village_code: keep if _n == 1
        count
        local nv`t' = r(N)
        summarize rel_polar00
        local mp`t' = r(mean)
        summarize pre_v
        local bs`t' = r(mean)
        restore
    }
    di as text "    " %1.0f `t' "    " %8.0fc `nv`t'' "        " %6.4f `mp`t'' "            " %6.4f `bs`t''
}
local ratio_basis = `bs3'/`bs1'
di as text "  rasio konflik dasar tersil 3 / tersil 1 = " %6.3f `ratio_basis'

* korelasi tingkat kabupaten
preserve
    quietly {
        bysort village_code: keep if _n == 1
        collapse (mean) pre_v rel_polar00, by(kab)
    }
    correlate pre_v rel_polar00
    local corr_kab = r(rho)
restore
di as text "  korelasi kabupaten (konflik dasar, polarisasi agama) = " %6.3f `corr_kab'

* ============ PART 2: horse-race melawan kecenderungan dasar ==================
di _n _dup(78) "-"
di "PART 2: interaksi polarisasi setelah menyerap kecenderungan konflik dasar"
di _dup(78) "-"

* (a) tingkat konflik dasar kabupaten, LEAVE-ONE-OUT (buang desa sendiri)
preserve
    quietly {
        bysort village_code: keep if _n == 1
        keep village_code kab pre_v
        bysort kab: egen double spre = total(pre_v)
        bysort kab: egen long   nk   = count(pre_v)
        gen double base_loo = (spre - pre_v)/(nk - 1) if !missing(pre_v) & nk > 1
        replace   base_loo  = spre/nk                 if  missing(pre_v) & nk > 0
        keep village_code base_loo
        tempfile loo
        save `loo'
    }
restore
merge m:1 village_code using `loo', keep(master match) nogenerate

quietly summarize base_loo
gen double z_base = (base_loo - r(mean))/r(sd)
quietly summarize pre_v
gen double z_prev = (pre_v - r(mean))/r(sd)

di as text ""
di as text "  (a) + D_treat x konflik dasar KABUPATEN (leave-one-out)"
reghdfe conflict_any c.D_treat##c.z_rel_polar00 c.D_treat#c.z_base $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)
local a_b = _b[c.D_treat#c.z_rel_polar00]
local a_s = _se[c.D_treat#c.z_rel_polar00]
local a_t = `a_b'/`a_s'
local a_p = 2*ttail(e(df_r), abs(`a_t'))
di as text "  HASIL (a): interaksi polarisasi = " %8.4f `a_b' " (" %6.4f `a_s' ")" ///
    "  t = " %6.2f `a_t' "  p = " %6.4f `a_p'
di as text "             interaksi basis      = " %8.4f _b[c.D_treat#c.z_base] ///
    " (" %6.4f _se[c.D_treat#c.z_base] ")"
di as text "             retensi vs benchmark = " %6.1f 100*`a_b'/`bench_b' " persen"

di as text ""
di as text "  (b) + D_treat x rata-rata pra-perlakuan DESA SENDIRI (over-control,"
di as text "      membawa mean reversion; dibaca sebagai batas bawah)"
reghdfe conflict_any c.D_treat##c.z_rel_polar00 c.D_treat#c.z_prev $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster kabid)
local b_b = _b[c.D_treat#c.z_rel_polar00]
local b_s = _se[c.D_treat#c.z_rel_polar00]
local b_t = `b_b'/`b_s'
local b_p = 2*ttail(e(df_r), abs(`b_t'))
di as text "  HASIL (b): interaksi polarisasi = " %8.4f `b_b' " (" %6.4f `b_s' ")" ///
    "  t = " %6.2f `b_t' "  p = " %6.4f `b_p'
di as text "             interaksi basis      = " %8.4f _b[c.D_treat#c.z_prev] ///
    " (" %6.4f _se[c.D_treat#c.z_prev] ")"
di as text "             retensi vs benchmark = " %6.1f 100*`b_b'/`bench_b' " persen"

* ================ PART 3: uji formal proporsionalitas (Poisson FE) ===========
di _n _dup(78) "-"
di "PART 3: Poisson FE. Efek proporsional seragam => interaksi NOL by construction"
di _dup(78) "-"

local p_b = .
local p_s = .
local p_p = .
capture noisily ppmlhdfe conflict_any c.D_treat##c.z_rel_polar00 $ctrl_base, ///
    absorb(village_code wave_num) cluster(kabid)
if _rc == 0 {
    local p_b = _b[c.D_treat#c.z_rel_polar00]
    local p_s = _se[c.D_treat#c.z_rel_polar00]
    local p_z = `p_b'/`p_s'
    local p_p = 2*normal(-abs(`p_z'))
    di as text ""
    di as text "  HASIL Poisson: D_treat            = " %8.4f _b[D_treat] " (" %6.4f _se[D_treat] ")"
    di as text "                 interaksi polar    = " %8.4f `p_b' " (" %6.4f `p_s' ")" ///
        "  z = " %6.2f `p_z' "  p = " %6.4f `p_p'
    di as text "                 N = " e(N)
    di as text "  Tafsir: koefisien Poisson = perubahan proporsional. Interaksi negatif"
    di as text "          signifikan berarti penurunan PERSENTASE pun lebih besar di"
    di as text "          kabupaten berpolarisasi tinggi, jadi bukan artefak skala."
}
else {
    di as error "  ppmlhdfe gagal, rc = " _rc
}

* ==================== PART 4: efek dan rasio per tersil =======================
di _n _dup(78) "-"
di "PART 4: efek D_treat per tersil polarisasi, dengan rasio terhadap basis"
di _dup(78) "-"
di as text "  tersil    efek D_treat        SE       basis      efek/basis"
forvalues t = 1/3 {
    quietly reghdfe conflict_any D_treat $ctrl_base if terc_k == `t', ///
        absorb(village_code wave_num) vce(cluster kabid)
    local eb`t' = _b[D_treat]
    local es`t' = _se[D_treat]
    local rr`t' = `eb`t''/`bs`t''
    di as text "    " %1.0f `t' "     " %9.4f `eb`t'' "     (" %6.4f `es`t'' ")   " ///
        %6.4f `bs`t'' "     " %7.3f `rr`t''
}
di as text ""
di as text "  Kalau rasio efek/basis DATAR lintas tersil, gradien absolut mekanis."
di as text "  Kalau rasio MENAJAM, gradien mencerminkan mekanisme diferensial."
local rr_ratio = `rr3'/`rr1'
di as text "  rasio (efek/basis) tersil 3 / tersil 1 = " %6.3f `rr_ratio'

* ============================== ringkasan CSV ================================
preserve
    clear
    set obs 1
    gen str32 item = "benchmark_interaction"
    gen double value = `bench_b'
    set obs 12
    replace item = "benchmark_se"          in 2
    replace value = `bench_s'              in 2
    replace item = "base_conflict_t1"      in 3
    replace value = `bs1'                  in 3
    replace item = "base_conflict_t3"      in 4
    replace value = `bs3'                  in 4
    replace item = "corr_kab_base_polar"   in 5
    replace value = `corr_kab'             in 5
    replace item = "loo_interaction"       in 6
    replace value = `a_b'                  in 6
    replace item = "loo_p"                 in 7
    replace value = `a_p'                  in 7
    replace item = "ownpre_interaction"    in 8
    replace value = `b_b'                  in 8
    replace item = "ownpre_p"              in 9
    replace value = `b_p'                  in 9
    replace item = "poisson_interaction"   in 10
    replace value = `p_b'                  in 10
    replace item = "poisson_p"             in 11
    replace value = `p_p'                  in 11
    replace item = "ratio_effbase_t3_t1"   in 12
    replace value = `rr_ratio'             in 12
    export delimited "5. output/polar_mechanical_check.csv", replace
restore

di _n _dup(78) "="
di "43_polar_mechanical_check_nb2005.do  DONE  $S_DATE  $S_TIME"
di _dup(78) "="
log close
