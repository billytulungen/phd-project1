"""
d65_adopsi_situs_v4.py  (v2_fable; deviation D38, logged in log_deviasi_v3.md before this code)
----------------------
Analyses of the 23 September version of the paper (billytulungen.com) re-run with the main estimator D22
(dCdH first exposure at MMI >= VI, KRB 3-4, comparison cells province x outcome status at F-2, overlap 30,
13 2005 covariates, recentring on the d34 time redraws, conditional RI (+-25%), t16 interval, CV3 beside).
Every outcome is observed only where the D22 outcome is observed (same censoring, exclusions and item response).
  A  own cells    : mass fight (= D22, identity asserted), fights between groups of residents (warga), theft,
                    robbery, assault; cells from each outcome's own status at F-2;
  B  common       : the same five outcomes on the unit-waves where all five are observed, cells from the mass-fight
                    status at F-2; differences theft - mass fight and theft - warga (same cells and sample, so the
                    difference of the estimates is the estimate on the difference, also in every redraw);
  C  gotong royong: most residents take part in public-purpose / misfortune gotong royong (2018-2024 only),
                    main cells (mass-fight status at F-2);
  D  moderator    : mass fight in units with strong hand-phone signal in 2005 (share of member villages >= 0.5) and
                    in the others, each with cells within the group; difference with RI from the redrawn differences.
Reading rule (D38): every estimate is reported; none is read as causal unless it meets the four conditions of D22.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d01_panel_satuan_v3.parquet,
        d64_butir_tambahan_v4.parquet, d34_tarikan_waktu_v4.npz, d34_mu_v4.parquet, d24_kovariat2005_v3.dta},
        5. output/tables/d38_gabungan_v4.csv
Output: 5. output/tables/d65_adopsi_situs_v4.csv ; log 2. log/d65_adopsi_situs_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d65_adopsi_situs_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d65_adopsi_situs_v4")
T, MINC, ESTAR, TOL, SEED = 7, 30, 17, 1e-8, 20261115
TQ = stats.t.ppf(0.975, ESTAR - 1)
KEYS = [("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")]
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
OUT5 = ["conf_any", "conf_warga", "crime_theft", "crime_robbery", "crime_assault"]

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
P = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet",
                    columns=["unit_id", "wave", "conf_any", "crime_theft", "crime_robbery", "crime_assault"])
B = pd.read_parquet(K.CLEAN / "d64_butir_tambahan_v4.parquet",
                    columns=["unit_id", "wave", "conf_warga", "gr_pub_hi", "gr_help_hi", "sig_strong05"])
n_before = len(L)
L = L.merge(P, on=["unit_id", "wave"], how="left", validate="1:1").merge(B, on=["unit_id", "wave"], how="left",
                                                                        validate="1:1")
assert len(L) == n_before and np.allclose(L.y.fillna(-9), L.conf_any.fillna(-9))
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, ep = U1.prov.to_numpy(int), U1.ep_fe.to_numpy(int)
D0 = wide("d_fe").astype(int)
Yfe = wide("y_fe")
RAW = {c: wide(c) for c in OUT5 + ["gr_pub_hi", "gr_help_hi"]}
sig = U1.sig_strong05.to_numpy(float)
GRP = {"strong": np.isfinite(sig) & (sig >= 0.5), "other": np.isfinite(sig) & (sig < 0.5)}
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
ti = np.arange(T)[None, :]
log.info(f"A1 population {n:,}; strong 2005 signal {int(GRP['strong'].sum()):,}, other {int(GRP['other'].sum()):,}, "
         f"signal missing {int((~GRP['strong'] & ~GRP['other']).sum()):,}")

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




def one(Y, D, cell):
    r = dcdh_x(Y, D, cell, X, MINC, adj=True)
    o = {h: 100 * r[k] for k, h in KEYS}
    o["ATT"] = 100 * att(r) if r["N_Effect_1"] + r["N_Effect_2"] > 0 else np.nan
    o["N"], o["Np"], o["base"] = r["N_Effect_1"], r["N_Placebo_1"], 100 * r["Ybase_Effect_1"]
    return o


def all_stats(D, keep):
    """keep: (n, T) bool, unit-waves inside the panel for this assignment (censoring, exclusions)."""
    base = np.where(keep & np.isfinite(RAW["conf_any"]), 1.0, np.nan)      # D22 outcome observed
    Y = {c: RAW[c] * base for c in RAW}
    out = {}
    for c in OUT5:
        out[("A", c)] = one(Y[c], D, cell_fm2(Y[c]))
    com = np.isfinite(np.stack([Y[c] for c in OUT5])).all(0)
    Yc = {c: np.where(com, Y[c], np.nan) for c in OUT5}
    cc = cell_fm2(Yc["conf_any"])
    for c in OUT5:
        out[("B", c)] = one(Yc[c], D, cc)
    for nm, a, b in (("theft-massfight", "crime_theft", "conf_any"), ("theft-warga", "crime_theft", "conf_warga")):
        out[("B", nm)] = {k: out[("B", a)][k] - out[("B", b)][k] for k in ("k=-2", "l=0", "l=1", "ATT")}
        out[("B", nm)].update(N=out[("B", a)]["N"], Np=out[("B", a)]["Np"], base=np.nan)
    cm = cell_fm2(Y["conf_any"])
    for c in ("gr_pub_hi", "gr_help_hi"):
        out[("C", c)] = one(Y[c], D, cm)
    for g, m in GRP.items():
        Yg = np.where(m[:, None], Y["conf_any"], np.nan)
        out[("D", g)] = one(Yg, D, cell_fm2(Yg))
    out[("D", "strong-other")] = {k: out[("D", "strong")][k] - out[("D", "other")][k] for k in ("k=-2", "l=0", "l=1",
                                                                                               "ATT")}
    out[("D", "strong-other")].update(N=np.nan, Np=np.nan, base=np.nan)
    return out


# observed assignment: keep = where the D22 outcome panel is defined (y_fe finite marks D22 observation)
keep0 = np.isfinite(Yfe) | np.isnan(RAW["conf_any"])
obs = all_stats(D0, keep0)
M38 = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
M38 = M38[M38.aturan_overlap == MINC].set_index("horizon")
for h in ("k=-2", "l=0", "l=1", "ATT"):
    assert abs(obs[("A", "conf_any")][h] - M38.loc[h, "tau_hat"]) < 1e-9, (h, obs[("A", "conf_any")][h])
log.info("check: mass fight with own cells reproduces D22 tau_hat at all horizons")
for k, v in obs.items():
    log.info(f"observed {k}: " + str({a: round(float(b), 3) for a, b in v.items()}))

Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = np.where((nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW))[0]
draws = []
for i, b in enumerate(sel):
    keep = (ti < Cb[b][:, None]) & ~Db[b][:, None]
    Dd = ((Gb[b][:, None] > 0) & (ti >= Gb[b][:, None])).astype(int)
    draws.append(all_stats(Dd, keep))
    if (i + 1) % 50 == 0:
        log.info(f"  {i + 1}/{len(sel)} draws")
eps = sorted(int(e) for e in np.unique(ep[(D0.max(1) > 0) & (D0[:, 0] == 0)]) if e > 0)
reps = {}
for e in eps:
    kp = keep0.copy()
    kp[ep == e] = False
    reps[e] = all_stats(D0, kp)

rows = []
for key, v in obs.items():
    for h in ("k=-2", "l=0", "l=1", "ATT"):
        t = v[h]
        if not np.isfinite(t):
            continue
        d = np.array([dr[key][h] for dr in draws], float)
        d = d[np.isfinite(d)]
        loo = np.array([reps[e][key][h] for e in eps], float)
        loo = loo[np.isfinite(loo)]
        c = loo[np.abs(loo - t) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E > 1 else np.nan
        m, sd = d.mean(), d.std(ddof=1)
        rc = t - m
        rows.append(dict(analisis=key[0], luaran=key[1], horizon=h, tau_hat=t, rc=rc, lo=rc - TQ * sd,
                         hi=rc + TQ * sd, p_ri=float((np.abs(d - m) >= abs(t - m) - 1e-12).mean()), se_cv3=se,
                         lo_cv3=t - TQ * se, hi_cv3=t + TQ * se, tarikan=len(d),
                         N=v["Np"] if h == "k=-2" else v["N"], base=v["base"],
                         tanda_stabil=bool(np.all(np.sign(loo - m) == np.sign(rc))) if len(loo) else False))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d65_adopsi_situs_v4.csv", index=False)
pd.set_option("display.width", 250)
log.info("D38 results (pp; recentred, conditional RI, t16):\n" + R.round(3).to_string(index=False))
log.info("# done")
