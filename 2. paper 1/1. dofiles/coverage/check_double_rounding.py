#!/usr/bin/env python3
"""Deteksi PEMBULATAN GANDA: angka prosa yang dibulatkan dari nilai TABEL yang
sudah dibulatkan, bukan dari nilai produser.

Mekanismenya. esttab mencetak 4 desimal. Produser memberi, misalnya, 0.0164782.
Tabel membulatkannya jadi 0.0165. Kalau prosa lalu membulatkan ANGKA TABEL ke
satu desimal poin-persen, hasilnya 1.7. Pembulatan sekali-langkah yang benar dari
1.64782 adalah 1.6. Digit terakhir bergeser, selalu ke ATAS, jadi estimasinya
tampak lebih besar daripada yang dihasilkan datanya.

Gate `check_prose_numbers.py` TIDAK menangkap ini: ia hanya membaca desimal 3+,
sedangkan "1.7" berdesimal satu.

Pakai: python3 check_double_rounding.py
Keluar 1 kalau ada nilai tabel yang pembulatan langsungnya != lewat tabel.
"""
import re, os, glob, sys
from decimal import Decimal, ROUND_HALF_UP
Q4, Q1 = Decimal('0.0001'), Decimal('0.1')
def rq(d, q): return d.quantize(q, rounding=ROUND_HALF_UP)

R = "/Users/billytulungen/PhD Project/2. paper 1"
tex = open(os.path.join(R, '6. paper/paper1_journal.tex'), encoding='utf-8').read()
tabs = sorted(set(re.findall(r'\\input\{tables/([^}]+)\}', tex)))

idx = {}
for f in glob.glob(os.path.join(R, '2. log/*.log')):
    if '00_master' in f: continue
    nm = os.path.basename(f)
    try: s = open(f, encoding='utf-8', errors='ignore').read()
    except Exception: continue
    for m in re.finditer(r'-?\d*\.\d{5,}', s):
        try: v = Decimal(m.group(0)).copy_abs()
        except Exception: continue
        if v >= 1: continue
        idx.setdefault(str(rq(v, Q4)), set()).add((str(v), nm))

bad = []
for tb in tabs:
    p = os.path.join(R, '6. paper/tables', tb)
    if not os.path.exists(p): continue
    for vs in sorted(set(re.findall(r'-?0\.\d{4}\b', open(p, encoding='utf-8', errors='ignore').read()))):
        tv = Decimal(vs).copy_abs()
        if tv == 0: continue
        for full, nm in idx.get(str(tv), ()):
            direct, via = rq(Decimal(full)*100, Q1), rq(tv*100, Q1)
            if direct != via:
                bad.append((tb, vs, full, nm, str(direct), str(via)))

print(f"tabel diperiksa: {len(tabs)}   kandidat pembulatan ganda: {len(bad)}")
for tb, vs, full, nm, d, v in bad:
    print(f"  {tb}: tabel {vs} | produser {full} ({nm}) | langsung {d} vs lewat-tabel {v}")
print("\nCATATAN: kandidat BUKAN temuan. Cek (a) apakah log itu memang produser tabel ini,")
print("dan (b) apakah prosa benar-benar mengutip nilai lewat-tabel. Banyak kecocokan bersifat kebetulan.")
sys.exit(1 if bad else 0)
