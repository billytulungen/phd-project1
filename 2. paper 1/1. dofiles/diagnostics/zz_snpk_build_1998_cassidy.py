"""
zz_snpk_build_1998_cassidy.py -- DIAGNOSTIC build, writes to 3. temp/ only.

Extends the SNPK companion panel back to 1998 using Cassidy's (2025, EJ)
constant-parent method for administrative boundary change:

  each SNPK year-file carries THAT YEAR's kabupaten vintage code, so the code is
  looked up in that year's own column (bps_YYYY) and resolved to a single fixed
  1998-vintage parent (bps_1998). Every kabupaten created by pemekaran after 1998
  is therefore summed back into the unit it was carved out of, and the panel has
  constant geography across all 17 years.

  This replaces the existing builder's single fixed bps_2014 lookup, which that
  script's own header flags as a compromise and which mis-keys every pre-2007 year.

SNPK coverage is NOT constant: 9-10 provinces 1998-2004, 18 in 2005-2011,
33-34 in 2012-2014. Coverage flags are written, not silently averaged.
"""
import logging, re, sys
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
log = logging.getLogger()
ROOT = Path("/Users/billytulungen/PhD Project")
P1 = ROOT / "2. paper 1"
SNPK = ROOT / "0. dataset" / "non-gis" / "SNPK"
CODE_IDENTITAS, CODE_MAINHAKIM = 88884, 88885
CODE_KONFLIK = {88880, 88881, 88882, 88883, 88884, 88885}
YEARS = list(range(1998, 2015))

# ── Cassidy step 1: year-vintage -> constant 1998 parent ────────────────────
dc = pd.read_stata(P1 / "4. cleandata" / "district_crosswalk_complete_2025.dta",
                   convert_categoricals=False)
log.info(f"crosswalk rows (modern kabupaten): {len(dc):,}")
dc = dc.dropna(subset=["bps_1998"])
dc["parent98"] = dc.bps_1998.astype(int)
log.info(f"  distinct 1998-vintage parents: {dc.parent98.nunique():,}")

# VERIFIED 2026-09-23: SNPK is NOT coded in each year's own vintage. The files
# were compiled in 2015 and back-coded to then-current boundaries: the 1998 file
# names Bireuen, Aceh Tamiang, Nagan Raya, Aceh Jaya and Aceh Barat Daya, all
# kabupaten created in 1999-2002. A nominal-year lookup maps only 67.2% of 1998
# incidents and silently drops a third of Aceh; a fixed bps_2014 lookup maps
# 99.3-100.0% in every year. Cassidy's method is applied with that fixed input
# vintage resolved to the constant 1998 parent.
_sub = dc.dropna(subset=["bps_2014"])
_fixed = dict(zip(_sub.bps_2014.astype(int), _sub.parent98))
log.info(f"  FIXED bps_2014 -> parent98: {len(_fixed):,} codes (see header note)")
vintage = {y: _fixed for y in YEARS}

# ── Cassidy step 2: SNPK outcome at constant parent ─────────────────────────
frames, cov = [], []
for y in YEARS:
    f = SNPK / f"DATA SNPK {y}_JRI 30 11 2015.dta"
    if not f.exists():
        log.warning(f"  {y}: FILE MISSING -- skipped"); continue
    d = pd.read_stata(f, convert_categoricals=False,
                      columns=["tahun", "kodebpsprop", "kodebpskab", "meta_tp_kek1_new"])
    d = d.dropna(subset=["kodebpskab"])
    d["kab_native"] = d.kodebpskab.astype(int)
    d["parent98"] = d.kab_native.map(vintage[y])
    miss = d.parent98.isna().sum()
    d = d.dropna(subset=["parent98"])
    d["parent98"] = d.parent98.astype(int)
    k = d.meta_tp_kek1_new
    d["is_ident"] = (k == CODE_IDENTITAS).astype(int)
    d["is_main"] = (k == CODE_MAINHAKIM).astype(int)
    d["is_konf"] = k.isin(CODE_KONFLIK).astype(int)
    g = (d.groupby("parent98")
           .agg(n_identitas=("is_ident", "sum"), n_mainhakim=("is_main", "sum"),
                n_konflik_total=("is_konf", "sum"), n_incidents=("is_ident", "size"))
           .reset_index())
    g["year"] = y
    frames.append(g)
    cov.append({"year": y, "n_incidents": len(d), "n_unmapped": int(miss),
                "n_prov": d.kodebpsprop.nunique(), "n_parent98": d.parent98.nunique()})
    log.info(f"  {y}: {len(d):>6,} incidents, {miss:>3} unmapped, "
             f"{d.kodebpsprop.nunique():>2} prov, {d.parent98.nunique():>3} parents")

