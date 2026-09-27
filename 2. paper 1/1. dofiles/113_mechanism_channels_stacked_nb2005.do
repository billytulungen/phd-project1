********************************************************************************
* 113_mechanism_channels_stacked_nb2005.do   (baru, 2026-09-26)
* Uji mata rantai gempa -> saluran (Bellemare 2022, bab 2.5.4, tingkat kedua:
* "doing what one can do with the data at hand"). Setiap proksi saluran
* diperlakukan sebagai luaran dalam desain stacked naskah WD (tumpukan seperti
* 103: FE desa x tumpukan dan provinsi x gelombang x tumpukan), tanpa dan dengan
* riwayat pra-paparan proksi itu sendiri. Proksi TIDAK dipakai sebagai kontrol
* pada regresi konflik (mediator = bad control).
*   Cek guncangan : quake_self (desa melaporkan gempa; 2008+)
*   Pengawasan    : police (kantor/pos polisi), siskam_build (pos kamling;
*                   tidak ada 2011), n_linmas (anggota linmas)
*   Kontak        : rd_asph (jalan beraspal), n_worship (tempat ibadah)
*   Kerja sama    : gotong_any (ada gotong royong; tidak ada 2008)
*   Biaya peluang : agri_income (pertanian sumber penghasilan utama; tidak ada
*                   2011), n_tki (pekerja migran)
* Riwayat: biner -> pola lengkap nilai pra-paparan; hitungan -> kuintil rerata
* pra-paparan dalam tumpukan. Keduanya x tumpukan x gelombang.
* SE klaster kabupaten. Tanpa bintang.
* Output: 5. output/tables/tab_wd_channels_nb2005.tex,
*         2. log/113_mechanism_channels_stacked_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/113_mechanism_channels_stacked_nb2005.log", replace text

