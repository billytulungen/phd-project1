#!/usr/bin/env python3
"""
08_snpk_build.py — SNPK/NVMS companion analysis: kabupaten x year panel,
2005-2014, restricted to the 18 coverage-constant provinces (SNPK expanded to
national coverage in 2012; mixing that expansion into the panel would confound
coverage growth with treatment). Kecamatan-level harmonization is not used
because the MFD kecamatan-vintage crosswalk ships only as a .rar archive with
no extraction tool available in this environment; kabupaten-level harmonization
via district_crosswalk_complete_2025.dta (year-vintage BPS codes 1970-2025) is
used instead — a documented, disclosed simplification.

Part A: treatment — kabupaten x year exposure to MMI>=VI from event dates
        (mmi_event_raw.csv, id_parent_2003 -> kabupaten = first 4 digits).
Part B: SNPK outcome — kabupaten x year counts of "Konflik Identitas" (communal
        analogue) and "Konflik Main Hakim Sendiri" (vigilante/mob justice),
        from meta_tp_kek1_new, with raw kodebpskab harmonized to bps_2003 via
        the district crosswalk (lookup by year-specific bps_YYYY column).

Output: 3. temp/snpk_panel_kab_2005_2014.csv
"""
import os
import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))


# ── EXTERNAL DATA GUARD (drive BILLY) ─────────────────────────────────────────
def require_external(path: Path, what: str) -> None:
    """Fail fast if a licensed source now held on the external drive is unreadable.

    00. rawdata/SNPK was moved to /Volumes/BILLY/PhD-Archive and only a symlink is
    left behind. Without this check the failure surfaces as a bare pandas
    FileNotFoundError from read_stata() inside the year loop, which reads as one
    missing SNPK year rather than an unmounted drive.

    Checked through the effective path (the symlink) rather than a hard-coded
    /Volumes/BILLY: that also catches a symlink that has been broken or deleted,
    and stays correct if the drive is renamed.
    """
    if not path.exists():
        raise SystemExit(
            f"ERROR: {what} tidak terbaca -- {path}\n"
            "  External drive BILLY kemungkinan tidak ter-mount, atau symlink putus.\n"
            "  Mount /Volumes/BILLY lalu jalankan ulang."
        )


require_external(
    PROJECT_ROOT / "00. rawdata" / "SNPK" / "DATA SNPK 2005_JRI 30 11 2015.dta",
    "SNPK/NVMS incident microdata",
)
log.info("[guard] sumber SNPK terkonfirmasi (drive BILLY ter-mount)")

YEARS = list(range(2005, 2015))
COVERAGE_PROVS = {11, 12, 18, 31, 32, 35, 36, 52, 53, 61, 62, 71, 72, 73, 81, 82, 91, 94}

# ── district crosswalk: kabupaten harmonization ──────────────────────────────
# IMPORTANT (verified empirically, not assumed): SNPK's kodebpskab is coded in a
# SINGLE FIXED vintage across all year-files (~2014), NOT the administrative
# code valid at the time of each incident. Evidence: a post-split code (1175,
# from the Aceh Singkil/Simeulue-area split) already appears in the SNPK 2005
# file, years before the crosswalk shows that split existing (2007+); and
# matching the 2005 SNPK file against bps_2014 achieves 99.9% match vs 97.0%
# for year-specific bps_2005 matching. A year-specific lookup would therefore
# systematically misdrop/misassign records around every kabupaten split.
# Fix: use ONE FIXED bps_2014 -> bps_2003 lookup for all SNPK years.
dc = pd.read_stata(PROJECT_ROOT / "4. cleandata" / "district_crosswalk_complete_2025.dta")
m = dc[["bps_2014", "bps_2003"]].dropna()
kab2003_fixed = dict(zip(m.bps_2014.astype(int), m.bps_2003.astype(int)))
log.info(f"fixed-vintage (bps_2014) crosswalk: {len(kab2003_fixed):,} kabupaten codes mapped")

# ── Part A: kabupaten x year treatment from event dates ─────────────────────
# SOURCE SWITCHED 2026-08-06: mmi_event_raw.csv -> mmi_event_native_b2005.csv.
#
# Why. mmi_event_raw.csv is produced by gis/04a_mmi_spatial_join.py, whose
# find_event_folder (line 183) carries the same decade bug that was fixed today in
# the native join: it looks for a 1992 event under "1990an" while
# download_shakemap.py files everything before 2010 under "2000an". That file
# therefore contains NO events before 2000 (verified: min event_year = 2000,
# 53,931 rows in 2000 and none earlier), and it has not been rebuilt since 5 May.
# SNPK's own window is 1998-2014, so the missing decade is precisely where its
# treatment assignment matters most. The native file was rebuilt today after the
# fix and does contain the 1990s (359 events processed, 35 of them reaching
# MMI>=VI).
#
# Key vintage. The native file keys on id_parent_2005, so its first four digits
# are a 2005 kabupaten code, not a 2003 one. Kabupaten split between 2003 and
# 2005, so taking the first four digits and calling them kab2003 -- as the old
# code did with the 2003-keyed file -- would silently mis-assign every kabupaten
# created in that window. The bps_2005 -> bps_2003 step below closes that gap
# using the same crosswalk already loaded above for the outcome side. Rows whose
# 2005 code has no 2003 antecedent are dropped and counted, not passed through.
kab2005_to_2003 = dict(zip(dc.bps_2005.dropna().astype(int),
                           dc.loc[dc.bps_2005.notna(), "bps_2003"].astype("Int64")))
log.info(f"bps_2005 -> bps_2003 lookup: {len(kab2005_to_2003):,} codes")

