"""
p65_promotor_tanpa_kedalaman.py  (v2_fable; deviation D97, logged in log_deviasi_v3.md BEFORE this code; EXPLORATORY,
outside any frozen PAP; requested by Billy on 23 Nov 2026 to show the role of depth)
-------------------------------
Promotor index WITHOUT depth:
    z_it = sum_q e^{-theta a_iq} M_q / max(d_iq, 10 km)^2 * 1{d_iq <= 100 km},  d = EPICENTRAL distance
exactly the p54 / p59 promotor definition (a in monthly blocks of 30.4375 days before the enumeration start,
theta = ln2/72, at most 180 blocks, ComCat M >= 5 quakes since 2000-01-01, epicentral cut-off 100 km, magnitude in the
numerator; weights = w_prom of p56) EXCEPT that the distance is epicentral instead of hypocentral.
The 10 km floor follows PROM of p17 (M / max(d, 10 km)^2): without a floor 1/d^2 grows without bound as a unit
point approaches an epicentre, so a handful of pairs would dominate the index (the hypocentral version is bounded
by the focal depth instead). The unfloored epicentral stock is computed for description only, never used.
mu from 2,000 counterfactual catalogues (seed 20261210, draw() of p41); recentred; per SD on the 17,505 balanced B11
units (PODES 2011-2024; no PODES controls).
Outcome-free part: correlations with the promotor index with depth (p56), the Allen V stock (p62) and the ShakeMap
stock (raw, recentred, within); share of unit-waves > 0; max / median of the positive stock.
TWFE of PODES perkelahian massal, as p59 / p63: spec (1) unit + wave, spec (2) unit + province x wave; beta, % of
mean, district-clustered SE and interval, RI p and 95% RI set (5,000 catalogues, seed 20261212), placebo (component
of quakes after enumeration t up to the next, weight 1, recentred, with the stock; wave 2024 dropped), MDE (D87 rule).
Combined table p65_banding_enam.csv = rows of p63_banding_empat.csv (READ, not recomputed; "Promotor" renamed
"Promotor dengan kedalaman") + the two new rows. No decomposition of the index is paired with the outcome.
Kernels, weights and draw() of p56 (its code up to the kernel block is executed, not copied).
Input : as p56; 4. cleandata/{p56_indeks_v6.parquet, p62_indeks_allen.parquet, p04_ide3_krb_B11.dta};
        5. output/tables/p63_banding_empat.csv
Output: 5. output/tables/p65_{deskripsi,korelasi,twfe,banding_enam,cek}.csv (aggregates only); 3. temp/p65_twfe.dta
        (temporary input of p65_reghdfe.do, deleted by the caller); 2. log/p65_promotor_tanpa_kedalaman.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p65_promotor_tanpa_kedalaman.py"  (smoke: P65_SMOKE=1 P65_OUT=dir)
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
src = (HERE / "p56_indeks_v6_g2.py").read_text()
head = src[src.index("import os\n"):src.index("OBS = {k: kern.waves(wf(tq))")]
for a, b in (('"p56_indeks_v6_g2" + ("_smoke" if SMOKE else "")', '"p65_promotor_tanpa_kedalaman" + ("_smoke" if SMOKE else "")'),
             ('os.environ.get("P56_SMOKE", "0")', 'os.environ.get("P65_SMOKE", "0")')):
    assert head.count(a) == 1, a
    head = head.replace(a, b)
assert head.count('os.environ["P56_OUT"]') == 2
head = head.replace('os.environ["P56_OUT"]', 'os.environ["P65_OUT"]')
ns: dict = {"__name__": "p56_head", "__file__": str(HERE / "p56_indeks_v6_g2.py")}
exec(compile(head, "p56_head", "exec"), ns)
log, K, cek, CEK, SMOKE = ns["log"], ns["K"], ns["cek"], ns["CEK"], ns["SMOKE"]
UID, tq, zones, EN, WAVES, NW, NU, NQ = (ns[k] for k in ("UID", "tq", "zones", "EN", "WAVES", "NW", "NU", "NQ"))
heads, draw, w_gmpe, w_prom, Z, T_MULAI, mag, depth = (ns[k] for k in ("heads", "draw", "w_gmpe", "w_prom", "Z", "T_MULAI", "mag", "depth"))
NMU, NRI, SEED_MU, SEED_RI, OUT_TAB, KPROM = (ns[k] for k in ("NMU", "NRI", "SEED_MU", "SEED_RI", "OUT_TAB", "KPROM"))
ulat_r, ulon_r, qlat_r, qlon_r = (ns[k] for k in ("ulat_r", "ulon_r", "qlat_r", "qlon_r"))
log.info("p65: p56 code executed up to the kernel block (promotor kernel with depth, weights, draw())")
GRID = np.round(np.arange(-8.0, 8.0 + 1e-9, 0.005), 3)
B11 = [2011, 2014, 2018, 2021, 2024]
cB = [WAVES.index(w) for w in B11]
SPECS = {"1_FE": "N", "2_ProvGel": "P"}
FLOOR, RMAX, HALF = 10.0, 100.0, 6.0

# ── sample of p59 / p63 ──────────────────────────────────────────────────────────────────────────────────────
S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn"])
SY = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "y"])      # outcome: used in the TWFE block only
Yw = SY.pivot(index="uid", columns="wave", values="y")
Yw = Yw[Yw.notna().all(axis=1)]
U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
uid, kab = Yw.index.to_numpy(), U1.kabn.to_numpy()
assert [int(c) for c in Yw.columns] == B11
N, nw = len(uid), len(cB)
ROWS = pd.Index(UID).get_indexer(uid)
assert (ROWS >= 0).all() and N == 17505
prov_i = np.unique(U1.prov.to_numpy(), return_inverse=True)[1]
prov_n = np.bincount(prov_i).astype(float)

# ── kernels on the sample rows: epicentral with the 10 km floor (new), unfloored (description), with depth (p56)
ii_, jj_, dd_ = [], [], []
for i0 in range(0, N, 2000):
    r_ = ROWS[i0:i0 + 2000]
    h_ = (np.sin((qlat_r[None, :] - ulat_r[r_, None]) / 2) ** 2
          + np.cos(ulat_r[r_, None]) * np.cos(qlat_r[None, :]) * np.sin((qlon_r[None, :] - ulon_r[r_, None]) / 2) ** 2)
    d_ = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h_, 0, 1)))
    a_, b_ = np.nonzero(d_ <= RMAX)
    ii_.append(a_ + i0), jj_.append(b_), dd_.append(d_[a_, b_])
pi, pj, pd_ = np.concatenate(ii_), np.concatenate(jj_), np.concatenate(dd_)
del ii_, jj_, dd_, h_, d_
mk = lambda v: sparse.csr_matrix((v, (pi, pj)), shape=(N, NQ))   # noqa: E731
KK = {"epi10": mk(mag[pj] / np.maximum(pd_, FLOOR) ** 2), "epi_tanpa_lantai": mk(mag[pj] / np.maximum(pd_, 0.1) ** 2),
      "hipo": mk(mag[pj] / (pd_ ** 2 + depth[pj] ** 2))}
hip56 = sparse.csr_matrix((KPROM.v, (KPROM.u, KPROM.q)), shape=(NU, NQ))[ROWS]
dk = abs(KK["hipo"] - hip56).max()
cek("G0 pairs within 100 km rebuilt here: hypocentral kernel = p56 promotor kernel on the sample (max |diff|)", f"{dk:.2e}",
    dk < 1e-12 and KK["hipo"].nnz == hip56.nnz)
s00 = (tq[pj] >= T_MULAI) & (tq[pj] < EN[cB[-1]])
log.info(f"pairs within 100 km (17,505 units): {len(pd_):,} ({int(s00.sum()):,} with quakes since 2000 before the 2024 "
         f"enumeration); epicentral distance < 10 km (floor binds): {int((s00 & (pd_ < FLOOR)).sum()):,} pairs "
         f"({100 * np.mean(pd_[s00] < FLOOR):.2f}%), < 1 km: {int((s00 & (pd_ < 1)).sum()):,}; smallest distance "
         f"{pd_[s00].min():.3f} km; quake depth of the pairs: median {np.median(depth[pj][s00]):.0f} km, p90 "
         f"{np.quantile(depth[pj][s00], .9):.0f} km; ratio kernel without depth / with depth: median "
         f"{np.median((np.maximum(pd_, FLOOR) ** -2 / (pd_ ** 2 + depth[pj] ** 2) ** -1)[s00]):.2f}, p90 "
         f"{np.quantile((np.maximum(pd_, FLOOR) ** -2 / (pd_ ** 2 + depth[pj] ** 2) ** -1)[s00], .9):.2f}")
KMMs = ns["KMM"][ROWS]
r_t, r_j, r_zone = Z["r_t"].astype(float), Z["r_j"].astype(int), Z["r_zone"].astype(str)
unm = np.flatnonzero(r_j < 0)
POOL = {z_: tq[heads][zones[heads] == z_] for z_ in np.unique(r_zone[unm])}


def ev_times(t: np.ndarray, rng2=None) -> np.ndarray:
    """ShakeMap event dates for catalogue dates t (p58): unmatched events observed or drawn within zone."""
    te = np.where(r_j >= 0, t[np.maximum(r_j, 0)], r_t)
    if rng2 is not None:
        for r in unm:
            pool = POOL[r_zone[r]]
            k = int(rng2.integers(0, len(pool) + 1))
            te[r] = pool[k] if k < len(pool) else r_t[r]
    return te


def w_fut(t: np.ndarray) -> np.ndarray:
    """Weight 1 for quakes after the wave-t enumeration start up to the next one (last wave: zero, not used)."""
    W = np.zeros((len(t), NW))
    for c in range(NW - 1):
        W[:, c] = ((t > EN[c]) & (t <= EN[c + 1]) & (t >= T_MULAI)).astype(float)
    return W


def expo(t: np.ndarray, rng2=None, full: bool = True) -> dict:
    """Stock and future component of the index without depth (N x 5); with full=True also the reference stocks."""
    Wp = w_prom(t)[:, cB]
    out = {"epi10": (np.asarray(KK["epi10"] @ Wp), np.asarray(KK["epi10"] @ w_fut(t)[:, cB]))}
    if full:
        out["hipo"] = np.asarray(KK["hipo"] @ Wp)
        out["sm"] = np.asarray(KMMs @ w_gmpe(ev_times(t, rng2), HALF)[:, cB])
    return out


OBS = expo(tq)
OBS["epi_tanpa_lantai"] = np.asarray(KK["epi_tanpa_lantai"] @ w_prom(tq)[:, cB])
rng, rng2 = np.random.default_rng(SEED_MU), np.random.default_rng([SEED_MU, 58])
MU = {"epi10": [np.zeros((N, nw)), np.zeros((N, nw))], "hipo": np.zeros((N, nw)), "sm": np.zeros((N, nw))}
for b in range(NMU):
    E_ = expo(draw(rng), rng2)
    MU["epi10"][0] += E_["epi10"][0]
    MU["epi10"][1] += E_["epi10"][1]
    MU["hipo"] += E_["hipo"]
    MU["sm"] += E_["sm"]
    if (b + 1) % 500 == 0:
        log.info(f"  mu: {b + 1}/{NMU}")
MU["epi10"][0] /= NMU
MU["epi10"][1] /= NMU
MU["hipo"] /= NMU
MU["sm"] /= NMU
P56 = pd.read_parquet(K.CLEAN / "p56_indeks_v6.parquet", columns=["uid", "wave", "z_prom", "mu_max_prom", "mu_ulang_prom"])
P62 = pd.read_parquet(K.CLEAN / "p62_indeks_allen.parquet", columns=["uid", "wave", "z_V", "mu_max_V", "mu_ulang_V"])
piv = lambda D, c: D[D.uid.isin(uid)].pivot(index="uid", columns="wave", values=c).reindex(index=uid, columns=B11).to_numpy()  # noqa: E731
dz = np.abs(OBS["hipo"] - piv(P56, "z_prom")).max()
dm = np.abs(MU["hipo"] - piv(P56, "mu_max_prom") - piv(P56, "mu_ulang_prom")).max()
cek("G1 promotor with depth rebuilt here = p56_indeks_v6.parquet: stock (max |diff|); mu (max |diff|; full run only)",
    f"{dz:.2e}; {dm:.2e}", dz < 1e-10 and (SMOKE or dm < 1e-10))
zAl, muAl = piv(P62, "z_V"), piv(P62, "mu_max_V") + piv(P62, "mu_ulang_V")
del P56, P62


def within(A: np.ndarray) -> np.ndarray:
    A = A - A.mean(1, keepdims=True)
    return (A - A.mean(0, keepdims=True)).ravel()


# ── outcome-free description ─────────────────────────────────────────────────────────────────────────────────
zE, muE = OBS["epi10"][0], MU["epi10"][0]
DES = []
for nm, zz in (("promotor_tanpa_kedalaman_lantai_10km", zE), ("promotor_dengan_kedalaman", OBS["hipo"]),
               ("episentral_tanpa_lantai (hanya deskripsi)", OBS["epi_tanpa_lantai"])):
    p_ = zz[zz > 0]
    DES.append(dict(indeks=nm, n_satuan=N, n_gelombang=nw, pangsa_positif=(zz > 0).mean(), median_positif=np.median(p_),
                    p99_positif=np.quantile(p_, .99), maks=p_.max(), rasio_maks_median=p_.max() / np.median(p_),
                    rasio_p99_median=np.quantile(p_, .99) / np.median(p_), sd=zz.std(ddof=1),
                    maks_dalam_sd=p_.max() / zz.std(ddof=1), pangsa_jumlah_dari_1pct_teratas=np.sort(p_)[-max(1, len(p_) // 100):].sum() / p_.sum()))
DESdf = pd.DataFrame(DES)
with pd.option_context("display.width", 300, "display.max_columns", 30):
    log.info("stocks on the 17,505 units, waves 2011-2024 (exposure only):\n" + DESdf.round(5).to_string(index=False))
DESdf.to_csv(OUT_TAB / "p65_deskripsi.csv", index=False)
KOR = []
for nm, zz, mu_ in (("promotor_dengan_kedalaman", OBS["hipo"], MU["hipo"]), ("allen_V", zAl, muAl), ("shakemap", OBS["sm"], MU["sm"])):
    KOR.append(dict(terhadap=nm, pearson_mentah=np.corrcoef(zE.ravel(), zz.ravel())[0, 1],
                    spearman_mentah=stats.spearmanr(zE.ravel(), zz.ravel()).statistic,
                    pearson_terekentering=np.corrcoef((zE - muE).ravel(), (zz - mu_).ravel())[0, 1],
                    pearson_dalam_satuan=np.corrcoef(within(zE), within(zz))[0, 1],
                    pearson_terekentering_dalam_satuan=np.corrcoef(within(zE - muE), within(zz - mu_))[0, 1], n_satuan=N))
    if nm != "promotor_dengan_kedalaman":
        KOR.append(dict(terhadap=f"{nm} (promotor DENGAN kedalaman, pembanding)",
                        pearson_mentah=np.corrcoef(OBS["hipo"].ravel(), zz.ravel())[0, 1],
                        spearman_mentah=stats.spearmanr(OBS["hipo"].ravel(), zz.ravel()).statistic,
                        pearson_terekentering=np.corrcoef((OBS["hipo"] - MU["hipo"]).ravel(), (zz - mu_).ravel())[0, 1],
                        pearson_dalam_satuan=np.corrcoef(within(OBS["hipo"]), within(zz))[0, 1],
                        pearson_terekentering_dalam_satuan=np.corrcoef(within(OBS["hipo"] - MU["hipo"]), within(zz - mu_))[0, 1],
                        n_satuan=N))
KORdf = pd.DataFrame(KOR)
log.info("correlations of the promotor index WITHOUT depth (rows marked 'pembanding': the index WITH depth against the "
         "same reference):\n" + KORdf.round(4).to_string(index=False))
KORdf.to_csv(OUT_TAB / "p65_korelasi.csv", index=False)
cek("G2 outcome-free description finished before the outcome enters any statistic", "p65_deskripsi.csv, p65_korelasi.csv", True)

# ── TWFE (EXPLORATORY): the outcome enters from here ─────────────────────────────────────────────────────────
Y = Yw.to_numpy(float)
ybar = Y.mean()
log.info(f"sample: {N:,} units, {len(np.unique(kab))} districts, {len(prov_n)} provinces, waves {B11}, mean y {ybar:.4f}")


def demean(A: np.ndarray, fe: str) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    if fe == "N":
        return (Ai - Ai.mean(0, keepdims=True)).ravel()
    out = np.empty_like(Ai)
    for j in range(Ai.shape[1]):
        out[:, j] = Ai[:, j] - (np.bincount(prov_i, Ai[:, j]) / prov_n)[prov_i]
    return out.ravel()


def cl_se(A: np.ndarray, e: np.ndarray, g_: np.ndarray) -> tuple:
    XtX_inv = np.linalg.pinv(A.T @ A)
    S_ = np.zeros((A.shape[1], A.shape[1]))
    order = np.argsort(g_, kind="stable")
    for blk in np.split(order, np.flatnonzero(np.diff(g_[order])) + 1):
        v = A[blk].T @ e[blk]
        S_ += np.outer(v, v)
    G = len(np.unique(g_))
    return np.sqrt(np.diag(XtX_inv @ S_ @ XtX_inv * G / (G - 1))), G


def inv_ci(a: float, c: float, ab: np.ndarray, cb: np.ndarray) -> tuple:
    Tobs = a - GRID * c
    Tb = ab[:, None] - GRID[None, :] * cb[:, None]
    acc = GRID[(np.abs(Tb) >= np.abs(Tobs)[None, :] - 1e-15).mean(0) >= 0.05]
    return (acc.min(), acc.max()) if acc.size else (np.nan, np.nan)


F0, muF = OBS["epi10"][1], MU["epi10"][1]
sd = zE.std(ddof=1)
sdz, sdf = zE[:, :-1].std(ddof=1), F0[:, :-1].std(ddof=1)
CELLS = {sp: dict(fe=fe, yt=demean(Y, fe), mo=demean(muE / sd, fe), zo=demean(zE / sd, fe)) for sp, fe in SPECS.items()}
PLAC = {sp: dict(fe=fe, yt=demean(Y[:, :-1], fe),
                 mo=np.column_stack([demean(muE[:, :-1] / sdz, fe), demean(muF[:, :-1] / sdf, fe)])) for sp, fe in SPECS.items()}


def stat(S_: dict, G: np.ndarray) -> tuple:
    x = demean(G / sd, S_["fe"]) - S_["mo"]
    dd = x @ x
    return (x @ S_["yt"]) / dd, (x @ S_["zo"]) / dd


def plac(S_: dict, G: np.ndarray, F: np.ndarray) -> tuple:
    A = np.column_stack([demean(G[:, :-1] / sdz, S_["fe"]), demean(F[:, :-1] / sdf, S_["fe"])]) - S_["mo"]
    return np.linalg.lstsq(A, S_["yt"], rcond=None)[0], A


rng = np.random.default_rng(SEED_RI)
RS, RP = {sp: [] for sp in SPECS}, {sp: [] for sp in SPECS}
for b in range(NRI):
    G_, F_ = expo(draw(rng), full=False)["epi10"]
    for sp in SPECS:
        RS[sp].append(stat(CELLS[sp], G_))
        RP[sp].append(plac(PLAC[sp], G_, F_)[0])
    if (b + 1) % 500 == 0:
        log.info(f"  RI: {b + 1}/{NRI} draws")
OUT = []
ybar_p = Y[:, :-1].mean()
for sp in SPECS:
    S_ = CELLS[sp]
    a, c = stat(S_, zE)
    R = np.array(RS[sp])
    x = S_["zo"] - S_["mo"]
    se, Gn = cl_se(x[:, None], S_["yt"] - a * x, np.repeat(kab, nw))
    t_ = stats.t.ppf(0.975, Gn - 1)
    lo, hi = inv_ci(a, c, R[:, 0], R[:, 1])
    sd0 = R[:, 0].std(ddof=1)
    bb, A = plac(PLAC[sp], zE, F0)
    sep, _ = cl_se(A, PLAC[sp]["yt"] - A @ bb, np.repeat(kab, nw - 1))
    d = np.array(RP[sp])[:, 1]
    OUT.append(dict(indeks="Promotor tanpa kedalaman", spek=sp, b=a, pct_rata=100 * a / ybar, se_kab=se[0],
                    lo_kab=a - t_ * se[0], hi_kab=a + t_ * se[0], p_ri=float((np.abs(R[:, 0]) >= abs(a) - 1e-15).mean()),
                    lo_ri=lo, hi_ri=hi, ri_tepi_grid=int(lo <= GRID.min() + 1e-9 or hi >= GRID.max() - 1e-9), sd_nol=sd0,
                    mde_pp=2.8 * sd0, mde_pct=100 * 2.8 * sd0 / ybar, n_satuan=N, n_gelombang=nw, n_kab=Gn, rata_y=ybar,
                    sd_indeks=sd, sumber="p65 (D97)", plasebo_b=bb[1],
                    plasebo_p_ri=float((np.abs(d - d.mean()) >= abs(bb[1] - d.mean()) - 1e-15).mean()), sumber_mde="p65 (D97)",
                    plasebo_se_kab=sep[1], plasebo_pct_rata=100 * bb[1] / ybar_p, plasebo_sd_nol=d.std(ddof=1), n_tarikan=NRI))
OUTdf = pd.DataFrame(OUT)
with pd.option_context("display.width", 320, "display.max_columns", 40):
    log.info("TWFE 2011-2024 on the promotor index without depth, per SD of the recentred stock (EXPLORATORY, D97):\n"
             + OUTdf.drop(columns=["sumber", "sumber_mde"]).round(4).to_string(index=False))
OUTdf.to_csv(OUT_TAB / "p65_twfe.csv", index=False)

P63 = pd.read_csv(K.TAB / "p63_banding_empat.csv")
log.info(f"p63_banding_empat.csv read as is, sha256 {K.sha256(K.TAB / 'p63_banding_empat.csv')}")
assert len(P63) == 10 and (P63.indeks == "Promotor").sum() == 2 and (P63.n_satuan == N).all()
T = P63.copy()
T["indeks"] = T.indeks.replace({"Promotor": "Promotor dengan kedalaman"})
ordr = ["MMI ShakeMap", "Promotor dengan kedalaman", "Promotor tanpa kedalaman", "PGA (usulan p59)", "Allen V", "Allen VI"]
T = pd.concat([T, OUTdf[list(P63.columns)]], ignore_index=True)
T["_o"] = T.indeks.map({k: i for i, k in enumerate(ordr)})
assert T._o.notna().all() and len(T) == 12
T = T.sort_values(["spek", "_o"], kind="stable").drop(columns="_o").reset_index(drop=True)
old = T[T.sumber != "p65 (D97)"].assign(indeks=lambda d_: d_.indeks.replace({"Promotor dengan kedalaman": "Promotor"}))
mrg = old.merge(P63, on=["indeks", "spek"], suffixes=("", "_p63"))
num = [c for c in P63.columns if c not in ("indeks", "spek", "sumber", "sumber_mde")]
cek("G3 the ten rows taken from p63_banding_empat.csv are unchanged (numeric columns identical)", f"{len(mrg)} rows",
    len(mrg) == 10 and all(np.array_equal(mrg[c].to_numpy(), mrg[f"{c}_p63"].to_numpy(), equal_nan=True) for c in num))
with pd.option_context("display.width", 320, "display.max_columns", 40):
    log.info("combined table, 17,505 units, waves 2011-2024 (EXPLORATORY):\n" + T.drop(columns=["sumber", "sumber_mde", "ri_tepi_grid",
             "n_satuan", "n_gelombang", "n_kab", "rata_y", "sd_indeks", "sd_nol"]).round(3).to_string(index=False))
T.to_csv(OUT_TAB / "p65_banding_enam.csv", index=False)

if not SMOKE:                                   # temporary file for reghdfe: internal numeric unit id only
    fr = [pd.DataFrame({"uid": uid, "wave": w, "prov": prov_i, "kab": kab, "y": Y[:, j], "z_epi10": zE[:, j],
                        "mu_epi10": muE[:, j]}) for j, w in enumerate(B11)]
    tmp = K.V2 / "3. temp" / "p65_twfe.dta"
    pd.concat(fr, ignore_index=True).to_stata(tmp, write_index=False, version=118)
    log.info(f"temporary file for reghdfe written: {tmp.name} ({N * nw:,} rows)")
pd.DataFrame(CEK).to_csv(OUT_TAB / "p65_cek.csv", index=False)
for f in ("p65_deskripsi.csv", "p65_korelasi.csv", "p65_twfe.csv", "p65_banding_enam.csv"):
    log.info(f"output {f}  sha256 {K.sha256(OUT_TAB / f)}")
log.info("# done; no decomposition of the index was paired with the outcome")
