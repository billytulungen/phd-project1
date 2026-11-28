"""
c11_konfig_cas26.py  (v2_fable, exploratory CAS26 robustness; log_deviasi_v2.md 13 Nov 04:36)
----------------------------------
COPY of the frozen c00_konfig.py. Changed: the crosswalk is the proposed CAS26 partition (CROSSWALK_USULAN_v3.txt),
the exposure inputs are the CAS26 rebuilds (c11_peta/c11_mmi/c11_episode), and SUFX = "_CAS26" is appended to every
output name. Dates, windows, thresholds, episode rules, seeds and inference constants are untouched.

Original docstring follows.
Single source of constants for the PAP v2 sample and estimation code: paths, PODES schedule and recall windows,
MMI thresholds, contamination window, episode rules, COVID window, seeds, crosswalk hash, PAP hash check.

Every other c*.py imports from here and defines no date, window or threshold of its own.
Nothing here reads outcome data.
"""
from __future__ import annotations

import hashlib
import logging
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

# ── paths ──────────────────────────────────────────────────────────────────────────────────────────────────────
P = Path("/Users/billytulungen/PhD Project/2. paper 1")
V2 = P / "v2_fable"
CLEAN_OLD = P / "4. cleandata"            # G1 chain outputs (read only)
INPUT = P / "00. input"                   # symlinks to raw data (read only)
SM = INPUT / "usgs_shakemap"
KRB_DTA = Path("/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/kawasan rawan gempa/KRB - desa.dta")
CODE = V2 / "1. dofiles"
LOG = V2 / "2. log"
CLEAN = V2 / "4. cleandata"
TAB = V2 / "5. output/tables"
FIG = V2 / "5. output/figures"
QR = V2 / "quality_reports"
for d in (LOG, CLEAN, TAB, FIG, QR):
    d.mkdir(parents=True, exist_ok=True)

# CAS26: proposed crosswalk and its expected hash, read from the A2 proposal file (first line)
SUFX = "_CAS26"
_cw_txt = (CLEAN / "CROSSWALK_USULAN_v3.txt").read_text().strip().splitlines()[0]
CROSSWALK = Path(_cw_txt.split("  sha256=")[0].strip())          # path contains spaces
CROSSWALK_SHA256 = _cw_txt.split("sha256=")[1].split()[0]
CROSSWALK_B12 = CLEAN_OLD / "crosswalk_unit.parquet"      # second-best crosswalk (R7)
CROSSWALK_CW2 = CLEAN_OLD / "crosswalk_unit_induk2005.parquet"     # only to carry the 2000/2003 history to CAS26 units
# CAS26 exposure rebuilds (replace 4. cleandata/{units_titik, units_peta, episode, satuan_episode, mmi_satuan_gempa})
UNITS_TITIK = CLEAN / "c11_units_titik_CAS26.parquet"
UNITS_PETA = CLEAN / "c11_units_peta_CAS26.gpkg"
EPISODE = CLEAN / "c11_episode_CAS26.parquet"
SATUAN_EPISODE = CLEAN / "c11_satuan_episode_CAS26.parquet"
MMI_SATUAN_GEMPA = CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet"

# PAP freeze files (do not exist until the PAP is frozen; `aktual` mode refuses without them)
PAP_MD = QR / "PAP_v2.md"
PAP_SHA = QR / "PAP_v2.sha256"
PAP_KODE_SHA = QR / "PAP_v2_kode.sha256"

# ── PODES waves, enumeration schedule, recall windows (PAP §3.2) ────────────────────────────────────────────────
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
NW = len(WAVES)
WIDX = {w: i for i, w in enumerate(WAVES)}
ENUM_START = pd.to_datetime(pd.Series(
    ["2005-04-01", "2008-04-24", "2011-04-01", "2014-04-01", "2018-05-01", "2021-06-01", "2024-05-02"],
    index=WAVES))
