"""
p37_ilustrasi_paparan.py  (v2_fable; schematic figure for the promotor report; no data are read)
------------------------
Illustration of the earthquake exposure index used in the promotor report (D77):
  Gempa_it = sum_{t'} exp(-theta (t - t')) sum_{k in K_t'} Richter_k / d_ik^2 * 1{e_ik <= 100 km}
with d = hypocentral distance and e = epicentral distance (catalogue only, no MMI).
Panels: (a) map view of one village and five hypothetical earthquakes with their felt radius;
(b) cross-section: epicentral distance, depth, hypocentral distance; (c) timeline: age weight (half-life 6 years,
window 15 years) and each quake's contribution. The five earthquakes are invented for illustration.
Output: quality_reports/laporan_promotor_2026-11-17/fig_ilustrasi.pdf; 5. output/figures/p37_ilustrasi_paparan.{pdf,png}
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
from scipy.optimize import brentq

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p37_ilustrasi_paparan")
C0, C1, C2, C4, M1, M2 = 2.085, 1.428, -1.402, 0.078, -0.209, 2.042   # AllenEtAl2012Rhypo (00. input/ipe_allen2012)
THETA = np.log(2) / 72                                                # per month, half-life 6 years


def ipe(m, rh):
    rm = M1 + M2 * np.exp(m - 5.0)
    f = C2 * np.log(np.sqrt(rh ** 2 + rm ** 2)) + (C4 * np.log(rh / 50.0) if rh > 50 else 0.0)
    return C0 + C1 * m + f


def felt_radius(m, h):
    """Epicentral radius (km) within which predicted intensity >= V; 0 if never reached."""
    if ipe(m, h) < 5.0:
        return 0.0
    rh = brentq(lambda r: ipe(m, r) - 5.0, h, 5000.0)
    return float(np.sqrt(max(rh ** 2 - h ** 2, 0.0)))


# hypothetical quakes: x, y (km from the village), magnitude, depth (km), age (months before the enumeration)
Q = [("A", 30, 25, 6.0, 10, 20), ("B", -95, 60, 6.5, 70, 60), ("C", 110, -90, 7.2, 30, 110),
     ("D", -50, -55, 5.3, 120, 40), ("E", 150, 125, 5.6, 15, 150)]
OFF = {"A": (10, 6), "B": (-40, 22), "C": (14, -4), "D": (-40, -44), "E": (-60, 14)}
rows = []
for nm, x, y, m, h, a in Q:
    e = float(np.hypot(x, y))
    d = float(np.hypot(e, h))
    R = felt_radius(m, h)
    felt = e <= 100.0                       # D77: fixed 100 km radius
    w = float(np.exp(-THETA * a))
    rows.append(dict(nm=nm, x=x, y=y, m=m, h=h, a=a, e=e, d=d, R=R, felt=felt, w=w,
                     term=(m / d ** 2) * w * felt))
    log.info(f"{nm}: M{m} depth {h} km, epicentral {e:.0f} km, hypocentral {d:.0f} km, felt radius {R:.0f} km, "
             f"felt {felt}, age {a} months, weight {w:.2f}, term {(m / d ** 2) * w * felt:.5f}")

plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
INK, SOFT, FELT, NOT = "#2f3e4e", "#9aa7b4", "#3f6f8f", "#b9c3cc"
cmap = plt.get_cmap("Blues_r")
fig = plt.figure(figsize=(11, 7.6))
gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], width_ratios=[1.15, 1], hspace=0.38, wspace=0.22)

# (a) map view
ax = fig.add_subplot(gs[0, 0])
for r in rows:
    col = cmap(min(r["h"], 130) / 160)
    ax.plot([0, r["x"]], [0, r["y"]], color=FELT if r["felt"] else NOT, lw=1.0 if r["felt"] else 0.7,
            ls="-" if r["felt"] else ":")
    ax.scatter(r["x"], r["y"], s=25 * (r["m"] - 4) ** 2.2, color=col, ec=INK, lw=0.6, zorder=3)
    lab = (f"{r['nm']}: M{r['m']}, kedalaman {r['h']} km\n"
           + ("dalam 100 km: dihitung" if r["felt"] else "di luar 100 km: nol"))
    ax.annotate(lab, (r["x"], r["y"]), xytext=OFF[r["nm"]], textcoords="offset points", fontsize=7,
                color=INK if r["felt"] else SOFT)
ax.add_patch(Circle((0, 0), 100, fill=False, ls="--", lw=1.0, ec=FELT))
ax.scatter(0, 0, marker="^", s=140, color="#c98a4b", ec=INK, zorder=4)
ax.annotate("Desa $i$", (0, 0), xytext=(8, -12), textcoords="offset points", fontsize=8, color=INK)
ax.set_xlim(-250, 300)
ax.set_ylim(-270, 230)
ax.set_aspect("equal")
ax.set_xlabel("km (timur–barat)")
ax.set_ylabel("km (utara–selatan)")
ax.set_title("(a) Gempa di sekitar desa: magnitudo, kedalaman, dan radius 100 km", loc="left", fontsize=8.5)
ax.text(0.01, 0.01, "Lingkaran putus-putus: radius 100 km dari episentrum ke desa.\n"
        "Ukuran titik: magnitudo. Warna lebih terang: gempa lebih dalam.",
        transform=ax.transAxes, fontsize=6.5, color=SOFT, va="bottom")

# (b) cross-section
ax = fig.add_subplot(gs[0, 1])
e, h = 60, 35
ax.axhline(0, color=INK, lw=1.2)
ax.fill_between([-15, 85], 0, -60, color="#eef2f5", zorder=0)
ax.scatter(0, -h, marker="*", s=260, color=cmap(0.35), ec=INK, zorder=3)
ax.scatter(0, 0, marker="x", s=40, color=INK, zorder=3)
ax.scatter(e, 0, marker="^", s=140, color="#c98a4b", ec=INK, zorder=3)
ax.annotate("", xy=(e, 2), xytext=(0, 2), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9))
ax.text(e / 2, 4, "jarak episentral $e$", ha="center", fontsize=7.5, color=INK)
ax.annotate("", xy=(-4, 0), xytext=(-4, -h), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.9))
ax.text(-6, -h / 2, "kedalaman $h$", ha="right", va="center", fontsize=7.5, color=INK, rotation=90)
ax.plot([0, e], [-h, 0], color=FELT, lw=1.6)
ax.text(e * 0.55, -h * 0.55, r"$d=\sqrt{e^{2}+h^{2}}$", fontsize=9, color=FELT, rotation=28)
ax.text(-14, 6, "episentrum", fontsize=6.5, color=SOFT)
ax.text(2, -h - 6, "sumber gempa (hiposentrum)", fontsize=6.5, color=SOFT)
ax.text(e, -6, "desa $i$", ha="center", fontsize=7, color=INK)
ax.set_xlim(-25, 85)
ax.set_ylim(-60, 12)
ax.set_xticks([])
ax.set_yticks([])
ax.spines[["left", "bottom"]].set_visible(False)
ax.set_title("(b) Kedalaman masuk lewat jarak ke sumber gempa", loc="left", fontsize=8.5)
ax.text(-23, -57, "Gempa yang lebih dalam: jarak ke desa lebih jauh, guncangan di permukaan lebih lemah.",
        fontsize=6.5, color=SOFT)

# (c) timeline
ax = fig.add_subplot(gs[1, :])
a = np.arange(0, 181)
ax.plot(a, np.exp(-THETA * a), color=INK, lw=1.2, label=r"bobot umur $e^{-\theta(t-t')}$, waktu paruh 6 tahun")
ax.axvline(72, color=SOFT, lw=0.7, ls=":")
ax.text(73, 0.93, "6 tahun:\nbobot 0,5", fontsize=6.5, color=SOFT)
tmax = max(r["term"] for r in rows) or 1.0
for r in rows:
    if r["felt"]:
        ax.vlines(r["a"], 0, r["term"] / tmax, color=FELT, lw=5, alpha=0.85)
        ax.text(r["a"] - 2, max(r["term"] / tmax, 0.12) + 0.03, f"{r['nm']}: M{r['m']}, d = {r['d']:.0f} km, "
                f"bobot {r['w']:.2f}".replace(".", ","), ha="right", fontsize=7, color=FELT)
    else:
        ax.scatter(r["a"], 0.02, marker="o", s=18, color=NOT, zorder=3)
        ax.text(r["a"], 0.06, f"{r['nm']} (0)", ha="center", fontsize=7, color=SOFT)
ax.set_xlim(185, -5)
ax.set_ylim(0, 1.12)
ax.set_xlabel("Umur gempa pada awal pencacahan PODES gelombang $t$ (bulan; 0 = saat pencacahan, 180 = 15 tahun)")
ax.set_ylabel("Bobot / sumbangan (relatif)")
ax.set_title("(c) Akumulasi: setiap gempa dalam 100 km menyumbang Richter$/d^2$ dikali bobot umurnya; gempa di luar "
             "radius menyumbang nol", loc="left", fontsize=8.5)
ax.legend(frameon=False, fontsize=7, loc="upper left")
fig.text(0.5, 0.005, r"$\mathrm{Gempa}_{it}=\sum_{t'=t-180}^{t}e^{-\theta(t-t')}\sum_{k\in K_{t'}}"
         r"\frac{\mathrm{Richter}_k}{d_{ik}^{2}}\,\mathbf{1}\{e_{ik}\leq 100\ \mathrm{km}\}$"
         "      (ilustrasi; lima gempa A–E adalah contoh, bukan data)", ha="center", fontsize=9, color=INK)
OUT = K.V2 / "quality_reports/laporan_promotor_2026-11-17"
fig.savefig(OUT / "fig_ilustrasi.pdf", bbox_inches="tight")
fig.savefig(K.FIG / "p37_ilustrasi_paparan.pdf", bbox_inches="tight")
fig.savefig(K.FIG / "p37_ilustrasi_paparan.png", dpi=160, bbox_inches="tight")
log.info("# done")
