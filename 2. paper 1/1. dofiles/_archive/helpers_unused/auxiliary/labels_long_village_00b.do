********************************************************************************
* Long Labels
********************************************************************************

** Outcomes **

* PF

local exp_tot_rpc  "Total Expenditure"
local exp_cap_rpc  "Capital Expenditure"
local exp_edu_rpc  "Education Expenditure"
local exp_admn_rpc "Administration Expenditure"
local exp_agr_rpc  "Agriculture Expenditure"
local exp_econ_rpc "Economy Expenditure"
local exp_envr_rpc "Environment Expenditure"
local exp_gsr_rpc  "Goods \& Services Expenditure"
local exp_heal_rpc "Health Expenditure"
local exp_hous_rpc "Housing Expenditure"
local exp_infr_rpc "Infrastructure Expenditure"
local exp_othr_rpc "Other Expenditure"
local exp_staf_rpc "Personnel Expenditure"
local exp_publ_rpc "Law and Order Expenditure"
local exp_relg_rpc "Reigious Expenditure"
local exp_prot_rpc "Social Protection Expenditure"
local exp_tour_rpc "Tourism and Culture Expenditure"
local exp_tot_MF_rpc  "Total Expenditure"
local exp_cap_MF_rpc  "Capital Expenditure"
local exp_oper_MF_rpc "Operations Expenditure"
local exp_rout_MF_rpc "Routine Expenditure"
local exp_ind_MF_rpc  "Indirect Expenditure"
local exp_staf_MF_rpc "Personnel Expenditure"

local rev_tot_rpc "Total Revenue"
local rev_pad_rpc "Own-Source Revenue"
local rev_stx_rpc "Tax Revenue Sharing"
local rev_dak_rpc "Special Allocation Revenue"
local rev_othr_rpc "Other Revenue"
local rev_tot_MF_rpc "Total Revenue"
local rev_pad_MF_rpc "Own-Source Revenue"
local rev_stx_MF_rpc "Tax Revenue Sharing"
local rev_dak_MF_rpc "Special Allocation Revenue"

* Social

la var pop "Population"
la var pop_thou "Population (Thousands)"

la var n_dr_pc         "Doctors per 1,000 People" 
la var n_mwiv_pc	   "Midwives per 1,000 People"
la var n_mwiv_all_pc   "Midwives per 1,000 People" 
la var n_dent_pc       "Dentists per 1,000 People"
la var n_dr_off_pc	   "Doctor's Offices per 1,000 People"
la var n_mwiv_off_pc   "Midwife's Offices per 1,000 People"  
la var n_hosp_pc       "Hospitals per 1,000 People" 
la var n_hosp_mat_pc   "Maternity Hospitals per 1,000 People" 
la var n_posyandu_pc   "Posyandus per 1,000 People" 
la var n_poliklinik_pc "Polyclinics per 1,000 People" 
la var n_polindes_pc   "Polindes per 1,000 People" 
la var n_puskesmas_pc  "Primary Health Care Centres per 1,000 People"  //"Puskesmas per 1,000 People" 
la var n_heal_cntr_pc  "Health Care Centres per 1,000 People"
la var n_poskesdes_pc  "Poskesdes per 1,000 People"

la var dr_avail 		"Doctor in Village"
la var dent_avail 		"Dentist in Village"
la var mwiv_avail	 	"Midwife in Village"
la var mwiv_all_avail 	"Midwife in Village"
la var dr_off_avail 	"Doctor's Office in Village"
la var mwiv_off_avail 	"Midwife's Office in Village"
la var heal_cntr_avail	"Primary Health Care Centre in Village"

la var pusk_avail 	  "\emph{Puskesmas} in Village"
la var poly_avail 	  "Polyclinic in Village"
la var hosp_avail 	  "Hospital in Village"
la var hosp_mat_avail "Maternity Hospital in Village"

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

