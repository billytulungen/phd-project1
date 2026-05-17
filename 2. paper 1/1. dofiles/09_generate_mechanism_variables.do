********************************************************************************
* 09_generate_mechanism_variables.do
* Purpose : Generate mechanism variables for earthquake -> mechanisms -> conflict
*           using PODES panels and, when prepared micro/aggregate files exist,
*           Susenas mechanism panels.
*
* Outputs :
*   4. cleandata/mechanism_podes_b2003.dta
*   4. cleandata/mechanism_podes_nb2005.dta
*   4. cleandata/mechanism_susenas_prepared.dta        [only if input exists]
*   5. output/tables/mechanism_variable_inventory.xlsx
*   5. output/tables/mechanism_variable_inventory.csv
*
* Notes :
*   - PODES b2003 waves : 2003 2005 2008 2011 2014 2018 2021 2024
*   - PODES nb2005 waves:      2005 2008 2011 2014 2018 2021 2024
*   - Susenas raw .dta files are not bundled in this project folder as of
*     2026-05-17. If a prepared Susenas panel is added at the path below,
*     this do-file will generate household/district-level mechanism variables.
********************************************************************************

version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

capture mkdir "2. log"
capture mkdir "4. cleandata"
capture mkdir "5. output/tables"

local logts = subinstr(subinstr("$S_DATE $S_TIME", " ", "_", .), ":", "-", .)
log using "2. log/09_generate_mechanism_variables_`logts'.log", replace text

* ------------------------------------------------------------------------------
* Input files
* ------------------------------------------------------------------------------
local podes_b2003  "4. cleandata/podes_mmi_b2003.dta"
local podes_nb2005 "4. cleandata/podes_mmi_native_b2005.dta"

* Optional user-prepared Susenas panel. Expected unit can be district-year or
* village-year, but it must include year and a geographic id. See Section C.
local susenas_prepared_in "4. cleandata/susenas_mechanism_prepared_input.dta"

* Layout-derived candidate inventory produced from questionnaire/layout audit.
local susenas_candidates "5. output/tables/susenas_mechanism_layout_candidates.csv"

* Outputs
local out_podes_b2003   "4. cleandata/mechanism_podes_b2003.dta"
local out_podes_nb2005  "4. cleandata/mechanism_podes_nb2005.dta"
local out_susenas       "4. cleandata/mechanism_susenas_prepared.dta"
local out_inventory_dta "5. output/tables/mechanism_variable_inventory.dta"
local out_inventory_csv "5. output/tables/mechanism_variable_inventory.csv"
local out_inventory_xls "5. output/tables/mechanism_variable_inventory.xlsx"
local out_suscand_csv   "5. output/tables/susenas_mechanism_candidate_periods.csv"
local out_suscand_xls   "5. output/tables/susenas_mechanism_candidate_periods.xlsx"

confirm file "`podes_b2003'"
confirm file "`podes_nb2005'"

* ------------------------------------------------------------------------------
* Helpers
* ------------------------------------------------------------------------------
capture program drop _zbywave
program define _zbywave
    syntax varname(numeric), GENerate(name)
    tempvar mu sd
    bysort year_podes: egen double `mu' = mean(`varlist')
    bysort year_podes: egen double `sd' = sd(`varlist')
    gen double `generate' = (`varlist' - `mu') / `sd' if `sd' > 0 & !mi(`varlist')
end

capture program drop _ensure_var
program define _ensure_var
    syntax name
    capture confirm variable `namelist'
    if _rc {
        gen double `namelist' = .
    }
end

