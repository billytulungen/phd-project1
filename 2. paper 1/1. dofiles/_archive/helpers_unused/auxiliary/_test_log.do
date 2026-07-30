version 19
unicode encoding set "utf-8"
set more off
capture log close chain_xw
log using "/Users/billytulungen/PhD Project/2. paper 1/2. log/build_chain_crosswalk.log", replace text name(chain_xw)
di "=== INNER DO-FILE RUNNING ==="
di "CWD = " c(pwd)

local CW98 "00. rawdata/Crosswalks/village_crosswalk_1998_2013/"
local files_98_13 : dir "`CW98'" files "*.dbf"
di "DBF count = " `: word count `files_98_13''

log close chain_xw
