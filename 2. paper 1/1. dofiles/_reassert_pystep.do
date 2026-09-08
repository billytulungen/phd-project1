capture log close
log using "2. log/_reassert_pystep.log", replace text
********************************************************************************
* _reassert_pystep.do
* Helper for 00_master_paper1_nb2005.do. Every Tier-B child do-file runs
* `clear all` in its standalone header, and `clear all` drops the master's sibling
* program `_pystep` (it is not on the execution stack while a `_step` child runs, so
* unlike `_step` it does not survive). The first `_pystep` call then fails r(199).
* `_step` re-runs this file after each child to re-establish `_pystep`. Defining a
* program here (rather than inline in `_step`) is required: Stata forbids
* `program define` inside an executing program body.
********************************************************************************
* RETURN CODES (fixed 2026-08-13). Stata's -shell- does NOT propagate the child's
* exit status into _rc; a bare `shell` after a script that exits 7 was measured to
* leave _rc == 111, i.e. unrelated to the child. So until this fix a python step
* that DIED was indistinguishable from one that succeeded: it was never recorded
* in $FAILED and the master reported "All steps OK". The shell itself now touches
* a marker file when the child exits non-zero, and we test for that marker.
capture program drop _pystep
program define _pystep
    args tag pyexe file
    di as text _newline "[`tag'] python `file'"
    tempfile pyfail
    shell "`pyexe'" "`file'" || touch "`pyfail'"
    capture confirm file "`pyfail'"
    if !_rc {
        di as error "[`tag'] FAILED (python exited non-zero)  (`file')"
        global FAILED "$FAILED `tag'(py)"
        global N_FAILED = $N_FAILED + 1
    }
    else {
        di as text "[`tag'] OK"
    }
end
capture log close
