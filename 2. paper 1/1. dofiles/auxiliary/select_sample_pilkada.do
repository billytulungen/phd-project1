********************************************************************************
* Sample Selection for Pilkada Regressions
	* Keep 2015 (Big Election Year)
********************************************************************************

* Omit observations missing the key variables
	
drop if mi(region_id, areapc06_X_post06)

* Make grants have same number of observations

foreach v in rev_dau_rpc rev_sda_og_rpc {
	replace `v' = . if mi(rev_dau_rpc, rev_sda_og_rpc)
}

* Make IVs have same number of observations

foreach v in areapc06_X_post06_X_nonog aggogrev_loo_X_avogpc00 {
	replace `v' = . if mi(areapc06_X_post06_X_nonog,aggogrev_loo_X_avogpc00)
}

* Drop years where "social" outcome has an aggregate spike

replace litr_15up = . if year == 2001
replace brt_sk = . if year == 2001

* Omit provinces with special status

drop if inlist(province,"DI Yogyakarta, Prop.","DKI Jakarta, Prop.", ///
						"Nanggroe Aceh Darussalam, Prop.", ///
						"Papua Barat, Prop.","Papua, Prop.")
	
* Keep years 2001-2015
	
keep if inrange(year,2001,2015)

* Winsorize PAD, DAK, STX outliers (top 0.5%)

foreach v in rev_pad_rpc rev_dak_rpc rev_stx_rpc {
	winsor2 `v' if inrange(year,2001,2014), replace cuts(0 99.5)
}

* Keep districts with non-missing exp_tot in 2005

keep if nonmiss2005


