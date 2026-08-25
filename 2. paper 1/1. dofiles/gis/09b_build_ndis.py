#!/usr/bin/env python3
"""
09b_build_ndis.py
-----------------
Neighbour-treatment exposure (NDIS) for the earthquake-conflict design (nb2005),
implementing the spillover regressor of Amarasinghe, Raschky, Zenou & Zhou
(2026, European Economic Review 181, 105194), Tables 1 and B.12.

For every village and wave, NDIS = 1 if at least one OTHER village within r km is
treated at that wave, for r in {10, 25, 50, 100} km. Two treatment definitions:

  absorbing : neighbour j treated at wave w if 0 < g_wave_j <= w
              (matches Paper 1's primary D_treat)
  episodic  : neighbour j treated at wave w if d6_w1_jw == 1
              (window-aligned MMI>=VI in that wave's own window; the closer
               analogue of Amarasinghe's one-period DIS_{j,t})

Also emits:
  nshare_*  = (treated neighbours within r, excluding self)
              / (all neighbours within r, excluding self)
              the continuous analogue already used by 08_sutva_spatial.py at
              10/25/50 km
  nconf_*   = share of other villages within r with conflict == 1 at that wave
              (Amarasinghe's NConflict, included in their Table 1 cols 3-4).
              nconf_desa is left missing in wave 2, where inter-village conflict
              is not in the questionnaire.

Self-exclusion is done on village IDENTITY, not on distance: two distinct
villages can share a centroid, so "distance == 0" is not a safe self-test.

Implementation note. A 100 km adjacency matrix over ~43k villages in Java would
carry hundreds of millions of nonzeros. The binary indicator does not need
adjacency at all: one cKDTree over the treated set per wave, queried with k=2,
gives the nearest non-self treated distance, which is then compared to all four
cut-offs at once. Counts for the shares use query_ball_point(return_length=True),
which returns counts without materialising neighbour lists.

Input:  3. temp/ndis_input_nb2005.csv
        (id_parent_2003, wave_num, g_wave, d6_w1, conflict_any, conflict_desa,
         lat, lon)
Output: 3. temp/ndis_spatial_nb2005.csv
        (id_parent_2003, wave_num,
         ndis_abs_r{10,25,50,100}, ndis_epi_r{10,25,50,100},
         nshare_abs_r{...}, nshare_epi_r{...},
         nconf_any_r{...}, nconf_desa_r{...},
         near_abs_km, near_epi_km)

Notes:
  - Equirectangular projection about the mean latitude; error is well under 1%
    over the <=100 km distances used here.
  - Village coordinates are time-invariant, so the all-village tree and its
    neighbour counts are built once and reused across waves.
"""

import os
import sys
import logging
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

# ── Logging ────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Paths and constants ────────────────────────────────────────────────────
PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
INP = PROJECT_ROOT / "3. temp" / "ndis_input_nb2005.csv"
OUT = PROJECT_ROOT / "3. temp" / "ndis_spatial_nb2005.csv"

R_KM = 6371.0088          # mean Earth radius
RADII = [10.0, 25.0, 50.0, 100.0]
WAVES = [2, 3, 4, 5, 6, 7, 8]


def nearest_other_treated(xy: np.ndarray,
                          treated_idx: np.ndarray) -> np.ndarray:
    """Distance (km) from every village to the nearest treated village that is
    not itself. Returns inf where no such village exists."""
    n = xy.shape[0]
    if treated_idx.size == 0:
        return np.full(n, np.inf)

    tree = cKDTree(xy[treated_idx])
    k = 2 if treated_idx.size >= 2 else 1
    dist, pos = tree.query(xy, k=k)

    if k == 1:
        # single treated village: it is a valid neighbour for everyone else
        dist = np.atleast_1d(dist).reshape(n, 1)
        pos = np.atleast_1d(pos).reshape(n, 1)

    global_first = treated_idx[pos[:, 0]]
    is_self = (global_first == np.arange(n))

    near = dist[:, 0].copy()
    if k == 2:
        near[is_self] = dist[is_self, 1]
    else:
        near[is_self] = np.inf
    return near


