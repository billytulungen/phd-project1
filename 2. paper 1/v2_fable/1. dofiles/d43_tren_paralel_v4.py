"""
d43_tren_paralel_v4.py  (v2_fable; deviation D27, logged in log_deviasi_v3.md 14:20 before this code)
----------------------
Parallel-trends figure for the D22 main estimator (column 3 of Table T7) beside column 1 (same-province cells).
  (a) Observed path of the switching units and the counterfactual path the estimator implies, waves F-3 .. F+1:
      observed(h) = base (switchers' level at F-1, l=0 sample) + mean switcher change Y_{F+h} - Y_{F-1};
      counterfactual(h) = observed(h) - tau_rc(h), with the conditional-RI interval (t_16) of Table T7.
  (b) One extra placebo, k = -3 (Y_{F-3} - Y_{F-1}; P_=2 in the same dcdh_x), available only for cohorts 2014-2024.
Estimator, cells, covariates, overlap 30, d34 draws and the conditional RI (+-25%) are those of d38/d39; the code
asserts that l=0, l=1 and k=-2 reproduce d39_tangga_v4.csv.
Input : as d39; 5. output/tables/d39_tangga_v4.csv
Output: 5. output/tables/d43_tren_paralel_v4.csv, 5. output/figures/fig_F8_tren_paralel_v4.pdf
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d43_tren_paralel_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d43_tren_paralel_v4")
T, MINC, ESTAR, TOL, SEED = 7, 30, 17, 1e-8, 20261115
TQ = stats.t.ppf(0.975, ESTAR - 1)
KEYS = [("Placebo_2", "k=-3"), ("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")]
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
WAVES = np.array([2005, 2008, 2011, 2014, 2018, 2021, 2024])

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
assert int(np.isfinite(X).all(1).sum()) == 45980, int(np.isfinite(X).all(1).sum())
XNA = np.where(np.isfinite(X).all(1)[:, None], 0.0, np.nan)


def cell_fm2(Y: np.ndarray) -> np.ndarray:
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return prov[:, None] * 3 + s


def dcdh_x(Y, D, cell, Xm, minc, adj=True, L_=2, P_=2):
    """copy of d39.dcdh_x; adds the switchers' mean change (Obs_*) and the cohorts that enter (Coh_*)"""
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
        cnt = pd.Series(ca[base0 & (F > f) & ok]).value_counts()
        excl[f] = [c for c in cs if cnt.get(c, 0) < minc]
    out = {"n_sel_dibuang": sum(len(v) for v in excl.values())}
    for kind, rng in (("Effect", range(1, L_ + 1)), ("Placebo", range(1, P_ + 1))):
        for l in rng:
            num = den = ybase = obs = 0.0
            coh = {}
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
                beta = (np.linalg.lstsq(Xc - mx[inv], dy[c_i] - my[inv], rcond=None)[0] if adj
                        else np.zeros(Xc.shape[1]))
                js = np.searchsorted(uc, ca[s_i])
                pred = my[js] + (Xm[s_i] - mx[js]) @ beta
                num += (dy[s_i] - pred).sum()
                den += int(s_i.sum())
                ybase += Y[s_i, a].sum()
                obs += dy[s_i].sum()
                coh[int(WAVES[f])] = int(s_i.sum())
            out[f"{kind}_{l}"] = num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
            out[f"Ybase_{kind}_{l}"] = ybase / den if den else np.nan
            out[f"Obs_{kind}_{l}"] = obs / den if den else np.nan
            out[f"Coh_{kind}_{l}"] = coh
    return out


RUNGS = {"R0": ("province", False), "R2": ("fm2", True)}


def stat(Y, D, full=False) -> dict:
    o = {}
    cf2 = cell_fm2(Y)
    for rg, (cl, adj) in RUNGS.items():
        cell = prov if cl == "province" else cf2
        r = dcdh_x(Y, D, cell, X if adj else XNA, MINC, adj=adj)
        for k, h in KEYS:
            o[f"{rg}|{h}"] = 100 * r[k]
            if full:
                o[f"{rg}|{h}|obs"] = 100 * r[f"Obs_{k}"]
                o[f"{rg}|{h}|N"] = r[f"N_{k}"]
                o[f"{rg}|{h}|base"] = 100 * r[f"Ybase_{k}"]
                o[f"{rg}|{h}|coh"] = r[f"Coh_{k}"]
    return o


obs = stat(Y0, D0, full=True)
D39 = pd.read_csv(K.TAB / "d39_tangga_v4.csv")
D39 = D39[D39.aturan_overlap == MINC].set_index(["anak_tangga", "horizon"])
for rg in RUNGS:
    for h in ("k=-2", "l=0", "l=1"):
        assert abs(obs[f"{rg}|{h}"] - D39.loc[(rg, h), "tau_hat"]) < 1e-9, (rg, h)
log.info("check: k=-2, l=0, l=1 reproduce d39 (R0 and R2, overlap 30)")
for rg in RUNGS:
    for h in ("k=-3", "k=-2", "l=0", "l=1"):
        log.info(f"{rg} {h}: N {obs[f'{rg}|{h}|N']}, base {obs[f'{rg}|{h}|base']:.2f}, "
                 f"switcher change {obs[f'{rg}|{h}|obs']:.2f}, cohorts {obs[f'{rg}|{h}|coh']}")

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
    if (b + 1) % 250 == 0:
        log.info(f"  {b + 1}/{len(Gb)} draws")
