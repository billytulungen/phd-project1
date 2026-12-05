#!/bin/zsh
# bangun.sh (v2_fable/6. paper/v8_twfe_shakemap): copy script-generated tables and in-text numbers from 5. output, then compile.
# Tables and numbers come from 1. dofiles/r06_naskah_v8.py (D162); never edit them here.
set -e
set -o pipefail
HERE="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/6. paper/v8_twfe_shakemap"
OUT="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/5. output"
TEX=/Library/TeX/texbin
cd "$HERE"
# biber: arm64 slice of the TeX Live 2025 universal binary (lipo wrapper fails on this machine, D174)
BIBER="$HOME/.local/share/biber-arm64/biber"
[ -x "$BIBER" ] || BIBER="$TEX/biber"
mkdir -p tables
cp "$OUT/tables/"tab_v8_*.tex "$OUT/tables/angka_v8.tex" tables/
mkdir -p figures
cp "$OUT/figures/"fig_v8_peta*.pdf "$OUT/figures/"fig_v8_binscatter.pdf "$OUT/figures/"fig_v8_buang_provinsi.pdf figures/
cp "$OUT/figures/q55/fig_q55_lombok.pdf" figures/          # D212
cp "$OUT/figures/fig_v8_peluruhan.pdf" figures/            # D215
cp "$OUT/figures/fig_v8_oster.pdf" figures/                # D224
cp "$OUT/figures/"fig_v8_satelit_lag_gs{10,9}.pdf figures/   # D227
"$TEX/pdflatex" -interaction=nonstopmode main.tex > build.log 2>&1 || true
"$BIBER" main >> build.log 2>&1 || true
"$TEX/pdflatex" -interaction=nonstopmode main.tex >> build.log 2>&1 || true
"$TEX/pdflatex" -interaction=nonstopmode main.tex >> build.log 2>&1 || true
echo "errors:"; grep -c '^! ' main.log || true
echo "undefined:"; grep -c -i 'undefined' main.log || true
grep -o 'Output written on.*' main.log
