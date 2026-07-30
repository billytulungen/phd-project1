********************************************************************************
* stage4_deep_verification.do
* Purpose : Run Stage 4 deep verification of Stage 3 variable mapping.
* Notes   : Inventory/verification only. Does not alter raw data.
********************************************************************************

version 19
clear all
set more off

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

capture log close
log using "2. log/stage4_deep_verification_stata_wrapper.log", replace text

di as text "Running Stage 4 deep verification Python script..."
shell python3 "1. dofiles/stage4_deep_verification.py"

di as text "Stage 4 deep verification wrapper completed."
log close
