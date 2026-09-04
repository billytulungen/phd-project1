********************************************************************************
* diag_event_audit_insample_nb2005.do
* Provenance for the in-sample figures quoted in the tab_event_audit note.
*
* Created 2026-07-19. The note states "(e.g. 439 of Padang's 852 are in-sample)"
* and "3,502 staggered-treated villages in-sample", but no do-file computed the
* per-event in-sample breakdown: the event_summary CSV is built by
* gis/10_build_event_assignment.py under ALL native-2005 boundaries, with no KRB
* hazard-zone restriction. This file supplies the missing Stata-side step so both
* figures are reproducible from a log.
*
* Input:  3. temp/event_assignment_nb2005.csv (village -> first event, all boundaries; keyed id_parent_2005)
*         4. cleandata/podes_mmi_native_b2005.dta (for in_sample)
* Output: 2. log/diag_event_audit_insample_nb2005.log
*         5. output/tables/tab_event_audit_insample_nb2005.csv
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
log using "2. log/diag_event_audit_insample_nb2005.log", replace text

di as text "==== Event audit: in-sample breakdown — $S_DATE $S_TIME ===="

* ---- village-level in_sample flag (one row per village) ----
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
* the panel stores this key under its legacy name id_parent_2003; it IS the
* native-2005 parent id (see 16_local_stacked_nb2005.do:29), which is how the
* event_assignment CSV names it. Rename so both sides agree.
rename id_parent_2003 id_parent_2005
bysort id_parent_2005: keep if _n == 1
keep id_parent_2005
* normalise the key to the zero-padded 10-char string form used across the project
capture confirm string variable id_parent_2005
if _rc tostring id_parent_2005, replace format(%010.0f)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
gen byte in_sample_v = 1
tempfile insamp
save `insamp'
di as text "  in-sample villages: " _N

* ---- village -> first event assignment (all native-2005 boundaries) ----
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(_all)
describe, short
di as text "  assignment rows (all boundaries): " _N

* keep the identifiers we need; the file is village x first-event
capture confirm variable id_parent_2005
if _rc {
    di as error "  id_parent_2005 not found — inspect the CSV layout before trusting this file"
    log close
    exit 111
}

destring onset_wave, replace force
* onset_wave carries a 99 sentinel = first exposure AFTER the last PODES wave.
* Those villages are never-treated within the panel window, so every staggered
* count below uses inrange(3,8), never "> 2". Filtering on "> 2" silently adds
* the sentinel and inflates the totals to 88 events / 4,477 villages.
count if onset_wave == 99
di as text "  post-2024 sentinel (onset_wave==99) villages, excluded = " r(N)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
merge m:1 id_parent_2005 using `insamp', keep(master match) nogenerate
replace in_sample_v = 0 if missing(in_sample_v)

* ---- headline reconciliation ----
di as text ""
di as text "==== TOTALS ===="
count if inrange(onset_wave, 3, 8)
di as text "  staggered-treated, ALL boundaries      = " r(N)
count if inrange(onset_wave, 3, 8) & in_sample_v == 1
di as text "  staggered-treated, IN-SAMPLE           = " r(N)
count if onset_wave == 2
di as text "  always-treated (pre-2005), ALL bounds   = " r(N)
count if onset_wave == 2 & in_sample_v == 1
di as text "  always-treated (pre-2005), IN-SAMPLE    = " r(N)

* ---- per-event breakdown, largest first ----
di as text ""
di as text "==== PER-EVENT: first-treated villages, all vs in-sample ===="
preserve
    keep if inrange(onset_wave, 3, 8)
    gen byte one = 1
    collapse (sum) n_all = one (sum) n_insample = in_sample_v, by(first_event_id onset_wave)
    gsort -n_all
    format n_all n_insample %9.0fc
    list first_event_id onset_wave n_all n_insample in 1/15, noobs clean
    count if n_insample >= 20
    di as text "  events with >=20 IN-SAMPLE first-treated villages = " r(N)
    export delimited using "5. output/tables/tab_event_audit_insample_nb2005.csv", replace
    di as text "  Saved: 5. output/tables/tab_event_audit_insample_nb2005.csv"
    keep first_event_id n_insample
    save "3. temp/_event_insample_counts.dta", replace
