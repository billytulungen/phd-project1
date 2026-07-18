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
capture program drop _pystep
program define _pystep
    args tag pyexe file
    di as text _newline "[`tag'] python `file'"
    shell "`pyexe'" "`file'"
end
