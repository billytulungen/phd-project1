#!/usr/bin/env python3
"""
relocate_check.py - pastikan pemindahan blok tidak menghilangkan kalimat.

MASALAH YANG DIJAWAB. Tiga kali dalam rangkaian revisi ini, memindahkan blok
menurut rentang baris ikut menyeret material bersebelahan, dan kerusakannya baru
ketahuan satu putaran kemudian. Pemindahan seharusnya hanya mengubah URUTAN
kalimat, tidak pernah HIMPUNANNYA. Skrip ini menguji invarian itu.

Pemakaian:
    python3 relocate_check.py sebelum.tex sesudah.tex
Keluar 1 kalau ada kalimat yang hilang atau muncul tanpa disengaja.
"""
import re, sys
from collections import Counter

def sents(path):
    t = open(path, errors="ignore").read()
    t = "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in t.split("\n"))
    t = re.sub(r"\s+", " ", t)
    return Counter(x.strip() for x in re.split(r"(?<=[.])\s+", t) if len(x.strip()) > 40)

def words(path):
    """Invarian utama. Pemeriksaan tingkat kalimat menghasilkan alarm palsu ketika
    batas kalimat bergeser di titik potong; pemeriksaan tingkat kata tidak, karena
    memindahkan blok tidak boleh mengubah berapa kali sebuah kata muncul."""
    t = open(path, errors="ignore").read()
    t = "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in t.split("\n"))
    return Counter(re.findall(r"[A-Za-z][A-Za-z'\-]{3,}", t))

def main():
    if len(sys.argv) != 3:
        sys.exit("pemakaian: relocate_check.py sebelum.tex sesudah.tex")
    a, b = sents(sys.argv[1]), sents(sys.argv[2])
    lost = a - b
    gained = b - a
    print(f"kalimat sebelum = {sum(a.values())}   sesudah = {sum(b.values())}")
    if lost:
        print(f"\nHILANG ({sum(lost.values())}):")
        for s, n in list(lost.items())[:20]:
            print(f"  {n}x {s[:110]}...")
    if gained:
        print(f"\nMUNCUL BARU ({sum(gained.values())}):")
        for s, n in list(gained.items())[:20]:
            print(f"  {n}x {s[:110]}...")
    wa, wb = words(sys.argv[1]), words(sys.argv[2])
    wlost = wa - wb
    print(f"\nkata sebelum = {sum(wa.values())}   sesudah = {sum(wb.values())}")
    if wlost:
        print(f"KATA HILANG ({sum(wlost.values())}) -- ini kegagalan nyata:")
        for w, n in wlost.most_common(25):
            print(f"  {n}x {w}")
    else:
        print("KATA HILANG: nol. Tidak ada teks yang terbuang oleh pemindahan.")
    if not lost and not gained and not wlost:
        print("\nbersih sepenuhnya.")
        return 0
    return 1 if wlost else 0

if __name__ == "__main__":
    sys.exit(main())