RECALL_MONTHS = 12
WIN_START = ENUM_START - pd.DateOffset(months=RECALL_MONTHS)     # start of the 12-month mass-fight recall window
# disaster recall window of each wave (PAP §3.2, last column): used only for first-stage observability (§9)
DISASTER_WINDOW = {
    2005: (pd.Timestamp("2002-04-01"), pd.Timestamp("2005-04-01")),   # "3 tahun terakhir"
    2008: (pd.Timestamp("2005-04-24"), pd.Timestamp("2008-04-24")),   # "3 tahun terakhir"
    2011: (pd.Timestamp("2008-06-01"), pd.Timestamp("2011-04-01")),   # Pedoman: Jun 2008 - enumeration
    2014: (pd.Timestamp("2011-01-01"), pd.Timestamp("2013-12-31")),   # columns 2011, 2012, 2013
    2018: (pd.Timestamp("2015-01-01"), pd.Timestamp("2017-12-31")),   # columns 2015, 2016, 2017
    2021: (pd.Timestamp("2020-01-01"), pd.Timestamp("2021-05-31")),   # column 2020 and Jan-May 2021
    2024: (pd.Timestamp("2023-01-01"), pd.Timestamp("2024-04-30")),   # column 2023 and Jan-Apr 2024
}
COVID = (pd.Timestamp("2020-03-01"), pd.Timestamp("2021-12-31"))
DAYS_PER_MONTH = 365.25 / 12              # the only day/month constant (horizon in months)

# ── exposure thresholds (PAP §2, §5.5, §12 R4-R5) ──────────────────────────────────────────────────────────────
MMI_T = 7.0            # treated: damaging shaking
MMI_VI = 6.0           # VI band lower bound; also the contamination threshold
MMI_C_LO, MMI_C_HI = 4.0, 6.0       # comparison: felt, not damaging
MMI_VIII = 8.0
MMI_T75 = 7.5
MMI_CONTAM = 6.0
CONTAM_MONTHS = 36                  # main; R9 uses 24 and 48
CONTAM_MONTHS_ALT = (24, 48)
PROV_EXCLUDED = {"ID31"}            # DKI Jakarta (PAP §4 rule 5)

# ── episode rules (PAP §4) ──────────────────────────────────────────────────────────────────────────────────────
MIN_T, MIN_C = 10, 10
MIN_BAND = 10                       # dose band needs >= 10 units in the band (§5.5)
MIN_C_FAR = 10                      # M-C needs >= 10 far comparison units
PHASE_EARLY_MAX, PHASE_LATE_MIN = 12.0, 18.0     # H: window starts <= 12 vs > 18 months after the quake
EPISODE_LABEL = {64: "Yogyakarta 2006", 78: "Sulawesi Utara 2008", 84: "Sumatera Barat 2009",
                 94: "Jawa Tengah 2011", 114: "Maluku Utara 2015", 121: "Pidie Jaya 2016",
                 128: "Lombok 2018", 129: "Palu 2018", 148: "Cianjur 2022", 149: "Maluku 2023",
                 150: "Sumatera Utara 2023", 152: "Tuban 2024"}
EP_SUMBAR, EP_PIDIE = 84, 121       # R1, R6 (two largest)

# v1 replication rules (PAP §5.4: "persis menurut PAP v1 §4"); kept separate and labelled
V1 = dict(AMBIG_DAYS=61, MIN_T=10, MIN_H_MONTHS=6.0, DAYS_PER_MONTH=30.44, CONTAM_DAYS=36 * 30)

# ── inference (PAP §6-§7, §13) ──────────────────────────────────────────────────────────────────────────────────
SEED = 20261111
SEED_PSEUDO = 1                     # placebo "pseudo-actual" assignment used in --mode plasebo
N_RI = 2000
WCR_REPS = 9999
Z_ALPHA, Z_POWER = 1.959964, 0.841621
MDE_FACTOR = round(Z_ALPHA + Z_POWER, 2)      # 2.80 (PAP §13)
LEADS_WALD = (-4, -3, -2)                     # K = 3 leads in the joint pre-trend test (§7)
LEADS_ALL = (-5, -4, -3, -2)
HONEST_MBAR = (0, 0.5, 1, 1.5, 2)
HONEST_SD_M = (0, 0.005, 0.01, 0.02)
BH_Q = 0.10
POWER_TREND_SHARES = (0.5, 1.0)               # trend that biases tau by 50% / 100% of the T pre mean
N_MC_POWER = 200_000
COVID_PAIR_J = 4                               # pre-wave index of the 2018->2021 pair (destination excluded in a variant)

