"""
d60_gambar_event_study_v4.py  (v2_fable; figure only, logged in log_deviasi_v3.md before this code)
----------------------------
Event-study figure of the main estimator (Table T7, column 3; overlap rule; recentred on the conditional redraws):
coefficients relative to the wave before first shaking (F-1 = 0), with Y_{F-k} - Y_{F-1} before the shock, so a
positive pre-shock value means shaken villages stood higher than their comparisons.
  (i)   all cohorts that each horizon allows (d43, R2): pointwise t16 interval (thick) and sup-t band (thin, d51);
  (ii)  cohorts 2011-2021 held fixed across F-2, F and F+1 (d48, part c);
  (iii) cohorts 2014-2021, the only ones with a wave F-3 (d48, part c); their placebo at F-2 fails.
No estimation: reads stored outputs and asserts the values printed in the paper.
Input : 5. output/tables/{d43_tren_paralel_v4.csv, d51_supt_v4.csv, d48_diagnostik_v4.csv}
Output: 5. output/figures/fig_F13_event_study_v4.pdf ; log 2. log/d60_gambar_event_study_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d60_gambar_event_study_v4.py"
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

log = K.get_log("d60_gambar_event_study_v4")
XS = {"k=-3": -3, "k=-2": -2, "l=0": 0, "l=1": 1}

A = pd.read_csv(K.TAB / "d43_tren_paralel_v4.csv")
A = A[A.kolom == "R2"].set_index("horizon")
A = A.drop(index="k=-3")  # F-3 exists only for the 2014-2021 cohorts: shown as series (iii)
SU = pd.read_csv(K.TAB / "d51_supt_v4.csv").set_index("horizon")
C = pd.read_csv(K.TAB / "d48_diagnostik_v4.csv")
C = C[C.bagian == "c"]
B1 = C[C.varian == "balanced, cohorts 2011-2021"].set_index("horizon")
B2 = C[C.varian == "balanced, cohorts 2014-2021"].set_index("horizon")

# values printed in the paper: guard against stale inputs
for h, v in (("k=-2", 0.81), ("l=0", 0.04), ("l=1", -1.45)):
    assert round(A.loc[h, "tau_rc"], 2) == v and abs(SU.loc[h, "tau_rc"] - A.loc[h, "tau_rc"]) < 1e-9
assert (round(A.loc["l=0", "lo"], 2), round(A.loc["l=0", "hi"], 2)) == (-1.67, 1.74)
assert round(SU.loc["l=0", "lo"], 2) == -2.04 and round(SU.loc["l=0", "hi"], 2) == 2.12
assert [round(B1.loc[h, "b"], 2) for h in ("k=-2", "l=0", "l=1")] == [0.81, 0.06, -1.66]
assert [round(B2.loc[h, "b"], 2) for h in ("k=-3", "k=-2", "l=0", "l=1")] == [0.06, 2.27, 0.33, -1.38]

fig, ax = plt.subplots(figsize=(6.6, 4.4))
SER = [("All cohorts each horizon allows (main estimate)", A, "tau_rc", "D", "#1B3A5C", 0.0),
       ("Cohorts 2011-2021 held fixed", B1, "b", "s", "#4C78A8", 0.16),
       ("Cohorts 2014-2021 (placebo at F$-$2 fails)", B2, "b", "o", "0.5", -0.16)]
for lab, D, col, m, c, off in SER:
    xs, ys, lo, hi = [], [], [], []
    for h, x in XS.items():
        if h not in D.index:
            continue
        b = D.loc[h, col]
        xs.append(x + off)
        ys.append(b)
        lo.append(b - D.loc[h, "lo"])
        hi.append(D.loc[h, "hi"] - b)
        log.info(f"{lab} {h}: {b:.2f} [{D.loc[h, 'lo']:.2f}; {D.loc[h, 'hi']:.2f}]")
    mfc = "white" if m == "o" else c
    ax.errorbar(xs, ys, yerr=[lo, hi], fmt=m, color=c, mfc=mfc, ms=5, capsize=2.5, lw=1.2, label=lab, zorder=3)
    ax.plot([-1 + off], [0], m, color=c, ms=5, mfc="white", zorder=3)
    if D is A:
        for h in ("k=-2", "l=0", "l=1"):
            ax.plot([XS[h] + off] * 2, [SU.loc[h, "lo"], SU.loc[h, "hi"]], color=c, lw=6, alpha=0.18,
                    solid_capstyle="butt", zorder=2)
ax.plot([], [], color="#1B3A5C", lw=6, alpha=0.18, label="Sup-t band covering all horizons, main estimate")
ax.axhline(0, color="0.3", lw=0.7)
ax.axvline(-0.5, color="0.6", lw=0.7, ls="--")
ax.set_xticks([-3, -2, -1, 0, 1])
ax.set_xticklabels(["$-$3", "$-$2", "$-$1\n(reference)", "0", "+1"])
ax.set_xlabel("Census waves relative to the earthquake (0 = first wave after first shaking at MMI VI or above)", fontsize=8.5)
ax.set_ylabel("Percentage points")
ax.set_xlim(-3.5, 1.5)
ax.legend(frameon=False, fontsize=7.2, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
out = K.FIG / "fig_F13_event_study_v4.pdf"
fig.savefig(out)
assert out.exists()
log.info(f"wrote {out}")
log.info("# done")
