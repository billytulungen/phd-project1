********************************************************************************
* AUDIT_08_outcome_break.do
* Memverifikasi ulang dari MIKRODATA MENTAH bahwa definisi conflict_intergroup
* berubah di 2008, dan mengukur seberapa besar bedanya. Hanya menghasilkan
* hitungan agregat; tidak ada baris mikro yang ditulis ke luar.
* Output: 2. log/AUDIT_08_outcome_break.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
set linesize 200
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_08_outcome_break.log", replace text

di as text _dup(78) "="
di as text "AUDIT 08 - PATAHAN DEFINISI HASIL DI 2008"
di as text _dup(78) "="

*-------------------------------------------------------------------------------
* PODES 2005: gerbang r1202a, jenis utama r1203a
*-------------------------------------------------------------------------------
di as text _newline "--- PODES 2005 mentah ---"
use "00. rawdata/PODES/PODES 2005/podes05.dta", clear
di as text "  AUDIT p05_N = " _N
capture confirm variable r1202a
if _rc {
    di as error "  r1202a tidak ada; variabel tersedia yang mirip:"
    ds r12*
}
else {
    * beberapa gelombang menyimpan jawaban sebagai string; samakan dulu
    capture confirm string variable r1202a
    if !_rc {
        qui gen double _g05 = real(r1202a)
    }
    else qui gen double _g05 = r1202a
    capture confirm string variable r1203a
    if !_rc {
        qui gen double _t05 = real(r1203a)
    }
    else qui gen double _t05 = r1203a
    qui count if _g05 == 1
    local gate = r(N)
    di as text "  AUDIT p05_gate_positive = `gate'"
    qui tab _t05 if _g05 == 1, matcell(_C) matrow(_R)
    di as text "  Jenis utama di antara gerbang positif (1=antar warga, 2=warga-aparat, 3=pelajar, 4=antar suku, 5=lainnya):"
    forvalues i = 1/`=rowsof(_R)' {
        di as text "    AUDIT p05_type_" _R[`i',1] " = " _C[`i',1]
    }
    qui count if _g05 == 1 & inlist(_t05, 2, 3, 5)
    local noncom = r(N)
    di as text "  AUDIT p05_gate_noncommunal = `noncom'"
    qui count if _g05 == 1 & mi(_t05)
    di as text "  AUDIT p05_gate_typemissing = " r(N)
    di as text "  AUDIT p05_share_excluded_under_2008rule = " %6.4f `noncom'/`gate'
    qui count if _g05 == 1 & _t05 == 1
    di as text "  AUDIT p05_warga_only = " r(N)
}

*-------------------------------------------------------------------------------
* PODES 2008: gerbang r1201a, subtipe berbasis cacah
*-------------------------------------------------------------------------------
di as text _newline "--- PODES 2008 mentah ---"
local f08 ""
foreach cand in "podes08.dta" "Podes Desa 2008.dta" "podes2008_desa.dta" {
    capture confirm file "00. rawdata/PODES/PODES 2008/`cand'"
    if !_rc local f08 "`cand'"
}
if "`f08'" == "" {
    di as error "  berkas desa 2008 belum dikenali. Isi folder:"
    local fl : dir "00. rawdata/PODES/PODES 2008" files "*.dta"
    foreach x of local fl {
        di as text "    `x'"
    }
}
else {
    di as text "  berkas: `f08'"
    use "00. rawdata/PODES/PODES 2008/`f08'", clear
    di as text "  AUDIT p08_N = " _N
    capture confirm variable r1201a
    if !_rc {
        capture confirm string variable r1201a
        if !_rc {
            qui gen double _g08 = real(r1201a)
        }
        else qui gen double _g08 = r1201a
        qui count if _g08 == 1
        local g8 = r(N)
        di as text "  AUDIT p08_gate_positive = `g8'"
        capture confirm variable r1201ba_
        if !_rc {
            foreach vv in r1201ba_ r1201bb_ r1201bf_ {
                capture confirm string variable `vv'
                if !_rc {
                    qui gen double _n`vv' = real(`vv')
                }
                else qui gen double _n`vv' = `vv'
            }
            gen byte _w = (_nr1201ba_ > 0) if !mi(_nr1201ba_)
            gen byte _d = (_nr1201bb_ > 0) if !mi(_nr1201bb_)
            gen byte _s = (_nr1201bf_ > 0) if !mi(_nr1201bf_)
            egen byte _comm = rowmax(_w _d _s)
            qui count if _g08 == 1 & _comm == 0
            di as text "  AUDIT p08_gate_no_communal_subtype = " r(N)
            di as text "  AUDIT p08_share_dropped_by_2008rule = " %6.4f r(N)/`g8'
        }
    }
}
di as text _newline _dup(78) "="
log close
