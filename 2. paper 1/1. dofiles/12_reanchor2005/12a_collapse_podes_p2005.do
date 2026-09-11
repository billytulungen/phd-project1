********************************************************************************
* 12a_collapse_podes_p2005.do
* Build the "true b2005" PODES panel: collapse the pre-aggregate raw village-wave
* panel to id_parent_2005 (2005 boundaries) instead of id_parent_2003.
*
* This implements the TODO documented in clean_podes_0024.do:18379-18384:
*   "A true b2005 baseline would use id_parent_{year} anchors ... Until those
*    crosswalks exist, id_parent_2003 is used for all baselines."
* The id_parent_2005 chain crosswalk now exists (chain_crosswalk_to_2005.csv).
*
* Method mirrors the b2005 loop in clean_podes_0024.do:18387-18569 EXACTLY,
*   changing only the collapse anchor from id_parent_2003 -> id_parent_2005.
*
* Input:  3. temp/podes_full_preaggregate.dta   (raw village x wave, id_raw_str)
*         3. temp/chain_crosswalk_to_2005.csv    (wave_id x year -> id_parent_2005)
* Output: 4. cleandata/podes_panel_p2005_harmonized.dta  (balanced, 7 waves)
*         4. cleandata/podes_panel_p2005_unbalanced.dta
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
log using "2. log/12a_collapse_podes_p2005.log", replace text

di _dup(70) "="
di "12a_collapse_podes_p2005.do  START  $S_DATE  $S_TIME"
di "Collapse pre-aggregate panel to id_parent_2005 (true b2005 baseline)"
di _dup(70) "="

local n_max = 7   // waves 2005 2008 2011 2014 2018 2021 2024

* ── Step 0: Load id_parent_2005 crosswalk (key = wave_id x year_podes) ──────────
import delimited "3. temp/chain_crosswalk_to_2005.csv", clear ///
    stringcols(_all) varnames(1)