la var schl_kind_pub_avail  "Public Kindergarten in Village" 
la var schl_prm_pub_avail   "Public Primary School in Village" 
la var schl_sec_pub_avail   "Public Secondary School in Village"
la var schl_jrsec_pub_avail "Public Jr.\ Secondary School in Village" 
la var schl_srsec_pub_avail "Public Sr.\ Secondary School in Village"

la var rd_asph 		"Main Road Is Paved" 
la var rd_grvl 		"Main Road Made of Gravel" 
la var rd_dirt 		"Main Road Made of Dirt" 
la var rd_othr 		"Main Road Made of Other Material" 
la var rd_asph_grvl "Main Road Made of Asphalt or Gravel"
la var rd_pass		"Main Road Passable Year Round"
la var rd_light 	"Main Road Has Electric Lighting" 

** Aggregated District-Level Public Goods **

la var agg_n_schl_kind_pub_pc "Public Kindergartens per 10,000 People"
la var agg_n_schl_prm_pub_pc  "Public Primary Schools per 10,000 People"
la var agg_n_schl_sec_pub_pc  "Public Secondary Schools per 10,000 People"
la var agg_n_schl_pub_pc  	  "Public Schools per 10,000 People"
la var agg_n_dr_pc 			  "Doctors per 10,000 People"
la var agg_n_mwiv_all_pc 	  "Midwives per 10,000 People"
la var agg_n_heal_cntr_pc	  "Health Care Centres per 10,000 People"

la var av_rd_asph	"Share of Villages with Paved Road"
la var av_rd_pass   "Share of Villages with Main Road that Is Passable Year Round"
la var av_rd_light	"Share of Villages with Electric Street Lights"
la var av_heal_cntr_avail 	  "Share of Villages with Health Care Centre"
la var av_schl_kind_pub_avail "Share of Villages with Kindergarten"
la var av_schl_prm_pub_avail  "Share of Villages with Primary School"
la var av_schl_sec_pub_avail  "Share of Villages with Secondary School"
la var av_schl_pub_avail  	  "Share of Villages with School"

la var agg_pubgood_index "Public Services Index"
la var agg_pubgood_index_short "Public Services Index"

la var agg_pubgood_index_ex_kind ///
	"Public Services Index Excl.\ Pub.\ Kindergartens"
la var agg_pubgood_index_ex_prm ///
	"Public Services Index Excl.\ Pub.\ Prim.\ Schools"
la var agg_pubgood_index_ex_sec ///
	"Public Services Index Excl.\ Pub.\ Sec.\ Schools"
la var agg_pubgood_index_ex_dr ///
	"Public Services Index Excl.\ Doctors"
la var agg_pubgood_index_ex_mwiv ///
	"Public Services Index Excl.\ Midwives"
la var agg_pubgood_index_ex_heal ///
	"Public Services Index Excl.\ Health Centres"
la var agg_pubgood_index_ex_rd ///
	"Public Services Index Excl.\ Paved Roads"

** Covariates **

la var share_pop_urban_i_2000 "Urbanisation Rate, 2000"

** Explanatory Variables **

local rev_dau_rpc "General Grant Revenue"

local rev_sda_rpc "SDA"

local rev_sda_og_rpc "Oil and Gas Grant"

local rev_sda_oil_rpc "Oil Grant"

local rev_sda_gas_rpc "Gas Grant"

local rev_sda_og_rpc_IV "Oil Gas IV"

local rev_sda_oil_rpc_IV "Oil IV"

local rev_sda_gas_rpc_IV "Gas IV"

forval x = 6/6 {

	la var areapc0`x'_X_post06 "AreaPC0`x' $ \times $ Year \$\geq 2006\$"

}

