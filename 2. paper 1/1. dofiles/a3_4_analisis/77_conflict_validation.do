********************************************************************************
* 77_conflict_validation.do   (2026-10-07)
* Does first strong shaking change conflict in data that do not come from village heads? (23_conflict_validation_a3.py)
*   (A) ACLED 2015-2024, a3 unit x year. Treated: units whose first MMI >= VI event since 1990 falls in 2016-2024
*       (at least one pre-year); units first shaken earlier are dropped; never-exposed units are controls. The quake
*       year is dropped (events of the whole calendar year); e0 = first full year after. Outcomes: acled_riot,
*       acled_mob, acled_viol. TWFE event study, unit FE + province x year FE, leads e-5..e-2 (binned), lags e0..e5
*       (binned); BJS imputation with the same FE. SE by district.
*   (B) SNPK 2005-2014, 2005 kecamatan x year, 18 provinces covered every year. A kecamatan is first exposed in the
*       year of the earliest first MMI >= VI event among its units; kecamatan first exposed before 2006 are dropped.
*       Quake year dropped, e0 = first full year after. Outcomes: snpk_conf, snpk_ident, snpk_conf_kil.
*       Kecamatan FE + province x year FE; BJS; SE by district (first 4 digits of the 2005 kecamatan code).
* Output: 2. log/77_conflict_validation.log, 3. temp/es_conflict_validation_a3.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/77_conflict_validation.log", replace text
set linesize 255
set varabbrev off
which did_imputation

tempname E
postfile `E' str4 part str14 y str5 est int e double(b se) using "3. temp/es_conflict_validation_a3.dta", replace

* first strong shaking per unit (all events since 1990)
import delimited "4. cleandata/mmi_event_native_a3.csv", clear varnames(1) stringcols(1 2)
destring mmi_mean_event, replace force
gen ev = date(event_date, "YMD")
assert !missing(ev)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if !mi(real(unit_id2005))
keep if mmi_mean_event >= 6 & !missing(mmi_mean_event)
collapse (min) first_event = ev, by(unit_id2005)
gen int Ey = year(first_event)
keep unit_id2005 Ey
tempfile fx
save `fx'

capture program drop vrep
program define vrep
    args part y E mu
    qui reghdfe `y' ev_m5 ev_m4 ev_m3 ev_m2 ev_p0-ev_p5, absorb(unit fey) vce(cluster kab_g)
    foreach k in 5 4 3 2 {
        post `E' ("`part'") ("`y'") ("TWFE") (-`k') (_b[ev_m`k']) (_se[ev_m`k'])
    }
    post `E' ("`part'") ("`y'") ("TWFE") (-1) (0) (0)
    forvalues k = 0/5 {
        post `E' ("`part'") ("`y'") ("TWFE") (`k') (_b[ev_p`k']) (_se[ev_p`k'])
    }
    qui test ev_m5 ev_m4 ev_m3 ev_m2
    local lp = r(p)
    qui lincom (ev_p0 + ev_p1 + ev_p2) / 3
    di as text "  RESULT `part' `y' TWFE: mean " %7.4f `mu' " | e0 = " %8.5f _b[ev_p0] " (" %7.5f _se[ev_p0] ") | e1 = " %8.5f _b[ev_p1] ///
        " (" %7.5f _se[ev_p1] ") | avg e0-2 = " %8.5f r(estimate) " (" %7.5f r(se) ") | leads p = " %6.4f `lp' " | N = " e(N)
    qui did_imputation `y' unit year Ei, fe(unit fey) horizons(0/5) pretrends(4) autosample cluster(kab_g)
    forvalues h = 0/5 {
        capture post `E' ("`part'") ("`y'") ("BJS") (`h') (_b[tau`h']) (_se[tau`h'])
    }
    di as text "  RESULT `part' `y' BJS: e0 = " %8.5f _b[tau0] " (" %7.5f _se[tau0] ") | e1 = " %8.5f _b[tau1] " (" %7.5f _se[tau1] ///
        ") | pre-trend p = " %6.4f e(pre_p)
end

capture program drop evgen
program define evgen
    * event time from Ey with the quake year dropped; bins at -5 and 5
    drop if Ey > 0 & year == Ey
    gen int rel = year - Ey if Ey > 0
    replace rel = rel - 1 if rel > 0 & !missing(rel)
    replace rel = -5 if rel < -5 & !missing(rel)
    replace rel = 5 if rel > 5 & !missing(rel)
    foreach k in 5 4 3 2 {
        gen byte ev_m`k' = rel == -`k'
    }
    forvalues k = 0/5 {
        gen byte ev_p`k' = rel == `k'
    }
    gen int Ei = Ey + 1 if Ey > 0
end

* ── (A) ACLED ────────────────────────────────────────────────────────────────
use id_parent_2005 prov2 kab4 using "4. cleandata/panel_poly2005_a3.dta", clear
bysort id_parent_2005: keep if _n == 1
rename id_parent_2005 unit_id2005
tempfile units
save `units'
import delimited "4. cleandata/acled_unit_year_a3.csv", clear varnames(1) stringcols(1)
replace unit_id2005 = string(real(unit_id2005), "%010.0f") if strlen(unit_id2005) < 10
merge m:1 unit_id2005 using `units', keep(match) nogen
merge m:1 unit_id2005 using `fx', keep(master match) nogen
replace Ey = 0 if missing(Ey)
egen _u = tag(unit_id2005)
count if _u & Ey > 0 & Ey < 2016
di as text "  RESULT (A) units first shaken before 2016 (dropped) = " r(N)
drop if Ey > 0 & Ey < 2016
count if _u & Ey > 0
di as text "  RESULT (A) treated units = " r(N)
count if _u & Ey == 0
di as text "  RESULT (A) never-exposed units = " r(N)
drop _u
egen long unit = group(unit_id2005)
egen kab_g = group(kab4)
egen fey = group(prov2 year)
evgen
foreach y in acled_riot acled_mob acled_viol {
    qui su `y' if Ey > 0 & rel == -1
    vrep A `y' `E' `r(mean)'
}

* ── (B) SNPK ─────────────────────────────────────────────────────────────────
use `fx', clear
gen str7 kec2005 = substr(unit_id2005, 1, 7)
collapse (min) Ey, by(kec2005)
tempfile kx
save `kx'
import delimited "4. cleandata/snpk_kec_year_a3.csv", clear varnames(1) stringcols(1 9)
merge m:1 kec2005 using `kx', keep(master match)
count if _merge == 1
di as text "  RESULT (B) kecamatan-years without an exposure record (never exposed) = " r(N)
drop _merge
replace Ey = 0 if missing(Ey)
egen _u = tag(kec2005)
count if _u & Ey > 0 & Ey < 2006
di as text "  RESULT (B) kecamatan first shaken before 2006 (dropped) = " r(N)
drop if Ey > 0 & Ey < 2006
replace Ey = 0 if Ey > 2014                         // first shaken after the SNPK window: untreated throughout
count if _u & Ey > 0
di as text "  RESULT (B) treated kecamatan (first shaken 2006-2014) = " r(N)
count if _u & Ey == 0
di as text "  RESULT (B) control kecamatan = " r(N)
tab Ey if _u
drop _u
egen long unit = group(kec2005)
gen str4 kab4 = substr(kec2005, 1, 4)
egen kab_g = group(kab4)
egen fey = group(prov year)
evgen
foreach y in snpk_conf snpk_ident snpk_conf_kil {
    qui su `y' if Ey > 0 & rel == -1
    vrep B `y' `E' `r(mean)'
}
postclose `E'
di as text "  RESULT done"
log close
