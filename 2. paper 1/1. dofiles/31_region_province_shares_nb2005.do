********************************************************************************
* 31_region_province_shares_nb2005.do
* Pangsa desa yang PERNAH melaporkan konflik komunal, per provinsi, pada sampel
* in-sample nb2005. Menyediakan sumber untuk rincian provinsi di app:region_detail
* yang selama ini hanya ada di prosa (Maluku 55%, Sulut/Sulteng 20-32%, NTT 30%,
* Jawa 10-15%, Aceh 5%) tanpa produser mana pun.
* Output: 5. output/tables/tab_region_province_shares_nb2005.tex
********************************************************************************
version 19
clear all
* clear all HARUS mendahului unicode: kalau masih ada data di memori dari
* perintah sebelumnya, `unicode encoding set` gagal r(4) dan do-file mati di
* baris ketiga. Konvensi header proyek menaruhnya terbalik.
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/31_region_province_shares_nb2005.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

* Pernah melaporkan konflik, di tingkat desa (bukan desa-gelombang).
bysort village_code: egen byte ever_conflict = max(conflict_any)
bysort village_code: keep if _n == 1

di as text _newline "RESULT desa in-sample: " _N
count if ever_conflict == 1
di as text "RESULT pernah konflik: " r(N) "  (" %5.1f 100*r(N)/_N "%)"

* ---- pangsa per provinsi -----------------------------------------------------
* prov_id dua digit pertama kode BPS; label dari `province' bila ada.
capture confirm variable prov_id
if _rc {
    gen long prov_id = floor(village_code/1e8)
}

preserve
    collapse (count) n_desa = ever_conflict (sum) n_ever = ever_conflict, by(prov_id)
    gen double share = 100*n_ever/n_desa
    gsort -share
    di as text _newline "=== PANGSA PERNAH-KONFLIK PER PROVINSI (in-sample) ==="
    list prov_id n_desa n_ever share, clean noobs
    export delimited using "5. output/tables/tab_region_province_shares_nb2005.csv", replace

    * Provinsi yang disebut prosa, dicetak eksplisit supaya angkanya bisa dikutip.
    di as text _newline "=== PROVINSI YANG DISEBUT PROSA ==="
    * 81/82 Maluku & Maluku Utara; 71/72 Sulut & Sulteng; 53 NTT; 11 Aceh;
    * 31-36 Jawa (DKI, Jabar, Jateng, DIY, Jatim, Banten)
    foreach p in 11 31 32 33 34 35 36 53 71 72 81 82 {
        quietly count if prov_id == `p'
        if r(N) > 0 {
            quietly summarize share if prov_id == `p', meanonly
            di as text "RESULT prov " %2.0f `p' ": " %5.1f r(mean) "%"
        }
    }
restore

log close
