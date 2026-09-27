"""
130_fig_eventstudy_compare.py
-----------------------------
Gambar lampiran: studi peristiwa Sun-Abraham (log 129) berdampingan dengan
studi peristiwa desain stacked tanpa dan dengan riwayat penuh (log 104), gate dan
komposit, rujukan gelombang sebelum paparan (-1), SK 95% klaster kabupaten.
Semua angka DIBACA dari log.

Output: 5. output/figures/fig_wd_eventstudy_sa.pdf (+ .png)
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
OUTCOMES = [("conflict_gate", "Mass-brawl gate"), ("conflict_any", "Subtype composite")]
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.linewidth": 0.6,
                     "pdf.fonttype": 42})


def read(name: str) -> str:
    return (LOG / name).read_text(errors="ignore").replace("\n> ", "")


t129, t104 = read("129_eventstudy_sa_nb2005.log"), read("104_history_design_extensions_nb2005.log")
STACK_K = {"e_m4": -4, "e_m3": -3, "e_m2": -2, "e_p0": 0, "e_p1": 1, "e_p2": 2}
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.1), sharey=True)
for ax, (y, title) in zip(axes, OUTCOMES):
    series = []
    sa = [(int(k), float(b), float(s)) for k, b, s in
          re.findall(rf"RESULT sa {y} k=(-?\d+) =\s*(-?[\d.]+) \(\s*([\d.]+)\)", t129)]
    assert len(sa) == 6, f"SA tidak lengkap {y}"
    series.append(("Sun and Abraham", sa, "#D55E00", "s", -0.18))
    for h, lab, col, mk, off in [("none", "Stacked, standard", "#777777", "o", 0.0),
                                 ("S", "Stacked, full history", "black", "D", 0.18)]:
        pts = []
        for key, k in STACK_K.items():
            m = re.search(rf"RESULT es {y} hist={h} {key} =\s*(-?[\d.]+) \(\s*([\d.]+)\)", t104)
            assert m, f"stacked tidak terbaca {y} {h} {key}"
            pts.append((k, float(m.group(1)), float(m.group(2))))
        series.append((lab, pts, col, mk, off))
    ax.axhline(0, color="#bbbbbb", lw=0.7)
    ax.axvline(-0.5, color="#b22222", lw=0.8, ls="--")
    for lab, pts, col, mk, off in series:
        xs = [k + off for k, _, _ in pts]
        bs = [100 * b for _, b, _ in pts]
        es = [196 * s for _, _, s in pts]
        ax.errorbar(xs, bs, yerr=es, fmt=mk, color=col, ecolor=col, ms=3.5, capsize=2,
                    lw=0.9, label=lab)
        log.info(f"{y} {lab}: {[round(v, 2) for v in bs]}")
    ax.plot([-1], [0], marker="o", mfc="white", mec="black", ms=4, ls="none")
    ax.set_xticks([-4, -3, -2, -1, 0, 1, 2])
    ax.set_xticklabels(["$\\leq -4$", "$-3$", "$-2$", "$-1$", "0", "+1", "$\\geq$+2"], fontsize=7.5)
    ax.set_title(title, fontsize=9.5)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Estimate (percentage points)")
axes[1].legend(frameon=False, fontsize=7, loc="lower left")
fig.text(0.5, -0.02, "Census waves relative to first exposure", ha="center", fontsize=8.5)
fig.tight_layout()
out = FIG / "fig_wd_eventstudy_sa.pdf"
fig.savefig(out, bbox_inches="tight")
fig.savefig(out.with_suffix(".png"), dpi=150, bbox_inches="tight")
plt.close(fig)
log.info(f"[save] {out}")
