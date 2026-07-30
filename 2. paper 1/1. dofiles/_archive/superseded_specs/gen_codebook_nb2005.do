********************************************************************************
* gen_codebook_nb2005.do
* Generate an AEA-style CODEBOOK for the canonical analysis panel: variable name,
* type, label, source, N nonmissing, and value range for the analysis variables.
* Metadata + aggregates only (no confidential row-level values).
* Output: 2. log/gen_codebook_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/gen_codebook_nb2005.log", replace text

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
di as text "==== CANONICAL ANALYSIS PANEL: podes_mmi_p2005_b2005.dta (id_parent_2005) ===="
di as text "  N obs: " _N "   N vars: " c(k)

* ---- identifiers ----
di as text ""
di as text "==== IDENTIFIERS & KEYS ===="
foreach v in village_code year_podes id_parent_2005 in_sample wave_num g_wave {
    capture confirm variable `v'
    if !_rc {
        local lbl : variable label `v'
        local ty  : type `v'
        di as text "  `v' | `ty' | `lbl'"
    }
}

* ---- analysis variables: name | type | label | Nnonmiss | min | max ----
di as text ""
di as text "==== ANALYSIS VARIABLES (name | type | label | Nnonmiss | min | max) ===="
local anvars conflict_intergroup conflict_any conflict_warga conflict_desa ///
    conflict_suku mmi_mean L_mmi_mean L1_mmi_mean D_mmi6 L_D_mmi6 ///
    pop n_hh any_hh_elec rd_asph internet police n_puskesmas n_schl_prm ///
    dist_district_cap crime_theft crime_robbery crime_assault
foreach v of local anvars {
    capture confirm variable `v'
    if !_rc {
        local lbl : variable label `v'
        local ty  : type `v'
        quietly count if !missing(`v')
        local nn = r(N)
        quietly summarize `v'
        di as text "  `v' | `ty' | `lbl' | N=`nn' | [" %9.3g r(min) ", " %9.3g r(max) "]"
    }
}

* ---- full variable inventory (name + label only; metadata) ----
di as text ""
di as text "==== FULL VARIABLE INVENTORY (name | label) ===="
describe, fullnames

di as text ""
di as text "==== DONE ===="
log close
