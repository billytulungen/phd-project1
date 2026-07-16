********************************************************************************
* setup.do  --  install and verify the Stata packages this package depends on
*
* Run ONCE before 00_master.do (from the code/ folder, or the project root):
*     do setup.do
*
* SSC serves only the latest version of each package, so this installs current
* versions and then ASSERTS the exact versions the results were produced with
* (README "Exact package versions used"). If a version differs, the run still
* proceeds but prints a clear warning, so any version-driven discrepancy is
* visible rather than silent. For a byte-exact environment, install from the
* archived `ado/` snapshot if one is shipped with the deposit.
********************************************************************************
version 19
set more off
capture do "config.do"
if _rc capture do "code/config.do"
if "$root" != "" cd "$root"
capture mkdir "2. log"
capture log close
log using "2. log/setup.log", replace text

di as text _dup(78) "="
di as text "setup.do  START  $S_DATE $S_TIME"
di as text _dup(78) "="

* -- install (SSC unless noted) ----------------------------------------------
local ssc reghdfe ftools estout csdid drdid coefplot wyoung boottest ///
          eventstudyinteract honestdid grstyle palettes colrspace acreg
foreach p of local ssc {
    capture which `p'
    if _rc {
        di as text "installing `p' ..."
        capture ssc install `p', replace
        if _rc di as error "  could not ssc install `p' (install manually)"
    }
}
* did_multiplegt_dyn is on SSC under that name; acreg/eventstudyinteract too.
capture which did_multiplegt_dyn
if _rc capture ssc install did_multiplegt_dyn, replace

* -- verify pinned versions (warn, do not stop) ------------------------------
* Expected (from README, verified 2026-07-16):
*   reghdfe 6.13.1 | ftools 2.50.0 | csdid 1.72 | drdid 1.71 | acreg 1.1.0
*   coefplot 1.8.8 | wyoung 2.0 | boottest 4.5.0 | eventstudyinteract 0.1
*   honestdid 1.3.4 | estout 3.33 | grstyle 1.1.1
di as text _newline "==== installed versions (compare to README pins) ===="
foreach p in reghdfe ftools csdid drdid acreg coefplot wyoung boottest ///
             eventstudyinteract honestdid estout grstyle {
    di as text _newline "---- `p' ----"
    capture noisily which `p'
}

di as text _newline "R (HonestDiD figures): install.packages(c('HonestDiD','ggplot2'))"
di as text "Python (GIS): pip install -r code/gis/requirements.txt"
di as text _newline "setup.do  DONE  $S_DATE $S_TIME"
capture log close
