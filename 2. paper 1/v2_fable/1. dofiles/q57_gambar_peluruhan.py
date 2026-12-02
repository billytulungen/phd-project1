"""
q57_gambar_peluruhan.py  (v2_fable; deviation D215, logged BEFORE this code; exposure only, no estimation)
-----------------------
Appendix figure on the exposure index:
  (A) weight of an earthquake in the stock as a function of its age, w(a) = 2^(-a/72), a in months;
  (B) mean village stock of intensity above V on the island of Lombok on 1 January 2006-2025 (q55_ringkas.csv, D211b),
      with the first day of enumeration of each PODES census (jadwal_pencacahan_v2.csv) marked.
Output: 5. output/figures/fig_v8_peluruhan.{pdf,png}; 2. log/q57_gambar_peluruhan.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q57_gambar_peluruhan.py"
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
FIG, TAB = V2 / "5. output/figures", V2 / "5. output/tables"
log = K.get_log("q57_gambar_peluruhan")
log.info("# q57 started (D215)")
INK, LINE, MARK = "#1f2328", "#2f5d8a", "#a6442e"
HL = 72.0

S = pd.read_csv(TAB / "q55/q55_ringkas.csv")
S = S[S.prov == "lombok"].sort_values("year")
assert len(S) == 20, len(S)
J = pd.read_csv(V2 / "4. cleandata/jadwal_pencacahan_v2.csv")
J = J[J.wave.isin([2011, 2014, 2018, 2021, 2024])]
cen = pd.to_datetime(J.enum_start)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.8), constrained_layout=True)
m = np.linspace(0, 240, 241)
a1.plot(m, 2 ** (-m / HL), color=LINE, lw=1.8)
for mm in (12, 36, 72, 144):
    w = 2 ** (-mm / HL)
    a1.scatter([mm], [w], color=MARK, s=22, zorder=3)
    a1.annotate(f"{mm} months: {w:.2f}", (mm, w), xytext=(6, 4), textcoords="offset points", fontsize=8, color=INK)
a1.set_xlabel("Age of the earthquake at enumeration (months)", color=INK)
a1.set_ylabel("Weight in the stock", color=INK)
a1.set_title("A. Weight of an earthquake by age", fontsize=10, loc="left", color=INK)
t = pd.to_datetime(S.year.astype(str) + "-01-01")
a2.plot(t, S["mean"], color=LINE, lw=1.8, marker="o", ms=3)
top = S["mean"].max()
a2.set_ylim(0, top * 1.35)
for c in cen:
    a2.axvline(c, color="#999999", lw=0.8, ls="--")
    a2.text(c, top * 1.08, f"PODES {c.year} ", rotation=90, va="bottom", ha="right", fontsize=7, color="#555555")
a2.set_ylabel("Mean village stock, intensity above V", color=INK)
a2.set_title("B. Lombok: mean village stock on 1 January", fontsize=10, loc="left", color=INK)
for ax in (a1, a2):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=INK)
for e in ("pdf", "png"):
    out = FIG / f"fig_v8_peluruhan.{e}"
    fig.savefig(out, dpi=250, bbox_inches="tight")
    log.info(f"output {out.name} ({out.stat().st_size / 1e6:.2f} MB)")
plt.close(fig)
log.info(f"Lombok mean stock 2018 {S.loc[S.year == 2018, 'mean'].iloc[0]:.3f}, 2019 {S.loc[S.year == 2019, 'mean'].iloc[0]:.3f}, "
         f"2025 {S.loc[S.year == 2025, 'mean'].iloc[0]:.3f}")
log.info("# done (D215)")
