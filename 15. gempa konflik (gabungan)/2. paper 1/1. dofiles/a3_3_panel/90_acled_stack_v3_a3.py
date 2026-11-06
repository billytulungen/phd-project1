"""
90_acled_stack_v3_a3.py
-----------------------
EXPLORATORY (not in PAP v3; logged in quality_reports/PAP_v3_deviations.md). News-based conflict (ACLED) in the
months after the earthquake, on the stacked design v3, and ACLED counts inside the PODES recall windows for the
measure-validation check.

Choices fixed before any estimate (session log 2026-10-19, round 4):
  - Stacks: the five v3 episodes that start after 2015-01-01 (Lombok 2018, Palu 2018, Ambon 2019, Cianjur 2022,
    Maluku 2023). Units, classes (shaken cls >= 2, felt cls 1, comparison cls 0), pools and FE groups are taken from
    stack_v3_a3.dta unchanged; no new rule.
  - Time: 12-month bins relative to the calendar month of the episode start (m0). The month m0 itself is dropped,
    because it mixes days before and after the shock. k = 0 is months m0+1..m0+12, k = 1 is m0+13..m0+24,
    k = -1 is m0-12..m0-1, k = -2 and -3 likewise. All five bins lie inside ACLED 2015m1-2025m10 for every stack.
  - Outcomes: any ACLED Riots event in the bin (any_riot, primary: mob violence and violent demonstrations, the
    closest ACLED analogue of a mass brawl); any Riots, Battles or Violence against civilians event (any_viol) and any
    Protests event (any_protest) are secondary.
  - Inference: 1,000 placebo footprints with the rule and the fast estimator of 28_placebo_footprints_v3.py
    (functions pool_rule, estimate and draw_stack copied below; 28_ itself is not modified), new seed 20261020.

Input:  4. cleandata/stack_v3_a3.dta, episode_map_v3_a3.csv, unit_treat_v3_a3.csv, unit_episode_mmi_v3_a3.csv,
        acled_unit_month_a3.dta (24_acled_unit_month_a3.py), 1. dofiles/a3_3_panel/podes_windows.py
Output: 4. cleandata/acled_stack_v3_a3.dta          (stack x unit x k, real stacks, for 90b_acled_stack_v3.do)
        4. cleandata/acled_placebo_null_v3_a3.csv   (draw, stack, outcome, b_k for k != -1)
        4. cleandata/acled_placebo_agg_v3_a3.csv    (draw, outcome, b0_w, b1_w)
        4. cleandata/acled_placebo_draw1_v3_a3.csv  (draw 1 in long form, for the reghdfe check in 90b)
        4. cleandata/acled_unit_wave_a3.csv         (unit x PODES wave 2018/2021/2024: ACLED events in the recall window)
"""
import hashlib
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
QR = PROJECT_ROOT / "quality_reports"
sys.path.insert(0, str(PROJECT_ROOT / "1. dofiles" / "a3_3_panel"))
from podes_windows import window_months  # noqa: E402

N_DRAWS = 1000
SEED = 20261020
T_START = pd.Timestamp("2005-07-01")
KBINS = [-3, -2, -1, 0, 1]
OUTCOMES = {"any_riot": "n_riot", "any_viol": "n_viol", "any_protest": "n_protest"}
ISLAND = {**{p: 1 for p in ["11", "12", "13", "14", "15", "16", "17", "18", "19", "21"]},
          **{p: 2 for p in ["31", "32", "33", "34", "35", "36"]}, **{p: 3 for p in ["51", "52", "53"]},
          **{p: 4 for p in ["61", "62", "63", "64", "65"]}, **{p: 5 for p in ["71", "72", "73", "74", "75", "76"]},
          **{p: 6 for p in ["81", "82"]}, **{p: 7 for p in ["91", "92", "93", "94", "95", "96"]}}
ISLAND_CODE = {"Sumatra": 1, "Jawa": 2, "Bali-NT": 3, "Kalimantan": 4, "Sulawesi": 5, "Maluku": 6, "Papua": 7}

