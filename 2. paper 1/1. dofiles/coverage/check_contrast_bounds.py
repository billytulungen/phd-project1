#!/usr/bin/env python3
"""Penjaga angka batas sensitivitas KONTRAS komposisi.

Naskah 6.2 kini mengutip enam angka dari 42b: breakdown Mbar kontras (0,15),
dan deviasi absolut 0,0034-0,0068 (gate) lawan 0,0053 dan 0,0064 (kontras).
Angka-angka itu berdesimal <=4 dan sebagian berdesimal 2, jadi sebagian ada di
LUAR cakupan check_prose_numbers.py. Penjaga ini mengikatnya ke log produser.

Masukan: 2. log/42b_honest_contrast_refine.Rout
Keluar 1 kalau prosa tidak cocok.
"""
import re, pathlib, sys
R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = R / "2. log" / "42b_honest_contrast_refine.Rout"
TEX = R / "6. paper" / "paper1_journal.tex"
if not LOG.exists():
    sys.exit(f"masukan hilang: {LOG}\njalankan: Rscript '1. dofiles/42b_honest_contrast_refine.R'")

txt = LOG.read_text(encoding="utf-8", errors="ignore")
got = {}
for m in re.finditer(r"RESULT\s+(\S+)\s+(\S+)\s+yardstick=([\d.]+)\s+breakdown Mbar=(\S+)\s+absolut=(\S+)", txt):
    got[(m.group(1), m.group(2))] = (m.group(3), m.group(4), m.group(5))
need = [("d_tc","tplus1"), ("d_tc","agg")]
missing = [k for k in need if k not in got]
if missing:
    sys.exit(f"baris produser hilang: {missing} -- struktur log berubah?")

tex = TEX.read_text(encoding="utf-8")
checks = []
mb, ab = got[("d_tc","tplus1")][1], got[("d_tc","tplus1")][2]
checks.append(("breakdown Mbar t+1", f"{float(mb):.2f}"))
checks.append(("absolut t+1",        f"{float(ab):.4f}"))
checks.append(("absolut agregat",    f"{float(got[('d_tc','agg')][2]):.4f}"))

bad = []
for label, val in checks:
    if val not in tex:
        bad.append((label, val))
print(f"dicek {len(checks)} angka kontras terhadap {LOG.name}")
for label, val in checks:
    print(f"  {label:<22} {val}  {'OK' if (label,val) not in bad else 'TIDAK ADA DI PROSA'}")
sys.exit(1 if bad else 0)
