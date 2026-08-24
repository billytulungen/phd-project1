#!/usr/bin/env python3
"""
trace_prose_numbers.py  —  Penelusur klaim numerik prosa Paper 1.

Setiap angka bergaya statistik di 6. paper/main.tex dicocokkan ke dua korpus:
  (a) 45 tabel ter-\input di 6. paper/tables/  -> dibangkitkan skrip, otoritatif
  (b) master log 18 Jul vs master log 8 Agu    -> uji basi presisi tinggi

Angka yang ADA di master Juli tapi TIDAK di master Agustus dan TIDAK di tabel
hampir pasti basi. Angka yang ada di tabel aman by construction. Sisanya perlu
ditelusuri manual ke log yang seharusnya memproduksinya.

PERINGATAN: pencocokan ke seluruh korpus log TIDAK dipakai sebagai bukti.
Dengan 47 MB angka, tingkat kecocokan acak pada 3 desimal adalah 99.8%.
Lihat catatan di bawah fungsi null_rate().

Jalankan ulang setiap kali pipeline berubah.
"""
import re, glob, os, sys, random

ROOT = "/Users/billytulungen/PhD Project/2. paper 1"
TEX  = f"{ROOT}/6. paper/main.tex"
JUL  = f"{ROOT}/2. log/00_master_paper1_nb2005.log"
AUG  = f"{ROOT}/2. log/00_master_paper1_nb2005__8_Aug_2026_21-13-59.log"

NUM = re.compile(r'-?\d[\d,]*\.?\d*')
def vals(path):
    S = set()
    try: fh = open(path, errors='ignore')
    except OSError: return S
    for line in fh:
        for m in NUM.findall(line):
            m = m.replace(',', '')
            try: v = abs(float(m))
            except ValueError: continue
            for d in (0, 1, 2, 3, 4):
                S.add(f"{v:.{d}f}")
    return S

tables = set()
for f in glob.glob(f"{ROOT}/6. paper/tables/*.tex"):
    tables |= vals(f)
jul, aug = vals(JUL), vals(AUG)

# ---- enam kelas klaim + kelas desimal asli ----
CLASSES = {
 "desimal 0.dddd"      : r'\$?([+-]?0\.\d{3,4})\$?',
 "desimal lain"        : r'\$?([+-]?(?!0\.\d{3,4})\d+\.\d{1,2})\b',
 "nilai p"             : r'p\s*[=<>]\s*\$?(0?\.\d+)',
 "persen"              : r'\b(\d+(?:\.\d+)?)\s*percent\b',
 "poin persentase"     : r'\b(\d+(?:\.\d+)?)\s*percentage points\b',
 "bilangan ribuan"     : r'\b(\d{1,3}(?:,\d{3})+)\b',
 "statistik uji"       : r'(?:t|F)\s*=\s*\$?(-?\d+\.\d+)',
}

lines = open(TEX, errors='ignore').read().split('\n')
report, stale = {}, []
for label, pat in CLASSES.items():
    rx = re.compile(pat)
    in_tab = miss = 0
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if s.startswith('%') or s.startswith(r'\input'): continue
        for t in set(rx.findall(ln)):
            raw = t.replace(',', '')
            try: v = abs(float(raw))
            except ValueError: continue
            d = len(raw.split('.')[1]) if '.' in raw else 0
            key = f"{v:.{d}f}"
            if key in tables:
                in_tab += 1
            else:
                miss += 1
                if key in jul and key not in aug:
                    stale.append((i, label, t, s[:90]))
    report[label] = (in_tab, miss)

W = max(len(k) for k in report)
print(f"{'kelas':{W}}  {'di tabel':>9} {'perlu log':>10} {'total':>7}")
print("-" * (W + 30))
ti = tm = 0
for k, (a, b) in report.items():
    ti += a; tm += b
    print(f"{k:{W}}  {a:9d} {b:10d} {a+b:7d}")
print("-" * (W + 30))
print(f"{'TOTAL':{W}}  {ti:9d} {tm:10d} {ti+tm:7d}")
print(f"\ncakupan tabel: {100*ti/(ti+tm):.1f}%  |  perlu telusur manual: {tm}")

print(f"\n=== BASI KEMUNGKINAN BESAR (di master Juli, tidak di master Agustus, tidak di tabel): {len(stale)} ===")
for i, lab, t, s in sorted(stale):
    print(f"L{i:<5} [{lab}] {t:>10} | {s}")

def null_rate(corpus, d, lo, hi, n=3000, seed=11):
    random.seed(seed)
    return sum(1 for _ in range(n) if f"{random.uniform(lo,hi):.{d}f}" in corpus) / n
print(f"\n[kalibrasi] tabrakan acak pada korpus tabel, 3 desimal 0-0.1: {null_rate(tables,3,0,0.1)*100:.0f}%")
print( "[kalibrasi] pencocokan ke seluruh 425 log TIDAK dipakai: tabrakan acaknya ~100%.")
