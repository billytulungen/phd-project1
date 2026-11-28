"""
d38_estimator_gabungan_v4.py  (v2_fable; deviation D22, logged in log_deviasi_v3.md 10:02 before this code)
----------------------------
Combined bias-handling estimator for A1 (dCdH-P FE, KRB 3-4, MMI >= VI):
  (i)   comparator cells = province x status of the outcome at F-2 (0, 1, none);
  (ii)  outcome-regression adjustment for the 13 2005 covariates of d34: per cohort F and horizon, comparator dy is
        regressed on the covariates within cell (cell fixed effects); the switcher counterfactual is the cell mean of
        comparator dy + (x - cell mean of comparator x) beta; units with any missing covariate are excluded;
  (iii) overlap >= 30 (main) and all cells;
  (iv)  time recentering on the d34 draws (same npz), conditional RI (+-25% of observed switchers) = main; CV3 beside.
Reading rule: PAP v4 §3 on D22 overlap 30, conditional RI. Stop rule: last PODES handling specification.
Identity: with adjustment off and no covariate exclusion, the estimator reproduces dcdh_g / d24.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d34_tarikan_waktu_v4.npz, d34_mu_v4.parquet,
        d24_kovariat2005_v3.dta}, 5. output/tables/d24_utama_v3.csv
Output: 5. output/tables/d38_gabungan_v4.csv, d38_tarikan_v4.csv ; log 2. log/d38_estimator_gabungan_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d38_estimator_gabungan_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d31_endogenitas_v3 import dcdh_g  # noqa: E402

log = K.get_log("d38_estimator_gabungan_v4")
T, MINC, ESTAR, TOL, SEED = 7, 30, 17, 1e-8, 20261115
TQ, TQ1 = stats.t.ppf(0.975, ESTAR - 1), stats.t.ppf(0.95, ESTAR - 1)
KEYS = [("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")]
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, ep = U1.prov.to_numpy(int), U1.ep_fe.to_numpy(int)
Yraw, Y0, D0 = wide("y"), wide("y_fe"), wide("d_fe").astype(int)
ti = np.arange(T)[None, :]
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
log.info(f"A1 population {n:,}; units with any missing 2005 covariate {int((~np.isfinite(X).all(1)).sum()):,}")


def cell_fm2(Y: np.ndarray) -> np.ndarray:
    """province x status of Y at F-2 (column t holds Y[:, t-1]); 2 = none."""
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return prov[:, None] * 3 + s


def dcdh_x(Y, D, cell, Xm, minc, adj=True, L_=2, P_=1):
    """dCdH-type DID_l with comparator cells and within-cell outcome-regression adjustment on Xm (n, k)."""
    n_, T_ = Y.shape
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T_ + 99)
    sw = (D1 == 0) & (F < T_) & (F >= 1)
    base0 = D1 == 0
    xok = np.isfinite(Xm).all(1)
    cell2 = cell if cell.ndim == 2 else np.repeat(cell[:, None], T_, axis=1)
    excl = {}
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1]) & xok
        ca = cell2[:, f - 1]
        cs = np.unique(ca[sw & (F == f) & ok])
        cc = ca[base0 & (F > f) & ok]
        cnt = pd.Series(cc).value_counts()
        excl[f] = [c for c in cs if cnt.get(c, 0) < minc]
    out = {"n_sel_dibuang": sum(len(v) for v in excl.values())}
    for kind, rng in (("Effect", range(1, L_ + 1)), ("Placebo", range(1, P_ + 1))):
        for l in rng:
            num = den = ybase = 0.0
            for f in np.unique(F[sw]):
                a = f - 1
                b = f - 1 + l if kind == "Effect" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T_ or lim >= T_:
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy) & xok
                if kind == "Placebo":
                    ok &= np.isfinite(Y[:, lim])
                ca = cell2[:, a]
                s_i = sw & (F == f) & ok & ~np.isin(ca, excl.get(f, []))
                c_i = base0 & (F > lim) & ok & np.isin(ca, np.unique(ca[s_i]))
                s_i &= np.isin(ca, np.unique(ca[c_i]))
                if not s_i.any():
                    continue
                uc, inv = np.unique(ca[c_i], return_inverse=True)
                cnt = np.bincount(inv)
                my = np.bincount(inv, weights=dy[c_i]) / cnt
                Xc = Xm[c_i]
                mx = np.vstack([np.bincount(inv, weights=Xc[:, q]) for q in range(Xc.shape[1])]).T / cnt[:, None]
                if adj:
                    beta = np.linalg.lstsq(Xc - mx[inv], dy[c_i] - my[inv], rcond=None)[0]
                else:
                    beta = np.zeros(Xc.shape[1])
                js = np.searchsorted(uc, ca[s_i])
                pred = my[js] + (Xm[s_i] - mx[js]) @ beta
                num += (dy[s_i] - pred).sum()
                den += int(s_i.sum())
                ybase += Y[s_i, a].sum()
            out[f"{kind}_{l}"] = num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
            out[f"Ybase_{kind}_{l}"] = ybase / den if den else np.nan
    return out


def att(r):
    n0, n1 = r["N_Effect_1"], r["N_Effect_2"]
    return (n0 * r["Effect_1"] + n1 * r["Effect_2"]) / (n0 + n1)


# identity: no adjustment, no covariate exclusion, province cells -> d24 / dcdh_g
Z0 = np.zeros((n, 1))
M24 = pd.read_csv(K.TAB / "d24_utama_v3.csv")
M24 = M24[M24.desain == "fe"]
for minc in (0, MINC):
    r = dcdh_x(Y0, D0, prov, Z0, minc, adj=False)
    g = dcdh_g(Y0, D0, prov, minc=minc, L_=2, P_=1)
    for k, h in KEYS:
        assert abs(r[k] - g[k]) < 1e-12, (minc, k, r[k], g[k])
log.info("check: dcdh_x without adjustment reproduces dcdh_g (province cells, overlap 0 and 30, l=0,1, placebo)")


def stat(Y, D, adj=True):
    cell = cell_fm2(Y)
    o = {}
    for minc in (0, MINC):
        r = dcdh_x(Y, D, cell, X, minc, adj=adj)
        for k, h in KEYS:
            o[f"{h}|{minc}"] = 100 * r[k]
        o[f"ATT|{minc}"] = 100 * att(r)
        o[f"N0|{minc}"], o[f"N1|{minc}"], o[f"Np|{minc}"] = r["N_Effect_1"], r["N_Effect_2"], r["N_Placebo_1"]
        o[f"base|{minc}"] = 100 * r["Ybase_Effect_1"]
        o[f"drop|{minc}"] = r["n_sel_dibuang"]
    return o


obs = stat(Y0, D0, adj=True)
obs_na = stat(Y0, D0, adj=False)
log.info("observed D22 (adjusted): " + str({k: round(v, 3) for k, v in obs.items()}))
log.info("observed D22 without covariate adjustment, same sample: " + str({k: round(v, 3) for k, v in obs_na.items()}))

Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = (nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW)
draws = []
for b in range(len(Gb)):
    Y = np.where((ti < Cb[b][:, None]) & ~Db[b][:, None], Yraw, np.nan)
    Dd = ((Gb[b][:, None] > 0) & (ti >= Gb[b][:, None])).astype(int)
    draws.append(stat(Y, Dd))
    if (b + 1) % 200 == 0:
        log.info(f"  {b + 1}/{len(Gb)} draws")
DR = pd.DataFrame(draws)
DR["n_berpindah_tarikan"] = nsw
DR.to_csv(K.TAB / "d38_tarikan_v4.csv", index=False)

# CV3 leave-one-earthquake-out on the observed assignment
eps = sorted(int(e) for e in np.unique(ep[(D0.max(1) > 0) & (D0[:, 0] == 0)]) if e > 0)
reps = []
for e in eps:
    Yk = Y0.copy()
    Yk[ep == e] = np.nan
    reps.append(stat(Yk, D0))
RP = pd.DataFrame(reps, index=eps)

rows = []
for minc in (MINC, 0):
    for h in ("k=-2", "l=0", "l=1", "ATT"):
        key = f"{h}|{minc}"
        v = obs[key]
        loo = RP[key].to_numpy(float)
        loo = loo[np.isfinite(loo)]
        c = loo[np.abs(loo - v) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum()))
        r = dict(aturan_overlap=minc, horizon=h, tau_hat=v, tanpa_kovariat=obs_na[key], se_cv3=se,
                 lo_cv3=v - TQ * se, hi_cv3=v + TQ * se, p_cv3=float(2 * stats.t.sf(abs(v / se), ESTAR - 1)),
                 N=obs.get(f"{dict(zip(['k=-2', 'l=0', 'l=1'], ['Np', 'N0', 'N1'])).get(h, 'N0')}|{minc}"),
                 gempa_loo_min=int(RP[key].idxmin()), loo_min=float(RP[key].min()),
                 gempa_loo_max=int(RP[key].idxmax()), loo_max=float(RP[key].max()))
        for nm, s in (("bersyarat", sel), ("tanpa_syarat", np.ones(len(Gb), bool))):
            d = DR.loc[s, key].to_numpy(float)
            d = d[np.isfinite(d)]
            m, sd = d.mean(), d.std(ddof=1)
            rc = v - m
            r.update({f"rc_{nm}": rc, f"lo_{nm}": rc - TQ * sd, f"hi_{nm}": rc + TQ * sd, f"sd_{nm}": sd,
                      f"p_{nm}": float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()), f"tarikan_{nm}": len(d)})
            if nm == "bersyarat":
                r["tanda_stabil"] = bool(np.all(np.sign(loo - m) == np.sign(rc)))
        rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d38_gabungan_v4.csv", index=False)
log.info("D22 combined estimator (pp):\n" + R.round(3).T.to_string())

# PAP v4 §3 on overlap 30, conditional RI
g = R[R.aturan_overlap == MINC].set_index("horizon")
pl = g.loc["k=-2"]
theta = abs(pl.rc_bersyarat) + TQ1 * pl.sd_bersyarat
for h in ("l=0", "l=1"):
    e = g.loc[h]
    c1 = (e.lo_bersyarat > 0 or e.hi_bersyarat < 0) and e.p_bersyarat < 0.05
    c2 = pl.p_bersyarat > 0.10
    c3 = theta < abs(e.rc_bersyarat)
    c4 = bool(e.tanda_stabil)
    lab = "konsisten dengan efek kausal" if (c1 and c2 and c3 and c4) else (
        "bukti awal" if c1 else "nol berbatas")
    log.info(f"PAP v4 §3 {h}: (1) {c1} (2) {c2} [placebo p {pl.p_bersyarat:.3f}] (3) {c3} [theta* {theta:.2f} vs "
             f"|tau| {abs(e.rc_bersyarat):.2f}] (4) {c4} -> {lab}")
log.info("# done")
