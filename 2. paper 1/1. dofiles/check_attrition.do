version 19
set more off

local data "/Users/billytulungen/PhD Project/2. paper 1/4. cleandata"

********************************************************************************
* Check attrition across PODES waves
********************************************************************************

* --- Load unbalanced panel (all obs, including non-balanced) ---
use "`data'/podes_panel_unbalanced.dta", clear

* Identify the year/wave variable
describe
