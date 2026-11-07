# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01j_crosswalk_analisis.py, diubah: path saja
"""
01j_crosswalk_analisis.py
-------------------------
Analysis crosswalk of the chain from 6 Nov 2026 (PAP_v4_deviations.md, entry 2026-11-06): the version induk2005 of
01i, written in the schema the downstream stages read from 01c, so that 02b-10a change only their input file name.

  crosswalk_unit_induk2005.parquet  wave (2005-2024), code, name, unit, how (= 01i link), unit_id, in_2005_unit,
                                    has_podes05, keluar_papua05. Rows with keluar_papua05 = 1 get unit_id missing
                                    (Papua villages not enumerated in PODES 2005 are not used).
  units_induk2005.parquet           unit, n05 (PODES 2005 villages in the unit), nbps05 (BPS 2006-vintage codes),
                                    unit_id, has_podes05 (a PODES 2005 village with data)
  podes_satuan_2000_2003_induk2005.parquet
                                    the 01g unit-level 2000/2003 items rebuilt on these units with the 01g rule (max
                                    over linked villages, missing if any linked village is missing; shared = a linked
                                    village reaches more than one unit). Links: 01g (unit ids carried by unit_map_isi)
                                    plus the 2003 single-unit fills of 01i (cassidy_2003, kode_nama_2005).

Input:  4. cleandata/crosswalk_induk2005.parquet (01i), crosswalk_unit_2000_2003.parquet (01g),
        podes_desa_gelombang.parquet (02a); 3. temp/cw/unit_map_isi2.parquet (01h2), node_unit.parquet (01c)
Output: the three files above, quality_reports/qa/01j_crosswalk_analisis_qa.md, 2. log/01j_crosswalk_analisis.log
"""
import logging
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
TMP = PROJECT_ROOT / "3. temp" / "cw"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01j_crosswalk_analisis_qa.md"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "01j_crosswalk_analisis.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
ITEMS = ["conf_any", "conf_death_any", "conf_injury_any", "eq_rep_any"]   # columns of 01g's unit-level file

V = pd.read_parquet(CD / "crosswalk_induk2005.parquet")
umap = pd.read_parquet(TMP / "unit_map_isi2.parquet").set_index("unit_id_01c").unit_id

# ---------------- crosswalk in the 01c schema
C = V[V.wave >= 2005].copy()
C["unit_id"] = C.unit_id.where(~C.keluar_papua05)
C["how"] = np.where(C.keluar_papua05, "keluar_papua05", C.link)
ids = sorted(C.unit_id.dropna().unique())
num = {u: i for i, u in enumerate(ids)}
C["unit"] = C.unit_id.map(num).astype(float)
C["in_2005_unit"] = C.unit_id.notna()
C["has_podes05"] = C.unit_has_05_data & C.unit_id.notna()
C = C[["wave", "code", "name", "unit", "how", "mutu", "unit_id", "in_2005_unit", "has_podes05", "keluar_papua05"]]
assert not C.duplicated(["wave", "code"]).any()
C.to_parquet(CD / "crosswalk_unit_induk2005.parquet", index=False)

# ---------------- units
nu = pd.read_parquet(TMP / "node_unit.parquet", columns=["vintage", "code", "unit_id"])
nu = nu[(nu.vintage == "2006") & nu.unit_id.notna()]
nu["unit_id"] = nu.unit_id.map(lambda u: umap.get(u, u))
nbps = nu.groupby("unit_id").code.nunique()
w5 = C[(C.wave == 2005) & C.unit_id.notna()]
U = pd.DataFrame({"unit_id": ids})
U["unit"] = U.unit_id.map(num)
U["n05"] = U.unit_id.map(w5.groupby("unit_id").code.nunique()).fillna(0).astype(int)
U["nbps05"] = U.unit_id.map(nbps).fillna(0).astype(int)
U["has_podes05"] = U.unit_id.isin(set(C[C.has_podes05].unit_id))
U = U[["unit", "n05", "nbps05", "unit_id", "has_podes05"]]
U.to_parquet(CD / "units_induk2005.parquet", index=False)
log.info(f"units {len(U):,}; with PODES 2005 data {int(U.has_podes05.sum()):,}; rows set out by keluar_papua05 "
         f"{int(C.keluar_papua05.sum()):,} (with data {int((C.keluar_papua05 & V[V.wave >= 2005].has_data.values).sum()):,})")

# ---------------- 2000/2003 unit-level items on these units
X = pd.read_parquet(CD / "crosswalk_unit_2000_2003.parquet", columns=["wave", "code", "unit_id"]).dropna()
X["unit_id"] = X.unit_id.map(lambda u: umap.get(u, u))
f3 = V[(V.wave == 2003) & V.link.isin(["cassidy_2003", "kode_nama_2005"]) & V.unit_id.notna()][["wave", "code", "unit_id"]]
X = pd.concat([X, f3], ignore_index=True).drop_duplicates()
X = X[X.unit_id.isin(set(ids))]
X["n_units"] = X.groupby(["wave", "code"]).unit_id.transform("nunique")
P = pd.read_parquet(CD / "podes_desa_gelombang.parquet").reset_index()
P = P[P.wave.isin([2000, 2003])][["wave", "code"] + ITEMS]
M = X.merge(P, on=["wave", "code"], how="left")
agg = M.groupby(["unit_id", "wave"])[ITEMS].agg(lambda s: s.max() if s.notna().all() else np.nan)
agg["n_vil"] = M.groupby(["unit_id", "wave"]).size()
agg["shared"] = M.groupby(["unit_id", "wave"]).n_units.max().gt(1).astype(int)
agg = agg.reset_index()
agg.to_parquet(CD / "podes_satuan_2000_2003_induk2005.parquet", index=False)
old = pd.read_parquet(CD / "podes_satuan_2000_2003.parquet")
log.info(f"2000/2003 unit-waves {len(agg):,} (01g: {len(old):,}); links {len(X):,} (fills 2003 {len(f3):,})")

# ---------------- QA
cov = C.assign(d=V[V.wave >= 2005].has_data.values).query("d").groupby("wave").agg(
    n=("code", "size"), in_unit=("unit_id", lambda s: s.notna().mean()), has05=("has_podes05", "mean"))
L = [f"# QA 01j: crosswalk analisis induk2005 ({date.today()})", "",
     "Skema sama dengan crosswalk_unit/units 01c; hilir 02b–10a hanya mengganti nama berkas masukan. Baris "
     "keluar_papua05 = 1 tidak masuk satuan.", "",
     f"Satuan: {len(U):,}; dengan desa PODES 2005 berdata: {int(U.has_podes05.sum()):,}. "
     f"Satuan×gelombang 2000/2003: {len(agg):,} (01g: {len(old):,}).", "",
     "| Gelombang | Desa berdata | Masuk satuan | Satuan punya PODES 2005 |", "|---|---|---|---|"]
L += [f"| {w} | {int(r.n):,} | {r.in_unit:.2%} | {r.has05:.2%} |" for w, r in cov.iterrows()]
QA.write_text("\n".join(L) + "\n")
log.info("\n" + cov.round(4).to_string())
