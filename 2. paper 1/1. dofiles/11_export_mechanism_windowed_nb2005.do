* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 11_export_mechanism_windowed_nb2005.do
* Publication LaTeX table for the mechanism-discrimination result (nb2005,
* windowed absorbing first exposure): communal conflict vs theft vs robbery vs
* assault side by side. CS(2021) ATT + Pre_avg (Panel A) and Sun-Abraham Tp0
* (Panel B). Crime outcomes from 3. temp/mech_fresh_nb2005.csv. [2026-09-22]
* CSV itu kini memuat KETUJUH gelombang (2005-2024); catatan lama "5 waves:
* 2005/2008/2018/2021/2024" sudah tidak berlaku dan tabelnya dibangun ulang.
* Conflict from main panel (7 waves). No controls
* for crime (raw-PODES outcomes); conflict WITH standard controls to match the
* headline spec is reported in the main table — here conflict is run no-controls
* for apples-to-apples with crime outcomes.
* Output: 5. output/tables/tab_mechanism_crime_nb2005.tex (+ copy to 6. paper/tables/)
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
log using "2. log/11_export_mechanism_windowed_nb2005.log", replace text

import delimited "3. temp/mech_fresh_nb2005.csv", clear stringcols(1)
tempfile mech
save `mech'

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
merge m:1 id_parent_2003 year_podes using `mech', ///
    keepusing(crime_theft crime_robbery crime_assault) keep(master match) nogenerate

* SA constructs
gen cohort = g_wave
replace cohort = . if g_wave == 0
gen byte never_treat = (g_wave == 0)
gen rel_time = wave_num - cohort
gen byte g_Tm3 = (rel_time <= -3) & !never_treat & !missing(rel_time)
gen byte g_Tm2 = (rel_time == -2) & !never_treat
gen byte g_Tp0 = (rel_time == 0)  & !never_treat
gen byte g_Tp1 = (rel_time == 1)  & !never_treat
gen byte g_Tp2 = (rel_time == 2)  & !never_treat
gen byte g_Tp3 = (rel_time >= 3)  & !never_treat & !missing(rel_time)

gen g_wave_cs = g_wave

* ---- estimates per outcome ----
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
* Structural spec (6. paper/tables/tab_mechanism_crime_nb2005.tex): column (1)
* communal conflict is the MAIN specification and carries the baseline covariates
* (Controls: Yes); columns (2)-(4) crime outcomes are estimated WITHOUT controls
* (Controls: No) because lagged/baseline controls are unavailable for part of the
* 5-wave crime coverage window and including them would shorten the pre-period
* used for the pre-trend test. This mirrors the table's own "Controls" row, which
* previously did not match what this do-file actually ran (all four outcomes used
* the same control set) -- fixed here.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
foreach y in conflict_any crime_theft crime_robbery crime_assault {
    quietly summarize `y'
    local base_`y' = r(mean)
    if "`y'" == "conflict_any" local usectrl "$ctrl_base"
    else                       local usectrl ""
    set seed 42
    quietly csdid `y' `usectrl', ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet
    local N_`y' = e(N)
    quietly csdid_estat simple
    matrix S = r(table)
    local cs_b_`y'  = S[1,1]
    local cs_se_`y' = S[2,1]
    local cs_p_`y'  = S[4,1]
    quietly csdid_estat event
    matrix E = r(table)
    local pre_b_`y'  = E[1,1]
    local pre_p_`y'  = E[4,1]
    local post_b_`y' = E[1,2]
    local post_p_`y' = E[4,2]
    di as text "  [`y'] base=" %6.4f `base_`y'' "  CS=" %7.4f `cs_b_`y'' " (se " %6.4f `cs_se_`y'' ", p " %5.3f `cs_p_`y'' ")"
    di as text "         Pre=" %7.4f `pre_b_`y'' " (p " %4.2f `pre_p_`y'' ")  Post=" %7.4f `post_b_`y'' " (p " %4.2f `post_p_`y'' ")  N=" %9.0fc `N_`y''
}

* ── significance stars ────────────────────────────────────────────────────────
foreach y in conflict_any crime_theft crime_robbery crime_assault {
    if `cs_p_`y'' < 0.01       local star_`y' "***"
    else if `cs_p_`y'' < 0.05  local star_`y' "**"
    else if `cs_p_`y'' < 0.10  local star_`y' "*"
    else                       local star_`y' ""
}

* ── pre-format numbers ───────────────────────────────────────────────────────
* [2026-07-29 fix] `local x : di %fmt `y'' pada local KOSONG memicu
* "invalid %format" r(120) dan mematikan do-file SEBELUM tabel ditulis. Estimasi
* mana pun yang gagal di atas meninggalkan localnya kosong, jadi SETIAP local
* yang diformat harus dijaga -- bukan hanya base_ (percobaan pertama menjaga
* base_ saja dan tetap gagal: yang kosong ternyata pre_b_/pre_p_).
foreach y in conflict_any crime_theft crime_robbery crime_assault {
    * [2026-07-29] PENYEBAB SEBENARNYA: format `%+7.4f' / `%+6.3f'. Tanda `+'
    * adalah flag gaya C; Stata TIDAK menerimanya, sehingga `: di %+7.4f ...'
    * memicu "invalid %format" r(120) dan mematikan do-file sebelum tabel ditulis.
    * Nilai localnya sendiri baik-baik saja -- diagnostik membuktikan keenamnya
    * terisi. Dua tebakan sebelumnya (menjaga local kosong) salah sasaran.
    foreach v in cs_b cs_se pre_b pre_p base N {
        if "``v'_`y''" == "" local `v'_`y' = .
    }
    local fmt_cs_b_`y'  : di %7.4f `cs_b_`y''
    local fmt_cs_se_`y' : di %6.4f `cs_se_`y''
    local fmt_pre_b_`y' : di %6.3f `pre_b_`y''
    local fmt_pre_p_`y' : di %4.2f `pre_p_`y''
    local fmt_base_`y'  : di %5.3f `base_`y''
    local fmt_N_`y'      : di %9.0fc `N_`y''
}
local ctrl_conflict_any "Yes"
local ctrl_crime_theft "No"
local ctrl_crime_robbery "No"
local ctrl_crime_assault "No"

