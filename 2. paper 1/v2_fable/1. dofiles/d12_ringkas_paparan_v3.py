"""
d12_ringkas_paparan_v3.py  (v2_fable, deviation D3, exploratory)
-------------------------
Summary of the four exposure definitions: reads d11_hasil_v3.csv (Stata), d11_jackknife_v3.csv, d10_episodik_v3.csv
and the d10 panel; adds leave-one-episode-out CV3 standard errors (t(E-1)) for the main dCdH specifications and the
treated baseline (mean outcome of treated units in the last wave before their first treated wave).
Output: 5. output/tables/d12_ringkasan_paparan_v3.csv; log 2. log/d12_ringkas_paparan_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d12_ringkas_paparan_v3")
H = pd.read_csv(K.TAB / "d11_hasil_v3.csv")
# NA-R was not estimable (all switches at the 2005 wave; dCdH Design Restriction 1): its rows in d11_hasil_v3 are
# the stale e(b) of the preceding NA specification and are dropped (log_deviasi_v3, D3 amendment). NA by direction:
# d11b shows switchers(in) identical to the pooled NA and switchers(out) not estimable.
stale = H[H.desain == "nr"]
na = H[H.desain == "na"]
na_nas = na[na.spek == "dCdH nasional"].b.to_numpy()
for sp in ("dCdH prov", "dCdH nasional"):                # both nr specs carry the last NA (national) e(b)
    assert np.allclose(stale[stale.spek == sp].b.to_numpy(), na_nas), "nr rows are not the stale NA rows"
H = H[H.desain != "nr"].copy()
B = pd.read_csv(K.TAB / "d11b_na_arah_v3.csv")
for sp in ("dCdH prov", "dCdH nasional"):
    assert np.allclose(B[B.spek == sp].b.to_numpy(), na[na.spek == sp].b.to_numpy()), "in != pooled NA"
log.info("NA-R dropped (not estimable); NA pooled = NA switchers(in) verified")
J = pd.read_csv(K.TAB / "d11_jackknife_v3.csv")
EP = pd.read_csv(K.TAB / "d10_episodik_v3.csv")
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3.dta",
                  columns=["uid", "t", "y_fe", "G_fe", "y_ab", "G_ab", "y_na", "d_na", "y_nr", "d_nr"])

# treated baseline: outcome at t = G - 1 among treated units (FE, AB); NA: wave before the first on-switch
dasar = {}
for d in ("fe", "ab"):
    s = L[(L[f"G_{d}"] > 1) & (L.t == L[f"G_{d}"] - 1)]
    dasar[d] = 100 * s[f"y_{d}"].mean()
for d in ("na",):
    on = L[L[f"d_{d}"] == 1].groupby("uid").t.min()
    s = L.merge(on.rename("t_on"), left_on="uid", right_index=True)
    s = s[s.t == s.t_on - 1]
    dasar[d] = 100 * s[f"y_{d}"].mean()
log.info(f"treated baseline (pp): {dasar}")


def label(koef: str) -> str | None:
    """estimator-specific labels. l = waves after the first wave that sees the shock (l = 0 is that wave).
    Pre-period estimands are NOT comparable across estimators and carry their own names:
      dCdH Placebo_k : backward difference, switchers minus controls, of Y(F-1-k) - Y(F-1)  (positive = treated
                       units were falling relative to controls before the shock)
      csdid Tm_k     : short-gap ATT at k periods before g, forward difference Y(g-k) - Y(g-k-1) (opposite sign)
      BJS pre_k      : lead coefficient against the imputed untreated path (all earlier untreated periods)
      EP lead k      : (T - C) change from the pre wave to wave pre-1-k, i.e. the same estimand as dCdH Placebo"""
    k = koef.lower()
    for pre, off in (("effect_", -1), ("tau", 0), ("tp", 0)):
        if k.startswith(pre) and k[len(pre):].isdigit():
            return f"l={int(k[len(pre):]) + off}"
    for pre, nm in (("placebo_", "plasebo dCdH mundur"), ("tm", "csdid Tm maju"), ("pre", "BJS lead")):
        if k.startswith(pre) and k[len(pre):].isdigit():
            return f"{nm} {int(k[len(pre):])}"
    return None


H["horizon"] = H.koef.map(label)
H = H[H.horizon.notna()].copy()
H["b_pp"] = 100 * H.b
H["se_klaster_pp"] = 100 * H.se
H["dasar_T_pp"] = H.desain.map(dasar)
H["se_cv3_pp"] = np.nan
H["E_kontribusi"] = np.nan
H["E_star"] = np.nan
# E* = earthquakes contributing >= 20 treated units with an observed change at the first treated wave (D4 rule)
Estar = {}
for d in ("fe", "ab"):
    U = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3.dta", columns=["uid", "t", f"y_{d}", f"G_{d}", f"ep_{d}"])
    Yd = U.pivot(index="uid", columns="t", values=f"y_{d}")
    g = U.groupby("uid")[[f"G_{d}", f"ep_{d}"]].first()
    g = g[g[f"G_{d}"] > 1]
    ok = [np.isfinite(Yd.at[u, G]) and np.isfinite(Yd.at[u, G - 1]) for u, G in zip(g.index, g[f"G_{d}"])]
    cnt = g[ok][f"ep_{d}"].value_counts()
    Estar[d] = max(int((cnt >= 20).sum()), 2)
log.info(f"E* (earthquakes with >= 20 treated units observed at the first treated wave): {Estar}")
J["horizon"] = J.koef.map(label)
for d, g in J[J.horizon.notna()].groupby("desain"):
    for hz, gg in g.groupby("horizon"):
        m = (H.desain == d) & (H.spek == "dCdH prov") & (H.horizon == hz)
        full = H.loc[m, "b"].iloc[0]
        v = gg.b.to_numpy()
        v = v[np.abs(v - full) > 1e-8]   # contributing earthquakes (Stata numerical noise ~1e-9; real >= 4e-6)
        E = len(v)
        se = np.sqrt((E - 1) / E * ((v - v.mean()) ** 2).sum()) if E >= 2 else np.nan
        H.loc[m, "se_cv3_pp"] = 100 * se
        H.loc[m, "E_kontribusi"] = E
        H.loc[m, "E_star"] = Estar[d]
tq = H.E_star.map(lambda e: stats.t.ppf(0.975, e - 1) if e == e else np.nan)
H["ci_lo_cv3"] = H.b_pp - tq * H.se_cv3_pp
H["ci_hi_cv3"] = H.b_pp + tq * H.se_cv3_pp
H["ci_lo_klaster"] = H.b_pp - 1.959964 * H.se_klaster_pp
H["ci_hi_klaster"] = H.b_pp + 1.959964 * H.se_klaster_pp
EPs = EP.assign(desain="ep", spek=EP.bobot,
                horizon=EP.k.map(lambda k: f"l={k}" if k >= 0 else f"EP lead {-k - 1} (= plasebo dCdH mundur)"),
                b_pp=EP.estimasi_pp, se_cv3_pp=EP.se_cv3_pp, ci_lo_cv3=EP.ci_lo, ci_hi_cv3=EP.ci_hi,
                E_kontribusi=EP.E, E_star=EP.E, dasar_T_pp=EP.dasar_T_pp)
cols = ["desain", "spek", "horizon", "b_pp", "se_klaster_pp", "ci_lo_klaster", "ci_hi_klaster", "se_cv3_pp",
        "ci_lo_cv3", "ci_hi_cv3", "E_kontribusi", "E_star", "N", "dasar_T_pp"]
OUT = pd.concat([H.reindex(columns=cols), EPs.reindex(columns=cols)], ignore_index=True)
OUT.to_csv(K.TAB / "d12_ringkasan_paparan_v3.csv", index=False)
pd.set_option("display.width", 250)
log.info("summary (pp):\n" + OUT.round(3).to_string(index=False))
log.info("# done")
