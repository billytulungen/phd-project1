version 19
set more off
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
local CW98 "00. rawdata/Crosswalks/village_crosswalk_1998_2013/"
local files : dir "`CW98'" files "*.dbf"
di "N province DBF files: `: word count `files''"
* inspect first file columns
local f1 : word 1 of `files'
import dbase "`CW98'`f1'", clear case(lower)
di "=== columns of `f1' ==="
ds
di "=== N obs ===" 
count
