#!/usr/bin/env python3
"""Gate angka prosa.

Setiap angka mirip-koefisien di BADAN PROSA harus bisa ditelusuri ke tabel yang
dikirim ke paper, ke log yang menghasilkannya, atau ke makro numbers_auto. Angka
yang tidak ditemukan di mana pun disebut YATIM.

Latar: panel dibangun ulang 2026-09-11 dan tabel ikut disegarkan, tetapi prosa
tidak. Puluhan angka di teks lalu menjadi basi tanpa ada yang gagal. Gate ini
menangkap kelas kesalahan itu: bukan salah tulis, melainkan angka benar yang
sudah kedaluwarsa.

Angka dianggap cocok kalau string desimalnya muncul di korpus. Pencocokan
sengaja longgar (substring desimal), sehingga gate ini memberi BATAS BAWAH
jumlah masalah: yatim yang dilaporkan hampir pasti nyata, tetapi angka basi yang
kebetulan muncul di log lain akan lolos.

Pakai:  python3 check_prose_numbers.py [--all] [file.tex ...]
Keluar 1 kalau ada yatim di badan teks (sebelum \\appendix).
"""
import re, sys, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAPER = ROOT / "6. paper"
DEFAULT = ["paper1_journal.tex", "paper1_supplement.tex"]

# angka mirip koefisien: 3+ desimal, atau 2 desimal yang ditandai p=/t=
COEF = re.compile(r"-?\d+\.\d{3,}")
TAGGED = re.compile(r"(?:p\s*[=<>]+\s*|t\s*=\s*\$?\s*)(-?\d+\.\d{2,})")

def strip_tex(s):
    """Buang komentar LaTeX dan isi lingkungan tabel/figur."""
    s = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in s.split("\n"))
    # \input{tables/...} adalah angka tabel, bukan klaim prosa
    s = re.sub(r"\\input\{[^}]*\}", " ", s)
    return s

def build_corpus():
    """Semua angka yang PERNAH dihasilkan alat: tabel terkirim, log, makro."""
    buf = []
    for d in [PAPER / "tables", ROOT / "5. output" / "tables", ROOT / "2. log",
              ROOT / "3. temp", ROOT / "5. output"]:
        if not d.exists():
            continue
        for f in d.rglob("*"):
            if f.suffix.lower() in (".tex", ".log", ".csv", ".txt") and f.is_file():
                try:
                    buf.append(f.read_text(errors="ignore"))
                except OSError:
                    pass
    return "\n".join(buf)

def numbers_with_lines(path):
    """(angka, nomor baris, konteks, di_badan_teks)."""
    raw = path.read_text(errors="ignore")
    body_end = raw.find("\\appendix")
    out = []
    for i, line in enumerate(strip_tex(raw).split("\n"), 1):
        if not line.strip():
            continue
        found = set(COEF.findall(line)) | set(TAGGED.findall(line))
        if not found:
            continue
        off = sum(len(l) + 1 for l in raw.split("\n")[: i - 1])
        in_body = body_end < 0 or off < body_end
        for n in found:
            out.append((n, i, line.strip()[:110], in_body))
    return out

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    targets = args or DEFAULT
    corpus = build_corpus()
    # normalkan: buang pemisah ribuan supaya 147,905 cocok dengan 147905
    corpus_flat = corpus.replace(",", "")

    fail = 0
    for name in targets:
        p = PAPER / name if not pathlib.Path(name).exists() else pathlib.Path(name)
        if not p.exists():
            print(f"LEWAT (tidak ada): {name}")
            continue
        orphans = collections.defaultdict(list)
        total = 0
        for num, ln, ctx, in_body in numbers_with_lines(p):
            total += 1
            bare = num.lstrip("-")
            if bare in corpus or bare in corpus_flat:
                continue
            orphans[num].append((ln, ctx, in_body))

        n_body = sum(1 for v in orphans.values() for _, _, b in v if b)
        print(f"\n{'=' * 78}\n{p.name}: {total} angka diperiksa, "
              f"{sum(len(v) for v in orphans.values())} yatim "
              f"({n_body} di badan teks)\n{'=' * 78}")
        for num in sorted(orphans, key=lambda x: -len(orphans[x])):
            for ln, ctx, in_body in orphans[num]:
                tag = "BADAN" if in_body else "lamp."
                print(f"  [{tag}] {p.name}:{ln}  {num}\n          {ctx}")
        if n_body:
            fail = 1
    return fail

if __name__ == "__main__":
    sys.exit(main())
