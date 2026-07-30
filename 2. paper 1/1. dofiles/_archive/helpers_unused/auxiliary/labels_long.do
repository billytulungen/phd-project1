********************************************************************************
* Long Labels
********************************************************************************

** Aggregate Variables **

la var agg_dau_r "Total General Grant (Trillion IDR)"
la var agg_sda_og_r "Total Oil and Gas Grants (Trillion IDR)"
la var agg_sda_oil_r "Total Oil Grants (Trillion IDR)"
la var agg_sda_gas_r "Total Gas Grants (Trillion IDR)"
la var avg_dau_rpc "Avg. General Grant per Capita (Million IDR)"
la var avg_sda_rpc "Avg. SDA per Capita (Million IDR)"
la var avg_sda_og_rpc "Avg. Oil & Gas Grant per Capita (Million IDR)"
la var avg_sda_oil_rpc "Avg. Oil Grant per Capita (Million IDR)"
la var avg_sda_gas_rpc "Avg. Gas Grant per Capita (Million IDR)"
la var og_aggvalprod "Value of Oil and Gas Production (Trillion IDR)"
la var og_revbase "Weighted Oil & Gas Production (Trillion IDR)"
	// "Oil and Gas Grant Base (Trillion IDR)"
forval n = 1/4 {
	la var L`n'_og_revbase ///
		"Oil and Gas Grant Base (Trillion IDR) (lag `n')"
}
la var agg_gdp_incl_og_r "Total GDP (Trillion IDR)"
la var agg_gdp_excl_og_r "Total Non-Oil/Gas GDP (Trillion IDR)"
la var agg_gdp_og_r 	 "Total Oil and Gas GDP (Trillion IDR)"

la var pop "Population"
la var pop_mill "Population (Millions)"
la var log_pop  "Log Population"
la var agg_pop  "Total Population (Millions)"
la var log_agg_pop "Log Total Population"

la var log_pop_00b "Log Population"
la var log_land_area_00b_km_2000 "Log Land Area, 2000"
la var share_pop_urban_i_2000 "Urbanisation Rate, 2000"
la var log_gdp_incl_og_r_00b "Log GDP" 
la var log_gdp_excl_og_r_00b "Log GDP Excluding Oil and Gas"
la var log_gdp_incl_og_rpc_00b "Log GDP per Capita" 
la var log_gdp_excl_og_rpc_00b "Log GDP per Capita Excluding Oil and Gas"

** Outcomes **

* PF

la var surplus_rpc  "Government Surplus per Capita"
la var exp_tot_rpc  "Total Expenditure per Capita"
la var exp_cap_rpc  "Capital Expenditure per Capita"
la var exp_edu_rpc  "Education Expenditure per Capita"
la var exp_admn_rpc "Administration Expenditure per Capita"
la var exp_agr_rpc  "Agriculture Expenditure per Capita"
la var exp_econ_rpc "Economy Expenditure per Capita"
la var exp_envr_rpc "Environment Expenditure per Capita"
la var exp_gsr_rpc  "Goods \& Services Expenditure per Capita"
la var exp_heal_rpc "Health Expenditure per Capita"
la var exp_hous_rpc "Housing Expenditure per Capita"
la var exp_infr_rpc "Infrastructure Expenditure per Capita"
la var exp_othr_rpc "Other Expenditure per Capita"
la var exp_staf_rpc "Personnel Expenditure per Capita"
la var exp_publ_rpc "Law and Order Expenditure per Capita"
la var exp_relg_rpc "Reigious Expenditure per Capita"
la var exp_prot_rpc "Social Protection Expenditure per Capita"
la var exp_tour_rpc "Tourism and Culture Expenditure per Capita"
la var exp_tot_MF_rpc  "Total Expenditure per Capita"
la var exp_cap_MF_rpc  "Capital Expenditure per Capita"
la var exp_oper_MF_rpc "Operations Expenditure per Capita"
la var exp_rout_MF_rpc "Routine Expenditure per Capita"
la var exp_ind_MF_rpc  "Indirect Expenditure per Capita"
la var exp_staf_MF_rpc "Personnel Expenditure per Capita"

la var expshare_cap  "Expenditure Share (\%): Capital"
la var expshare_gsr  "Expenditure Share (\%): Goods \& Services"
la var expshare_staf "Expenditure Share (\%): Personnel"
la var expshare_othr "Expenditure Share (\%): Other"
la var expshare_edu  "Expenditure Share (\%): Education"
la var expshare_admn "Expenditure Share (\%): Administration"
la var expshare_infr "Expenditure Share (\%): Infrastructure"
la var expshare_heal "Expenditure Share (\%): Health"
la var expshare_agr  "Expenditure Share (\%): Agriculture"

la var rev_tot_rpc "Total Revenue per Capita"
la var rev_pad_rpc "Own-Source Revenue per Capita"
la var rev_stx_rpc "Shared Tax Revenue per Capita"
la var rev_dak_rpc "Special Grant Revenue per Capita"
la var rev_othr_rpc "Other Revenue per Capita"
la var rev_tot_MF_rpc "Total Revenue per Capita"
la var rev_pad_MF_rpc "Own-Source Revenue per Capita"
la var rev_stx_MF_rpc "Shared Tax Revenue per Capita"
la var rev_dak_MF_rpc "Special Grant Revenue per Capita"

