********************************************************************************
* 82a_freeze_pap_v3.do
* Writes the Stata checksum of the frozen PAP v3 to quality_reports/PAP_v3_FROZEN_stata.txt ("checksum filelen"),
* which 82_, 84_, 85_ and 86_ verify before running on real data. Refuses to overwrite an existing freeze file.
* The SHA-256 of the same document is in quality_reports/PAP_v3_FROZEN.sha256.
* Output: quality_reports/PAP_v3_FROZEN_stata.txt
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/82a_freeze_pap_v3.log", replace text

local pap "quality_reports/PAP_v3_asset_income_2026-10-19.md"
local out "quality_reports/PAP_v3_FROZEN_stata.txt"
capture confirm file "`out'"
if !_rc {
    di as error "`out' already exists: PAP v3 is already frozen; not overwritten."
    exit 602
}
checksum "`pap'"
local ck = r(checksum)
local fl = r(filelen)
file open fh using "`out'", write text
file write fh "`ck' `fl'" _n
file close fh
di as result "PAP v3 frozen: Stata checksum `ck', file length `fl'"
log close
