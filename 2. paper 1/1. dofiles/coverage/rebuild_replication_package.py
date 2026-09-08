#!/usr/bin/env python3
"""
rebuild_replication_package.py - bangun ulang replication_package/ dari pohon hidup.

MASALAH. Paket sebelumnya adalah snapshot beku 2026-07-27: 21 tabel tertinggal,
tiga varian judul yang sudah dipensiunkan, dan code/00_master.do yang merupakan
pipeline berbeda (tanpa B0.0/B0.0b, masih menjalankan B0.1 yang sudah dimatikan
di master hidup). Paket yang disinkronkan tangan akan membeku lagi, jadi ini
skrip, bukan prosedur.

YANG DISALIN
  paper/    main.tex, main.pdf, references.bib, numbers_auto.tex, tables/, figures/
  code/     setiap skrip yang benar-benar dipanggil master, plus coverage/ dan
            master itu sendiri
  docs      judul dan angka headline diperbarui dari sumber hidup

YANG TIDAK DISALIN
  Mikrodata BPS rahasia, raster ShakeMap, dan berkas ber-ID desa. Paket hanya
  memuat kode dan keluaran agregat; lihat DATA_AVAILABILITY.md.
"""
import os
import re, shutil, sys
from pathlib import Path

R    = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
PKG  = R / "replication_package"
# DIPERBARUI 2026-09-05: main.tex dipensiunkan; naskah submit adalah versi jurnal.
MAIN = R / "6. paper/paper1_journal.tex"
# Tiga naskah yang dijaga; disertasi tidak ikut paket karena bukan objek replikasi.
MANUSCRIPTS = ["paper1_journal", "paper1_supplement"]

# ── judul hidup, diambil dari halaman judul supaya tidak pernah menyimpang ──
_src = MAIN.read_text(errors="ignore")
# Halaman judul pernah memakai dua bentuk. Coba yang sekarang dulu, lalu yang lama,
# supaya skrip tidak putus tiap kali tipografi judul disentuh.
_PATTERNS = [
    r"\\large\\bfseries\s+(.+?)\\par\}.*?\\large\\bfseries\s+(.+?)\\par\}",
    r"\\Large\\bfseries\s+(.+?)\\\\\[0\.4em\]\s*\n\s*(.+?)\\par",
]
m = None
for _p in _PATTERNS:
    m = re.search(_p, _src, re.DOTALL)
    if m:
        break
if not m:
    sys.exit("GAGAL: judul tidak terbaca dari halaman judul paper1_journal.tex")
TITLE = f"{m.group(1).strip()} {m.group(2).strip()}"
print(f"[judul] {TITLE}")

# ── skrip yang benar-benar dipanggil master ────────────────────────────────
master = R / "1. dofiles/00_master_paper1_nb2005.do"
called = sorted(set(re.findall(r'"(1\.\s*dofiles/[^"]+\.(?:do|py|R))"',
                               master.read_text(errors="ignore"))))
print(f"[kode] {len(called)} skrip dipanggil master")

# ── salin ──────────────────────────────────────────────────────────────────
def fresh(d):
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)

fresh(PKG / "paper")
fresh(PKG / "paper/tables")
fresh(PKG / "paper/figures")
fresh(PKG / "code")

for f in ["references.bib", "numbers_auto.tex", "STRUKTUR_NASKAH.md"]:
    src = R / "6. paper" / f
    if src.exists(): shutil.copy2(src, PKG / "paper" / f)
for stem in MANUSCRIPTS:
    for ext in ("tex", "pdf"):
        src = R / "6. paper" / f"{stem}.{ext}"
        if src.exists(): shutil.copy2(src, PKG / "paper" / f"{stem}.{ext}")
        else: print(f"  PERINGATAN: {stem}.{ext} tidak ada")

n_tab = 0
for t in (R / "6. paper/tables").glob("*.tex"):
    shutil.copy2(t, PKG / "paper/tables" / t.name); n_tab += 1

n_fig = 0
for name in re.findall(r"\\includegraphics\[[^\]]*\]\{([^}]+)\}", MAIN.read_text(errors="ignore")):
    src = R / "5. output/figures" / name
    if src.exists():
        shutil.copy2(src, PKG / "paper/figures" / name); n_fig += 1

n_code = 0
for rel in called:
    src = R / rel
    if not src.exists():
        print(f"  ! dipanggil master tapi tidak ada: {rel}")
        continue
    dst = PKG / "code" / Path(rel).relative_to("1. dofiles")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst); n_code += 1
shutil.copy2(master, PKG / "code/00_master.do")
env_doc = R / "1. dofiles/README_ENV.md"
if env_doc.exists():
    shutil.copy2(env_doc, PKG / "code/README_ENV.md")
cov = PKG / "code/coverage"; cov.mkdir(exist_ok=True)
for b in (R / "1. dofiles/coverage").glob("*.py"):
    shutil.copy2(b, cov / b.name)

print(f"[salin] tabel {n_tab}, gambar {n_fig}, skrip {n_code} (+ master + coverage/)")

# ── perbarui judul di seluruh dokumen ──────────────────────────────────────
OLD = re.compile(r"Motive Without Mobilization[^\n\"]*", re.I)
n_doc = 0
for doc in list(PKG.glob("*.md")) + [PKG / "code/00_master.do"]:
    if not doc.exists(): continue
    txt = doc.read_text(errors="ignore")
    new = OLD.sub(TITLE, txt)
    if new != txt:
        doc.write_text(new); print(f"  judul diperbarui: {doc.name}"); n_doc += 1
print(f"[judul] {n_doc} dokumen diperbarui")
print("[DONE] paket dibangun ulang dari pohon hidup")