* Econ

la var gdp_excl_og_r "Non-Oil/Gas GDP"
la var gdp_incl_og_r "GDP Including Oil and Gas"
la var gdp_og_r 	 "Oil/Gas GDP"
la var gdp_agr_r     "GDP Agriculture"
la var gdp_cnst_r    "GDP Construction"
la var gdp_fins_r    "GDP Financial Services"
la var gdp_mnf_r     "GDP Manufacturing"
la var gdp_minq_r    "GDP Mining"
la var gdp_othr_r    "GDP Other"
la var gdp_trad_r    "GDP Trade and Hotel"
la var gdp_tran_r    "GDP Transportation"
la var gdp_utl_r     "GDP Utilities"
			 
foreach v in gdp_excl_og_r gdp_incl_og_r gdp_og_r gdp_agr_r gdp_cnst_r ///
			 gdp_fins_r gdp_mnf_r gdp_minq_r gdp_othr_r gdp_trad_r ///
			 gdp_tran_r gdp_utl_r {
	la var `v'pc "`: var label `v'' per Capita"
	la var log_`v'pc "Log `: var label `v'' per Capita"
}

** Explanatory Variables **

la var rev_dau_rpc "General Grant Revenue per Capita"

la var rev_sda_rpc "SDA"

la var rev_sda_og_rpc "Oil \& Gas Grant per Capita"

la var rev_sda_oil_rpc "Oil Grant per Capita"

la var rev_sda_gas_rpc "Gas Grant per Capita"

la var rev_sda_og_rpc_IV "Oil Gas IV"

la var rev_sda_oil_rpc_IV "Oil IV"

la var rev_sda_gas_rpc_IV "Gas IV"

forval x = 4/6 {
	la var areapc0`x'_X_post06 "AreaPC0`x' $ \times $ Year \$\geq 2006\$"
}

foreach x in 1 6 {
	la var areapc0`x'_X_post01 "AreaPC0`x' $ \times $ Year \$\geq 2001\$"
}

forval x = 4/6 {

	forval y = 2001/2013 {
		la var areapc0`x'_X_yr`y' "AreaPC0`x' $ \times $ `y'"
	}

}

la var areapc06_X_post06_X_nonog ///
	"Area p.c. 2006 $ \times$ Non-Oil/Gas $ \times$ Year $ \geq 2006$"

la var areapc06_X_post06_X_og ///
	"AreaPC06 $ \times $ Oil/Gas $ \times $ Year \$\geq 2006\$"	
	
la var areapc06_X_post06_X_IV ///
	"AreaPC06 $ \times $ Oil/Gas IV $ \times $ Year \$\geq 2006\$"
	
forval y = 1996/2013 {
	la var areapc06_X_nonog_X_yr`y' ///
		"AreaPC06 $ \times $ Non-Oil/Gas $ \times $ `y'"
	la var areapc06_X_IV_X_yr`y' ///
		"AreaPC06 $ \times $ Oil/Gas IV $ \times $ `y'"
}
	
forval y = 2001/2013 {

	la var ogendow2000_X_yr`y'  "Oil Gas Endow.\ $ \times $ `y'"
	la var oilendow2000_X_yr`y' "Oil Endow.\ $ \times $ `y'"
	la var gasendow2000_X_yr`y' "Gas Endow.\ $ \times $ `y'"

	la var avogendow2000_X_yr`y'  "Avg.\ Oil Gas Endow.\ $ \times $ `y'"
	la var avoilendow2000_X_yr`y' "Avg.\ Oil Endow.\ $ \times $ `y'"
	la var avgasendow2000_X_yr`y' "Avg.\ Gas Endow.\ $ \times $ `y'"		
		
}	

la var aggogrev_X_ogpc00 "Endowment p.c.\ \$\times\$ Agg.\ Oil \& Gas Grant"
la var aggogrev_loo_X_ogpc00 ///
	"Endowment p.c.\ \$\times\$ Agg.\ Oil \& Gas Grant Excl.\ Own"	
la var aggogrev_loo_X_avogpc00 ///
	"Avg.\ Endowment p.c.\ \$\times\$ Agg.\ Oil \& Gas Grant Excl.\ Own"
	
la var aggogrev_X_avogpc00 ///
	"Avg.\ Endow.\ per Capita \$\times\$ Agg.\ Oil \& Gas Grant"		
	
** Average annual grants and IV **

foreach v in rev_dau_rpc rev_sda_og_rpc aggogrev_X_ogpc00 aggogrev_loo_X_ogpc00 ///
			 aggogrev_loo_X_avogpc00 areapc06_X_post06_X_IV {
	
	forval n = 1/8 {
		la var avan`n'_`v' "Avg.\ `: var label `v''"
	}
	
}				 

** Label Category Values **

la def q_ogpc2000 1 "[0, p75]" 2 "(p75, p90]" ///
				  3 "(p90, p95]" 4 "$ > $ p95"	
la val q_ogpc2000 q_ogpc2000

la def q_areapc06 1 "[0, p25]" 2 "(p25, p50]" ///
				  3 "(p50, p75]" 4 "$ > $ p75"	
la val q_areapc06 q_areapc06

	
