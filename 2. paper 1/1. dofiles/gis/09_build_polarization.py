#!/usr/bin/env python3
"""
09_build_polarization.py
------------------------
Build kabupaten-level ETHNIC and RELIGIOUS diversity (fractionalization and
Reynal-Querol polarization) as pre-treatment moderators for the mechanism
heterogeneity analysis (does the earthquake effect on communal conflict vary
with the polarization of the groups that communal violence is fought between?).

Sources:
  Ethnic:    Bazzi ethnic polarization (Esteban-Ray, with linguistic distances),
             00. rawdata/Bazzi/All{2000,2010}Kab_Polarization_wdistances.dta.
             id_dec{00,10} are BPS kabupaten codes (e.g., 1101 = Aceh Selatan).
             F = fractionalization (ELF); P_nodist = polarization (no distance).
  Religious: IPUMS-International Indonesia census microdata (2000, geo2 level =
             regency), 00. rawdata/IPUMS/ipumsi_00013.dta. We compute the
             population-weighted religious shares per kabupaten and form the
             Herfindahl fractionalization (ELF) and the Esteban-Ray polarization
             index with equal inter-religious distances, following Bazzi and
             Gudgeon (2021). IPUMS geo2 code prov*1000+seq is mapped to the
             BPS 4-digit code as prov*100 + (code mod 1000).

Output: 3. temp/polarization_kab.csv  (one row per kabupaten)
  kab, eth_frac00, eth_polar00, eth_polar10, rel_frac00, rel_polar00

Notes:
  - Pre-treatment: 2000/2010 diversity is fixed long before the treatment
    cohorts (first exposures 2008--2024); the 2000 vintage is strictly
    pre-treatment for every cohort.
  - District-level moderator; it does not vary within kabupaten.
"""
import os
import sys
import logging
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
RAW = PROJECT_ROOT / "00. rawdata"
OUT = PROJECT_ROOT / "3. temp" / "polarization_kab.csv"


# ── EXTERNAL DATA GUARD (drive BILLY) ─────────────────────────────────────────
def require_external(path: Path, what: str) -> None:
    """Fail fast if a licensed source now held on the external drive is unreadable.

    00. rawdata/IPUMS was moved to /Volumes/BILLY/PhD-Archive and only a symlink
    is left behind. Without this check the failure surfaces as a bare pandas
    FileNotFoundError from read_stata() two screens later, which reads as a
    missing-file bug rather than an unmounted drive.

    Checked through the effective path (RAW, i.e. the symlink) rather than a
    hard-coded /Volumes/BILLY: that also catches a symlink that has been broken
    or deleted, and stays correct if the drive is renamed.
    """
    if not path.exists():
        raise SystemExit(
            f"ERROR: {what} tidak terbaca -- {path}\n"
            "  External drive BILLY kemungkinan tidak ter-mount, atau symlink putus.\n"
            "  Mount /Volumes/BILLY lalu jalankan ulang."
        )


# IPUMS is on the external drive; Bazzi is still on the internal disk, but both
# are required here so both are checked.
require_external(RAW / "IPUMS" / "ipumsi_00013.dta", "IPUMS 2000 census microdata")
require_external(
    RAW / "Bazzi" / "All2000Kab_Polarization_wdistances.dta",
    "Bazzi ethnic polarization",
)
log.info("[guard] sumber polarization terkonfirmasi (IPUMS + Bazzi terbaca)")


def er_polarization(shares: np.ndarray) -> float:
    """Esteban-Ray polarization with equal inter-group distances (eta_jk = 1 for
    j != k), following Bazzi and Gudgeon (2021): P = sum_j s_j^2 (1 - s_j).
    This is the construction they use for religious polarization, where no
    linguistic-distance analogue exists; it is proportional to the
    Reynal-Querol (Montalvo-Reynal-Querol 2005) index and identical once
    standardized."""
    p = shares[shares > 0]
    return float(np.sum(p ** 2 * (1.0 - p)))


def elf(shares: np.ndarray) -> float:
    """Ethnolinguistic fractionalization (1 - Herfindahl)."""
    p = shares[shares > 0]
    return float(1.0 - np.sum(p ** 2))


# ── Ethnic (Bazzi) ───────────────────────────────────────────────────────────
def load_bazzi(vintage: str, idc: str, suf: str) -> pd.DataFrame:
    f = RAW / "Bazzi" / f"All{vintage}Kab_Polarization_wdistances.dta"
    df = pd.read_stata(f)[[idc, f"F{suf}", f"P{suf}_nodist"]].copy()
    df.columns = ["kab", f"eth_frac{suf[-2:]}", f"eth_polar{suf[-2:]}"]
    df["kab"] = df.kab.astype(int).astype(str).str.zfill(4)
    return df


log.info("loading Bazzi ethnic polarization (2000, 2010)...")
eth00 = load_bazzi("2000", "id_dec00", "2000")
eth10 = load_bazzi("2010", "id_dec10", "2010")[["kab", "eth_polar10"]]
eth = eth00.merge(eth10, on="kab", how="outer")
assert eth.eth_polar00.dropna().between(0, 1).all(), "ethnic polarization out of [0,1]"
log.info(f"  ethnic: {len(eth):,} kabupaten (2000={eth00.shape[0]}, 2010 polar merged)")

# ── Religious (IPUMS 2000) ───────────────────────────────────────────────────
log.info("loading IPUMS census (religion, 2000)...")
ip = pd.read_stata(RAW / "IPUMS" / "ipumsi_00013.dta",
                   columns=["year", "geo2_id2000", "religion", "perwt"],
                   convert_categoricals=False)
ip = ip[(ip.year == 2000) & (ip.religion > 0) & ip.geo2_id2000.notna()].copy()
log.info(f"  IPUMS 2000 person records with religion: {len(ip):,}")

g = ip.groupby(["geo2_id2000", "religion"]).perwt.sum().reset_index()
tot = g.groupby("geo2_id2000").perwt.sum().rename("tot")
g = g.merge(tot, on="geo2_id2000")
g["share"] = g.perwt / g.tot
rel = (g.groupby("geo2_id2000")
         .apply(lambda s: pd.Series({"rel_frac00": elf(s.share.values),
                                     "rel_polar00": er_polarization(s.share.values)}))
         .reset_index())
# IPUMS geo2 (prov*1000 + seq) -> BPS 4-digit (prov*100 + seq)
gc = rel.geo2_id2000.astype(int)
rel["kab"] = ((gc // 1000) * 100 + (gc % 1000)).astype(int).astype(str).str.zfill(4)
rel = rel[["kab", "rel_frac00", "rel_polar00"]]
assert rel.rel_polar00.dropna().between(0, 1).all(), "religious polarization out of [0,1]"
log.info(f"  religious: {len(rel):,} kabupaten")

# ── Merge & save ─────────────────────────────────────────────────────────────
out = eth.merge(rel, on="kab", how="outer").sort_values("kab")
out.to_csv(OUT, index=False)
log.info(f"[save] {OUT}  ({len(out):,} kabupaten)")
log.info(f"  ethnic polar (2000): mean {out.eth_polar00.mean():.3f}  "
         f"religious polar (2000): mean {out.rel_polar00.mean():.3f}")
assert OUT.exists()
