# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01d_banding_crosswalk_lama.py, diubah: path saja (berkas pembanding lama OLD dibaca dari arsip a3, hanya untuk QA)
"""
01d_banding_crosswalk_lama.py
-----------------------------
Stage 1d: detailed comparison of the new crosswalk (01c) with the old one (2. paper 1/4. cleandata/
crosswalk_trace2005_a3.csv, built from the same BPS tables through a single-parent trace to 2005).

Compares: coverage per wave; unit partitions (identical, new coarser, old coarser, crossing); disagreement by
province and by the old evidence level; villages present in only one crosswalk; examples for manual checks.

Input:  4. cleandata/crosswalk_unit.parquet, units.parquet; old crosswalk_trace2005_a3.csv
Output: quality_reports/qa/01d_banding_qa.md, 3. temp/cw/banding_contoh.csv
"""
import logging
import sys
from datetime import date
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
OLD = Path("/Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/2. paper 1/4. cleandata/crosswalk_trace2005_a3.csv")
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01d_banding_qa.md"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "01d_banding_crosswalk_lama.log",
                                                  mode="w"), logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)

A = pd.read_parquet(CD / "crosswalk_unit.parquet")
A = A[A.in_2005_unit][["wave", "code", "name", "unit_id", "how"]]
O = pd.read_csv(OLD, dtype=str)
O["wave"] = O.wave.astype(int)
O = O.rename(columns={"id_raw": "code", "unit_id2005": "old_unit"})
log.info(f"old columns: {list(O.columns)}; rows {len(O):,}; new rows (in 2005 units) {len(A):,}")

M = A.merge(O, on=["wave", "code"], how="outer", indicator=True)
lines = ["# QA Tahap 1d: crosswalk baru lawan crosswalk lama", "", f"Dibuat {date.today()}.", "",
         "Crosswalk lama: `crosswalk_trace2005_a3.csv` (penelusuran satu induk ke desa 2005, dari tabel BPS yang "
         "sama). Crosswalk baru: komponen terhubung graf garis keturunan BPS sejak 2005 (01c). Hanya desa yang "
         "masuk satuan berbasis 2005 yang dibandingkan.", "",
         "## 1. Cakupan per gelombang", "",
         "| Gelombang | Keduanya | Hanya baru | Hanya lama |", "|---|---|---|---|"]
cov = M.groupby(["wave", "_merge"]).size().unstack(fill_value=0)
for w, r in cov.iterrows():
    lines.append(f"| {w} | {r.get('both', 0):,} | {r.get('left_only', 0):,} | {r.get('right_only', 0):,} |")

# ── partitions: compare the set of raw villages in each unit, wave by wave ──────
B = M[M._merge == "both"].copy()
n_new_per_old = B.groupby("old_unit").unit_id.nunique()
n_old_per_new = B.groupby("unit_id").old_unit.nunique()
B["old_split"] = B.old_unit.map(n_new_per_old) > 1      # an old unit spread over several new units
B["new_merge"] = B.unit_id.map(n_old_per_new) > 1       # a new unit that joins several old units
B["cls"] = "identik"
B.loc[B.new_merge & ~B.old_split, "cls"] = "baru lebih kasar (gabung satuan lama)"
B.loc[~B.new_merge & B.old_split, "cls"] = "lama lebih kasar (gabung satuan baru)"
B.loc[B.new_merge & B.old_split, "cls"] = "bersilang"
part = B.groupby("cls").agg(desa_gelombang=("code", "size"), satuan_baru=("unit_id", "nunique"),
                            satuan_lama=("old_unit", "nunique"))
lines += ["", "## 2. Perbandingan partisi satuan (baris desa × gelombang yang ada di keduanya)", "",
          "| Kelas | Baris desa-gelombang | Satuan baru | Satuan lama |", "|---|---|---|---|"]
lines += [f"| {k} | {int(r.desa_gelombang):,} ({r.desa_gelombang / len(B):.2%}) | {int(r.satuan_baru):,} | "
          f"{int(r.satuan_lama):,} |" for k, r in part.iterrows()]
lines += ["", f"Satuan lama: {B.old_unit.nunique():,}. Satuan baru: {B.unit_id.nunique():,}."]

# ── where the differences are ────────────────────────────────────────────────
B["prov"] = B.code.str[:2]
diff = B[B.cls != "identik"]
byp = diff.groupby("prov").size().sort_values(ascending=False).head(12)
lines += ["", "## 3. Baris yang berbeda per provinsi (12 teratas)", "", "| Provinsi | Baris berbeda |", "|---|---|"]
lines += [f"| {p} | {n:,} |" for p, n in byp.items()]
for col in ("jenis", "tingkat"):
    if col in B.columns:
        t = B.groupby(B[col].fillna("(kosong)")).cls.value_counts(normalize=True).unstack(fill_value=0)
        lines += ["", f"## 4. Kelas menurut `{col}` di crosswalk lama", "",
                  "| " + col + " | " + " | ".join(t.columns) + " |", "|" + "---|" * (len(t.columns) + 1)]
        lines += [f"| {i} | " + " | ".join(f"{v:.1%}" for v in r) + " |" for i, r in t.iterrows()]
lines += ["", "## 5. Cara penautan di crosswalk baru, menurut kelas", ""]
h = B.assign(h=B.how.str.split(":").str[0]).groupby("cls").h.value_counts(normalize=True).unstack(fill_value=0)
lines += ["| Kelas | " + " | ".join(h.columns) + " |", "|" + "---|" * (len(h.columns) + 1)]
lines += [f"| {i} | " + " | ".join(f"{v:.1%}" for v in r) + " |" for i, r in h.iterrows()]

# ── villages present in only one crosswalk ───────────────────────────────────
lo = M[M._merge == "left_only"]
ro = M[M._merge == "right_only"]
lines += ["", "## 6. Desa yang hanya ada di satu crosswalk", "",
          f"Hanya di baru: {len(lo):,} baris; provinsi teratas: "
          + ", ".join(f"{p} ({n:,})" for p, n in lo.code.str[:2].value_counts().head(6).items()) + ".",
          f"Hanya di lama: {len(ro):,} baris; provinsi teratas: "
          + ", ".join(f"{p} ({n:,})" for p, n in ro.code.str[:2].value_counts().head(6).items()) + "."]
if "tingkat" in ro.columns:
    lines.append("Tingkat bukti baris yang hanya di lama: "
                 + ", ".join(f"{k} {v:.1%}" for k, v in ro.tingkat.fillna("(kosong)").value_counts(normalize=True)
                             .items()) + ".")

# ── examples for manual checking ─────────────────────────────────────────────
ex = (diff.sort_values(["cls", "unit_id", "wave"]).groupby("cls").head(40)
      [["cls", "wave", "code", "name", "unit_id", "old_unit", "how"] + [c for c in ("jenis", "tingkat")
                                                                        if c in diff.columns]])
ex.to_csv(PROJECT_ROOT / "3. temp" / "cw" / "banding_contoh.csv", index=False)
lines += ["", "Contoh untuk pemeriksaan manual: `3. temp/cw/banding_contoh.csv`."]
QA.write_text("\n".join(lines))
log.info("partition classes:\n" + part.to_string())
log.info(f"QA: {QA}")
