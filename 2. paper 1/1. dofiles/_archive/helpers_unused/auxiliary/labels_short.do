********************************************************************************
* Short Labels
********************************************************************************

** Outcomes **

* PF

la var surplus_rpc  "Surplus"
la var exp_tot_rpc  "Total"
la var exp_cap_rpc  "Capital"
la var exp_edu_rpc  "Education"
la var exp_admn_rpc "Administration"
la var exp_agr_rpc  "Agriculture"
la var exp_econ_rpc "Economy"
la var exp_envr_rpc "Environment"
la var exp_gsr_rpc  "Goods \& Services"
la var exp_heal_rpc "Health"
la var exp_hous_rpc "Housing"
la var exp_infr_rpc "Infrastructure"
la var exp_othr_rpc "Other"
la var exp_staf_rpc "Personnel"
la var exp_publ_rpc "Law and Order"
la var exp_relg_rpc "Reigious"
la var exp_prot_rpc "Social Protection"
la var exp_tour_rpc "Tourism and Culture"
la var exp_tot_MF_rpc  "Total"
la var exp_cap_MF_rpc  "Capital"
la var exp_oper_MF_rpc "Operations"
la var exp_rout_MF_rpc "Routine"
la var exp_ind_MF_rpc  "Indirect"
la var exp_staf_MF_rpc "Personnel"

la var expshare_cap  "Capital"
la var expshare_gsr  "Goods \& Services"
la var expshare_staf "Personnel"
la var expshare_othr "Other"
la var expshare_edu  "Education"
la var expshare_admn "Administration"
la var expshare_infr "Infrastructure"
la var expshare_heal "Health"
la var expshare_agr  "Agriculture"

la var rev_tot_rpc "Total"
la var rev_pad_rpc "Own-Source"
la var rev_stx_rpc "Shared Taxes"
la var rev_dak_rpc "Special Grant"
la var rev_othr_rpc "Other"
la var rev_tot_MF_rpc "Total"
la var rev_pad_MF_rpc "Own-Source"
la var rev_stx_MF_rpc "Tax Sharing"
la var rev_dak_MF_rpc "Special Grant"

* Econ

la var gdp_excl_og_r "Non-Oil/Gas GDP"
la var gdp_incl_og_r "GDP Incl.\ Oil and Gas"
la var gdp_og_r 	 "Oil/Gas GDP"
la var gdp_agr_r     "Agriculture"
la var gdp_cnst_r    "Construction"
la var gdp_fins_r    "Financial"
la var gdp_mnf_r     "Manufacturing"
la var gdp_minq_r    "Mining"
la var gdp_othr_r    "Other"
la var gdp_trad_r    "Trade and Hotel"
la var gdp_tran_r    "Transportation"
la var gdp_utl_r     "Utilities"
			 
foreach v in gdp_excl_og_r gdp_incl_og_r gdp_og_r gdp_agr_r gdp_cnst_r ///
			 gdp_fins_r gdp_mnf_r gdp_minq_r gdp_othr_r gdp_trad_r ///
			 gdp_tran_r gdp_utl_r {
	la var `v'pc "`: var label `v'' p.c."
	la var log_`v'pc "Log `: var label `v'' p.c."
}

la var log_gdp_excl_og_r_00b "Log GDP (Excl. Oil and Gas)"
la var log_gdp_excl_og_rpc_00b "Log GDP per Capita (Excl. Oil and Gas)"

la var log_land_area_00b_km_2000 "Log Land Area"

* Aggregate

la var agg_sda_og_r "Total Oil and Gas Grants"
la var og_revbase "Weighted Oil \& Gas Production Value"
la var og_aggvalprod "Total Oil \& Gas Production Value"

** Explanatory variables **

la var rev_dau_rpc "General Grant p.c."

la var rev_sda_og_rpc "Oil \& Gas Grant p.c."

la var rev_sda_oil_rpc "Oil Rev."

la var rev_sda_gas_rpc "Gas Grant"

la var aggogrev_loo_X_avogpc00 ///
"Avg.\ Endow.\ p.c.\ \$\times\$ Agg.\ Oil \& Gas Grant Excl.\ Own"
	
la var areapc06_X_post06_X_nonog ///
"Area p.c.\ 2006 \$\times\$ Non-Oil/Gas \$\times\$ Year \$\geq 2006\$"	
	
** Average annual grants and IV **

foreach v in rev_dau_rpc rev_sda_og_rpc aggogrev_X_ogpc00 aggogrev_loo_X_ogpc00 ///
			 aggogrev_loo_X_avogpc00 areapc06_X_post06_X_IV {
			 
	forval n = 1/8 {
		la var avan`n'_`v' "Avg.\ `: var label `v''"
	}
	
}	


