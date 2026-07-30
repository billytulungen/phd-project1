********************************************************************************
* Short Labels
********************************************************************************

** Outcomes **

* PF

local exp_tot_rpc  "Total"
local exp_cap_rpc  "Capital"
local exp_edu_rpc  "Education"
local exp_admn_rpc "Administration"
local exp_agr_rpc  "Agriculture"
local exp_econ_rpc "Economy"
local exp_envr_rpc "Environment"
local exp_gsr_rpc  "Goods \& Services"
local exp_heal_rpc "Health"
local exp_hous_rpc "Housing"
local exp_infr_rpc "Infrastructure"
local exp_othr_rpc "Other"
local exp_staf_rpc "Personnel"
local exp_publ_rpc "Law and Order"
local exp_relg_rpc "Reigious"
local exp_prot_rpc "Social Protection"
local exp_tour_rpc "Tourism and Culture"
local exp_tot_MF_rpc  "Total"
local exp_cap_MF_rpc  "Capital"
local exp_oper_MF_rpc "Operations"
local exp_rout_MF_rpc "Routine"
local exp_ind_MF_rpc  "Indirect"
local exp_staf_MF_rpc "Personnel"

local rev_tot_rpc "Total"
local rev_pad_rpc "Own-Source"
local rev_stx_rpc "Tax Sharing"
local rev_dak_rpc "Special Allocation"
local rev_othr_rpc "Other"
local rev_tot_MF_rpc "Total"
local rev_pad_MF_rpc "Own-Source"
local rev_stx_MF_rpc "Tax Sharing"
local rev_dak_MF_rpc "Special Allocation"

* Social

la var n_dr_pc         "Doctors" 
la var n_mwiv_pc	   "Midwives" 
la var n_mwiv_all_pc   "Midwives" 
la var n_dent_pc       "Dentists" 
la var n_dr_off_pc	   "Doctor's Offices"
la var n_mwiv_off_pc   "Midwife's Offices" 
la var n_hosp_pc       "Hospitals" 
la var n_hosp_mat_pc   "Mat.\ Hospitals"
la var n_posyandu_pc   "Posyandus" 
la var n_poliklinik_pc "Polyclinics" 
la var n_polindes_pc   "Polindes" 
la var n_puskesmas_pc  "Health Care Centres" 
la var n_heal_cntr_pc  "Health Care Centres" 

la var dr_avail 		"Doctor"
la var dent_avail 		"Dentist"
la var mwiv_avail	 	"Midwife"
la var mwiv_all_avail 	"Midwife"
la var dr_off_avail 	"Doctor's Office"
la var mwiv_off_avail 	"Midwife's Office"
la var heal_cntr_avail	"Health Care Centre"

la var pusk_avail 	  "\emph{Puskesmas}"
la var poly_avail 	  "Polyclinic"
la var hosp_avail 	  "Hospital"
la var hosp_mat_avail "Mat.\ Hospital"

la var n_schl_kind_pc  "Kindergartens" 
la var n_schl_prm_pc   "Primary Schools" 
la var n_schl_sec_pc   "Secondary Schools"
la var n_schl_jrsec_pc "Jr.\ Secondary Schools" 
la var n_schl_srsec_pc "Sr.\ Secondary Schools"

la var n_schl_kind_pub_pc  "Public Kindergartens" 
la var n_schl_prm_pub_pc   "Public Primary Schools" 
la var n_schl_sec_pub_pc   "Public Secondary Schools"
la var n_schl_jrsec_pub_pc "Public Jr.\ Secondary Schools" 
la var n_schl_srsec_pub_pc "Public Sr.\ Secondary Schools"

la var n_schl_prv_pc       "Private Schools" 
la var n_schl_kind_prv_pc  "Private Kindergartens" 
la var n_schl_prm_prv_pc   "Private Primary Schools" 
la var n_schl_sec_prv_pc   "Private Secondary Schools"
la var n_schl_jrsec_prv_pc "Private Jr.\ Secondary Schools" 
la var n_schl_srsec_prv_pc "Private Sr.\ Secondary Schools"