capture program drop _post_inventory
program define _post_inventory
    syntax varname, HANDLE(name) SOURCE(string) DOMAIN(string) DESC(string) CODE(string) BASE(string)

    capture confirm variable podes_wave
    if !_rc {
        quietly levelsof podes_wave if !mi(`varlist'), local(years)
    }
    else {
        quietly levelsof year_podes if !mi(`varlist'), local(years)
    }
    local period ""
    if "`years'" != "" {
        local period "`years'"
    }
    else {
        local period "not generated / all missing"
    }

    post `handle' ("`source'") ("`domain'") ("`varlist'") ///
        (`"`desc'"') (`"`code'"') ("`base'") ("`period'")
end

tempname inv
postfile `inv' str20 source str36 domain str48 variable ///
    str220 description str260 generation_rule str16 base str80 years_available ///
    using "`out_inventory_dta'", replace


********************************************************************************
**# A. PODES mechanism generation
********************************************************************************

capture program drop build_podes_mechanisms
program define build_podes_mechanisms
    syntax, INfile(string) OUTfile(string) BASE(string) HANDLE(name)

    use "`infile'", clear

    if "`base'" == "b2003" {
        * In the harmonized file, PODES 2003 is internally stored as year_podes
        * 2002 because the field window starts in 2002. For reporting, expose it
        * as podes_wave = 2003.
        keep if inlist(year_podes, 2002, 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024)
    }
    else if "`base'" == "nb2005" {
        keep if inlist(year_podes, 2005, 2008, 2011, 2014, 2018, 2021, 2024)
    }
    else {
        di as error "Unknown base: `base'"
        exit 198
    }

    gen int podes_wave = year_podes
    replace podes_wave = 2003 if year_podes == 2002
    label var podes_wave "PODES wave label used in paper (2002 internal wave reported as 2003)"

    * Keep core identifiers, treatment, outcome, and PODES source components.
    foreach v in year_podes id_parent_2003 village_code province region kec desa ///
        prov_id_2003 region_id_2003 kec_id_2003 desa_id_2003 ///
        D_exposure_interval D_exposure_interval7 n_exposed_years D_exposure_rate ///
        L1_mmi_mean L2_mmi_mean L3_mmi_mean L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 ///
        L_mmi_mean L_D_mmi6 conflict_any conflict_intergroup conflict_warga ///
        conflict_desa conflict_suku pop n_hh n_puskesmas n_schl_prm n_schl_sec ///
        any_hh_elec rd_asph internet mblphn police dist_district_cap ///
        dist_nearest_district_cap in_sample {
        capture confirm variable `v'
        if _rc {
            gen double `v' = .
        }
    }

    * Basic scale variables.
    gen double mech_ln_pop = ln(pop) if pop > 0
    label var mech_ln_pop "Mechanism: log population"

    gen double mech_ln_hh = ln(n_hh) if n_hh > 0
    label var mech_ln_hh "Mechanism: log number of households"

    gen double mech_hh_size = pop / n_hh if pop >= 0 & n_hh > 0
    label var mech_hh_size "Mechanism: average household size"

    * Opportunity cost: human capital and service access.
    gen double mech_puskesmas_pc10k = 10000 * n_puskesmas / pop if pop > 0
    label var mech_puskesmas_pc10k "Mechanism: puskesmas per 10,000 population"

    gen double mech_prm_school_pc10k = 10000 * n_schl_prm / pop if pop > 0
    label var mech_prm_school_pc10k "Mechanism: primary schools per 10,000 population"

    gen double mech_sec_school_pc10k = 10000 * n_schl_sec / pop if pop > 0
    label var mech_sec_school_pc10k "Mechanism: secondary schools per 10,000 population"

    gen double mech_total_school_pc10k = 10000 * (n_schl_prm + n_schl_sec) / pop ///
        if pop > 0 & !mi(n_schl_prm, n_schl_sec)
    label var mech_total_school_pc10k "Mechanism: primary + secondary schools per 10,000 population"

    gen double mech_sec_to_prm_school = n_schl_sec / n_schl_prm if n_schl_prm > 0
    label var mech_sec_to_prm_school "Mechanism: secondary-to-primary school ratio"

    gen byte mech_has_puskesmas = (n_puskesmas > 0) if !mi(n_puskesmas)
    label var mech_has_puskesmas "Mechanism: any puskesmas"

    gen byte mech_has_primary_school = (n_schl_prm > 0) if !mi(n_schl_prm)
    label var mech_has_primary_school "Mechanism: any primary school"

    gen byte mech_has_secondary_school = (n_schl_sec > 0) if !mi(n_schl_sec)
    label var mech_has_secondary_school "Mechanism: any secondary school"

    * Connectivity and local monitoring/state-capacity proxies.
    gen byte mech_no_electricity = (any_hh_elec == 0) if !mi(any_hh_elec)
    label var mech_no_electricity "Mechanism: no household electricity in village"

    gen byte mech_no_asphalt_road = (rd_asph == 0) if !mi(rd_asph)
    label var mech_no_asphalt_road "Mechanism: main road not asphalt"

    gen byte mech_no_internet = (internet == 0) if !mi(internet)
    label var mech_no_internet "Mechanism: no internet access/facility"

    gen byte mech_no_mobile_signal = (mblphn == 0) if !mi(mblphn)
    label var mech_no_mobile_signal "Mechanism: no mobile phone signal/access"

    gen byte mech_has_police = (police == 1) if !mi(police)
    label var mech_has_police "Mechanism: police/security post available"

    gen double mech_dist_district_cap = dist_district_cap
    label var mech_dist_district_cap "Mechanism: distance to district capital"

    gen double mech_neg_dist_district_cap = -dist_district_cap if !mi(dist_district_cap)
    label var mech_neg_dist_district_cap "Mechanism: negative distance to district capital"

    * Standardized components within PODES wave.
    foreach v in mech_ln_pop any_hh_elec rd_asph internet mblphn police ///
        mech_puskesmas_pc10k mech_prm_school_pc10k mech_sec_school_pc10k ///
        mech_total_school_pc10k mech_neg_dist_district_cap {
        capture drop z_`v'
        _zbywave `v', gen(z_`v')
    }

    egen double mech_opp_basic_services = rowmean(z_any_hh_elec ///
        z_mech_puskesmas_pc10k z_mech_prm_school_pc10k z_mech_sec_school_pc10k)
    egen byte ncomp_opp_basic_services = rownonmiss(z_any_hh_elec ///
        z_mech_puskesmas_pc10k z_mech_prm_school_pc10k z_mech_sec_school_pc10k)
    replace mech_opp_basic_services = . if ncomp_opp_basic_services < 2
    label var mech_opp_basic_services "Mechanism index: basic services / opportunity cost"

    egen double mech_opp_connectivity = rowmean(z_rd_asph z_internet z_mblphn z_mech_neg_dist_district_cap)
    egen byte ncomp_opp_connectivity = rownonmiss(z_rd_asph z_internet z_mblphn z_mech_neg_dist_district_cap)
    replace mech_opp_connectivity = . if ncomp_opp_connectivity < 2
    label var mech_opp_connectivity "Mechanism index: road/digital/market connectivity"

    egen double mech_opp_human_capital = rowmean(z_mech_prm_school_pc10k ///
        z_mech_sec_school_pc10k z_mech_puskesmas_pc10k)
    egen byte ncomp_opp_human_capital = rownonmiss(z_mech_prm_school_pc10k ///
        z_mech_sec_school_pc10k z_mech_puskesmas_pc10k)
    replace mech_opp_human_capital = . if ncomp_opp_human_capital < 2
    label var mech_opp_human_capital "Mechanism index: school and health human-capital access"

    egen double mech_state_capacity = rowmean(z_police z_rd_asph z_internet z_mech_neg_dist_district_cap)
    egen byte ncomp_state_capacity = rownonmiss(z_police z_rd_asph z_internet z_mech_neg_dist_district_cap)
    replace mech_state_capacity = . if ncomp_state_capacity < 2
    label var mech_state_capacity "Mechanism index: local monitoring/state capacity proxy"

    egen double mech_opp_overall = rowmean(mech_opp_basic_services ///
        mech_opp_connectivity mech_opp_human_capital)
    egen byte ncomp_opp_overall = rownonmiss(mech_opp_basic_services ///
        mech_opp_connectivity mech_opp_human_capital)
    replace mech_opp_overall = . if ncomp_opp_overall < 2
    label var mech_opp_overall "Mechanism index: overall PODES opportunity-cost proxy"

    * Directional resource-stress versions. Higher = weaker access / larger stress.
    foreach v in mech_opp_basic_services mech_opp_connectivity mech_opp_human_capital mech_opp_overall {
        gen double stress_`v' = -`v'
        label var stress_`v' "Resource stress version of `v' (higher = worse access)"
    }

    * Minimal direct PODES social-capital proxies available in current harmonized panel.
    * Richer social-capital variables (gotong royong, associations, collective security)
    * require adding their raw PODES components to clean_podes_0024.do or a raw-wave
    * extraction step; they are listed in the inventory workbook.
    gen double mech_social_order_proxy = mech_state_capacity
    label var mech_social_order_proxy "Mechanism proxy: social order/monitoring capacity"

    egen double mech_contact_opportunity = rowmean(z_rd_asph z_internet z_mblphn z_mech_ln_pop)
    label var mech_contact_opportunity "Mechanism proxy: contact/interaction opportunity"

    compress
    save "`outfile'", replace

    * Post variable inventory from actual nonmissing years in this generated file.
    _post_inventory mech_ln_pop, handle(`handle') source("PODES") domain("scale") ///
        desc("Log population; controls for village scale and exposure to interaction.") ///
        code("ln(pop)") base("`base'")
    _post_inventory mech_ln_hh, handle(`handle') source("PODES") domain("scale") ///
        desc("Log number of households; household-scale exposure/market size proxy.") ///
        code("ln(n_hh)") base("`base'")
    _post_inventory mech_hh_size, handle(`handle') source("PODES") domain("scale") ///
        desc("Average household size; demographic scale/stress proxy.") ///
        code("pop / n_hh") base("`base'")
    _post_inventory mech_puskesmas_pc10k, handle(`handle') source("PODES") domain("opportunity cost") ///
        desc("Health-service access intensity.") ///
        code("10000 * n_puskesmas / pop") base("`base'")
    _post_inventory mech_prm_school_pc10k, handle(`handle') source("PODES") domain("opportunity cost") ///
        desc("Primary-school access intensity.") ///
        code("10000 * n_schl_prm / pop") base("`base'")
    _post_inventory mech_sec_school_pc10k, handle(`handle') source("PODES") domain("opportunity cost") ///
        desc("Secondary-school access intensity.") ///
        code("10000 * n_schl_sec / pop") base("`base'")
    _post_inventory mech_total_school_pc10k, handle(`handle') source("PODES") domain("opportunity cost") ///
        desc("Total primary and secondary school access intensity.") ///
        code("10000 * (n_schl_prm + n_schl_sec) / pop") base("`base'")
    _post_inventory mech_sec_to_prm_school, handle(`handle') source("PODES") domain("opportunity cost") ///
        desc("Relative secondary-school availability.") ///
        code("n_schl_sec / n_schl_prm") base("`base'")
    _post_inventory mech_has_puskesmas, handle(`handle') source("PODES") domain("opportunity cost") ///
        desc("Any puskesmas/public health center in village.") ///
        code("n_puskesmas > 0") base("`base'")
    _post_inventory mech_has_primary_school, handle(`handle') source("PODES") domain("opportunity cost") ///
        desc("Any primary school in village.") ///
        code("n_schl_prm > 0") base("`base'")
    _post_inventory mech_has_secondary_school, handle(`handle') source("PODES") domain("opportunity cost") ///
        desc("Any secondary school in village.") ///
        code("n_schl_sec > 0") base("`base'")
    _post_inventory mech_no_electricity, handle(`handle') source("PODES") domain("resource stress") ///
        desc("Electricity deprivation proxy.") ///
        code("any_hh_elec == 0") base("`base'")
    _post_inventory mech_no_asphalt_road, handle(`handle') source("PODES") domain("resource stress") ///
        desc("Transport/access deprivation proxy.") ///
        code("rd_asph == 0") base("`base'")
    _post_inventory mech_no_internet, handle(`handle') source("PODES") domain("resource stress") ///
        desc("Digital-information deprivation proxy.") ///
        code("internet == 0") base("`base'")
    _post_inventory mech_no_mobile_signal, handle(`handle') source("PODES") domain("resource stress") ///
        desc("Mobile-connectivity deprivation proxy.") ///
        code("mblphn == 0") base("`base'")
    _post_inventory mech_has_police, handle(`handle') source("PODES") domain("coordination / monitoring") ///
        desc("Police/security post available; local monitoring/state capacity proxy.") ///
        code("police == 1") base("`base'")
    _post_inventory mech_dist_district_cap, handle(`handle') source("PODES") domain("connectivity") ///
        desc("Distance to district capital.") ///
        code("dist_district_cap") base("`base'")
    _post_inventory mech_opp_basic_services, handle(`handle') source("PODES") domain("opportunity cost index") ///
        desc("Wave-standardized index of electricity, health, primary schools, and secondary schools.") ///
        code("rowmean(z(any_hh_elec), z(puskesmas_pc10k), z(primary_school_pc10k), z(secondary_school_pc10k)); require >=2 components") base("`base'")
    _post_inventory mech_opp_connectivity, handle(`handle') source("PODES") domain("opportunity cost index") ///
        desc("Wave-standardized index of road, internet, mobile signal, and closeness to district capital.") ///
        code("rowmean(z(rd_asph), z(internet), z(mblphn), z(-dist_district_cap)); require >=2 components") base("`base'")
    _post_inventory mech_opp_human_capital, handle(`handle') source("PODES") domain("opportunity cost index") ///
        desc("Wave-standardized index of school and health access.") ///
        code("rowmean(z(primary_school_pc10k), z(secondary_school_pc10k), z(puskesmas_pc10k)); require >=2 components") base("`base'")
    _post_inventory mech_state_capacity, handle(`handle') source("PODES") domain("coordination / monitoring") ///
        desc("Wave-standardized proxy for local state/monitoring capacity.") ///
        code("rowmean(z(police), z(rd_asph), z(internet), z(-dist_district_cap)); require >=2 components") base("`base'")
    _post_inventory mech_opp_overall, handle(`handle') source("PODES") domain("opportunity cost index") ///
        desc("Overall PODES opportunity-cost proxy.") ///
        code("rowmean(mech_opp_basic_services, mech_opp_connectivity, mech_opp_human_capital); require >=2 components") base("`base'")
    _post_inventory stress_mech_opp_basic_services, handle(`handle') source("PODES") domain("resource stress") ///
        desc("Resource-stress version of basic services index; higher means worse access.") ///
        code("-mech_opp_basic_services") base("`base'")
    _post_inventory stress_mech_opp_connectivity, handle(`handle') source("PODES") domain("resource stress") ///
        desc("Resource-stress version of connectivity index; higher means worse access.") ///
        code("-mech_opp_connectivity") base("`base'")
    _post_inventory stress_mech_opp_human_capital, handle(`handle') source("PODES") domain("resource stress") ///
        desc("Resource-stress version of human-capital index; higher means worse access.") ///
        code("-mech_opp_human_capital") base("`base'")
    _post_inventory stress_mech_opp_overall, handle(`handle') source("PODES") domain("resource stress") ///
        desc("Resource-stress version of overall opportunity-cost index; higher means worse access.") ///
        code("-mech_opp_overall") base("`base'")
    _post_inventory mech_social_order_proxy, handle(`handle') source("PODES") domain("social capital proxy") ///
        desc("Proxy for social order/monitoring capacity from currently harmonized PODES variables.") ///
        code("mech_state_capacity") base("`base'")
    _post_inventory mech_contact_opportunity, handle(`handle') source("PODES") domain("interaction opportunity") ///
        desc("Proxy for contact/interactions through scale and connectivity.") ///
        code("rowmean(z(rd_asph), z(internet), z(mblphn), z(ln(pop)))") base("`base'")
end

di as text _newline "Generating PODES mechanisms for b2003..."
build_podes_mechanisms, infile("`podes_b2003'") outfile("`out_podes_b2003'") ///
    base("b2003") handle(`inv')

di as text _newline "Generating PODES mechanisms for nb2005..."
build_podes_mechanisms, infile("`podes_nb2005'") outfile("`out_podes_nb2005'") ///
    base("nb2005") handle(`inv')


********************************************************************************
**# B. Susenas mechanism generation if prepared panel exists
********************************************************************************

capture confirm file "`susenas_prepared_in'"
if _rc {
    di as result _newline "Susenas prepared input not found:"
    di as result "  `susenas_prepared_in'"
    di as result "Skipping Susenas data generation. The candidate inventory will still be exported from layout audit."

    post `inv' ("Susenas") ("status") ("susenas_generation_status") ///
        ("Susenas raw/prepared data not found in project folder; only questionnaire/layout candidates are available.") ///
        ("Add prepared panel at 4. cleandata/susenas_mechanism_prepared_input.dta with year + geography + mechanism components.") ///
        ("b2003/nb2005") ("layout years available: 2003 2005 2008 2011(questionnaire only) 2014 2018 2021 2023")
}
else {
    use "`susenas_prepared_in'", clear

    * Expected variables are intentionally transparent. Missing variables are
    * created as all missing so the code can run while documenting coverage.
    foreach v in year pov_rate ln_pce food_share emp_rate unemp_rate ///
        school_enroll_rate health_complaint_rate outpatient_rate ///
        social_assist_rate electricity_rate safe_water_rate sanitation_rate ///
        credit_access_rate internet_rate {
        capture confirm variable `v'
        if _rc gen double `v' = .
    }

    capture rename year year_susenas
    capture gen year_susenas = year if mi(year_susenas)
    gen int year_podes = year_susenas

    foreach v in pov_rate ln_pce food_share emp_rate unemp_rate ///
        school_enroll_rate health_complaint_rate outpatient_rate ///
        social_assist_rate electricity_rate safe_water_rate sanitation_rate ///
        credit_access_rate internet_rate {
        capture drop z_`v'
        bysort year_podes: egen double _mu_`v' = mean(`v')
        bysort year_podes: egen double _sd_`v' = sd(`v')
        gen double z_`v' = (`v' - _mu_`v') / _sd_`v' if _sd_`v' > 0 & !mi(`v')
        drop _mu_`v' _sd_`v'
    }

    egen double sus_opp_income = rowmean(z_ln_pce z_emp_rate z_credit_access_rate)
    egen byte ncomp_sus_opp_income = rownonmiss(z_ln_pce z_emp_rate z_credit_access_rate)
    replace sus_opp_income = . if ncomp_sus_opp_income < 2
    label var sus_opp_income "Susenas mechanism: income/employment/credit opportunity-cost index"

    egen double sus_resource_stress = rowmean(z_pov_rate z_food_share z_unemp_rate z_health_complaint_rate)
    egen byte ncomp_sus_resource_stress = rownonmiss(z_pov_rate z_food_share z_unemp_rate z_health_complaint_rate)
    replace sus_resource_stress = . if ncomp_sus_resource_stress < 2
    label var sus_resource_stress "Susenas mechanism: resource stress/vulnerability index"

    egen double sus_basic_services = rowmean(z_electricity_rate z_safe_water_rate z_sanitation_rate z_internet_rate)
    egen byte ncomp_sus_basic_services = rownonmiss(z_electricity_rate z_safe_water_rate z_sanitation_rate z_internet_rate)
    replace sus_basic_services = . if ncomp_sus_basic_services < 2
    label var sus_basic_services "Susenas mechanism: household basic-services index"

    egen double sus_human_capital = rowmean(z_school_enroll_rate z_outpatient_rate)
    egen byte ncomp_sus_human_capital = rownonmiss(z_school_enroll_rate z_outpatient_rate)
    replace sus_human_capital = . if ncomp_sus_human_capital < 1
    label var sus_human_capital "Susenas mechanism: education/health utilization index"

    compress
    save "`out_susenas'", replace

    foreach v in sus_opp_income sus_resource_stress sus_basic_services sus_human_capital {
        quietly levelsof year_podes if !mi(`v'), local(yrs_`v')
    }

    post `inv' ("Susenas") ("opportunity cost") ("sus_opp_income") ///
        ("Income/employment/credit opportunity-cost index from prepared Susenas panel.") ///
        ("rowmean(z(ln_pce), z(emp_rate), z(credit_access_rate)); require >=2 components") ///
        ("b2003/nb2005") ("`yrs_sus_opp_income'")
    post `inv' ("Susenas") ("resource stress") ("sus_resource_stress") ///
        ("Poverty, food-share, unemployment, and health-complaint stress index from prepared Susenas panel.") ///
        ("rowmean(z(pov_rate), z(food_share), z(unemp_rate), z(health_complaint_rate)); require >=2 components") ///
        ("b2003/nb2005") ("`yrs_sus_resource_stress'")
    post `inv' ("Susenas") ("basic services") ("sus_basic_services") ///
        ("Household basic-services index from prepared Susenas panel.") ///
        ("rowmean(z(electricity_rate), z(safe_water_rate), z(sanitation_rate), z(internet_rate)); require >=2 components") ///
        ("b2003/nb2005") ("`yrs_sus_basic_services'")
    post `inv' ("Susenas") ("human capital") ("sus_human_capital") ///
        ("Education/health utilization index from prepared Susenas panel.") ///
        ("rowmean(z(school_enroll_rate), z(outpatient_rate)); require >=1 component") ///
        ("b2003/nb2005") ("`yrs_sus_human_capital'")
}


********************************************************************************
**# C. Export layout-derived Susenas candidate periods
********************************************************************************

capture confirm file "`susenas_candidates'"
if !_rc {
    preserve
        import delimited using "`susenas_candidates'", clear varnames(1) stringcols(_all)
        capture destring year, replace
        keep if inlist(year, 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2023)

        * Export variable-level Susenas candidate periods. This is an audit table:
        * it does not claim harmonization is complete, but it shows which raw
        * questionnaire/layout variables recur and in which years.
        tempfile susraw
        save `susraw', replace
        tostring year, gen(year_str) force
        replace variable = strlower(strtrim(variable))
        replace label = strtrim(label)
        bysort mechanism_domain variable label (year): egen years_available = concat(year_str), punct(", ")
        bysort mechanism_domain variable label: gen n_years_available = _N
        bysort mechanism_domain variable label: keep if _n == 1
        order mechanism_domain variable label years_available n_years_available source_file sheet
        export delimited using "`out_suscand_csv'", replace
        export excel using "`out_suscand_xls'", firstrow(variables) sheet("Susenas candidates") replace

        use `susraw', clear
        tempfile suscand
        save `suscand', replace

        levelsof mechanism_domain, local(domains)
        foreach d of local domains {
            use `suscand', clear
            keep if mechanism_domain == "`d'"
            quietly levelsof year, local(yrs)
            quietly count
            local n = r(N)
            post `inv' ("Susenas layout") ("`d'") ("layout_candidates") ///
                ("`n' questionnaire/layout variables matched to this mechanism domain; use these to build raw Susenas components.") ///
                ("See 5. output/tables/susenas_mechanism_layout_candidates.csv for variable names, labels, source files, and repeated years.") ///
                ("b2003/nb2005") ("`yrs'")
        }
    restore
}

postclose `inv'


********************************************************************************
**# D. Final inventory export
********************************************************************************

use "`out_inventory_dta'", clear
sort source domain variable base
export delimited using "`out_inventory_csv'", replace
export excel using "`out_inventory_xls'", firstrow(variables) sheet("Generated variables") replace

di as text _newline(2) "DONE."
di as text "PODES b2003 mechanism data : `out_podes_b2003'"
di as text "PODES nb2005 mechanism data: `out_podes_nb2005'"
di as text "Inventory CSV             : `out_inventory_csv'"
di as text "Inventory Excel           : `out_inventory_xls'"

log close
