"""
zz_diag_eq_catalog.py
---------------------
Audit the USGS earthquake CATALOGUE itself, as distinct from how it is processed.
Every audit so far has checked the pipeline that consumes this file; nobody has
checked the file.

The trigger: the count of M>=5.5 Indonesian events falls from roughly 100/year
before 2013 to roughly 50/year after, at the same 2013 boundary where ShakeMap
coverage jumps from ~53% to 100%. Two structural breaks at the same date is
suspicious. If the magnitude SCALE changed rather than the seismicity, then
"M>=5.5" means different things in different eras and the treatment threshold
inherits that.

Checks: magnitude-type composition over time, duplicate events, default/fixed
depths, location-quality indicators, and how much of the catalogue is outside
Indonesia.

Input : 00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv
Output: log only
"""

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
CSV = ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"

df = pd.read_csv(CSV, dtype={"id": str}, low_memory=False)
df["year"] = df["time"].str[:4].astype(int)
print(f"catalogue: {len(df):,} events, {df.year.min()}-{df.year.max()}")
print(f"columns: {list(df.columns)}\n")

# ── 1. Magnitude type composition over time ──────────────────────────────────
print("=" * 74)
print("1. MAGNITUDE TYPE BY ERA  (does the scale change at 2013?)")
print("=" * 74)
df["mt"] = df["magType"].astype(str).str.lower()
for lo, hi, lab in [(2000, 2013, "2000-2012"), (2013, 2025, "2013-2024")]:
    d = df[(df.year >= lo) & (df.year < hi)]
    dm = d[d.mag >= 5.5]
    print(f"\n  {lab}:  all {len(d):,}   M>=5.5 {len(dm):,}")
    print("    magType share among M>=5.5:")
    for k, v in dm.mt.value_counts().head(6).items():
        print(f"      {k:8s} {v:5d}  ({100*v/len(dm):5.1f}%)")

print("\n  magType share among ALL events, by 4-year block:")
blocks = [(2000, 2004), (2004, 2008), (2008, 2012), (2012, 2016),
          (2016, 2020), (2020, 2025)]
types = df.mt.value_counts().head(5).index.tolist()
print(f"    {'block':11s}" + "".join(f"{t:>9s}" for t in types) + f"{'n':>9s}")
for lo, hi in blocks:
    d = df[(df.year >= lo) & (df.year < hi)]
    row = f"    {lo}-{hi-1:<6d}"
    for t in types:
        row += f"{100*(d.mt == t).mean():8.1f}%"
    print(row + f"{len(d):9,}")

# ── 2. Does the M>=5.5 count drop survive holding magType fixed? ──────────────
print("\n" + "=" * 74)
print("2. IS THE M>=5.5 DROP A SCALE ARTEFACT?")
print("=" * 74)
for t in types:
    a = ((df.year < 2013) & (df.mt == t) & (df.mag >= 5.5)).sum() / 13
    b = ((df.year >= 2013) & (df.mt == t) & (df.mag >= 5.5)).sum() / 12
    print(f"  {t:8s} M>=5.5 per year:  pre-2013 {a:6.1f}   2013+ {b:6.1f}")
print("\n  mean magnitude of all catalogued events, by era:")
for lo, hi, lab in [(2000, 2013, "2000-2012"), (2013, 2025, "2013-2024")]:
    d = df[(df.year >= lo) & (df.year < hi)]
    print(f"    {lab}: mean {d.mag.mean():.3f}  median {d.mag.median():.2f}  "
          f"p95 {d.mag.quantile(.95):.2f}  n={len(d):,}")

# ── 3. Duplicates ────────────────────────────────────────────────────────────
print("\n" + "=" * 74)
print("3. DUPLICATE EVENTS")
print("=" * 74)
print(f"  duplicate ids: {df.id.duplicated().sum()}")
d = df.dropna(subset=["latitude", "longitude", "mag"]).copy()
d["k"] = (d.time.str[:16] + "_" + d.latitude.round(1).astype(str) + "_"
          + d.longitude.round(1).astype(str))
dup = d.k.duplicated().sum()
print(f"  same minute + 0.1deg cell, different id: {dup}")
if dup:
    ex = d[d.k.duplicated(keep=False)].sort_values("time").head(6)
    for _, r in ex.iterrows():
        print(f"    {r['id']} {r['time'][:19]} M{r['mag']} "
              f"({r['latitude']:.2f},{r['longitude']:.2f}) {str(r.get('magType'))}")

# ── 4. Depth quality ─────────────────────────────────────────────────────────
print("\n" + "=" * 74)
print("4. DEPTH — fixed/default values inflate hypocentral distance error")
print("=" * 74)
print(f"  missing depth: {df.depth.isna().sum()}")
vc = df.depth.value_counts().head(8)
print("  most common depths (a spike at a round number = operator-fixed depth):")
for k, v in vc.items():
    print(f"    {k:8.1f} km : {v:6,}  ({100*v/len(df):5.2f}%)")
big = df[df.mag >= 5.5]
print(f"  among M>=5.5: depth==10.0 in {(big.depth == 10.0).sum()} "
      f"({100*(big.depth == 10.0).mean():.1f}%), "
      f"depth==33.0 in {(big.depth == 33.0).sum()} "
      f"({100*(big.depth == 33.0).mean():.1f}%)")

# ── 5. Location quality indicators ───────────────────────────────────────────
print("\n" + "=" * 74)
print("5. LOCATION QUALITY (azimuthal gap, rms, station count)")
print("=" * 74)
for c in ["gap", "rms", "nst", "dmin", "horizontalError", "depthError", "magError"]:
    if c in df.columns:
        s = pd.to_numeric(df[c], errors="coerce")
        print(f"  {c:16s} present {100*s.notna().mean():5.1f}%  "
              f"median {s.median():8.2f}" if s.notna().any() else
              f"  {c:16s} all missing")
g = pd.to_numeric(df.get("gap"), errors="coerce")
if g is not None and g.notna().any():
    print(f"  events with azimuthal gap > 180 deg (poorly constrained): "
          f"{(g > 180).sum():,} ({100*(g > 180).mean():.1f}%)")

# ── 6. How much of the catalogue is outside Indonesia? ───────────────────────
print("\n" + "=" * 74)
print("6. GEOGRAPHIC SCOPE (bbox is lat[-15,10] lon[90,145], not Indonesia)")
print("=" * 74)
pl = df["place"].astype(str)
for country in ["Indonesia", "Philippines", "Timor", "Papua New Guinea",
                "Malaysia", "Australia"]:
    m = pl.str.contains(country, case=False, na=False)
    mm = m & (df.mag >= 5.5)
    print(f"  {country:18s} {m.sum():6,} events   M>=5.5: {mm.sum():4,}")
print("\n  NOTE: non-Indonesian events are not necessarily wrong. A Philippine or")
print("  Timorese earthquake can legitimately shake Indonesian villages, and the")
print("  exposure join is by raster overlay, not by country label.")

print("\nDONE")
