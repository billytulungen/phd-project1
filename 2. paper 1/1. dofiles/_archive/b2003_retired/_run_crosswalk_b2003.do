********************************************************************************
* _run_crosswalk_b2003.do
* Wrapper: run build_chain_crosswalk.do with baseline_tag = b2003, with logging.
* Output: 3. temp/chain_crosswalk_to_2003.csv + chain_crosswalk_b2003.csv
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/build_chain_crosswalk_b2003.log", replace text

do "1. dofiles/auxiliary/build_chain_crosswalk.do" "b2003"

log close