DR = pd.DataFrame(draws)
eps = sorted(int(e) for e in np.unique(ep[(D0.max(1) > 0) & (D0[:, 0] == 0)]) if e > 0)
reps = []
for e in eps:
    Yk = Y0.copy()
    Yk[ep == e] = np.nan
    reps.append(stat(Yk, D0))
RP = pd.DataFrame(reps, index=eps)

rows = []
for rg in RUNGS:
    for _, h in KEYS:
        key = f"{rg}|{h}"
        v = obs[key]
        loo = RP[key].to_numpy(float)
        loo = loo[np.isfinite(loo)]
        c = loo[np.abs(loo - v) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum()))
        d = DR.loc[sel, key].to_numpy(float)
        d = d[np.isfinite(d)]
        m, sd = d.mean(), d.std(ddof=1)
        rc = v - m
        rows.append(dict(kolom=rg, horizon=h, tau_hat=v, rata_tarikan=m, tau_rc=rc, lo=rc - TQ * sd,
                         hi=rc + TQ * sd, p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()),
                         p_ri_semua=float((np.abs(DR[key] - DR[key].mean()) >= abs(v - DR[key].mean()) - 1e-12).mean()),
                         se_cv3=se, n_gempa_cv3=E, tarikan=len(d), N=int(obs[f"{key}|N"]),
                         dasar=obs[f"{key}|base"], ubah_berpindah=obs[f"{key}|obs"],
                         kohort=";".join(f"{k}:{v}" for k, v in obs[f"{key}|coh"].items())))
R = pd.DataFrame(rows)
for rg in RUNGS:
    for h in ("k=-2", "l=0", "l=1"):
        x = R[(R.kolom == rg) & (R.horizon == h)].iloc[0]
        assert abs(x.tau_rc - D39.loc[(rg, h), "tau_rc"]) < 1e-9 and abs(x.lo - D39.loc[(rg, h), "lo"]) < 1e-9
log.info("check: recentred estimates and intervals for k=-2, l=0, l=1 equal d39")
R.to_csv(K.TAB / "d43_tren_paralel_v4.csv", index=False)
log.info("D27 (pp; recentred, conditional RI t16):\n" + R.drop(columns="kohort").round(3).to_string(index=False))
log.info("cohorts per horizon:\n" + R[["kolom", "horizon", "kohort"]].to_string(index=False))

# ── figure: observed vs counterfactual path ────────────────────────────────────────────────────────────────────
# F-3 rests on cohorts 2014-2021 only, so it is drawn with open markers and a dotted segment.
XS = {"k=-2": -2, "l=0": 0, "l=1": 1}
TITLES = {"R0": "(a) Same-province comparison", "R2": "(b) Main estimator"}
CO, CC = "#1B3A5C", "#4C78A8"
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.9), sharey=True)
for ax, rg in zip(axes, RUNGS):
    S = R[R.kolom == rg].set_index("horizon")
    base = S.loc["l=0", "dasar"]

    def pt(h):
        o_ = base + S.loc[h, "ubah_berpindah"]
        c_ = o_ - S.loc[h, "tau_rc"]
        return o_, c_, o_ - S.loc[h, "hi"], o_ - S.loc[h, "lo"]

    xs = [-2, -1, 0, 1]
    P = {x: (pt(h) if h else (base, base, base, base)) for x, h in zip(xs, ["k=-2", None, "l=0", "l=1"])}
    yo = [P[x][0] for x in xs]
    yc = [P[x][1] for x in xs]
    ax.fill_between(xs, [P[x][2] for x in xs], [P[x][3] for x in xs], color=CC, alpha=0.18, lw=0,
                    label="Counterfactual, 95% interval")
    ax.plot(xs, yc, "--", color=CC, lw=1.3, marker="s", ms=4, label="Counterfactual (comparison units)")
    ax.plot(xs, yo, "-", color=CO, lw=1.6, marker="o", ms=4.5, label="Shaken units, observed")
    o3, c3, l3, h3 = pt("k=-3")
    ax.errorbar([-3], [c3], yerr=[[c3 - l3], [h3 - c3]], fmt="s", color=CC, mfc="white", ms=4, capsize=2.5, lw=1)
    ax.plot([-3, -2], [c3, yc[0]], ":", color=CC, lw=1.1)
    ax.plot([-3, -2], [o3, yo[0]], ":", color=CO, lw=1.1)
    ax.plot([-3], [o3], "o", color=CO, mfc="white", ms=4.5)
    ax.axvline(-0.5, color="0.6", lw=0.7, ls=":")
    ax.set_xticks([-3, -2, -1, 0, 1])
    ax.set_xticklabels(["$-$3\n(2014-21)", "$-$2", "$-$1", "0", "+1"])
    ax.set_title(TITLES[rg], fontsize=9, loc="left")
    ax.set_xlabel("Census waves relative to the earthquake\n(0 = first wave after first shaking)", fontsize=8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
axes[0].set_ylabel("Reporting a mass fight (percent)", fontsize=8)
h_, l_ = axes[0].get_legend_handles_labels()
fig.legend(h_[::-1], l_[::-1], frameon=False, fontsize=7.5, loc="lower center", ncol=3)
fig.tight_layout(rect=(0, 0.07, 1, 1))
out = K.FIG / "fig_F8_tren_paralel_v4.pdf"
fig.savefig(out)
assert out.exists()
log.info(f"wrote {out}")
log.info("# done")
