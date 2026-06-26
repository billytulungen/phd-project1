/*
Stage 8: Final adversarial review and QA.

This wrapper runs the Python QA script. It does not estimate any model,
does not create preliminary results, and does not overwrite Stage 7 originals.
*/

clear all
set more off

local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

local py "/usr/bin/python3"
local script "`root'/1. dofiles/stage8_final_qa_review.py"

display as text "Running Stage 8 final QA review..."
shell "`py'" "`script'"

display as result "Stage 8 finished. Outputs are in 5. output/drafts and 5. output/tables."
