#!/usr/bin/env python3
"""Bandingkan angka dan rujukan tabel di BADAN TEKS sebelum dan sesudah pemadatan.
Memindahkan blok bisa diuji dengan relocate_check; MEMADATKAN tidak, karena kata
memang dibuang. Yang harus invarian adalah angkanya dan rujukan buktinya."""
import re, sys
from collections import Counter
def body(p):
    s = open(p, errors="ignore").read()
    s = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in s.split("\n"))
    i = s.index("\\begin{document}"); j = s.index("\\appendix")
    return s[i:j]
def nums(t):  return Counter(re.findall(r"-?\d+\.\d{3,}", t))
def refs(t):  return Counter(re.findall(r"\\ref\{(tab:[^}]+)\}", t))
a, b = body(sys.argv[1]), body(sys.argv[2])
na, nb = nums(a), nums(b); ra, rb = refs(a), refs(b)
lost_n, lost_r = na - nb, ra - rb
print(f"angka badan teks: {sum(na.values())} -> {sum(nb.values())}")
print(f"rujukan tabel   : {len(ra)} -> {len(rb)}")
if lost_n:
    print(f"\nANGKA HILANG ({sum(lost_n.values())}):")
    for x, n in lost_n.most_common(30): print(f"  {n}x {x}")
if lost_r:
    print(f"\nTABEL TAK DIRUJUK LAGI ({sum(lost_r.values())}):")
    for x, n in lost_r.items(): print(f"  {x}")
if not lost_n and not lost_r: print("\nbersih: tidak ada angka atau rujukan tabel yang hilang.")
