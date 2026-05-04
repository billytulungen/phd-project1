/*===========================================================================
  99_ctrl_misscheck.do
  Purpose: check % non-missing for candidate control variables per wave,
           per baseline.
===========================================================================*/

cd "/Users/billytulungen/PhD Project/2. paper 1"

local extra_ctrls "L_n_hh L_internet L_mblphn L_police L_n_puskesmas"

local dta1 "4. cleandata/podes_mmi_native_b2005.dta"
local tag1 "nb2005"
local dta2 "4. cleandata/podes_mmi_native_b2008.dta"
local tag2 "nb2008"
local dta3 "4. cleandata/podes_mmi_native_b2011.dta"
local tag3 "nb2011"
local dta4 "4. cleandata/podes_mmi_b2003.dta"
local tag4 "b2003"

forvalues i = 1/4 {

    use "`dta`i''", clear

    di as text ""
    di as text "======================================================"
    di as text "BASELINE: `tag`i''   Dataset: `dta`i''"
    di as text "======================================================"

    levelsof year_podes, local(waves)

    foreach v of local extra_ctrls {

        capture confirm variable `v'
        if _rc != 0 {
            di as text "  `v'  NOT IN DATASET"
            continue
        }

        di as text "  --- `v' ---"
        di as text "  wave    n_nonmiss   n_tot    pct_nonmiss"

        foreach w of local waves {
            qui count if year_podes == `w'
            local n_tot = r(N)
            qui count if year_podes == `w' & !missing(`v')
            local n_nm  = r(N)
            if `n_tot' > 0 {
                local pct = string(`n_nm' / `n_tot' * 100, "%6.1f")
            }
            else {
                local pct = "  N/A"
            }
            di as text "  `w'    `n_nm'   `n_tot'    `pct'%"
        }
    }
}

di as text ""
di as text "======================================================"
di as text "MISSCHECK COMPLETE"
di as text "======================================================"
