version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/06b_krb_convert_b2003.log", replace text

di _dup(70) "="
di "06b_krb_convert_b2003.do  START  $S_DATE  $S_TIME"
di "Convert krb_desa_raw.csv → krb_flag_b2003.csv (threshold: kelas_num >= 3)"
di _dup(70) "="

capture confirm file "4. cleandata/krb_desa_raw.csv"
if _rc != 0 {
    di as error "ERROR: krb_desa_raw.csv not found. Run 06_krb_join_b2003.do first."
    exit 1
}

capture confirm file "4. cleandata/krb_flag_b2003.csv"
if _rc == 0 {
    di "  krb_flag_b2003.csv already exists — skipping."
}
else {
    local KRB_MIN_KELAS = 3

    preserve
        import delimited "4. cleandata/krb_desa_raw.csv", ///
            clear varnames(1) stringcols(_all)

        gen str10 _id_tmp = string(real(id_parent_2003), "%010.0f")
        replace id_parent_2003 = _id_tmp if !missing(real(id_parent_2003))
        drop _id_tmp

        destring krb_kelas_num, replace force

        gen byte krb_medium_high = (krb_kelas_num >= `KRB_MIN_KELAS') ///
            if !missing(krb_kelas_num)

        keep id_parent_2003 krb_kelas_num krb_medium_high
        duplicates drop id_parent_2003, force

        quietly count if krb_medium_high == 1
        di "  in_sample=1 (kelas_num >= `KRB_MIN_KELAS'): " r(N) " villages"
        quietly count if krb_medium_high == 0
        di "  in_sample=0: " r(N) " villages"
        quietly count if missing(krb_medium_high)
        di "  Not covered by KRB map: " r(N) " villages"

        export delimited using "4. cleandata/krb_flag_b2003.csv", replace
        di "  Saved: 4. cleandata/krb_flag_b2003.csv"
    restore
}

confirm file "4. cleandata/krb_flag_b2003.csv"
di ""
di "06b_krb_convert_b2003.do  DONE  $S_TIME"

log close
