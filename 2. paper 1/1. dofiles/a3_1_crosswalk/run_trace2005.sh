#!/bin/zsh
# Rantai penelusuran desa survei PODES 2005 ke 2008-2024 (2026-09-30)
# 10 (tabel nama) cukup sekali; 11 membaca override_nama.csv bila ada; 18 mencari konflik nama sisa.
source ~/gis-env/bin/activate
cd "$(dirname "$0")"
steps=(11_trace2005_graph.py 12_trace2005_extend.py 13_trace2005_extend2.py 14_trace2005_bpshist.py 15_trace2005_hist_all.py 16_trace2005_jorong.py 17_trace2005_uniquename.py)
(( $# )) && steps=("$@")
for s in $steps; do
  echo "=== $s"; python3 $s > /tmp/_t.out 2>&1; rc=$?; grep -v Warn /tmp/_t.out; (( rc )) && { echo "GAGAL $s"; exit 1; }
done
echo "=== cek konflik"; python3 18_konflik_nama.py v7 || echo "GAGAL 18"
echo "=== SELESAI"
