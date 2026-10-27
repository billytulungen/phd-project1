********************************************************************************
* _run_crosswalk_native_2011.do
* Thin runner: build the native id_parent_2011 crosswalk.
* Output: 3. temp/chain_crosswalk_to_2011.csv
********************************************************************************
* Project root: use the PROJECT_ROOT environment variable if set, otherwise the
* author's path. Added 2026-08-25 so replicators need not edit hundreds of
* files. NB: Stata reads environment variables with `: environment NAME`;
* "$PROJECT_ROOT" would be a Stata global macro, not the environment variable.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
do "1. dofiles/auxiliary/build_chain_crosswalk_native.do" 2011
