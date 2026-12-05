"""
q64e_gambar_lag.py  (v2_fable; deviation D227, logged BEFORE this code; figure only, reads q64d output)
------------------
Appendix figures: distributed-lag coefficients of the satellite outcomes on shaking by years since the quake
(-2, -1 = leads; 0..5 = lags; "6+" = older stock), with 95% intervals from district-clustered SEs, t(G-1).
Two series per panel: all villages and without the province that carries the main estimate.
Output: 5. output/figures/fig_v8_satelit_lag_{gs10,gs9}.{pdf,png}; 2. log/q64e_gambar_lag.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q64e_gambar_lag.py"
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
TAB, FIG = V2 / "5. output/tables/q64", V2 / "5. output/figures"
log = K.get_log("q64e_gambar_lag")
log.info("# q64e started (D227)")
INK, GRID, C_ALL, C_NO = "#1f2328", "#e5e5e5", "#2f5d8a", "#a6442e"
ORDER = [("F2", -2), ("F1", -1)] + [(f"S{k}", k) for k in range(6)] + [("L", 6)]
TITLE = {"ob_lcnt": "Buildings (asinh count)", "ob_hgt": "Building height (m)", "vnl_lrad": "Night lights (asinh)",
         "glc_imp": "Impervious surface (%)", "glc_crop": "Cropland (%)", "glc_for": "Forest (%)",
         "gfc_loss": "Tree-cover loss (% of land)"}
D = pd.read_csv(TAB / "q64d_lag.csv")
assert set(D.term) == {t for t, _ in ORDER}

for idx, tag in (("MMI_SM", "gs10"), ("PGA_SM", "gs9")):
    fig, axes = plt.subplots(2, 4, figsize=(10.5, 5.2), constrained_layout=True)
    for ax, yv in zip(axes.ravel(), TITLE):
        for samp, col, off, mk, lab in (("all", C_ALL, -0.12, "o", "All villages"),
                                        ("no72", C_NO, 0.12, "s", "Without the province")):
            d = D[(D.y == yv) & (D.idx == idx) & (D.sampel == samp)].set_index("term")
            x = np.array([e for _, e in ORDER], float) + off
            b = np.array([d.loc[t, "b"] for t, _ in ORDER])
            q = stats.t.ppf(0.975, int(d.G_kab.iloc[0]) - 1)
            h = q * np.array([d.loc[t, "se_kab"] for t, _ in ORDER])
            ax.errorbar(x, b, yerr=h, fmt=mk, ms=4, color=col, mfc=col if samp == "all" else "white", lw=1.0,
                        capsize=0, label=lab)
            log.info(f"{tag} {yv} {samp}: lead p {d.p_lead.iloc[0]:.3f}; b " + " ".join(f"{v:.3f}" for v in b))
        ax.axhline(0, color=INK, lw=0.8)
        ax.axvline(-0.5, color="#999999", lw=0.7, ls=":")
        ax.set_title(TITLE[yv], fontsize=9.5, color=INK)
        ax.set_xticks(range(-2, 7))
        ax.set_xticklabels(["−2", "−1", "0", "1", "2", "3", "4", "5", "6+"], fontsize=8)
        ax.tick_params(axis="y", labelsize=8)
        ax.grid(axis="y", color=GRID, lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    leg = axes.ravel()[-1]
    leg.axis("off")
    h_, l_ = axes.ravel()[0].get_legend_handles_labels()
    leg.legend(h_, l_, loc="center", frameon=False, fontsize=9)
    fig.supxlabel("Years between the earthquake and the satellite year (negative: earthquake not yet occurred)",
                  fontsize=9, color=INK)
    for e in ("pdf", "png"):
        out = FIG / f"fig_v8_satelit_lag_{tag}.{e}"
        fig.savefig(out, dpi=250, bbox_inches="tight")
        log.info(f"output {out.name} ({out.stat().st_size / 1e3:.0f} kB)")
    plt.close(fig)
log.info("# done (D227)")