forval x = 6/6 {

	forval y = 2001/2014 {
		la var areapc0`x'_X_yr`y' "AreaPC0`x' $ \times $ `y'"
	}

}

la var areapc06_X_post06_X_nonog ///
	"AreaPC06 $ \times $ Non-Oil/Gas $ \times $ Year \$\geq 2006\$"

la var areapc06_X_post06_X_og ///
	"AreaPC06 $ \times $ Oil/Gas $ \times $ Year \$\geq 2006\$"	
	
la var areapc06_X_post06_X_IV ///
	"AreaPC06 $ \times $ Oil/Gas IV $ \times $ Year \$\geq 2006\$"
	
forval y = 1996/2014 {
	la var areapc06_X_nonog_X_yr`y' ///
		"AreaPC06 $ \times $ Non-Oil/Gas $ \times $ `y'"
	la var areapc06_X_IV_X_yr`y' ///
		"AreaPC06 $ \times $ Oil/Gas IV $ \times $ `y'"
}
	
forval y = 2001/2014 {
	la var ogendow2000_X_yr`y'  "Oil Gas Endow.\ $ \times $ `y'"
	la var avogendow2000_X_yr`y'  "Avg.\ Oil Gas Endow.\ $ \times $ `y'"
}

la var avogpc2000 "Endowment per Capita" 

foreach v in aggogrev_X_ogpc00 aggogrev_loo_X_ogpc00 { 
	local `v' "Endow.\ per Capita \$\times\$ Agg.\ Oil \& Gas Rev."
}
	
local aggogrev_X_avogpc00 ///
	"Agg.\ Oil \& Gas Rev.\ \$\times\$ Avg.\ Endow.\ per Capita"
	
** Average annual revenue, spending, grants, and IV **

local pf1 rev_tot_rpc rev_pad_rpc rev_dak_rpc rev_stx_rpc rev_othr_rpc
local pf2 exp_tot_rpc exp_cap_rpc exp_gsr_rpc exp_staf_rpc exp_othr_rpc  
local pf3 exp_edu_rpc exp_heal_rpc exp_admn_rpc exp_infr_rpc exp_agr_rpc 
local pf4 exp_econ_rpc exp_hous_rpc exp_envr_rpc 
local pf5 exp_publ_rpc exp_prot_rpc exp_tour_rpc

local pfMF1 rev_tot_MF_rpc rev_pad_MF_rpc rev_dak_MF_rpc ///
			  rev_stx_MF_rpc
local pfMF2 exp_tot_MF_rpc exp_cap_MF_rpc exp_oper_MF_rpc ///
			  exp_emp_MF_rpc	

foreach v in `pf1' `pf2' `pf3' `pf4' `pf5' `pfMF1' `pfMF2' ///
			 rev_dau_rpc rev_sda_og_rpc ///
			 aggogrev_X_ogpc00 aggogrev_loo_X_ogpc00 ///
			 areapc06_X_post06_X_IV areapc06_X_post06_X_nonog {
	
	forval n = 1/15 {
		cap la var avan`n'_`v' "Avg.\ ``v''"
	}
	
}	

la var avan5_areapc06_X_post06 "`: var label areapc06_X_post06'"

* Lags

foreach v in rev_dau_rpc rev_sda_og_rpc areapc06_X_post06 ///
			 aggogrev_X_ogpc00 aggogrev_loo_X_ogpc00 {
		
	la var L1_avan5_`v' "`: var label avan5_`v'' (Lag 1)"
		
}		

foreach v in areapc06_X_post06_X_IV areapc06_X_post06_X_nonog {

	la var L1_a5_`v' "`: var label avan5_`v'' (Lag 1)"

}

** Label Category Values **

la def q_ogpc2000 1 "[0, p75]" 2 "(p75, p90]" ///
				  3 "(p90, p95]" 4 "$ > $ p95"	
la val q_ogpc2000 q_ogpc2000

la def q_areapc06 1 "[0, p25]" 2 "(p25, p50]" ///
				  3 "(p50, p75]" 4 "$ > $ p75"	
la val q_areapc06 q_areapc06

la var n_vlg 	  "Villages per District"
la var n_vlg_hund "Villages per District (Hundreds)"
	
