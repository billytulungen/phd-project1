#!/bin/zsh
# bangun.sh: slide Paper 1 v8 (D209). Angka dan gambar disalin dari keluaran r06/q49/q53; tidak ada angka diketik di sini.
set -e
HERE="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/7. slides/v8"
OUT="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/5. output"
TEX=/Library/TeX/texbin
cd "$HERE"
mkdir -p gambar
cp "$OUT/tables/angka_v8.tex" "$OUT/tables/tab_v8_utama.tex" .
cp "$OUT/figures/"fig_v8_peta.pdf "$OUT/figures/"fig_v8_binscatter.pdf "$OUT/figures/"fig_v8_buang_provinsi.pdf gambar/
cp "$OUT/figures/q55/fig_q55_lombok_slide.pdf" gambar/    # D212
cp "$OUT/figures/fig_v8_peluruhan.pdf" "$OUT/figures/slide/"fig_slide_*.pdf gambar/   # D223
/Users/billytulungen/gis-env/bin/python3 -I pecah_tabel.py
"$TEX/pdflatex" -interaction=nonstopmode slides_paper1_v8.tex > build.log 2>&1 || true
"$TEX/pdflatex" -interaction=nonstopmode slides_paper1_v8.tex >> build.log 2>&1 || true
echo "errors:"; grep -c '^! ' slides_paper1_v8.log || true
echo "overfull:"; grep -c 'Overfull' slides_paper1_v8.log || true
grep -o 'Output written on.*' slides_paper1_v8.log
