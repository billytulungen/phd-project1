"""
124_fig_bias_formula.py
-----------------------
Gambar: efek semu yang diprediksi rumus bias reversi (hanya data pra-paparan)
lawan estimasi desain standar per kohort, gate dan komposit. DIBACA dari log.

Sumber: 2. log/123_bias_formula_nb2005.log  (prediksi per kohort dan gabungan)
        2. log/98_history_matched_stacked_nb2005.log  (estimasi per kohort, tanpa riwayat)
        2. log/103_reversion_table_figure_nb2005.log  (estimasi gabungan)
Output: 5. output/figures/fig_wd_bias_formula.pdf (+ .png)
"""
import logging
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
logging.getLogger("fontTools").setLevel(logging.WARNING)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = PROJECT_ROOT / "2. log"
FIG = PROJECT_ROOT / "5. output" / "figures"
OUTCOMES = [("conflict_gate", "Mass-brawl gate", 1), ("conflict_any", "Subtype composite", 4)]
WAVE = {3: 2008, 4: 2011, 5: 2014, 6: 2018, 7: 2021, 8: 2024}
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.linewidth": 0.6,
                     "pdf.fonttype": 42})


def read(name: str) -> str:
    return (LOG / name).read_text(errors="ignore").replace("\n> ", "")


t123, t98, t103 = read("123_bias_formula_nb2005.log"), read("98_history_matched_stacked_nb2005.log"), \
    read("103_reversion_table_figure_nb2005.log")
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4), sharex=True, sharey=True)
for ax, (y, title, col) in zip(axes, OUTCOMES):
    xs, ys, ns = [], [], []
    for g in range(3, 9):
        m = re.search(rf"RESULT cohort{g} {y}: n=(\d+) .*?predicted=\s*(-?[\d.]+)", t123)
        a = re.search(rf"RESULT cohort{g} {y} hist=none =\s*(-?[\d.]+)", t98)
        assert m and a, f"tidak terbaca {y} {g}"
        ns.append(int(m.group(1)))
        xs.append(100 * float(m.group(2)))
        ys.append(100 * float(a.group(1)))
    pp = re.search(rf"RESULT pooled predicted {y} =\s*(-?[\d.]+)", t123)
    pa = re.search(rf"RESULT col{col} {y} hist=none: b=\s*(-?[\d.]+)", t103)
    assert pp and pa
    px, py = 100 * float(pp.group(1)), 100 * float(pa.group(1))
    log.info(f"{y}: pred {[round(v, 2) for v in xs]} actual {[round(v, 2) for v in ys]} "
             f"pooled {px:.2f} vs {py:.2f}")
    lim = (-6.5, 2.5)
    ax.plot(lim, lim, color="#999999", lw=0.8, ls="--")
    ax.axhline(0, color="#dddddd", lw=0.6)
    ax.axvline(0, color="#dddddd", lw=0.6)
    ax.scatter(xs, ys, s=[max(12, n / 6) for n in ns], facecolor="white", edgecolor="black", lw=0.9, zorder=3)
    for g, x, yv in zip(range(3, 9), xs, ys):
        ax.annotate(str(WAVE[g]), (x, yv), textcoords="offset points", xytext=(6, 4), fontsize=7)
    ax.scatter([px], [py], marker="D", s=40, color="black", zorder=4)
    ax.annotate("Pooled", (px, py), textcoords="offset points", xytext=(6, -10), fontsize=7)
    ax.set_xlim(*lim); ax.set_ylim(*lim)
    ax.set_title(title, fontsize=9.5)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Standard-design estimate (points)")
fig.text(0.5, -0.02, "Spurious effect predicted from pre-exposure data only (points)", ha="center", fontsize=8.5)
fig.tight_layout()
out = FIG / "fig_wd_bias_formula.pdf"
fig.savefig(out, bbox_inches="tight")
fig.savefig(out.with_suffix(".png"), dpi=150, bbox_inches="tight")
plt.close(fig)
log.info(f"[save] {out}")
