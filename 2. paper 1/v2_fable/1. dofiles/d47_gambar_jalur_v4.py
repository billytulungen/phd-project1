"""
d47_gambar_jalur_v4.py  (v2_fable; D31, logged in log_deviasi_v3.md 21:10 before this code)
----------------------
One figure of every estimate of the effect of first shaking at MMI >= VI in the hazard-zone population that the paper
reports, in two panels (first and second census wave after the earthquake). No estimation: reads saved outputs.
Input : 5. output/tables/{d39_tangga_v4.csv, d31_hasil_v3.csv, d22_estimator_lengkap_v3_krb_vi.csv}
Output: 5. output/figures/fig_F11_jalur_v4.pdf
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d47_gambar_jalur_v4.py"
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

log = K.get_log("d47_gambar_jalur_v4")
D39 = pd.read_csv(K.TAB / "d39_tangga_v4.csv").set_index(["anak_tangga", "aturan_overlap", "horizon"])
A1 = pd.read_csv(K.TAB / "d31_hasil_v3.csv")
A1 = A1[(A1.varian == "A1 (spesifikasi utama)") & (A1.desain == "fe") & (A1.aturan_overlap == 30)].set_index("horizon")
E = pd.read_csv(K.TAB / "d22_estimator_lengkap_v3_krb_vi.csv")
E = E[E.desain == "fe"].set_index(["est", "spek", "horizon"])
assert round(D39.loc[("R2", 30, "l=0"), "tau_rc"], 2) == 0.04 and round(D39.loc[("R2", 30, "l=1"), "tau_rc"], 2) == -1.45

rows = []   # (group, label, h, b, lo, hi, main)
for h in ("l=0", "l=1"):
    rows.append(("A", "Same province, no corrections", h, A1.loc[h, "b"], A1.loc[h, "lo"],
                 A1.loc[h, "hi"], False))
    for rg, lab in (("R0", "Same province, recentred"), ("R1", "+ matched on report two waves before"),
                    ("R2", "+ 2005 characteristics: MAIN ESTIMATE")):
        r = D39.loc[(rg, 30, h)]
        rows.append(("B", lab, h, r.tau_rc, r.lo, r.hi, rg == "R2"))
    r = D39.loc[("R2", 0, h)]
    rows.append(("C", "Main estimator, all cells (placebo fails)", h, r.tau_rc, r.lo, r.hi, False))
    for est, lab in (("TWFE ES", "Event-study regression"), ("ETWFE Wooldridge", "Extended TWFE"),
                     ("Stacked WFH", "Stacked"), ("Sun-Abraham", "Sun-Abraham"), ("BJS", "Imputation"),
                     ("dCdH", "de Chaisemartin-D'Haultfoeuille")):
        for spek, grp in (("N", "national"),
                          ("P", "province x wave")):
            if (est, spek, h) in E.index:
                r = E.loc[(est, spek, h)]
                rows.append((grp, f"{lab}, {grp}", h, r.b_pp, r.ci_lo_cv3, r.ci_hi_cv3, False))
R = pd.DataFrame(rows, columns=["grp", "lab", "h", "b", "lo", "hi", "main"])
log.info("\n" + R.round(2).to_string(index=False))
for h in ("l=0", "l=1"):
    x = R[R.h == h]
    log.info(f"{h}: {len(x)} estimates; point estimates from {x.b.min():.2f} to {x.b.max():.2f}; "
             f"intervals excluding zero {int(((x.lo > 0) | (x.hi < 0)).sum())}")

keys = R[R.h == "l=0"][["grp", "lab"]].apply(tuple, axis=1).tolist()
fig, axes = plt.subplots(1, 2, figsize=(7.0, 5.0), sharey=True)
for ax, h, ttl in zip(axes, ("l=0", "l=1"), ("First census wave after", "Second census wave after")):
    x = R[R.h == h].set_index(["grp", "lab"]).reindex(keys)
    ys = list(range(len(keys)))[::-1]
    for y, (k, r) in zip(ys, x.iterrows()):
        if pd.isna(r.b):
            continue
        c = "#C0392B" if r.main else "#1B3A5C"
        ax.plot([r.lo, r.hi], [y, y], color=c, lw=1.6 if r.main else 1.0)
        ax.plot(r.b, y, "D" if r.main else "o", color=c, ms=5 if r.main else 3.5)
    ax.axvline(0, color="0.4", lw=0.7, ls=":")
    ax.set_title(ttl, fontsize=9)
    ax.tick_params(labelsize=7)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
labels = []
prev = None
for g, l in keys:
    labels.append(l)
    prev = g
axes[0].set_yticks(list(range(len(keys)))[::-1])
axes[0].set_yticklabels(labels, fontsize=6.3)
fig.supxlabel("Percentage points (95 percent interval)", fontsize=8)
fig.tight_layout()
out = K.FIG / "fig_F11_jalur_v4.pdf"
fig.savefig(out)
log.info(f"wrote {out}")
log.info("# done")
