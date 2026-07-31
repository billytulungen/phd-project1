version 19
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1"
local CW98 "00. rawdata/Crosswalks/village_crosswalk_1998_2013/"
local files : dir "`CW98'" files "*.dbf"
di "N province DBF files: `: word count `files''"
* inspect first file columns
local f1 : word 1 of `files'
import dbase "`CW98'`f1'", clear case(lower)
di "=== columns of `f1' ==="
ds
di "=== N obs ===" 
count