la var schl_kind_pub_avail  "Public Kindergarten" 
la var schl_prm_pub_avail   "Public Primary School" 
la var schl_sec_pub_avail   "Public Secondary School"
la var schl_jrsec_pub_avail "Public Jr.\ Secondary School" 
la var schl_srsec_pub_avail "Public Sr.\ Secondary School"

la var rd_asph 		"Asphalt" 
la var rd_asph_grvl "Asphalt or Gravel"
la var rd_pass		"Passable Year Round"
la var rd_light		"Electric Street Lights"

** Aggregated District-Level Public Goods **

la var agg_n_schl_kind_pub_pc "Public Kindergartens"
la var agg_n_schl_prm_pub_pc  "Public Primary Schools"
la var agg_n_schl_sec_pub_pc  "Public Secondary Schools"
la var agg_n_schl_pub_pc 	  "Public Schools"
la var agg_n_dr_pc 			  "Doctors"
la var agg_n_mwiv_all_pc 	  "Midwives"
la var agg_n_heal_cntr_pc	  "Health Centres"

la var av_rd_asph 			  "Vlg Share w/ Paved Road"
la var av_rd_pass			  "Vlg Share w/ Passable Year Round"
la var av_rd_light			  "Vlg Share w/ Electric Street Lights"
la var av_heal_cntr_avail 	  "Vlg Share w/ Health Centre"
la var av_schl_kind_pub_avail "Vlg Share w/ Public Kindergarten"
la var av_schl_prm_pub_avail  "Vlg Share w/ Public Primary School"
la var av_schl_sec_pub_avail  "Vlg Share w/ Public Secondary School"
la var av_schl_pub_avail  	  "Vlg Share w/ Public School"

la var agg_pubgood_index "Public Services Index"
la var agg_pubgood_index_short "Public Services Index"

** Explanatory variables **

local rev_dau_rpc "General Grant p.c." // "Gen.\ Grant p.c."

local rev_sda_og_rpc "Oil \& Gas Grant p.c." // "Oil \& Gas Rev. p.c."

local rev_sda_oil_rpc "Oil Rev. p.c."

local rev_sda_gas_rpc "Gas Rev. p.c."

foreach v in aggogrev_X_ogpc00 aggogrev_loo_X_ogpc00 { 
	local `v' "Endow.\ p.c.\ \$\times\$ Agg.\ Oil \& Gas Rev."
}

la var avogpc2000 "Endowment p.c." 

local aggogrev_X_avogpc00 ///
	"Agg.\ Oil \& Gas Rev.\ \$\times\$ Avg.\ Endow.\ p.c."	
	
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
			  
foreach v in rev_dau_rpc rev_sda_og_rpc ///
			 aggogrev_X_ogpc00 aggogrev_loo_X_ogpc00 ///
			 areapc06_X_post06_X_IV {
	
	forval n = 1/15 {
		cap la var avan`n'_`v' "Avg.\ ``v''"
	}
	
}	

foreach v in `pf1' `pf2' `pf3' `pf4' `pf5' `pfMF1' `pfMF2' {
	
	forval n = 1/15 {
		cap la var avan`n'_`v' "``v''"
	}
	
}		

la var avan5_areapc06_X_post06 "`: var label areapc06_X_post06'"

* Lags

foreach v in rev_dau_rpc rev_sda_og_rpc areapc06_X_post06 ///
			 aggogrev_X_ogpc00 aggogrev_loo_X_ogpc00 {
		
	la var L1_avan5_`v' "`: var label avan5_`v'' (Lag 1)"
		
}

la var n_schl_kind_pub_pc "Kindergarten"
la var n_schl_prm_pub_pc  "Primary"
la var n_schl_sec_pub_pc  "Secondary"



