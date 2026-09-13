"""Karantina berkas basi. MEMINDAHKAN, bukan menghapus, supaya bisa dibatalkan.

Alasan memindahkan dan bukan menghapus: gerbang verify_manuscript.py mengadu tiap
angka di naskah ke SELURUH log. Membuang log bisa menghilangkan satu-satunya
sumber bagi angka yang masih dikutip, dan itu baru ketahuan sesudahnya. Jadi
urutannya: pindahkan, jalankan gerbang, baru putuskan.

Yang TIDAK ikut dikarantina, dan alasannya:
  - dua log master 10 September 2026, bukti insiden dua sesi berjalan bersamaan
  - apa pun yang ditulis kurang dari tiga jam lalu, bisa jadi run yang berjalan
  - berkas .bak_hardcoded, salinan sengaja dari pembangun yang ditulis ulang
  - [2026-09-13] log yang masih disebut namanya oleh skrip Python hidup mana pun

Kriteria lama hanya menanyakan apakah do-file Stata bernama sama masih ada. Itu
buta terhadap dua hal. Pertama, sebagian log ditulis oleh skrip Python, bukan
do-file, sehingga selalu tampak "tanpa do-file" (mmi_spatial_join.log dan kawan-
kawannya). Kedua, sebuah log bisa menjadi SATU-SATUNYA masukan bagi pembangun
tabel yang hidup: build_comp_preferred_table.py membaca
71b_composition_withinquake_nb2005.log, yang do-file-nya memang sudah tiada.
Mengarantinanya akan mematikan pembangun itu. Ini kegagalan yang sama bentuknya
dengan gerbang konsolidasi yang mengarsipkan 08_dropaceh_g6_nb2005.do karena
ia menyalurkan hasilnya lewat log yang diparsing Python, bukan menulis exhibit
langsung. Karena itu sekarang seluruh repo dipindai lebih dulu.

Pemakaian:  python3 quarantine_stale.py [--apply]
Tanpa --apply hanya melaporkan.
"""
import re, sys, shutil, time, pathlib

ROOT = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
Q = ROOT / "quality_reports" / f"quarantine_{time.strftime('%Y%m%d')}"
KEEP_LOGS = {"00_master_paper1_nb2005_10_Sep_2026_16-51-25.log",
             "00_master_paper1_nb2005_10_Sep_2026_16-53-15.log"}
APPLY = "--apply" in sys.argv
now = time.time()

DO, LG = ROOT / "1. dofiles", ROOT / "2. log"
stems = {p.stem for p in DO.rglob("*") if p.suffix in (".do", ".py") and "_archive" not in str(p)}
arch = {p.stem for p in DO.rglob("*") if p.suffix in (".do", ".py") and "_archive" in str(p)}

# Nama log yang disebut skrip Python hidup mana pun. Dipindai sekali di muka.
REFERENCED = set()
for py in ROOT.rglob("*.py"):
    if py.name == pathlib.Path(__file__).name or "_archive" in str(py):
        continue
    try:
        txt = py.read_text(errors="ignore")
    except OSError:
        continue
    REFERENCED |= set(re.findall(r"[A-Za-z0-9_\-.]+\.log", txt))

# [2026-09-13] Run master TERBARU tidak boleh ikut dikarantina. Aturan di bawah
# mengambil setiap log master bertanggal kecuali dua yang didaftar di KEEP_LOGS,
# dan penjaga tiga jam hanya menyelamatkan log yang baru ditulis. Akibatnya log
# run penuh terakhir, yaitu sumber prioritas pertama untuk setiap angka menurut
# aturan proyek, dikarantina sebagai "tersalip" begitu berumur tiga jam. Itu
# benar-benar terjadi pada 00_master_paper1_nb2005_11_Sep_2026_14-18-37.log dan
# harus dipulihkan tangan. Sekarang yang terbaru dikunci secara dinamis.
_masters = [q for q in LG.glob("*.log")
            if re.match(r"00_master_paper1_nb2005__?\d", q.name)]
if _masters:
    _newest = max(_masters, key=lambda q: q.stat().st_mtime)
    KEEP_LOGS.add(_newest.name)
    print(f"[karantina] run master terbaru dikunci: {_newest.name}")

picks, spared = [], []
for p in sorted(LG.glob("*.log")):
    if p.name in KEEP_LOGS or p.stat().st_mtime > now - 3 * 3600:
        continue
    if p.name in REFERENCED:
        spared.append(p.name)
        continue
    if re.match(r"00_master_paper1_nb2005__?\d", p.name):
        picks.append(("master tersalip", p))
    elif p.stem in stems:
        # [2026-09-13] Uji ini dulu ditempatkan SESUDAH `p.stem in arch`, sehingga
        # log yang do-file-nya ada di direktori hidup DAN punya salinan di _archive
        # ikut dikarantina sebagai "do-file diarsipkan". Lima log kena, termasuk
        # 09_mech_direct_nb2005.log yang memasok angka mekanisme ke naskah dan
        # 11_descriptive_nb2005.log serta 08_slopebalance_nb2005.log yang menjadi
        # sumber dua tabel. Do-file hidup selalu menang atas salinan arsipnya.
        continue
    elif p.stem in arch:
        picks.append(("do-file diarsipkan", p))
    else:
        picks.append(("tanpa do-file", p))

for p in sorted(DO.rglob("*")):
    if p.is_dir() or "_archive" in str(p):
        continue
    if p.name.endswith("~") or (".bak" in p.name and "bak_hardcoded" not in p.name):
        picks.append(("cadangan .bak", p))

tot = sum(p.stat().st_size for _, p in picks)
by = {}
for k, p in picks:
    by.setdefault(k, []).append(p)
print(f"kandidat karantina: {len(picks)} berkas, {tot/1e6:.1f} MB")
if spared:
    print(f"   dikecualikan karena masih dirujuk skrip: {len(spared)} log")
    for nm in sorted(spared):
        print(f"      {nm}")
for k, v in by.items():
    print(f"   {k:<22} {len(v):>4} berkas  {sum(x.stat().st_size for x in v)/1e6:6.1f} MB")
if not APPLY:
    print("\n(laporan saja; jalankan dengan --apply untuk memindahkan)")
    raise SystemExit(0)

Q.mkdir(parents=True, exist_ok=True)
for k, p in picks:
    d = Q / k.replace(" ", "_") / p.relative_to(ROOT).parent
    d.mkdir(parents=True, exist_ok=True)
    shutil.move(str(p), str(d / p.name))
print(f"\ndipindahkan ke {Q}")
print("Sekarang jalankan verify_manuscript.py. Kalau BLOCK=0, karantina aman dihapus.")
