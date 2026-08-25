********************************************************************************
* 12a_collapse_podes_native.do
* Year-generic native-anchor PODES panel. Collapses the raw village-wave
* pre-aggregate onto id_parent_<ANCHOR> (the anchor year's own boundaries)
* instead of id_parent_2003.
*
* Usage: do "1. dofiles/12_reanchor_native/12a_collapse_podes_native.do" 2008
*        (valid ANCHOR: 2003, 2005, 2008, 2011)
*
* Generalizes 12a_collapse_podes_p2005.do, which in turn mirrors the b2005 loop
* in clean_podes_0024.do. Aggregation rules are unchanged; what varies is the
* collapse anchor, the wave list, the conflict-reporting windows, and which
* waves disseminate population.
*
* OUTCOMES. Two are carried forward for every version, per the four-version
* design:
*   conflict_gate      the bare "perkelahian massal, yes/no" item. VERIFIED
*                      2026-08-10 to be unavailable at wave 2002: PODES 2003
*                      asks only v1703 "apakah pernah terjadi konflik", a
*                      strictly broader stem, and it cannot be trimmed to
*                      brawls-only ex post because v1704a records just the
*                      single most-frequent type and its residual code 5
*                      ("Lainnya") holds 34.1% of 2002 positives. So the 2003
*                      anchor carries conflict_gate missing at its first wave.
*   conflict_communal  max(conflict_warga, conflict_suku). Constructible at
*                      every wave including 2002, where 2005 and 2002 share one
*                      code scheme (1 = antar warga, 4 = antar suku), both
*                      single-choice. From 2008 the subtypes are per-type
*                      counts, so 2002/2005 undercount co-occurrence; that break
*                      is a disclosure, not a defect.
*   conflict_communal_wide adds conflict_desa, which does not exist before 2008.
*
* Input:  3. temp/podes_full_preaggregate.dta      (raw village x wave)
*         3. temp/chain_crosswalk_to_<ANCHOR>.csv  (wave_id x year -> anchor)
* Output: 4. cleandata/podes_panel_p<ANCHOR>_harmonized.dta   (balanced)
*         4. cleandata/podes_panel_p<ANCHOR>_unbalanced.dta
********************************************************************************
version 19
clear all                        // must precede `unicode encoding set`: with data
unicode encoding set "utf-8"     // still in memory that command fails with r(4),
set more off                     // which is how a second call in one session dies
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
args ANCHOR
if !inlist("`ANCHOR'", "2003", "2005", "2008", "2011") {
    di as error "12a_collapse_podes_native.do requires an anchor year (2003/2005/2008/2011)"
    exit 198
}

log using "2. log/12a_collapse_podes_p`ANCHOR'.log", replace text

local KEY "id_parent_`ANCHOR'"

* WAVE LABELS DIFFER BETWEEN UPSTREAM FILES. Verified 2026-08-11:
*   3. temp/podes_full_preaggregate.dta   first wave = 2003  (BPS release label)
*   3. temp/chain_crosswalk_to_*.csv      first wave = 2003
*   4. cleandata/podes_panel_harmonized   first wave = 2002  (field year)
* Two outputs of the same cleaner disagree about the same wave. This file works
* in the pre-aggregate's labels throughout, so the first wave stays 2003 and the
* August-2002 field date enters only through the conflict window below. Anything
* reading podes_panel_harmonized must translate (see 00b).
local FIRSTWAVE = `ANCHOR'

local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"
local WAVES ""
local n_max = 0
foreach w of local ALLWAVES {
    if `w' >= `FIRSTWAVE' {
        local WAVES "`WAVES' `w'"
        local n_max = `n_max' + 1
    }
}

di _dup(74) "="
di "12a_collapse_podes_native.do  ANCHOR = `ANCHOR'  START  $S_DATE $S_TIME"
di "  collapse anchor : `KEY'"
di "  waves           :`WAVES'   (n_max = `n_max')"
di _dup(74) "="

* ── Step 0: anchor crosswalk (key = wave_id x year_podes) ──────────────────────
import delimited "3. temp/chain_crosswalk_to_`ANCHOR'.csv", clear ///
    stringcols(_all) varnames(1)
keep wave_id `KEY' year_podes
destring year_podes, replace
rename wave_id id_raw_str
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
replace `KEY'      = string(real(`KEY'),      "%010.0f") if !mi(real(`KEY'))
duplicates report id_raw_str year_podes
tempfile cwA
save `cwA'
qui count
di "  crosswalk_to_`ANCHOR' entries (waves `FIRSTWAVE'-2024): " r(N)

* ── Step 1: pre-aggregate, keep waves >= FIRSTWAVE, attach the anchor ──────────
use "3. temp/podes_full_preaggregate.dta", clear
* `keep if year_podes >= X` alone RETAINS missing, because missing exceeds any
* number in Stata. Rows with a missing wave then collapse into a phantom
* (parent, .) cell and cost the village a real wave. Assert first, filter second.
quietly count if mi(year_podes)
di as text "  rows with missing year_podes (must be 0): " r(N)
assert !mi(year_podes)
keep if year_podes >= `FIRSTWAVE' & !mi(year_podes)
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))

merge m:1 id_raw_str year_podes using `cwA', keep(1 3) keepusing(`KEY') gen(_mcw)
qui count
local n_tot = r(N)
qui count if _mcw == 3
di "  matched to `KEY': " r(N) " / `n_tot' (" %5.2f 100*r(N)/`n_tot' "%)"
qui count if _mcw == 1
di "  UNMATCHED (assign own id_raw_str as parent): " r(N)
replace `KEY' = id_raw_str if _mcw == 1
drop _mcw

* ── Step 2: aggregate children -> anchor parent ────────────────────────────────
* NOTE on (sum): Stata's collapse (sum) returns 0, not missing, for a group whose
* members are ALL missing. Waves that never collected a variable therefore arrive
* missing and would leave as a fabricated zero, indistinguishable downstream from
* a real zero. We count the non-missing children alongside the sum and restore
* missing where that count is 0.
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
    , by(`KEY' year_podes)

foreach v in pop n_hh n_puskesmas n_schl_prm n_schl_sec {
    quietly count if _nn_`v' == 0
    di as text "  `v': parent-wave cells with no non-missing child = " r(N) "  -> set missing"
    replace `v' = . if _nn_`v' == 0
    drop _nn_`v'
}

gen byte had_pemekaran = (n_raw_villages > 1)
la var n_raw_villages "Raw PODES villages collapsed into this `ANCHOR' parent-wave cell"
la var had_pemekaran  "=1 if `ANCHOR' parent-wave had 2+ raw villages aggregated"

* ── Step 2b: outcomes ──────────────────────────────────────────────────────────
* legacy composite, kept so the new results can be reconciled against the
* 2026-08-09 run; NOT the primary outcome of the four-version design
gen conflict_any = max(conflict_intergroup, conflict_warga, ///
                       conflict_desa,       conflict_suku)
replace conflict_any = . if mi(conflict_intergroup)
la var conflict_any "=1 konflik/perkelahian massal apapun (legacy composite; definisi bergeser di 2008)"
gen conflict = conflict_any
la var conflict "alias conflict_any (backward compatibility)"

* PRIMARY OUTCOME 2: communal conflict, stable concept across every wave
gen byte conflict_communal = max(conflict_warga, conflict_suku)
replace conflict_communal = . if mi(conflict_warga) & mi(conflict_suku)
la var conflict_communal "=1 konflik komunal: antar warga atau antar suku"

gen byte conflict_communal_wide = max(conflict_warga, conflict_suku, conflict_desa)
replace conflict_communal_wide = . if mi(conflict_warga) & mi(conflict_suku) & mi(conflict_desa)
la var conflict_communal_wide "=1 konflik komunal termasuk antar desa (antar-desa hanya ada 2008+)"

* PRIMARY OUTCOME 1: the bare mass-brawl gate. Missing at 2002 by construction.
la var conflict_gate "=1 perkelahian massal (gate murni; TIDAK TERSEDIA di wave 2002)"

di ""
di "=== Outcome availability by wave ==="
tabstat conflict_gate conflict_communal conflict_communal_wide conflict_any, ///
    by(year_podes) stat(mean n) format(%9.4f)

* ── Step 2c: conflict reporting windows (enumeration dates, not wave labels) ───
gen double conflict_start = .
gen double conflict_end   = .
* PODES 2003 was enumerated in August 2002; every later wave in May. The wave is
* LABELLED 2003 here (pre-aggregate convention) but its field date is 2002, which
* is exactly why the window must be set from the field date and never inferred
* from the label.
replace conflict_start = td(01aug2001) if year_podes == 2003
replace conflict_end   = td(01aug2002) if year_podes == 2003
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
la var conflict_start "Start of conflict reporting window (wave enumeration date)"
la var conflict_end   "End of conflict reporting window (wave enumeration date)"
assert !mi(conflict_start) & !mi(conflict_end)

* ── Step 2d: anchor-year geographic ids + provenance stamp ─────────────────────
gen prov_id_`ANCHOR'   = real(substr(`KEY', 1, 2))
gen region_id_`ANCHOR' = real(substr(`KEY', 3, 2))
gen kec_id_`ANCHOR'    = real(substr(`KEY', 5, 3))
gen desa_id_`ANCHOR'   = real(substr(`KEY', 8, 3))
la var prov_id_`ANCHOR'   "Province ID (from `ANCHOR' baseline)"
la var region_id_`ANCHOR' "Kabupaten/Kota ID (from `ANCHOR' baseline)"
la var kec_id_`ANCHOR'    "Kecamatan ID (from `ANCHOR' baseline)"
la var desa_id_`ANCHOR'   "Desa/Kelurahan ID (from `ANCHOR' baseline)"

* Provenance. Downstream the anchor key is renamed to id_parent_2003 for Tier-B
* compatibility, so the variable NAME stops identifying the vintage. This stamp
* is the only reliable record of which boundary year a panel is anchored on.
gen int anchor_year = `ANCHOR'
la var anchor_year "Baseline boundary year this panel is anchored on"

* ── Step 3: n_waves + save UNBALANCED ──────────────────────────────────────────
bysort `KEY': gen n_waves = _N
la var n_waves "Number of PODES waves observable for this `ANCHOR' village (max=`n_max')"

di ""
di "=== n_waves distribution (`ANCHOR' anchor) ==="
tab n_waves
sort `KEY' year_podes
compress
save "4. cleandata/podes_panel_p`ANCHOR'_unbalanced.dta", replace
di "p`ANCHOR' unbalanced panel saved: N=" _N

* ── Step 3b: which waves actually disseminate population ───────────────────────
* BPS stopped disseminating village population after PODES 2011, so requiring pop
* unconditionally would empty the panel. Derive the set from the data rather than
* hardcoding it, so the rule stays correct for every anchor.
local POPWAVES ""
foreach w of local WAVES {
    quietly count if year_podes == `w' & !mi(pop)
    local nn = r(N)
    quietly count if year_podes == `w'
    if `nn' > 0.5 * r(N) local POPWAVES "`POPWAVES' `w'"
}
di ""
di "  waves with disseminated population:`POPWAVES'"

* ── Step 4: enforce BALANCED ───────────────────────────────────────────────────
* conflict_intergroup is only required non-missing at 2008+: the 2002 and 2005
* question structures differ, so missing there is structural, not a data error.
gen byte _pop_required = 0
foreach w of local POPWAVES {
    replace _pop_required = 1 if year_podes == `w'
}
gen _key_miss = mi(pop) & _pop_required == 1
replace _key_miss = 1 if mi(conflict_intergroup) & year_podes >= 2008
bysort `KEY' year_podes: egen _nmiss_cell = sum(_key_miss)
bysort `KEY': egen _maxmiss = max(_nmiss_cell)
gen _drop_quality = (_maxmiss > 0)
count if _drop_quality == 1
di " obs excluded: missing pop (collected waves) / conflict_intergroup (2008+)"
count if n_waves < `n_max'
di " obs excluded: n_waves < `n_max'"
keep if n_waves == `n_max' & _drop_quality == 0
drop n_waves _key_miss _nmiss_cell _maxmiss _drop_quality _pop_required

bysort `KEY' (year_podes): gen first_wave = (_n == 1)
count if first_wave
di "Unique villages in p`ANCHOR' balanced panel: " r(N)
drop first_wave

* ── Step 5: sequential village_code ────────────────────────────────────────────
sort `KEY' year_podes
bysort `KEY' (year_podes): gen first_obs = (_n == 1)
gen village_code = sum(first_obs)
drop first_obs
la var village_code "Sequential village ID (`ANCHOR' baseline boundary)"
la var `KEY'        "Village ID in PODES `ANCHOR' baseline (10-digit string)"

* ── Step 6: lagged covariates via frames (uneven wave spacing) ─────────────────
gen prev_wave = .
local prev ""
foreach w of local WAVES {
    if "`prev'" != "" replace prev_wave = `prev' if year_podes == `w'
    local prev `w'
}

* field_year is the year the wave was ENUMERATED, which is not the label for the
* first wave: PODES 2003 was fielded in August 2002. 12b builds the MMI lags as
* field_year - k, so equating the two sent v2003's first wave looking for lags at
* 2002/2001/2000 instead of 2001/2000/1999 -- and let calendar-2002 events that
* happened AFTER the August enumeration count as its L1 exposure.
gen int field_year = year_podes
replace field_year = 2002 if year_podes == 2003
la var field_year "Actual enumeration year (2003 wave was fielded Aug 2002)"
assert field_year == year_podes if year_podes != 2003

frame copy default lag_frame
frame lag_frame {
    keep village_code year_podes ///
         pop n_hh any_hh_elec rd_asph internet mblphn police ///
         n_puskesmas pusk_avail n_schl_prm dist_district_cap ///
         conflict_intergroup conflict conflict_gate conflict_communal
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
    rename conflict_gate        L_conflict_gate
    rename conflict_communal    L_conflict_communal
}
frlink m:1 village_code prev_wave, frame(lag_frame)
frget L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_mblphn ///
      L_police L_n_puskesmas L_pusk_avail L_n_schl_prm L_dist_district_cap ///
      L_conflict_intergroup L_conflict L_conflict_gate L_conflict_communal, from(lag_frame)
cap drop lag_frame
cap frame drop lag_frame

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
la var L_conflict_intergroup "Intergroup conflict (t-1)"
la var L_conflict            "Legacy conflict composite (t-1)"
la var L_conflict_gate       "Mass-brawl gate (t-1)"
la var L_conflict_communal   "Communal conflict (t-1)"

* ── Step 7: quality checks + save ──────────────────────────────────────────────
di ""
di "=== FINAL QUALITY CHECKS (p`ANCHOR') ==="
count
di "Total obs: " r(N) " (" r(N)/`n_max' " villages x `n_max' waves)"
di "Outcome rates by wave:"
tabstat conflict_gate conflict_communal conflict_any, by(year_podes) stat(mean n) format(%9.4f)
count if mi(conflict_intergroup) & year_podes >= 2008
di " missing conflict_intergroup for 2008+ (should be 0)"

* L_pop must be non-missing exactly where the PREVIOUS wave disseminated pop, and
* must never be a fabricated zero. The p2005 version hardcoded {2008,2011,2014};
* here the expected set is derived from POPWAVES so it stays right for any anchor.
gen byte _lag_pop_expected = 0
foreach w of local POPWAVES {
    replace _lag_pop_expected = 1 if prev_wave == `w'
}
count if L_pop == 0 & !mi(L_pop)
di " L_pop fabricated zeros (must be 0): " r(N)
assert !(L_pop == 0 & !mi(L_pop))
count if mi(L_pop) & _lag_pop_expected == 1
di " L_pop missing where the previous wave DID collect pop (must be 0): " r(N)
assert !mi(L_pop) if _lag_pop_expected == 1
count if !mi(L_pop) & _lag_pop_expected == 0
di " L_pop present where the previous wave did NOT collect pop (must be 0): " r(N)
assert mi(L_pop) if _lag_pop_expected == 0
drop _lag_pop_expected prev_wave

foreach v in conflict_intergroup conflict_any conflict_gate conflict_communal conflict_communal_wide {
    assert `v' == 0 | `v' == 1 | mi(`v')
}
assert conflict == conflict_any
assert anchor_year == `ANCHOR'
* conflict_gate is unavailable at 2002 and must be present everywhere after
if `FIRSTWAVE' == 2003 {
    count if !mi(conflict_gate) & year_podes == 2003
    di " conflict_gate non-missing at 2002 (must be 0; see header): " r(N)
    assert mi(conflict_gate) if year_podes == 2003
}
count if mi(conflict_gate) & year_podes >= 2005
di " conflict_gate missing at 2005+ (should be 0): " r(N)
di "Assertions passed."

xtset village_code year_podes
compress
save "4. cleandata/podes_panel_p`ANCHOR'_harmonized.dta", replace
di ""
di "p`ANCHOR' balanced panel saved: 4. cleandata/podes_panel_p`ANCHOR'_harmonized.dta"
di "12a_collapse_podes_native.do  ANCHOR = `ANCHOR'  DONE  $S_TIME"
log close
