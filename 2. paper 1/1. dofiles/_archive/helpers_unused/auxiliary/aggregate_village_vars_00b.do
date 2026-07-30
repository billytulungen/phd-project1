********************************************************************************
* Aggregate Village Variables to District Level
	* Started from cleaned 00b (2000 borders) sample
********************************************************************************

** Locals **

* Variables to convert to shares at district level
local sharevars	rd_asph rd_asph_grvl rd_pass rd_light rd_light_gov ///
				dr_avail mwiv_avail mwiv_all_avail dr_off_avail mwiv_off_avail ///
				pusk_avail poly_avail heal_cntr_avail schl_kind_pub_avail ///
				schl_prm_pub_avail schl_sec_pub_avail 			
				
* Variables	to sum across villages in district			
local sumvars_educ n_schl_kind_pub n_schl_prm_pub n_schl_sec_pub 
local sumvars_heal n_dr n_mwiv n_mwiv_all n_dr_off n_mwiv_off ///
				   n_puskesmas n_poliklinik n_heal_cntr
local sumvars `sumvars_educ' `sumvars_heal'		

** Preliminaries **

* Indicator for district-level sample
qui bys bps_2014 year: gen distr_samp = _n == 1

** Sort by District and Year **

sort bps_2014 year, stable

** Aggregate Population of Merged Villages **

cap drop agg_pop
qui by bps_2014 year: egen agg_pop = total(pop), missing

** Aggregate Stock Variables **

* Share of villages w/ feature X
foreach v of local sharevars {
	qui by bps_2014 year: egen av_`v' = mean(`v')
}	

* # Structures, structures per capita (per 10,000 people)
foreach v of local sumvars {
	qui by bps_2014 year: egen agg_`v' = total(`v'_00b), missing
	qui gen agg_`v'_pc = (10^4)*agg_`v'/agg_pop
}	

** Public Goods Index **
	* Standardize each outcome by baseline (2002) mean and SD
	* Take average of standardized outcomes
	
foreach v in agg_n_schl_kind_pub_pc agg_n_schl_prm_pub_pc agg_n_schl_sec_pub_pc ///
			 agg_n_dr_pc agg_n_mwiv_all_pc agg_n_heal_cntr_pc av_rd_asph {
	qui sum `v' if distr_samp & year == 2002
	qui gen `v'_std = (`v' - r(mean))/r(sd)
}

qui egen pubgood_index = rowmean(*_std) if distr_samp	
qui gen agg_pubgood_index = pubgood_index

** Public Goods Index Excluding One Outcome at a Time **

qui egen agg_pubgood_index_ex_kind = ///
	rowmean(agg_n_schl_prm_pub_pc_std ///
			agg_n_schl_sec_pub_pc_std agg_n_dr_pc_std agg_n_mwiv_all_pc_std ///
			agg_n_heal_cntr_pc_std av_rd_asph_std) if distr_samp
			
qui egen agg_pubgood_index_ex_prm = ///
	rowmean(agg_n_schl_kind_pub_pc_std ///
			agg_n_schl_sec_pub_pc_std agg_n_dr_pc_std agg_n_mwiv_all_pc_std ///
			agg_n_heal_cntr_pc_std av_rd_asph_std) if distr_samp
			
qui egen agg_pubgood_index_ex_sec = ///
	rowmean(agg_n_schl_kind_pub_pc_std agg_n_schl_prm_pub_pc_std ///
			agg_n_dr_pc_std agg_n_mwiv_all_pc_std ///
			agg_n_heal_cntr_pc_std av_rd_asph_std) if distr_samp
			
qui egen agg_pubgood_index_ex_dr = ///
	rowmean(agg_n_schl_kind_pub_pc_std agg_n_schl_prm_pub_pc_std ///
			agg_n_schl_sec_pub_pc_std agg_n_mwiv_all_pc_std ///
			agg_n_heal_cntr_pc_std av_rd_asph_std) if distr_samp
			
qui egen agg_pubgood_index_ex_mwiv = ///
	rowmean(agg_n_schl_kind_pub_pc_std agg_n_schl_prm_pub_pc_std ///
			agg_n_schl_sec_pub_pc_std agg_n_dr_pc_std ///
			agg_n_heal_cntr_pc_std av_rd_asph_std) if distr_samp
			
qui egen agg_pubgood_index_ex_heal = ///
	rowmean(agg_n_schl_kind_pub_pc_std agg_n_schl_prm_pub_pc_std ///
			agg_n_schl_sec_pub_pc_std agg_n_dr_pc_std agg_n_mwiv_all_pc_std ///
			av_rd_asph_std) if distr_samp
			
qui egen agg_pubgood_index_ex_rd = ///
	rowmean(agg_n_schl_kind_pub_pc_std agg_n_schl_prm_pub_pc_std ///
			agg_n_schl_sec_pub_pc_std agg_n_dr_pc_std agg_n_mwiv_all_pc_std ///
			agg_n_heal_cntr_pc_std) if distr_samp
			
qui drop *_std
			 
** Flow Versions of Aggregate Stock Variables **

* First create year-specific variables

foreach v of local sharevars {
	forval y = 1999(3)2014 {
		qui gen temp = av_`v' if year == `y'
		qui by bps_2014: replace temp = temp[_n-1] if !mi(temp[_n-1])
		qui by bps_2014: gen av_`v'_`y' = temp[_N]		
		qui drop temp
	}
}

