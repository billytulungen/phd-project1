# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/14. gempa konflik/1. code/03_crosswalk/cw_util.py, diubah: path saja (PROJ diarahkan ke 3. temp/hulu14 supaya folder yang dibuat saat impor tetap di dalam proyek)
"""Shared helpers for the outcome-blind village genealogy (Stage 2, crosswalk).

Only identifier, name, hierarchy, urban/rural and government-status columns are read from PODES.
No conflict, crime, disaster or other outcome item is loaded anywhere in 1. code/03_crosswalk/.
"""
import os, re, sys, time, json
import numpy as np, pandas as pd
from rapidfuzz import fuzz

PROJ = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/hulu14/"  # hanya menampung folder yang dibuat saat impor
RAW = "/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES/"
B12 = "/Users/billytulungen/PhD Project/2. paper 1/00. input/"
XW = B12 + "Crosswalks/"
KR = B12 + "Kode Relasi BPS Kemendagri/"
MAPS = B12 + "Map Indonesia (village)/"
HDX = B12 + "hdx_cod_ab/gdb/idn_admin_boundaries.gdb"
TMP = PROJ + "3. temp/03_crosswalk/"
CLEAN = PROJ + "4. cleandata/03_crosswalk/"
FIG = PROJ + "5. output/figures/"
TAB = PROJ + "5. output/tables/"
LOG = PROJ + "2. log/"
QA = PROJ + "quality_reports/qa/"
for d in (TMP, CLEAN, FIG, TAB, QA):
    os.makedirs(d, exist_ok=True)

WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
PAIRS = list(zip(WAVES[:-1], WAVES[1:]))


class Log:
    """Tee print to a log file in 2. log/."""
    def __init__(self, name):
        self.f = open(LOG + name, "w")
        self.t0 = time.time()
        self.p(f"# {name}  started {time.strftime('%Y-%m-%d %H:%M:%S')}")

    def p(self, *a):
        s = " ".join(str(x) for x in a)
        print(s); self.f.write(s + "\n"); self.f.flush()

    def close(self):
        self.p(f"# finished in {time.time() - self.t0:.1f} s")
        self.f.close()


def z(s, w):
    """Zero-pad a code column held as str/int/float; blanks become ''."""
    s = s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    s = s.where(~s.isin(["", "nan", "None", "NaN", "<NA>"]), "")
    return s.where(s == "", s.str.zfill(w))


GENERIC = {"DESA", "KELURAHAN", "KEL", "KAMPUNG", "KAMPONG", "KP", "GAMPONG", "GP", "NAGARI",
           "NEGERI", "PEKON", "TIYUH", "LEMBANG", "KAMPUNGG", "DS", "KEC", "KECAMATAN", "PERSIAPAN"}
ROMAN = {"I": "1", "II": "2", "III": "3", "IV": "4", "V": "5", "VI": "6", "VII": "7", "VIII": "8",
         "IX": "9", "X": "10", "XI": "11", "XII": "12", "SATU": "1", "DUA": "2", "TIGA": "3",
         "EMPAT": "4", "LIMA": "5", "ENAM": "6", "TUJUH": "7", "DELAPAN": "8", "SEMBILAN": "9", "SEPULUH": "10"}


def norm_name(x):
    """Upper-case, strip punctuation and generic prefixes, map Roman/word numerals to digits."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return ""
    s = str(x).upper()
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    toks = [t for t in s.split() if t]
    while toks and toks[0] in GENERIC and len(toks) > 1:
        toks = toks[1:]
    toks = [ROMAN.get(t, t) for t in toks]
    return " ".join(toks)


from functools import lru_cache


@lru_cache(maxsize=2_000_000)
def _nkey(s):
    return norm_name(s).replace(" ", "")


def nkey(x):
    """Compact comparison key: normalised name without spaces (cached)."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return ""
    return _nkey(str(x))


def name_sim(a, b):
    """Similarity in [0,1] on compact keys (rapidfuzz ratio), 1 if equal; NaN if either blank."""
    ka, kb = nkey(a), nkey(b)
    if not ka or not kb:
        return np.nan
    if ka == kb:
        return 1.0
    r = fuzz.ratio(ka, kb) / 100
    return r


def name_sim_vec(a, b):
    return np.array([name_sim(x, y) for x, y in zip(a, b)], dtype=float)


def save(df, path, csv=False):
    df.to_parquet(path, index=False, compression="zstd")
    if csv:
        df.to_csv(path.replace(".parquet", ".csv.gz"), index=False, compression="gzip")
