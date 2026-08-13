#!/usr/bin/env python3
"""
Build FUTURE (lead) earthquake exposure for the panel lead-placebo test.

Motivation
----------
The PODES conflict item refers to a closed 12-month window ending 1 May of the wave
year. An earthquake that occurs AFTER that enumeration date cannot affect conflict
already reported in that window. A non-zero coefficient on future shaking is therefore
direct evidence of confounding, and it does not rely on a parallel-trends framing.

This complements `12_reanchor2005/06_build_exposure_windowed_p2005.py`, which builds the
backward-looking windows w0..w3 on the same May-to-May grid. Here we build the two
forward-looking bands with the identical convention:

    f1 : event in (E,        E + 12mo]     -- 0-12 months AFTER enumeration
    f2 : event in (E + 12mo, E + 24mo]     -- 12-24 months AFTER enumeration

where E = 1 May of the wave year.

Input   3. temp/mmi_event_native_b2005.csv   (village x event MMI, id_parent_2005)
Output  3. temp/lead_exposure_nb2005.csv     (village x wave, d6_f1 d6_f2)

Run from the paper root with gis-env active:
    source /Users/billytulungen/gis-env/bin/activate
    python3 "1. dofiles/diagnostics/zz_build_lead_exposure.py"
"""

import os
import sys
import pandas as pd

ROOT = "/Users/billytulungen/PhD Project/2. paper 1"
SRC = os.path.join(ROOT, "3. temp", "mmi_event_native_b2005.csv")
OUT = os.path.join(ROOT, "3. temp", "lead_exposure_nb2005.csv")

WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM_MONTH, ENUM_DAY = 5, 1          # 1 May, same convention as 06_build_exposure_windowed
MMI_THRESHOLD = 6.0                  # MMI >= VI, "Strong" / damage threshold

# Bands are indexed so that k < 0 is the future, matching the wk naming where k >= 0
# is the past. f1 == k=-1, f2 == k=-2.
LEAD_BANDS = {"d6_f1": -1, "d6_f2": -2}


def main():
    if not os.path.exists(SRC):
        sys.exit(f"ERROR: missing input {SRC}")

    ev = pd.read_csv(SRC)
    ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
    ev = ev.dropna(subset=["event_date"])
    print(f"  events file: {len(ev):,} village-event rows, "
          f"{ev.id_parent_2005.nunique():,} villages, {ev.event_id.nunique():,} events")

    frames = []
    for wave in WAVES:
        enum_date = pd.Timestamp(year=wave, month=ENUM_MONTH, day=ENUM_DAY)
        for name, k in LEAD_BANDS.items():
            # (E - 12(k+1), E - 12k] with k negative => a forward window
            lo = enum_date - pd.DateOffset(months=12 * (k + 1))
            hi = enum_date - pd.DateOffset(months=12 * k)
            sel = ev[(ev.event_date > lo) & (ev.event_date <= hi)]
            if sel.empty:
                continue
            g = (sel.groupby("id_parent_2005")["mmi_mean_event"]
                    .max().rename("mmi").reset_index())
            g["year_podes"] = wave
            g["band"] = name
            frames.append(g)
            print(f"  wave {wave} {name}: window ({lo.date()}, {hi.date()}]  "
                  f"villages any-MMI {len(g):,}  at MMI>=VI {(g.mmi >= MMI_THRESHOLD).sum():,}")

    long = pd.concat(frames, ignore_index=True)
    wide = long.pivot_table(index=["id_parent_2005", "year_podes"],
                            columns="band", values="mmi").reset_index()

    for name in LEAD_BANDS:
        if name not in wide.columns:
            wide[name] = 0.0
        # A village-wave absent from a band simply had no event there -> MMI 0.
        # This mirrors the fill rule in 06_build_exposure_windowed_p2005.py:60.
        wide[name] = (wide[name].fillna(0) >= MMI_THRESHOLD).astype(int)

    wide = wide[["id_parent_2005", "year_podes"] + list(LEAD_BANDS)]
    wide.to_csv(OUT, index=False)

    print(f"\n  wrote {OUT}")
    print(f"  rows {len(wide):,}")
    for name in LEAD_BANDS:
        print(f"  {name} == 1 : {int(wide[name].sum()):,} village-waves")


if __name__ == "__main__":
    main()
