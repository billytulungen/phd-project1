* diag_treatment_krb.do
* Bandingkan treatment counts: in_sample==1 vs in_sample==0 vs full panel

use "2. paper 1/4. cleandata/podes_mmi_b2003.dta", clear

di "=== N per in_sample category ==="
tab in_sample, miss

di ""
di "=== Treated (L_D_mmi6==1) per wave × in_sample ==="
di "year | in_s=1 (KRB Med/High) | in_s=0 (KRB Low) | in_s=. (no KRB) | total"

foreach yr in 2002 2005 2008 2011 2014 2018 2021 2024 {
    count if year_podes==`yr' & in_sample==1 & L_D_mmi6==1
    local n1 = r(N)
    count if year_podes==`yr' & in_sample==0 & L_D_mmi6==1
    local n0 = r(N)
    count if year_podes==`yr' & missing(in_sample) & L_D_mmi6==1
    local nm = r(N)
    local tot = `n1' + `n0' + `nm'
    di "  `yr' | `n1' | `n0' | `nm' | `tot'"
}

di ""
di "=== Mean L_mmi_mean per wave × in_sample ==="
di "year | mean_KRBhi | mean_KRBlo | mean_noKRB"
foreach yr in 2002 2005 2008 2011 2014 2018 2021 2024 {
    sum L_mmi_mean if year_podes==`yr' & in_sample==1, meanonly
    local m1 = r(mean)
    sum L_mmi_mean if year_podes==`yr' & in_sample==0, meanonly
    local m0 = r(mean)
    sum L_mmi_mean if year_podes==`yr' & missing(in_sample), meanonly
    local mm = r(mean)
    di "  `yr' | " %5.3f `m1' " | " %5.3f `m0' " | " %5.3f `mm'
}

di ""
di "=== TOTAL treated across all waves ==="
count if in_sample==1 & L_D_mmi6==1
di "Total treated obs (KRB Med/High): " r(N)
count if in_sample==0 & L_D_mmi6==1
di "Total treated obs (KRB Low):      " r(N)
count if missing(in_sample) & L_D_mmi6==1
di "Total treated obs (no KRB):       " r(N)
count if L_D_mmi6==1
di "Total treated obs (all):          " r(N)

di ""
di "=== KRB High vs Medium breakdown (jika ada kelas_krb) ==="
cap tab kelas_krb if L_D_mmi6==1, miss
cap tab krb_kelas if L_D_mmi6==1, miss
cap tab krb_class if L_D_mmi6==1, miss

di "=== DONE ==="
