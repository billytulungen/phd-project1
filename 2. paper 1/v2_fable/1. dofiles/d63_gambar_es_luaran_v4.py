"""
d63_gambar_es_luaran_v4.py  (v2_fable; figure only, logged in log_deviasi_v3.md before this code)
--------------------------
Event study of the main estimator under three outcome definitions (D22 share of member villages; D37 binary:
any member village reports; single-village units only): recentred coefficients relative to F-1, with pointwise
95 percent intervals from the conditional redraws (t16). No estimation: reads d38 and d61 outputs.
Input : 5. output/tables/{d38_gabungan_v4.csv, d61_luaran_biner_v4.csv}
Output: 5. output/figures/fig_F14_es_luaran_v4.pdf ; log 2. log/d63_gambar_es_luaran_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d63_gambar_es_luaran_v4.py"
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

log = K.get_log("d63_gambar_es_luaran_v4")
XS = {"k=-2": -2, "l=0": 0, "l=1": 1}
M = pd.read_csv(K.TAB / "d38_gabungan_v4.csv")
M = M[M.aturan_overlap == 30].set_index("horizon")
R = pd.read_csv(K.TAB / "d61_luaran_biner_v4.csv").set_index(["varian", "horizon"])
SER = [("Share of member villages reporting (main estimate)", "D", "#1B3A5C", -0.16,
        {h: (M.loc[h, "rc_bersyarat"], M.loc[h, "lo_bersyarat"], M.loc[h, "hi_bersyarat"]) for h in XS}),
       ("Any member village reports (binary)", "s", "#4C78A8", 0.0,
        {h: (R.loc[("any", h), "rc"], R.loc[("any", h), "lo"], R.loc[("any", h), "hi"]) for h in XS}),
       ("Single-village units only (binary)", "o", "0.45", 0.16,
        {h: (R.loc[("single", h), "rc"], R.loc[("single", h), "lo"], R.loc[("single", h), "hi"]) for h in XS})]
assert round(SER[0][4]["l=0"][0], 2) == 0.04 and round(SER[1][4]["l=0"][0], 2) == 0.41
assert round(SER[2][4]["l=0"][0], 2) == 0.43
fig, ax = plt.subplots(figsize=(6.6, 4.2))
for lab, m, c, off, D in SER:
    for h, (b, lo, hi) in D.items():
        log.info(f"{lab} {h}: {b:.2f} [{lo:.2f}; {hi:.2f}]")
    xs = [XS[h] + off for h in XS]
    ys = [D[h][0] for h in XS]
    ax.errorbar(xs, ys, yerr=[[D[h][0] - D[h][1] for h in XS], [D[h][2] - D[h][0] for h in XS]], fmt=m, color=c,
                mfc="white" if m == "o" else c, ms=5, capsize=2.5, lw=1.2, label=lab, zorder=3)
    ax.plot([-1 + off], [0], m, color=c, ms=5, mfc="white", zorder=3)
ax.axhline(0, color="0.3", lw=0.7)
ax.axvline(-0.5, color="0.6", lw=0.7, ls="--")
ax.set_xticks([-2, -1, 0, 1])
ax.set_xticklabels(["$-$2", "$-$1\n(reference)", "0", "+1"])
ax.set_xlabel("Census waves relative to the earthquake (0 = first wave after first shaking at MMI VI or above)", fontsize=8.5)
ax.set_ylabel("Percentage points")
ax.set_xlim(-2.5, 1.5)
ax.legend(frameon=False, fontsize=7.2, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
out = K.FIG / "fig_F14_es_luaran_v4.pdf"
fig.savefig(out)
assert out.exists()
log.info(f"wrote {out}")
log.info("# done")
