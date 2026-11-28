"""
a00_util.py  (v2_fable, Stage A)
Shared paths, logging and name normalisation for the v2 crosswalk-attrition tournament.

norm_name / nkey / name_sim are copied verbatim from
  1. dofiles/indonesia/01_crosswalk/cw_util.py  (project 14 lineage code)
because importing that module creates folders under 3. temp/ at import time, and v2_fable
must not touch anything outside its own folder.
Outcome-blind: nothing here reads a PODES content item.
"""
import logging
import re
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from rapidfuzz import fuzz

P = Path("/Users/billytulungen/PhD Project/2. paper 1")
V2 = P / "v2_fable"
CLEAN_OLD = P / "4. cleandata"
HULU = P / "00. input/hulu_crosswalk_beku"
QA_ARSIP = P / "quality_reports/qa/crosswalk_penerimaan_arsip"
LOG = V2 / "2. log"
TAB = V2 / "5. output/tables"
CLEAN = V2 / "4. cleandata"
QR = V2 / "quality_reports"
for d in (LOG, TAB, CLEAN, QR):
    d.mkdir(parents=True, exist_ok=True)

WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
LATER = WAVES[1:]

PROV2005 = {
    "11": "Aceh", "12": "Sumatera Utara", "13": "Sumatera Barat", "14": "Riau", "15": "Jambi",
    "16": "Sumatera Selatan", "17": "Bengkulu", "18": "Lampung", "19": "Kep. Bangka Belitung",
    "21": "Kepulauan Riau", "31": "DKI Jakarta", "32": "Jawa Barat", "33": "Jawa Tengah",
    "34": "DI Yogyakarta", "35": "Jawa Timur", "36": "Banten", "51": "Bali", "52": "Nusa Tenggara Barat",
    "53": "Nusa Tenggara Timur", "61": "Kalimantan Barat", "62": "Kalimantan Tengah",
    "63": "Kalimantan Selatan", "64": "Kalimantan Timur", "71": "Sulawesi Utara", "72": "Sulawesi Tengah",
    "73": "Sulawesi Selatan", "74": "Sulawesi Tenggara", "75": "Gorontalo", "76": "Sulawesi Barat",
    "81": "Maluku", "82": "Maluku Utara", "91": "Papua Barat (Irian Jaya Barat 2005)", "94": "Papua",
}
NIAS_KAB2005 = {"1204", "1214"}   # Nias, Nias Selatan (2005 codes)


def get_log(name):
    logging.basicConfig(filename=LOG / f"{name}.log", filemode="w", level=logging.INFO,
                        format="%(asctime)s %(message)s", datefmt="%H:%M:%S", force=True)
    log = logging.getLogger(name)
    h = logging.StreamHandler()
    h.setFormatter(logging.Formatter("%(message)s"))
    log.addHandler(h)
    log.info(f"# {name} started {time.strftime('%Y-%m-%d %H:%M:%S')}")
    return log


def z10(s):
    """Zero-pad a code column held as str/int/float to 10 digits; blanks -> ''."""
    s = s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    s = s.where(~s.isin(["", "nan", "None", "NaN", "<NA>"]), "")
    return s.where(s == "", s.str.zfill(10))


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


@lru_cache(maxsize=2_000_000)
def _nkey(s):
    return norm_name(s).replace(" ", "")


def nkey(x):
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
    return fuzz.ratio(ka, kb) / 100


def sha256(path, chunk=1 << 20):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()
