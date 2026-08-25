"""
zz_screen_missing_1990s_events.py
=================================
How many of the 1990s earthquakes that the pipeline cannot see could actually
have produced MMI>=VI over an inhabited village?

WHY THIS EXISTS
The cohort variable is built from `mmi_event_native_b2005.csv`, i.e. only from
earthquakes that have a ShakeMap raster on disk. Coverage is zero for 1990-1999
(verified from the A.5a run log: 0 events processed in every year of that
decade), while the USGS catalogue lists 224 events at M>=6.0 in that window. A
village struck in, say, 1995 is therefore invisible to the design and can be
placed in a late cohort, or in the never-treated control group, while carrying a
decade-old treatment effect. That is one candidate source of the residual
pre-trend rejection (joint Wald p=0.032) left after the questionnaire artifact is
removed.

Before deciding whether to download historical ShakeMaps, switch to a
GMPE-predicted exposure measure, or restrict the analysis window, we need the
size of the real gap -- not the size of the catalogue. Most missing events are
small and remote and could never have reached MMI VI anywhere.

METHOD -- calibrate on this project's own data, do not import an external IPE
1. Take the 1,427 events that DO have rasters. For each, read from the USGS
   catalogue its magnitude, depth and epicentre, and compute the great-circle
   distance to the nearest 2005 village centroid.
2. Label each event 1 if it produced mmi_mean_event >= 6 at one or more villages
   in mmi_event_native_b2005.csv, else 0. Base rate: 168 / 1,427 = 11.8%.
3. Fit a logistic model on (magnitude, log depth, log distance-to-nearest-village).
   The point is screening, not a physical model: the fitted surface only has to
   separate "could plausibly reach MMI VI" from "could not", on this geography.
4. Apply it to the 1990s catalogue events the pipeline never saw, and report the
   expected number that would have created MMI>=VI exposure.

The output is a screening estimate with its in-sample accuracy reported, not a
substitute for real ShakeMaps.

Output: 5. output/tables/screen_missing_1990s_events.csv + stdout summary
"""

import os
import sys
import logging
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.spatial import cKDTree

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
CAT = ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
EV = ROOT / "3. temp/mmi_event_native_b2005.csv"
GPKG = ROOT / "3. temp/peta_desa_2005.gpkg"
OUT = ROOT / "5. output/tables/screen_missing_1990s_events.csv"

MMI_THRESHOLD = 6.0
EARTH_R_KM = 6371.0


def to_xyz(lat_deg, lon_deg):
    """Unit-sphere Cartesian, so a Euclidean KD-tree gives true nearest neighbours."""
    lat = np.radians(np.asarray(lat_deg, dtype=float))
    lon = np.radians(np.asarray(lon_deg, dtype=float))
    return np.column_stack([np.cos(lat) * np.cos(lon),
                            np.cos(lat) * np.sin(lon),
                            np.sin(lat)])


def chord_to_arc_km(chord):
    """Chord length on the unit sphere -> great-circle distance in km."""
    chord = np.clip(chord, 0.0, 2.0)
    return 2.0 * EARTH_R_KM * np.arcsin(chord / 2.0)