* ── LaTeX export ──────────────────────────────────────────────────────────────
* Structural spec: 6. paper/tables/tab_mechanism_crime_nb2005.tex. Communal
* conflict uses the full 7-wave panel; the three crime outcomes are only asked
* in PODES 2005/2008/2018/2021/2024 (5 waves; see header note above).
file open fh using "5. output/tables/tab_mechanism_crime_nb2005.tex", write replace
file write fh `"\begin{tabular}{lcccc}"' _n
file write fh `"\toprule"' _n
file write fh `" & Communal & Theft & Robbery & Assault \\"' _n
file write fh `" & conflict & & & \\"' _n
file write fh `" & (collective, & (individual, & (property, & (individual, \\"' _n
file write fh `" & violent) & economic) & violent) & violent) \\"' _n
file write fh `" & (1) & (2) & (3) & (4) \\"' _n
file write fh `"\midrule"' _n
file write fh `"CS(2021) overall ATT & \$`fmt_cs_b_conflict_any'^{`star_conflict_any'}\$ & \$`fmt_cs_b_crime_theft'^{`star_crime_theft'}\$ & \$`fmt_cs_b_crime_robbery'^{`star_crime_robbery'}\$ & \$`fmt_cs_b_crime_assault'^{`star_crime_assault'}\$ \\"' _n
file write fh `"                     & \$(`fmt_cs_se_conflict_any')\$      & \$(`fmt_cs_se_crime_theft')\$      & \$(`fmt_cs_se_crime_robbery')\$ & \$(`fmt_cs_se_crime_assault')\$ \\"' _n
file write fh `"Pre-trend Pre\_avg (\$p\$) & \$`fmt_pre_b_conflict_any'\$ (`fmt_pre_p_conflict_any') & \$`fmt_pre_b_crime_theft'\$ (`fmt_pre_p_crime_theft') & \$`fmt_pre_b_crime_robbery'\$ (`fmt_pre_p_crime_robbery') & \$`fmt_pre_b_crime_assault'\$ (`fmt_pre_p_crime_assault') \\"' _n
file write fh `"\midrule"' _n
file write fh `"Baseline mean        & `fmt_base_conflict_any' & `fmt_base_crime_theft' & `fmt_base_crime_robbery' & `fmt_base_crime_assault' \\"' _n
* [2026-09-22] Baris ini hardcode 5 untuk outcome kejahatan. Modulnya ternyata
* ada di KETUJUH gelombang; yang hilang dari ekstraksi kami, bukan dari survei.
file write fh `"Waves                & 7     & 7     & 7     & 7     \\"' _n
file write fh `"Observations         & `fmt_N_conflict_any' & `fmt_N_crime_theft' & `fmt_N_crime_robbery' & `fmt_N_crime_assault' \\"' _n
file write fh `"Controls             & `ctrl_conflict_any'   & `ctrl_crime_theft'    & `ctrl_crime_robbery'    & `ctrl_crime_assault'    \\"' _n
file write fh `"\bottomrule"' _n
file write fh `"\multicolumn{5}{p{0.92\textwidth}}{\footnotesize\textit{Notes:} Callaway--Sant'Anna"' _n
file write fh `" (doubly-robust, not-yet-treated control), window-aligned first exposure to MMI\$\geq\$VI,"' _n
file write fh `" nb2005 KRB Medium/High sample. Column (1) is the main specification (baseline-by-wave"' _n
file write fh `" controls; conditional parallel trends). Crime outcomes (PODES: any incident in"' _n
file write fh `" the past year) are available in all seven waves (2005--2024) and are"' _n
file write fh `" estimated without controls because lagged/baseline controls shorten the pre-period"' _n
file write fh `" available for the pre-trend test. SE clustered at village level."' _n
file write fh `" \$^{*}p<0.1\$, \$^{**}p<0.05\$, \$^{***}p<0.01\$.} \\"' _n
file write fh `"\end{tabular}"' _n
file close fh

* [2026-09-22] Salinan ke 6. paper/tables/ SEBELUMNYA TIDAK PERNAH DILAKUKAN,
* meski header berkas ini menjanjikannya sejak awal. Akibatnya tabel ini
* tertinggal di ekstraksi 5 gelombang (10 Sep) sementara naskah terus
* meng-input-nya. Sekarang otomatis.
copy "5. output/tables/tab_mechanism_crime_nb2005.tex" ///
     "6. paper/tables/tab_mechanism_crime_nb2005.tex", replace
di as result "  disalin ke 6. paper/tables/tab_mechanism_crime_nb2005.tex"

capture confirm file "5. output/tables/tab_mechanism_crime_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_mechanism_crime_nb2005.tex tidak terbentuk"
}
else {
    di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_mechanism_crime_nb2005.tex"
}

di as text "DONE $S_DATE $S_TIME"
log close