out = pd.concat(frames, ignore_index=True)
covdf = pd.DataFrame(cov)

# ── coverage regime: a parent is "covered" in year y if its PROVINCE appears ──
prov_seen = {}
for y in YEARS:
    f = SNPK / f"DATA SNPK {y}_JRI 30 11 2015.dta"
    if not f.exists(): continue
    d = pd.read_stata(f, convert_categoricals=False, columns=["kodebpsprop"])
    prov_seen[y] = set(d.kodebpsprop.dropna().astype(int))
always_prov = set.intersection(*prov_seen.values())
log.info(f"\nprovinces present in EVERY year 1998-2014: {len(always_prov)} -> {sorted(always_prov)}")

# ── balanced frame over covered parents ─────────────────────────────────────
dc["prov98"] = dc.parent98 // 100
parent_prov = dict(zip(dc.parent98, dc.prov98))
universe = sorted({p for p in out.parent98.unique()})
full = pd.MultiIndex.from_product([universe, YEARS], names=["parent98", "year"]).to_frame(index=False)
pan = full.merge(out, on=["parent98", "year"], how="left").fillna(
    {"n_identitas": 0, "n_mainhakim": 0, "n_konflik_total": 0, "n_incidents": 0})
pan["prov98"] = pan.parent98.map(parent_prov)
pan["covered"] = pan.apply(lambda r: int(r.prov98 in prov_seen.get(r.year, set())), axis=1)
pan["always_covered"] = pan.prov98.isin(always_prov).astype(int)

# ── treatment: first MMI>=VI exposure, mapped to the same 1998 parent ───────
ev = pd.read_csv(P1 / "3. temp" / "mmi_event_native_b2005.csv",
                 usecols=["id_parent_2005", "mmi_mean_event", "event_date"],
                 dtype={"id_parent_2005": str})
ev["event_date"] = pd.to_datetime(ev.event_date, errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
ev = ev[ev.mmi_mean_event >= 6]
ev["kab2005"] = ev.id_parent_2005.str.zfill(10).str[:4].astype(int)
ev["parent98"] = ev.kab2005.map(vintage[2005])
unmapped_ev = int(ev.parent98.isna().sum())
ev = ev.dropna(subset=["parent98"]); ev["parent98"] = ev.parent98.astype(int)
log.info(f"\nexposure rows: {len(ev):,} ({unmapped_ev} unmapped), "
         f"event years {ev.event_date.dt.year.min()}-{ev.event_date.dt.year.max()}")
gy = ev.groupby("parent98").event_date.min().dt.year.rename("g_year")
pan = pan.merge(gy, on="parent98", how="left")
pan["d_identitas"] = (pan.n_identitas > 0).astype(int)
pan["d_mainhakim"] = (pan.n_mainhakim > 0).astype(int)
pan["d_konflik"] = (pan.n_konflik_total > 0).astype(int)

dest = P1 / "3. temp" / "snpk_panel_parent98_1998_2014.csv"
pan.to_csv(dest, index=False)
covdf.to_csv(P1 / "3. temp" / "snpk_coverage_by_year.csv", index=False)
log.info(f"\nwritten: {dest.name}  ({len(pan):,} parent-year cells, "
         f"{pan.parent98.nunique():,} parents, {int(pan.g_year.notna().sum()/len(YEARS)):,} ever-exposed)")
log.info(f"  always-covered parents: {pan[pan.always_covered==1].parent98.nunique():,}")
_t = pan[(pan.always_covered == 1) & pan.g_year.between(1999, 2013)]
log.info(f"  ever-exposed AND always-covered, g in 1999-2013: {_t.parent98.nunique():,}")
