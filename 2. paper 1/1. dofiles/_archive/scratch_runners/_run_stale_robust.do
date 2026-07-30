********************************************************************************
* _run_stale_robust.do
* Refresh the non-master robustness do-files that use the (now clean) $ctrl_base and
* whose logs are stale (Jul 10-15, pre-Block0). Each is self-contained (own header,
* own log). Run in sequence so the paper's cited numbers can be swept from FRESH logs.
* clear before each so the child unicode-before-clear header does not error r(4)
* (same issue fixed in the master's _step).
********************************************************************************
version 19
clear all
set more off

foreach f in "08_slopebalance_nb2005" "08_covariate_pretrends_nb2005" ///
             "08_minctrl_pretrend_nb2005" "26_pretrend_joint_nb2005" ///
             "08_nonlinear_clogit_nb2005" "08_altmmi_ctrl_nb2005" {
    clear
    di as text _newline(2) "================ RUN `f' ================"
    capture noisily do "1. dofiles/`f'.do"
    if _rc di as error "  *** `f' FAILED rc=`=_rc'"
}
di as text _newline "==== _run_stale_robust DONE $S_DATE $S_TIME ===="