def main():
    log.info("reading village geometry ...")
    g = gpd.read_file(GPKG, layer="peta_desa_2005")
    cent = g.geometry.representative_point()
    vlat = cent.y.to_numpy()
    vlon = cent.x.to_numpy()
    log.info(f"  {len(g):,} villages")
    tree = cKDTree(to_xyz(vlat, vlon))

    log.info("reading USGS catalogue ...")
    cat = pd.read_csv(CAT, low_memory=False)
    cat["year"] = cat["time"].astype(str).str[:4]
    cat = cat[cat["year"].str.isdigit()].copy()
    cat["year"] = cat["year"].astype(int)
    for c in ("mag", "depth", "latitude", "longitude"):
        cat[c] = pd.to_numeric(cat[c], errors="coerce")
    cat = cat.dropna(subset=["mag", "depth", "latitude", "longitude", "id"])
    log.info(f"  {len(cat):,} usable catalogue rows")

    log.info("distance from every epicentre to the nearest village ...")
    d_chord, _ = tree.query(to_xyz(cat["latitude"], cat["longitude"]), k=1)
    cat["dist_km"] = chord_to_arc_km(d_chord)

    log.info("labelling events that actually reached MMI>=VI ...")
    ev = pd.read_csv(EV, usecols=["event_id", "mmi_mean_event"])
    ev["mmi_mean_event"] = pd.to_numeric(ev["mmi_mean_event"], errors="coerce")
    hit = ev.groupby("event_id")["mmi_mean_event"].max()
    covered = set(hit.index)
    log.info(f"  events with a raster: {len(covered):,}")
    log.info(f"  of those, reached MMI>={MMI_THRESHOLD:.0f} somewhere: "
             f"{int((hit >= MMI_THRESHOLD).sum()):,}")

    train = cat[cat["id"].isin(covered)].copy()
    train["y"] = (train["id"].map(hit) >= MMI_THRESHOLD).astype(int)
    log.info(f"  training rows: {len(train):,}  base rate {train['y'].mean():.3f}")

    # ---- logistic fit, plain Newton steps; no sklearn dependency -------------
    def design(df):
        return np.column_stack([
            np.ones(len(df)),
            df["mag"].to_numpy(),
            np.log(np.clip(df["depth"].to_numpy(), 1.0, None)),
            np.log(np.clip(df["dist_km"].to_numpy(), 1.0, None)),
        ])

    X = design(train)
    y = train["y"].to_numpy(dtype=float)
    beta = np.zeros(X.shape[1])
    for _ in range(200):
        p = 1.0 / (1.0 + np.exp(-X @ beta))
        W = np.clip(p * (1 - p), 1e-9, None)
        grad = X.T @ (y - p)
        H = (X * W[:, None]).T @ X + 1e-6 * np.eye(X.shape[1])
        step = np.linalg.solve(H, grad)
        beta += step
        if np.max(np.abs(step)) < 1e-9:
            break
    names = ["const", "mag", "log_depth", "log_dist_km"]
    log.info("  fitted coefficients: " + ", ".join(f"{n}={b:+.3f}" for n, b in zip(names, beta)))

    p_train = 1.0 / (1.0 + np.exp(-X @ beta))
    pred = (p_train >= 0.5).astype(int)
    acc = (pred == y).mean()
    tp = int(((pred == 1) & (y == 1)).sum()); fn = int(((pred == 0) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    log.info(f"  in-sample accuracy {acc:.3f} | true-pos {tp} false-neg {fn} false-pos {fp}")
    log.info(f"  expected hits on training set (sum of p): {p_train.sum():.1f} vs actual {int(y.sum())}")

    # ---- apply to the events the pipeline never saw --------------------------
    unseen = cat[~cat["id"].isin(covered)].copy()
    unseen["p"] = 1.0 / (1.0 + np.exp(-design(unseen) @ beta))

    rows = []
    print("\n" + "=" * 78)
    print("EXPECTED MMI>=VI EVENTS AMONG EARTHQUAKES THE PIPELINE CANNOT SEE")
    print("=" * 78)
    print(f"{'period':<12}{'M>=6 unseen':>13}{'exp. hits':>11}{'p>=0.5':>9}{'all unseen':>12}{'exp. hits':>11}")
    for lab, lo, hi in [("1990-1999", 1990, 1999), ("2000-2009", 2000, 2009),
                        ("2010-2024", 2010, 2024)]:
        sl = unseen[(unseen.year >= lo) & (unseen.year <= hi)]
        big = sl[sl.mag >= 6.0]
        print(f"{lab:<12}{len(big):>13,}{big['p'].sum():>11.1f}{int((big.p>=0.5).sum()):>9,}"
              f"{len(sl):>12,}{sl['p'].sum():>11.1f}")
        rows.append({"period": lab, "unseen_M6plus": len(big),
                     "expected_hits_M6plus": round(float(big["p"].sum()), 2),
                     "p_ge_0.5_M6plus": int((big.p >= 0.5).sum()),
                     "unseen_all": len(sl),
                     "expected_hits_all": round(float(sl["p"].sum()), 2)})

    print("\ntop unseen 1990s events by fitted probability:")
    top = unseen[(unseen.year <= 1999)].nlargest(12, "p")[
        ["id", "year", "mag", "depth", "dist_km", "p", "place"]]
    with pd.option_context("display.width", 200, "display.max_colwidth", 42):
        print(top.to_string(index=False,
                            formatters={"p": "{:.3f}".format, "dist_km": "{:.0f}".format,
                                        "depth": "{:.0f}".format}))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print(f"\nWritten to: {OUT}")


if __name__ == "__main__":
    main()
