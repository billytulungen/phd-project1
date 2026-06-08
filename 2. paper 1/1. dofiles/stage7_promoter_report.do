/*
Stage 7: Promoter report on Theory of Change and data suitability.

This wrapper runs the Python synthesis script. It does not estimate any model
and does not modify raw data.
*/

clear all
set more off

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

local py "/usr/bin/python3"
local script "`root'/1. dofiles/stage7_promoter_report.py"

display as text "Running Stage 7 promoter report..."
shell "`py'" "`script'"

display as result "Stage 7 finished. Outputs are in 5. output/drafts, 5. output/tables, and 5. output/figures."
