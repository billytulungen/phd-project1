
*=============================================================
* standardize_nm2018.do
* Standardize village names for PODES 2018 → reclink2 matching
* Template based on standardize_nm2005.do pattern (Cassidy)
* VARIABLE: nm_match (generic name used by crosswalk builder)
* ITERATIVE: add wave-specific corrections after reclink2 first pass
*=============================================================

* 1. Ensure uppercase (desa names should already be uppercase from do-file, but enforce here)
replace nm_match = strupper(nm_match)

* 2. Remove double/triple spaces
replace nm_match = subinstr(nm_match,"   "," ",.)
replace nm_match = subinstr(nm_match,"  "," ",.)
replace nm_match = strtrim(nm_match)

* 3. Standardize common abbreviations (consistent with 2005/2008)

replace nm_match = subinstr(nm_match,"SEI ","SUNGAI ",1) ///
    if substr(nm_match,1,4) == "SEI "

replace nm_match = subinstr(nm_match,"SEI. ","SUNGAI ",1) ///
    if substr(nm_match,1,5) == "SEI. "

replace nm_match = subinstr(nm_match,"NAGARI SEI ","NAGARI SUNGAI ",1) ///
    if substr(nm_match,1,11) == "NAGARI SEI "

replace nm_match = subinstr(nm_match,"TJ.","TANJUNG",.) ///
    if strpos(nm_match,"TJ.") > 0

replace nm_match = subinstr(nm_match,"TG.","TANJUNG",.) ///
    if strpos(nm_match,"TG.") > 0

replace nm_match = subinstr(nm_match,"PERK. ","PERKEBUNAN ",1) ///
    if substr(nm_match,1,6) == "PERK. "

replace nm_match = subinstr(nm_match,"PERK ","PERKEBUNAN ",1) ///
    if substr(nm_match,1,5) == "PERK "

* Remove "DESA " and "KELURAHAN " prefixes (where redundant)
* NOTE: Be careful — only remove if needed for matching
* replace nm_match = subinstr(nm_match,"DESA ","",1) if substr(nm_match,1,5) == "DESA "

* 4. Wave-specific manual corrections
* (ADD CORRECTIONS HERE after first reclink2 pass — inspect near-matches with score 0.8-0.97)
* Format: replace nm_match = "[correct]" if nm_match == "[wrong]"
* Example: replace nm_match = "SUNGAI MUSAM" if nm_match == "S.MUSAM"
