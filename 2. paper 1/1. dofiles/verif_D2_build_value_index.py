#!/usr/bin/env python3
"""
verif_D2_build_value_index.py
-----------------------------
Bangun index setiap nilai numerik yang MUNCUL DI OUTPUT AKTUAL (log Stata dan
tabel .tex yang diregenerasi), supaya 824 klaim di main.tex bisa dicocokkan
secara mekanis oleh verif_D3_match_claims.py.

Pasangan skrip:
  verif_D_extract_claims.py   -> ruang nilai KLAIM   (dari main.tex)
  verif_D2_build_value_index  -> ruang nilai SUMBER  (dari log + tabel)   <- ini
  verif_D3_match_claims.py    -> mencocokkan keduanya

PATTERNS di bawah SENGAJA disalin identik dari verif_D_extract_claims.py. Kalau
pola di satu sisi berubah tanpa sisi lain, pencocokan menjadi tidak sebanding dan
klaim yang sah akan terlihat tidak punya sumber. Ubah keduanya bersamaan.

DUA KEPUTUSAN DESAIN YANG MENENTUKAN
------------------------------------
1. CUTOFF WAKTU. Hanya log dengan mtime >= --cutoff yang dibaca. Folder "2. log"
   memuat 264 log, banyak di antaranya dari sebelum perbaikan spesifikasi
   2026-07-28 (kontrol ter-lag menghapus gelombang pertama dan menggandakan
   estimate). Tanpa cutoff, sebuah klaim stale akan menemukan "sumber" di log
   lama lalu lolos sebagai matched. Kegagalan itu tidak terlihat, yang membuatnya
   lebih berbahaya daripada tidak mengecek sama sekali.

2. UNWRAP SEBELUM REGEX. Stata memenggal baris output di ~80 kolom, di tengah
   angka. Contoh nyata dari log yang ada:
     "RESULT 2000 TWFE: D_treat main b= -0.0342 SE= 0.0047  |  D_treat#polz b= -0.0"
   Nilai terakhir terpotong. Membaca per baris karena itu MELEWATKAN nilai, sama
   seperti trap line-wrap di LaTeX. Berkas dibaca sebagai satu string, jejak
   pemenggalan dihapus, baru diregex.

Input:  2. log/*.log            (mtime >= cutoff)
        5. output/tables/*.tex   (mtime >= cutoff)
Output: quality_reports/YYYY-MM-DD_value_index.csv
        kolom: value_norm, value_raw, kind, source_file, source_line, is_result_line, context
"""

import argparse
import csv
import re
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG_DIR = PROJECT_ROOT / "2. log"
TAB_DIR = PROJECT_ROOT / "5. output" / "tables"
OUT_DIR = PROJECT_ROOT / "quality_reports"

# ---------------------------------------------------------------------------
# IDENTIK dengan verif_D_extract_claims.py -- jangan ubah satu sisi saja.
# ---------------------------------------------------------------------------
PATTERNS = [
    ("coefficient", re.compile(r"(?<![\w.])[-−]?\$?[-−]?0\.0\d{2,4}\$?(?![\d])")),
    ("percent",     re.compile(r"\d+(?:\.\d+)?\s*(?:percent|percentage points?|pp\b|\\%|%)")),
    ("p_value",     re.compile(r"[pP]\s*[=<>]\s*\$?\s*0?\.\d+")),
    ("sample_size", re.compile(r"(?<![\d.])\d{1,3}(?:(?:,|\{,\})\d{3})+(?![\d])")),
    ("se_paren",    re.compile(r"\(\s*0\.\d{3,4}\s*\)")),
]

# Log Stata memakai format lain untuk N dan p daripada prosa LaTeX. Pola tambahan
# ini HANYA dipakai di sisi sumber: ia memperluas apa yang bisa MEMVALIDASI sebuah
# klaim, tanpa mengubah apa yang dianggap sebagai klaim.
SOURCE_EXTRA = [
    # N tanpa pemisah ribuan, mis. "N=245657", "Number of obs = 299,201"
    ("sample_size_raw", re.compile(r"(?:N\s*=\s*|Number of obs\s*=\s*)(\d{4,7})(?![\d])")),
    # p= tanpa nol di depan dan tanpa spasi, mis. "p=.0000", "p=0.0250"
    ("p_value_raw",     re.compile(r"\bp\s*=\s*(0?\.\d+)")),
    # koefisien 5+ desimal, mis. -0.011500 (log lebih presisi daripada paper)
    ("coefficient_raw", re.compile(r"(?<![\w.])(-?0\.0\d{4,8})(?![\d])")),
]


def unwrap(text: str) -> str:
    """Buang jejak pemenggalan baris Stata.

    Stata menandai lanjutan baris dengan "> " di awal baris berikutnya. Selain itu
    angka bisa terbelah tanpa penanda apa pun ketika mencapai batas kolom. Kedua
    kasus ditangani: gabungkan baris lanjutan bertanda, lalu satukan seluruh
    berkas menjadi satu ruang spasi supaya regex tidak terhalang newline.
    """
    # Stata: "> " di kolom 1 adalah lanjutan baris sebelumnya.
    text = re.sub(r"\n>\s?", "", text)
    # LaTeX/esttab: "%" di akhir baris juga menyambung.
    text = re.sub(r"%\n", "", text)
    return text


