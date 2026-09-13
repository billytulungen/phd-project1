#!/usr/bin/env python3
"""Gerbang PARAGRAF-LAWAN-TABEL.

Kalau sebuah paragraf merujuk Table~\\ref{tab:X}, angka mirip-koefisien di dalam
paragraf itu harus bisa ditemukan di tabel X.

Kenapa gerbang ini perlu di samping check_prose_numbers.py. Gerbang kesegaran itu
hanya bertanya "apakah angka ini masih diproduksi pipeline di suatu tempat", dan
jawabannya sering ya walau angkanya menggambarkan tabel yang salah atau versi lama
dari tabel yang benar. Hampir semua kesalahan yang ditemukan 2026-09-13 berbentuk
begitu: prosa mengutip -0.0198 sementara tabel yang dirujuknya memuat -0.0213, dan
-0.0198 memang masih muncul di tempat lain sehingga lolos.

Batasnya jujur: pencocokan berbasis nilai yang dibulatkan, jadi angka yang hanya
kebetulan sama akan lolos, dan angka yang sah tetapi dihitung dari tabel (selisih,
persentase, rasio) akan ditandai. Karena itu keluarannya PERINGATAN untuk dibaca,
bukan kegagalan otomatis, kecuali dijalankan dengan --strict.

Pakai:  python3 check_prose_vs_table.py [--strict] [--max N]
"""
import re, sys, pathlib
from decimal import Decimal

ROOT  = pathlib.Path(__file__).resolve().parents[2]
PAPER = ROOT / "6. paper"
DOCS  = ["paper1_journal.tex", "paper1_supplement.tex"]

COEF = re.compile(r"-?\d+\.\d{3,}")
NUM  = re.compile(r"(?:\d[\d,]*)?\.\d+")

def norm(x):
    try:
        v = abs(float(str(x).replace(",", "")))
    except ValueError:
        return set()
    return {f"{v:.{d}f}" for d in (2, 3, 4)}

def table_numbers(fn):
    p = PAPER / "tables" / f"{fn}.tex"
    if not p.exists():
        return None
    got = set()
    for m in NUM.findall(p.read_text(errors="ignore")):
        got |= norm(m)
    return got

def label_map(txt):
    """tab:LABEL -> nama berkas yang di-\\input di lingkungan tabel yang sama."""
    out = {}
    for blk in re.findall(r"\\begin\{(?:table|figure)\*?\}(.*?)\\end\{(?:table|figure)\*?\}",
                          txt, re.S):
        labs = re.findall(r"\\label\{(tab:[^}]+)\}", blk)
        fns  = re.findall(r"\\input\{tables/([A-Za-z0-9_]+)(?:\.tex)?\}", blk)
        for l in labs:
            if fns:
                out[l] = fns[0]
    return out

def main():
    strict = "--strict" in sys.argv
    cap = 200
    if "--max" in sys.argv:
        cap = int(sys.argv[sys.argv.index("--max") + 1])

    total_flag = 0
    for name in DOCS:
        doc = PAPER / name
        raw = doc.read_text(errors="ignore")
        txt = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in raw.split("\n"))
        lmap = label_map(txt)

        # buang lingkungan tabel/figur: isinya bukan prosa
        prose = re.sub(r"\\begin\{(table|figure)\*?\}.*?\\end\{\1\*?\}", "\n\n", txt, flags=re.S)

        line_of, acc = [], 1
        for para in prose.split("\n\n"):
            n = para.count("\n") + 1
            line_of.append((acc, para)); acc += n + 1

        flags = []
        for ln, para in line_of:
            refs = re.findall(r"\\ref\{(tab:[^}]+)\}", para)
            refs = [r for r in refs if r in lmap]
            if len(refs) != 1:
                continue                      # nol atau banyak tabel: tak bisa dipastikan
            tn = table_numbers(lmap[refs[0]])
            if tn is None:
                continue
            for num in sorted(set(COEF.findall(para))):
                if not (norm(num) & tn):
                    flags.append((ln, refs[0], lmap[refs[0]], num,
                                  " ".join(para.split())[:90]))
        print(f"\n{'=' * 78}\n{name}: {len(flags)} angka tidak ditemukan di tabel yang "
              f"dirujuk paragrafnya\n{'=' * 78}")
        for ln, lab, fn, num, ctx in flags[:cap]:
            print(f"  :{ln}  {num}  bukan di {fn}  ({lab})\n        {ctx}")
        if len(flags) > cap:
            print(f"  ... {len(flags) - cap} lagi")
        total_flag += len(flags)

    print(f"\ntotal: {total_flag}")
    return 1 if (strict and total_flag) else 0

if __name__ == "__main__":
    sys.exit(main())
