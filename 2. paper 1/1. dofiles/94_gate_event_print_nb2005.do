********************************************************************************
* 94_gate_event_print_nb2005.do   (baru, 2026-09-24)
* Tindak lanjut audit (temuan 12). Dekomposisi per gempa pada gate yang dikutip
* Bagian 6.1 (Lombok, Palu, Ambon, 88,7 persen, -0,24 tanpa ketiganya, +1,05
* rata-rata equal-event 16 gempa sisanya) hanya ada di 3. temp/gate_event.dta
* yang ditulis 18_gate_shocklevel. Berkas ini mencetaknya ke log sebagai jejak.
* Output: 2. log/94_gate_event_print_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/94_gate_event_print_nb2005.log", replace text

use "3. temp/gate_event.dta", clear
describe
list, noobs abbreviate(20) separator(0)
log close