local BIN "quake_self police siskam_build rd_asph gotong_any agri_income"
local CNT "n_linmas n_worship n_tki"

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft quake_self siskam_build gotong_any agri_income n_linmas n_worship n_tki
tempfile mech
save `mech'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // always-treated: tanpa pra-periode
merge 1:1 id_parent_2005 year_podes using `mech', keep(master match)
count if _merge == 1
di as text "  RESULT panel tanpa baris mech = " r(N)
drop _merge
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama (sama dengan 103)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
keep village_code wave_num g_wave prov_g kab_g `BIN' `CNT'
tempfile base
save `base'

tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    gen byte post = (g_wave == `g' & wave_num >= `g')
    foreach v of local BIN {
        local sS ""
        forvalues w = 2/`=`g'-1' {
            gen _t = `v' if wave_num == `w'
            bysort village_code: egen _h`w' = max(_t)
            drop _t
            local sS "`sS' _h`w'"
        }
        egen h_`v' = group(`sS'), missing
        drop _h*
    }
    foreach v of local CNT {
        gen _t = `v' if wave_num < `g'
        bysort village_code: egen _m = mean(_t)
        xtile h_`v' = _m, nq(5)
        replace h_`v' = 0 if missing(h_`v')   // tanpa nilai pra-paparan
        drop _t _m
    }
    if `first' {
        save `stacks'
        local first = 0
    }
    else {
        append using `stacks'
        save `stacks', replace
    }
}
use `stacks', clear
egen sv  = group(stack village_code)
egen spw = group(stack prov_g wave_num)
count
di as text "  RESULT N stacked = " r(N)

tempname fh
do "1. dofiles/auxiliary/wd_tabfmt.do"
file open `fh' using "5. output/tables/tab_wd_channels_nb2005.tex", write replace text
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/113_mechanism_channels_stacked_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{llccccccc}" _n "\toprule" _n
file write `fh' " & & Predicted & Waves & Pre-exposure & \multicolumn{2}{c}{No history} & \multicolumn{2}{c}{Own history} \\" _n
file write `fh' "\cmidrule(lr){6-7}\cmidrule(lr){8-9}" _n
file write `fh' "Channel & Proxy & proxy, conflict & observed & mean & Estimate & \% of mean & Estimate & \% of mean \\" _n "\midrule" _n

local L_quake_self   "Shaking felt|Village reports an earthquake"
local L_police       "Monitoring|Police station in village"
local L_siskam_build "Monitoring|Community security post"
local L_n_linmas     "Monitoring|Civil-defence members (number)"
local L_rd_asph      "Contact|Paved main road"
local L_n_worship    "Contact|Places of worship (number)"
local L_gotong_any   "Cooperation|Any mutual-aid activity"
local L_agri_income  "Opportunity cost|Agriculture main income source"
local L_n_tki        "Opportunity cost|Migrant workers abroad (number)"
* Arah dugaan (Bagian 3): perubahan proksi bila saluran bekerja, lalu arah
* efeknya pada konflik. Pasifikasi: pengawasan naik, sarana kontak rusak,
* kerja sama naik -> konflik turun. Biaya peluang: mata pencaharian dan
* remitansi hilang -> konflik naik. Laporan gempa hanya cek guncangan.
local S_quake_self   "\(\uparrow\), n.a."
local S_police       "\(\uparrow\), \(\downarrow\)"
local S_siskam_build "\(\uparrow\), \(\downarrow\)"
local S_n_linmas     "\(\uparrow\), \(\downarrow\)"
local S_rd_asph      "\(\downarrow\), \(\downarrow\)"
local S_n_worship    "\(\downarrow\), \(\downarrow\)"
local S_gotong_any   "\(\uparrow\), \(\downarrow\)"
local S_agri_income  "\(\downarrow\), \(\uparrow\)"
local S_n_tki        "\(\downarrow\), \(\uparrow\)"

foreach v in quake_self police siskam_build n_linmas rd_asph n_worship gotong_any agri_income n_tki {
    quietly levelsof wave_num if !missing(`v')
    local nw : word count `r(levels)'
    quietly summarize `v' if post == 0 & g_wave == stack & wave_num < stack
    local mu = r(mean)
    quietly reghdfe `v' post, absorb(sv spw) vce(cluster kab_g)
    local b0 = _b[post]
    local s0 = _se[post]
    local n0 = e(N)
    egen _hw = group(stack h_`v' wave_num), missing
    quietly reghdfe `v' post, absorb(sv spw _hw) vce(cluster kab_g)
    local b1 = _b[post]
    local s1 = _se[post]
    drop _hw
    di as text "  RESULT chan `v' waves=`nw' premean=" %9.4f `mu' "  none=" %9.4f `b0' " (" %7.4f `s0' ") " %6.1f 100*`b0'/`mu' "%  hist=" %9.4f `b1' " (" %7.4f `s1' ") " %6.1f 100*`b1'/`mu' "%  N=" `n0'
    gettoken ch pr : L_`v', parse("|")
    local pr = subinstr("`pr'", "|", "", 1)
    wdnum `mu'
    local c1 "`r(s)'"
    wdnum `b0'
    local c2 "`r(s)'"
    wdnum 100*`b0'/`mu' 1
    local c3 "`r(s)'"
    wdnum `b1'
    local c4 "`r(s)'"
    wdnum 100*`b1'/`mu' 1
    local c5 "`r(s)'"
    wdse `s0'
    local c6 "`r(s)'"
    wdse `s1'
    local c7 "`r(s)'"
    file write `fh' "`ch' & `pr' & `S_`v'' & `nw' & `c1' & `c2' & `c3' & `c4' & `c5' \\" _n
    file write `fh' " & & & & & `c6' & & `c7' & \\" _n
}
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{9}{p{0.97\textwidth}}{\footnotesize Predicted: the change in the proxy if the channel of Section 3 operates, and the direction in which that channel moves conflict. The estimates are reduced-form responses of the proxies, not mediation estimates. Each row is a separate linear regression of the proxy on first exposure to MMI VI or above in the stacked design, with village-by-stack and province-by-wave-by-stack effects. Own history adds effects for the proxy's pre-exposure history by stack and wave: the full pattern of values for binary proxies and the quintile of the pre-exposure mean for counts. Pre-exposure mean among exposed villages. Standard errors clustered by district in parentheses. The earthquake report is asked from 2008; security posts and the main income source are not observed in 2011, and mutual aid not in 2008.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
log close
