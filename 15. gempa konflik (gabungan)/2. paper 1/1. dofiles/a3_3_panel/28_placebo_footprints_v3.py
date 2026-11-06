"""
28_placebo_footprints_v3.py
---------------------------
Null distribution of the headline earthquake estimate (PAP v3, H1) from spatially coherent placebo footprints, and the
minimum detectable effect (MDE) derived from it. Real treated and felt units never enter: placebo footprints are drawn
only among each stack's clean, unshaken comparison units, so no treated outcome is used.

Input:  4. cleandata/episode_map_v3_a3.csv, unit_treat_v3_a3.csv, unit_episode_mmi_v3_a3.csv, panel_poly2005_a3.dta
Output: 4. cleandata/placebo_null_v3_a3.csv      (draw, stack, b_k for every retained k != -1)
        4. cleandata/placebo_null_agg_v3_a3.csv  (draw, b0_w, b0_eq, b0_le12_w, b0_gt12_w, b1_w)
        4. cleandata/placebo_draw1_v3_a3.csv     (stack, unit, ptreat, pool_g, year_podes, k, conflict_gate): draw 1 in
                                                 long form, so 83_stack_v3_placebo_check.do can re-estimate it with
                                                 reghdfe and confirm the fast estimator

Placebo rule (fixed in PAP v3):
  - For stack s with n_s real treated units (main sample), the universe is the stack's comparison universe: main-sample
    units that are clean (no VI+ episode from 2005-07-01 to the end of the k = +2 window) and class 0 (< MMI IV) on
    the episode, in ANY province. Real treated (class >= 2) and felt (class 1) units are excluded by construction.
  - Centre: one universe unit drawn at random on the island holding the majority of the real treated units.
    Placebo treated = the n_s universe units nearest the centre on that island (centroid distance).
  - Pool and FE group are rebuilt with the 25b rules from the placebo treated (provinces with >= 20 or >= 5% of them;
    escalate to the island if a province is > 30% treated or controls < max(300, 3 n_s)); controls = universe units in
    the pool, minus the placebo treated.
  - Same retained waves and event time k as the real stack. Estimate per stack: unit FE + pool x wave FE + treated x k
    dummies (k != -1), outcome conflict_gate. In a balanced stack this equals weighted least squares on
    (pool x treated) cell means with cell and pool x wave effects, which is what is computed here.
  - Aggregates use the real stack weights: n_s / sum(n_s) (b0_w, primary) and 1/11 (b0_eq); horizon subsets by
    months_to_post <= 12 vs > 12.
  - MDE (two-sided 5%, power 80%) = 2.80 x SD of the placebo distribution.
"""
import logging
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
N_DRAWS = 1000
SEED = 20261019
T_START = pd.Timestamp("2005-07-01")
ISLAND = {**{p: 1 for p in ["11", "12", "13", "14", "15", "16", "17", "18", "19", "21"]},
          **{p: 2 for p in ["31", "32", "33", "34", "35", "36"]}, **{p: 3 for p in ["51", "52", "53"]},
          **{p: 4 for p in ["61", "62", "63", "64", "65"]}, **{p: 5 for p in ["71", "72", "73", "74", "75", "76"]},
          **{p: 6 for p in ["81", "82"]}, **{p: 7 for p in ["91", "92", "93", "94", "95", "96"]}}
ISLAND_CODE = {"Sumatra": 1, "Jawa": 2, "Bali-NT": 3, "Kalimantan": 4, "Sulawesi": 5, "Maluku": 6, "Papua": 7}

MAP = pd.read_csv(CD / "episode_map_v3_a3.csv")
tr = pd.read_csv(CD / "unit_treat_v3_a3.csv", dtype={"unit": str, "prov2": str, "kab4": str})
tr["prov2"] = tr.prov2.str.zfill(2)
ue = pd.read_csv(CD / "unit_episode_mmi_v3_a3.csv", dtype={"unit": str}, parse_dates=["start"])
pan = pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005", "year_podes", "conflict_gate"])
pan["unit"] = pan.id_parent_2005.astype(str).str.zfill(10)
Y = pan.pivot(index="unit", columns="year_podes", values="conflict_gate")
assert Y.notna().all().all(), "conflict_gate must be observed in every wave"
ptot = tr.groupby("prov2").size()
v = ue[ue.cls >= 2]
log.info(f"stacks: {len(MAP)}; draws: {N_DRAWS}; seed {SEED}")