ev = pd.read_csv(PROJECT_ROOT / "3. temp" / "mmi_event_native_b2005.csv",
                 usecols=["id_parent_2005", "mmi_mean_event", "event_date"],
                 dtype={"id_parent_2005": str})
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
ev = ev[ev.mmi_mean_event >= 6]
ev["kab2005"] = ev.id_parent_2005.str.zfill(10).str[:4].astype(int)
ev["kab2003"] = ev.kab2005.map(kab2005_to_2003)
_unmapped = int(ev.kab2003.isna().sum())
if _unmapped:
    log.warning(f"  {_unmapped:,} event rows have a 2005 kabupaten code with no "
                f"2003 antecedent -- dropped")
ev = ev.dropna(subset=["kab2003"])
ev["kab2003"] = ev.kab2003.astype(int)
log.info(f"  event rows after 2005->2003 mapping: {len(ev):,}  "
         f"years {ev.event_date.dt.year.min()}-{ev.event_date.dt.year.max()}")
ev["year"] = ev.event_date.dt.year
expo = (ev.groupby(["kab2003", "year"]).size().rename("n_events_mmi6")
        .reset_index())
# first-exposure year per kabupaten (any event MMI>=VI, all years available)
first_year = ev.groupby("kab2003")["event_date"].min().dt.year.rename("g_year")
log.info(f"treatment: {ev.kab2003.nunique():,} kabupaten (2003 codes) with >=1 MMI>=VI event")

# ── Part B: SNPK outcomes, kabupaten (year-vintage) x year ───────────────────
SNPK = PROJECT_ROOT / "00. rawdata" / "SNPK"
# meta_tp_kek1_new value labels (verified from .dta value_labels(); pandas'
# categorical string conversion is unreliable for this file -> use raw integer
# codes directly):
#   88880 Konflik Lainnya          88885 Konflik Main Hakim Sendiri
#   88881 Konflik Sumber Daya      88886 Kekerasan dalam Penegakan Hukum
#   88882 Konflik Tatakelola Pem.  88887 Kriminalitas
#   88883 Konflik Pemilihan/Jab.   88888 Kekerasan Dalam Rumah Tangga
#   88884 Konflik Identitas        88889 Separatisme
CODE_IDENTITAS = 88884
CODE_MAINHAKIM = 88885
CODE_KONFLIK = {88880, 88881, 88882, 88883, 88884, 88885}  # "Konflik ..." categories proper

frames = []
for y in YEARS:
    p = SNPK / f"DATA SNPK {y}_JRI 30 11 2015.dta"
    d = pd.read_stata(p, columns=["kodebpsprop", "kodebpskab", "meta_tp_kek1_new"],
                      convert_categoricals=False)
    d["year"] = y
    frames.append(d)
snpk = pd.concat(frames, ignore_index=True)
log.info(f"SNPK raw incidents 2005-2014: {len(snpk):,}")

snpk = snpk[snpk.kodebpsprop.isin(COVERAGE_PROVS)]
log.info(f"SNPK incidents in 18 coverage-constant provinces: {len(snpk):,}")

# harmonize kabupaten code to bps_2003 using the FIXED (bps_2014-vintage) lookup
snpk["kab2003"] = snpk.kodebpskab.astype(int).map(kab2003_fixed)
n_unmatched = snpk.kab2003.isna().sum()
log.info(f"kabupaten harmonization: unmatched = {n_unmatched:,} ({n_unmatched/len(snpk):.1%})")
snpk = snpk.dropna(subset=["kab2003"])
snpk["kab2003"] = snpk.kab2003.astype(int)

snpk["is_identitas"] = (snpk.meta_tp_kek1_new == CODE_IDENTITAS).astype(int)
snpk["is_mainhakim"] = (snpk.meta_tp_kek1_new == CODE_MAINHAKIM).astype(int)
snpk["is_konflik"] = snpk.meta_tp_kek1_new.isin(CODE_KONFLIK).astype(int)

agg = (snpk.groupby(["kab2003", "year"])
       .agg(n_identitas=("is_identitas", "sum"),
            n_mainhakim=("is_mainhakim", "sum"),
            n_konflik_total=("is_konflik", "sum"),
            n_incidents=("is_konflik", "size"))
       .reset_index())
log.info(f"SNPK kabupaten-year cells (with any incident): {len(agg):,}")

# ── build balanced kabupaten x year panel over the coverage-constant sample ─
kab_universe = sorted(set(agg.kab2003.unique()) | set(expo.kab2003.unique()))
panel = pd.MultiIndex.from_product([kab_universe, YEARS], names=["kab2003", "year"]).to_frame(index=False)
panel = panel.merge(agg, on=["kab2003", "year"], how="left")
panel = panel.merge(expo, on=["kab2003", "year"], how="left")
for c in ["n_identitas", "n_mainhakim", "n_konflik_total", "n_incidents", "n_events_mmi6"]:
    panel[c] = panel[c].fillna(0).astype(int)
panel = panel.merge(first_year.rename("g_year").reset_index(), on="kab2003", how="left")
panel["d_identitas"] = (panel.n_identitas > 0).astype(int)
panel["d_mainhakim"] = (panel.n_mainhakim > 0).astype(int)

assert len(panel) > 0
dest = PROJECT_ROOT / "3. temp" / "snpk_panel_kab_2005_2014.csv"
panel.to_csv(dest, index=False)
log.info(f"saved {dest}  rows={len(panel):,}  kabupaten={len(kab_universe):,}")
log.info("\nyearly totals:\n" + panel.groupby("year")[["n_identitas","n_mainhakim","n_events_mmi6"]].sum().to_string())
ever_treated = panel[panel.g_year.notna()].kab2003.nunique()
log.info(f"ever-treated kabupaten (MMI>=VI, all years): {ever_treated}")
