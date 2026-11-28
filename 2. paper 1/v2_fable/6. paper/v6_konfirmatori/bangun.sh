#!/bin/zsh
# bangun.sh (v2_fable/6. paper/v6_konfirmatori): copy script-generated tables and figures from 5. output, then compile main.pdf.
# Usage: zsh "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/6. paper/v6_konfirmatori/bangun.sh"
# Tables, figures and in-text numbers are never edited here; they come from
#   1. dofiles/p48_tabel_v6.py  (tab_v6_*.tex, angka_v6.tex, fig_v6_*.pdf: registered test, PAP v5)
#   1. dofiles/p44_deskripsi_indeks.py and p45_tabel_naskah.py (tab_v5_*.tex, angka_v5.tex, fig_v5_*.pdf: index, validation, village census)
#   and tab_A3 from d07_tabel_v3.py.
set -e
set -o pipefail
HERE="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/6. paper/v6_konfirmatori"
OUT="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/5. output"
TEX=/Library/TeX/texbin
cd "$HERE"
mkdir -p tables figures
cp "$OUT/tables/"tab_v5_*.tex "$OUT/tables/angka_v5.tex" "$OUT/tables/"tab_v6_*.tex "$OUT/tables/angka_v6.tex" "$OUT/tables/tab_A3_atrisi_crosswalk_v3.tex" tables/
cp "$OUT/figures/"fig_v5_*.pdf "$OUT/figures/"fig_v6_*.pdf figures/
"$TEX/pdflatex" -interaction=nonstopmode main.tex > build.log 2>&1 || true
"$TEX/bibtex" main >> build.log 2>&1 || true
for i in 1 2 3; do "$TEX/pdflatex" -interaction=nonstopmode main.tex >> build.log 2>&1 || true; done
echo "errors: $(grep -c '^! ' main.log || true); undefined: $(grep -c -i 'undefined' main.log || true); overfull hbox: $(grep -c 'Overfull \\hbox' main.log || true)"
grep -o 'Output written on.*' main.log
