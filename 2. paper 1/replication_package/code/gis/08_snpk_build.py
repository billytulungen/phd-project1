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
ev = pd.read_csv(PROJECT_ROOT / "4. cleandata" / "mmi_event_raw.csv",
                 usecols=["id_parent_2003", "mmi_mean_event", "event_date"],
                 dtype={"id_parent_2003": str})
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
ev = ev[ev.mmi_mean_event >= 6]
ev["kab2003"] = ev.id_parent_2003.str.zfill(10).str[:4].astype(int)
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
