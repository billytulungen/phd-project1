"""Karantina berkas basi. MEMINDAHKAN, bukan menghapus, supaya bisa dibatalkan.

Alasan memindahkan dan bukan menghapus: gerbang verify_manuscript.py mengadu tiap
angka di naskah ke SELURUH log. Membuang log bisa menghilangkan satu-satunya
sumber bagi angka yang masih dikutip, dan itu baru ketahuan sesudahnya. Jadi
urutannya: pindahkan, jalankan gerbang, baru putuskan.

Yang TIDAK ikut dikarantina, dan alasannya:
  - dua log master 10 September 2026, bukti insiden dua sesi berjalan bersamaan
  - apa pun yang ditulis kurang dari tiga jam lalu, bisa jadi run yang berjalan
  - berkas .bak_hardcoded, salinan sengaja dari pembangun yang ditulis ulang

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

picks = []
for p in sorted(LG.glob("*.log")):
    if p.name in KEEP_LOGS or p.stat().st_mtime > now - 3 * 3600:
        continue
    if re.match(r"00_master_paper1_nb2005__?\d", p.name):
        picks.append(("master tersalip", p))
    elif p.stem in arch:
        picks.append(("do-file diarsipkan", p))
    elif p.stem not in stems:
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
