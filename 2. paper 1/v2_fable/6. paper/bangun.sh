#!/bin/zsh
# bangun.sh (v2_fable/6. paper): copy the frozen tables and figures from 5. output and compile main.pdf.
# Usage: zsh "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/6. paper/bangun.sh"
# Requirements: TeX Live 2025 (pdflatex, bibtex, latexmk), chicago.bst, natbib, threeparttable, rotating, booktabs.
# Tables and figures are never edited here; they come from c07_tabel.py and c05_gambar.py via c00_master.sh.
set -e
set -o pipefail
HERE="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/6. paper"
OUT="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/5. output"
TEX=/Library/TeX/texbin
cd "$HERE"
mkdir -p tables figures
cp "$OUT/tables/"tab_*.tex tables/
cp "$OUT/figures/"fig_*.pdf figures/
# latexmk runs pdflatex -> bibtex -> pdflatex x2 until stable
"$TEX/latexmk" -pdf -pdflatex="$TEX/pdflatex -interaction=nonstopmode -halt-on-error %O %S" -bibtex main.tex > build.log 2>&1
echo "--- checks (main.log) ---"
echo "errors:";    grep -c "^! " main.log || true
echo "undefined references/citations:"; grep -c -i "undefined" main.log || true
echo "overfull boxes over 10pt:"; grep "^Overfull \\\\hbox" main.log | awk '{gsub(/[()pt]/,"",$3); if ($3+0 > 10) print}' | wc -l
grep "^Overfull \\\\hbox" main.log | awk '{s=$3; gsub(/[()pt]/,"",s); if (s+0 > 10) print}' || true
echo "pages:"; grep "Output written on main.pdf" main.log
ls -la main.pdf
