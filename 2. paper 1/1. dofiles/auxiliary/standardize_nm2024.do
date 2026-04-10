
*=============================================================
* standardize_nm2024.do
* Standardize village names for PODES 2024 → reclink2 matching
* Template based on standardize_nm2005.do pattern (Cassidy)
* VARIABLE: nm_match (generic name used by crosswalk builder)
* NOTE: iddesa_gab2024 CSV uses UPPERCASE names — consistent with rest of data
* ITERATIVE: add wave-specific corrections after reclink2 first pass
* ALSO: Papua 2023 recode must be applied BEFORE this standardization step
*        (prov codes 91→92, 94→95/96/97 for new provinces)
*=============================================================

* 1. Ensure uppercase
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

* 4. Wave-specific manual corrections
* (ADD CORRECTIONS HERE after first reclink2 pass)
* NOTE: New villages in Papua new provinces (91→92, 94→95/96/97) will show as
* "unmatched" — these need to be traced to their 2003 parent via Papua recode
