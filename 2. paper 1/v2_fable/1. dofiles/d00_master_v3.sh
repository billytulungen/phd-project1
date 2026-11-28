#!/bin/zsh
# d00_master_v3.sh  (v2_fable, PAP v3)
# Reproduces every table and figure of the PAP v3 run, in order, with one log per step in v2_fable/2. log/.
# The v2 chain and its exploratory CAS26 block stay in c00_master.sh, which this script does not call or change.
# Frozen: PAP_v3.md (PAP_v3.sha256) and d00-d04 (PAP_v3_kode.sha256); both are hash-checked before and after, and
# d02 --mode aktual itself refuses to run unless PAP_v3.md matches its hash.
#
# Usage:  zsh "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles/d00_master_v3.sh"
# Inputs built earlier and not rebuilt here (hash-checked inside d00/d01/d02): the crosswalk
#   4. cleandata/crosswalk_cassidy_v3.parquet (a04_crosswalk_cassidy_v3.py after v3_kerja/cassidy_run/master.do, 25 min),
#   the exposure files c11_*_CAS26 (c00_master.sh block G, 8 min) and the frozen CW2 sample c01_*.parquet (R7).
# Requirements: gis-env python 3.11 (pandas, numpy, scipy, geopandas, matplotlib), StataNow MP with honestdid and
#   boottest, TeX Live. About three minutes end to end on an 8 GB Mac.
set -e
set -o pipefail
V2="/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
CODE="$V2/1. dofiles"; LOGD="$V2/2. log"; TABD="$V2/5. output/tables"; QR="$V2/quality_reports"
PY=/Users/billytulungen/gis-env/bin/python
STATA=/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp
export PYTHONHASHSEED=0
MASTER_LOG="$LOGD/d00_master_v3.log"
echo "# d00_master_v3.sh started $(date '+%Y-%m-%d %H:%M:%S')" | tee "$MASTER_LOG"

step() {   # step <label> <command...>: run from /private/tmp (python -I), tee stdout to its own log
  local label=$1; shift
  echo "[$(date '+%H:%M:%S')] $label" | tee -a "$MASTER_LOG"
  ( cd /private/tmp && "$@" ) 2>&1 | tee "$LOGD/$label.stdout"
  echo "[$(date '+%H:%M:%S')] $label done" | tee -a "$MASTER_LOG"
}
beku() {   # frozen plan and frozen code must match their recorded hashes
  [[ "$(shasum -a 256 "$QR/PAP_v3.md" | cut -d' ' -f1)" == "$(cut -d' ' -f1 "$QR/PAP_v3.sha256")" ]] || { echo "PAP_v3.md hash mismatch" | tee -a "$MASTER_LOG"; exit 2; }
  ( cd "$CODE" && shasum -a 256 -c "$QR/PAP_v3_kode.sha256" ) | tee -a "$MASTER_LOG"
}

beku
# 1. sample (does not depend on the mode), estimation on the actual pairs (frozen)
step d01_sampel_v3         "$PY" -I "$CODE/d01_sampel_v3.py"
step d02_estimasi_v3       "$PY" -I "$CODE/d02_estimasi_v3.py" --mode aktual
# 2. HonestDiD and wild cluster bootstrap in Stata (frozen do-files, suffix argument _v3; relative names)
( cd "$CODE" && "$STATA" -b do d03_honestdid_v3.do _v3 && "$STATA" -b do d04_boottest_v3.do _v3 && rm -f d03_honestdid_v3.log d04_boottest_v3.log )
for f in d03_honestdid_v3 d04_boottest_v3; do
  if grep -q -E "^r\([0-9]+\);" "$LOGD/$f.log"; then echo "Stata error in $f.log" | tee -a "$MASTER_LOG"; exit 3; fi
