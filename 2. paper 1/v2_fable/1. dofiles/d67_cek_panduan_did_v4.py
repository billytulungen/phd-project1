"""
d67_cek_panduan_did_v4.py  (v2_fable; deviation D39, logged in log_deviasi_v3.md before this code)
----------------------
Main estimator D22 (d38) checked against the design guide of de Chaisemartin and D'Haultfoeuille
(credible-answers, whichDIDshouldIuse): the raw treatment (shaking >= VI between two waves) is binary and non-absorbing
with staggered first switches, for which the guide recommends first-time switchers against not-yet-switchers with
period-one treatment held equal. Two departures of D22 from that baseline form are checked:
  (a) nocens : no censoring at a second shaking (the effect at l includes any later shaking, as in did_multiplegt_dyn);
  (b) nopre01: units shaken at MMI >= VI between 1990 and March 2001 (pre-panel treatment) are dropped.
Everything else as D22 (cells, overlap 30, 13 covariates, recentring, conditional RI, t16, CV3).
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d01_panel_satuan_v3.parquet,
        d34_tarikan_waktu_v4.npz, d34_mu_v4.parquet, d24_kovariat2005_v3.dta}, 5. output/tables/d38_gabungan_v4.csv
Output: 5. output/tables/d67_cek_panduan_did_v4.csv ; log 2. log/d67_cek_panduan_did_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d67_cek_panduan_did_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d67_cek_panduan_did_v4")
T, MINC, ESTAR, TOL, SEED = 7, 30, 17, 1e-8, 20261115
TQ = stats.t.ppf(0.975, ESTAR - 1)
KEYS = [("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")]
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
P = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet", columns=["unit_id", "wave", "n_vil", "conf_any",
                                                                         "conf_any_max"])
n_before = len(L)
L = L.merge(P, on=["unit_id", "wave"], how="left", validate="1:1")
assert len(L) == n_before
assert np.allclose(L.y.fillna(-9), L.conf_any.fillna(-9)), "d10 y is not the d01 strict mean"
assert (L.conf_any.isna() == L.conf_any_max.isna()).all(), "strict mean and strict max differ in missingness"
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, ep = U1.prov.to_numpy(int), U1.ep_fe.to_numpy(int)
D0 = wide("d_fe").astype(int)
Yfe_old, Ymax, NV = wide("y_fe"), wide("conf_any_max"), wide("n_vil")
ti = np.arange(T)[None, :]
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
multi = (np.nan_to_num(NV, nan=1) > 1).any(1)
SH = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet")
pre_u = set(SH[(SH.mmi >= 6) & (SH.date < "2001-04-01")].unit_id)
pre01 = U1.unit_id.isin(pre_u).to_numpy()
drop_fe = U1.drop_fe.to_numpy().astype(bool)
log.info(f"units shaken >= VI before April 2001: {int(pre01.sum()):,}; dropped by D22 timing rules {int(drop_fe.sum()):,}")
log.info(f"A1 population {n:,}; units ever multi-village {int(multi.sum()):,}")
fin = np.isfinite(Yfe_old)
log.info(f"unit-waves with the D22 outcome observed {int(fin.sum()):,}; of which multi-village "
         f"{int((fin & (np.nan_to_num(NV) > 1)).sum()):,}; fractional "
         f"{int((fin & (Yfe_old > 0) & (Yfe_old < 1)).sum()):,}")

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


def stat(Y, D, adj=True):
    cell = cell_fm2(Y)
    o = {}
    for minc in (MINC,):
        r = dcdh_x(Y, D, cell, X, minc, adj=adj)
        for k, h in KEYS:
            o[f"{h}|{minc}"] = 100 * r[k]
        o[f"ATT|{minc}"] = 100 * att(r)
        o[f"N0|{minc}"], o[f"N1|{minc}"], o[f"Np|{minc}"] = r["N_Effect_1"], r["N_Effect_2"], r["N_Placebo_1"]
        o[f"base|{minc}"] = 100 * r["Ybase_Effect_1"]
        o[f"drop|{minc}"] = r["n_sel_dibuang"]
    return o




Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = np.where((nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW))[0]
eps = sorted(int(e) for e in np.unique(ep[(D0.max(1) > 0) & (D0[:, 0] == 0)]) if e > 0)
M38 = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
M38 = M38[M38.aturan_overlap == MINC].set_index("horizon")

# identity: the original outcome through this code reproduces D22 (d38, overlap 30)
o0 = stat(Yfe_old, D0)
for h in ("k=-2", "l=0", "l=1", "ATT"):
    assert abs(o0[f"{h}|{MINC}"] - M38.loc[h, "tau_hat"]) < 1e-9, (h, o0[f"{h}|{MINC}"], M38.loc[h, "tau_hat"])
log.info("check: original outcome reproduces D22 tau_hat at all horizons")

rows = []
for var in ("nocens", "nopre01"):
    Yy = wide("y")
    if var == "nocens":
        Y0 = np.where(~drop_fe[:, None], Yy, np.nan)
        kept = lambda b: ~Db[b][:, None] & np.ones((1, T), bool)
    else:
        Y0 = np.where(~pre01[:, None], Yfe_old, np.nan)
        kept = lambda b: (ti < Cb[b][:, None]) & ~Db[b][:, None] & ~pre01[:, None]
    assert np.all(np.isfinite(Yfe_old) <= np.isfinite(np.where(~drop_fe[:, None], Yy, np.nan)))
    wide_y = Yy
    obs = stat(Y0, D0)
    log.info(f"[{var}] observed: " + str({k: round(float(v), 3) for k, v in obs.items() if k.endswith(f"|{MINC}")}))
    draws = []
    for b in sel:
        Y = np.where(kept(b), wide_y, np.nan)
        Dd = ((Gb[b][:, None] > 0) & (ti >= Gb[b][:, None])).astype(int)
        draws.append(stat(Y, Dd))
    DR = pd.DataFrame(draws)
    reps = []
    for e in eps:
        Yk = Y0.copy()
        Yk[ep == e] = np.nan
        reps.append(stat(Yk, D0))
    RP = pd.DataFrame(reps, index=eps)
    for h in ("k=-2", "l=0", "l=1", "ATT"):
        key = f"{h}|{MINC}"
        v = obs[key]
        loo = RP[key].to_numpy(float)
        loo = loo[np.isfinite(loo)]
        c = loo[np.abs(loo - v) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum()))
        d = DR[key].to_numpy(float)
        d = d[np.isfinite(d)]
        m, sd = d.mean(), d.std(ddof=1)
        rc = v - m
        Nk = {"k=-2": "Np", "l=0": "N0", "l=1": "N1", "ATT": "N0"}[h]
        rows.append(dict(varian=var, horizon=h, tau_hat=v, rc=rc, lo=rc - TQ * sd, hi=rc + TQ * sd,
                         p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()), se_cv3=se,
                         lo_cv3=v - TQ * se, hi_cv3=v + TQ * se, N=obs[f"{Nk}|{MINC}"], base=obs[f"base|{MINC}"],
                         tarikan=len(d), d22_rc=M38.loc[h, "rc_bersyarat"], d22_lo=M38.loc[h, "lo_bersyarat"],
                         d22_hi=M38.loc[h, "hi_bersyarat"]))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d67_cek_panduan_did_v4.csv", index=False)
log.info("guide checks vs D22 (pp, recentred, conditional RI, t16):\n" + R.round(3).to_string(index=False))
for var in ("nocens", "nopre01"):
    g = R[R.varian == var].set_index("horizon")
    for h in ("k=-2", "l=0"):
        r = g.loc[h]
        ok = (r.d22_lo <= r.rc <= r.d22_hi) and (r.lo <= r.d22_rc <= r.hi)
        log.info(f"D39 rule [{var}] {h}: {r.rc:.2f} [{r.lo:.2f}; {r.hi:.2f}] vs D22 {r.d22_rc:.2f} "
                 f"[{r.d22_lo:.2f}; {r.d22_hi:.2f}] -> {'sejalan' if ok else 'BERBEDA'}")
log.info("# done")
