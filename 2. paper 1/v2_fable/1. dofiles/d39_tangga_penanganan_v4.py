"""
d39_tangga_penanganan_v4.py  (v2_fable; deviation D23, logged in log_deviasi_v3.md before this code)
---------------------------
Decomposition of the D22 combined estimator into three rungs on one sample (units with all 13 2005 covariates):
  R0 province cells, no adjustment (A1);  R1 province x outcome status at F-2;  R2 = R1 + 13 covariates (= D22).
Each rung: estimate, mean of the d34 time-recentering draws (location bias), recentred estimate, interval and p from
the conditional RI (draws with switchers within +-25% of observed), CV3 SE, placebo k=-2 and ATT (l = 0, 1 weighted).
dcdh_x and cell_fm2 are copied from d38 (identity: R2 reproduces d38_gabungan_v4.csv).
Input : as d38; 5. output/tables/d38_gabungan_v4.csv
Output: 5. output/tables/d39_tangga_v4.csv, tab_T7_penanganan_v4.tex (overlap 30), tab_A17_penanganan_semua_sel_v4.tex
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d39_tangga_penanganan_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d39_tangga_penanganan_v4")
T, MINC, ESTAR, TOL, SEED = 7, 30, 17, 1e-8, 20261115
TQ = stats.t.ppf(0.975, ESTAR - 1)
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
assert int(np.isfinite(X).all(1).sum()) == 45980, int(np.isfinite(X).all(1).sum())
XNA = np.where(np.isfinite(X).all(1)[:, None], 0.0, np.nan)      # same sample, no adjustment


def cell_fm2(Y: np.ndarray) -> np.ndarray:
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return prov[:, None] * 3 + s


def dcdh_x(Y, D, cell, Xm, minc, adj=True, L_=2, P_=1):
    """copy of d38.dcdh_x"""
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
                beta = (np.linalg.lstsq(Xc - mx[inv], dy[c_i] - my[inv], rcond=None)[0] if adj
                        else np.zeros(Xc.shape[1]))
                js = np.searchsorted(uc, ca[s_i])
                pred = my[js] + (Xm[s_i] - mx[js]) @ beta
                num += (dy[s_i] - pred).sum()
                den += int(s_i.sum())
                ybase += Y[s_i, a].sum()
            out[f"{kind}_{l}"] = num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
            out[f"Ybase_{kind}_{l}"] = ybase / den if den else np.nan
    return out


RUNGS = {"R0": ("province", False), "R1": ("fm2", False), "R2": ("fm2", True)}


def stat(Y, D) -> dict:
    o = {}
    cf2 = cell_fm2(Y)
    for rg, (cl, adj) in RUNGS.items():
        cell = prov if cl == "province" else cf2
        Xm = X if adj else XNA
        for minc in (0, MINC):
            r = dcdh_x(Y, D, cell, Xm, minc, adj=adj)
            for k, h in KEYS:
                o[f"{rg}|{h}|{minc}"] = 100 * r[k]
            n0, n1 = r["N_Effect_1"], r["N_Effect_2"]
            o[f"{rg}|ATT|{minc}"] = 100 * (n0 * r["Effect_1"] + n1 * r["Effect_2"]) / (n0 + n1)
            o[f"{rg}|N0|{minc}"] = n0
            o[f"{rg}|base|{minc}"] = 100 * r["Ybase_Effect_1"]
            o[f"{rg}|drop|{minc}"] = r["n_sel_dibuang"]
    return o


obs = stat(Y0, D0)
D38 = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
for r in D38.itertuples():
    assert abs(obs[f"R2|{r.horizon}|{r.aturan_overlap}"] - r.tau_hat) < 1e-9, (r.horizon, r.aturan_overlap)
log.info("check: rung R2 reproduces d38 (D22) for all horizons and both overlap rules")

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
DR.assign(n_berpindah_tarikan=nsw).to_csv(K.TAB / "d39_tarikan_v4.csv", index=False)   # D25
eps = sorted(int(e) for e in np.unique(ep[(D0.max(1) > 0) & (D0[:, 0] == 0)]) if e > 0)
reps = []
for e in eps:
    Yk = Y0.copy()
    Yk[ep == e] = np.nan
    reps.append(stat(Yk, D0))
RP = pd.DataFrame(reps, index=eps)

rows = []
for rg in RUNGS:
    for minc in (MINC, 0):
        for h in ("k=-2", "l=0", "l=1", "ATT"):
            key = f"{rg}|{h}|{minc}"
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
            rows.append(dict(anak_tangga=rg, aturan_overlap=minc, horizon=h, tau_hat=v, rata_tarikan=m, tau_rc=rc,
                             lo=rc - TQ * sd, hi=rc + TQ * sd, p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()),
                             p_ri_semua=float((np.abs(DR[key] - DR[key].mean()) >= abs(v - DR[key].mean()) - 1e-12).mean()),
                             tau_rc_semua=v - DR[key].mean(),
                             se_cv3=se, tanda_stabil=bool(np.all(np.sign(loo - m) == np.sign(rc))),
                             N0=int(obs[f"{rg}|N0|{minc}"]), dasar=obs[f"{rg}|base|{minc}"],
                             sel_dibuang=int(obs[f"{rg}|drop|{minc}"]), tarikan=len(d)))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d39_tangga_v4.csv", index=False)
log.info("ladder (pp; recentred, conditional RI, interval tau_rc +- t(16) SD):\n" + R.round(3).to_string(index=False))


def f2(x: float) -> str:
    return f"{x:.2f}".replace("-", "$-$")


def table(minc: int, label: str, caption: str, fname: str, note_extra: str) -> None:
    g = R[R.aturan_overlap == minc].set_index(["anak_tangga", "horizon"])
    Lx = [r"\begin{table}[htbp]", r"\centering", r"\small", r"\begin{threeparttable}", rf"\caption{{{caption}}}",
          rf"\label{{{label}}}", r"\begin{tabular}{lccc}", r"\toprule",
          r" & (1) & (2) & (3) \\",
          r" & Same-province & + Same pre-shock & + 2005 village \\",
          r" & comparison & conflict level & characteristics \\", r"\midrule"]
    names = {"l=0": r"First wave after the earthquake ($\ell = 0$)",
             "l=1": r"Second wave after the earthquake ($\ell = 1$)",
             "ATT": r"Average of $\ell = 0, 1$ (ATT)",
             "k=-2": r"Placebo: wave pair before the earthquake"}
    for h in ("l=0", "l=1", "ATT", "k=-2"):
        rr = [g.loc[(rg, h)] for rg in RUNGS]
        Lx.append(names[h] + " & " + " & ".join(f2(r.tau_rc) for r in rr) + r" \\")
        Lx.append(" & " + " & ".join(f"[{f2(r.lo)}; {f2(r.hi)}]" for r in rr) + r" \\")
        Lx.append(r"\quad $p$, randomization inference & " + " & ".join(f"{r.p_ri:.2f}" for r in rr) + r" \\")
        Lx.append(r"\quad $p$, all 1,000 redraws & " + " & ".join(f"{r.p_ri_semua:.2f}" for r in rr) + r" \\")
        if h != "k=-2":
            Lx.append(r"\quad Same sign without any one earthquake & " +
                      " & ".join("yes" if r.tanda_stabil else "no" for r in rr) + r" \\")
        Lx.append(r"\addlinespace")
    rr = [g.loc[(rg, "l=1")] for rg in RUNGS]
    Lx.append(r"Location bias removed by recentering, $\ell = 1$ & " +
              " & ".join(f2(r.rata_tarikan) for r in rr) + r" \\")
    rr = [g.loc[(rg, "l=0")] for rg in RUNGS]
    Lx.append(r"Switching units, $\ell = 0$ & " + " & ".join(f"{r.N0:,}" for r in rr) + r" \\")
    Lx.append(r"Pre-wave mean of switching units (percent) & " + " & ".join(f"{r.dasar:.2f}" for r in rr) + r" \\")
    Lx.append(r"Comparison cells dropped by the overlap rule & " + " & ".join(f"{r.sel_dibuang}" for r in rr) + r" \\")
    Lx += [r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
           r"\item \textit{Notes:} Percentage points. All columns use the same 45,980 village units (the 46,882 units "
           r"of the main population with all thirteen 2005 covariates observed). Estimator: $\mathrm{DID}_\ell$ of "
           r"\citet{deChaisemartinDHaultfoeuille2022} for units first shaken at MMI $\geq$ VI against units not yet "
           r"shaken in the same comparison cell. Column (1): cell = province. Column (2): cell = province $\times$ "
           r"whether the unit reported a mass fight two waves before its first shaking. Column (3): column (2) plus an "
           r"outcome-regression adjustment within cell for the 2005 covariates (multi-ethnic composition, sea border, "
           r"agriculture as the main sector, urban status, ward status, health centre, market, number of primary "
           r"schools, log population, number of member villages, reports of mass fights, theft and assault). "
           r"Every estimate is recentred "
           r"\citep{BorusyakHull2023}: the mean of the same statistic over 1,000 redraws of the earthquake dates "
           r"(footprints fixed) is subtracted. Intervals are the recentred estimate $\pm\, t_{16}$ times the standard "
           r"deviation of the redraws, and $p$-values are the share of redraws at least as far from their mean; both "
           r"use the 285 redraws whose number of switching units is within 25 percent of the observed 3,043; the row "
           r"``all 1,000 redraws'' gives the $p$-value from every redraw. "
           + note_extra + r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
    (K.TAB / fname).write_text("\n".join(Lx) + "\n")
    log.info(f"wrote {fname}")


table(MINC, "tab:T7", r"Handling the sources of bias step by step: recentred estimates of the effect of first "
      r"shaking at MMI $\geq$ VI on mass-fight reporting, overlap rule", "tab_T7_penanganan_v4.tex",
      r"The overlap rule drops comparison cells with fewer than 30 not-yet-shaken units. Column (3) is the main "
      r"estimate, fixed in the deviation log before it was computed (Appendix~\ref{app:v4}). ")
table(0, "tab:A17", r"Handling the sources of bias step by step, all comparison cells kept",
      "tab_A17_penanganan_semua_sel_v4.tex",
      r"No overlap rule: the West Sumatra 2011 cell (599 switching units, 11 comparison units) is kept. ")
log.info("# done")
