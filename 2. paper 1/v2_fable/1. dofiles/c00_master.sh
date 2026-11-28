#!/bin/zsh
# c00_master.sh  (v2_fable)
# Reproduces every table and figure of the Paper 1 v2 rebuild from the Stage A crosswalk audit to the LaTeX tables,
# in order, with one log per step in v2_fable/2. log/. Frozen scripts (PAP_v2_kode.sha256) are hash-checked first
# and never edited; c02 --mode aktual refuses to run unless PAP_v2.md matches PAP_v2.sha256.
#
# Usage:  zsh "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles/c00_master.sh" [--skip-ri]
#   --skip-ri  skip c02 (the 4-minute RI step) and reuse its outputs; everything downstream is rebuilt.
# Requirements: gis-env python 3.11 (pandas, numpy, scipy, geopandas, matplotlib), StataNow MP with honestdid and
#   boottest, TeX Live (pdflatex, booktabs, threeparttable, rotating). About 22 minutes end to end on an 8 GB Mac
#   (8 for the frozen chain, 14 for the exploratory CAS26 chain: 8 exposure rebuild, 4.5 RI, the rest small).
set -e
set -o pipefail
V2="/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
CODE="$V2/1. dofiles"
LOGD="$V2/2. log"
TABD="$V2/5. output/tables"
PY=/Users/billytulungen/gis-env/bin/python
STATA=/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp
export PYTHONHASHSEED=0
SKIP_RI=0
[[ "${1:-}" == "--skip-ri" ]] && SKIP_RI=1
MASTER_LOG="$LOGD/c00_master.log"
echo "# c00_master.sh started $(date '+%Y-%m-%d %H:%M:%S')" | tee "$MASTER_LOG"

step() {   # step <label> <command...>: run from /private/tmp (python -I), tee stdout to its own log
  local label=$1; shift
  echo "[$(date '+%H:%M:%S')] $label" | tee -a "$MASTER_LOG"
  ( cd /private/tmp && "$@" ) 2>&1 | tee "$LOGD/$label.stdout"
  echo "[$(date '+%H:%M:%S')] $label done" | tee -a "$MASTER_LOG"
}

# 0. integrity: frozen PAP and code hashes
cd "$V2/quality_reports"
[[ "$(shasum -a 256 PAP_v2.md | cut -d' ' -f1)" == "$(cut -d' ' -f1 PAP_v2.sha256)" ]] || { echo "PAP_v2.md hash mismatch" | tee -a "$MASTER_LOG"; exit 2; }
cd "$CODE"
shasum -a 256 -c "$V2/quality_reports/PAP_v2_kode.sha256" | tee -a "$MASTER_LOG"

# A. crosswalk attrition (outcome-blind)
step a01_atrisi_crosswalk  "$PY" -I "$CODE/a01_atrisi_crosswalk.py"
# C1. exposure alternatives, sample, episode table
step c01b_mmi_alt_titik    "$PY" -I "$CODE/c01b_mmi_alt_titik.py"
step c01_sampel            "$PY" -I "$CODE/c01_sampel.py"
# C2. estimation (frozen), inference in Stata, checks, tables, figures
if [[ $SKIP_RI -eq 0 ]]; then
  step c02_estimasi        "$PY" -I "$CODE/c02_estimasi.py" --mode aktual
fi
( cd "$CODE" && "$STATA" -b do c03_honestdid.do && "$STATA" -b do c04_boottest.do && rm -f c03_honestdid.log c04_boottest.log )
for f in c03_honestdid c04_boottest; do
  if grep -q -E "^r\([0-9]+\);" "$LOGD/$f.log"; then echo "Stata error in $f.log" | tee -a "$MASTER_LOG"; exit 3; fi
done
echo "[$(date '+%H:%M:%S')] c03, c04 done (logs in 2. log/)" | tee -a "$MASTER_LOG"
step c08_cek_independen    "$PY" -I "$CODE/c08_cek_independen.py"
step c09_dekomposisi_v1    "$PY" -I "$CODE/c09_dekomposisi_v1.py"
step c06_bh                "$PY" -I "$CODE/c06_bh.py"
# F. exploratory analyses added in review (logged in log_deviasi_v2.md on 12 Nov 2026); c05 and c07 read their output
step c10_eksplorasi_wasit  "$PY" -I "$CODE/c10_eksplorasi_wasit.py"
# G. exploratory robustness on the CAS26 crosswalk (Cassidy et al. 2026 lineage; logged in log_deviasi_v2.md on
#    13 Nov 2026). Copies of the frozen scripts with only the crosswalk, exposure inputs and output suffix changed;
#    c03 and c04 are the frozen do-files called with the suffix argument. c07 reads c02_estimasi_CAS26.csv.
#    The exposure rebuild (polygons, MMI for 2,114 events) takes about 8 minutes; parts go to a scratch folder.
SCRATCH="${TMPDIR:-/private/tmp}/v2_fable_cas26"; mkdir -p "$SCRATCH"
step c11_peta_cas26            "$PY" -I "$CODE/c11_peta_cas26.py"
rm -rf "$SCRATCH/mmi_parts_cas26"
step c11_mmi_cas26             "$PY" -I "$CODE/c11_mmi_cas26.py" "$SCRATCH"
step c11_episode_cas26         "$PY" -I "$CODE/c11_episode_cas26.py"
step c11_validasi_paparan_cas26 "$PY" -I "$CODE/c11_validasi_paparan_cas26.py"
step c11_mmi_alt_titik_cas26   "$PY" -I "$CODE/c11_mmi_alt_titik_cas26.py"
step c11_sampel_cas26          "$PY" -I "$CODE/c11_sampel_cas26.py"
if [[ $SKIP_RI -eq 0 ]]; then
  step c11_estimasi_cas26      "$PY" -I "$CODE/c11_estimasi_cas26.py" --mode aktual
fi
( cd "$CODE" && "$STATA" -b do c03_honestdid.do _CAS26 && "$STATA" -b do c04_boottest.do _CAS26 && rm -f c03_honestdid.log c04_boottest.log )
for f in c03_honestdid_CAS26 c04_boottest_CAS26; do
  if grep -q -E "^r\([0-9]+\);" "$LOGD/$f.log"; then echo "Stata error in $f.log" | tee -a "$MASTER_LOG"; exit 3; fi
done
step c11_cek_independen_cas26  "$PY" -I "$CODE/c11_cek_independen_cas26.py"
step c05_gambar            "$PY" -I "$CODE/c05_gambar.py"
step c07_tabel             "$PY" -I "$CODE/c07_tabel.py"
( cd "$TABD" && /Library/TeX/texbin/pdflatex -interaction=nonstopmode -halt-on-error uji_kompilasi_tabel.tex > /dev/null && rm -f uji_kompilasi_tabel.aux uji_kompilasi_tabel.log )
echo "[$(date '+%H:%M:%S')] tables compile (uji_kompilasi_tabel.pdf)" | tee -a "$MASTER_LOG"

# manifest of result files
cd "$V2"
shasum -a 256 "5. output/tables"/*.csv "5. output/tables"/tab_*.tex "5. output/figures"/*.pdf > "$V2/quality_reports/HASIL_BEKU_v2_2.sha256"   # v2_2 = with the exploratory CAS26 row (13 Nov); HASIL_BEKU_v2.sha256 (11 Nov) and HASIL_BEKU_v2_1.sha256 (12 Nov, Stage F) are kept unchanged
echo "# c00_master.sh finished $(date '+%Y-%m-%d %H:%M:%S'); manifest quality_reports/HASIL_BEKU_v2_2.sha256" | tee -a "$MASTER_LOG"