def prep(row):
    """Universe, coordinates, outcomes and real metadata for one stack."""
    kmap = {int(a): int(b) for a, b in (x.split(":") for x in row.kmap.split(";"))}
    clean_until = pd.Timestamp(row.clean_until)
    contaminated = set(v[(v.start >= T_START) & (v.start <= clean_until)].unit)
    cls_e = ue[ue.ep == row.stack].set_index("unit").cls
    t = tr[(tr.main_sample == 1) & (~tr.unit.isin(contaminated))].copy()
    t["cls_e"] = t.unit.map(cls_e).fillna(0).astype(int)
    u = t[t.cls_e == 0].reset_index(drop=True)
    waves = sorted(kmap)
    return {"stack": row.stack, "n": int(row.n_treated), "island": ISLAND_CODE[row.im_group], "kmap": kmap,
            "waves": waves, "u": u, "prov": u.prov2.to_numpy(), "isl": u.island.to_numpy(),
            "x": np.radians(u.lon.to_numpy()) * np.cos(np.radians(u.lat.to_numpy().mean())),
            "y": np.radians(u.lat.to_numpy()), "Y": Y.loc[u.unit, waves].to_numpy(float),
            "h_le12": float(row.months_to_post) <= 12}


def pool_rule(prov_t, n):
    """25b pool/FE rule given the placebo treated provinces. Returns (set of provinces, 'prov'|'island')."""
    cnt = pd.Series(prov_t).value_counts()
    share = cnt / ptot.reindex(cnt.index)
    saturated = bool((share > 0.30).any())
    pool = set(cnt[(cnt >= 20) | (cnt / n >= 0.05)].index)
    return pool, saturated


def estimate(S, treat, members, pool_g):
    """WLS on (pool x treated) x wave cell means: cell FE + pool x wave FE + treated x k (k != -1). Returns {k: b}."""
    idx = np.nonzero(members)[0]
    g = pool_g[idx]
    T = treat[idx].astype(int)
    gcodes, ginv = np.unique(g, return_inverse=True)
    cell = ginv * 2 + T
    ncell = len(gcodes) * 2
    cnt = np.bincount(cell, minlength=ncell).astype(float)
    W = len(S["waves"])
    means = np.column_stack([np.bincount(cell, weights=S["Y"][idx, j], minlength=ncell) for j in range(W)])
    keep = cnt > 0
    cells = np.nonzero(keep)[0]
    ks = [S["kmap"][w] for w in S["waves"]]
    kcols = [k for k in ks if k != -1]
    rows, yv, wv = [], [], []
    G = len(gcodes)
    ncol = len(cells) + G * W + len(kcols)
    for ci, c in enumerate(cells):
        gi, t = divmod(c, 2)
        for j in range(W):
            r = np.zeros(ncol)
            r[ci] = 1.0
            r[len(cells) + gi * W + j] = 1.0
            if t == 1 and ks[j] != -1:
                r[len(cells) + G * W + kcols.index(ks[j])] = 1.0
            rows.append(r)
            yv.append(means[c, j] / cnt[c])
            wv.append(cnt[c])
    X, yv, sw = np.array(rows), np.array(yv), np.sqrt(np.array(wv))
    b = np.linalg.lstsq(X * sw[:, None], yv * sw, rcond=None)[0]
    return {k: b[len(cells) + G * W + i] for i, k in enumerate(kcols)}