foreach v of local sumvars {
	forval y = 1999(3)2014 {
		qui gen temp = agg_`v'_pc if year == `y'
		qui by bps_2014: replace temp = temp[_n-1] if !mi(temp[_n-1])
		qui by bps_2014: gen agg_`v'_pc_`y' = temp[_N]		
		qui drop temp
	}
}

local v agg_pubgood_index
forval y = 1999(3)2014 {
	qui gen temp = `v' if year == `y'
	qui by bps_2014: replace temp = temp[_n-1] if !mi(temp[_n-1])
	qui by bps_2014: gen `v'_`y' = temp[_N]		
	qui drop temp
}

* Calculate average annual change
	* "anchg" instead of "avanchg" to shorten var names

* Share: 2000-2, 2003-5, 2006-8, 2009-11, 2012-14 
foreach v of local sharevars {
	qui gen anchg5_av_`v' = .
	qui replace anchg5_av_`v' = (av_`v'_2002 - av_`v'_1999)/3 if year == 2002
	qui replace anchg5_av_`v' = (av_`v'_2005 - av_`v'_2002)/3 if year == 2005
	qui replace anchg5_av_`v' = (av_`v'_2008 - av_`v'_2005)/3 if year == 2008
	qui replace anchg5_av_`v' = (av_`v'_2011 - av_`v'_2008)/3 if year == 2011
	qui replace anchg5_av_`v' = (av_`v'_2014 - av_`v'_2011)/3 if year == 2014
}

* Sum: 2000-2, 2003-5, 2006-8, 2009-11, 2012-14 
foreach v of local sumvars_educ {
	qui gen anchg5_agg_`v'_pc = .
	qui replace anchg5_agg_`v'_pc = ///
		(agg_`v'_pc_2002 - agg_`v'_pc_1999)/3 if year == 2002
	qui replace anchg5_agg_`v'_pc = ///
		(agg_`v'_pc_2005 - agg_`v'_pc_2002)/3 if year == 2005
	qui replace anchg5_agg_`v'_pc = ///
		(agg_`v'_pc_2008 - agg_`v'_pc_2005)/3 if year == 2008
	qui replace anchg5_agg_`v'_pc = ///
		(agg_`v'_pc_2011 - agg_`v'_pc_2008)/3 if year == 2011
	qui replace anchg5_agg_`v'_pc = ///
		(agg_`v'_pc_2014 - agg_`v'_pc_2011)/3 if year == 2014
} 

* Sum: 2000-2, 2003-5, 2006-11, 2012-14
foreach v in n_dr_off n_mwiv_off n_puskesmas n_poliklinik n_heal_cntr {
	qui gen anchg7_agg_`v'_pc = .
	qui replace anchg7_agg_`v'_pc = ///
		(agg_`v'_pc_2002 - agg_`v'_pc_1999)/3 if year == 2002
	qui replace anchg7_agg_`v'_pc = ///
		(agg_`v'_pc_2005 - agg_`v'_pc_2002)/3 if year == 2005
	qui replace anchg7_agg_`v'_pc = ///
		(agg_`v'_pc_2011 - agg_`v'_pc_2005)/6 if year == 2011
	qui replace anchg7_agg_`v'_pc = ///
		(agg_`v'_pc_2014 - agg_`v'_pc_2011)/3 if year == 2014	
}

* Long differences: 1999-2014
foreach v in agg_n_schl_kind_pub_pc agg_n_schl_prm_pub_pc agg_n_schl_sec_pub_pc ///
			 agg_n_heal_cntr_pc av_rd_asph agg_pubgood_index {	
	qui gen `v'_ld9914 = `v'_2014 - `v'_1999
}

* Long differences: 2002-2014
foreach v in agg_n_dr_pc agg_n_mwiv_all_pc {
	qui gen `v'_ld0214 = `v'_2014 - `v'_2002
}
	 
** Drop Year-Specific Variables **

foreach v of local sharevars {
	forval y = 1999(3)2014 {
		qui drop av_`v'_`y' 
	}
}

foreach v of local sumvars {
	forval y = 1999(3)2014 {
		qui drop agg_`v'_pc_`y'
	}
}

** Create Total # Public Schools (avail & pc) **

* District level

gen agg_n_schl_pub_pc = ///
		agg_n_schl_kind_pub_pc + agg_n_schl_prm_pub_pc + agg_n_schl_sec_pub_pc
		
gen av_schl_pub_avail =	///
	av_schl_kind_pub_avail | av_schl_prm_pub_avail | av_schl_sec_pub_avail ///
	if !mi(av_schl_kind_pub_avail,av_schl_prm_pub_avail,av_schl_sec_pub_avail)
	
* Village level

gen n_schl_pub_pc = n_schl_kind_pub_pc + n_schl_prm_pub_pc + n_schl_sec_pub_pc
		
gen schl_pub_avail = ///
	schl_kind_pub_avail | schl_prm_pub_avail | schl_sec_pub_avail ///
	if !mi(schl_kind_pub_avail,schl_prm_pub_avail,schl_sec_pub_avail)	

** Public Goods Index - Short List of Outcomes **
	* Standardize each outcome by baseline (2002) mean and SD
	* Take average of standardized outcomes
	
foreach v in agg_n_schl_pub_pc ///
			 agg_n_dr_pc agg_n_mwiv_all_pc agg_n_heal_cntr_pc av_rd_asph {
	qui sum `v' if distr_samp & year == 2002
	qui gen `v'_std = (`v' - r(mean))/r(sd)
}

qui egen pubgood_index_short = rowmean(*_std) if distr_samp	
qui gen agg_pubgood_index_short = pubgood_index_short
qui drop *_std


