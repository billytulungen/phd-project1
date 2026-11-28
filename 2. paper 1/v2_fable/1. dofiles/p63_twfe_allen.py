"""
p63_twfe_allen.py  (v2_fable; deviation D96, logged in log_deviasi_v3.md BEFORE this code; EXPLORATORY, outside any
frozen PAP; requested by Billy on 23 Nov 2026)
-----------------
TWFE of PODES perkelahian massal (y = 100 x indicator), waves 2011-2024, on the TOTAL Allen index of D95 (p62):
  allen_V  : sum 2^(-a/6) max(0, MMI_hat - 5)                 (main cell)
  allen_VI : sum 2^(-a/6) 1{MMI_hat >= 6} (MMI_hat - 5)       (threshold-VI cell)
one regression per stock, set up exactly as D93 / p59: the 17,505 balanced B11 KRB 4 units, no PODES data from
before 2011, no PODES controls; spec (1) unit + wave effects, spec (2) unit + province x wave effects.
Recentring: mu of D95 (2,000 counterfactual catalogues, seed 20261210, draw() of p41), recomputed here with the same
draw stream and checked against p62_indeks_allen.parquet; stock divided by its SD on the sample.
Per cell: beta (pp per SD), % of mean y, district-clustered SE (G/(G-1)), t(G-1) 95% interval, two-sided RI p and 95%
RI set by test inversion under a constant effect (5,000 catalogues, seed 20261212; formulas of p41), MDE by the D87
rule (2.8 x SD of the null coefficients). Placebo as p59 (component of quakes after enumeration t up to the next,
weight 1, recentred, entered with the stock; wave 2024 dropped; RI p centred).
Combined table p63_banding_empat.csv: MMI ShakeMap, promotor and PGA ("usulan") are READ from p59_twfe_2011.csv (not
recomputed); Allen V and VI from this script; the MDE of Allen V is taken from D95 (p62_g2.csv) and checked equal.
The z_max / z_ulang decomposition is NOT paired with the outcome.
The Allen kernel, Kern class, weights and draw() come from p62 (its code up to the toy check is executed, not copied).
Input : as p62; 4. cleandata/{p62_indeks_allen.parquet, p04_ide3_krb_B11.dta}; 5. output/tables/{p59_twfe_2011.csv, p62_g2.csv}
Output: 5. output/tables/{p63_twfe_allen.csv, p63_banding_empat.csv} (aggregates only); 3. temp/p63_twfe.dta
        (temporary input of p63_reghdfe.do, deleted by the caller); 2. log/p63_twfe_allen.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p63_twfe_allen.py"   (smoke: P63_SMOKE=1 P63_OUT=dir)
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
src = (HERE / "p62_indeks_allen.py").read_text()
head = src[src.index("import hashlib\n"):src.index("# ── toy check: one unit, two sequences")]
for a, b, n in (('"p62_indeks_allen" + ("_smoke" if SMOKE else "")', '"p63_twfe_allen" + ("_smoke" if SMOKE else "")', 1),
                ('os.environ.get("P62_SMOKE", "0")', 'os.environ.get("P63_SMOKE", "0")', 1),
                ('os.environ["P62_OUT"]', 'os.environ["P63_OUT"]', 1)):
    assert head.count(a) == n, a
    head = head.replace(a, b)
g: dict = {"__name__": "p62_head", "__file__": str(HERE / "p62_indeks_allen.py")}
exec(compile(head, "p62_head", "exec"), g)
log, K, cek, CEK, SMOKE = g["log"], g["K"], g["cek"], g["CEK"], g["SMOKE"]
UID, tq, EN, WAVES, NW, NU, NQ = (g[k] for k in ("UID", "tq", "EN", "WAVES", "NW", "NU", "NQ"))
draw, w_gmpe, T_MULAI, au, aq, av = (g[k] for k in ("draw", "w_gmpe", "T_MULAI", "au", "aq", "av"))
NMU, NRI, SEED_MU, SEED_RI, OUT_TAB, HALF, B11, cB = (g[k] for k in ("NMU", "NRI", "SEED_MU", "SEED_RI", "OUT_TAB", "HALF", "B11", "cB"))
log.info("p63: p62 code executed up to the toy check (Allen kernel on all KRB 3-4 units, weights, draw())")
GRID = np.round(np.arange(-8.0, 8.0 + 1e-9, 0.005), 3)
IDX = ["allen_V", "allen_VI"]
SPECS = {"1_FE": "N", "2_ProvGel": "P"}

# ── sample of p59: balanced B11 panel, nothing from before 2011 ──────────────────────────────────────────────
S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = S.pivot(index="uid", columns="wave", values="y")
Yw = Yw[Yw.notna().all(axis=1)]
U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
uid, Y, kab = Yw.index.to_numpy(), Yw.to_numpy(float), U1.kabn.to_numpy()
assert [int(c) for c in Yw.columns] == B11
N, nw = len(uid), len(cB)
ROWS = pd.Index(UID).get_indexer(uid)
assert (ROWS >= 0).all() and N == 17505
prov_i = np.unique(U1.prov.to_numpy(), return_inverse=True)[1]
prov_n = np.bincount(prov_i).astype(float)
ybar = Y.mean()
log.info(f"sample: {N:,} units, {len(np.unique(kab))} districts, {len(prov_n)} provinces, waves {B11}, mean y {ybar:.4f}")
m6 = av >= 1.0
KK = {"allen_V": sparse.csr_matrix((av, (au, aq)), shape=(NU, NQ))[ROWS],
      "allen_VI": sparse.csr_matrix((av[m6], (au[m6], aq[m6])), shape=(NU, NQ))[ROWS]}


def w_fut(t: np.ndarray) -> np.ndarray:
    """Weight 1 for quakes after the wave-t enumeration start up to the next one (last wave: zero, not used)."""
    W = np.zeros((len(t), NW))
    for c in range(NW - 1):
        W[:, c] = ((t > EN[c]) & (t <= EN[c + 1]) & (t >= T_MULAI)).astype(float)
    return W


def expo(t: np.ndarray) -> dict:
    """Stock and future component (N x 5, B11 waves) of the two Allen cells for one catalogue."""
    Wg, Wf = w_gmpe(t, HALF)[:, cB], w_fut(t)[:, cB]
    return {k: (np.asarray(KK[k] @ Wg), np.asarray(KK[k] @ Wf)) for k in IDX}


OBS = expo(tq)
rng = np.random.default_rng(SEED_MU)
MU = {k: [np.zeros((N, nw)), np.zeros((N, nw))] for k in IDX}
for b in range(NMU):
    E_ = expo(draw(rng))
    for k in IDX:
        MU[k][0] += E_[k][0]
        MU[k][1] += E_[k][1]
    if (b + 1) % 500 == 0:
        log.info(f"  mu: {b + 1}/{NMU}")
for k in IDX:
    MU[k][0] /= NMU
    MU[k][1] /= NMU
P62 = pd.read_parquet(K.CLEAN / "p62_indeks_allen.parquet")
P62 = P62[P62.uid.isin(uid)]
piv = lambda c: P62.pivot(index="uid", columns="wave", values=c).reindex(index=uid, columns=B11).to_numpy()  # noqa: E731
for k, cell in (("allen_V", "V"), ("allen_VI", "VI")):
    dz = np.abs(OBS[k][0] - piv(f"z_{cell}")).max()
    dm = np.abs(MU[k][0] - piv(f"mu_max_{cell}") - piv(f"mu_ulang_{cell}")).max()
    cek(f"F1 {k}: stock = p62_indeks_allen.parquet (max |diff|); mu = D95 (max |diff|; full run only)", f"{dz:.2e}; {dm:.2e}",
        dz < 1e-10 and (SMOKE or dm < 1e-10))
df_, dmf = np.abs(OBS["allen_V"][1][:, :-1] - piv("depan_V")[:, :-1]).max(), np.abs(MU["allen_V"][1][:, :-1] - piv("mu_depan_V")[:, :-1]).max()
cek("F2 allen_V placebo component and its mu = p62 (max |diff|; mu full run only)", f"{df_:.2e}; {dmf:.2e}",
    df_ < 1e-10 and (SMOKE or dmf < 1e-10))
del P62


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


CELLS, PLAC = {}, {}
for sp, fe in SPECS.items():
    for k in IDX:
        sd = OBS[k][0].std(ddof=1)
        CELLS[sp, k] = dict(fe=fe, sd=sd, yt=demean(Y, fe), mo=demean(MU[k][0] / sd, fe), zo=demean(OBS[k][0] / sd, fe))
        sdz, sdf = OBS[k][0][:, :-1].std(ddof=1), OBS[k][1][:, :-1].std(ddof=1)
        PLAC[sp, k] = dict(fe=fe, sdz=sdz, sdf=sdf, yt=demean(Y[:, :-1], fe),
                           mo=np.column_stack([demean(MU[k][0][:, :-1] / sdz, fe), demean(MU[k][1][:, :-1] / sdf, fe)]))


def stat(S_: dict, G: np.ndarray) -> tuple:
    x = demean(G / S_["sd"], S_["fe"]) - S_["mo"]
    dd = x @ x
    return (x @ S_["yt"]) / dd, (x @ S_["zo"]) / dd


def plac(S_: dict, G: np.ndarray, F: np.ndarray) -> tuple:
    A = np.column_stack([demean(G[:, :-1] / S_["sdz"], S_["fe"]), demean(F[:, :-1] / S_["sdf"], S_["fe"])]) - S_["mo"]
    return np.linalg.lstsq(A, S_["yt"], rcond=None)[0], A


rng = np.random.default_rng(SEED_RI)
RS = {key: [] for key in CELLS}
RP = {key: [] for key in PLAC}
for b in range(NRI):
    E_ = expo(draw(rng))
    for key, S_ in CELLS.items():
        RS[key].append(stat(S_, E_[key[1]][0]))
    for key, S_ in PLAC.items():
        RP[key].append(plac(S_, *E_[key[1]])[0])
    if (b + 1) % 500 == 0:
        log.info(f"  RI: {b + 1}/{NRI} draws")

OUT = []
for (sp, k), S_ in CELLS.items():
    a, c = stat(S_, OBS[k][0])
    R = np.array(RS[sp, k])
    x = S_["zo"] - S_["mo"]
    se, G_ = cl_se(x[:, None], S_["yt"] - a * x, np.repeat(kab, nw))
    t_ = stats.t.ppf(0.975, G_ - 1)
    lo, hi = inv_ci(a, c, R[:, 0], R[:, 1])
    sd0 = R[:, 0].std(ddof=1)
    OUT.append(dict(jenis="utama", indeks=k, spek=sp, b=a, pct_rata=100 * a / ybar, se_kab=se[0], lo_kab=a - t_ * se[0],
                    hi_kab=a + t_ * se[0], p_ri=float((np.abs(R[:, 0]) >= abs(a) - 1e-15).mean()), lo_ri=lo, hi_ri=hi,
                    ri_tepi_grid=int(lo <= GRID.min() + 1e-9 or hi >= GRID.max() - 1e-9), sd_nol=sd0, mde_pp=2.8 * sd0,
                    mde_pct=100 * 2.8 * sd0 / ybar, n_satuan=N, n_gelombang=nw, n_kab=G_, rata_y=ybar,
                    sd_indeks=S_["sd"], n_tarikan=NRI))
ybar_p = Y[:, :-1].mean()
for (sp, k), S_ in PLAC.items():
    bb, A = plac(S_, *OBS[k])
    se, G_ = cl_se(A, S_["yt"] - A @ bb, np.repeat(kab, nw - 1))
    d = np.array(RP[sp, k])[:, 1]
    t_ = stats.t.ppf(0.975, G_ - 1)
    OUT.append(dict(jenis="plasebo_F", indeks=k, spek=sp, b=bb[1], pct_rata=100 * bb[1] / ybar_p, se_kab=se[1],
                    lo_kab=bb[1] - t_ * se[1], hi_kab=bb[1] + t_ * se[1],
                    p_ri=float((np.abs(d - d.mean()) >= abs(bb[1] - d.mean()) - 1e-15).mean()), sd_nol=d.std(ddof=1),
                    n_satuan=N, n_gelombang=nw - 1, n_kab=G_, rata_y=ybar_p, sd_indeks=S_["sdf"], n_tarikan=NRI))
P59 = pd.read_csv(K.TAB / "p59_twfe_2011.csv")
OUTdf = pd.DataFrame(OUT)[list(P59.columns)]
with pd.option_context("display.width", 320, "display.max_columns", 40):
    log.info("TWFE 2011-2024 on the total Allen index, per SD of the recentred stock (EXPLORATORY, D96):\n"
             + OUTdf[OUTdf.jenis == "utama"].drop(columns="jenis").round(4).to_string(index=False))
    log.info("placebo: future component, last wave dropped:\n" + OUTdf[OUTdf.jenis == "plasebo_F"].drop(
        columns=["jenis", "lo_ri", "hi_ri", "ri_tepi_grid", "mde_pp", "mde_pct"]).round(4).to_string(index=False))
OUTdf.to_csv(OUT_TAB / "p63_twfe_allen.csv", index=False)

# ── combined table: three indices read from p59 (not recomputed), Allen from here ────────────────────────────
log.info(f"p59_twfe_2011.csv read as is, sha256 {K.sha256(K.TAB / 'p59_twfe_2011.csv')}")
assert (P59.n_satuan == N).all() and np.allclose(P59[P59.jenis == "utama"].rata_y, ybar)
ALL = pd.concat([P59.assign(sumber="p59_twfe_2011.csv (D93), dibaca"), OUTdf.assign(sumber="p63 (D96)")], ignore_index=True)
main = ALL[ALL.jenis == "utama"].drop(columns=["jenis", "n_tarikan"])
pl = ALL[ALL.jenis == "plasebo_F"][["indeks", "spek", "b", "p_ri"]].rename(columns={"b": "plasebo_b", "p_ri": "plasebo_p_ri"})
T = main.merge(pl, on=["indeks", "spek"], validate="1:1")
T["sumber_mde"] = np.where(T.indeks == "allen_V", "p62_g2.csv (D95)", np.where(T.indeks == "allen_VI", "p63 (D96)", "p59 (D93)"))
if not SMOKE:
    G2 = pd.read_csv(K.TAB / "p62_g2.csv").query("koef == 'beta_total'").set_index("spek")
    for i in T.index[T.indeks == "allen_V"]:
        d_ = abs(T.loc[i, "mde_pp"] / G2.mde_pp[T.loc[i, "spek"]] - 1)
        cek(f"F3 allen_V {T.loc[i, 'spek']}: MDE here = D95 p62_g2.csv (relative diff)", f"{d_:.2e}", d_ < 1e-9)
        T.loc[i, ["mde_pp", "mde_pct"]] = G2.mde_pp[T.loc[i, "spek"]], G2.mde_pct[T.loc[i, "spek"]]
ch = T[T.sumber.str.startswith("p59")].merge(P59[P59.jenis == "utama"], on=["indeks", "spek"], suffixes=("", "_p59"))
assert len(ch) == 6 and all((ch[c] == ch[f"{c}_p59"]).all() for c in ("b", "se_kab", "p_ri", "lo_ri", "hi_ri", "mde_pp"))
cek("F4 MMI, promotor and PGA rows of the combined table are the p59 rows unchanged", "6 rows identical", True)
T["indeks"] = T.indeks.map({"mmi": "MMI ShakeMap", "prom": "Promotor", "usulan": "PGA (usulan p59)", "allen_V": "Allen V",
                            "allen_VI": "Allen VI"})
T = T.sort_values(["spek", "indeks"], key=lambda s: s.map({"MMI ShakeMap": 0, "Promotor": 1, "PGA (usulan p59)": 2, "Allen V": 3,
                                                           "Allen VI": 4}) if s.name == "indeks" else s, kind="stable")
T = T.sort_values("spek", kind="stable").reset_index(drop=True)
with pd.option_context("display.width", 320, "display.max_columns", 40):
    log.info("combined table, 17,505 units, waves 2011-2024 (EXPLORATORY):\n" + T.drop(columns=["sumber", "sumber_mde", "ri_tepi_grid",
             "n_satuan", "n_gelombang", "n_kab", "rata_y", "sd_indeks", "sd_nol"]).round(3).to_string(index=False))
T.to_csv(OUT_TAB / "p63_banding_empat.csv", index=False)

if not SMOKE:                                   # temporary file for reghdfe: internal numeric unit id only
    fr = []
    for j, w in enumerate(B11):
        df = pd.DataFrame({"uid": uid, "wave": w, "prov": prov_i, "kab": kab, "y": Y[:, j]})
        for k in IDX:
            df[f"z_{k}"], df[f"mu_{k}"] = OBS[k][0][:, j], MU[k][0][:, j]
        fr.append(df)
    tmp = K.V2 / "3. temp" / "p63_twfe.dta"
    pd.concat(fr, ignore_index=True).to_stata(tmp, write_index=False, version=118)
    log.info(f"temporary file for reghdfe written: {tmp.name} ({N * nw:,} rows)")
pd.DataFrame(CEK).to_csv(OUT_TAB / "p63_cek.csv", index=False)
for f in ("p63_twfe_allen.csv", "p63_banding_empat.csv"):
    log.info(f"output {f}  sha256 {K.sha256(OUT_TAB / f)}")
log.info("# done; z_max / z_ulang were not paired with the outcome")