def draw_stack(S, rng):
    on_isl = np.nonzero(S["isl"] == S["island"])[0]
    assert len(on_isl) >= 3 * S["n"], f"stack {S['stack']}: universe on island too small ({len(on_isl)})"
    c = rng.choice(on_isl)
    d2 = (S["x"][on_isl] - S["x"][c]) ** 2 + (S["y"][on_isl] - S["y"][c]) ** 2
    pt = on_isl[np.argpartition(d2, S["n"] - 1)[:S["n"]]]
    treat = np.zeros(len(S["u"]), bool)
    treat[pt] = True
    pool, saturated = pool_rule(S["prov"][pt], S["n"])
    members = np.isin(S["prov"], list(pool))
    fe = "prov"
    if saturated or (members & ~treat).sum() < max(300, 3 * S["n"]):
        isl = {ISLAND[p] for p in pool}
        pool = {p for p, i in ISLAND.items() if i in isl and p != "11"}
        members = np.isin(S["prov"], list(pool))
        fe = "island"
    pool_g = S["isl"] if fe == "island" else S["prov"].astype(int)
    return treat, members, pool_g, fe


stacks = [prep(r) for r in MAP.itertuples(index=False)]
w = np.array([S["n"] for S in stacks], float)
w = w / w.sum()
rng = np.random.default_rng(SEED)
res, agg = [], []
for r in range(1, N_DRAWS + 1):
    b0 = np.zeros(len(stacks))
    b1 = np.full(len(stacks), np.nan)
    for si, S in enumerate(stacks):
        treat, members, pool_g, fe = draw_stack(S, rng)
        b = estimate(S, treat, members, pool_g)
        b0[si] = b[0]
        b1[si] = b.get(1, np.nan)
        res.append({"draw": r, "stack": S["stack"], "fe": fe, **{f"b_k{k}".replace("-", "m"): val for k, val in b.items()}})
        if r == 1:
            idx = np.nonzero(members)[0]
            long = pd.DataFrame({"unit": np.repeat(S["u"].unit.to_numpy()[idx], len(S["waves"])),
                                 "ptreat": np.repeat(treat[idx].astype(int), len(S["waves"])),
                                 "pool_g": np.repeat(pool_g[idx], len(S["waves"])),
                                 "year_podes": np.tile(S["waves"], len(idx)),
                                 "k": np.tile([S["kmap"][x] for x in S["waves"]], len(idx)),
                                 "conflict_gate": S["Y"][idx].ravel()})
            long.insert(0, "stack", S["stack"])
            long.to_csv(CD / "placebo_draw1_v3_a3.csv", mode="w" if si == 0 else "a", header=si == 0, index=False)
    le = np.array([S["h_le12"] for S in stacks])
    agg.append({"draw": r, "b0_w": float(w @ b0), "b0_eq": float(b0.mean()),
                "b0_le12_w": float((w[le] / w[le].sum()) @ b0[le]), "b0_gt12_w": float((w[~le] / w[~le].sum()) @ b0[~le]),
                "b1_w": float(np.nansum(w * b1) / np.sum(w[~np.isnan(b1)]))})
    if r % 100 == 0:
        a = pd.DataFrame(agg)
        log.info(f"  draw {r}: SD b0_w {a.b0_w.std():.5f}, mean {a.b0_w.mean():+.5f}")

R = pd.DataFrame(res)
A = pd.DataFrame(agg)
R.to_csv(CD / "placebo_null_v3_a3.csv", index=False)
A.to_csv(CD / "placebo_null_agg_v3_a3.csv", index=False)
log.info(f"placebo FE level shares: {R.fe.value_counts(normalize=True).round(3).to_dict()}")
for c in ["b0_w", "b0_eq", "b0_le12_w", "b0_gt12_w", "b1_w"]:
    sd = A[c].std(ddof=1)
    log.info(f"{c}: mean {A[c].mean():+.5f}, SD {sd:.5f}, 2.5/97.5 pct {A[c].quantile(.025):+.5f} / "
             f"{A[c].quantile(.975):+.5f}, MDE(80%, 5%) = 2.80 x SD = {2.8 * sd:.5f}")
by = R.groupby("stack").b_k0.agg(["mean", "std"]).round(5)
log.info("per-stack placebo b0 (mean, SD):\n" + by.to_string())
log.info("saved placebo_null_v3_a3.csv, placebo_null_agg_v3_a3.csv, placebo_draw1_v3_a3.csv")
