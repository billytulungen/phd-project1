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

# [2026-09-13] Kepemilikan kini menuntut konteks MENULIS. Pola lama menandai
# setiap tabel yang namanya muncul bersama path 6. paper/tables di dalam pembangun,
# termasuk yang hanya DIBACA. Begitu build_onset_table mulai membaca
# tab_onset_fullhistory dari folder naskah untuk mengambil satu angka, sync berhenti
# menyalin tabel itu dan versi naskah membeku pada nilai lama, diam-diam.
owned = set()
for b in sorted(BLD.glob("build_*.py")):
    txt = b.read_text(errors="ignore")
    for m in re.finditer(r"6\.\s*paper/tables/([A-Za-z0-9_]+\.tex)", txt):
        head = txt[max(0, m.start() - 120):m.start()]
        tail = txt[m.end():m.end() + 60]
        if re.search(r"(write_text|\.write\(|'w'|\"w\"|shutil\.copy)", head + tail):
            owned.add(m.group(1))
print(f"[sync] {len(owned)} tabel milik coverage/, tidak akan disentuh")

# [2026-09-13] Tabel BARU dulu tidak pernah tersalin. Loop di bawah berjalan atas
# berkas TUJUAN, sehingga tabel yang baru muncul di 5. output/tables tetapi belum
# ada padanannya di 6. paper/tables tidak pernah terlihat. Itu yang terjadi pada
# tab_onset_vs30_nb2005.tex: 86_onset_vs30_site menulisnya, naskah merujuk hasilnya,
# dan berkasnya tidak pernah sampai ke folder paper. Di sini tabel yang benar-benar
# di-\input naskah disalin lebih dulu, supaya yang baru ikut terangkut; tabel lain
# di 5. output sengaja TIDAK disalin, karena banyak yang eksploratif.
import re as _re
_wanted = set()
for _doc in sorted(ROOT.glob("6. paper/*.tex")) if 'ROOT' in dir() else sorted(DST.parent.glob("*.tex")):
    try:
        _wanted |= set(_re.findall(r"\\input\{tables/([A-Za-z0-9_]+)(?:\.tex)?\}",
                                   _doc.read_text(errors="ignore")))
    except OSError:
        pass
_new = 0
for _nm in sorted(_wanted):
    _s, _d = SRC / f"{_nm}.tex", DST / f"{_nm}.tex"
    if _s.exists() and not _d.exists():
        shutil.copy2(_s, _d)
        print(f"  BARU DISALIN: {_d.name}")
        _new += 1
if _new:
    print(f"[sync] {_new} tabel baru diangkut dari 5. output/tables")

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
# esttab menulis catatan tabel sebagai deretan baris \multicolumn{N}{l}{...} yang
# TIDAK membungkus, sehingga catatan panjang menembus margin. Selama ini itu
# ditambal tangan di salinan 6. paper/ dengan \resizebox atau minipage, dan
# tambalan itu hilang setiap kali skrip ini berjalan. Sekarang perbaikannya
# dilakukan di sini: baris-baris catatan yang berurutan digabung jadi SATU sel
# p{} berlebar tetap, yang membungkus sendiri. Isinya tidak berubah, hanya
# pembungkusnya, jadi transformasi ini aman untuk semua tabel esttab.
NOTE_ROWS = re.compile(r"(?:\\multicolumn\{(\d+)\}\{l\}\{\\footnotesize [^\n]*?\}\\\\\n){2,}")
ONE_NOTE  = re.compile(r"\\multicolumn\{\d+\}\{l\}\{\\footnotesize ([^\n]*?)\}\\\\")

def wrap_notes(txt):
    """Gabungkan baris catatan esttab yang berurutan jadi satu sel yang membungkus."""
    m = NOTE_ROWS.search(txt)
    if not m:
        return txt, 0
    ncol = m.group(1)
    notes = ONE_NOTE.findall(m.group(0))
    merged = ("\\multicolumn{" + ncol + "}{p{0.95\\textwidth}}{\\footnotesize "
              + " ".join(notes) + "}\\\\\n")
    return txt[:m.start()] + merged + txt[m.end():], len(notes)

# Tabel yang selain itu masih perlu pengecilan font/padding.
WIDE = ["tab_main_provwave_prog_nb2005.tex", "tab_balance_nb2005.tex",
        "tab_main_provwave_nb2005.tex", "tab_decay_eventfe_nb2005.tex"]
GUARD = r"\setlength{\tabcolsep}{3pt}\footnotesize" + "\n"

wrapped = guarded = 0
for f in sorted(DST.glob("*.tex")):
    if f.name in owned:
        continue
    txt = f.read_text()
    new_txt, n = wrap_notes(txt)
    if n:
        wrapped += 1
        print(f"  [lebar] {n} baris catatan dibungkus: {f.name}")
    if f.name in WIDE and "tabcolsep" not in new_txt:
        i = new_txt.find(r"\begin{tabular}")
        if i >= 0:
            new_txt = new_txt[:i] + GUARD + new_txt[i:]
            guarded += 1
            print(f"  [lebar] penjaga font dipasang: {f.name}")
    if new_txt != txt:
        f.write_text(new_txt)

print(f"[sync] catatan dibungkus pada {wrapped} tabel, penjaga font pada {guarded}")
