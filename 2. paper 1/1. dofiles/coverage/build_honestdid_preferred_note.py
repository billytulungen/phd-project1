#!/usr/bin/env python3
"""Penjaga angka figur HonestDiD spesifikasi preferensi.

Figur fig_honestdid_preferred_nb2005.pdf dibangun skrip R yang dijalankan MANUAL
(master ini tidak punya langkah R). Empat angka dari grid-nya dikutip di prosa
lampiran, dan angka prosa berdesimal tiga ke bawah ADA DI LUAR cakupan
check_prose_numbers.py. Penjaga ini membandingkan keempatnya ke CSV produser
supaya pergeseran spesifikasi tidak membuat prosa diam-diam basi.

Masukan : 3. temp/honestdid_preferred_grid.csv (40_honestdid_figure_nb2005.R)
Keluar 1 kalau prosa tidak cocok.
"""
import csv, pathlib, re, sys
R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
SRC = R / "3. temp" / "honestdid_preferred_grid.csv"
TEX = R / "6. paper" / "paper1_journal.tex"
if not SRC.exists():
    sys.exit(f"masukan hilang: {SRC}\njalankan: Rscript '1. dofiles/40_honestdid_figure_nb2005.R'")

# [2026-09-23] Filter `target` DITAMBAHKAN. Sejak grid memuat dua target, versi
# tanpa filter ini membaca baris "Aggregated ATT" (yang datang belakangan dan
# menimpa dict) lalu melaporkan ketidakcocokan palsu. Angka yang dikutip prosa
# adalah target periode-pasca-pertama, jadi itu yang harus dicocokkan.
TARGET = "First post-exposure effect"
rows = [r for r in csv.DictReader(SRC.open())
        if r["panel"] == "Mass-brawl gate" and r["cls"] == "Smoothness"
        and r["kind"] == "robust" and r["target"] == TARGET]
if not rows:
    sys.exit(f"tidak ada baris untuk target '{TARGET}' -- struktur CSV berubah?")
grid = {round(float(r["m"]), 4): (float(r["lb"]), float(r["ub"])) for r in rows}
want = []
for m in (0.0, 0.005):
    lb, ub = grid[m]
    want.append((m, f"{lb:.3f}", f"{ub:.3f}"))

tex = TEX.read_text(encoding="utf-8")
bad = []
for m, lb, ub in want:
    # prosa menulis interval sebagai $[-0.036,\,-0.007]$ (tanda minus, koma tipis)
    pat = re.escape(lb.replace("-", "")) + r".{0,12}?" + re.escape(ub.replace("-", ""))
    if not re.search(pat, tex):
        bad.append((m, lb, ub))

print(f"grid dibaca: {len(grid)} nilai M (target: {TARGET}); dicek di prosa: {len(want)}")
for m, lb, ub in want:
    print(f"  M={m:<6} [{lb}, {ub}]  {'OK' if (m,lb,ub) not in bad else 'TIDAK DITEMUKAN DI PROSA'}")
sys.exit(1 if bad else 0)