keep wave_id id_parent_2005 year_podes
destring year_podes, replace
rename wave_id id_raw_str
* normalise key to zero-padded 10-digit string
replace id_raw_str     = string(real(id_raw_str),     "%010.0f") if !mi(real(id_raw_str))
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
duplicates report id_raw_str year_podes
tempfile cw2005
save `cw2005'
qui count
di "  crosswalk_to_2005 entries (waves 2005-2024): " r(N)

* ── Step 1: Load pre-aggregate, keep 2005+, attach id_parent_2005 ──────────────
use "3. temp/podes_full_preaggregate.dta", clear
* `keep if year_podes >= 2005` alone RETAINS missing, because missing exceeds any
* number in Stata. Rows with a missing wave then collapse into a phantom
* (parent, .) cell and cost the village a real wave. Assert first, filter second.
quietly count if mi(year_podes)
di as text "  rows with missing year_podes (must be 0): " r(N)
assert !mi(year_podes)
keep if year_podes >= 2005 & !mi(year_podes)
* normalise id_raw_str to the same format as the crosswalk key
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))

merge m:1 id_raw_str year_podes using `cw2005', keep(1 3) keepusing(id_parent_2005) gen(_mcw)
qui count
local n_tot = r(N)
qui count if _mcw == 3
di "  matched to id_parent_2005: " r(N) " / `n_tot' (" %5.2f 100*r(N)/`n_tot' "%)"
qui count if _mcw == 1
di "  UNMATCHED (assign own id_raw_str as parent): " r(N)
* unmatched raw village -> becomes its own 2005 parent (same rule as b2005 loop)
replace id_parent_2005 = id_raw_str if _mcw == 1
drop _mcw

* ── Step 2: Aggregate children -> 2005 parent (SAME rules as b2005 loop) ────────
* NOTE on (sum): Stata's collapse (sum) returns 0, not missing, for a group whose
* members are ALL missing. Waves that never collected a variable (e.g. pop and n_hh
* from 2014 on) therefore arrive here as missing and leave as a fabricated zero,
* which is indistinguishable from a real zero downstream and silently passes every
* check. (max)/(min)/(firstnm) do not have this behaviour, which is why any_hh_elec
* and rd_asph correctly stay missing in 2024 while pop does not. We count the
* non-missing children alongside the sum and restore missing where the count is 0.
* Partial missingness within a pemekaran group still sums the non-missing children,
* which is the pre-existing behaviour and is left unchanged.
gen byte _one = 1
collapse ///
    (count)   n_raw_villages = _one ///
              _nn_pop = pop _nn_n_hh = n_hh _nn_n_puskesmas = n_puskesmas ///
              _nn_n_schl_prm = n_schl_prm _nn_n_schl_sec = n_schl_sec ///
    (sum)     pop n_hh n_puskesmas n_schl_prm n_schl_sec ///
    (max)     conflict_intergroup conflict_warga conflict_desa conflict_suku ///
              conflict_gate conflict_noncom conflict_gate_only ///
              any_hh_elec rd_asph internet mblphn police pusk_avail ///
    (firstnm) type bps ///
              province region kec desa prov_id region_id kec_id desa_id ///
    (min)     dist_district_cap dist_nearest_district_cap ///
    , by(id_parent_2005 year_podes)

* restore honest missingness: no non-missing child -> the parent value is unknown
foreach v in pop n_hh n_puskesmas n_schl_prm n_schl_sec {
    quietly count if _nn_`v' == 0
    di as text "  `v': parent-wave cells with no non-missing child = " r(N) "  -> set missing"
    replace `v' = . if _nn_`v' == 0
    drop _nn_`v'
}

gen byte had_pemekaran = (n_raw_villages > 1)
la var n_raw_villages "Raw PODES villages collapsed into this 2005 parent-wave cell"
la var had_pemekaran  "=1 if 2005 parent-wave had 2+ raw villages aggregated"

* conflict_any: union of all conflict types (same logic as cleaner)
gen conflict_any = max(conflict_intergroup, conflict_warga, ///
                       conflict_desa,       conflict_suku)
replace conflict_any = . if mi(conflict_intergroup)
* LABEL DIPERBAIKI 2026-09-11. Label lama, "union semua tipe", tidak benar dan
* menyesatkan. Di 2005 warga dan suku dibangun sebagai (r1202a==1 & r1203a==k),
* jadi keduanya HIMPUNAN BAGIAN dari conflict_intergroup, dan conflict_desa
* kosong; di 2008 ke atas conflict_intergroup justru MAKSIMUM ketiganya. Jadi
* max(intergroup, warga, desa, suku) identik dengan conflict_intergroup di tiap
* gelombang, dan variabel ini bukan union apa pun. Konsekuensinya nyata: di 2005
* ia gate telanjang yang mencakup perkelahian non-komunal, sejak 2008 ia komunal
* saja. Naskah mengungkapkan patahan ini di bagian data; labelnya jangan lagi
* mengaburkannya.
la var conflict_any "=1 perkelahian massal; 2005 gate telanjang, 2008+ komunal saja (identik conflict_intergroup)"
gen conflict = conflict_any
la var conflict "=1 ada konflik komunal/perkelahian massal (alias conflict_any)"

* Conflict window dates (waves 2005-2024)
gen double conflict_start = .
gen double conflict_end   = .
replace conflict_start = td(01may2004) if year_podes == 2005
replace conflict_end   = td(01may2005) if year_podes == 2005
replace conflict_start = td(01may2007) if year_podes == 2008
replace conflict_end   = td(01may2008) if year_podes == 2008
replace conflict_start = td(01may2010) if year_podes == 2011
replace conflict_end   = td(01may2011) if year_podes == 2011
replace conflict_start = td(01may2013) if year_podes == 2014
replace conflict_end   = td(01may2014) if year_podes == 2014
replace conflict_start = td(01may2017) if year_podes == 2018
replace conflict_end   = td(01may2018) if year_podes == 2018
replace conflict_start = td(01may2020) if year_podes == 2021
replace conflict_end   = td(01may2021) if year_podes == 2021
replace conflict_start = td(01may2023) if year_podes == 2024
replace conflict_end   = td(01may2024) if year_podes == 2024
format conflict_start conflict_end %td
la var conflict_start "Start of conflict reporting window (PODES wave enumeration date)"
la var conflict_end   "End of conflict reporting window (PODES wave enumeration date)"

* Parse 2005 baseline IDs from id_parent_2005 (10-digit string)
gen prov_id_2005   = real(substr(id_parent_2005, 1, 2))
gen region_id_2005 = real(substr(id_parent_2005, 3, 2))
gen kec_id_2005    = real(substr(id_parent_2005, 5, 3))
gen desa_id_2005   = real(substr(id_parent_2005, 8, 3))
la var prov_id_2005   "Province ID (from 2005 baseline)"
la var region_id_2005 "Kabupaten/Kota ID (from 2005 baseline)"
la var kec_id_2005    "Kecamatan ID (from 2005 baseline)"
la var desa_id_2005   "Desa/Kelurahan ID (from 2005 baseline)"

* ── Step 3: n_waves + save UNBALANCED ──────────────────────────────────────────
bysort id_parent_2005: gen n_waves = _N
la var n_waves "Number of PODES waves observable for this 2005 village (max=`n_max')"

