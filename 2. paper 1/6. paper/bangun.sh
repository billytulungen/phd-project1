#!/bin/bash
# Membangun naskah Paper 1: salin tabel/gambar dari 5. output, ubah PAP_v1.md ke LaTeX (lampiran), kompilasi PDF.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p tables figures
cp "../5. output/tables/"tab_*.tex tables/
cp "../5. output/figures/"fig_*.pdf figures/
pandoc -f markdown+lists_without_preceding_blankline -t latex ../quality_reports/PAP_v1.md -o pap_v1.tex
# headings one level down, combining macron over M, no numbered sections inside the appendix
/Users/billytulungen/gis-env/bin/python -I - <<'PY'
import re
s = open("pap_v1.tex", encoding="utf8").read()
s = s.replace("\\subsubsection{", "\\paragraph{").replace("\\subsection{", "\\subsubsection*{").replace("\\section{", "\\subsection*{")
s = s.replace("M\u0304", "$\\bar{M}$")
s = re.sub(r"\\label\{[^}]*\}", "", s)
open("pap_v1_lampiran.tex", "w", encoding="utf8").write(s)
PY
rm -f pap_v1.tex
pdflatex -interaction=nonstopmode main.tex > /dev/null || true
bibtex main > /dev/null || true
pdflatex -interaction=nonstopmode main.tex > /dev/null || true
pdflatex -interaction=nonstopmode main.tex > build.log 2>&1 || true
grep -E "^! |Undefined|undefined|Overfull" main.log | sort | uniq -c | head -30 || true
ls -la main.pdf
