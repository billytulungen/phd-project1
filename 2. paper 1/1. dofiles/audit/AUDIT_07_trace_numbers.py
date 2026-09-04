#!/usr/bin/env python3
"""
AUDIT_07_trace_numbers.py
Menarik setiap angka desimal dari prosa paper (di luar tabel dan persamaan),
lalu mencarinya di seluruh log Stata dan berkas tabel. Angka yang tidak
ditemukan di mana pun ditandai untuk diperiksa tangan: bisa jadi angka turunan
yang sah (mis. persentase yang dihitung dari dua koefisien), bisa juga angka
yang tidak punya sumber.
"""
import re, os, sys, glob
from pathlib import Path
from collections import defaultdict

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
PAPER = ROOT / "6. paper/paper1_journal.tex"
LOG = open(ROOT / "2. log/AUDIT_07_trace_numbers.log", "w")
def say(m=""):
    print(m); LOG.write(m + "\n")

tex = PAPER.read_text()

# buang lingkungan tabel/gambar dan blok persamaan: fokus ke prosa
body = tex
for env in ("table", "sidewaystable", "figure", "equation", "align", "tabular"):
    body = re.sub(r"\\begin\{" + env + r"\*?\}.*?\\end\{" + env + r"\*?\}", " ", body, flags=re.S)
body = re.sub(r"%.*", " ", body)          # komentar
body = re.sub(r"\\input\{[^}]*\}", " ", body)
body = re.sub(r"\\cite[a-z]*\{[^}]*\}", " ", body)
body = re.sub(r"\\label\{[^}]*\}|\\ref\{[^}]*\}|\\eqref\{[^}]*\}", " ", body)

# angka desimal dgn >=3 angka penting: itu yang bisa ditelusuri
nums = set()
for m in re.finditer(r"(?<![\d.])(\d*\.\d{2,5})(?![\d])", body):
    v = m.group(1)
    if float(v) != 0:
        nums.add(v)
say(f"  angka desimal unik di prosa: {len(nums)}")

# kumpulkan korpus sumber: log + tabel
corpus = []
for p in sorted((ROOT / "2. log").glob("*.log")):
    try: corpus.append((p.name, p.read_text(errors="ignore")))
    except Exception: pass
for p in sorted((ROOT / "6. paper/tables").glob("*.tex")):
    try: corpus.append(("tab:" + p.name, p.read_text(errors="ignore")))
    except Exception: pass
for p in sorted((ROOT / "5. output/tables").glob("*.csv")):
    try: corpus.append(("csv:" + p.name, p.read_text(errors="ignore")))
    except Exception: pass
say(f"  berkas sumber diperiksa    : {len(corpus)}")

def variants(v):
    """0.0148 juga muncul sebagai .0148, 0.01483, 1.48 (persen), 0.015"""
    out = {v}
    if v.startswith("0."): out.add(v[1:])
    out.add(v.rstrip("0")) if "." in v else None
    return {x for x in out if x}

found, missing = {}, []
for v in sorted(nums, key=float):
    hits = []
    pats = variants(v)
    for name, txt in corpus:
        if any(p in txt for p in pats):
            hits.append(name)
            if len(hits) >= 3: break
    if hits: found[v] = hits
    else: missing.append(v)

say(f"\n  ditemukan di sumber        : {len(found)}")
say(f"  TIDAK ditemukan            : {len(missing)}")
if missing:
    say("\n  Angka prosa tanpa padanan di log/tabel mana pun:")
    for v in missing:
        ctx = ""
        m = re.search(r".{85}" + re.escape(v) + r".{85}", body, re.S)
        if m: ctx = " ".join(m.group(0).split())
        say(f"    {v:>10}  ...{ctx}...")
say("\n" + "=" * 78)
LOG.close()
