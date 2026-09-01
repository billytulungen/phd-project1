"""Ekstrak populasi desa Sensus Penduduk 2010 dari lima berkas Excel hasil
konversi PDF (00. rawdata/Census/pop_village_2010_part*.xlsx).

Tata letaknya hierarkis dan posisi kolomnya BERGESER antar halaman, jadi parser
tidak boleh bergantung pada indeks kolom. Yang stabil adalah jumlah token
berkurung dalam satu baris: kode level muncul hanya ketika levelnya berganti,
dan level terdalam (desa) selalu muncul. Empat token berarti prov-kab-kec-desa,
tiga berarti kab-kec-desa, dua berarti kec-desa, satu berarti desa saja.

Kode desa sepuluh digit: PROV(2) + KAB(2) + KEC(3) + DESA(3).
Keluaran: 3. temp/census2010_village_pop.csv
"""
import re, glob
import pandas as pd

R = "/Users/billytulungen/PhD Project/2. paper 1"
CODE = re.compile(r"^\[(\d+)\]")
LEVELS = ("prov", "kab", "kec", "desa")
WIDTH = {"prov": 2, "kab": 2, "kec": 3, "desa": 3}

rows, skipped = [], 0
for f in sorted(glob.glob(f"{R}/00. rawdata/Census/pop_village_2010_part*.xlsx")):
    d = pd.read_excel(f, header=None)
    cur = {"prov": None, "kab": None, "kec": None}
    for _, r in d.iterrows():
        cells = [str(v).strip() for v in r if pd.notna(v)]
        if not cells:
            continue
        toks, pop = [], None
        for v in cells:
            m = CODE.match(v)
            if m:
                toks.append(m.group(1))
            else:
                try:
                    pop = float(v.replace(",", "").replace(" ", ""))
                except ValueError:
                    pass
        if pop is None or not toks:
            continue
        # Token mengisi level dari yang terdalam ke atas.
        assigned = dict(zip(LEVELS[len(LEVELS) - len(toks):], toks))
        for lvl in ("prov", "kab", "kec"):
            if lvl in assigned:
                cur[lvl] = assigned[lvl]
        if "desa" not in assigned or not all(cur.values()):
            skipped += 1
            continue
        code = "".join(
            (cur[l] if l != "desa" else assigned["desa"]).zfill(WIDTH[l]) for l in LEVELS
        )
        rows.append((code, pop))
    print(f"  {f.split('/')[-1]}: kumulatif {len(rows):,} baris desa")

out = pd.DataFrame(rows, columns=["id_desa_2010", "pop_census2010"])
dup = out.id_desa_2010.duplicated().sum()
out = out.drop_duplicates("id_desa_2010")
out.to_csv(f"{R}/3. temp/census2010_village_pop.csv", index=False)
print(f"\ndesa unik      : {len(out):,}   (duplikat dibuang: {dup:,}; baris dilewati: {skipped:,})")
print(f"populasi total : {out.pop_census2010.sum():,.0f}")
print(f"kode 10 digit  : {(out.id_desa_2010.str.len()==10).mean()*100:.1f} persen")
