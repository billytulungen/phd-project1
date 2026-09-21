if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
********************************************************************************
* crimewaves.do -- single source of truth for which PODES waves carry the
* crime module (theft / robbery / assault).
*
* WHY THIS FILE EXISTS (2026-09-21)
* --------------------------------
* Until today, twenty do-files each hard-coded
*     inlist(year_podes, $CRIMEWAVES)
* on the belief that the crime module was fielded in only five waves. That
* belief was wrong. It came from a SILENT EXTRACTION FAILURE, not from the
* survey: PODES 2011 carries block R1303 "tindak pidana" and PODES 2014 carries
* R1303A, but both use column-naming conventions different from 2018/2021/2024,
* so the old builder looked for names that did not exist and emitted empty
* columns without erroring. See 1. dofiles/mechanism/09_build_mech_fresh_p2005.py
* for the verified per-wave item mapping.
*
* Recovering the two waves raises the common composition sample from 211,214 to
* 300,018 village-waves (+42%).
*
* USAGE
* -----
*   do "1. dofiles/auxiliary/crimewaves.do"
*   ... keep if inlist(year_podes, $CRIMEWAVES)
*
* To reproduce the retired five-wave sample as a robustness check, set the
* global BEFORE calling a do-file:
*   global CRIMEWAVES 2005, 2008, 2018, 2021, 2024
********************************************************************************
if "$CRIMEWAVES" == "" {
    global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
}
di as text "  [crimewaves] CRIMEWAVES = $CRIMEWAVES"