done
echo "[$(date '+%H:%M:%S')] d03, d04 done (logs in 2. log/)" | tee -a "$MASTER_LOG"
# 3. independent recomputation (exits non-zero unless every number agrees to 4 decimals)
step d08_cek_independen_v3 "$PY" -I "$CODE/d08_cek_independen_v3.py"
# 4. deviation D1 (log_deviasi_v3.md): descriptive levels by wave; exploratory
step d09_level_per_gelombang_v3 "$PY" -I "$CODE/d09_level_per_gelombang_v3.py"
# 5. tables and figures
step d07_tabel_v3          "$PY" -I "$CODE/d07_tabel_v3.py"
step d05_gambar_v3         "$PY" -I "$CODE/d05_gambar_v3.py"
( cd "$TABD" && /Library/TeX/texbin/pdflatex -interaction=nonstopmode -halt-on-error uji_kompilasi_tabel_v3.tex > /dev/null && rm -f uji_kompilasi_tabel_v3.aux uji_kompilasi_tabel_v3.log )
echo "[$(date '+%H:%M:%S')] tables compile (uji_kompilasi_tabel_v3.pdf)" | tee -a "$MASTER_LOG"
beku

# 6. manifest of the v3 result files: an explicit list, so that no v2 output is covered or touched
cd "$V2"
T="5. output/tables"; F="5. output/figures"
FILES=(
  "$T/D1_tabel_episode_v3.csv"
  "$T/d02_estimasi_v3.csv" "$T/d02_per_episode_v3.csv" "$T/d02_keseimbangan_v3.csv" "$T/d02_pratren_v3.csv"
  "$T/d02_daya_pratren_v3.csv" "$T/d02_mde_v3.csv" "$T/d02_bh_v3.csv" "$T/d02_komposisi_lead_v3.csv"
  "$T/d02_sel_plasebo_v3.csv" "$T/d02_sel_plasebo_lead_v3.csv" "$T/d02_pasangan_plasebo_v3.csv"
  "$T/d02_ancova_dekomposisi_v3.csv" "$T/d02_alternatif_v3.csv" "$T/d02_alternatif_kohort_v3.csv"
  "$T/d02_honestdid_bV_v3.csv" "$T/d02_tumpukan_v3.csv" "$T/d02_cakupan_v3_PLASEBO.csv"
  "$T/d03_honestdid_v3.csv" "$T/d03_honestdid_titik_patah_v3.csv" "$T/d04_boottest_v3.csv"
  "$T/d08_cek_independen_v3.csv" "$T/d09_level_per_gelombang_v3.csv" "$T/d07_angka_naskah_v3.csv"
  "$T/tab_T1_episode_keseimbangan_v3.tex" "$T/tab_T2_utama_v3.tex" "$T/tab_T3_diagnostik_v3.tex"
  "$T/tab_T4_mekanisme_v3.tex" "$T/tab_T5_heterogenitas_v3.tex" "$T/tab_A1_ketahanan_v3.tex"
  "$T/tab_A2_tahap_pertama_v3.tex" "$T/tab_A3_atrisi_crosswalk_v3.tex" "$T/tab_A4_dosis_v3.tex"
  "$T/tab_A5_lead_per_episode_v3.tex" "$T/tab_A6_sel_plasebo_v3.tex" "$T/tab_A7_ancova_v3.tex"
  "$T/tab_A8_alternatif_v3.tex" "$T/tab_A9_daya_cakupan_v3.tex"
  "$F/fig_F1_peta_episode_v3.pdf" "$F/fig_F1b_sebaran_mmi_v3.pdf" "$F/fig_F2_studi_peristiwa_v3.pdf"
  "$F/fig_F3_honestdid_v3.pdf" "$F/fig_F4_buang_satu_v3.pdf" "$F/fig_F5_tahap_pertama_v3.pdf"
  "$F/fig_F6_level_per_episode_v3.pdf"
)
shasum -a 256 "${FILES[@]}" > "$QR/HASIL_BEKU_v3.sha256"
shasum -a 256 -c "$QR/HASIL_BEKU_v3.sha256" | grep -v ': OK$' || true
echo "# d00_master_v3.sh finished $(date '+%Y-%m-%d %H:%M:%S'); manifest quality_reports/HASIL_BEKU_v3.sha256 (${#FILES[@]} files)" | tee -a "$MASTER_LOG"
