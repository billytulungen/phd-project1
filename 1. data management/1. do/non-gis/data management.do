**********************************************************************
/* 	DISSERTATION													*/			
/* 	"SHOCKS FROM THE GROUND UP: THE SOCIAL CAPITAL AND SPATIAL		*/
/* 	CONSEQUENCES OF EARTHQUAKE IN 		INDONESIA"					*/
/* 	Authors: Billy Thandy Tulungen, M. Halley Yudhistira			*/
/*				& Jahen Rezki										*/ 		
/*																	*/
/*	Name		: Billy Thandy Tulungen								*/
/*	NPM			: 2206125366										*/
/* 	Created		: 17 Juni 2025										*/
/* 	Updated		: 17 Juni 2025										*/
/*																	*/
**********************************************************************

	
**************************************
*		 DATA MANAGEMENT 			**
**************************************
	clear all
 	*cap log close
	*log using data_management, replace

** Set up global directories
	gl gdrive "/Users/ekaprisytiawagiu/Library/CloudStorage/GoogleDrive-billythandy@gmail.com/My Drive/0. RISET"
	gl dmanage "/gdrive/data management"

** Set up folder directories
	gl do "$dmange/1_do"
	gl log "$dmange/2_log"
	gl raw "$dmange/3_raw"
	gl temp "$dmange/4_temp"
	gl output "$dmange/5_output"
	
	
** Set up directories for raw data
	gl podes "$raw/podes" //data PODES
	gl podes11 "$podes/2011" //data PODES 2011
	gl podes14 "$podes/2014" //data PODES 2014
	gl podes18 "$podes/2018" //data PODES 2018
	gl podes21 "$podes/2021" //data PODES 2021
	gl podes24 "$podes/2024/Podes 2024 (Desa)" //data PODES 2024
	
	
**************************************
*	 		CLEANING DATA			**
**************************************

** PODES 2011
	use "$podes11/podes11.dta", clear
	gen year = 2011
	
	save "$temp/podes11_ready.dta", replace

** PODES 2014
	use "$podes14/podes14.dta", clear
	gen year = 2014
	
	save "$temp/podes14_ready.dta", replace
	count 
	
** PODES 2018
	use "$podes18/podes18.dta", clear
	gen year = 2018
	
	save "$temp/podes18_ready.dta", replace
	
** PODES 2021
	use "$podes21/podes21_desa_1.dta", clear
	gen year = 2021
	
	save "$temp/podes21_ready.dta", replace

** PODES 2024
	use "$podes24/podes2024_desa_01.dta", clear
	gen year = 2024
	
	save "$temp/podes24_ready.dta", replace
	
	
	
	