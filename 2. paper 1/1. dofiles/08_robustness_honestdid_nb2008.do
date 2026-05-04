version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_honestdid_nb2008.log", replace text

di _dup(70) "="
di "08_robustness_honestdid_nb2008.do  START  $S_DATE  $S_TIME"
di "Robustness: HonestDiD sensitivity — nb2008 baseline"
di _dup(70) "="

global B_TAGS_ACTIVE "nb2008"
do "1. dofiles/08_robustness_honestdid.do"
global B_TAGS_ACTIVE ""

di ""
di "08_robustness_honestdid_nb2008.do  DONE  $S_TIME"

log close
