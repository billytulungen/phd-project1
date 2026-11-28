"""
d27_ringkas_utama_v3.py  (v2_fable; amendment A1 / deviation D9, logged before the run)
-----------------------
Summarises the conditional-trend runs (d25, TWFE ES and Sun-Abraham, province x wave FE, with/without 2005
covariate x wave terms) with the leave-one-earthquake-out jackknife (CV3, t(E*-1), E* = 17 as in d22/d24), joint
lead tests (Wald F(k, E*-1) on leads k = -2, -3 with jackknife V), and draws the event-study figure of the main
specification (dCdH P from d24: all cells and overlap rule >= 30 comparators; TWFE ES P from d25).
Input : 5. output/tables/d25/d25_<des>_<ep>.dta, d24_utama_v3.csv
Output: 5. output/tables/d27_tren_bersyarat_v3.csv, 5. output/figures/d27_studi_peristiwa_utama_v3.pdf;
        log 2. log/d27_ringkas_utama_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d21c_daftar_episode import episodes  # noqa: E402

log = K.get_log("d27_ringkas_utama_v3")
TOL = 1e-8
ESTAR = 17
DF = ESTAR - 1
TQ = stats.t.ppf(0.975, DF)
KMAP = {"F6": -6, "F5": -5, "F4": -4, "F3": -3, "F2": -2, "L0": 0, "L1": 1, "L2": 2, "L3": 3, "L4": 4, "L5": 5}

R = []
for d in ("fe", "ab"):
    eps = [0] + episodes(d, "krb", "6")
    for e in eps:
        f = K.TAB / "d25" / f"d25_{d}_{e}.dta"
        assert f.exists(), f"missing replicate {f}"
        R.append(pd.read_stata(f))
R = pd.concat(R, ignore_index=True)
bad = R[R.koef.str.startswith("GAGAL")]
log.info(f"d25 rows {len(R):,}; failed fits {len(bad)}")
assert bad.empty, bad.to_string()
R["k"] = R.koef.map(KMAP)
key = ["desain", "est", "spek", "k"]
full = R[R.epout == 0].set_index(key)
reps = R[R.epout > 0].pivot_table(index=key, columns="epout", values="b", aggfunc="first")
rows = []
for idx, f in full.iterrows():
    v = reps.loc[idx].to_numpy(float)
    v = v[np.isfinite(v)]
    c = v[np.abs(v - f.b) > TOL]
    E = len(c)
    se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
    rows.append(dict(zip(key, idx), b_pp=100 * f.b, se_kab_pp=100 * f.se, se_cv3_pp=100 * se,
                     lo=100 * (f.b - TQ * se), hi=100 * (f.b + TQ * se),
                     p_cv3=float(2 * stats.t.sf(abs(f.b / se), DF)) if se > 0 else np.nan,
                     tanda_stabil=bool(E and np.all(np.sign(c) == np.sign(f.b))), E=E, N=int(f.N)))
T = pd.DataFrame(rows).sort_values(key)
# joint test of leads -2, -3
J = []
for (d, est, sp), g in R.groupby(["desain", "est", "spek"]):
    ks = [-3, -2]
    b = np.array([full.loc[(d, est, sp, k), "b"] for k in ks])
    Rm = pd.DataFrame({k: reps.loc[(d, est, sp, k)] for k in ks}).astype(float)
    Rm = Rm[(Rm.sub(b, axis=1).abs() > TOL).any(axis=1)].dropna()
    dev = Rm.to_numpy() - Rm.to_numpy().mean(0)
    V = (len(Rm) - 1) / len(Rm) * dev.T @ dev
    W = float(b @ np.linalg.pinv(V) @ b)
    J.append(dict(desain=d, est=est, spek=sp, k="gabungan -3,-2", p_cv3=float(1 - stats.f.cdf(W / 2, 2, DF)),
                  E=len(Rm)))
T = pd.concat([T, pd.DataFrame(J)], ignore_index=True)
T.to_csv(K.TAB / "d27_tren_bersyarat_v3.csv", index=False)
sel = T[T.k.isin([-3, -2, 0, 1]) | (T.k == "gabungan -3,-2")]
log.info("TWFE ES and Sun-Abraham, province x wave FE, KRB 3-4 x >= VI; TP = no covariates, X0 = socio-economic "
         "2005 x wave, X1 = X0 + 2005 conflict/crime x wave; same sample (complete 2005 covariates); CV3 t(16):\n"
         + sel.round(3).to_string(index=False))

# ── figure: main event study ───────────────────────────────────────────────────────────────────────────────────
M = pd.read_csv(K.TAB / "d24_utama_v3.csv")
M = M[(M.desain == "fe") & M.horizon.isin(["k=-3", "k=-2", "l=0", "l=1"])].copy()
M["k"] = M.horizon.map({"k=-3": -3, "k=-2": -2, "l=0": 0, "l=1": 1})
fig, ax = plt.subplots(figsize=(7.0, 4.0))
series = [("dCdH, semua sel", M[M.aturan_overlap == 0], -0.15, "#4a6f8a", "o"),
          ("dCdH, sel dengan 30 pembanding atau lebih", M[M.aturan_overlap == 30], 0.0, "#7a9a7e", "s")]
tw = T[(T.desain == "fe") & (T.est == "TWFE ES") & (T.spek == "TP") & T.k.isin([-3, -2, 0, 1])].copy()
tw = tw.rename(columns={"b_pp": "b", "lo": "lo", "hi": "hi"})
series.append(("TWFE studi peristiwa", tw, 0.15, "#9a7a6a", "^"))
for nm, s, dx, col, mk in series:
    s = s.sort_values("k")
    kk = s.k.astype(float).to_numpy()
    ax.errorbar(kk + dx, s.b, yerr=[s.b - s.lo, s.hi - s.b], fmt=mk, color=col, ms=4, capsize=2, lw=1, label=nm)
ax.scatter([-1], [0], color="black", s=12, zorder=5)
ax.axhline(0, color="grey", lw=0.6)
ax.axvline(-0.5, color="grey", lw=0.6, ls=":")
ax.set_xticks([-3, -2, -1, 0, 1])
ax.set_xticklabels(["$-3$", "$-2$", "$-1$", "0", "1"])
ax.set_xlabel("Gelombang PODES relatif terhadap guncangan (0 = gelombang pertama yang melihatnya)")
ax.set_ylabel("Perkelahian massal (pp)")
ax.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0.0, 1.0))
ax.set_xlim(-3.5, 1.5)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
out = K.V2 / "5. output/figures/d27_studi_peristiwa_utama_v3.pdf" if hasattr(K, "V2") else None
out = out or Path(__file__).resolve().parent.parent / "5. output/figures/d27_studi_peristiwa_utama_v3.pdf"
fig.savefig(out)
log.info(f"figure: {out}")
log.info("# done")