di ""
di "=== n_waves distribution (2005 anchor) ==="
tab n_waves
sort id_parent_2005 year_podes
compress
save "4. cleandata/podes_panel_p2005_unbalanced.dta", replace
di "p2005 Unbalanced panel saved: N=" _N

* ── Step 4: Enforce BALANCED (n_waves == 7, no missing key vars) ────────────────
* Same drop rule as cleaner: conflict_intergroup only required non-missing at 2008+
* (2005 question structure differs; missing there is structural, not a data error).
* pop is only required through 2011: BPS stopped disseminating village population
* after PODES 2011 (no r401 block exists in the 2014-2024 raw files), so missing pop
* from 2014 on is structural, not a data error. Note _maxmiss below broadcasts a
* single flagged wave to ALL of a village's rows, so requiring pop unconditionally
* would empty the entire panel once pop is coded honestly.
gen _key_miss = mi(pop) & year_podes <= 2011
replace _key_miss = 1 if mi(conflict_intergroup) & year_podes >= 2008
bysort id_parent_2005 year_podes: egen _nmiss_cell = sum(_key_miss)
bysort id_parent_2005: egen _maxmiss = max(_nmiss_cell)
gen _drop_quality = (_maxmiss > 0)
count if _drop_quality == 1
di " obs excluded: missing pop/conflict_intergroup(2008+)"
count if n_waves < `n_max'
di " obs excluded: n_waves < `n_max'"
keep if n_waves == `n_max' & _drop_quality == 0
drop n_waves _key_miss _nmiss_cell _maxmiss _drop_quality

bysort id_parent_2005 (year_podes): gen first_wave = (_n == 1)
count if first_wave
di "Unique villages in p2005 balanced panel: " r(N)
drop first_wave

* ── Step 5: Sequential village_code ────────────────────────────────────────────
sort id_parent_2005 year_podes
bysort id_parent_2005 (year_podes): gen first_obs = (_n == 1)
gen village_code = sum(first_obs)
drop first_obs
la var village_code   "Sequential village ID (2005 baseline boundary, p2005 panel)"
la var id_parent_2005 "Village ID in PODES 2005 baseline (10-digit string)"

* ── Step 6: Lagged covariates via frames (uneven wave spacing) ──────────────────
gen prev_wave = .
replace prev_wave = 2005 if year_podes == 2008
replace prev_wave = 2008 if year_podes == 2011
replace prev_wave = 2011 if year_podes == 2014
replace prev_wave = 2014 if year_podes == 2018
replace prev_wave = 2018 if year_podes == 2021
replace prev_wave = 2021 if year_podes == 2024

gen int field_year = year_podes
la var field_year "Actual enumeration year (= year_podes for all waves)"

frame copy default lag_frame
frame lag_frame {
    keep village_code year_podes ///
         pop n_hh any_hh_elec rd_asph internet mblphn police ///
         n_puskesmas pusk_avail n_schl_prm dist_district_cap ///
         conflict_intergroup conflict
    rename year_podes           prev_wave
    rename pop                  L_pop
    rename n_hh                 L_n_hh
    rename any_hh_elec          L_any_hh_elec
    rename rd_asph              L_rd_asph
    rename internet             L_internet
    rename mblphn               L_mblphn
    rename police               L_police
    rename n_puskesmas          L_n_puskesmas
    rename pusk_avail           L_pusk_avail
    rename n_schl_prm           L_n_schl_prm
    rename dist_district_cap    L_dist_district_cap
    rename conflict_intergroup  L_conflict_intergroup
    rename conflict             L_conflict
}
frlink m:1 village_code prev_wave, frame(lag_frame)
frget L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_mblphn ///
      L_police L_n_puskesmas L_pusk_avail L_n_schl_prm L_dist_district_cap ///
      L_conflict_intergroup L_conflict, from(lag_frame)
cap drop lag_frame
cap frame drop lag_frame
drop prev_wave

la var L_pop                 "Population (t-1 PODES wave)"
la var L_n_hh                "# Households (t-1)"
la var L_any_hh_elec         "Any HH with electricity (t-1)"
la var L_rd_asph             "Paved road (t-1)"
la var L_internet            "Internet available (t-1)"
la var L_police              "Police station present (t-1)"
la var L_n_puskesmas         "# Health centers (t-1)"
la var L_pusk_avail          "Any puskesmas/pustu present (t-1)"
la var L_n_schl_prm          "# Primary schools (t-1)"
la var L_mblphn              "Mobile phone signal present (t-1)"
la var L_dist_district_cap   "Distance to district capital (t-1)"
la var L_conflict_intergroup "Communal conflict (t-1), primary outcome"
la var L_conflict            "Any communal conflict (t-1), composite binary"

xtset village_code year_podes

* ── Step 7: Quality checks + save ──────────────────────────────────────────────
di ""
di "=== FINAL QUALITY CHECKS (p2005) ==="
count
di "Total obs: " r(N) " (" r(N)/`n_max' " villages x `n_max' waves)"
di "Conflict_intergroup rates by wave:"
tabstat conflict_intergroup, by(year_podes) stat(mean n)
count if mi(conflict_intergroup) & year_podes >= 2008
di " missing conflict_intergroup for 2008+ (should be 0)"
* L_pop invariant, now enforced rather than merely printed. pop is disseminated
* only for 2005/2008/2011, so its LAG is available exactly at 2008, 2011 and 2014
* (prev_wave = 2005/2008/2011). Everywhere else it must be missing, and it must
* never be a fabricated zero. The previous version of this block counted violations
* and printed "(should be 0)" without asserting, so it reported a large non-zero
* count for years and the build carried on. That silence is what let the all-zero
* bug survive undetected.
count if L_pop == 0 & !mi(L_pop)
di " L_pop fabricated zeros (must be 0): " r(N)
assert !(L_pop == 0 & !mi(L_pop))
count if mi(L_pop) & inlist(year_podes, 2008, 2011, 2014)
di " L_pop missing where pop IS collected (must be 0): " r(N)
assert !mi(L_pop) if inlist(year_podes, 2008, 2011, 2014)
count if !mi(L_pop) & !inlist(year_podes, 2008, 2011, 2014)
di " L_pop present where pop is NOT collected (must be 0): " r(N)
assert mi(L_pop) if !inlist(year_podes, 2008, 2011, 2014)

assert conflict_intergroup == 0 | conflict_intergroup == 1 | mi(conflict_intergroup)
assert conflict_any == 0 | conflict_any == 1 | mi(conflict_any)
assert conflict == conflict_any
di "Assertions passed."

compress
save "4. cleandata/podes_panel_p2005_harmonized.dta", replace
di ""
di "p2005 balanced panel saved: 4. cleandata/podes_panel_p2005_harmonized.dta"
di "12a_collapse_podes_p2005.do  DONE  $S_TIME"
log close
