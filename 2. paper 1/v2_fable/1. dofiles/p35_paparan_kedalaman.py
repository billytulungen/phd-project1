"""
p35_paparan_kedalaman.py  (v2_fable; deviation D74, logged before this code)
------------------------
Depth-aware exposure inside the promotor's structure (sum over quakes, monthly accumulation, theta = ln2/72,
m = 180 months), with the term Richter/d^2 replaced by the predicted shaking at the village:
  (a) v41 : PGA_ik * 1{MMI_hat_ik >= V}, Zhao et al. (2006): rupture distance (ps2ff) or hypocentral distance for
            intraslab, focal-depth term, tectonic regime (STREC/Slab2), Vs30 (p14/p17 kernel, units x catalogue quakes);
  (b) mmi : max(0, MMI_ik - 5) from USGS ShakeMap (p17 columns; continuous age 2^(-age/6); BH recentring with mu
            only, no randomization inference).
Same specifications as the promotor report (D73): static TWFE per SD (B11, B08, B05; N, P), with 2005
characteristics x wave, distributed lag on the new component (F1 placebo, L0, L1, L2), kabupaten clusters;
randomization inference for (a) over 2,000 S3 histories (seed 20261211).
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p17_perlakuan_tiga_v4.parquet, p04_ide3_krb_B{05,08,11}.dta,
        d24_kovariat2005_v3.dta}
Output: 5. output/tables/p35_paparan_kedalaman.csv, p35_ri.csv; 2. log/p35_paparan_kedalaman.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p35_paparan_kedalaman")
NDRAW, SEED = 2000, 20261211
BLEN, M_BLK, THETA = 30.4375, 180, np.log(2) / 72
TQ16 = stats.t.ppf(0.975, 16)
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq = Z["uid"], Z["tq"], Z["zone"], Z["seq"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
KP = sparse.csr_matrix((Z["pga_data"], Z["pga_indices"], Z["pga_indptr"]), shape=(int(Z["nu"]), int(Z["nq"])))

SETS = {}
for s in ("B11", "B08", "B05"):
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{s}.dta", columns=["uid", "wave", "prov", "kabn", "y"])
    Yw = S.pivot(index="uid", columns="wave", values="y")
    Yw = Yw[Yw.notna().all(axis=1)]
    U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
    SETS[s] = dict(uid=Yw.index.to_numpy(), Y=Yw.to_numpy(float), prov=U1.prov.to_numpy(), kab=U1.kabn.to_numpy(),
                   cols=[WAVES.index(w) for w in Yw.columns])
upos = pd.Index(UID)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV]
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05[B05.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y")
X["k05"], X["k08"] = pre[2005], pre[2008]


def weights(t: np.ndarray) -> np.ndarray:
    W = np.zeros((len(t), 2 * NW))
    for c in range(NW):
        days = EN[c] - t
        a = np.floor(days / BLEN)
        ok = (days > 0) & (a <= M_BLK)
        g = np.where(ok, np.exp(-THETA * np.where(ok, a, 0.0)), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        W[:, c] = g
        W[:, NW + c] = np.where(t > prev, g, 0.0)
    return W


def demean(A, prov, fe):
    Ai = A - A.mean(-1, keepdims=True)
    if fe == "N":
        return Ai - Ai.mean(0, keepdims=True)
    out = np.empty_like(Ai)
    for p in np.unique(prov):
        m = prov == p
        out[m] = Ai[m] - Ai[m].mean(0, keepdims=True)
    return out


def ols_cl(yt, regs, cl, extra=None):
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
    return b[:len(regs)], np.sqrt(np.diag(V)[:len(regs)]), G


WV = list(range(2, NW - 1))


def dl_regs(Bf):
    return [Bf[:, [c + 1 for c in WV]], Bf[:, WV], Bf[:, [c - 1 for c in WV]], Bf[:, [c - 2 for c in WV]]]


# exposures: (a) v41 monthly from the kernel; (b) ShakeMap MMI from p17 columns (all waves)
A0 = np.asarray(KP @ weights(tq))
EXP = {"v41": (A0[:, :NW], A0[:, NW:])}
P17 = pd.read_parquet(K.CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "mmi", "mmi_baru", "mu_mmi"])
piv = {c: P17.pivot(index="uid", columns="wave", values=c).reindex(index=UID, columns=WAVES).to_numpy(float)
       for c in ("mmi", "mmi_baru", "mu_mmi")}
EXP["mmi"] = (piv["mmi"], piv["mmi_baru"])
rows, SD = [], {}
for s, P in SETS.items():
    r = upos.get_indexer(P["uid"])
    assert (r >= 0).all()
    Xs = X.reindex(P["uid"])
    okx = Xs.notna().all(axis=1).to_numpy()
    yb = P["Y"].mean()
    for v, (G, B) in EXP.items():
        g = G[r][:, P["cols"]]
        sdG, sdB = g.std(ddof=1), B[r][:, P["cols"]].std(ddof=1)
        SD[(s, v)] = (sdG, sdB)
        rows.append(dict(set=s, varian=v, koef="deskripsi", pct_nol=100 * float((g == 0).mean()), sd=sdG,
                         maks_per_median_pos=float(g.max() / np.median(g[g > 0]))))
        for fe in ("N", "P"):
            yt = demean(P["Y"], P["prov"], fe)
            regs = {"statis": [g / sdG]}
            if v == "mmi":
                regs["rekentering_bh"] = [(g - piv["mu_mmi"][r][:, P["cols"]]) / sdG]
            for k_, rg in regs.items():
                b, se, n_ = ols_cl(yt, [demean(x, P["prov"], fe) for x in rg], P["kab"])
                t_ = stats.t.ppf(0.975, n_ - 1)
                rows.append(dict(set=s, varian=v, spek=fe, koef=k_, b=b[0], se=se[0], lo=b[0] - t_ * se[0],
                                 hi=b[0] + t_ * se[0], pct_dasar=100 * b[0] / yb, rerata_y=yb))
            Yk, gk, pk = P["Y"][okx], (g / sdG)[okx], P["prov"][okx]
            ctrl = []
            for c_ in Xs.columns:
                xv = Xs.loc[okx, c_].to_numpy()
                for w in range(1, Yk.shape[1]):
                    mm = np.zeros_like(Yk)
                    mm[:, w] = xv
                    ctrl.append(demean(mm, pk, fe).ravel())
            b, se, n_ = ols_cl(demean(Yk, pk, fe), [demean(gk, pk, fe)], P["kab"][okx], np.column_stack(ctrl))
            t_ = stats.t.ppf(0.975, n_ - 1)
            rows.append(dict(set=s, varian=v, spek=fe, koef="statis_X", b=b[0], se=se[0], lo=b[0] - t_ * se[0],
                             hi=b[0] + t_ * se[0], pct_dasar=100 * b[0] / yb, rerata_y=yb))
            if all(c in P["cols"] for c in WV):
                Bf = B[r] / sdB
                yc = P["Y"][:, [P["cols"].index(c) for c in WV]]
                b, se, n_ = ols_cl(demean(yc, P["prov"], fe), [demean(x, P["prov"], fe) for x in dl_regs(Bf)], P["kab"])
                for k, nm in enumerate(("F1", "L0", "L1", "L2")):
                    rows.append(dict(set=s, varian=v, spek=fe, koef=nm, b=b[k], se=se[k], lo=b[k] - t_ * se[k],
                                     hi=b[k] + t_ * se[k], pct_dasar=100 * b[k] / yb, rerata_y=yb))
R = pd.DataFrame(rows)
with pd.option_context("display.width", 220, "display.max_rows", 200):
    log.info("TWFE (per SD):\n" + R.round(4).to_string(index=False))


def ri_stats(G, B):
    out = {}
    for s, P in SETS.items():
        r = upos.get_indexer(P["uid"])
        g = G[r][:, P["cols"]] / SD[(s, "v41")][0]
        for fe in ("N", "P"):
            yt, x = demean(P["Y"], P["prov"], fe), demean(g, P["prov"], fe)
            out[(s, fe, "statis")] = float((yt * x).sum() / (x * x).sum())
            if s == "B11":
                Bf = B[r] / SD[(s, "v41")][1]
                yc = demean(P["Y"][:, [P["cols"].index(c) for c in WV]], P["prov"], fe)
                A = np.column_stack([demean(q, P["prov"], fe).ravel() for q in dl_regs(Bf)])
                out[(s, fe, "F1")] = float(np.linalg.lstsq(A, yc.ravel(), rcond=None)[0][0])
    return out


obs = ri_stats(*EXP["v41"])
heads = np.unique(seq)
head_zone = zones[heads]
offset = tq - tq[seq]
pos_of_head = {hh: n for n, hh in enumerate(heads)}
member_head = np.array([pos_of_head[hh] for hh in seq])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}
rng = np.random.default_rng(SEED)
draws = []
for bb in range(NDRAW):
    hs = tq[heads].copy()
    for idx in head_by_zone.values():
        hs[idx] = tq[heads][rng.permutation(idx)]
    A = np.asarray(KP @ weights(hs[member_head] + offset))
    draws.append(ri_stats(A[:, :NW], A[:, NW:]))
    if (bb + 1) % 250 == 0:
        log.info(f"  {bb + 1}/{NDRAW} draws")
Dd = pd.DataFrame(draws)
RI = []
for key, v in obs.items():
    d = Dd[key].to_numpy()
    m, sd = d.mean(), d.std(ddof=1)
    RI.append(dict(set=key[0], spek=key[1], koef=key[2], b_teramati=v, rata_tarikan=m, sd_tarikan=sd,
                   b_rekentering=v - m, lo=v - m - TQ16 * sd, hi=v - m + TQ16 * sd,
                   p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-15).mean())))
RI = pd.DataFrame(RI)
R.to_csv(K.TAB / "p35_paparan_kedalaman.csv", index=False)
RI.to_csv(K.TAB / "p35_ri.csv", index=False)
log.info("randomization inference, v41:\n" + RI.round(4).to_string(index=False))
log.info("# done")