# ── PAP v3 freeze guard (same file as the Stata guard checks) ─────────────────
pap = QR / "PAP_v3_asset_income_2026-10-19.md"
frozen = (QR / "PAP_v3_FROZEN.sha256").read_text().split()[0]
assert hashlib.sha256(pap.read_bytes()).hexdigest() == frozen, "PAP v3 changed after freezing: stop"
log.info(f"PAP v3 freeze verified ({frozen[:12]}...)")

# ── inputs ───────────────────────────────────────────────────────────────────
MAP = pd.read_csv(CD / "episode_map_v3_a3.csv", parse_dates=["start"])
MAP = MAP[MAP.start >= pd.Timestamp("2015-01-01")].reset_index(drop=True)
assert len(MAP) == 5, f"expected 5 post-2015 stacks, got {len(MAP)}"
log.info("stacks: " + "; ".join(f"{r.label} (n={r.n_treated})" for r in MAP.itertuples()))

st = pd.read_stata(CD / "stack_v3_a3.dta", columns=["stack", "unit", "cls", "pool_g", "kab4", "prov2", "island"])
st = st[st["stack"].isin(MAP["stack"])].drop_duplicates(["stack", "unit"]).copy()
st["unit"] = st.unit.astype(str).str.zfill(10)
n_sh = st[st.cls >= 2].groupby("stack").size()
assert (n_sh.reindex(MAP["stack"]).to_numpy() == MAP.n_treated.to_numpy()).all(), "shaken counts differ from episode map"
log.info(f"real stacks: {len(st):,} stack-units; shaken {int((st.cls >= 2).sum()):,}, felt {int((st.cls == 1).sum()):,}, "
         f"comparison {int((st.cls == 0).sum()):,}")

ac = pd.read_stata(CD / "acled_unit_month_a3.dta",
                   columns=["unit_id2005", "year", "month_num"] + list(OUTCOMES.values()))
ac["unit"] = ac.unit_id2005.astype(str).str.zfill(10)
ac["ym"] = ac.year.astype(int) * 12 + ac.month_num.astype(int) - 1
units_all = np.sort(ac.unit.unique())
assert len(units_all) == 41485
log.info(f"ACLED unit-months: {len(ac):,}; events: " + ", ".join(f"{v} {int(ac[v].sum()):,}" for v in OUTCOMES.values()))