restore
* jalur tempfile tidak bertahan melewati restore, jadi dipakai berkas bernama
local insample_counts "3. temp/_event_insample_counts.dta"

* ---- reconcile against the cohort the REGRESSIONS actually use ----------------
* The CSV is a GIS-side product (gis/10_build_event_assignment.py). The estimation
* instead uses g_wave from firstexp_windowed_nb2005.dta. These must agree; if they
* do not, the regressions are authoritative and the gap needs explaining.
di as text ""
di as text "==== RECONCILE: CSV onset_wave vs estimation g_wave ===="
rename id_parent_2005 id_parent_2003
merge 1:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
count if in_sample_v == 1 & inrange(onset_wave, 3, 8)
di as text "  in-sample, CSV says staggered      = " r(N)
count if in_sample_v == 1 & g_wave > 2
di as text "  in-sample, g_wave says staggered   = " r(N)
count if in_sample_v == 1 & onset_wave != g_wave & !missing(onset_wave)
di as text "  in-sample villages where they DISAGREE = " r(N)
list id_parent_2003 first_event_id onset_wave g_wave ///
    if in_sample_v == 1 & onset_wave != g_wave & !missing(onset_wave), noobs clean

* ================================================================
* Export tab_event_audit_nb2005.tex (added 2026-07-28).
*
* This is a mixed text/numeric gazetteer table (earthquake name, date, max
* MMI, village counts, onset wave). esttab/estout (and texsave) all wrap
* their output in their own \begin{table} float, which cannot nest inside
* main.tex's own \begin{table}...\resizebox{\input{}} wrapper for this file,
* and Stata matrices (what esttab tabulates) cannot hold strings anyway. So
* this table is written directly as a \tabular fragment via file write,
* with every cell value read back out of a verified Stata-built dataset
* (see below) rather than typed by hand. Every row and aggregate total is
* computed from 3. temp/event_summary_nb2005.csv (the GIS-side output of
* gis/10_build_event_assignment.py, master step A.8) -- the SAME source
* already used above for the in-sample reconciliation.
*
* CAVEAT (see session report): the hand-built table's curated province-level
* region names ("West Sumatra (Solok)", "Pidie Jaya (Aceh)", "Sumatra" for
* Kabanjahe, etc.) require geographic knowledge beyond the raw USGS ShakeMap
* catalog and are NOT mechanically reproduced here. This block instead
* derives a region label from the USGS "place" field (nearest named town,
* e.g. "Pariaman" for the Sept 2009 Padang earthquake) -- the same
* transformation gis/13b_event_region_labels.py already applies to Figure 6's
* 26 stacked events, generalized here to all staggered events.
*
* DIPERBAIKI 2026-09-05. Blok ini dulu mengambil n_first_treated langsung dari
* event_summary_nb2005.csv, yaitu cacah SELURUH BATAS (nasional). Padahal paper
* dan seluruh estimasinya memakai desa IN-SAMPLE (zona KRB Sedang/Tinggi), dan
* teksnya menyebut "19 distinct events, each first exposing at least 20
* in-sample villages" serta total 3.207. Akibatnya tabel yang ditulis do-file
* ini bertentangan dengan teks paper DAN dengan diagnostiknya sendiri di atas,
* yang sudah benar melaporkan 3.207 in-sample dan 19 gempa. Sekarang kolom
* cacah diambil dari n_insample, sehingga tabel, teks, dan log sepakat.
* ================================================================
preserve
    import delimited "3. temp/event_summary_nb2005.csv", clear stringcols(1)
    capture destring onset_wave, replace force
    drop if onset_wave == 99
    keep if inrange(onset_wave, 3, 8)
    di as text ""
    di as text "==== tab_event_audit_nb2005 build: staggered events (ALL boundaries) = " _N " ===="

    gen int onset_year = .
    replace onset_year = 2008 if onset_wave == 3
    replace onset_year = 2011 if onset_wave == 4
    replace onset_year = 2014 if onset_wave == 5
    replace onset_year = 2018 if onset_wave == 6
    replace onset_year = 2021 if onset_wave == 7
    replace onset_year = 2024 if onset_wave == 8

    capture destring max_mmi n_first_treated, replace force
    * Ganti cacah nasional dengan cacah in-sample yang dihitung di blok atas.
    rename event_id first_event_id
    * jalur memuat spasi, jadi WAJIB dikutip di dalam merge
    merge 1:1 first_event_id using "`insample_counts'", keep(master match) nogenerate
    replace n_insample = 0 if missing(n_insample)
    rename n_first_treated n_first_treated_allbounds
    rename n_insample n_first_treated
    drop if n_first_treated == 0
    rename first_event_id id
    tempfile evsum
    save `evsum'

    * ---- region label from the USGS catalog "place" field ----
    import delimited "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv", clear varnames(1)
    keep id place
    duplicates drop id, force
    tempfile cat
    save `cat'

    use `evsum', clear
    merge 1:1 id using `cat', keep(master match) nogenerate
    count if missing(place)
    di as text "  events with no USGS place match = " r(N)
    gen str60 region_short = place
    replace region_short = subinstr(region_short, ", Indonesia", "", .)
    replace region_short = regexr(region_short, "^.+ of ", "") if regexm(region_short, " of ")
    replace region_short = regexr(region_short, ",.*$", "")
    replace region_short = regexr(region_short, "^Pulau +Pulau +", "")
    replace region_short = strtrim(region_short)
    replace region_short = "(unidentified)" if missing(region_short)

    * ---- rank by size (selection criterion), matching the paper's note ----
    gsort -n_first_treated
    gen long sizerank = _n
    count if n_first_treated >= 20
    local n_large = r(N)
    count
    local n_all = r(N)
    local n_small = `n_all' - `n_large'
    quietly summarize n_first_treated
    local sum_all = r(sum)
    quietly summarize n_first_treated in 1/`n_large'
    local sum_large = r(sum)
    quietly summarize n_first_treated in 13/`n_large'
    local sum_further = r(sum)
    local cnt_further = `n_large' - 12
    quietly summarize n_first_treated in `=`n_large'+1'/`n_all'
    local sum_small = r(sum)
    di as text "  events >=20 villages: `n_large' (sum `sum_all')  top-12 shown, " ///
        "`cnt_further' further (sum `sum_further'), `n_small' smaller (sum `sum_small')"

    * ---- top-12 by size, then re-sort chronologically for display ----
    keep in 1/12
    gen double ev_date_d = date(event_date, "YMD")
    sort ev_date_d
    local monnames "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec"
    forvalues i = 1/12 {
        local ev_`i'  = region_short[`i']
        local yr_i    = substr(event_date[`i'], 1, 4)
        local mo_i    = real(substr(event_date[`i'], 6, 2))
        local monname_i : word `mo_i' of `monnames'
        local dt_`i'  = "`monname_i' `yr_i'"
        local mmi_`i' : display %3.1f max_mmi[`i']
        local nft_`i' = n_first_treated[`i']
        local oy_`i'  = onset_year[`i']
    }
restore

preserve
    clear
    set obs 15
    gen str80 col1_event = ""
    gen str12 col2_date  = ""
    gen str8  col3_mmi   = ""
    gen str12 col4_first = ""
    gen str14 col5_onset = ""

    forvalues i = 1/12 {
        replace col1_event = "`ev_`i''"                        in `i'
        replace col2_date  = "`dt_`i''"                         in `i'
        replace col3_mmi   = "`mmi_`i''"                        in `i'
        replace col4_first = string(`nft_`i'', "%9.0fc")        in `i'
        replace col5_onset = "`oy_`i''"                         in `i'
    }
    replace col1_event = "`cnt_further' further events (\$\geq\$20 villages each)" in 13
    replace col3_mmi   = "---"                                               in 13
    replace col4_first = string(`sum_further', "%9.0fc")                     in 13
    replace col5_onset = "2008--2024"                                        in 13

    replace col1_event = "`n_small' smaller events (\$<\$20 villages each)"  in 14
    replace col3_mmi   = "---"                                               in 14
    replace col4_first = string(`sum_small', "%9.0fc")                      in 14
    replace col5_onset = "2008--2024"                                       in 14

    replace col1_event = "Total (`n_large' events, 2008--2024 onset)"       in 15
    replace col3_mmi   = "---"                                               in 15
    replace col4_first = string(`sum_all', "%9.0fc")                       in 15
    replace col5_onset = ""                                                  in 15

    * ---- write the plain \tabular fragment directly (file write) ----
    * texsave always wraps output in its own \begin{table}...\end{table}
    * (even with the frag option, which only drops \begin{document}), but
    * main.tex already supplies its OWN \begin{table}...\resizebox{\input{}}
    * wrapper for this file (see 6. paper/main.tex, tab:event_audit_nb2005),
    * matching every other table in 5. output/tables/. Nesting a second
    * \begin{table} inside main.tex's would not compile, so this table is
    * written directly as a \tabular fragment via file write -- every cell
    * value below is read back out of the verified dataset built above
    * (col1_event .. col5_onset), not typed by hand.
    file open ftab using "5. output/tables/tab_event_audit_nb2005.tex", write text replace
    * Penjaga lebar halaman (2026-09-05). Sebelumnya tabel ini muat hanya karena
    * pembungkus \resizebox yang ditambahkan tangan di salinan 6. paper/tables/,
    * yang akan terhapus setiap kali sync_paper_tables.py berjalan. Sekarang
    * penjaganya ikut ditulis do-file, jadi tabelnya muat tanpa suntingan tangan.
    file write ftab "\setlength{\tabcolsep}{3pt}\footnotesize" _n
    file write ftab "\begin{tabular}{@{}llccc@{}}" _n
    file write ftab "\toprule" _n
    file write ftab "Earthquake (region) & Date & Max MMI & First-treated & Onset PODES \\" _n
    file write ftab " & & (village) & villages & wave \\" _n
    file write ftab "\midrule" _n
    forvalues i = 1/12 {
        local e = col1_event[`i']
        local d = col2_date[`i']
        local m = col3_mmi[`i']
        local f = col4_first[`i']
        local w = col5_onset[`i']
        file write ftab "`e' & `d' & `m' & `f' & `w' \\" _n
    }
    file write ftab "\addlinespace" _n
    forvalues i = 13/14 {
        local e = col1_event[`i']
        local m = col3_mmi[`i']
        local f = col4_first[`i']
        local w = col5_onset[`i']
        file write ftab "\multicolumn{2}{l}{`e'} & `m' & `f' & `w' \\" _n
    }
    file write ftab "\midrule" _n
    local e15 = col1_event[15]
    local f15 = col4_first[15]
    file write ftab "\textbf{`e15'} & & & \textbf{`f15'} & \\" _n
    file write ftab "\bottomrule" _n
    file write ftab "\multicolumn{5}{p{0.90\textwidth}}{\footnotesize \textit{Notes:} Each village is" _n
    file write ftab " assigned to the earliest earthquake exposing it to mean MMI\(\geq\)VI over" _n
    file write ftab " 2000--2024. The table lists the 12 largest events (selected by first-treated-village" _n
    file write ftab " count, shown here in chronological order), `cnt_further' further events with at" _n
    file write ftab " least 20 first-treated villages, and `n_small' smaller events; the `n_large' events" _n
    file write ftab " with at least 20 villages account for `sum_large' of the `sum_all' staggered-treated" _n
    file write ftab " villages (2008--2024 onset). Region labels are auto-derived from the nearest named" _n
    file write ftab " place in the USGS ShakeMap catalog (see gis/13b\_event\_region\_labels.py for the" _n
    file write ftab " same transformation applied to Figure 6) and are approximate; all counts, dates," _n
    file write ftab " MMI values, and onset waves are exact. Source: USGS ShakeMap event rasters, native" _n
    file write ftab " 2005 boundaries.}\\" _n
    file write ftab "\end{tabular}" _n
    file close ftab

    capture confirm file "5. output/tables/tab_event_audit_nb2005.tex"
    if _rc {
        di as error _newline "  GAGAL: tab_event_audit_nb2005.tex tidak terbentuk"
    }
    else {
        di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_event_audit_nb2005.tex"
    }
restore

di as text ""
di as text "diag_event_audit_insample_nb2005.do DONE $S_DATE $S_TIME"
log close
