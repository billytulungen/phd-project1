********************************************************************************
* zz_diff_tierA_rebuild.do
* Diff the 2026-08-06 Tier-A rebuild against the archived baseline.
* Output: 5. output/tables/tierA_rebuild_diff_20260806.csv  (long: file,metric,new,old,delta)
*
* Every metric is computed by the SAME code on both files, so a difference is a
* difference in the data, never in the measurement. Variables are probed with
* `capture confirm variable` before use: the p2005 and native panels do not carry
* an identical variable set, and a hard reference would abort the comparison.
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_diff_tierA_rebuild.log", replace text

local BASE_CD "4. cleandata/_baseline_20260806"
local BASE_TP "3. temp/_baseline_20260806"
local OUT     "5. output/tables/tierA_rebuild_diff_20260806.csv"

tempname fh
file open `fh' using "`OUT'", write replace
file write `fh' "file,metric,new,old,delta" _n

* ---------------------------------------------------------------- helper ------
* _metrics writes one row per metric for whichever side (new/old) is loaded into
* the named frame. Results are stashed in globals so the two sides can be diffed
* without holding both datasets in memory at once.
capture program drop _metrics
program define _metrics
    args side          // "new" or "old"
    quietly {
        count
        global M_`side'_N = r(N)

        global M_`side'_VILL = .
        capture confirm variable village_code
        if !_rc {
            preserve
                contract village_code
                count
                global M_`side'_VILL = r(N)
            restore
        }

        global M_`side'_WAVE = .
        capture confirm variable year_podes
        if !_rc {
            preserve
                contract year_podes
                count
                global M_`side'_WAVE = r(N)
            restore
        }

        foreach v in in_sample has_geometry L1_has_mmi_record L1_D_mmi6 {
            global M_`side'_`v' = .
            capture confirm variable `v'
            if !_rc {
                count if `v' == 1
                global M_`side'_`v' = r(N)
            }
        }

        foreach v in conflict_intergroup conflict_warga conflict_any L1_mmi_mean {
            global M_`side'_`v' = .
            capture confirm variable `v'
            if !_rc {
                summarize `v', meanonly
                global M_`side'_`v' = r(mean)
            }
        }
    }
end

capture program drop _compare
program define _compare
    args fh label newfile oldfile
    di as text _newline _dup(78) "="
    di as text "COMPARE: `label'"
    di as text _dup(78) "="

    capture confirm file "`newfile'"
    if _rc {
        di as error "  NEW MISSING: `newfile'"
        file write `fh' "`label',STATUS_new_missing,.,.,." _n
        exit
    }
    capture confirm file "`oldfile'"
    if _rc {
        di as error "  OLD MISSING: `oldfile'"
        file write `fh' "`label',STATUS_old_missing,.,.,." _n
        exit
    }

    use "`newfile'", clear
    _metrics new
    use "`oldfile'", clear
    _metrics old
    clear

    foreach m in N VILL WAVE in_sample has_geometry L1_has_mmi_record L1_D_mmi6 ///
                 conflict_intergroup conflict_warga conflict_any L1_mmi_mean {
        local nv = ${M_new_`m'}
        local ov = ${M_old_`m'}
        local dv = .
        if !missing(`nv') & !missing(`ov')  local dv = `nv' - `ov'
        * One `display` with four %fmt directives silently truncated after the
        * third, so every delta printed blank in the log while the CSV carried the
        * correct value. Built as a string first: the log is what the verification
        * protocol is read from, so it has to show the number that matters.
        local line = "  " + substr("`m'" + "                      ", 1, 22)
        local line = "`line'  new=" + string(`nv', "%14.0g") ///
                   + "   old="      + string(`ov', "%14.0g") ///
                   + "   delta="    + string(`dv', "%14.0g")
        di as text "`line'"
        file write `fh' "`label',`m',`nv',`ov',`dv'" _n
    }
end

* ------------------------------------------------------------- comparisons ----
_compare `fh' "podes_mmi_native_b2005"    ///
    "4. cleandata/podes_mmi_native_b2005.dta"     "`BASE_CD'/podes_mmi_native_b2005.dta"
_compare `fh' "podes_mmi_p2005_b2005"     ///
    "4. cleandata/podes_mmi_p2005_b2005.dta"      "`BASE_CD'/podes_mmi_p2005_b2005.dta"
_compare `fh' "podes_panel_b2005_harmonized" ///
    "4. cleandata/podes_panel_b2005_harmonized.dta" "`BASE_CD'/podes_panel_b2005_harmonized.dta"
_compare `fh' "podes_panel_p2005_harmonized" ///
    "4. cleandata/podes_panel_p2005_harmonized.dta" "`BASE_CD'/podes_panel_p2005_harmonized.dta"
_compare `fh' "podes_panel_harmonized"    ///
    "4. cleandata/podes_panel_harmonized.dta"     "`BASE_CD'/podes_panel_harmonized.dta"

file close `fh'

* ------------------------------------- outcome means by wave, both vintages ----
* A shift concentrated in one wave points at the cleaner; a uniform shift points
* at the crosswalk or the sample restriction.
foreach side in new old {
    if "`side'" == "new"  local f "4. cleandata/podes_mmi_native_b2005.dta"
    else                  local f "`BASE_CD'/podes_mmi_native_b2005.dta"
    capture confirm file "`f'"
    if !_rc {
        use "`f'", clear
        di as text _newline "=== `side': outcome means by wave (in_sample==1) ==="
        capture confirm variable in_sample
        if !_rc  keep if in_sample == 1
        table year_podes, statistic(mean conflict_intergroup conflict_warga) ///
                          statistic(mean L1_mmi_mean) statistic(count year_podes) nformat(%9.5f)
    }
}

di as text _newline "Diff written to: `OUT'"
log close
