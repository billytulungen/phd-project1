********************************************************************************
* 00_master.do
* Master replikasi Paper 1 (Earthquakes and Conflict): menjalankan seluruh rantai
* dari data mentah (00. input) sampai naskah PDF (6. paper/main.pdf).
* Output: semua berkas di 4. cleandata, 5. output, 6. paper
*
* Python: ~/gis-env (3.11), dijalankan dengan -I dan PYTHONHASHSEED=0.
* Stata 19 (StataNow MP) untuk HonestDiD (paket honestdid).
* Tahap:
*   BUILD = 1 : G1, bangun data dari mentah (unduh ShakeMap butuh internet;
*               rantai desa Indonesia +-50 menit, butuh memori besar)
*   BUILD = 0 : mulai dari 4. cleandata yang sudah ada (bawaan)
* Estimasi G4 hanya berjalan bila PAP_v1.md cocok dengan hash bekunya.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/00_master.log", replace text

local BUILD = 0
local PY "env PYTHONHASHSEED=0 /Users/billytulungen/gis-env/bin/python -I"
local D "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles"

if `BUILD' == 1 {
    * G1 global: ShakeMap grids (network), exposure, outcome, cell attributes
    shell cd /private/tmp && `PY' "`D'/g1_01_unduh_grid_mmi.py"
    shell cd /private/tmp && `PY' "`D'/g1_02_paparan_global.py"
    shell cd /private/tmp && `PY' "`D'/g1_03_luaran_global.py"
    shell cd /private/tmp && `PY' "`D'/g1_04_atribut_sel_global.py"
    * G1 Indonesia: crosswalk, PODES, maps, village exposure
    shell bash "`D'/indonesia/00_jalankan_indonesia.sh"
}

* G2: design gates (placebo dates/pairs only) and balance
shell cd /private/tmp && `PY' "`D'/g2_01_gerbang_daya_global.py"
shell cd /private/tmp && `PY' "`D'/g2_02_pilihan_daya_global.py"
shell cd /private/tmp && `PY' "`D'/g2_03_keseimbangan_global.py"
shell cd /private/tmp && `PY' "`D'/g2_04_gerbang_indonesia.py"

* G4: estimation on actual dates (asserts the frozen PAP hash)
shell cd /private/tmp && `PY' "`D'/g4_01_estimasi_global.py" aktual
shell cd /private/tmp && `PY' "`D'/g4_02_estimasi_indonesia.py" aktual

* G5: HonestDiD
clear   // unicode encoding set in the called do-file needs empty memory
do "`D'/g5_01_honestdid.do"
* g5_01 closes all logs; reopen the master log
log using "2. log/00_master.log", append text

* G5 (exploratory, outside the PAP; logged in quality_reports/log_deviasi.md before running)
shell cd /private/tmp && `PY' "`D'/g5_02_eksplorasi.py"
shell cd /private/tmp && `PY' "`D'/g5_03_ekspor_tumpukan.py"
clear   // unicode encoding set in the called do-file needs empty memory
do "`D'/g5_04_estimator_alternatif.do"
log using "2. log/00_master.log", append text
shell cd /private/tmp && `PY' "`D'/g5_05_eksplorasi_lanjutan.py"
clear   // unicode encoding set in the called do-file needs empty memory
do "`D'/g5_06_honestdid_halus.do"
log using "2. log/00_master.log", append text
* ACLED (exploratory): Indonesia (local file) and global (complete API download of 8 Nov 2026, all countries 1997-2025-11-08; see 0. dataset/konflik/acled_global/README.md)
shell cd /private/tmp && `PY' "`D'/g5_07_acled_indonesia.py"
shell cd /private/tmp && `PY' "`D'/g5_08_acled_global.py"
shell cd /private/tmp && `PY' "`D'/g5_09_global_indonesia.py"
shell cd /private/tmp && `PY' "`D'/g5_10_isolasi_global.py"
shell cd /private/tmp && `PY' "`D'/g5_11_isolasi_indonesia.py"
* census timing and recall windows (data-generating process, E48-E52)
shell cd /private/tmp && `PY' "`D'/g5_12_dgp_indonesia.py"
shell cd /private/tmp && `PY' "`D'/g5_13_wasit_indonesia.py"
shell cd /private/tmp && `PY' "`D'/g5_14_wasit_sisa.py"
shell cd /private/tmp && `PY' "`D'/g5_15_artefak.py"
shell cd /private/tmp && `PY' "`D'/g5_16_komposisi.py"
shell cd /private/tmp && `PY' "`D'/g5_17_validasi.py"

* G6: tables, figures, manuscript
cd "/Users/billytulungen/PhD Project/2. paper 1"
shell cd /private/tmp && `PY' "`D'/g6_01_tabel_gambar.py"
shell cd /private/tmp && `PY' "`D'/g6_02_peta_desa_mmi.py"
shell cd /private/tmp && `PY' "`D'/g6_03_tabel_indonesia.py"
shell bash "/Users/billytulungen/PhD Project/2. paper 1/6. paper/bangun.sh"

display "00_master selesai: $S_DATE $S_TIME"
log close
