"""
q54e_gambar_oster.py  (v2_fable; deviation D224, logged BEFORE this code; figure only, reads q54d/q54c output)
--------------------
Appendix figure: bias-adjusted coefficient of Oster (2019) as a function of delta, set A (province x wave effects and
population interactions as observed controls; unit and wave effects in both regressions), index 10, Rmax = 1.3 R~_within.
The two branches on either side of the discontinuity of the exact formula are drawn separately (not joined).
Marks: delta = 1 (q54c beta_d1) and the delta at which the adjusted coefficient is zero (q54c delta_b0).
Output: 5. output/figures/fig_v8_oster.{pdf,png}; 2. log/q54e_gambar_oster.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q54e_gambar_oster.py"
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
TAB, FIG = V2 / "5. output/tables/q54", V2 / "5. output/figures"
log = K.get_log("q54e_gambar_oster")
log.info("# q54e started (D224)")
INK, LINE, MARK, GRID = "#1f2328", "#2f5d8a", "#a6442e", "#e5e5e5"

G = pd.read_csv(TAB / "q54d_kisi.csv").sort_values("delta")
C = pd.read_csv(TAB / "q54c_oster.csv").query("idx == 'gs10' and set == 'A' and rmaxrule == 'oster'").iloc[0]
assert abs(G.loc[np.isclose(G.delta, 1), "beta"].iloc[0] - C.beta_d1) < 1e-6
assert abs(G.loc[np.isclose(G.delta, 0), "beta"].iloc[0] - C.b_long) < 1e-6
jump = int(np.argmax(np.abs(np.diff(G.beta.to_numpy()))))          # largest step = discontinuity of the exact formula
d_jump = float(G.delta.iloc[jump:jump + 2].mean())
log.info(f"discontinuity between delta {G.delta.iloc[jump]:.2f} and {G.delta.iloc[jump + 1]:.2f}; "
         f"delta(beta=0) = {C.delta_b0:.3f}; beta*(1) = {C.beta_d1:.3f}; short {C.b_short:.3f}, long {C.b_long:.3f}")

fig, ax = plt.subplots(figsize=(7.0, 3.8), constrained_layout=True)
ax.axhline(0, color=INK, lw=0.9)
for part in (G.iloc[:jump + 1], G.iloc[jump + 1:]):
    ax.plot(part.delta, part.beta, color=LINE, lw=1.8)
ax.axvline(d_jump, color="#999999", lw=0.8, ls=":")
ax.scatter([1.0], [C.beta_d1], color=MARK, s=28, zorder=3)
ax.annotate(f"δ = 1: {C.beta_d1:.2f}".replace("-", "−"), (1.0, C.beta_d1), xytext=(-8, -16), textcoords="offset points", ha="right", fontsize=9,
            color=INK)
ax.scatter([C.delta_b0], [0], color=MARK, s=28, zorder=3)
ax.annotate(f"β* = 0 at δ = {C.delta_b0:.2f}", (C.delta_b0, 0), xytext=(8, 8), textcoords="offset points", fontsize=9, color=INK)
ax.set_xlabel("δ: selection on unobserved relative to observed factors", color=INK)
ax.set_ylabel("Bias-adjusted coefficient β*", color=INK)
ax.set_xlim(0, 2.5)
ax.grid(color=GRID, lw=0.6)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
for e in ("pdf", "png"):
    out = FIG / f"fig_v8_oster.{e}"
    fig.savefig(out, dpi=250, bbox_inches="tight")
    log.info(f"output {out.name} ({out.stat().st_size / 1e3:.0f} kB)")
plt.close(fig)
log.info("# done (D224)")
