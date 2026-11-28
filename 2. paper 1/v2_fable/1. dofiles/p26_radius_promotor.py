"""
p26_radius_promotor.py  (v2_fable; deviation D64, logged in log_deviasi_v3.md before this code)
----------------------
The promotor's exposure index restricted to earthquakes "around" the village (slide "ide exposure": several quake
points around village i since m years before t), for several radii R:
  G_R,it = sum_{k: d_ik <= R, 0 < age_kt <= 15} 2^(-age/6) M_k / max(d_ik, 10 km)^2
  N_R,it = sum_{k: d_ik <= R, 0 < age_kt <= 15} 2^(-age/6)               (how many quakes, time-weighted)
R = 25, 50, 75, 100, 150, 200 km and no limit. ComCat M >= 5 since 1990. No MMI threshold.
Per R on panel B11 (main; B08, B05 for the static model):
  (a) static TWFE of y on G_R/SD, unit + wave (N) and unit + province x wave (P) effects, kabupaten clusters;
  (b) (a) with 15 pre-period characteristics (13 of 2005 and the mass-fight report of 2005 and 2008) x wave;
  (c) N_R/SD alone, and N_R and G_R together (N spec);
  (d) distributed lag on the new component of G_R (quakes since the previous enumeration): lead F1 (quakes after
      the enumeration; placebo), L0, L1, L2, on waves 2011-2021 (N spec);
  (e) randomization inference over 2,000 S3 draws (sequence start dates permuted within Slab2 zone; seed 20261208)
      for (a) N and the placebo F1: recentred estimate and two-sided p.
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p04_ide3_krb_B{05,08,11}.dta, d24_kovariat2005_v3.dta,
        p18_twfe_promotor.csv (check: no limit = p18 version 1990)}
Output: 5. output/tables/p26_radius_promotor.csv; 2. log/p26_radius_promotor.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p26_radius_promotor.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p26_radius_promotor")
NDRAW, SEED = 2000, 20261208
RADII = [25, 50, 75, 100, 150, 200, None]
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
NW = len(WAVES)

# panels
SETS = {}
for s in ("B11", "B08", "B05"):
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{s}.dta", columns=["uid", "wave", "prov", "kabn", "y"])
    Yw = S.pivot(index="uid", columns="wave", values="y")
    Yw = Yw[Yw.notna().all(axis=1)]
    U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
    SETS[s] = dict(uid=Yw.index.to_numpy(), Y=Yw.to_numpy(float), prov=U1.prov.to_numpy(), kab=U1.kabn.to_numpy(),
                   cols=[WAVES.index(w) for w in Yw.columns])
units = SETS["B05"]["uid"]
units = np.union1d(units, SETS["B11"]["uid"])
rows = pd.Index(UID).get_indexer(units)
assert (rows >= 0).all()
upos = pd.Index(units)

# pre-period characteristics for (b)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV]
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05[B05.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y")
X["k05"], X["k08"] = pre[2005], pre[2008]

# sparse kernels per radius (and dense for no limit)
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
KD = np.empty((len(units), len(tq)), np.float32)
KR = {}
parts = {R: ([], [], []) for R in RADII if R}
for i0 in range(0, len(units), 2000):
    sl = slice(i0, min(i0 + 2000, len(units)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    kc = mag[None, :] / np.maximum(d, 10.0) ** 2
    KD[sl] = kc.astype(np.float32)
    for R in parts:
        ii, jj = np.nonzero(d <= R)
        parts[R][0].append(ii + i0), parts[R][1].append(jj), parts[R][2].append(kc[ii, jj])
for R, (a, b, c) in parts.items():
    KR[R] = sparse.csr_matrix((np.concatenate(c), (np.concatenate(a), np.concatenate(b))), shape=KD.shape)
    log.info(f"R = {R} km: unit-quake pairs {KR[R].nnz:,}")
KN = {}
for R in KR:
    KN[R] = KR[R].copy()
    KN[R].data = np.ones_like(KN[R].data)


def weights(t: np.ndarray) -> np.ndarray:
    """Quake x (total G, new, count N) x waves."""
    W = np.zeros((len(t), 3 * NW), np.float32)
    for c in range(NW):
        age = (EN[c] - t) / 365.25
        ok = (age > 0) & (age <= 15)
        g = np.where(ok, 2.0 ** (-np.where(ok, age, 0.0) / 6), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        W[:, c] = g
        W[:, NW + c] = np.where(ok & (t > prev), g, 0.0)
        W[:, 2 * NW + c] = g
    return W


def exposures(t: np.ndarray) -> dict:
    W = weights(t)
    out = {}
    for R in RADII:
        if R is None:
            M = (KD @ W[:, :2 * NW]).astype(float)
            out[R] = (M[:, :NW], M[:, NW:2 * NW], None)
        else:
            G = np.asarray(KR[R] @ W[:, :2 * NW], float)
            Nc = np.asarray(KN[R] @ W[:, 2 * NW:], float)
            out[R] = (G[:, :NW], G[:, NW:], Nc)
    return out


def demean(A: np.ndarray, prov: np.ndarray, fe: str) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    if fe == "N":
        return Ai - Ai.mean(0, keepdims=True)
    out = np.empty_like(Ai)
    for p in np.unique(prov):
        m = prov == p
        out[m] = Ai[m] - Ai[m].mean(0, keepdims=True)
    return out


def ols_cl(yt: np.ndarray, regs: list, cl: np.ndarray, extra: np.ndarray | None = None):
    """OLS of demeaned y on demeaned regressors (and demeaned extra controls); cluster-robust SE for regs."""
    A = np.column_stack([r.ravel() for r in regs] + ([extra] if extra is not None else []))
    b = np.linalg.lstsq(A, yt.ravel(), rcond=None)[0]
    e = yt.ravel() - A @ b
    g = np.repeat(cl, yt.shape[1])
    XtX_inv = np.linalg.pinv(A.T @ A)
    S_ = np.zeros((A.shape[1], A.shape[1]))
    for c in np.unique(g):
        m = g == c
        v = A[m].T @ e[m]
        S_ += np.outer(v, v)
    G = len(np.unique(g))
    V = XtX_inv @ S_ @ XtX_inv * G / (G - 1)
    k = len(regs)
    return b[:k], np.sqrt(np.diag(V)[:k]), G


E0 = exposures(tq)
# check: no limit equals p18 version 1990 (B11, N, static)
P18 = pd.read_csv(K.TAB / "p18_twfe_promotor.csv")
rows_out = []
SD = {}
for s, P in SETS.items():
    r = upos.get_indexer(P["uid"])
    Xs = X.reindex(P["uid"])
    okx = Xs.notna().all(axis=1).to_numpy()
    for R in RADII:
        G, Bn, Nc = (a[r][:, P["cols"]] if a is not None else None for a in E0[R])
        sdG = G.std(ddof=1)
        SD[(s, R)] = sdG
        rec = dict(set=s, radius="tanpa batas" if R is None else R, pct_tanpa_gempa=100 * float((G == 0).mean()),
                   sd_G=sdG)
        for fe in ("N", "P"):
            yt = demean(P["Y"], P["prov"], fe)
            b, se, nG = ols_cl(yt, [demean(G / sdG, P["prov"], fe)], P["kab"])
            tq_ = stats.t.ppf(0.975, nG - 1)
            rec[f"b_{fe}"], rec[f"lo_{fe}"], rec[f"hi_{fe}"] = b[0], b[0] - tq_ * se[0], b[0] + tq_ * se[0]
            # (b) with characteristics x wave, on units with all characteristics
            Yk, Gk, pk = P["Y"][okx], (G / sdG)[okx], P["prov"][okx]
            ctrl = []
            for c_ in Xs.columns:
                xv = Xs.loc[okx, c_].to_numpy()
                for w in range(1, Yk.shape[1]):
                    m = np.zeros_like(Yk)
                    m[:, w] = xv
                    ctrl.append(demean(m, pk, fe).ravel())
            b2, se2, nG2 = ols_cl(demean(Yk, pk, fe), [demean(Gk, pk, fe)], P["kab"][okx], np.column_stack(ctrl))
            tq2 = stats.t.ppf(0.975, nG2 - 1)
            rec[f"bX_{fe}"], rec[f"loX_{fe}"], rec[f"hiX_{fe}"] = b2[0], b2[0] - tq2 * se2[0], b2[0] + tq2 * se2[0]
        if s == "B11":
            yt = demean(P["Y"], P["prov"], "N")
            if Nc is not None:
                sdN = Nc.std(ddof=1)
                b, se, nG = ols_cl(yt, [demean(Nc / sdN, P["prov"], "N")], P["kab"])
                rec["b_frekuensi"], rec["se_frekuensi"] = b[0], se[0]
                b, se, nG = ols_cl(yt, [demean(Nc / sdN, P["prov"], "N"), demean(G / sdG, P["prov"], "N")], P["kab"])
                rec["b_frek_bersama"], rec["se_frek_bersama"], rec["b_G_bersama"], rec["se_G_bersama"] = b[0], se[0], b[1], se[1]
            # (d) distributed lag on the new component
            Bfull = E0[R][1][r]
            sdB = Bfull[:, P["cols"]].std(ddof=1)
            wv = list(range(2, NW - 1))
            yc = P["Y"][:, [P["cols"].index(c) for c in wv]]
            regs = [Bfull[:, [c + 1 for c in wv]] / sdB, Bfull[:, wv] / sdB, Bfull[:, [c - 1 for c in wv]] / sdB,
                    Bfull[:, [c - 2 for c in wv]] / sdB]
            b, se, nG = ols_cl(demean(yc, P["prov"], "N"), [demean(x, P["prov"], "N") for x in regs], P["kab"])
            tq_ = stats.t.ppf(0.975, nG - 1)
            for k, nm in enumerate(("F1", "L0", "L1", "L2")):
                rec[f"dl_{nm}"], rec[f"dl_{nm}_lo"], rec[f"dl_{nm}_hi"] = b[k], b[k] - tq_ * se[k], b[k] + tq_ * se[k]
            SD[("B11b", R)] = sdB
        rows_out.append(rec)
R0 = pd.DataFrame(rows_out)
chk = R0[(R0.set == "B11") & (R0.radius == "tanpa batas")].b_N.iloc[0]
ref = P18[(P18.set == "B11") & (P18.versi == 1990) & (P18.spek == "N") & (P18.koef == "statis")].b.iloc[0]
log.info(f"check: no-limit static B11 N {chk:.6f} vs p18 {ref:.6f}")
assert abs(chk - ref) < 1e-3

# (e) randomization inference, B11, N: static and placebo F1
P = SETS["B11"]
r = upos.get_indexer(P["uid"])
yt = demean(P["Y"], P["prov"], "N")
wv = list(range(2, NW - 1))
yc = demean(P["Y"][:, [P["cols"].index(c) for c in wv]], P["prov"], "N")


def ri_stats(E: dict) -> dict:
    out = {}
    for R in RADII:
        G = E[R][0][r][:, P["cols"]] / SD[("B11", R)]
        x = demean(G, P["prov"], "N")
        out[(R, "statis")] = float((yt * x).sum() / (x * x).sum())
        Bf = E[R][1][r] / SD[("B11b", R)]
        regs = [demean(Bf[:, [c + 1 for c in wv]], P["prov"], "N"), demean(Bf[:, wv], P["prov"], "N"),
                demean(Bf[:, [c - 1 for c in wv]], P["prov"], "N"), demean(Bf[:, [c - 2 for c in wv]], P["prov"], "N")]
        A = np.column_stack([q.ravel() for q in regs])
        out[(R, "F1")] = float(np.linalg.lstsq(A, yc.ravel(), rcond=None)[0][0])
    return out


obs = ri_stats(E0)
heads = np.unique(seq)
head_zone = zones[heads]
offset = tq - tq[seq]
pos_of_head = {hh: n for n, hh in enumerate(heads)}
member_head = np.array([pos_of_head[hh] for hh in seq])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}
rng = np.random.default_rng(SEED)
draws = []
for b in range(NDRAW):
    hs = tq[heads].copy()
    for idx in head_by_zone.values():
        hs[idx] = tq[heads][rng.permutation(idx)]
    draws.append(ri_stats(exposures(hs[member_head] + offset)))
    if (b + 1) % 250 == 0:
        log.info(f"  {b + 1}/{NDRAW} draws")
Dd = pd.DataFrame(draws)
add = []
for R in RADII:
    for k in ("statis", "F1"):
        d = Dd[(R, k)].to_numpy()
        m = d.mean()
        add.append(dict(radius="tanpa batas" if R is None else R, koef=k, ri_rata_tarikan=m, ri_rekentering=obs[(R, k)] - m,
                        ri_sd=d.std(ddof=1), ri_p=float((np.abs(d - m) >= abs(obs[(R, k)] - m) - 1e-15).mean())))
A = pd.DataFrame(add)
out = R0.copy()
for k in ("statis", "F1"):
    sub = A[A.koef == k].drop(columns="koef").rename(columns=lambda c: f"{c}_{k}" if c != "radius" else c)
    out = out.merge(sub, on="radius", how="left")
out.loc[out.set != "B11", [c for c in out.columns if c.startswith("ri_")]] = np.nan
out.to_csv(K.TAB / "p26_radius_promotor.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 60):
    log.info("results by radius:\n" + out.round(3).to_string(index=False))
log.info("# done")
