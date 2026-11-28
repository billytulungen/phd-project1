"""
p08_paparan_ma_bh.py  (v2_fable; deviation D48)
-----------------------------------------------
"Ide 3 v3": earthquake exposure in market-access form, catalogue-only, with a data-calibrated distance kernel and
Borusyak & Hull (2023) recentering.

 1. Kernel ("trade cost"): I_ik = c0 + c1 M_k + c2 ln sqrt(R^2 + Rm^2) + c4 ln(R/50) 1(R > 50), R = hypocentral
    distance, Rm = -0.209 + 2.042 exp(M - 5) (Allen et al. 2012). c0..c4 estimated by OLS on unit x quake pairs with
    a ShakeMap MMI (quakes since 2000, sample units); cross-validated across quakes (fit < 2012, test >= 2012) and
    compared with the Allen et al. (2012) published coefficients.
 2. Additive shaking amplitude ("market size" reaching the village): a_ik = 10^((I_ik - 6)/3.66), i.e. PGA relative to
    the MMI VI level (slope 3.66 from Wald et al. 1999), counted only where I_ik >= 5.
 3. Market access: MA_it = sum_{k: since 2000, 0 < age <= 15} 2^(-age/6) a_ik.  New part = quakes since the previous
    enumeration. Frequency: N_it = sum 2^(-age/6) 1(I_ik >= 6).
 4. Borusyak-Hull: quake dates permuted across quakes in the pool [2000-01-01, start of the 2024 enumeration),
    locations and magnitudes fixed, NDRAW draws; mu_it = mean MA over draws; MA* = MA - mu (same for N and the new
    part). Randomisation inference: the coefficient on the actual MA* against the coefficients on (MA_r - mu).
 5. Estimation: sets B05/B08/B11 on the D45 sample (balanced, krb_high); units with y observed in every wave of the
    set; exact two-way demeaning (balanced); CR1 kabupaten clusters and RI p-values. Specifications: MA (raw),
    MA* (recentered), MA with mu as control, N*, MA* + N*, and a distributed-lag event study on the recentered new
    part (lead 1, 0, lag 1, lag 2) with a joint lead test. Outcome y = 100 * conf_any_ada (pp).
Input (read only): ../00. input/usgs_comcat_m45, 4. cleandata/{c11_mmi_satuan_gempa_CAS26.parquet,
  c11_units_titik_CAS26.parquet, d10_panel_paparan_v3_vi.dta, p04_ide3_krb_B*.dta}
Output: 4. cleandata/p08_paparan_ma_bh.parquet; 5. output/tables/p08_{kalibrasi,hasil,es,ri}.csv;
        5. output/figures/p08_es_ma_bh.pdf/.png; 2. log/p08_paparan_ma_bh.log
"""
import glob
import hashlib
import logging
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import sparse, stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CAT = V2.parent / "00. input/usgs_comcat_m45"
CLEAN, TAB, FIG = V2 / "4. cleandata", V2 / "5. output/tables", V2 / "5. output/figures"
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM = pd.to_datetime(pd.Series(["2005-04-01", "2008-04-24", "2011-04-01", "2014-04-01", "2018-05-01",
                                 "2021-06-01", "2024-05-02"], index=WAVES))   # = d00_konfig_v3.ENUM_START
START = pd.Timestamp("2000-01-01")
M_MIN, M_YEARS, HALF, R_EARTH = 5.0, 15.0, 6.0, 6371.0088
M1, M2 = -0.209, 2.042                       # Allen et al. (2012) Rhypo near-source term
ALLEN = dict(c0=2.085, c1=1.428, c2=-1.402, c4=0.078)
WALD_SLOPE = 3.66                            # Wald et al. (1999): MMI = 3.66 log10 PGA - 1.66 (V-VIII)
I_FLOOR, I_STRONG = 5.0, 6.0
NDRAW = 2000
SEED = 20261116
BASES = {"B05": 2005, "B08": 2008, "B11": 2011}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p08_paparan_ma_bh.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p08")
log.info(f"# p08 started; python {sys.version.split()[0]} pandas {pd.__version__} numpy {np.__version__}; "
         f"NDRAW {NDRAW}, seed {SEED}")
rng = np.random.default_rng(SEED)

# ── data ─────────────────────────────────────────────────────────────────────────────────────────────────────
man = pd.read_csv(CAT / "manifest.csv")
for _, r in man.iterrows():
    assert hashlib.sha256((CAT / r.file).read_bytes()).hexdigest() == r.sha256, r.file