def normalise(raw: str, kind: str) -> str:
    """Bentuk kanonik sebuah nilai, supaya '$-0.0115$' == '-.0115' == '-0.01150'."""
    s = raw.strip()
    s = s.replace("$", "").replace("−", "-").replace("\\%", "%")
    s = re.sub(r"\s+", "", s)

    if kind.startswith("sample_size"):
        return re.sub(r"[^\d]", "", s)

    if kind.startswith("p_value"):
        m = re.search(r"([\d.]+)", s)
        if not m:
            return s
        return _num(m.group(1))

    if kind == "percent":
        m = re.search(r"([\d.]+)", s)
        return _num(m.group(1)) if m else s

    if kind == "se_paren":
        m = re.search(r"([\d.]+)", s)
        return _num(m.group(1)) if m else s

    # coefficient
    return _num(s)


def _num(s: str) -> str:
    """Buang nol tak berarti supaya -0.011500 dan -0.0115 punya bentuk sama."""
    try:
        v = float(s)
    except ValueError:
        return s
    # 10 desimal cukup; rstrip membuang nol tak berarti tanpa mengubah nilai.
    out = f"{v:.10f}".rstrip("0").rstrip(".")
    return out if out not in ("", "-") else "0"


def line_of(text: str, pos: int) -> int:
    """Nomor baris (1-indexed) dari sebuah offset karakter."""
    return text.count("\n", 0, pos) + 1


def harvest(path: Path, cutoff: datetime, rows: list) -> bool:
    """Ekstrak semua nilai dari satu berkas. Kembalikan True kalau dibaca."""
    if path.stat().st_mtime < cutoff.timestamp():
        return False

    raw = path.read_text(encoding="utf-8", errors="replace")
    flat = unwrap(raw)

    for kind, pat in PATTERNS + SOURCE_EXTRA:
        for hit in pat.finditer(flat):
            # Grup 1 kalau ada (pola SOURCE_EXTRA), kalau tidak seluruh match.
            value_raw = hit.group(1) if hit.groups() else hit.group(0)
            start = hit.start()
            ctx = flat[max(0, start - 90):start + 90].replace("\n", " ")
            ctx = re.sub(r"\s+", " ", ctx).strip()
            rows.append({
                "value_norm": normalise(value_raw, kind),
                "value_raw": value_raw.strip(),
                # kind sumber dinormalkan ke nama klaim supaya sebanding
                "kind": kind.replace("_raw", ""),
                "source_file": path.name,
                "source_line": line_of(raw, min(start, len(raw) - 1)),
                "is_result_line": int("RESULT" in ctx),
                "context": ctx[:200],
            })
    return True


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--cutoff", required=True,
        help='Batas mtime, format "YYYY-MM-DD HH:MM:SS". Hanya berkas yang '
             'sama/lebih baru dibaca. Ini yang mencegah log pra-perbaikan '
             'memvalidasi klaim stale.',
    )
    ap.add_argument("--out", default=None, help="Path CSV keluaran (opsional).")
    args = ap.parse_args()

    cutoff = datetime.strptime(args.cutoff, "%Y-%m-%d %H:%M:%S")
    dest = Path(args.out) if args.out else (
        OUT_DIR / f"{datetime.now():%Y-%m-%d}_value_index.csv"
    )

    rows: list = []
    read_logs, skip_logs = [], 0
    for p in sorted(LOG_DIR.glob("*.log")):
        if harvest(p, cutoff, rows):
            read_logs.append(p.name)
        else:
            skip_logs += 1

    read_tabs, skip_tabs = [], 0
    for p in sorted(TAB_DIR.glob("*.tex")):
        if harvest(p, cutoff, rows):
            read_tabs.append(p.name)
        else:
            skip_tabs += 1

    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=[
            "value_norm", "value_raw", "kind", "source_file",
            "source_line", "is_result_line", "context",
        ])
        w.writeheader()
        w.writerows(rows)

    print(f"cutoff          : {cutoff:%Y-%m-%d %H:%M:%S}")
    print(f"log dibaca      : {len(read_logs):>4}  (dilewati krn lebih tua: {skip_logs})")
    print(f"tabel dibaca    : {len(read_tabs):>4}  (dilewati krn lebih tua: {skip_tabs})")
    print(f"nilai terindeks : {len(rows):,}")
    print(f"  unik (norm)   : {len({r['value_norm'] for r in rows}):,}")
    print(f"  dari baris RESULT: {sum(r['is_result_line'] for r in rows):,}")
    by_kind: dict = {}
    for r in rows:
        by_kind[r["kind"]] = by_kind.get(r["kind"], 0) + 1
    for k, n in sorted(by_kind.items(), key=lambda kv: -kv[1]):
        print(f"  {k:14s}: {n:,}")
    print(f"tersimpan       : {dest}")

    if not read_logs:
        raise SystemExit(
            "\nBERHENTI: nol log lolos cutoff. Index kosong tidak bisa memvalidasi "
            "apa pun, dan setiap klaim akan tampak tidak punya sumber. Periksa "
            "apakah master run sudah selesai dan cutoff-nya benar."
        )


if __name__ == "__main__":
    main()
