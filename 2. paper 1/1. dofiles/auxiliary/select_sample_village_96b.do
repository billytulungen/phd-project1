********************************************************************************
* Sample Selection for Regressions 
********************************************************************************

********************************************************************************
* Coding error/inconsistency for doctors, midwives, dentists in PODES 2000
	* n_dr only takes values 4,5,6
	* n_mwiv only takes values 5,6
	* n_dent only takes values 12, 13, 14
********************************************************************************

foreach v in n_dr n_mwiv n_mwiv_all n_dent {
	cap replace `v' = . if year == 1999
	cap replace `v'_96b = . if year == 1999
	cap replace `v'_pc = . if year == 1999
	cap replace avan5_`v' = . if year == 1999
	cap replace avan5_`v'_pc = . if year == 1999
}

********************************************************************************
* Trim villages with extreme annual population growth rates 
	* (questionable time series indicates incorrect merge)
********************************************************************************	

sort idnm1996 year	
	
gen pop_g = .

by idnm1996: replace pop_g = (100/3)*(log(pop) - log(pop[_n-1]))

by idnm1996: egen min_pop_g = min(pop_g)
by idnm1996: egen max_pop_g = max(pop_g)

local hi = 25
local lo = -25

drop if min_pop_g < `lo' | max_pop_g > `hi' 	

********************************************************************************
* Trim villages with large population increases followed by large decreases
	* (or vice versa)
********************************************************************************

sort idnm1996 year

local g = 10  // % change in pop

by idnm1996: gen updown = ///
	( pop_g > `g' & pop_g[_n+1] < -`g' & !mi(pop_g,pop_g[_n+1]) ) | ///
	( pop_g < -`g' & pop_g[_n+1] > `g' & !mi(pop_g,pop_g[_n+1]) )
						
by idnm1996: egen updown_vlg = max(updown)

drop if updown_vlg						

drop pop_g min_pop_g max_pop_g updown*

********************************************************************************
* Trim villages with large or implausible changes in public goods
	* (questionable time series indicates incorrect merge)
********************************************************************************

* Public primary schools

local v n_schl_prm_pub

local n = 3  // single change in number
local m = 3  // per capita level (thousands)

qui by idnm1996: gen `v'_out_`n' = ///
	( abs(`v'_96b - `v'_96b[_n-1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n-1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n-1]) & year >= 1999 ) | ///
	( abs(`v'_96b - `v'_96b[_n+1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n+1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n+1]) & year >= 1996 )

qui by idnm1996: egen `v'_out_`n'_vlg = max(`v'_out_`n')

drop if `v'_out_`n'_vlg

* Public secondary schools

local v n_schl_sec_pub

local n = 3  // single change in number
local m = 3  // per capita level (thousands)

qui by idnm1996: gen `v'_out_`n' = ///
	( abs(`v'_96b - `v'_96b[_n-1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n-1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n-1]) & year >= 1999 ) | ///
	( abs(`v'_96b - `v'_96b[_n+1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n+1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n+1]) & year >= 1996 )

qui by idnm1996: egen `v'_out_`n'_vlg = max(`v'_out_`n')

drop if `v'_out_`n'_vlg

* Doctors

local v n_dr

local n = 10 // single change in number
local m = 3  // per capita level (thousands)

qui by idnm1996: gen `v'_out_`n' = ///
	( abs(`v'_96b - `v'_96b[_n-1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n-1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n-1]) & year >= 2005 ) | ///
	( abs(`v'_96b - `v'_96b[_n+1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n+1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n+1]) & year >= 2002 )		

qui by idnm1996: egen `v'_out_`n'_vlg = max(`v'_out_`n')

drop if `v'_out_`n'_vlg

local n = 4 // single change in number
local m = 8  // per capita level (thousands)

qui by idnm1996: gen `v'_out_`n' = ///
	( abs(`v'_96b - `v'_96b[_n-1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n-1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n-1]) & year >= 2005 ) | ///
	( abs(`v'_96b - `v'_96b[_n+1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n+1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n+1]) & year >= 2002 )			

qui by idnm1996: egen `v'_out_`n'_vlg = max(`v'_out_`n')

drop if `v'_out_`n'_vlg

* Midwives

local v n_mwiv //n_mwiv_all

local n = 3 // single change in number
local m = 10  // per capita level (thousands)

qui by idnm1996: gen `v'_out_`n' = ///
	( abs(`v'_96b - `v'_96b[_n-1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n-1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n-1]) & year >= 2005 ) | ///
	( abs(`v'_96b - `v'_96b[_n+1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n+1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n+1]) & year >= 2002 )			

qui by idnm1996: egen `v'_out_`n'_vlg = max(`v'_out_`n')

drop if `v'_out_`n'_vlg

local n = 10 // single change in number
local m = 8  // per capita level (thousands)

qui by idnm1996: gen `v'_out_`n' = ///
	( abs(`v'_96b - `v'_96b[_n-1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n-1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n-1]) & year >= 2005 ) | ///
	( abs(`v'_96b - `v'_96b[_n+1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n+1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n+1]) & year >= 2002 )			

qui by idnm1996: egen `v'_out_`n'_vlg = max(`v'_out_`n')

drop if `v'_out_`n'_vlg

* Puskesmas

local v n_puskesmas

local n = 4 // single change in number 
local m = 7  // per capita level (thousands)

qui by idnm1996: gen `v'_out_`n' = ///
	( abs(`v'_96b - `v'_96b[_n+1]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n+1] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n+1]) & year >= 2002 ) | ///
	( abs(`v'_96b - `v'_96b[_n+2]) >= `n' & ///
		(`v'_pc > `m' | `v'_pc[_n+2] > `m') & ///
		!mi(`v'_96b,`v'_96b[_n+2]) & year >= 2002 )

qui by idnm1996: egen `v'_out_`n'_vlg = max(`v'_out_`n')

drop if `v'_out_`n'_vlg

drop *_out_*

********************************************************************************
* Omit observations missing the key variables
********************************************************************************

drop if missing(region_id, areapc06_X_post06)	

********************************************************************************
* Omit provinces with special status
********************************************************************************

drop if inlist(province,"DI Yogyakarta, Prop.","DKI Jakarta, Prop.", ///
						"Nanggroe Aceh Darussalam, Prop.", ///
						"Papua Barat, Prop.","Papua, Prop.")

********************************************************************************						
* Keep years with data on village outcomes
********************************************************************************
	
keep if inrange(year,1996,2014)

********************************************************************************
* Keep districts with non-missing exp_tot in 2005
********************************************************************************

keep if nonmiss2005

********************************************************************************
* Number of villages per district
********************************************************************************

cap drop n_vlg
bys bps_2014 year: gen n_vlg = _N
gen n_vlg_hund = n_vlg/100

sort idnm1996 year	

********************************************************************************
* Generate variable equal to zero for event study 
********************************************************************************

cap drop zeros
gen zeros = 0

********************************************************************************
* Impose Balanced Panel of Villages for Each Public Good
********************************************************************************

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

* Assert that sample contains 7 survey waves
qui tab year
assert r(r) == 7				
				
* Impose balanced panel of villages for each public good
cap drop n_nonmiss
sort idnm1996 year
foreach v in pop `sharevars' {
	qui by idnm1996: egen n_nonmiss = total(!mi(`v'))
	qui replace `v' = . if n_nonmiss != 7
	drop n_nonmiss
}				
foreach v in `sumvars_educ' {
	qui by idnm1996: egen n_nonmiss = total(!mi(`v'_96b))
	qui replace `v'_96b = . if n_nonmiss != 7
	drop n_nonmiss
	qui by idnm1996: egen n_nonmiss = total(!mi(`v'_pc))
	qui replace `v'_pc = . if n_nonmiss != 7
	drop n_nonmiss
}	
foreach v in `sumvars_heal' {
	qui by idnm1996: egen n_nonmiss = total(!mi(`v'_96b))
	qui replace `v'_96b = . if n_nonmiss != 6
	drop n_nonmiss
	qui by idnm1996: egen n_nonmiss = total(!mi(`v'_pc))
	qui replace `v'_pc = . if n_nonmiss != 6
	drop n_nonmiss
}



