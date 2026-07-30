* 08_analysis_main_b2003.do — thin wrapper: set B_TAGS_ACTIVE then call shared script
* Log management handled by 06_analysis_main.do (log: 2. log/06_analysis_main.log)
* Safe to run standalone or from 00_master_b2003.do

global B_TAGS_ACTIVE "b2003"
do "1. dofiles/06_analysis_main.do"
global B_TAGS_ACTIVE ""
