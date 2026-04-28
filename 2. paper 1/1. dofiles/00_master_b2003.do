* ==============================================================================
* 00_master_b2003.do
* Jalankan pipeline hanya untuk baseline id_parent_2003 (b2003).
*
* Cara pakai:
*   cd "/Users/billytulungen/PhD Project/2. paper 1"
*   do "1. dofiles/00_master_b2003.do"
*
* Efeknya pada analisis [8]–[14]:
*   - Hanya memproses podes_mmi_b2003.dta (id_parent_2003, 8 waves)
*   - Output: tab_*_b2003.tex, fig_*_b2003.pdf
*
* Asumsi data pipeline sudah pernah dijalankan:
*   - podes_panel_harmonized.dta sudah ada         → skip_3  = 1
*   - mmi_annual_raster_only.csv sudah ada         → skip_5  = 1
*   - podes_mmi_b2003.dta sudah ada                → skip_7  = 1
*   - dll.
*   Kalau belum pernah run pipeline sama sekali, set PIPELINE_DONE = 0.
* ==============================================================================

cd "/Users/billytulungen/PhD Project/2. paper 1"

local PIPELINE_DONE = 1   // ← 1 = data sudah ada, langsung analisis
                           //   0 = pipeline dari awal (tetap hanya b2003 untuk analisis)

global BASELINE_MODE_OVERRIDE "b2003"

* ── Kalau data pipeline sudah ada, skip semua step data ──────────────────────
if `PIPELINE_DONE' {
    * Pastikan podes_mmi_b2003.dta benar-benar ada sebelum skip
    capture confirm file "4. cleandata/podes_mmi_b2003.dta"
    if _rc != 0 {
        di as error "ERROR: podes_mmi_b2003.dta tidak ditemukan."
        di as error "       Set PIPELINE_DONE = 0 lalu run ulang untuk build data pipeline."
        global BASELINE_MODE_OVERRIDE ""
        exit 601
    }

    * Inject skip flags ke 00_master.do via global (dibaca sebelum locals di-set)
    global SKIP_PIPELINE "1"
}

do "1. dofiles/00_master.do"

global BASELINE_MODE_OVERRIDE ""
global SKIP_PIPELINE ""
