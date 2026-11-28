#!/bin/zsh
# bangun.sh (v2_fable/6. paper/v7_stok_paparan): copy script-generated tables and figures from 5. output, then compile main.pdf.
# Tables, figures and in-text numbers come from 1. dofiles/r05_naskah_v7.py (D133); never edit them here.
set -e
set -o pipefail
HERE="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/6. paper/v7_stok_paparan"
OUT="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/5. output"
TEX=/Library/TeX/texbin
cd "$HERE"
mkdir -p tables figures
cp "$OUT/tables/"tab_v7_*.tex "$OUT/tables/angka_v7.tex" tables/
cp "$OUT/figures/"fig_v7_*.pdf figures/
"$TEX/pdflatex" -interaction=nonstopmode main.tex > build.log 2>&1 || true
"$TEX/bibtex" main >> build.log 2>&1 || true
"$TEX/pdflatex" -interaction=nonstopmode main.tex >> build.log 2>&1 || true
"$TEX/pdflatex" -interaction=nonstopmode main.tex >> build.log 2>&1 || true
grep -c '^! ' main.log || true
grep -o 'Output written on.*' main.log
