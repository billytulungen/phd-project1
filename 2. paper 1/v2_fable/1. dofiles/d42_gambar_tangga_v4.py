"""
d42_gambar_tangga_v4.py  (v2_fable; D26, logged in log_deviasi_v3.md before this code)
-----------------------
Event-study figure of the three steps of Table T7 (overlap rule): placebo at k = -2 (Y_{F-2} - Y_{F-1}, so the
reference wave F-1 is zero), l = 0 and l = 1, recentred, with the conditional-RI interval (t_16) of Table T7.
No estimation: reads the stored d39 output and asserts that it matches the printed table.
Input : 5. output/tables/d39_tangga_v4.csv
Output: 5. output/figures/fig_F7_tangga_v4.pdf ; log 2. log/d42_gambar_tangga_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d42_gambar_tangga_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d42_gambar_tangga_v4")
MINC = 30
D = pd.read_csv(K.TAB / "d39_tangga_v4.csv")
D = D[D.aturan_overlap == MINC].set_index(["anak_tangga", "horizon"])
# values printed in Table T7 (column 3 = R2): guard against a stale input
assert round(D.loc[("R2", "l=0"), "tau_rc"], 2) == 0.04
assert round(D.loc[("R2", "l=1"), "tau_rc"], 2) == -1.45
assert round(D.loc[("R2", "k=-2"), "tau_rc"], 2) == 0.81
assert round(D.loc[("R0", "k=-2"), "tau_rc"], 2) == 1.90

STEPS = [("R0", "(1) Same-province comparison", "o", "0.55"),
         ("R1", "(2) + same conflict report two waves before", "s", "#4C78A8"),
         ("R2", "(3) + 2005 village characteristics (main)", "D", "#1B3A5C")]
XS = {"k=-2": -2, "l=0": 0, "l=1": 1}
fig, ax = plt.subplots(figsize=(6.6, 3.9))
for j, (r, lab, m, c) in enumerate(STEPS):
    off = (j - 1) * 0.13
    xs, ys, lo, hi = [], [], [], []
    for h, x in XS.items():
        row = D.loc[(r, h)]
        xs.append(x + off)
        ys.append(row.tau_rc)
        lo.append(row.tau_rc - row.lo)
        hi.append(row.hi - row.tau_rc)
        log.info(f"{r} {h}: {row.tau_rc:.2f} [{row.lo:.2f}; {row.hi:.2f}]")
    ax.errorbar(xs, ys, yerr=[lo, hi], fmt=m, color=c, ms=5, capsize=2.5, lw=1.1, label=lab)
    ax.plot([-1 + off], [0], m, color=c, ms=5, mfc="white")
ax.axhline(0, color="0.3", lw=0.7)
ax.axvline(-0.5, color="0.6", lw=0.7, ls="--")
ax.set_xticks([-2, -1, 0, 1])
ax.set_xticklabels(["$-$2", "$-$1\n(reference)", "0", "+1"])
ax.set_xlabel("Census waves relative to the earthquake (0 = first wave after first shaking at MMI VI or above)", fontsize=8.5)
ax.set_ylabel("Percentage points")
ax.set_xlim(-2.5, 1.5)
ax.legend(frameon=False, fontsize=7.5, loc="lower left")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
out = K.FIG / "fig_F7_tangga_v4.pdf"
fig.savefig(out)
assert out.exists()
log.info(f"wrote {out}")
log.info("# done")