E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(CAT / "[12]*.csv")))], ignore_index=True)
E["time"] = pd.to_datetime(E.time, utc=True).dt.tz_localize(None)
E = E[(E.type == "earthquake") & (E.mag >= M_MIN) & (E.time >= START) & (E.time < ENUM[2024])]
E = E.sort_values("time").reset_index(drop=True)
log.info(f"quake pool (M >= 5, 2000-01-01 to {ENUM[2024]:%Y-%m-%d}): {len(E):,}")

P04 = pd.read_stata(CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "t", "prov", "kabn", "y"])
ID = pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
U = pd.DataFrame({"uid": np.sort(P04.uid.unique())}).merge(ID, on="uid", how="left", validate="1:1")
U = U.merge(pd.read_parquet(CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lon", "lat"]),
            on="unit_id", how="left", validate="1:1")
assert len(U) == 17_505 and U[["lon", "lat"]].notna().all().all()
ulat, ulon = np.radians(U.lat.to_numpy()), np.radians(U.lon.to_numpy())


def rhypo(i_unit: np.ndarray, j_ev: np.ndarray) -> np.ndarray:
    """Hypocentral distance (km) for paired unit and quake indices."""
    la1, lo1 = ulat[i_unit], ulon[i_unit]
    la2, lo2 = np.radians(E.latitude.to_numpy()[j_ev]), np.radians(E.longitude.to_numpy()[j_ev])
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    d = 2 * R_EARTH * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    return np.sqrt(d ** 2 + E.depth.to_numpy()[j_ev] ** 2)


def design(mag: np.ndarray, r: np.ndarray) -> np.ndarray:
    """Regressors of the kernel: 1, M, ln sqrt(R^2 + Rm^2), ln(R/50) 1(R > 50)."""
    rm = M1 + M2 * np.exp(mag - 5.0)
    return np.column_stack([np.ones_like(mag), mag, np.log(np.sqrt(r ** 2 + rm ** 2)),
                            np.where(r > 50, np.log(np.maximum(r, 50) / 50), 0.0)])


# ── 1. calibration on ShakeMap ───────────────────────────────────────────────────────────────────────────────
A = pd.read_parquet(CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
evx = pd.Series(np.arange(len(E)), index=E.id)
ux = pd.Series(np.arange(len(U)), index=U.unit_id)
A = A[A.event_id.isin(evx.index) & A.unit_id.isin(ux.index)].copy()
A["j"], A["i"] = evx[A.event_id].to_numpy(), ux[A.unit_id].to_numpy()
A["mag"], A["year"] = E.mag.to_numpy()[A.j], E.time.dt.year.to_numpy()[A.j]
A["R"] = rhypo(A.i.to_numpy(), A.j.to_numpy())
X = design(A.mag.to_numpy(), A.R.to_numpy())
y_mmi = A.mmi_mean.to_numpy(float)
coef = np.linalg.lstsq(X, y_mmi, rcond=None)[0]
cal = dict(zip(["c0", "c1", "c2", "c4"], coef))
log.info(f"calibration pairs {len(A):,} ({A.event_id.nunique():,} quakes): fitted " +
         ", ".join(f"{k} {v:.3f}" for k, v in cal.items()) + "; Allen 2012: " +
         ", ".join(f"{k} {v:.3f}" for k, v in ALLEN.items()))
# Kernel choice (fixed before any outcome is read, deviation D48a): candidates are fitted on quakes before 2012 and
# scored on quakes from 2012 on; the score is the MAE on the exposure-relevant pairs (ShakeMap MMI >= 5 or predicted
# >= 5), because a fit dominated by hundreds of thousands of weak pairs shrinks the strong-shaking predictions.
# The chosen candidate is then refitted on all quakes with the same sample rule (Allen is used as published).
tr_ = A.year < 2012
ALLEN_B = np.array([ALLEN[k] for k in ["c0", "c1", "c2", "c4"]])
CAND = {"OLS semua pasangan": np.ones(len(A), bool),
        "OLS ShakeMap MMI >= 4": y_mmi >= 4,
        "OLS jarak <= 200 km": A.R.to_numpy() <= 200,
        "Allen, intersep disesuaikan (MMI >= 4)": y_mmi >= 4,
        "Allen et al. 2012 (terbitan)": None}


def fit(name: str, m: np.ndarray) -> np.ndarray:
    """Fit a candidate kernel on the rows in m."""
    if name.startswith("Allen et al."):
        return ALLEN_B
    if name.startswith("Allen, intersep"):
        b = ALLEN_B.copy()
        b[0] += float((y_mmi[m] - X[m] @ ALLEN_B).mean())
        return b
    return np.linalg.lstsq(X[m], y_mmi[m], rcond=None)[0]


rows, fits = [], {}
for nm, rule in CAND.items():
    sel = np.ones(len(A), bool) if rule is None else rule
    b = fit(nm, tr_ & sel)
    fits[nm] = b
    for part, m in (("uji >= 2012", ~tr_), ("latih < 2012", tr_)):
        pr = X[m] @ b
        rel = (y_mmi[m] >= 5) | (pr >= 5)
        tp, fp, fn = (((pr >= 6) & (y_mmi[m] >= 6)).sum(), ((pr >= 6) & (y_mmi[m] < 6)).sum(),
                      ((pr < 6) & (y_mmi[m] >= 6)).sum())
        rows.append(dict(model=nm, sampel=part, n=int(m.sum()), n_relevan=int(rel.sum()),
                         mae_relevan=float(np.abs(pr - y_mmi[m])[rel].mean()),
                         bias_relevan=float((pr - y_mmi[m])[rel].mean()), mae=float(np.abs(pr - y_mmi[m]).mean()),
                         spearman=float(stats.spearmanr(pr, y_mmi[m]).statistic), vi_benar=int(tp), vi_palsu=int(fp),
                         vi_terlewat=int(fn), f1_vi=float(2 * tp / (2 * tp + fp + fn)) if tp else 0.0))
K = pd.DataFrame(rows)
K.to_csv(TAB / "p08_kalibrasi.csv", index=False)
log.info("kernel candidates, fitted < 2012, scored on quakes >= 2012:\n" + K.round(3).to_string(index=False))
test = K[K.sampel == "uji >= 2012"].set_index("model")
PILIH = test.mae_relevan.idxmin()
rule = CAND[PILIH]
coef = fit(PILIH, np.ones(len(A), bool) if rule is None else rule)
log.info(f"chosen kernel: {PILIH} (test MAE on relevant pairs {test.mae_relevan.min():.3f}, F1 for >= VI "
         f"{test.loc[PILIH, 'f1_vi']:.3f}); refitted on all quakes: "
         + ", ".join(f"{k} {v:.3f}" for k, v in zip(["c0", "c1", "c2", "c4"], coef)))

# ── 2. sparse kernels for all unit x quake pairs (I >= 5) ────────────────────────────────────────────────────
ri, rj, ra, rs = [], [], [], []
CH = 400
for j0 in range(0, len(E), CH):
    j = np.arange(j0, min(j0 + CH, len(E)))
    ii, jj = np.meshgrid(np.arange(len(U)), j, indexing="ij")
    ii, jj = ii.ravel(), jj.ravel()
    I = design(E.mag.to_numpy()[jj], rhypo(ii, jj)) @ coef
    keep = I >= I_FLOOR
    ri.append(ii[keep]), rj.append(jj[keep])
    ra.append(10 ** ((I[keep] - 6.0) / WALD_SLOPE)), rs.append((I[keep] >= I_STRONG).astype(float))
ri, rj = np.concatenate(ri), np.concatenate(rj)
KA = sparse.csr_matrix((np.concatenate(ra), (ri, rj)), shape=(len(U), len(E)))
KN = sparse.csr_matrix((np.concatenate(rs), (ri, rj)), shape=(len(U), len(E)))
log.info(f"kernel nonzeros (I >= {I_FLOOR}): {KA.nnz:,}; strong (I >= {I_STRONG}): {int(KN.sum()):,} pairs; "
         f"quakes reaching >= 1 unit at I >= 5: {int((KA.getnnz(axis=0) > 0).sum()):,}")


def weights(times: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Quake x wave weights: discounted window weight (all) and discounted weight of NEW quakes only."""
    W, Wn = np.zeros((len(times), len(WAVES))), np.zeros((len(times), len(WAVES)))
    prev = [START] + list(ENUM.iloc[:-1])
    for c, w in enumerate(WAVES):
        age = (np.datetime64(ENUM[w]) - times) / np.timedelta64(1, "D") / 365.25
        ok = (age > 0) & (age <= M_YEARS)
        W[ok, c] = 2.0 ** (-age[ok] / HALF)
        nw = ok & (times >= np.datetime64(prev[c]))
        Wn[nw, c] = W[nw, c]
    return W, Wn


t_obs = E.time.to_numpy()
W, Wn = weights(t_obs)
MA, MAn, NN = KA @ W, KA @ Wn, KN @ W
# ── 3. Borusyak-Hull permutations ───────────────────────────────────────────────────────────────────────────
sMA, sMAn, sNN = np.zeros_like(MA), np.zeros_like(MA), np.zeros_like(MA)
DRAW_MA, DRAW_N = [], []                       # first NRI draws kept for randomisation inference (memory)
NRI = 1000
for r in range(NDRAW):
    Wr, Wnr = weights(rng.permutation(t_obs))
    a, an, n = KA @ Wr, KA @ Wnr, KN @ Wr
    sMA += a; sMAn += an; sNN += n
    if r < NRI:
        DRAW_MA.append(a.astype(np.float32))
        DRAW_N.append(n.astype(np.float32))
    if r % 500 == 0:
        log.info(f"  permutation draw {r}/{NDRAW}")
mu, mun, muN = sMA / NDRAW, sMAn / NDRAW, sNN / NDRAW
log.info(f"MA mean {MA.mean():.4f}, mu mean {mu.mean():.4f}; corr(MA, mu) by wave "
         + str({w: round(float(np.corrcoef(MA[:, c], mu[:, c])[0, 1]), 3) for c, w in enumerate(WAVES)})
         + f"; share of MA variance explained by mu (pooled) {np.corrcoef(MA.ravel(), mu.ravel())[0, 1] ** 2:.3f}")

Pn = []
for c, w in enumerate(WAVES):
    Pn.append(pd.DataFrame({"uid": U.uid, "wave": w, "MA": MA[:, c], "MA_baru": MAn[:, c], "N": NN[:, c],
                            "mu": mu[:, c], "mu_baru": mun[:, c], "mu_N": muN[:, c]}))
PX = pd.concat(Pn, ignore_index=True)
PX.to_parquet(CLEAN / "p08_paparan_ma_bh.parquet", index=False)
cmp = pd.read_parquet(CLEAN / "p04c_paparan_ide3v2.parquet")[["uid", "wave", "ide3", "mmi_stok", "S"]]
cmp = cmp.merge(PX, on=["uid", "wave"])
log.info("Spearman (pooled) MA with ShakeMap stock / ide3 / ide3v2: "
         f"{cmp.MA.corr(cmp.mmi_stok, method='spearman'):.3f} / {cmp.MA.corr(cmp.ide3, method='spearman'):.3f} / "
         f"{cmp.MA.corr(cmp.S, method='spearman'):.3f}")


# ── 4. estimation ───────────────────────────────────────────────────────────────────────────────────────────
def demean(M: np.ndarray) -> np.ndarray:
    """Exact two-way demeaning for a balanced unit x wave array (n_units x T [x k])."""
    return M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True) + M.mean(axis=(0, 1), keepdims=True)


def ols_cl(y: np.ndarray, Xs: list[np.ndarray], cl: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """OLS on demeaned arrays (n x T); CR1 s.e. clustered by cl (per unit). Returns b, se."""
    n, T = y.shape
    Xm = np.column_stack([x.ravel() for x in Xs])
    yv = y.ravel()
    XtX = Xm.T @ Xm
    b = np.linalg.solve(XtX, Xm.T @ yv)
    e = yv - Xm @ b
    g = np.repeat(cl, T)
    S = pd.DataFrame(Xm * e[:, None]).groupby(g).sum().to_numpy()
    G, N, k = len(np.unique(cl)), len(yv), Xm.shape[1] + n + T - 1
    V = np.linalg.inv(XtX) @ (S.T @ S) @ np.linalg.inv(XtX) * G / (G - 1) * (N - 1) / (N - k)
    return b, np.sqrt(np.diag(V)), V


res, es_rows, ri_rows = [], [], []
uidx = pd.Series(np.arange(len(U)), index=U.uid)
for nm, b0 in BASES.items():
    cols = [c for c, w in enumerate(WAVES) if w >= b0]
    Y = P04[P04.wave >= b0].pivot(index="uid", columns="wave", values="y").reindex(U.uid)
    ok = Y.notna().all(axis=1).to_numpy()
    Yd = demean(Y.to_numpy()[ok])
    cl = P04.drop_duplicates("uid").set_index("uid").kabn.reindex(U.uid).to_numpy()[ok]
    sub = lambda M: M[ok][:, cols]                                          # noqa: E731
    sd = lambda M: M / M.std()                                              # noqa: E731
    MAs, MAx, MUs = sub(MA), sub(MA - mu), sub(mu)
    s_raw, s_rc = MAs.std(), MAx.std()
    specs = {"MA mentah": [MAs / s_raw], "MA* terekentering": [MAx / s_rc],
             "MA + kontrol mu": [MAs / s_raw, MUs / s_raw],
             "N* frekuensi": [sd(sub(NN - muN))], "MA* + N*": [MAx / s_rc, sd(sub(NN - muN))]}
    for sp, Xs in specs.items():
        bb, se, _ = ols_cl(Yd, [demean(x) for x in Xs], cl)
        for q, nmq in enumerate(["x1", "x2"][:len(Xs)]):
            res.append(dict(set=nm, spek=sp, koef=nmq, b=bb[q], se=se[q], p=2 * stats.norm.sf(abs(bb[q] / se[q])),
                            n_unit=int(ok.sum()), N=int(Yd.size)))
    # randomisation inference for the recentered MA and N*
    for lab, DR, M0, MU in (("MA*", DRAW_MA, MA, mu), ("N*", DRAW_N, NN, muN)):
        x = sub(M0 - MU)
        sx = x.std()
        b_obs = ols_cl(Yd, [demean(x / sx)], cl)[0][0]
        bd = np.array([ols_cl(Yd, [demean(sub(d - MU) / sx)], cl)[0][0] for d in DR])
        ri_rows.append(dict(set=nm, x=lab, b=b_obs, p_ri=float((np.abs(bd) >= abs(b_obs)).mean()),
                            q025=np.quantile(bd, .025), q975=np.quantile(bd, .975)))
    # distributed-lag event study on the recentered new part (full wave sequence for leads/lags)
    Xn = MAn - mun
    sn = Xn[ok][:, cols].std()
    lagspec = {"lead 1": 1, "0": 0, "lag 1": -1, "lag 2": -2}       # column offset in the wave sequence
    T_all = len(WAVES)
    valid = [c for c in cols if c + 1 < T_all and c - 2 >= 0]               # waves with lead 1 and lag 2 observed
    Yv = Y.to_numpy()[ok][:, [cols.index(c) for c in valid]]
    Ydv = demean(Yv)
    Xs = [demean(Xn[ok][:, [c + off for c in valid]] / sn) for off in lagspec.values()]
    bb, se, V = ols_cl(Ydv, Xs, cl)
    for q, k in enumerate(lagspec):
        es_rows.append(dict(set=nm, k=k, b=bb[q], se=se[q], p=2 * stats.norm.sf(abs(bb[q] / se[q])),
                            waves=",".join(str(WAVES[c]) for c in valid), N=int(Ydv.size)))
    log.info(f"{nm}: units with complete y {int(ok.sum()):,}; DL waves {[WAVES[c] for c in valid]}")

R = pd.DataFrame(res)
R.to_csv(TAB / "p08_hasil.csv", index=False)
log.info("TWFE unit + wave FE, pp per 1 SD (x1 = first regressor, x2 = second):\n" + R.round(3).to_string(index=False))
RI = pd.DataFrame(ri_rows)
RI.to_csv(TAB / "p08_ri.csv", index=False)
log.info("randomisation inference (1,000 permuted histories):\n" + RI.round(3).to_string(index=False))
ES = pd.DataFrame(es_rows)
ES.to_csv(TAB / "p08_es.csv", index=False)
log.info("distributed-lag event study, recentered new part, pp per 1 SD:\n" + ES.round(3).to_string(index=False))

# ── figure ─────────────────────────────────────────────────────────────────────────────────────────────────
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(1, 3, figsize=(11, 3.4), sharey=True)
for ax, (nm, g) in zip(axs, ES.groupby("set")):
    xk = np.arange(len(g))
    ax.errorbar(xk, g.b, yerr=1.96 * g.se, fmt="o", ms=4, lw=1, color="#2f7f6f")
    ax.axhline(0, color="#777", lw=0.6)
    ax.set_xticks(xk)
    ax.set_xticklabels(g.k)
    ax.set_title({"B05": "Baseline 2005", "B08": "Baseline 2008", "B11": "Baseline 2011"}[nm])
axs[0].set_ylabel("Poin persen per 1 SD (MA baru terekentering)")
fig.suptitle("Market access gempa (kernel terkalibrasi, rekentering Borusyak–Hull): distributed lag", fontsize=9)
fig.tight_layout()
fig.savefig(FIG / "p08_es_ma_bh.pdf")
fig.savefig(FIG / "p08_es_ma_bh.png", dpi=150)
log.info("# done")
