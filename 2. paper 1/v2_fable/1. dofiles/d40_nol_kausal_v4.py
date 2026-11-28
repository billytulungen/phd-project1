"""
d40_nol_kausal_v4.py  (v2_fable; deviation D24, logged in log_deviasi_v3.md before this code)
--------------------
Diagnostics that make the D22 bounded null interpretable as a causal difference-in-differences result. Uses only
the stored D22 draws and observed statistics (no new outcome estimation): conditional RI draws (+-25% of observed
switchers). Sign convention: the placebo k=-2 is Y_{F-2} - Y_{F-1} (positive = shaken units falling before the shock),
so a linear relative trend with placebo pi biases l by -(l+1) pi.
  (a) MDE (80% power, 5% two-sided) = (t_{.975,16} + t_{.80,16}) SD;
  (b) equivalence (TOST, 5% each side): smallest bound eps rejected = |tau_rc| + t_{.95,16} SD;
  (c) power of the placebo test (two-sided 10%, t_16 approx.) against a linear trend delta per wave: delta detected
      with prob. 0.5 and 0.8, and the bias it implies at l=0 (delta) and l=1 (2 delta);
  (d) linear-trend extrapolation through the placebo: tau_adj(l) = tau(l) + (l+1) pi, recentred, interval from the
      joint draws;
  (e) descriptive relative-magnitude bounds: [lo(tau) - Mbar*hi|pi|, hi(tau) + Mbar*hi|pi|], Mbar in {0.5, 1, 2}.
Input : 5. output/tables/d38_tarikan_v4.csv, d38_gabungan_v4.csv; 4. cleandata/d34_mu_v4.parquet
Output: 5. output/tables/d40_nol_kausal_v4.csv, tab_A18_nol_kausal_v4.tex ; log 2. log/d40_nol_kausal_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d40_nol_kausal_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d40_nol_kausal_v4")
DF = 16
T975, T95, T80 = stats.t.ppf(0.975, DF), stats.t.ppf(0.95, DF), stats.t.ppf(0.80, DF)
DR = pd.read_csv(K.TAB / "d38_tarikan_v4.csv")
OB = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = DR.n_berpindah_tarikan.to_numpy()
sel = (nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW)
log.info(f"conditional draws: {int(sel.sum())} of {len(DR)}")
D = DR[sel]


def obs(h: str, m: int) -> float:
    return float(OB[(OB.horizon == h) & (OB.aturan_overlap == m)].tau_hat.iloc[0])


def power(delta: float, sd: float) -> float:
    c = stats.t.ppf(0.95, DF)
    z = delta / sd
    return float(stats.norm.sf(c - z) + stats.norm.cdf(-c - z))


rows = []
for m in (30, 0):
    pk = f"k=-2|{m}"
    pd_ = D[pk].to_numpy(float)
    pm, psd = pd_.mean(), pd_.std(ddof=1)
    p_rc = obs("k=-2", m) - pm
    p_lo, p_hi = p_rc - T975 * psd, p_rc + T975 * psd
    hi_abs = max(abs(p_lo), abs(p_hi))
    d50 = optimize.brentq(lambda x: power(x, psd) - 0.5, 1e-6, 50)
    d80 = optimize.brentq(lambda x: power(x, psd) - 0.8, 1e-6, 50)
    rows.append(dict(kolom=m, ukuran="plasebo", tau_rc=p_rc, lo=p_lo, hi=p_hi, sd=psd,
                     ekuivalensi_eps=abs(p_rc) + T95 * psd, tren_50=d50, tren_80=d80,
                     bias_l0_tren50=-d50, bias_l1_tren50=-2 * d50))
    for h, mult in (("l=0", 1), ("l=1", 2), ("ATT", None)):
        k = f"{h}|{m}"
        d = D[k].to_numpy(float)
        mm, sd = d.mean(), d.std(ddof=1)
        rc = obs(h, m) - mm
        lo, hi = rc - T975 * sd, rc + T975 * sd
        r = dict(kolom=m, ukuran=h, tau_rc=rc, lo=lo, hi=hi, sd=sd, mde=(T975 + T80) * sd,
                 ekuivalensi_eps=abs(rc) + T95 * sd)
        if mult:
            adj_b = d + mult * pd_
            adj_o = obs(h, m) + mult * obs("k=-2", m)
            a_rc = adj_o - adj_b.mean()
            a_sd = adj_b.std(ddof=1)
            r.update(tren_adj=a_rc, tren_adj_lo=a_rc - T975 * a_sd, tren_adj_hi=a_rc + T975 * a_sd,
                     tren_adj_p=float((np.abs(adj_b - adj_b.mean()) >= abs(adj_o - adj_b.mean()) - 1e-12).mean()))
            for M in (0.5, 1.0, 2.0):
                r[f"rm_{M}_lo"] = lo - M * hi_abs
                r[f"rm_{M}_hi"] = hi + M * hi_abs
        rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d40_nol_kausal_v4.csv", index=False)
log.info("D24 causal-null diagnostics (pp):\n" + R.round(3).T.to_string())

# appendix table, overlap 30 (main)
g = R[R.kolom == 30].set_index("ukuran")
base = 6.03


def f2(x: float) -> str:
    return f"{x:.2f}".replace("-", "$-$")


L = [r"\begin{table}[htbp]", r"\centering", r"\small", r"\begin{threeparttable}",
     r"\caption{What the main estimate rules out: power, equivalence bounds and sensitivity to violations of "
     r"parallel trends}", r"\label{tab:A18}", r"\begin{tabular}{lccc}", r"\toprule",
     r" & $\ell = 0$ & $\ell = 1$ & ATT \\", r"\midrule",
     r"Recentred estimate & " + " & ".join(f2(g.loc[h, "tau_rc"]) for h in ("l=0", "l=1", "ATT")) + r" \\",
     r" & " + " & ".join(f"[{f2(g.loc[h, 'lo'])}; {f2(g.loc[h, 'hi'])}]" for h in ("l=0", "l=1", "ATT")) + r" \\",
     r"Minimum detectable effect (80\% power, 5\% size) & " + " & ".join(f2(g.loc[h, "mde"]) for h in
                                                                       ("l=0", "l=1", "ATT")) + r" \\",
     r"\quad as percent of the baseline & " + " & ".join(f"{100 * g.loc[h, 'mde'] / base:.0f}" for h in
                                                        ("l=0", "l=1", "ATT")) + r" \\",
     r"Equivalence: effects larger in absolute value are rejected & " + " & ".join(
         f2(g.loc[h, "ekuivalensi_eps"]) for h in ("l=0", "l=1", "ATT")) + r" \\",
     r"\quad as percent of the baseline & " + " & ".join(f"{100 * g.loc[h, 'ekuivalensi_eps'] / base:.0f}" for h in
                                                        ("l=0", "l=1", "ATT")) + r" \\",
     r"\addlinespace",
     r"Linear pre-trend extrapolated through the placebo & " + " & ".join(
         f2(g.loc[h, "tren_adj"]) for h in ("l=0", "l=1")) + r" & \\",
     r" & " + " & ".join(f"[{f2(g.loc[h, 'tren_adj_lo'])}; {f2(g.loc[h, 'tren_adj_hi'])}]" for h in ("l=0", "l=1"))
     + r" & \\"]
for M in (0.5, 1.0, 2.0):
    L.append(rf"Post-shock violation up to $\bar M = {M:g}$ times the placebo & " + " & ".join(
        f"[{f2(g.loc[h, f'rm_{M}_lo'])}; {f2(g.loc[h, f'rm_{M}_hi'])}]" for h in ("l=0", "l=1")) + r" & \\")
pl = g.loc["plasebo"]
L += [r"\addlinespace",
      r"Placebo (wave pair before the shock) & \multicolumn{3}{l}{" + f"{f2(pl.tau_rc)} [{f2(pl.lo)}; {f2(pl.hi)}]"
      + r"} \\",
      r"\quad Pre-trend violations rejected by equivalence test & \multicolumn{3}{l}{larger than "
      + f2(pl.ekuivalensi_eps) + r"} \\",
      r"\quad Linear trend per wave detected with probability 0.5; 0.8 & \multicolumn{3}{l}{"
      + f"{f2(pl.tren_50)}; {f2(pl.tren_80)}" + r"} \\",
      r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]", r"\footnotesize",
      r"\item \textit{Notes:} Percentage points; baseline 6.03 percent. Main estimator of Table~\ref{tab:T7}, column "
      r"(3), overlap rule. All quantities use the 285 redraws of earthquake dates whose number of switching units is "
      r"within 25 percent of the observed number, with $t_{16}$ critical values. Minimum detectable effect: "
      r"$(t_{0.975} + t_{0.80})$ times the standard deviation of the redraws. Equivalence: two one-sided tests at 5 "
      r"percent \citep{HartmanHidalgo2018}; the entry is the smallest bound $\varepsilon$ for which an effect "
      r"$|\theta| \geq \varepsilon$ is rejected. Linear pre-trend: the placebo contrast (shaken minus comparison "
      r"change from two waves to one wave before the shock, with a positive sign meaning that shaken units were "
      r"falling) is extrapolated linearly, so $\ell$ is corrected by $(\ell + 1)$ times the placebo; the interval comes "
      r"from the same redraws. $\bar M$ rows: descriptive bounds in the spirit of \citet{RambachanRoth2023} with one "
      r"pre-period, which widen the interval by $\bar M$ times the largest absolute placebo inside its 95 percent "
      r"interval. Placebo power: probability that a two-sided 10 percent test of the placebo rejects under a linear "
      r"differential trend of the stated size per wave \citep{Roth2022}.",
      r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
(K.TAB / "tab_A18_nol_kausal_v4.tex").write_text("\n".join(L) + "\n")
log.info("wrote tab_A18_nol_kausal_v4.tex")
log.info("# done")
