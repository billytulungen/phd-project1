#!/usr/bin/env python3
"""Bangun tab_cohort_composition_nb2005.tex dari 5. output/cohort_composition.csv.

DITAMBAHKAN 2026-09-12. Tabel ini sebelumnya tidak punya pembangkit sama sekali:
tidak ada satu pun skrip di pohon proyek yang menyebut namanya, padahal
headernya mengaku "auto-generated ... dan build script". Akibatnya baris G3 di
berkas .tex tertinggal pada nilai lama (761 desa, -0.0081, 0.0905) sementara
46_cohort_composition_nb2005.do menghasilkan 549 desa, -0.0156, 0.0616. Baris
G4 sampai G8 kebetulan masih cocok, sehingga selisihnya tidak kentara.

Angka ringkasan di catatan tabel ikut dihitung ulang di sini, bukan ditulis
tangan, karena justru angka itu yang paling mudah menjadi basi.
"""
import csv, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC  = ROOT / "5. output" / "cohort_composition.csv"
OUT  = ROOT / "5. output" / "tables" / "tab_cohort_composition_nb2005.tex"

WAVE = {3: 2008, 4: 2011, 5: 2014, 6: 2018, 7: 2021, 8: 2024}

def fmt(x, d=4):
    v = float(x)
    return f"${v:.{d}f}$" if v < 0 else f"${v:.{d}f}$"

rows = []
with SRC.open() as fh:
    for r in csv.DictReader(fh):
        g = int(r["gw"])
        if g < 3:          # g=2 selalu diperlakukan: koefisien within tidak terdefinisi
            continue
        rows.append((g, int(r["nvil"]), float(r["bcom"]), float(r["scom"]),
                     float(r["bthe"]), float(r["sthe"])))
if not rows:
    sys.exit(f"GAGAL: tidak ada baris kohort di {SRC}")
rows.sort()

# kohort dengan pola tanda "komunal turun, pencurian naik"
pat   = [r for r in rows if r[2] < 0 and r[4] > 0]
n_pat = sum(r[1] for r in pat)
n_all = sum(r[1] for r in rows)
names = ", ".join(f"G{r[0]}" for r in pat[:-1]) + f" and G{pat[-1][0]}"
share = round(100 * n_pat / n_all)

L = ["% DIBANGKITKAN OTOMATIS oleh coverage/build_cohort_composition_table.py",
     "% Sumber: 5. output/cohort_composition.csv (46_cohort_composition_nb2005.do).",
     "% JANGAN DIEDIT TANGAN.",
     r"\begin{tabular}{lrcccc}", r"\toprule",
     r"Cohort & Villages & \multicolumn{2}{c}{Communal} & \multicolumn{2}{c}{Theft} \\",
     r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}",
     r" & & ATT & (SE) & ATT & (SE) \\", r"\midrule"]
for g, n, bc, sc, bt, st in rows:
    L.append(f"G{g} ({WAVE.get(g, g)}) & {n:,} & {fmt(bc)} & $({sc:.4f})$ "
             f"& {fmt(bt)} & $({st:.4f})$ \\\\")
L += [r"\bottomrule",
      r"\multicolumn{6}{p{\dimexpr\textwidth-2\tabcolsep\relax}}{\footnotesize Each cohort is estimated separately on the",
      "common crime-module sample against never-treated villages, with village and wave fixed effects and",
      "village-clustered standard errors. The always-treated cohort is omitted: it is treated in every wave, so",
      f"its within-village coefficient is not defined. Communal falls while theft rises in {names}, which",
      f"together hold {n_pat:,} of the {n_all:,} treated villages in this sample ({share} percent). The exceptions are the",
      f"smallest cohorts: G5 ({dict((r[0], r[1]) for r in rows)[5]} villages), G6 (predominantly Aceh, where communal conflict rises from a",
      r"near-zero floor), and G8 (the 2024 cohort, observed at one post-exposure wave only).}\\",
      r"\end{tabular}"]

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"[cohort_composition] {len(rows)} kohort; pola di {names}; "
      f"{n_pat:,}/{n_all:,} ({share}%) -> {OUT.name}")
