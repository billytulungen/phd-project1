#!/usr/bin/env python3
"""
run_all_builders.py - jalankan seluruh pembangun tabel 6. paper/tables.

DITAMBAHKAN 2026-08-25. Sampai hari ini 18 pembangun di folder ini berjalan
di luar master, sehingga 17 tabel paper plus numbers_auto.tex membeku setiap
kali pipeline dijalankan ulang. Runner ini didaftarkan sebagai langkah master
B7.20 supaya lapisan terakhir yang benar-benar membentuk PDF ikut satu perintah.

GAGAL KERAS: kalau ada satu pembangun error, runner keluar non-nol supaya
_pystep menandainya di $FAILED. Tabel yang diam-diam tidak diperbarui adalah
persis kegagalan yang membuat ~100 angka di main.tex tertinggal dari pipeline.

Urutan: build_numbers_auto.py dijalankan TERAKHIR, karena ia membaca tabel
yang dibangkitkan pembangun lain.
"""
import subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY   = sys.executable

LAST = "build_numbers_auto.py"   # membaca tabel lain, harus terakhir
skip = {Path(__file__).name}

builders = sorted(p.name for p in HERE.glob("build_*.py"))
if LAST in builders:
    builders.remove(LAST); builders.append(LAST)

print(f"[runner] {len(builders)} pembangun ditemukan di {HERE.name}/")
failed, t0 = [], time.time()
for i, b in enumerate(builders, 1):
    if b in skip:
        continue
    t = time.time()
    r = subprocess.run([PY, str(HERE / b)], capture_output=True, text=True)
    ok = (r.returncode == 0)
    print(f"  [{i:2d}/{len(builders)}] {b:38s} {'OK ' if ok else 'GAGAL'}  {time.time()-t:5.1f}s")
    if not ok:
        failed.append(b)
        tail = (r.stderr or r.stdout).strip().splitlines()[-4:]
        for line in tail:
            print(f"        | {line}")

print(f"[runner] selesai dalam {time.time()-t0:.1f}s")
if failed:
    print(f"[runner] GAGAL: {len(failed)} pembangun -> {', '.join(failed)}", file=sys.stderr)
    sys.exit(1)
print("[runner] seluruh pembangun sukses")
