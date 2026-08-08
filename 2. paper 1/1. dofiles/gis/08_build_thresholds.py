#!/usr/bin/env python3
"""
08_build_thresholds.py — window-aligned FIRST-EXPOSURE cohorts at MMI thresholds
V (>=5), VI (>=6), VII (>=7) for the dose-response / alt-threshold robustness.
Same windowing rule as 08_build_firstexp_windowed_nb2005.do: cohort = first PODES
wave whose May enumeration is AFTER the first event above threshold.
Output: 3. temp/firstexp_thresholds_nb2005.csv (id_parent_2003, g_wave5/6/7)
Sanity: g_wave6 must match 3. temp/firstexp_windowed_nb2005.dta.

[2026-08-08] MIGRATED to the native-2005 event file. This script previously read
4. cleandata/mmi_event_raw.csv, which is 2003-anchored and dated 5 May, i.e. it
predates BOTH the Tier-A rebuild and the 2026-08-06 ShakeMap decade-folder fix.
That put the dose-response / alt-threshold table on an exposure vintage no other
table in the paper used. Its sibling gis/08_build_firstexp_loeo_lowint.py had
already been migrated; this one was missed.

Key convention: the source file keys on id_parent_2005, but the whole nb2005
battery merges on the LEGACY NAME id_parent_2003, which carries native-2005
values after M1_dropin_2005_inputs.do:39 renames it. So we read id_parent_2005
and emit it under the legacy name. Consumers need no change.
"""
import numpy as np
import pandas as pd

BASE = "/Users/billytulungen/PhD Project/2. paper 1"
KEY_SRC = "id_parent_2005"   # native key in the source event file
KEY_OUT = "id_parent_2003"   # legacy name the nb2005 battery merges on

ev = pd.read_csv(f"{BASE}/3. temp/mmi_event_native_b2005.csv",
                 usecols=[KEY_SRC, "mmi_mean_event", "event_date"],
                 dtype={KEY_SRC: str})
ev = ev.rename(columns={KEY_SRC: KEY_OUT})
# zero-pad to 10 digits to match the analysis panel key
ev[KEY_OUT] = ev[KEY_OUT].str.zfill(10)
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
print(f"[load] events={len(ev):,}")

# May-1 enumeration dates of the nb2005 survey waves -> ordinal g_wave
ENUM = {2005: 2, 2008: 3, 2011: 4, 2014: 5, 2018: 6, 2021: 7, 2024: 8}
cut = [(pd.Timestamp(f"{y}-05-01"), g) for y, g in ENUM.items()]

def first_expo_gwave(first_dates):
    # first survey whose May enum is >= first event date
    out = np.full(len(first_dates), np.nan)
    for i, d in enumerate(first_dates):
        for ts, g in cut:
            if d <= ts:
                out[i] = g
                break
    return out

res = None
for thr, col in [(5, "g_wave5"), (6, "g_wave6"), (7, "g_wave7")]:
    sub = ev[ev["mmi_mean_event"] >= thr]
    fe = sub.groupby("id_parent_2003")["event_date"].min()
    g = pd.DataFrame({"id_parent_2003": fe.index,
                      col: first_expo_gwave(fe.values)})
    res = g if res is None else res.merge(g, on="id_parent_2003", how="outer")
    n_ever = g[col].notna().sum()
    print(f"[thr>={thr}] villages ever-exposed (in-panel cohort 2..8) = {n_ever:,}")

res.to_csv(f"{BASE}/3. temp/firstexp_thresholds_nb2005.csv", index=False)
print(f"[save] 3. temp/firstexp_thresholds_nb2005.csv  rows={len(res):,}")

# sanity vs existing VI build
try:
    import pyreadstat
    old, _ = pyreadstat.read_dta(f"{BASE}/3. temp/firstexp_windowed_nb2005.dta")
    m = res.merge(old[["id_parent_2003", "g_wave"]], on="id_parent_2003", how="inner")
    agree = (m["g_wave6"] == m["g_wave"]).mean()
    print(f"[sanity] g_wave6 vs existing VI build: {agree*100:.2f}% agree (n={len(m):,})")
except Exception as e:
    print(f"[sanity] skipped ({e})")
