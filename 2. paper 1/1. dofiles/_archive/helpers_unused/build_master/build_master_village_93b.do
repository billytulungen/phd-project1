********************************************************************************
* Combines PODES with District Master Dataset to Create Village-Level Dataset
	* Aggregates village data up to 1993 village borders
********************************************************************************

clear all
set more off 

********************************************************************************
* Open clean PODES data
********************************************************************************

use "cleandata/podes", clear

********************************************************************************
* Creating village code for unique ID-name combos
	* Note: merged on id2002 nm2002 for PODES 2003, so use those instead of 
	* id2003 and nm2003
********************************************************************************

egen idnm1993 = group(id1993 nm1993)
egen idnm1996 = group(id1996 nm1996)
egen idnm2000 = group(id2000 nm2000)
egen idnm2002 = group(id2002 nm2002)
egen idnm2005 = group(id2005 nm2005)
egen idnm2008 = group(id2008_1 nm2008_1)
egen idnm2011 = group(id2011_1 nm2011_1)
egen idnm2014 = group(id2014 nm2014_1)
	
********************************************************************************
* Identifying village splits and amalgamations
********************************************************************************

* Number of duplicate village observations per year 
	* (indicative of splits and amalgamations)
	
foreach x in 2014 2011_1 2008_1 2005 2002 2000 1996 1993 {
	if "`x'" == "2014" {
		local tag 2014_1
	}
	else {
		local tax `x'
	}
	qui bys id`x' nm`tag' year: gen n_copies_`x' = _N
}	

gen vlg_split_00b = n_copies_2014 < n_copies_2011_1 | ///
					n_copies_2011_1 < n_copies_2008_1 | ///
					n_copies_2008_1 < n_copies_2005 | ///
					n_copies_2005 < n_copies_2002 | ///
					n_copies_2002 < n_copies_2000
				
gen vlg_amalg1_00b = n_copies_2014 > n_copies_2011_1 | ///
					 n_copies_2011_1 > n_copies_2008_1 | ///
					 n_copies_2008_1 > n_copies_2005 | ///
					 n_copies_2005 > n_copies_2002 | ///
					 n_copies_2002 > n_copies_2000
					 
gen vlg_split_93b = n_copies_2014 < n_copies_2011_1 | ///
					n_copies_2011_1 < n_copies_2008_1 | ///
					n_copies_2008_1 < n_copies_2005 | ///
					n_copies_2005 < n_copies_2002 | ///
					n_copies_2002 < n_copies_2000 | ///
					n_copies_2000 < n_copies_1996 | ///
					n_copies_1996 < n_copies_1993
				
gen vlg_amalg1_93b = n_copies_2014 > n_copies_2011_1 | ///
					 n_copies_2011_1 > n_copies_2008_1 | ///
					 n_copies_2008_1 > n_copies_2005 | ///
					 n_copies_2005 > n_copies_2002 | ///
					 n_copies_2002 > n_copies_2000 | ///
					 n_copies_2000 > n_copies_1996 | ///
					 n_copies_1996 > n_copies_1993			 

* Number of older villages spanned by newer village	

bys idnm1996 idnm1993 year: gen pair_96_93 = _n == 1 	
bys idnm1996 year: egen n_dist93_spannedby_dist96 = total(pair_96_93)

bys idnm2000 idnm1996 year: gen pair_00_96 = _n == 1 	
bys idnm2000 year: egen n_dist96_spannedby_dist00 = total(pair_00_96)	

bys idnm2002 idnm2000 year: gen pair_02_00 = _n == 1 	
bys idnm2002 year: egen n_dist00_spannedby_dist02 = total(pair_02_00)	

bys idnm2005 idnm2000 year: gen pair_05_00 = _n == 1 	
bys idnm2005 year: egen n_dist00_spannedby_dist05 = total(pair_05_00)

bys idnm2008 idnm2000 year: gen pair_08_00 = _n == 1 	
bys idnm2008 year: egen n_dist00_spannedby_dist08 = total(pair_08_00)	
	
bys idnm2011 idnm2000 year: gen pair_11_00 = _n == 1 	
bys idnm2011 year: egen n_dist00_spannedby_dist11 = total(pair_11_00)	

bys idnm2014 idnm2000 year: gen pair_14_00 = _n == 1 	
bys idnm2014 year: egen n_dist00_spannedby_dist14 = total(pair_14_00)	

gen vlg_amalg2_00b = n_dist00_spannedby_dist02 > 1 | ///
					 n_dist00_spannedby_dist05 > 1 | ///
					 n_dist00_spannedby_dist08 > 1 | ///
					 n_dist00_spannedby_dist11 > 1 | ///
					 n_dist00_spannedby_dist14 > 1
					 
gen vlg_amalg2_93b = n_dist93_spannedby_dist96 > 1 | ///
					 n_dist96_spannedby_dist00 > 1 | ///
					 n_dist00_spannedby_dist02 > 1 | ///
					 n_dist00_spannedby_dist05 > 1 | ///
					 n_dist00_spannedby_dist08 > 1 | ///
					 n_dist00_spannedby_dist11 > 1 | ///
					 n_dist00_spannedby_dist14 > 1	
					 
* Indicator for village that ever amalgamated
				 
gen vlg_amalg_00b = vlg_amalg1_00b | vlg_amalg2_00b
gen vlg_amalg_93b = vlg_amalg1_93b | vlg_amalg2_93b

bys idnm2000 year: egen temp = max(vlg_amalg_00b)
replace vlg_amalg_00b = temp
drop temp

bys idnm1993 year: egen temp = max(vlg_amalg_93b)
replace vlg_amalg_93b = temp
drop temp

* Drop villages that ever amalgamated

drop if vlg_amalg_93b

* Tidying

unab vars: vlg_amalg* n_copies* pair_* n_dist00_span* pop_1993-n_hh_2014

unab vars_to_exclude: bps_*					  

drop `: list vars - vars_to_exclude' 

drop main_income_agri main_income_mining main_income_industr ///
	 main_income_whretail main_income_trans main_income_services ///
	 main_income_other land_area_industr frac_area_industr

********************************************************************************
* Identify aggregated villages that span multiple 2014 districts
	* Assign to 2014 district that hosted majority of village residents in 2014
********************************************************************************

assert !mi(idnm1993,bps_2014)

egen tag = tag(idnm1993 bps_2014)
bys idnm1993: egen n_dist = total(tag)
tab n_dist
	// only 0.11% of obs
	
cap drop *distr_pop *max_bps_2014

bys idnm1993 year bps_2014: egen distr_pop = total(pop) if n_dist > 1
by idnm1993 year: egen max_distr_pop = max(distr_pop) if n_dist > 1
by idnm1993: egen max_bps_2014 = ///
	max(bps_2014*(distr_pop == max_distr_pop)*(year == 2014)) if n_dist > 1

assert !mi(max_bps_2014) if n_dist > 1
replace bps_2014 = max_bps_2014 if n_dist > 1

drop tag n_dist *distr_pop *max_bps_2014

********************************************************************************
* Number of 2014 villages contained within 2000 village borders
********************************************************************************

bys idnm2000 year: gen numvlgs14 = _N
tab numvlgs14
//nmvlgs14 = 1 for xxxx% of sample

********************************************************************************
* Aggregating variables to 1993 borders
	* Creates a consistent unit of analysis
	* "93b" = "1993 borders"
********************************************************************************

* Population and Number of Households (2014 imputed for both)

foreach v in pop n_hh {
		
	gen `v'_temp = .

	sort idnm1993 year `v'
	by   idnm1993 year: replace `v'_temp = `v' if year == 1993 & _n == 1
	
	sort idnm1996 year `v'
	by   idnm1996 year: replace `v'_temp = `v' if year == 1996 & _n == 1

	sort idnm2000 year `v'
	by   idnm2000 year: replace `v'_temp = `v' if year == 1999 & _n == 1

	sort idnm2002 year `v'
	by   idnm2002 year: replace `v'_temp = `v' if year == 2002 & _n == 1

	sort idnm2005 year `v'
	by   idnm2005 year: replace `v'_temp = `v' if year == 2005 & _n == 1

	sort idnm2008 year `v'
	by   idnm2008 year: replace `v'_temp = `v' if year == 2008 & _n == 1

	sort idnm2011 year `v' 
	by   idnm2011 year: replace `v'_temp = `v' if year == 2011 & _n == 1
	by   idnm2011 year: replace `v'_temp = `v' if year == 2014 & _n == 1
					
	bys idnm1993 year: egen `v'_93b = total(`v'_temp), missing

	drop `v'_temp

}

* Public goods and services (and households)

foreach v in n_dr n_mwiv n_mwiv_all n_dr_off n_mwiv_off ///
			 n_hosp n_hosp_mat n_polindes n_puskesmas n_heal_cntr ///
			 n_poliklinik n_schl_kind_pub n_schl_prm_pub n_schl_jrsec_pub ///
			 n_schl_srsec_pub n_schl_sec_pub n_schl_kind_prv ///
			 n_schl_prm_prv n_schl_jrsec_prv n_schl_srsec_prv n_schl_sec_prv ///
			 n_schl_prv n_schl_kind n_schl_prm n_schl_jrsec n_schl_srsec ///
			 n_schl_sec n_dent n_posyandu n_poskesdes ///
			 n_hh_elec_pln n_hh_elec_nonpln {

	qui gen `v'_temp = .
	qui bys idnm1993 year: replace `v'_temp = `v' if year == 1993 & _n == 1
	qui bys idnm1996 year: replace `v'_temp = `v' if year == 1996 & _n == 1
	qui bys idnm2000 year: replace `v'_temp = `v' if year == 1999 & _n == 1
	qui bys idnm2002 year: replace `v'_temp = `v' if year == 2002 & _n == 1
	qui bys idnm2005 year: replace `v'_temp = `v' if year == 2005 & _n == 1
	qui bys idnm2008 year: replace `v'_temp = `v' if year == 2008 & _n == 1
	qui bys idnm2011 year: replace `v'_temp = `v' if year == 2011 & _n == 1
	qui bys idnm2014 year: replace `v'_temp = `v' if year == 2014 & _n == 1
	
	qui bys idnm1993 year: egen `v'_93b = total(`v'_temp), missing
	
	qui drop `v'_temp

}

* Impute missing doctors, midwives, offices, public kindergartens in 2011

foreach v in n_dr_93b n_mwiv_93b n_mwiv_all_93b n_dr_off_93b n_mwiv_off_93b ///
			 n_heal_cntr_93b n_schl_kind_pub_93b {

	foreach y in 2008 2014 {
		qui gen temp_`y' = `v' if year == `y'
		qui bys idnm1993: egen `v'_`y' = mode(temp_`y')
		qui drop temp_`y'
	}
	
	qui replace `v' = (`v'_2008 + `v'_2014)/2 if year == 2011 & mi(`v')
	qui drop `v'_2008 `v'_2014
	
}

gen rd_asph_grvl = rd_asph | rd_grvl if !mi(rd_asph,rd_grvl)

foreach v in poly_avail pusk_avail hosp_avail hosp_mat_avail ///
			 dr_avail dent_avail mwiv_avail mwiv_all_avail ///
			 dr_off_avail mwiv_off_avail heal_cntr_avail ///
			 schl_kind_pub_avail schl_prm_pub_avail schl_jrsec_pub_avail ///
			 schl_srsec_pub_avail schl_sec_pub_avail ///
			 rd_asph rd_grvl rd_asph_grvl rd_dirt rd_othr rd_pass ///
			 rd_light rd_light_gov police {
	
	qui bys idnm1993 year: egen `v'_93b = max(`v')			 
			 
}

* Missing in 1993		 

foreach v in n_dent n_mwiv n_mwiv_all n_posyandu n_poskesdes n_polindes {
	qui replace `v'_93b = . if year == 1993
}

* Missing in 1996		 

foreach v in n_dent n_posyandu n_poskesdes {
	qui replace `v'_93b = . if year == 1996
}

* Missing in 1999		 

foreach v in n_poskesdes n_dr n_mwiv n_mwiv_all n_dent {
	qui replace `v'_93b = . if year == 1999
}

* Missing in 2002		 

foreach v in n_dent n_poskesdes {
	qui replace `v'_93b = . if year == 2002
}

* Missing in 2005		 

foreach v in n_dent n_poskesdes {
	qui replace `v'_93b = . if year == 2005
}

* Missing in 2008		 

foreach v in n_hosp n_hosp_mat n_puskesmas n_poliklinik n_heal_cntr ///
			 n_dr_off n_mwiv_off {
	qui replace `v'_93b = . if year == 2008
}

* (No variables missing in 2011)	

* (No variables missing in 2014)	

********************************************************************************
* Collapse to single observation per village-year by 1993 borders
********************************************************************************

sort idnm1993 year pop_93b, stable

by idnm1993 year: keep if _n == 1

drop bps_1997 bps_1998 bps_2000 bps_2001 bps_2003 
drop id19* nm19* pop n_hh 
	 
drop n_dr-hh_TVant rd_asph_grvl 
	 	
********************************************************************************
* Per capita variables 
********************************************************************************		 

foreach v in n_dr n_mwiv n_mwiv_all n_dr_off n_mwiv_off ///
			 n_hosp n_hosp_mat n_polindes n_puskesmas n_heal_cntr ///
			 n_poliklinik n_schl_kind_pub n_schl_prm_pub n_schl_jrsec_pub ///
			 n_schl_srsec_pub n_schl_sec_pub n_schl_kind_prv ///
			 n_schl_prm_prv n_schl_jrsec_prv n_schl_srsec_prv n_schl_sec_prv ///
			 n_schl_prv n_schl_kind n_schl_prm n_schl_jrsec n_schl_srsec ///
			 n_schl_sec n_dent n_posyandu n_poskesdes {

	qui gen `v'_pc = (10^3)*`v'_93b/pop_93b		 

}	

********************************************************************************
* Year-specific variables
********************************************************************************

sort idnm1993 year

local v pop

foreach y in 1993 1996 1999 2002 2005 2008 2011 2014 {

	cap drop `v'_`y'
	qui gen `v'_temp = `v'_93b if year == `y'
	qui by idnm1993: egen `v'_`y' = mode(`v'_temp)
	qui drop `v'_temp

}

foreach y in 1993 1996 1999 2002 2005 2008 2011 2014 {

	la var pop_`y' "Village Population in `y'"

}

********************************************************************************
* Renaming variables
********************************************************************************

foreach v in pop n_hh n_hh_elec_pln n_hh_elec_nonpln ///
			 rd_asph rd_grvl rd_asph_grvl rd_dirt rd_othr rd_pass ///
			 rd_light rd_light_gov police ///
			 pusk_avail poly_avail hosp_avail hosp_mat_avail {
			 
	ren `v'_93b `v'

}

* Population 

la var pop "Village Population (1993 borders)"

* Population in thousands

gen pop_thou = pop/(10^3)
la var pop_thou "Village Population (Thousands)"

********************************************************************************
* Merge with district crosswalk
********************************************************************************

merge m:1 bps_2014 using "cleandata/district_crosswalk", update replace
	assert _merge != 1
	tab bps_2014 if _merge == 2
	drop if _merge == 2
	drop _merge
	
********************************************************************************
* Merge with master district-level dataset
	* Impute 2000 (1999) DAU rev using 2001 DAU rev (used as control in regs)
	* Impute 2000 (1999) ethfrac using 2000 ethfrac
********************************************************************************

* Merge

merge m:1 bps_2014 year using "cleandata/master_district", update
	assert _merge != 1 if year > 2000	
	tab bps_2014 if inlist(year,1999,2002,2005,2008,2011,2014) & _merge == 2	
	// 6372
	// 9411
	drop if _merge == 2
	drop _merge

	
la var pop_00b "District Population (2000 Borders)"

********************************************************************************
* Impute missing district variables in 2000 (1999)
	* Assume no splits in 2000 (true)
********************************************************************************

order bps_2014 bps_2000 year numdist anynewdist numdist_aut ///
	land_area_00b yr_1st_split_00b island1 island2 inout

foreach v in numdist numdist_aut {
	replace `v' = 1 if year <= 1999
}

sort bps_2000 year, stable

foreach v in land_area_00b yr_1st_split_00b island1 island2 inout {
	by bps_2000: egen temp = mode(`v')
	qui replace `v' = temp if year <= 1999
	drop temp
}

********************************************************************************
* Identify villages located in parent district vs. child district
********************************************************************************

* Use year_established, which refers to 2014 district borders

assert !mi(year_est)
assert year_est != 2000

cap drop parent
cap drop child

gen parent = year_est <= 1999
gen child  = year_est >  1999

********************************************************************************
* Identify villages located in parent district vs. child district according to 
	* borders in year of FIRST split
********************************************************************************	
	
* Temporary variable: year of 1st split

gen yr_first_split = .
by bps_2000: egen min_year_est = min(year_est) if year_est >= 2000
by bps_2000: egen temp = mode(min_year_est)
replace yr_first_split = temp
drop min_year_est temp

* Earlist establishment year of districts within 20x borders
	
forval yr = 2001/2014 {
	bys bps_`yr': egen min_year_est_`yr' = min(year_est)
}

sort bps_2000 year bps_2014

* Identify parent and child districts in year of FIRST split
	
gen parent_1st_split = .
gen child_1st_split  = .
forval yr = 2001/2014 {
	assert !mi(min_year_est_`yr')
	assert min_year_est_`yr' != 2000
	qui replace parent_1st_split = min_year_est_`yr' <= 1999 ///
		if min_year_est_`yr' <= yr_first_split
	qui replace child_1st_split = min_year_est_`yr' > 1999 ///
		if min_year_est_`yr' <= yr_first_split	
}

drop min_year_est*

* Redefine parent_1st_split and child_1st_split for districts with:
	* multiple splits in consecutive years before 1st moratorium
	* OR multiple splits in consecutive years after 1st moratorium
	* AND necessary backcasting is available

foreach b in 1105 1410 7401 {
	replace parent_1st_split = parent if bps_2000 == `b'
	replace child_1st_split  = child  if bps_2000 == `b'		
}

********************************************************************************
* More Labeling
********************************************************************************

la var n_dr_pc         "Doctors per 1,000 People" 
la var n_mwiv_pc       "Midwives per 1,000 People" 
la var n_dent_pc       "Dentists per 1,000 People" 
la var n_hosp_pc       "Hospitals per 1,000 People" 
la var n_hosp_mat_pc   "Maternity Hospitals per 1,000 People" 
la var n_posyandu_pc   "Posyandus per 1,000 People" 
la var n_poliklinik_pc "Polyclinics per 1,000 People" 
la var n_polindes_pc   "Polindes per 1,000 People" 
la var n_puskesmas_pc  "Primary Health Care Centers per 1,000 People"
la var n_poskesdes_pc  "Poskesdes per 1,000 People"

la var pusk_avail 	  "Primary Health Care Center Available in Village"
la var poly_avail 	  "Polyclinic Available in Village"
la var hosp_avail 	  "Hospital Available in Village"
la var hosp_mat_avail "Maternity Hospital Available in Village"

la var n_schl_kind_pc  "Kindergartens per 1,000 People" 
la var n_schl_prm_pc   "Primary Schools per 1,000 People" 
la var n_schl_sec_pc   "Secondary Schools per 1,000 People"
la var n_schl_jrsec_pc "Jr.\ Secondary Schools per 1,000 People" 
la var n_schl_srsec_pc "Sr.\ Secondary Schools per 1,000 People"

la var n_schl_kind_pub_pc  "Public Kindergartens per 1,000 People" 
la var n_schl_prm_pub_pc   "Public Primary Schools per 1,000 People" 
la var n_schl_sec_pub_pc   "Public Secondary Schools per 1,000 People"
la var n_schl_jrsec_pub_pc "Public Jr.\ Secondary Schools per 1,000 People" 
la var n_schl_srsec_pub_pc "Public Sr.\ Secondary Schools per 1,000 People"

la var n_schl_prv_pc       "Private Schools per 1,000 People" 
la var n_schl_kind_prv_pc  "Private Kindergartens per 1,000 People" 
la var n_schl_prm_prv_pc   "Private Primary Schools per 1,000 People" 
la var n_schl_sec_prv_pc   "Private Secondary Schools per 1,000 People"
la var n_schl_jrsec_prv_pc "Private Jr.\ Secondary Schools per 1,000 People" 
la var n_schl_srsec_prv_pc "Private Sr.\ Secondary Schools per 1,000 People"

la var rd_asph 		"Main Road Made of Asphalt" 
la var rd_grvl 		"Main Road Made of Gravel" 
la var rd_dirt 		"Main Road Made of Dirt" 
la var rd_othr 		"Main Road Made of Other Material" 
la var rd_asph_grvl "Main Road Made of Asphalt or Gravel"
la var rd_pass		"Main Road Passable Year Round"
la var rd_light 	"Lighting on Main Road"
la var rd_light_gov "Lighting on Main Road - Govt. Electricity"
la var police		"Police Station in Village"

********************************************************************************
* Organizing
********************************************************************************

* Drop all tempvars

cap drop __00*

* Sort and order

sort idnm1993 year, stable

order bps_2014 bps_2000 idnm1993 year yr_1st_split_L1

********************************************************************************
* Save
********************************************************************************

//qui compress

save "cleandata/master_village_93b", replace


	



