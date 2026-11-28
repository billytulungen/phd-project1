#!/bin/zsh
# bangun.sh (v2_fable/6. paper/v4_craft): copy frozen tables and figures from 5. output, then compile
#   main.pdf (main text), appendix.pdf (online appendix), their anonymous twins, paper_lengkap.pdf (both
#   joined) and the Word versions main.docx / appendix.docx.
# Usage: zsh "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/6. paper/v4_craft/bangun.sh"
# Tables and figures are never edited here; they come from the scripts in 1. dofiles.
set -e
set -o pipefail
HERE="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/6. paper/v4_craft"
OUT="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/5. output"
TEX=/Library/TeX/texbin
PY=/Users/billytulungen/gis-env/bin/python3
cd "$HERE"
mkdir -p tables figures
cp "$OUT/tables/"tab_*.tex tables/
cp "$OUT/figures/"fig_*.pdf figures/
$PY -I word_build/bangun_anon.py word_build/ref_sumber.tex word_build/ref_anon.tex
build_pair() {  # $1 main name, $2 appendix name (cross-referenced with xr-hyper)
  for i in 1 2; do "$TEX/pdflatex" -interaction=nonstopmode "$1.tex" >/dev/null || true
                   "$TEX/pdflatex" -interaction=nonstopmode "$2.tex" >/dev/null || true; done
  "$TEX/bibtex" "$1" >/dev/null; "$TEX/bibtex" "$2" >/dev/null
  for i in 1 2 3; do "$TEX/pdflatex" -interaction=nonstopmode "$1.tex" >/dev/null
                     "$TEX/pdflatex" -interaction=nonstopmode "$2.tex" >/dev/null; done
}
build_pair main appendix > build.log 2>&1
build_pair main_anon appendix_anon >> build.log 2>&1
pdfunite main.pdf appendix.pdf paper_lengkap.pdf
echo "--- checks ---"
for f in main appendix main_anon appendix_anon; do
  echo "$f: errors $(grep -c '^! ' $f.log || true); undefined $(grep -c -i 'undefined' $f.log || true);" \
       "$(grep -o 'Output written on.*' $f.log)"
done
zsh word_build/bangun_docx.sh
zsh word_build/kemas_latex.sh
