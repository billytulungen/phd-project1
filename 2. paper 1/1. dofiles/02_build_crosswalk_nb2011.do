version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/02_build_crosswalk_nb2011.log", replace text

di _dup(70) "="
di "02_build_crosswalk_nb2011.do  START  $S_DATE  $S_TIME"
di "Chain crosswalk — baseline nb2011 (5 waves: 2011–2024)"
di _dup(70) "="

capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di "  Building full chain crosswalk from scratch..."
    do "1. dofiles/auxiliary/build_chain_crosswalk.do"
}

capture confirm file "3. temp/chain_crosswalk_nb2011.csv"
if _rc == 0 {
    di "  chain_crosswalk_nb2011.csv already exists — skipping."
}
else {
    import delimited "3. temp/chain_crosswalk_to_2003.csv", clear ///
        varnames(1) stringcols(_all)
    keep if real(year_podes) >= 2011
    sort year_podes wave_id
    export delimited "3. temp/chain_crosswalk_nb2011.csv", replace
    qui count
    di "  chain_crosswalk_nb2011.csv saved: " r(N) " entries (waves 2011–2024)"
}

confirm file "3. temp/chain_crosswalk_nb2011.csv"
di ""
di "02_build_crosswalk_nb2011.do  DONE  $S_TIME"

log close