# ── outcomes and covariates built in c01 (PAP §3.1, §10, §11) ──────────────────────────────────────────────────
# binary village items -> unit share of member villages (strict: all members non-missing; lenient suffix _lg)
BIN_ITEMS = ["conf_any", "conf_death_any", "conf_injury_any", "eq_rep_any", "crime_theft", "crime_assault",
             "crime_robbery", "conf_cause_prop", "conf_cause_power", "conf_cause_policy", "multi_ethnic", "coastal",
             "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "aid_center", "aid_kab", "aid_prov",
             "aid_vgov", "dis_any", "conf_gov_any", "eq_death_any", "cause_prop_policy"]
# count items -> unit mean per member village (strict)
CNT_ITEMS = ["musy_n", "conf_n_total", "fac_sd_n"]
SUM_ITEMS = ["pop"]                 # 2005 population: sum over members
MAX_ITEMS = ["conf_any"]            # v1 aggregation rule (max over members) kept as conf_any_max


# ── helpers ─────────────────────────────────────────────────────────────────────────────────────────────────────
def get_log(name: str) -> logging.Logger:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.FileHandler(LOG / f"{name}.log", mode="w"), logging.StreamHandler(sys.stdout)],
                        force=True)
    log = logging.getLogger(name)
    log.info(f"# {name} started {time.strftime('%Y-%m-%d %H:%M:%S')}  python {sys.version.split()[0]}  "
             f"pandas {pd.__version__}  numpy {np.__version__}")
    return log


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def muat_crosswalk_cas26(log: logging.Logger) -> pd.DataFrame:
    """CAS26 rows in scope: unit holds any 2005 record (analogue of CW2 in_2005_unit) and, for Papua codes, a PODES
    2005 record with data (analogue of keluar_papua05 == 0). Columns wave, code, unit_id, has_podes."""
    X = pd.read_parquet(CROSSWALK, columns=["wave", "code", "unit_id", "has_podes"])
    u05 = set(X[X.wave == 2005].unit_id)
    u05d = set(X[(X.wave == 2005) & X.has_podes].unit_id)
    scope = X.unit_id.isin(u05) & ~((X.code.str[:2] >= "91") & ~X.unit_id.isin(u05d))
    log.info(f"CAS26 rows {len(X):,}; in scope {int(scope.sum()):,}; units in scope {X[scope].unit_id.nunique():,}")
    return X[scope].reset_index(drop=True)


def check_crosswalk(log: logging.Logger) -> None:
    """Abort unless the CAS26 crosswalk on disk has the recorded hash."""
    h = sha256(CROSSWALK)
    assert h == CROSSWALK_SHA256, f"crosswalk hash {h} != Stage A record {CROSSWALK_SHA256}"
    log.info(f"crosswalk {CROSSWALK.name} sha256 {h[:16]}... matches the A2 proposal record")


def pap_beku() -> bool:
    """True only if PAP_v2.md exists and its SHA-256 equals the hash recorded in PAP_v2.sha256."""
    if not (PAP_MD.exists() and PAP_SHA.exists()):
        return False
    rec = PAP_SHA.read_text().split()
    return bool(rec) and sha256(PAP_MD) == rec[0]


def months_between(t0: pd.Series | pd.Timestamp, t1: pd.Series | pd.Timestamp) -> float | pd.Series:
    """Calendar months (fractional, 365.25/12-day months) from t0 to t1."""
    d = (t1 - t0)
    d = d.dt.days if hasattr(d, "dt") else d.days
    return d / DAYS_PER_MONTH


def md_table(d: pd.DataFrame) -> str:
    """Plain markdown table."""
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]] +
                     ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])


# consistency with the G1 schedule file (04d): same first enumeration days
def check_schedule(log: logging.Logger) -> None:
    J = pd.read_csv(CLEAN_OLD / "jadwal_pencacahan.csv", parse_dates=["enum_start", "win_start"]).set_index("wave")
    for w in WAVES:
        assert J.loc[w, "enum_start"] == ENUM_START[w], f"enum_start {w} differs from jadwal_pencacahan.csv"
        assert J.loc[w, "win_start"] == WIN_START[w], f"win_start {w} differs from jadwal_pencacahan.csv"
    log.info("enumeration schedule in c00 matches 4. cleandata/jadwal_pencacahan.csv")
