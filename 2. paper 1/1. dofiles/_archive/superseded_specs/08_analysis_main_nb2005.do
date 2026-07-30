* 08_analysis_main_nb2005.do — thin wrapper: set B_TAGS_ACTIVE then call shared script
* Log management handled by 06_analysis_main.do (log: 2. log/06_analysis_main.log)
* Safe to run standalone or from 00_master_nb2005.do

global B_TAGS_ACTIVE "nb2005"
do "1. dofiles/06_analysis_main.do"
global B_TAGS_ACTIVE ""
