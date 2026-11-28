#!/bin/zsh
# Build main.docx and appendix.docx from main.tex / appendix.tex (run bangun.sh first so the .aux files are current).
set -e
cd "$(dirname "$0")/.."
PY=/Users/billytulungen/gis-env/bin/python3
for pair in "main appendix" "appendix main"; do
  set -- ${=pair}
  W=$(mktemp -d)
  $PY -I word_build/prep_docx.py "$PWD" "$W" "$1" "$2"
  if grep -q "tikzpicture" "$1.tex"; then
    { printf '%s\n' '\documentclass[border=4pt]{standalone}' '\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage{amsmath,amssymb}\usepackage{tikz}\usepackage{xcolor}' '\begin{document}'
      awk '/\\begin\{tikzpicture\}/{f=1} f{print} /\\end\{tikzpicture\}/{exit}' "$1.tex"; printf '%s\n' '\end{document}'; } > "$W/tikz.tex"
    (cd "$W" && pdflatex -interaction=nonstopmode tikz.tex >/dev/null && pdftoppm -r 250 -png -singlefile tikz.pdf fig_tikz_timeline)
  fi
  for f in $(cat "$W/figs.txt"); do pdftoppm -r 200 -png -singlefile "figures/$f" "$W/${f%.pdf}"; done
  cp references.bib word_build/ref_small.docx "$W/"
  (cd "$W" && pandoc "$1_pandoc.tex" -f latex -t docx --citeproc --bibliography=references.bib --resource-path=. \
    --reference-doc=ref_small.docx -M link-citations=true -M reference-section-title=References -o "$1.docx")
  cp "$W/$1.docx" "$1.docx" && echo "$1.docx ditulis"
done
