"""
p16_bh_v41.py  (v2_fable; deviation D53, logged in log_deviasi_v3.md before this code;
                plan quality_reports/plans/2026-11-17_paparan_v41_bh.md)
-------------
Effect of earthquake exposure v4.1 on mass-fight reporting with the design of Borusyak and Hull (2023).
  y_it = alpha_i + lambda_{prov x wave} + beta (Gempa_it - mu_it) + e_it,  beta reported per 0.1 g.
Gempa_it = sum over quakes 0 < age <= 15 y of 2^(-age/6) PGA_ik 1{MMI_ik >= V} (p14/p15). mu_it = mean over the
S3 assignment scheme (sequence start dates permuted within tectonic zone, within-sequence offsets kept); the first
2,000 draws reuse p14's seed, so mu reproduces p14 exactly (checked). Randomization inference uses a second, independent
set of 2,000 S3 draws.
Dynamic split relative to the enumeration of wave t: BARU = quakes since the previous enumeration (discounted as in
Gempa), LAMA = Gempa - BARU, DEPAN = quakes after the enumeration of t up to that of t+1 (weight 1; placebo; the
last wave has no DEPAN and leaves the dynamic regression); each recentred on its own S3 expectation.
Panels (p04): B11 main (2011-2024), B05 and B08 sensitivity; balanced units; units with a missing outcome dropped.
With a balanced panel and units nested in provinces, residualizing on unit and province x wave effects is the
within-province two-way demeaning x_it - xbar_i - xbar_{p,t} + xbar_p (exact).
Inference: RI p-values (two-sided, |b - mean_draws| >= |b_obs - mean_draws|); 95% interval for beta by inverting
the constant-effect test y - b0 Gempa over a grid; kabupaten-clustered SEs as description.
Balance (D1): 13 characteristics of 2005 (standardized) on the unit mean of recentred exposure, province effects,
RI per characteristic and a joint statistic (sum of squared draw-standardized coefficients).
Sensitivity: wave effects only; schemes S1 and S2 (mu from p14, 2,000 RI draws each); no recentring; mu as control.
Input : 4. cleandata/{p15_kernel_v41.npz, p14_paparan_v41.parquet, p04_ide3_krb_B{05,08,11}.dta,
        d24_kovariat2005_v3.dta}
Output: 5. output/tables/{p16_bh_v41.csv, p16_keseimbangan_v41.csv, p16_inversi_v41.csv}; 2. log/p16_bh_v41.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p16_bh_v41.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p16_bh_v41")
NDRAW = 2000
SEED_MU = {"S1": 20261116, "S2": 20261117, "S3": 20261118}     # p14: 20261116 + k for S1, S2, S3
SEED_RI = {"S1": 20261201, "S2": 20261202, "S3": 20261203}
SCALE = 0.1                                                     # beta per 0.1 g
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

Z = np.load(K.CLEAN / "p15_kernel_v41.npz", allow_pickle=True)
KP = sparse.csr_matrix((Z["data"], Z["indices"], Z["indptr"]), shape=tuple(Z["shape"]))
UID = Z["uid"]
t_obs = Z["t_days"]
zones, seq = Z["zone"], Z["seq"]
EN = Z["enum_days"]
WAVES = list(Z["waves"])
NW = len(WAVES)
log.info(f"kernel {KP.shape[0]:,} units x {KP.shape[1]:,} quakes, {KP.nnz:,} pairs; waves {WAVES}")

# ── assignment schemes (as p14) ──────────────────────────────────────────────────────────────────────────────
zone_idx = {z: np.flatnonzero(zones == z) for z in np.unique(zones)}
heads = np.unique(seq)
head_zone = zones[heads]
offset = t_obs - t_obs[seq]
pos_of_head = {h: n for n, h in enumerate(heads)}
member_head = np.array([pos_of_head[h] for h in seq])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}


def draw(scheme: str, rng: np.random.Generator) -> np.ndarray:
    if scheme == "S1":
        return rng.permutation(t_obs)
    t = t_obs.copy()
    if scheme == "S2":
        for idx in zone_idx.values():
            t[idx] = t_obs[rng.permutation(idx)]
        return t
    hstart = t_obs[heads].copy()
    for idx in head_by_zone.values():
        hstart[idx] = t_obs[heads][rng.permutation(idx)]
    return hstart[member_head] + offset


def weights(t: np.ndarray) -> np.ndarray:
    """Quake x (4 components x NW waves): GEMPA, BARU, LAMA, DEPAN."""
    W = np.zeros((len(t), 4 * NW))
    for c in range(NW):
        age = (EN[c] - t) / 365.25
        ok = (age > 0) & (age <= 15)
        g = np.where(ok, 2.0 ** (-np.where(ok, age, 0) / 6), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        new = np.where(ok & (t > prev), g, 0.0)
        W[:, c] = g
        W[:, NW + c] = new
        W[:, 2 * NW + c] = g - new
        if c < NW - 1:
            W[:, 3 * NW + c] = ((t > EN[c]) & (t <= EN[c + 1])).astype(float)
        else:
            W[:, 3 * NW + c] = np.nan
    return W


def exposure(t: np.ndarray) -> np.ndarray:
    W = weights(t)
    out = np.asarray(KP @ np.nan_to_num(W))
    out[:, 3 * NW + NW - 1] = np.nan
    return out.reshape(len(UID), 4, NW)


EOBS = exposure(t_obs)
P14 = pd.read_parquet(K.CLEAN / "p14_paparan_v41.parquet")
p14w = {c: P14.pivot(index="uid", columns="wave", values=c).reindex(index=UID, columns=WAVES).to_numpy()
        for c in ("Gempa", "mu_S1", "mu_S2", "mu_S3")}
assert np.nanmax(np.abs(p14w["Gempa"] - EOBS[:, 0, :])) < 1e-12
log.info("check: Gempa from the saved kernel equals p14")

MU, RI = {}, {}
for sch in ("S3", "S1", "S2"):
    rng = np.random.default_rng(SEED_MU[sch])
    acc = np.zeros_like(EOBS)
    for _ in range(NDRAW):
        acc += exposure(draw(sch, rng))
    MU[sch] = acc / NDRAW
    d = np.nanmax(np.abs(MU[sch][:, 0, :] - p14w[f"mu_{sch}"]))
    log.info(f"{sch}: mu of Gempa vs p14 max abs diff {d:.2e}")
    assert d < 1e-10
log.info("check: mu reproduces p14 for S1, S2, S3")


# ── panels ───────────────────────────────────────────────────────────────────────────────────────────────────
def panel(name: str):
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{name}.dta", columns=["uid", "wave", "prov", "kabn", "y"])
    waves = sorted(S.wave.unique())
    Yw = S.pivot(index="uid", columns="wave", values="y").reindex(columns=waves)
    keep = Yw.notna().all(1)
    Yw = Yw[keep]
    U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
    rows = pd.Index(UID).get_indexer(Yw.index)
    assert (rows >= 0).all()
    cols = [WAVES.index(w) for w in waves]
    log.info(f"{name}: waves {waves}; units {len(Yw):,} (dropped for missing outcome {int((~keep).sum())})")
    return dict(Y=Yw.to_numpy(float), rows=rows, cols=cols, prov=U1.prov.to_numpy(), kab=U1.kabn.to_numpy(),
                uid=Yw.index.to_numpy(), waves=waves)


def demean(X: np.ndarray, prov: np.ndarray, fe: str) -> np.ndarray:
    """Residualize unit x wave arrays (last axis = wave) on unit and province x wave (or wave) effects."""
    Xi = X - X.mean(-1, keepdims=True)
    if fe == "wave":
        return Xi - Xi.mean(0, keepdims=True)
    out = np.empty_like(Xi)
    for p in np.unique(prov):
        m = prov == p
        out[m] = Xi[m] - Xi[m].mean(0, keepdims=True)
    return out


def ols(yt: np.ndarray, Xt: list[np.ndarray]) -> np.ndarray:
    A = np.column_stack([x.ravel() for x in Xt])
    return np.linalg.lstsq(A, yt.ravel(), rcond=None)[0]


def cluster_se(yt, Xt, cl):
    A = np.column_stack([x.ravel() for x in Xt])
    b = np.linalg.lstsq(A, yt.ravel(), rcond=None)[0]
    e = yt.ravel() - A @ b
    g = np.repeat(cl, yt.shape[1])
    Ainv = np.linalg.pinv(A.T @ A)
    meat = np.zeros((A.shape[1], A.shape[1]))
    for c in np.unique(g):
        m = g == c
        s = A[m].T @ e[m]
        meat += np.outer(s, s)
    G_ = len(np.unique(g))
    V = Ainv @ meat @ Ainv * G_ / (G_ - 1)
    return b, np.sqrt(np.diag(V))


PAN = {nm: panel(nm) for nm in ("B11", "B05", "B08")}
SPECS = []  # (label, panel, scheme, fe, kind)
SPECS += [("main", "B11", "S3", "provwave", "rc"), ("dyn", "B11", "S3", "provwave", "dyn"),
          ("fe_wave", "B11", "S3", "wave", "rc"), ("S1", "B11", "S1", "provwave", "rc"),
          ("S2", "B11", "S2", "provwave", "rc"), ("B05", "B05", "S3", "provwave", "rc"),
          ("B08", "B08", "S3", "provwave", "rc"), ("dyn_B05", "B05", "S3", "provwave", "dyn")]


def design(E: np.ndarray, sch: str, P: dict, fe: str, kind: str):
    """Regressors (demeaned) for a spec, from exposure array E (units x 4 x NW) restricted to the panel."""
    sub = E[P["rows"]][:, :, P["cols"]]
    mu = MU[sch][P["rows"]][:, :, P["cols"]]
    if kind == "rc":
        return [demean(sub[:, 0] - mu[:, 0], P["prov"], fe)], slice(None)
    k = slice(0, len(P["cols"]) - 1) if np.isnan(sub[:, 3]).any() else slice(None)
    X = [demean((sub[:, j] - mu[:, j])[:, k], P["prov"], fe) for j in (1, 2, 3)]
    return X, k


rows_out, inv_rows = [], []
for lab, pn, sch, fe, kind in SPECS:
    P = PAN[pn]
    Xo, k = design(EOBS, sch, P, fe, kind)
    Yt = demean(P["Y"][:, k], P["prov"], fe)
    b_obs, se = cluster_se(Yt, Xo, P["kab"])
    rng = np.random.default_rng(SEED_RI[sch] + 10 * [sp[0] for sp in SPECS].index(lab))
    bs, Ab, Bb, Cb = [], [], [], []
    Graw = demean(EOBS[P["rows"]][:, 0][:, P["cols"]][:, k], P["prov"], fe) if kind == "rc" else None
    for _ in range(NDRAW):
        Xb, _k = design(exposure(draw(sch, rng)), sch, P, fe, kind)
        bs.append(ols(Yt, Xb))
        if kind == "rc":
            x = Xb[0]
            Ab.append(float((Yt * x).sum()))
            Bb.append(float((Graw * x).sum()))
            Cb.append(float((x * x).sum()))
    bs = np.array(bs)
    names = ["Gempa*"] if kind == "rc" else ["BARU*", "LAMA*", "DEPAN*"]
    for j, nm in enumerate(names):
        m = bs[:, j].mean()
        p = float((np.abs(bs[:, j] - m) >= abs(b_obs[j] - m) - 1e-15).mean())
        rows_out.append(dict(spesifikasi=lab, panel=pn, skema=sch, fe=fe, regresor=nm, b=SCALE * b_obs[j],
                             se_klaster=SCALE * se[j], rata_tarikan=SCALE * m, sd_tarikan=SCALE * bs[:, j].std(ddof=1),
                             p_ri=p, n_satuan=len(P["uid"]), n_gelombang=Yt.shape[1]))
    if kind == "rc":
        x = Xo[0]
        A0, B0, C0 = float((Yt * x).sum()), float((Graw * x).sum()), float((x * x).sum())
        Ab, Bb, Cb = map(np.array, (Ab, Bb, Cb))
        grid = np.linspace(-150, 150, 6001)                      # pp per g
        acc = []
        for b0 in grid:
            tobs = (A0 - b0 * B0) / C0
            tb = (Ab - b0 * Bb) / Cb
            mm = tb.mean()
            acc.append(float((np.abs(tb - mm) >= abs(tobs - mm) - 1e-15).mean()))
        acc = np.array(acc)
        inside = grid[acc >= 0.05]
        lo, hi = (SCALE * inside.min(), SCALE * inside.max()) if len(inside) else (np.nan, np.nan)
        rows_out[-1].update(lo_inversi=lo, hi_inversi=hi, batas_kisi=bool(len(inside) and
                                                                         (inside.min() <= grid[0] or inside.max() >= grid[-1])))
        inv_rows += [dict(spesifikasi=lab, b0=SCALE * g, p=a) for g, a in zip(grid, acc)]
    log.info(f"{lab}: " + "; ".join(f"{r['regresor']} {r['b']:.3f} (RI p {r['p_ri']:.3f}, cluster SE {r['se_klaster']:.3f})"
                                     for r in rows_out if r["spesifikasi"] == lab))

# no recentring and mu as control (OLS, clustered SE; descriptive)
P = PAN["B11"]
sub = EOBS[P["rows"]][:, 0][:, P["cols"]]
mu = MU["S3"][P["rows"]][:, 0][:, P["cols"]]
Yt = demean(P["Y"], P["prov"], "provwave")
for lab, Xt in (("tanpa_rekentering", [demean(sub, P["prov"], "provwave")]),
                ("mu_kontrol", [demean(sub, P["prov"], "provwave"), demean(mu, P["prov"], "provwave")])):
    b, se = cluster_se(Yt, Xt, P["kab"])
    rows_out.append(dict(spesifikasi=lab, panel="B11", skema="S3", fe="provwave", regresor="Gempa", b=SCALE * b[0],
                         se_klaster=SCALE * se[0], n_satuan=len(P["uid"]), n_gelombang=Yt.shape[1]))
R = pd.DataFrame(rows_out)
R.to_csv(K.TAB / "p16_bh_v41.csv", index=False)
pd.DataFrame(inv_rows).to_csv(K.TAB / "p16_inversi_v41.csv", index=False)
with pd.option_context("display.width", 220, "display.max_columns", 30):
    log.info("estimates (pp per 0.1 g):\n" + R.round(4).to_string(index=False))

# ── balance (D1) ─────────────────────────────────────────────────────────────────────────────────────────────
X5 = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV].reindex(P["uid"])
okx = X5.notna().all(1).to_numpy()
Xs = ((X5 - X5.mean()) / X5.std(ddof=1)).to_numpy()[okx]
provx = P["prov"][okx]
log.info(f"balance: units with all 2005 characteristics {int(okx.sum()):,} of {len(okx):,}")


def bal_stat(E: np.ndarray) -> np.ndarray:
    xb = (E[P["rows"]][:, 0][:, P["cols"]] - MU["S3"][P["rows"]][:, 0][:, P["cols"]]).mean(1)[okx]
    xb = xb - pd.Series(xb).groupby(provx).transform("mean").to_numpy()
    Xd = Xs - pd.DataFrame(Xs).groupby(provx).transform("mean").to_numpy()
    return (Xd * xb[:, None]).sum(0) / (xb * xb).sum()


bo = bal_stat(EOBS)
rng = np.random.default_rng(20261204)
BB = np.array([bal_stat(exposure(draw("S3", rng))) for _ in range(NDRAW)])
mB, sB = BB.mean(0), BB.std(0, ddof=1)
pk = ((np.abs(BB - mB) >= np.abs(bo - mB) - 1e-15).mean(0))
Jo = float((((bo - mB) / sB) ** 2).sum())
Jb = (((BB - mB) / sB) ** 2).sum(1)
pj = float((Jb >= Jo - 1e-12).mean())
Bal = pd.DataFrame({"kovariat": COV, "koef_sd_per_g": bo, "rata_tarikan": mB, "sd_tarikan": sB, "p_ri": pk})
Bal.loc[len(Bal)] = dict(kovariat="GABUNGAN", koef_sd_per_g=Jo, p_ri=pj)
Bal.to_csv(K.TAB / "p16_keseimbangan_v41.csv", index=False)
log.info("balance of 2005 characteristics on recentred exposure (SD per g; RI):\n" + Bal.round(4).to_string(index=False))
log.info("# done")
