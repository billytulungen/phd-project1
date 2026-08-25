********************************************************************************
* _run_crosswalk_native_2011.do
* Thin runner: build the native id_parent_2011 crosswalk.
* Output: 3. temp/chain_crosswalk_to_2011.csv
********************************************************************************
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
do "1. dofiles/auxiliary/build_chain_crosswalk_native.do" 2011