def bins_for(m0: int) -> pd.DataFrame:
    """Unit x k table of any-event indicators for 12-month bins around month m0 (m0 itself dropped)."""
    rel = ac.ym - m0
    k = np.where(rel > 0, (rel - 1) // 12, -((-rel - 1) // 12) - 1)
    d = ac.assign(k=k)[(rel != 0) & np.isin(k, KBINS)]
    nmon = d.groupby("k").ym.nunique()
    assert (nmon.reindex(KBINS) == 12).all(), f"incomplete bins for m0={m0}: {nmon.to_dict()}"
    g = d.groupby(["unit", "k"])[list(OUTCOMES.values())].sum()
    out = pd.DataFrame({o: (g[c] > 0).astype(np.int8) for o, c in OUTCOMES.items()}).reset_index()
    return out


BINS = {}
for r in MAP.itertuples():
    m0 = r.start.year * 12 + r.start.month - 1
    BINS[r.stack] = bins_for(m0)

# ── (1) real stacks, long form for Stata ─────────────────────────────────────
parts = []
for r in MAP.itertuples():
    s = st[st["stack"] == r.stack]
    b = BINS[r.stack][BINS[r.stack].unit.isin(s.unit)]
    m = s.merge(b, on="unit", how="inner")
    assert len(m) == len(s) * len(KBINS), f"stack {r.stack}: unbalanced ({len(m)} vs {len(s) * len(KBINS)})"
    m["months_to_post"] = r.months_to_post
    parts.append(m)
L = pd.concat(parts, ignore_index=True)
L["treated"] = (L.cls >= 2).astype(np.int8)
L["felt"] = (L.cls == 1).astype(np.int8)
for c in ["stack", "pool_g", "k", "cls"]:
    L[c] = L[c].astype(int)
L.to_stata(CD / "acled_stack_v3_a3.dta", write_index=False, version=118)
desc = L[L.k == -1].groupby("cls")[list(OUTCOMES)].mean().round(4)
log.info(f"saved acled_stack_v3_a3.dta ({len(L):,} rows); k = -1 means by class:\n{desc.to_string()}")

# ── (2) placebo footprints (rule and estimator of 28_placebo_footprints_v3.py) ─
tr = pd.read_csv(CD / "unit_treat_v3_a3.csv", dtype={"unit": str, "prov2": str, "kab4": str})
tr["unit"] = tr.unit.str.zfill(10)
tr["prov2"] = tr.prov2.str.zfill(2)
ue = pd.read_csv(CD / "unit_episode_mmi_v3_a3.csv", dtype={"unit": str}, parse_dates=["start"])
ue["unit"] = ue.unit.str.zfill(10)
ptot = tr.groupby("prov2").size()
v = ue[ue.cls >= 2]


def prep(row, outcome: str) -> dict:
    """Universe, coordinates and ACLED bin outcomes for one stack (universe rule of 28_)."""
    clean_until = pd.Timestamp(row.clean_until)
    contaminated = set(v[(v.start >= T_START) & (v.start <= clean_until)].unit)
    cls_e = ue[ue.ep == row.stack].set_index("unit").cls
    t = tr[(tr.main_sample == 1) & (~tr.unit.isin(contaminated))].copy()
    t["cls_e"] = t.unit.map(cls_e).fillna(0).astype(int)
    u = t[t.cls_e == 0].reset_index(drop=True)
    Yw = BINS[row.stack].pivot(index="unit", columns="k", values=outcome).reindex(index=u.unit, columns=KBINS)
    Yw = Yw.fillna(0)          # units with no ACLED row in a bin have no event (the panel covers all units)
    return {"stack": row.stack, "n": int(row.n_treated), "island": ISLAND_CODE[row.im_group],
            "kmap": {k: k for k in KBINS}, "waves": KBINS, "u": u, "prov": u.prov2.to_numpy(),
            "isl": u.island.to_numpy(),
            "x": np.radians(u.lon.to_numpy()) * np.cos(np.radians(u.lat.to_numpy().mean())),
            "y": np.radians(u.lat.to_numpy()), "Y": Yw.to_numpy(float)}


def pool_rule(prov_t, n):
    """25b pool/FE rule given the placebo treated provinces (copied from 28_)."""
    cnt = pd.Series(prov_t).value_counts()
    share = cnt / ptot.reindex(cnt.index)
    saturated = bool((share > 0.30).any())
    pool = set(cnt[(cnt >= 20) | (cnt / n >= 0.05)].index)
    return pool, saturated


def estimate(S, treat, members, pool_g):
    """WLS on (pool x treated) x bin cell means (copied from 28_). Returns {k: b}."""
    idx = np.nonzero(members)[0]
    g = pool_g[idx]
    T = treat[idx].astype(int)
    gcodes, ginv = np.unique(g, return_inverse=True)
    cell = ginv * 2 + T
    ncell = len(gcodes) * 2
    cnt = np.bincount(cell, minlength=ncell).astype(float)
    W = len(S["waves"])
    means = np.column_stack([np.bincount(cell, weights=S["Y"][idx, j], minlength=ncell) for j in range(W)])
    cells = np.nonzero(cnt > 0)[0]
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
    """Placebo footprint and its pool (copied from 28_)."""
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


# real shaken units must never enter a placebo universe
for r in MAP.itertuples():
    S0 = prep(r, "any_riot")
    overlap = set(S0["u"].unit) & set(st[(st["stack"] == r.stack) & (st.cls >= 1)].unit)
    assert not overlap, f"stack {r.stack}: {len(overlap)} real shaken/felt units in the placebo universe"

# check: the fast estimator on the REAL stacks (real treat, members, pool_g) for comparison with reghdfe in 90b
real = []
for r in MAP.itertuples():
    s = L[(L["stack"] == r.stack) & (L.cls != 1)]
    for o in OUTCOMES:
        Yw = s.pivot(index="unit", columns="k", values=o)[KBINS]
        meta = s.drop_duplicates("unit").set_index("unit").loc[Yw.index]
        S = {"waves": KBINS, "kmap": {k: k for k in KBINS}, "Y": Yw.to_numpy(float)}
        b = estimate(S, (meta.cls >= 2).to_numpy(), np.ones(len(meta), bool), meta.pool_g.to_numpy())
        real.append({"stack": r.stack, "outcome": o, **{f"b_k{k}".replace("-", "m"): x for k, x in b.items()}})
pd.DataFrame(real).to_csv(CD / "acled_real_fast_v3_a3.csv", index=False)

w = MAP.n_treated.to_numpy(float)
w = w / w.sum()
res, agg = [], []
for o in OUTCOMES:
    stacks = [prep(r, o) for r in MAP.itertuples()]
    rng = np.random.default_rng(SEED)            # same footprints for every outcome
    for d in range(1, N_DRAWS + 1):
        b0 = np.zeros(len(stacks))
        b1 = np.zeros(len(stacks))
        for si, S in enumerate(stacks):
            treat, members, pool_g, fe = draw_stack(S, rng)
            b = estimate(S, treat, members, pool_g)
            b0[si], b1[si] = b[0], b[1]
            res.append({"draw": d, "stack": S["stack"], "outcome": o, "fe": fe,
                        **{f"b_k{k}".replace("-", "m"): x for k, x in b.items()}})
            if d == 1 and o == "any_riot":
                idx = np.nonzero(members)[0]
                lg = pd.DataFrame({"unit": np.repeat(S["u"].unit.to_numpy()[idx], len(KBINS)),
                                   "ptreat": np.repeat(treat[idx].astype(int), len(KBINS)),
                                   "pool_g": np.repeat(pool_g[idx], len(KBINS)),
                                   "k": np.tile(KBINS, len(idx)), "any_riot": S["Y"][idx].ravel()})
                lg.insert(0, "stack", S["stack"])
                lg.to_csv(CD / "acled_placebo_draw1_v3_a3.csv", mode="w" if si == 0 else "a", header=si == 0,
                          index=False)
        agg.append({"draw": d, "outcome": o, "b0_w": float(w @ b0), "b1_w": float(w @ b1)})
    a = pd.DataFrame(agg)
    a = a[a.outcome == o]
    log.info(f"{o}: placebo b0_w mean {a.b0_w.mean():+.5f}, SD {a.b0_w.std():.5f}, 2.5/97.5 pct "
             f"{a.b0_w.quantile(.025):+.5f} / {a.b0_w.quantile(.975):+.5f}; MDE 2.8 x SD = {2.8 * a.b0_w.std():.5f}")

R = pd.DataFrame(res)
A = pd.DataFrame(agg)
R.to_csv(CD / "acled_placebo_null_v3_a3.csv", index=False)
A.to_csv(CD / "acled_placebo_agg_v3_a3.csv", index=False)
log.info(f"placebo FE level shares: {R[R.outcome == 'any_riot'].fe.value_counts(normalize=True).round(3).to_dict()}")

# ── (3) ACLED events inside the PODES recall windows (measure validation) ─────
ac["tm"] = (ac.year.astype(int) - 1960) * 12 + ac.month_num.astype(int) - 1      # Stata %tm, as in podes_windows
rows = []
for wave in [2018, 2021, 2024]:
    wm = window_months(wave)
    d = ac[ac.tm.isin(wm)].groupby("unit")[list(OUTCOMES.values())].sum()
    assert ac[ac.tm.isin(wm)].tm.nunique() == 12, f"wave {wave}: window not complete in ACLED"
    d = d.reindex(units_all, fill_value=0)
    out = pd.DataFrame({"unit": d.index, "year_podes": wave,
                        **{o: (d[c] > 0).astype(np.int8).to_numpy() for o, c in OUTCOMES.items()},
                        **{c: d[c].to_numpy() for c in OUTCOMES.values()}})
    rows.append(out)
V = pd.concat(rows, ignore_index=True)
V.to_csv(CD / "acled_unit_wave_a3.csv", index=False)
log.info(f"saved acled_unit_wave_a3.csv ({len(V):,} rows); share with any event by wave:\n"
         f"{V.groupby('year_podes')[list(OUTCOMES)].mean().round(4).to_string()}")
for f in ["acled_stack_v3_a3.dta", "acled_placebo_null_v3_a3.csv", "acled_placebo_agg_v3_a3.csv",
          "acled_placebo_draw1_v3_a3.csv", "acled_unit_wave_a3.csv", "acled_real_fast_v3_a3.csv"]:
    assert (CD / f).exists(), f
log.info("done")
