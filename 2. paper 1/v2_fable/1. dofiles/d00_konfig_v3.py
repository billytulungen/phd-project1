"""
d00_konfig_v3.py  (v2_fable, PAP v3)
----------------
Single source of constants for the PAP v3 sample and estimation code (d01, d02, d03, d04). Derived from the frozen
c00_konfig.py through c11_konfig_cas26.py. Changes against PAP v2 (all listed in PAP v3 section 0):
  - crosswalk = CAS26-R (crosswalk_cassidy_v3.parquet; method of Cassidy, Merdikawati and Velayudhan 2026 re-run on
    our PODES; hash from CROSSWALK_v3.txt); second-best crosswalk for R7 = CW2 (frozen c01 outputs, hash-checked);
  - exposure = the CAS26 rebuilds of the A3 run (c11_* files, hash-checked; same partition, same unit ids);
  - primary inference constants: CV3 jackknife with t(E-1); the placebo-in-time distribution is enumerated in full
    (Monte Carlo only above MAX_ENUM combinations) and is a reference distribution, not the basis of any claim;
  - freeze files PAP_v3.md / PAP_v3.sha256 / PAP_v3_kode.sha256; output suffix _v3.
Dates, windows, thresholds, episode rules and seeds are those of PAP v2.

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

# CAS26-R: final crosswalk and its hash, read from CROSSWALK_v3.txt (first line)
SUFX = "_v3"
_cw_txt = (CLEAN / "CROSSWALK_v3.txt").read_text().strip().splitlines()[0]
CROSSWALK = Path(_cw_txt.split("  sha256=")[0].strip())          # path contains spaces
CROSSWALK_SHA256 = _cw_txt.split("sha256=")[1].split()[0]
# published-lineage partition of stage A2: read ONLY for the 656 Nias 2005 lineage rows (unit scope) and for the
# check that the two partitions are identical on our records
CROSSWALK_A2 = CLEAN / "A2_crosswalk_cas26.parquet"
CROSSWALK_CW2 = CLEAN_OLD / "crosswalk_unit_induk2005.parquet"     # carries the 2000/2003 history to CAS26-R units
# exposure of the A3 run on the same partition and unit ids (PAP v3 section 3.3); hash-checked in d01
UNITS_TITIK = CLEAN / "c11_units_titik_CAS26.parquet"
EPISODE = CLEAN / "c11_episode_CAS26.parquet"
SATUAN_EPISODE = CLEAN / "c11_satuan_episode_CAS26.parquet"
MMI_SATUAN_GEMPA = CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet"
MMI_ALT_TITIK = CLEAN / "c01b_mmi_alt_titik_CAS26.parquet"
INPUT_SHA256 = {       # recorded 13 Nov 2026, before any v3 estimation
    "A2_crosswalk_cas26.parquet": "c3e97bab4d6c082a463df26819096d740b61bac3db986239bd2ddd69c34b668b",
    "c11_units_titik_CAS26.parquet": "fcac0323c969d7b159c50108f20bd0caf50f647f37000ad3080d0062927f52d1",
    "c11_episode_CAS26.parquet": "4fb8fa24ffe9dc9b4bb8bdf1a97b0f5c6a857298c72286f3a22dfbe88dc54ec3",
    "c11_satuan_episode_CAS26.parquet": "e201729511b23f196003928bda712738e8ef343aaa0791895d3d61f021ce4ad9",
    "c11_mmi_satuan_gempa_CAS26.parquet": "196100809dc7ce4ca136c7dc02553da348dd6baf2ab59a04036e3a6a92b724be",
    "c01b_mmi_alt_titik_CAS26.parquet": "ca688cd97bb134b34e9c17cbd83a0f5250af29beb840bc1850582caaf282eb01",
}
# second-best crosswalk (R7): the CW2 sample of the frozen PAP v2 chain (c01_sampel.py outputs), read only
CW2_SHA256 = {
    "c01_episode.parquet": "3d2c2cbd6b51b86621161755f19d5694a4e304884e225f769aed365374de90a9",
    "c01_guncangan.parquet": "fa366fcfcd09ccbc5d6b7400c643bcf908644d5e6d5a7fed083b802709fda4ee",
    "c01_panel_satuan.parquet": "bd5fdd7152a66c98322dc190df18f52d6354911d0fdf32ceed765a53ab7ed94c",
    "c01_satuan_episode.parquet": "813e1cc17f0ac0cd90d53fc51c69367b81869d334e3a29b6ed47a13214fbda99",
    "c01_panel_2000_2003.parquet": "6a0da19489333883aaf70df0216c5f25b71587b62821b0fb29c0e4902fa2d0b8",
    "c01_satuan_atribut.parquet": "ffdfc338aa7c4a9155891a75411bceffd5f5719f5ccb7a5bba02e7f8c5a6ed0f",
}

# PAP freeze files (do not exist until the PAP is frozen; `aktual` mode refuses without them)
PAP_MD = QR / "PAP_v3.md"
PAP_SHA = QR / "PAP_v3.sha256"
PAP_KODE_SHA = QR / "PAP_v3_kode.sha256"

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
MAX_ENUM = 2_000_000                # placebo assignments are enumerated in full up to this many combinations
N_MC_RI = 200_000                   # seeded Monte Carlo sample of assignments above MAX_ENUM (flagged in the output)
WCR_REPS = 9999
ALPHA, POWER = 0.05, 0.80           # MDE = (t_{1-ALPHA/2, E-1} + t_{POWER, E-1}) x SE_CV3  (PAP v3 section 13)
Z_ALPHA = 1.959964
LEADS_WALD = (-4, -3, -2)                     # K = 3 leads in the joint pre-trend test (§7), fixed set L3
LEADS_ALL = (-5, -4, -3, -2)
N_SIM_DAYA = 20_000                           # replications of the pre-trend power simulation (§13)
N_PSEUDO_CAKUPAN = 30_000                     # cap on pseudo-actual assignments in the coverage check (§6.3)
# Pre-period T means at the actual pre waves, ALREADY SEEN on this partition in the A3 run and the audit (PAP v3
# section 0). Used only in --mode plasebo to express the pre-trend power of section 13 against the actual base;
# --mode aktual recomputes them from the data.
DASAR_TERLIHAT = {"tau": 0.0311, "tau_L1": 0.0362}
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


def muat_crosswalk_v3(log: logging.Logger) -> pd.DataFrame:
    """CAS26-R rows in scope (PAP v3 section 3.4). A unit is in scope when it holds a PODES 2005 record of ours, or
    descends from one of the 656 Nias villages whose separate PODES 2005 enumeration is in the published lineage of
    Cassidy et al. but not in our files (those units are observed from 2008 on; the same convention as CW2
    in_2005_unit in PAP v2). Papua rows whose unit has no PODES 2005 record with data are out (analogue of
    keluar_papua05). The two partitions are asserted identical on every record of ours, with identical unit ids.
    Columns wave, code, unit_id, has_podes."""
    X = pd.read_parquet(CROSSWALK, columns=["wave", "code", "unit_id", "has_podes"])
    A = pd.read_parquet(CROSSWALK_A2, columns=["wave", "code", "unit_id", "has_podes"])
    m = X.merge(A, on=["wave", "code"], how="outer", suffixes=("", "_a2"), indicator=True)
    assert (m._merge != "left_only").all(), "CAS26-R holds records that the A2 partition does not"
    only_a2 = m[m._merge == "right_only"]
    assert (only_a2.wave == 2005).all() and not only_a2.has_podes_a2.any(), "A2-only rows are not the Nias 2005 lineage rows"
    both = m[m._merge == "both"]
    assert (both.unit_id == both.unit_id_a2).all(), "unit ids differ between CAS26-R and the A2 partition"
    u05d = set(X[(X.wave == 2005) & X.has_podes].unit_id)
    u05 = u05d | set(only_a2.unit_id_a2)
    scope = X.unit_id.isin(u05) & ~((X.code.str[:2] >= "91") & ~X.unit_id.isin(u05d))
    log.info(f"CAS26-R rows {len(X):,}; partition identical to A2 on all {len(both):,} records of ours; Nias 2005 "
             f"lineage rows carried for scope {len(only_a2):,}; in scope {int(scope.sum()):,} rows, "
             f"{X[scope].unit_id.nunique():,} units")
    return X[scope].reset_index(drop=True)


def check_inputs(log: logging.Logger, which: dict, folder: Path) -> None:
    """Abort unless every reused input has the hash recorded in this file."""
    for f, h in which.items():
        got = sha256(folder / f)
        assert got == h, f"{f}: hash {got} differs from the record in d00_konfig_v3.py"
    log.info(f"reused inputs match their recorded hashes: {', '.join(which)}")


def check_crosswalk(log: logging.Logger) -> None:
    """Abort unless the CAS26-R crosswalk on disk has the hash recorded in CROSSWALK_v3.txt."""
    h = sha256(CROSSWALK)
    assert h == CROSSWALK_SHA256, f"crosswalk hash {h} != record {CROSSWALK_SHA256}"
    log.info(f"crosswalk {CROSSWALK.name} sha256 {h[:16]}... matches CROSSWALK_v3.txt")


def pap_beku() -> bool:
    """True only if PAP_v3.md exists and its SHA-256 equals the hash recorded in PAP_v3.sha256."""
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
    log.info("enumeration schedule in d00 matches 4. cleandata/jadwal_pencacahan.csv")
