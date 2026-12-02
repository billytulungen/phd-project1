#!/bin/zsh
# bangun.sh: laporan promotor 2 Des 2026 (D208). Tabel, angka, gambar dan daftar pustaka disalin dari keluaran r06 dan
# naskah v8; tidak ada angka yang diketik di sini.
set -e
HERE="/Users/billytulungen/PhD Project/2. paper 1/v2_fable/quality_reports/laporan_promotor/2026-12-02_hasil_estimasi_v8"
V2="/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
TEX=/Library/TeX/texbin
BIBER="$HOME/.local/share/biber-arm64/biber"
cd "$HERE"
mkdir -p tables figures
cp "$V2/5. output/tables/"tab_v8_*.tex "$V2/5. output/tables/angka_v8.tex" tables/
cp "$V2/5. output/figures/"fig_v8_peta.pdf "$V2/5. output/figures/"fig_v8_binscatter.pdf "$V2/5. output/figures/"fig_v8_buang_provinsi.pdf figures/
cp "$V2/6. paper/v8_twfe_shakemap/references.bib" .
"$TEX/pdflatex" -interaction=nonstopmode laporan.tex > build.log 2>&1 || true
"$BIBER" laporan >> build.log 2>&1 || true
"$TEX/pdflatex" -interaction=nonstopmode laporan.tex >> build.log 2>&1 || true
"$TEX/pdflatex" -interaction=nonstopmode laporan.tex >> build.log 2>&1 || true
echo "errors:"; grep -c '^! ' laporan.log || true
echo "undefined:"; grep -c -i 'undefined' laporan.log || true
grep -o 'Output written on.*' laporan.log
