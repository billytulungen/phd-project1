********************************************************************************
* stage5_panel_feasibility.do
* Purpose : Run Stage 5 panel feasibility and harmonization strategy.
* Notes   : Assessment only. Does not clean, harmonize, or alter raw data.
********************************************************************************

version 19
clear all
set more off

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

capture log close
log using "2. log/stage5_panel_feasibility_stata_wrapper.log", replace text

di as text "Running Stage 5 panel feasibility Python script..."
shell python3 "1. dofiles/stage5_panel_feasibility.py"

di as text "Stage 5 panel feasibility wrapper completed."
log close
