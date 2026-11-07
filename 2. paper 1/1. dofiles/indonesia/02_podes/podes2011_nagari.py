# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/02_podes/podes2011_nagari.py, diubah: path saja
"""
podes2011_nagari.py
-------------------
Readers for the PODES 2011 nagari and jorong files of West Sumatra, shared by 02a and 02c.

In 11 kabupaten of West Sumatra (1302-1312) PODES 2011 used two forms instead of the village form: a nagari form
(648 nagari; government, facilities, mass-fight gate and resolution, crime, ethnicity, kerja bakti) and a jorong form
for the jorong/korong/kampung below the nagari (3,631 jorong; population, disasters and disaster aid, the mass-fight
type table). The nagari are not in podes11.dta. Notes from BPS: "PODES NAGARI-JORONG.txt" and the layout sheet
"Jorong --> New Nagari" (presence items: any jorong = 1; numeric items: sum over jorong).

Codes: KODE_PROV(2) + KODE_KAB(2) + KODE_KEC(3) + KODE_DESA(3) = the 2011 nagari code; jorong rows carry the code of
their nagari plus KODE_JORON.

Input:  2. paper 1/00. input/PODES/PODES 2011/PODES 2011 Nagari/DATA/podes_nagari_2011_d{1,2}.dbf,
        2. paper 1/00. input/PODES/PODES 2011/PODES 2011 Jorong/DATA/podes_jorong_2011_d{1,2}.dbf (read in place)
"""

from pathlib import Path

import dbfread
import numpy as np
import pandas as pd

P11 = Path("/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES/PODES 2011")
N_FILES = [P11 / "PODES 2011 Nagari" / "DATA" / f"podes_nagari_2011_d{i}.dbf" for i in (1, 2)]
J_FILES = [P11 / "PODES 2011 Jorong" / "DATA" / f"podes_jorong_2011_d{i}.dbf" for i in (1, 2)]
ID = ["KODE_PROV", "NAMA_PROV", "KODE_KAB", "NAMA_KAB", "KODE_KEC", "NAMA_KEC", "KODE_DESA", "NAMA_DESA"]


def _code(d: pd.DataFrame) -> pd.Series:
    """10-digit nagari code."""
    z = lambda s, n: s.astype(str).str.strip().str.zfill(n)
    return z(d.KODE_PROV, 2) + z(d.KODE_KAB, 2) + z(d.KODE_KEC, 3) + z(d.KODE_DESA, 3)


def _read(files: list[Path], key: list[str]) -> pd.DataFrame:
    """Join the parts of one form on its key; all item columns as numbers (blank -> NaN), lower-case names."""
    parts = []
    for f in files:
        d = pd.DataFrame(iter(dbfread.DBF(f, encoding="latin1")))
        d["code"] = _code(d)
        d = d.set_index(["code"] + [k for k in key if k != "code"])
        d = d.drop(columns=[c for c in ID + ["NAMA_JORON", "R107", "R106"] if c in d.columns])
        parts.append(d)
    out = parts[0]
    for q in parts[1:]:
        out = out.join(q[[c for c in q.columns if c not in out.columns]], how="outer")
    out.columns = [c.lower() for c in out.columns]
    return out.apply(lambda s: pd.to_numeric(s.astype(str).str.strip().replace({"": np.nan, "nan": np.nan,
                                                                                 "None": np.nan}),
                                             errors="coerce"))


def nagari() -> pd.DataFrame:
    """Nagari form, one row per nagari, indexed by code."""
    d = _read(N_FILES, ["code"])
    assert d.index.is_unique and len(d) == 648, f"nagari file: {len(d)} rows"
    return d


def jorong() -> pd.DataFrame:
    """Jorong form, one row per jorong, indexed by (code, kode_joron)."""
    d = _read(J_FILES, ["code", "KODE_JORON"])
    assert d.index.is_unique and len(d) == 3631, f"jorong file: {len(d)} rows"
    return d
