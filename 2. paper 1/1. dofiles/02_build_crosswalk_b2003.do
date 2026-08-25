version 19
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/02_build_crosswalk_b2003.log", replace text

di _dup(70) "="
di "02_build_crosswalk_b2003.do  START  $S_DATE  $S_TIME"
di "Chain crosswalk — baseline b2003 (all 8 waves: 2002–2024)"
di _dup(70) "="

* Run full crosswalk; the "b2003" arg triggers an additional
* chain_crosswalk_b2003.csv save (filtered to waves >= 2002 = all waves)
capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc == 0 {
    di "  chain_crosswalk_to_2003.csv already exists — skipping rebuild."
    * Still produce the per-baseline file if missing
    capture confirm file "3. temp/chain_crosswalk_b2003.csv"
    if _rc != 0 {
        import delimited "3. temp/chain_crosswalk_to_2003.csv", clear ///
            varnames(1) stringcols(_all)
        export delimited "3. temp/chain_crosswalk_b2003.csv", replace
        qui count
        di "  chain_crosswalk_b2003.csv saved: " r(N) " entries"
    }
    else {
        di "  chain_crosswalk_b2003.csv already exists — skipping."
    }
}
else {
    di "  Building chain crosswalk from scratch..."
    do "1. dofiles/auxiliary/build_chain_crosswalk.do" "b2003"
}

confirm file "3. temp/chain_crosswalk_b2003.csv"
di ""
di "02_build_crosswalk_b2003.do  DONE  $S_TIME"

log close
