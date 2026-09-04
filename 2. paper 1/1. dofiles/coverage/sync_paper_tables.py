#!/usr/bin/env python3
"""
sync_paper_tables.py - salin tabel eksportir Stata ke folder yang dibaca paper.

MASALAH YANG DISELESAIKAN. 83 eksportir Stata menulis ke "5. output/tables/",
sedangkan main.tex meng-\\input dari "6. paper/tables/", dan sampai 2026-08-25
tidak ada langkah yang menyalin satu ke yang lain. Akibatnya menjalankan ulang
pipeline TIDAK memperbarui paper. Empat tabel terbukti sudah menyimpang,
termasuk satu perbaikan catatan yang ditulis hari itu dan tidak pernah sampai.

ATURAN KEPEMILIKAN (penting, dan pernah saya langgar sekali).
Tidak semua tabel di 6. paper/tables/ berasal dari eksportir Stata. Lima belas
di antaranya DIBANGUN LANGSUNG oleh coverage/build_*.py, dan untuk tabel itu
"6. paper/" adalah tujuan produksi, bukan salinan. Beberapa di antaranya masih
punya kembaran USANG di 5. output/ dari eksportir yang sudah pensiun, jadi
menyalin buta akan menimpa tabel hari ini dengan versi berbulan lalu. Itu
persis yang terjadi pada tab_descriptive (versi 3 Juli menimpa versi 25 Agustus)
sebelum aturan ini ada.

Karena itu daftar kepemilikan DITURUNKAN dari skrip, bukan diketik: setiap
build_*.py dipindai untuk jalur "6. paper/tables/...", dan tabel yang muncul
di sana tidak pernah disentuh.

Urutan di master: skrip ini B7.19, sebelum run_all_builders.py (B7.20).
"""
import os
import filecmp, re, shutil, sys
from pathlib import Path

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
SRC  = ROOT / "5. output/tables"
DST  = ROOT / "6. paper/tables"
BLD  = ROOT / "1. dofiles/coverage"

if not (SRC.is_dir() and DST.is_dir()):
    sys.exit(f"GAGAL: folder tabel tidak ditemukan ({SRC} / {DST})")

owned = set()
for b in sorted(BLD.glob("build_*.py")):
    owned |= set(re.findall(r"6\.\s*paper/tables/([A-Za-z0-9_]+\.tex)",
                            b.read_text(errors="ignore")))
print(f"[sync] {len(owned)} tabel milik coverage/, tidak akan disentuh")

same = copied = skipped = orphan = 0
for dst in sorted(DST.glob("*.tex")):
    if dst.name in owned:
        skipped += 1
        continue
    src = SRC / dst.name
    if not src.exists():
        orphan += 1
        continue
    if filecmp.cmp(src, dst, shallow=False):
        same += 1
    else:
        shutil.copy2(src, dst)
        print(f"  DISALIN: {dst.name}")
        copied += 1

print(f"[sync] identik {same}, disalin {copied}, "
      f"milik coverage/ {skipped}, tanpa kembaran {orphan}")

# ── penjaga lebar halaman ─────────────────────────────────────────────────────
# Tabel esttab di bawah ini melebihi \textwidth pada kompilasi paper. esttab
# tidak punya opsi lebar, jadi penjaga disisipkan di salinan 6. paper/tables/
# setelah sinkronisasi; 5. output/tables/ tetap keluaran Stata mentah.
# Tambahkan nama file ke daftar ini kalau pdflatex melaporkan Overfull \hbox
# pada tabel esttab yang lain.
WIDE = ["tab_main_provwave_prog_nb2005.tex"]
GUARD = r"\setlength{\tabcolsep}{3pt}\footnotesize" + "\n"

guarded = 0
for name in WIDE:
    f = DST / name
    if not f.exists():
        print(f"  [lebar] LEWAT (tidak ada): {name}")
        continue
    txt = f.read_text()
    if "tabcolsep" in txt:
        continue
    i = txt.find(r"\begin{tabular}")
    if i < 0:
        print(f"  [lebar] LEWAT (tanpa tabular): {name}")
        continue
    f.write_text(txt[:i] + GUARD + txt[i:])
    print(f"  [lebar] penjaga disisipkan: {name}")
    guarded += 1

print(f"[sync] penjaga lebar dipasang pada {guarded} tabel")
