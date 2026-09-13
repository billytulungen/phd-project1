********************************************************************************
* 22_local_matched_nb2005.do
* Mean-reversion / geographic-selection robustness (referee main54, blocker #3).
* The local effect could reflect mean reversion if treated (MMI>=VI) villages
* differ from felt-controls (MMI[4,6)) on PRE-treatment conflict or geography.
* We therefore EXACT-MATCH, within each earthquake, treated to felt-controls on:
*   (i)  last-pre-wave conflict (rel=-1),
*   (ii) the full pre-conflict path (any conflict at rel<0),
*   (iii) coarsened geography (population tercile, paved road, police post),
* keeping only cells (earthquake x pre-conflict-pattern x geography) that contain
* BOTH a treated and a control village (common support). This is a SAMPLE
* RESTRICTION for balance on observables, not a within-cell weighting; with ~99%
* retention its bite is small, so we ALSO split by pre-conflict path to see where
* the effect lives. We re-estimate the local DiD on the matched sample and,
* separately, on a NARROW MMI band (treated [6,7) vs control [5,6)), and bootstrap
* the event-specific effects at the earthquake level.
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/local_control_stacks.csv
* Output: 2. log/22_local_matched_nb2005.log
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
log using "2. log/22_local_matched_nb2005.log", replace text

di as text "==== Local matched (mean-reversion robustness) — $S_DATE $S_TIME ===="

* stack membership + continuous MMI
import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated mmi
tempfile mem
save `mem'

* outcomes + baseline covariates panel (in-sample)
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num conflict_any conflict_warga pop rd_asph police dist_district_cap
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
* [2026-09-11] Populasi dasar 2005, DIHITUNG SEBELUM JENDELA DIPOTONG.
*
* BPS berhenti menyebarkan populasi desa sesudah PODES 2011, jadi `pop` kosong
* secara struktural dari 2014. Untuk gempa dengan e_onset >= 6, rel = -1 jatuh di
* 2014 atau sesudahnya, sehingga base_pop kosong, pop_t kosong, `egen group()`
* mengembalikan mcell KOSONG, dan `bysort mcell` memperlakukan SELURUH baris
* ber-mcell-kosong sebagai SATU kelompok. Tiap desa di kohort 2018, 2021, dan
* 2024 lalu otomatis "lolos common support" tanpa pernah dipadankan.
*
* Nilai ini WAJIB dihitung sebelum `keep if inrange(rel, ...)`: sesudah jendela
* dipotong, gelombang 2005 sudah tidak ada lagi untuk kohort akhir dan cacatnya
* terulang. Dikunci ke village_code karena populasi atribut desa, bukan gempa.
gen double _p05 = pop if wave_num == 2
bysort village_code: egen base_pop05 = max(_p05)
drop _p05

keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
gen byte D = treated * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
gen str4 kabu = substr(id_parent_2003, 1, 4)
egen kab_id = group(kabu)

* ---- pre-treatment characteristics (broadcast within stack x village) ----
gen _pc1 = conflict_any if rel == -1
bysort sv: egen pre_conf_m1 = mean(_pc1)
gen _prefl = conflict_any if rel < 0
bysort sv: egen ever_pre = max(_prefl)
replace ever_pre = 0 if missing(ever_pre)
foreach c in pop rd_asph police dist_district_cap {
    gen _b`c' = `c' if rel == -1
    bysort sv: egen base_`c' = mean(_b`c')
}
* villages lacking a rel==-1 observation cannot be matched on pre-conflict; drop
drop if missing(pre_conf_m1)

* coarsen geography on the village level (one row per village at rel==-1)
gen byte isbase = (rel == -1)
xtile _pt = base_pop05 if isbase, nq(3)
bysort sv: egen pop_t = max(_pt)
qui count if missing(pop_t)
di as text "  desa-gempa tanpa tercile populasi = " r(N) "  (harus 0)"
assert r(N) == 0
gen byte road_b = (base_rd_asph > 0) if !missing(base_rd_asph)
gen byte pol_b  = (base_police > 0) if !missing(base_police)
xtile _dt = base_dist_district_cap if isbase, nq(3)
bysort sv: egen dist_t = max(_dt)

* ---- matching cell: earthquake x pre-conflict pattern x coarse geography ----
egen mcell = group(stack_id pre_conf_m1 ever_pre pop_t road_b pol_b)
* common support: cell must contain at least one treated AND one control (pre)
bysort mcell: egen has_t = max(treated == 1)
bysort mcell: egen has_c = max(treated == 0)
gen byte matched = (has_t == 1 & has_c == 1)
qui count if missing(mcell)
di as text "  baris sel kosong (mcell) = " r(N)
replace matched = 0 if missing(mcell)

* [2026-09-13] PENJAGA SEL KOSONG. `egen group()` mengembalikan MISSING kalau
* salah satu komponen kosong, dan `bysort` lalu memperlakukan SELURUH baris
* ber-sel-kosong sebagai SATU kelompok lintas gempa, yang otomatis memuat
* treated dan kontrol sehingga lolos common support tanpa pernah dipadankan.
* Asersi pop_t hanya menutup populasi; road_b dan pol_b didefinisikan
* `if !missing(...)` sehingga tetap bisa kosong. Ini menutup sisanya.

count if treated == 1 & post == 0
local ntreat_all = r(N)
count if treated == 1 & post == 0 & matched == 1
local ntreat_m = r(N)
di as text ""
di as text "  treated pre-cells: all=`ntreat_all'  on common support=`ntreat_m'"
quietly levelsof stack_id if matched == 1, local(msids)
local n_matched_events : word count `msids'
di as text "  earthquakes with matched support = `n_matched_events'"

