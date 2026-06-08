********************************************************************************
* stage3_variable_mapping.do
* Purpose : Run Stage 3 preliminary variable mapping catalogs.
* Notes   : This is an inventory/catalog task only. It does not alter raw data.
********************************************************************************

version 19
clear all
set more off

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

capture log close
log using "2. log/stage3_variable_mapping_stata_wrapper.log", replace text

di as text "Running Stage 3 variable mapping Python script..."
shell python3 "1. dofiles/stage3_variable_mapping.py"

di as text "Stage 3 variable mapping wrapper completed."
log close
