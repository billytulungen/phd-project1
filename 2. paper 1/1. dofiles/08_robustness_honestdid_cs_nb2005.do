version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_honestdid_cs_nb2005.log", replace text

di "08_robustness_honestdid_cs_nb2005.do  START  $S_TIME"
global B_TAGS_ACTIVE "nb2005"
do "1. dofiles/08_robustness_honestdid_cs.do"
global B_TAGS_ACTIVE ""
di "08_robustness_honestdid_cs_nb2005.do  DONE  $S_TIME"

log close
