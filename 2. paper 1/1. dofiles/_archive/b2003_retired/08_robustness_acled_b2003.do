version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_acled_b2003.log", replace text

di _dup(70) "="
di "08_robustness_acled_b2003.do  START  $S_DATE  $S_TIME"
di "Robustness: ACLED outcome — b2003 baseline"
di "NOTE: b2003 uses full 8-wave panel; ACLED covers only 2018/2021/2024 waves."
di _dup(70) "="

global B_TAGS_ACTIVE "b2003"
do "1. dofiles/08_robustness_acled.do"
global B_TAGS_ACTIVE ""

di ""
di "08_robustness_acled_b2003.do  DONE  $S_TIME"

log close
