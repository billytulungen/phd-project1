#!/bin/zsh
# Package the LaTeX source (main, appendix, anonymous twins, bib, used tables and figures) into latex_kiriman/ and a ZIP.
set -e
cd "$(dirname "$0")/.."
K=latex_kiriman
README=$(cat $K/README.txt 2>/dev/null || true)
rm -rf $K && mkdir -p $K/tables $K/figures
for n in main appendix; do
  grep -o '\\input{tables/[^}]*}' $n.tex | sed 's/\\input{\(.*\)}/\1/' | while read -r f; do cp "${f%.tex}.tex" "$K/${f%.tex}.tex"; done
  grep -o '\\includegraphics\(\[[^]]*\]\)\?{[^}]*}' $n.tex | sed 's/.*{\(.*\)}/\1/' | while read -r f; do cp "figures/$f" "$K/figures/$f"; done
done
cp main.tex appendix.tex main_anon.tex appendix_anon.tex references.bib $K/
[ -n "$README" ] && print -r -- "$README" > $K/README.txt
rm -f latex_kiriman.zip && zip -qr latex_kiriman.zip $K -x '*.DS_Store'
echo "$(ls $K/tables | wc -l | tr -d ' ') tables, $(ls $K/figures | wc -l | tr -d ' ') figures -> latex_kiriman.zip"
