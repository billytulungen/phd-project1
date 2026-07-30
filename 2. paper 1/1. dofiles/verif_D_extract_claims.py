#!/usr/bin/env python3
"""
verif_D_extract_claims.py
-------------------------
Ekstrak setiap klaim numerik dari main.tex beserta konteks kalimatnya, supaya
rekonsiliasi pasca-master bisa mekanis, bukan manual.

Kenapa perlu: LaTeX memenggal baris di tengah kalimat, sehingga grep per baris
melewatkan klaim yang terbelah. Skrip ini membaca seluruh berkas sebagai satu
string, membuang komentar, lalu memotong per kalimat.

Input:  6. paper/main.tex
Output: quality_reports/2026-07-27_claim_inventory.csv
        kolom: id, kind, value, sentence, char_pos, in_appendix
"""

import csv
import re
from pathlib import Path

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
SRC = PROJECT_ROOT / "6. paper" / "main.tex"
# Inventaris 2026-07-27 DIPERTAHANKAN sebagai jejak; keluaran sekarang bertanggal
# sendiri karena pola sample_size diperluas dan jumlah klaimnya berubah.
DEST = PROJECT_ROOT / "quality_reports" / "2026-07-30_claim_inventory.csv"

# Pola klaim yang relevan untuk paper ini.
PATTERNS = [
    # koefisien bertanda, mis. -0.0203, $-0.0090$, 0.0055
    ("coefficient", re.compile(r"(?<![\w.])[-−]?\$?[-−]?0\.0\d{2,4}\$?(?![\d])")),
    # persen / poin persentase
    ("percent",     re.compile(r"\d+(?:\.\d+)?\s*(?:percent|percentage points?|pp\b|\\%|%)")),
    # p-value
    ("p_value",     re.compile(r"[pP]\s*[=<>]\s*\$?\s*0?\.\d+")),
    # N / ukuran sampel dengan pemisah ribuan.
    # Menerima koma biasa DAN bentuk LaTeX "{,}". Versi pertama hanya menerima koma
    # biasa, sehingga 12 angka unik (20 kemunculan) tidak pernah terekstrak sama
    # sekali dan karena itu tidak pernah ikut direkonsiliasi: 222{,}335 (N TWFE yang
    # dikutip di badan utama), 190{,}279, 274{,}288, 212{,}817, 207{,}109, 46{,}102,
    # 38{,}871, 23{,}191, 11{,}237, dan lainnya. Ditemukan 2026-07-30 saat menelusuri
    # pasangan angka untuk koreksi N.
    ("sample_size", re.compile(r"(?<![\d.])\d{1,3}(?:(?:,|\{,\})\d{3})+(?![\d])")),
    # standard error dalam kurung setelah koefisien
    ("se_paren",    re.compile(r"\(\s*0\.\d{3,4}\s*\)")),
]


def strip_comments(text: str) -> str:
    """Buang komentar LaTeX (% tidak ter-escape) tanpa merusak \\%."""
    out = []
    for line in text.split("\n"):
        cut = None
        for i, ch in enumerate(line):
            if ch == "%" and (i == 0 or line[i - 1] != "\\"):
                cut = i
                break
        out.append(line if cut is None else line[:cut])
    return "\n".join(out)


def sentences(text: str):
    """Hasilkan (offset, kalimat). Kasar tapi cukup: pisah di . ! ? diikuti spasi."""
    flat = re.sub(r"\s+", " ", text)
    start = 0
    for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z\\$])", flat):
        yield start, flat[start:m.start()].strip()
        start = m.end()
    if start < len(flat):
        yield start, flat[start:].strip()


def main() -> None:
    assert SRC.exists(), f"tidak ditemukan: {SRC}"
    raw = SRC.read_text(encoding="utf-8", errors="replace")
    body = strip_comments(raw)

    # tandai batas appendix agar klaim badan utama bisa dipisahkan
    m = re.search(r"\\appendix", body)
    app_pos = m.start() if m else len(body)
    # posisi appendix dalam ruang "flat" berbeda; perkirakan lewat rasio panjang
    flat_len = len(re.sub(r"\s+", " ", body))
    app_flat = int(app_pos * flat_len / max(len(body), 1))

    rows = []
    cid = 0
    for pos, sent in sentences(body):
        if len(sent) < 12:
            continue
        for kind, pat in PATTERNS:
            for hit in pat.finditer(sent):
                cid += 1
                rows.append({
                    "id": cid,
                    "kind": kind,
                    "value": hit.group(0).strip(),
                    "sentence": sent[:400],
                    "char_pos": pos,
                    "in_appendix": int(pos >= app_flat),
                })

    DEST.parent.mkdir(parents=True, exist_ok=True)
    with DEST.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "kind", "value", "sentence",
                                           "char_pos", "in_appendix"])
        w.writeheader()
        w.writerows(rows)

    main_body = sum(1 for r in rows if not r["in_appendix"])
    print(f"main.tex        : {len(raw):,} chars")
    print(f"klaim ditemukan : {len(rows):,}  (badan utama {main_body:,}, "
          f"appendix {len(rows) - main_body:,})")
    by_kind: dict[str, int] = {}
    for r in rows:
        by_kind[r["kind"]] = by_kind.get(r["kind"], 0) + 1
    for k, n in sorted(by_kind.items(), key=lambda kv: -kv[1]):
        print(f"  {k:12s}: {n:,}")
    print(f"tersimpan       : {DEST}")


if __name__ == "__main__":
    main()