def counts_within(tree: cKDTree, xy: np.ndarray, r: float) -> np.ndarray:
    """Number of points of `tree` within r km of each row of xy (counts only)."""
    return np.asarray(tree.query_ball_point(xy, r, return_length=True),
                      dtype=np.int64)


def main() -> None:
    log.info(f"Python: {sys.version.split()[0]}   numpy {np.__version__}   pandas {pd.__version__}")

    df = pd.read_csv(INP, dtype={"id_parent_2003": str})
    required = {"id_parent_2003", "wave_num", "g_wave", "d6_w1",
                "conflict_any", "conflict_desa", "lat", "lon"}
    assert required.issubset(df.columns), f"missing cols: {required - set(df.columns)}"
    log.info(f"[load] rows={len(df):,}")

    # ── village-level table (coordinates and cohort are time-invariant) ────
    vil = (df.groupby("id_parent_2003", sort=True)
             .agg(g_wave=("g_wave", "first"),
                  lat=("lat", "first"),
                  lon=("lon", "first"))
             .reset_index())
    vil["g_wave"] = vil["g_wave"].fillna(0)
    assert vil["lat"].notna().all() and vil["lon"].notna().all(), "null coords"
    n = len(vil)
    codes = vil["id_parent_2003"].to_numpy()
    g = vil["g_wave"].to_numpy()
    log.info(f"[villages] {n:,}  ever-treated={int((g > 0).sum()):,}  "
             f"never-treated={int((g == 0).sum()):,}")

    # sanity: coordinates must not vary within village
    coord_var = df.groupby("id_parent_2003")[["lat", "lon"]].nunique().max()
    assert int(coord_var.max()) == 1, "village centroid varies across waves"

    # ── episodic exposure as a wave x village matrix ───────────────────────
    idx = pd.Series(np.arange(n), index=codes)
    d6 = np.zeros((max(WAVES) + 1, n), dtype=np.int8)
    sub = df[["id_parent_2003", "wave_num", "d6_w1"]].dropna()
    rows = idx.reindex(sub["id_parent_2003"].to_numpy()).to_numpy()
    d6[sub["wave_num"].to_numpy().astype(int), rows] = \
        (sub["d6_w1"].to_numpy() > 0).astype(np.int8)
    for w in WAVES:
        log.info(f"[episodic] wave {w}: d6_w1==1 villages = {int(d6[w].sum()):,}")

    # ── conflict outcomes as wave x village matrices (for NConflict) ───────
    # NaN-preserving: conflict_desa is entirely missing in wave 2 (inter-village
    # conflict is not in the 2005 questionnaire), so its neighbour lag must stay
    # missing there rather than silently becoming a zero.
    conf = {}
    for outcome in ("conflict_any", "conflict_desa"):
        mat = np.full((max(WAVES) + 1, n), np.nan)
        s = df[["id_parent_2003", "wave_num", outcome]]
        r_ = idx.reindex(s["id_parent_2003"].to_numpy()).to_numpy()
        mat[s["wave_num"].to_numpy().astype(int), r_] = s[outcome].to_numpy()
        conf[outcome] = mat
        avail = [w for w in WAVES if np.isfinite(mat[w]).any()]
        log.info(f"[outcome] {outcome}: waves with data = {avail}")

    # ── equirectangular projection (km) ────────────────────────────────────
    lat = np.radians(vil["lat"].to_numpy())
    lon = np.radians(vil["lon"].to_numpy())
    lat0 = lat.mean()
    xy = np.column_stack([R_KM * lon * np.cos(lat0), R_KM * lat])
    log.info(f"[proj] equirectangular about lat0={np.degrees(lat0):.4f} deg")

    # all-village tree and denominators: time-invariant, built once
    tree_all = cKDTree(xy)
    denom = {}
    for r in RADII:
        cnt_all = counts_within(tree_all, xy, r) - 1     # exclude self
        denom[r] = np.maximum(cnt_all, 0)
        log.info(f"[neighbours] r={r:>5.0f} km  mean other villages within r = "
                 f"{denom[r].mean():,.1f}  median = {np.median(denom[r]):,.0f}  "
                 f"max = {denom[r].max():,}")

    # ── per-wave computation ───────────────────────────────────────────────
    out_frames = []
    for w in WAVES:
        rec = {"id_parent_2003": codes, "wave_num": w}

        for tag, treated_mask in (
            ("abs", (g > 0) & (g <= w)),
            ("epi", d6[w] == 1),
        ):
            treated_idx = np.flatnonzero(treated_mask)
            near = nearest_other_treated(xy, treated_idx)
            rec[f"near_{tag}_km"] = np.where(np.isfinite(near),
                                             np.round(near, 3), np.nan)

            if treated_idx.size:
                tree_t = cKDTree(xy[treated_idx])
            else:
                tree_t = None

            for r in RADII:
                key = int(r)
                ndis = (near <= r).astype(np.int8)
                rec[f"ndis_{tag}_r{key}"] = ndis

                if tree_t is None:
                    share = np.zeros(n)
                else:
                    cnt_t = counts_within(tree_t, xy, r).astype(np.float64)
                    cnt_t -= treated_mask.astype(np.float64)   # remove self if treated
                    with np.errstate(divide="ignore", invalid="ignore"):
                        share = np.where(denom[r] > 0, cnt_t / denom[r], 0.0)
                rec[f"nshare_{tag}_r{key}"] = np.round(share, 6)

            log.info(
                f"[wave {w}] {tag}: treated={treated_idx.size:,}  "
                + "  ".join(
                    f"NDIS{int(r)}={rec[f'ndis_{tag}_r{int(r)}'].mean():.4f}"
                    for r in RADII
                )
            )

        # ── neighbour-conflict spatial lag (Amarasinghe's NConflict) ───────
        for outcome, short in (("conflict_any", "any"), ("conflict_desa", "desa")):
            vals = conf[outcome][w]
            observed = np.isfinite(vals)
            if not observed.any():
                for r in RADII:
                    rec[f"nconf_{short}_r{int(r)}"] = np.full(n, np.nan)
                log.info(f"[wave {w}] nconf_{short}: outcome missing this wave, set NaN")
                continue

            hit_idx = np.flatnonzero(observed & (vals > 0))
            tree_c = cKDTree(xy[hit_idx]) if hit_idx.size else None
            self_hit = np.zeros(n)
            self_hit[hit_idx] = 1.0
            for r in RADII:
                if tree_c is None:
                    share_c = np.zeros(n)
                else:
                    cnt_c = counts_within(tree_c, xy, r).astype(np.float64) - self_hit
                    share_c = np.where(denom[r] > 0, cnt_c / denom[r], 0.0)
                rec[f"nconf_{short}_r{int(r)}"] = np.round(share_c, 6)
            log.info(
                f"[wave {w}] nconf_{short}: villages with conflict={hit_idx.size:,}  "
                + "  ".join(
                    f"r{int(r)}={np.nanmean(rec[f'nconf_{short}_r{int(r)}']):.4f}"
                    for r in RADII
                )
            )

        out_frames.append(pd.DataFrame(rec))

    res = pd.concat(out_frames, ignore_index=True)
    assert len(res) == n * len(WAVES), \
        f"expected {n * len(WAVES):,} rows, got {len(res):,}"

    res.to_csv(OUT, index=False, encoding="utf-8")
    assert OUT.exists(), f"output not created: {OUT}"
    log.info(f"[save] {OUT}")
    log.info(f"[save] rows={len(res):,}  cols={len(res.columns)}  "
             f"size={OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
