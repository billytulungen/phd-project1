********************************************************************************
* M2a_batch_fast.do — run the fast (reghdfe/esttab) paper-table producers on the
* migrated native-2005 inputs. Each child writes its own log (read individually).
* capture noisily so one failure does not halt the batch.
********************************************************************************
version 19
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1"

di as text "==== M2a batch START $S_DATE $S_TIME ===="

capture noisily do "1. dofiles/11_export_mechanism_windowed_nb2005.do"
di as text ">>> done 11_export_mechanism_windowed  rc=" _rc
capture noisily do "1. dofiles/09_mechanism_het_nb2005.do"
di as text ">>> done 09_mechanism_het  rc=" _rc
capture noisily do "1. dofiles/08_robustness_alt_outcome_nb2005.do"
di as text ">>> done 08_robustness_alt_outcome  rc=" _rc
capture noisily do "1. dofiles/08_slopebalance_nb2005.do"
di as text ">>> done 08_slopebalance  rc=" _rc
capture noisily do "1. dofiles/08_robustness_alt_cluster_nb2005.do"
di as text ">>> done 08_robustness_alt_cluster  rc=" _rc

di as text "==== M2a batch DONE $S_DATE $S_TIME ===="