* =====================================================================
di as text ""
di as text "==== (A) MATCHED local DiD (exact match on pre-conflict + geography) ===="
foreach y in conflict_any conflict_warga {
    reghdfe `y' D if matched == 1, absorb(sv sw) vce(cluster village_code)
    local pv = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    di as text "  `y' [matched, vclust]: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f `pv' " N=" e(N)
    reghdfe `y' D if matched == 1, absorb(sv sw) vce(cluster stack_id)
    local b_matched_e_`y'  = _b[D]
    local se_matched_e_`y' = _se[D]
    local p_matched_e_`y'  = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
    di as text "  `y' [matched, eclust]: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f `p_matched_e_`y'' " nclust=" e(N_clust)
}

di as text ""
di as text "  -- matched split by pre-conflict path (reversion can/cannot operate) --"
foreach g in 0 1 {
    count if matched==1 & ever_pre==`g' & treated==1 & post==0
    local ng = r(N)
    capture reghdfe conflict_any D if matched==1 & ever_pre==`g', absorb(sv sw) vce(cluster village_code)
    if !_rc {
        local pv = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
        di as text "  conflict_any [matched, ever_pre==`g']: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f `pv' "  treated-pre-cells=`ng'  N=" e(N)
    }
}

* =====================================================================
di as text ""
di as text "==== (B) NARROW MMI band: treated [6,7) vs control [5,6), matched ===="
gen byte narrow = (matched == 1) & ( (treated==1 & mmi>=6 & mmi<7) | (treated==0 & mmi>=5 & mmi<6) )
* re-impose common support within the narrow band
bysort mcell: egen nb_t = max(narrow==1 & treated==1)
bysort mcell: egen nb_c = max(narrow==1 & treated==0)
replace narrow = 0 if !(nb_t==1 & nb_c==1)
count if narrow==1 & treated==1 & post==0
di as text "  narrow-band treated pre-cells = " r(N)
foreach y in conflict_any conflict_warga {
    capture reghdfe `y' D if narrow == 1, absorb(sv sw) vce(cluster village_code)
    if !_rc {
        local pv = 2*ttail(e(df_r), abs(_b[D]/_se[D]))
        di as text "  `y' [narrow, vclust]: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f `pv' " N=" e(N)
    }
}

* =====================================================================
di as text ""
di as text "==== (C) event-specific on MATCHED sample + earthquake-level bootstrap ===="
tempname EB
postfile `EB' double b_event double n_treat double stackid using "3. temp/local_matched_event.dta", replace
levelsof stack_id if matched==1, local(slist)
foreach s of local slist {
    quietly count if stack_id==`s' & treated==1 & post==0 & matched==1
    local nt = r(N)
    if `nt' >= 5 {
        capture reghdfe conflict_any D if stack_id==`s' & matched==1, absorb(village_code wave_num) vce(cluster village_code)
        if !_rc post `EB' (_b[D]) (`nt') (`s')
    }
}
postclose `EB'

use "3. temp/local_matched_event.dta", clear
count
local nev = r(N)
* treated-village-weighted mean of matched event effects
quietly summ b_event [aw=n_treat]
local theta = r(mean)
di as text "  matched events with >=5 treated = `nev'  treated-wtd mean=" %8.4f `theta'
* earthquake-level block bootstrap (reload each draw; no nested preserve)
tempfile evfile
save `evfile'
set seed 42
tempfile bd
postfile bpf double tb using `bd', replace
forvalues r = 1/9999 {
    use `evfile', clear
    bsample
    quietly summ b_event [aw=n_treat]
    post bpf (r(mean))
}
postclose bpf
use `bd', clear
quietly summ tb
local seb = r(sd)
_pctile tb, p(2.5 97.5)
local lo = r(r1)
local hi = r(r2)
quietly count if tb >= 0
local pg = r(N)/9999
quietly count if tb <= 0
local pl = r(N)/9999
local pv = 2*min(`pg', `pl')
if `pv' > 1 local pv = 1
di as text "  RESULT matched_boot: theta=" %8.4f `theta' "  SE=" %7.4f `seb' ///
    "  95% CI [" %7.4f `lo' ", " %7.4f `hi' "]  p=" %6.4f `pv'

* ================================================================
* Contribution to tab_event_inference_nb2005.tex, Panel B rows 9-10 (added
* 2026-07-28). Row 9 is the composite (conflict_any) matched, earthquake-
* clustered pooled estimate from part (A) above; row 10 is the matched
* treated-village-weighted bootstrap from part (C) above. Assembled by
* 20_event_bootstrap_nb2005.do (master step B2b.5); see that file's tail
* for the esttab/file-write export code.
* ================================================================
preserve
    clear
    set obs 2
    gen byte roworder = .
    gen str48 rowlabel = ""
    gen double estimate = .
    gen double se = .
    gen double cilo = .
    gen double cihi = .
    gen double p = .
    gen double events = .

    replace roworder = 9 in 1
    replace rowlabel  = "Matched pooled (earthquake clustered)" in 1
    replace estimate  = `b_matched_e_conflict_any' in 1
    replace se        = `se_matched_e_conflict_any' in 1
    replace p         = `p_matched_e_conflict_any' in 1
    replace events    = `n_matched_events' in 1

    replace roworder = 10 in 2
    replace rowlabel  = "Matched treated-village-weighted (event boot.)" in 2
    replace estimate  = `theta' in 2
    replace se        = `seb' in 2
    replace cilo       = `lo' in 2
    replace cihi       = `hi' in 2
    replace p         = `pv' in 2
    replace events    = `nev' in 2

    save "3. temp/tab_evinf_panelB_matched.dta", replace
    di as text "  Saved: 3. temp/tab_evinf_panelB_matched.dta (2 rows)"
restore

di as text "22_local_matched_nb2005.do DONE $S_DATE $S_TIME"
log close
