#!/bin/zsh
# m00_jalan_ulang_sesi.sh (v2_fable): re-runs, in order and from scratch, every analysis added on 13 Nov 2026 outside
# the frozen PAP v3 chain (D3-D7, monthly design), then rebuilds the v4 manuscript and the explanatory PDF.
# Frozen scripts d00-d04 are not run; their outputs are only read.
set -e
set -o pipefail
V2="/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
PY="/Users/billytulungen/gis-env/bin/python3 -I"
STATA=/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp
TMPD=$(mktemp -d)
cd "$V2"
step() { echo "== $(date +%H:%M:%S) $1"; }
stata_do() {   # batch Stata needs a wrapper because the path contains spaces
  printf 'do "%s"\n' "$V2/1. dofiles/$1" > "$TMPD/w.do"
  (cd "$TMPD" && $STATA -b do w.do)
  if grep -q "^r([0-9]*);" "$V2/2. log/${1%.do}.log"; then echo "STATA ERROR in $1"; exit 1; fi
}
step d10;  eval $PY '"1. dofiles/d10_paparan_alternatif_v3.py"' > /dev/null
step d11;  stata_do d11_did_paparan_v3.do
step d11b; stata_do d11b_na_arah_v3.do
step d12;  eval $PY '"1. dofiles/d12_ringkas_paparan_v3.py"' > /dev/null
step d13;  eval $PY '"1. dofiles/d13_kisi_spesifikasi_v3.py"' > /dev/null
step d14;  eval $PY '"1. dofiles/d14_varian_pembanding_v3.py"' > /dev/null
step d15;  eval $PY '"1. dofiles/d15_tabel_penjelasan_v3.py"' > /dev/null
step d16;  eval $PY '"1. dofiles/d16_tabel_naskah_paparan_v3.py"' > /dev/null
step d17i; eval $PY '"1. dofiles/d17_input_pretrends_v3.py"' > /dev/null
step d17;  Rscript "1. dofiles/d17_pretrends_v3.R" > /dev/null
step d18;  eval $PY '"1. dofiles/d18_diagnostik_jel_v3.py"' > /dev/null
step d19;  stata_do d19_drdid_v3.do
step d20;  eval $PY '"1. dofiles/d20_drdid_ringkas_v3.py"' > /dev/null
step m01;  eval $PY '"1. dofiles/m01_panel_bulanan.py"' > /dev/null
step m02;  eval $PY '"1. dofiles/m02_estimasi_bulanan.py"' > /dev/null
# D8 / D8b (14 Nov): every DiD estimator, all Indonesia and KRB medium/high; 2 x 23 Stata runs (~2 h, 2 in parallel)
step d21b; eval $PY '"1. dofiles/d21b_krb_satuan_v3.py"' > /dev/null
step d21;  SMP=all NPAR=2 zsh "1. dofiles/d21_jalan.sh"
step d21k; SMP=krb NPAR=2 zsh "1. dofiles/d21_jalan.sh"
step d22;  eval $PY '"1. dofiles/d22_ringkas_estimator_v3.py"' > /dev/null
step d22k; export D8_SMP=krb; eval $PY '"1. dofiles/d22_ringkas_estimator_v3.py"' > /dev/null; unset D8_SMP
# D8c (14 Nov): treatment = shaking >= VI, KRB medium/high; 2 x 41 Stata runs (~3.5 h with 3 in parallel)
step d10vi;  export D10_THR=6; eval $PY '"1. dofiles/d10_paparan_alternatif_v3.py"' > /dev/null; unset D10_THR
step d21kvi; SMP=krb THR=6 NPAR=3 zsh "1. dofiles/d21_jalan.sh"
step d22kvi; export D8_SMP=krb D8_THR=6; eval $PY '"1. dofiles/d22_ringkas_estimator_v3.py"' > /dev/null; unset D8_SMP D8_THR
# A1 / D9 (14 Nov evening): main specification KRB 3-4 x >= VI x province comparison; diagnostics
step d24;  eval $PY '"1. dofiles/d24_spesifikasi_utama_v3.py"' > /dev/null
step d25;  NPAR=3 zsh "1. dofiles/d25_jalan.sh"
step d25b; stata_do d25b_honestdid_v3.do
step d26;  Rscript "1. dofiles/d26_pretrends_utama_v3.R" > /dev/null
step d27;  eval $PY '"1. dofiles/d27_ringkas_utama_v3.py"' > /dev/null
step d28;  eval $PY '"1. dofiles/d28_tabel_utama_v3.py"' > /dev/null
step d29;  eval $PY '"1. dofiles/d29_studi_peristiwa_estimator_v3.py"' > /dev/null
# D10-D17 (15 Nov): remedies for named identification threats of A1, timing randomization, manuscript tables
step d31;  eval $PY '"1. dofiles/d31_endogenitas_v3.py"' > /dev/null
step d32;  eval $PY '"1. dofiles/d32_ri_waktu_v3.py"' > /dev/null
step d33;  eval $PY '"1. dofiles/d33_tabel_endogenitas_v3.py"' > /dev/null
# PAP v4 (15 Nov): time recentering (two stages), D18 sensitivity, PODES vs SNPK reporting check
step d34a; eval $PY '"1. dofiles/d34_rekentering_waktu_v4.py"' --tahap diagnostik > /dev/null
step d34b; eval $PY '"1. dofiles/d34_rekentering_waktu_v4.py"' --tahap estimasi > /dev/null
step d34k; eval $PY '"1. dofiles/d34b_rekentering_kepekaan_v4.py"' > /dev/null
step d35;  eval $PY '"1. dofiles/d35_snpk_pelaporan_v4.py"' > /dev/null
step d36a; eval $PY '"1. dofiles/d36_regresi_rata_rata_v4.py" --tahap diagnosis' > /dev/null
step d36b; eval $PY '"1. dofiles/d36_regresi_rata_rata_v4.py" --tahap penanganan' > /dev/null
step d37;  eval $PY '"1. dofiles/d37_att_agregat_v4.py"' > /dev/null
step d37s; ( cd "1. dofiles" && /Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp -b do d37_csdid_att_v4.do && rm -f d37_csdid_att_v4.log )
step d38;  eval $PY '"1. dofiles/d38_estimator_gabungan_v4.py"' > /dev/null
step d39;  eval $PY '"1. dofiles/d39_tangga_penanganan_v4.py"' > /dev/null
step d40;  eval $PY '"1. dofiles/d40_nol_kausal_v4.py"' > /dev/null
step d41;  eval $PY '"1. dofiles/d41_keseimbangan_kolom2_v4.py"' > /dev/null
step d23;  eval $PY '"1. dofiles/d23_tabel_estimator_v3.py"' > /dev/null
cp "5. output/figures/d22_studi_peristiwa_estimator_v3.pdf" "5. output/figures/d22_studi_peristiwa_estimator_v3_krb.pdf" \
   "5. output/figures/d22_studi_peristiwa_estimator_v3_krb_vi.pdf" "quality_reports/penjelasan_estimator_did/"
step naskah; zsh "6. paper/v4_craft/bangun.sh" | tail -8
cp "5. output/figures/d27_studi_peristiwa_utama_v3.pdf" "quality_reports/penjelasan_spesifikasi_utama/"
step penjelasan
cd "quality_reports/penjelasan_paparan_did"
for i in 1 2 3; do pdflatex -interaction=nonstopmode penjelasan_paparan_did.tex > /dev/null; [ $i = 1 ] && bibtex penjelasan_paparan_did > /dev/null; done
grep -c "^!" penjelasan_paparan_did.log || true
cd "$V2/quality_reports/penjelasan_estimator_did"
for i in 1 2 3; do pdflatex -interaction=nonstopmode penjelasan_estimator_did.tex > /dev/null; [ $i = 1 ] && bibtex penjelasan_estimator_did > /dev/null; done
grep -c "^!" penjelasan_estimator_did.log || true
cd "$V2/quality_reports/penjelasan_spesifikasi_utama"
for i in 1 2; do pdflatex -interaction=nonstopmode penjelasan_spesifikasi_utama.tex > /dev/null; done
grep -c "^!" penjelasan_spesifikasi_utama.log || true
step selesai
rm -rf "$TMPD"
