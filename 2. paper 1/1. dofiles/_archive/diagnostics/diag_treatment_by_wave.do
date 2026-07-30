* diag_treatment_by_wave.do
* Cek distribusi treatment (MMI) per PODES wave di dataset analisis

use "2. paper 1/4. cleandata/podes_mmi_b2003.dta", clear

di "=== Treatment coverage by PODES wave (in_sample==1) ==="
di "N in_sample: "
count if in_sample == 1

* ── Treatment distribution per wave ──────────────────────────────────────
di ""
di "=== L_mmi_mean (L1) per wave ==="
bysort year_podes: sum L_mmi_mean if in_sample == 1

di ""
di "=== Villages treated (L_D_mmi6==1) per wave ==="
bysort year_podes: sum L_D_mmi6 if in_sample == 1

di ""
di "=== Compact summary: N treated per wave ==="
di "year_podes | N_treated_L_D_mmi6 | share_treated | mean_mmi_treated"
foreach yr in 2002 2005 2008 2011 2014 2018 2021 2024 {
    count if year_podes == `yr' & in_sample == 1 & L_D_mmi6 == 1
    local n_treat = r(N)
    count if year_podes == `yr' & in_sample == 1
    local n_wave = r(N)
    sum L_mmi_mean if year_podes == `yr' & in_sample == 1 & L_D_mmi6 == 1, meanonly
    local mean_mmi = r(mean)
    di "  `yr' | " `n_treat' " | " %5.2f `n_treat'/`n_wave'*100 "% | " %5.2f `mean_mmi'
}

di ""
di "=== L_D_mmi5 (MMI>=5 threshold) per wave ==="
foreach yr in 2002 2005 2008 2011 2014 2018 2021 2024 {
    count if year_podes == `yr' & in_sample == 1 & L_D_mmi5 == 1
    local n5 = r(N)
    count if year_podes == `yr' & in_sample == 1
    local nw = r(N)
    di "  `yr' MMI5+: " `n5' " (" %5.2f `n5'/`nw'*100 "%)"
}

di ""
di "=== Missing L_mmi_mean per wave ==="
foreach yr in 2002 2005 2008 2011 2014 2018 2021 2024 {
    count if year_podes == `yr' & in_sample == 1 & missing(L_mmi_mean)
    local nmiss = r(N)
    count if year_podes == `yr' & in_sample == 1
    local nw = r(N)
    di "  `yr' missing L_mmi_mean: " `nmiss' "/" `nw' " (" %5.1f `nmiss'/`nw'*100 "%)"
}

di ""
di "=== Continuous mmi_mean distribution at wave level ==="
di "(checking if 'never treated' = mmi_mean missing or = 0)"
foreach yr in 2002 2005 2008 2011 2014 2018 2021 2024 {
    sum L_mmi_mean if year_podes == `yr' & in_sample == 1 & !missing(L_mmi_mean)
    di "  `yr': N=" r(N) " mean=" %5.3f r(mean) " p90=" %5.2f r(p90) " max=" %5.2f r(max) " (nonmissing obs)"
}

di "=== DONE ==="
