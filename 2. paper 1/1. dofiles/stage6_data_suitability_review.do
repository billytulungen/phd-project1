/*
Stage 6: Data Suitability Review for Promoter Discussion

This wrapper runs the Python synthesis script. It does not estimate any model
and does not modify raw data.
*/

clear all
set more off

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

local py "/usr/bin/python3"
local script "`root'/1. dofiles/stage6_data_suitability_review.py"

display as text "Running Stage 6 data suitability review..."
shell "`py'" "`script'"

display as result "Stage 6 finished. Outputs are in 5. output/tables and 5. output/drafts."
