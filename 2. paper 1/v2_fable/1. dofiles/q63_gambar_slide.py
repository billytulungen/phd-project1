"""
q63_gambar_slide.py  (v2_fable; D223, presentation only: no new estimation, reads existing result files)
-------------------
Figures for the v8 seminar slides, in the slide palette (validated with the dataviz palette checker: #B4472D, #1F6FA8 on
#F7F5F0 pass lightness, chroma, CVD and contrast checks) and the slide font (Fira Sans):
  fig_slide_tren      share of units reporting a mass fight by census, hazard >= 0.40 g population (q30 v2, 7,545 units);
                      GATE: equals the r06 wave macros (VYWave*) to two decimals;
  fig_slide_hutan     main estimate and robustness checks, coefficient and 95% CI with district clusters (q40, q31, q48,
                      q58, q61, q62), with the leave-one-province-out exclusion highlighted;
  fig_slide_mekanisme census outcomes of Table 3, all units vs without the province that supplies most of the variation (q60).
Output: 5. output/figures/slide/fig_slide_{tren,hutan,mekanisme}.pdf; 2. log/q63_gambar_slide.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q63_gambar_slide.py"
"""
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
FIG = V2 / "5. output/figures/slide"
FIG.mkdir(parents=True, exist_ok=True)
log = K.get_log("q63_gambar_slide")
log.info("# q63 started (D223)")

FIRA = Path("/usr/local/texlive/2025/texmf-dist/fonts/opentype/public/fira")
for w in ("Regular", "Medium", "SemiBold"):
    fm.fontManager.addfont(str(FIRA / f"FiraSans-{w}.otf"))
INK, MUTED, GRID, PAPER = "#16222E", "#6B7480", "#E3E0D8", "#F7F5F0"
BATA, LAUT = "#B4472D", "#1F6FA8"
plt.rcParams.update({"font.family": "Fira Sans", "font.size": 9.5, "text.color": INK, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": INK, "axes.edgecolor": GRID, "figure.facecolor": PAPER,
                     "axes.facecolor": PAPER, "savefig.facecolor": PAPER, "pdf.fonttype": 3})
MAC = dict(re.findall(r"\\newcommand\{\\(V[A-Za-z]+)\}\{([^}]*)\}", (TAB / "angka_v8.tex").read_text()))


def num(m):
    return float(MAC[m].replace("$-$", "-"))


def tidy(ax, xgrid=True):
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0)
    if xgrid:
        ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def save(fig, name):
    out = FIG / f"{name}.pdf"
    fig.savefig(out, bbox_inches="tight")
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    log.info(f"output {out.name} ({out.stat().st_size / 1e3:.0f} kB)")


def id_(x):
    """Indonesian decimal comma."""
    return x.replace(".", ",").replace("-", "−")


# ── 1. trend of reported fights ─────────────────────────────────────────────────────────────────────────────────
W5 = [2011, 2014, 2018, 2021, 2024]
Q = pd.read_parquet(CLEAN / "q30_pop_pu040_v2.parquet", columns=["unit11_id", "wave", "y"])
yb = Q[Q.wave.isin(W5)].groupby("wave").y.mean()
for w, m in zip(W5, ["VYWaveOne", "VYWaveFour", "VYWaveEight", "VYWaveTwentyOne", "VYWaveTwentyFour"]):
    assert f"{yb[w]:.2f}" == MAC[m], (w, yb[w], MAC[m])
log.info(f"GATE trend = r06 wave macros: {yb.round(2).to_dict()} ({Q.unit11_id.nunique():,} units)")
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.axvspan(2019.9, 2022.1, color=GRID, alpha=0.55, lw=0)
ax.text(2021, 0.35, "pandemi", ha="center", va="bottom", fontsize=9, color=MUTED)
ax.plot(W5, yb.values, color=BATA, lw=2.2, marker="o", ms=8, mec=PAPER, mew=2, zorder=3)
for w in W5:
    ax.annotate(id_(f"{yb[w]:.1f}") + "%", (w, yb[w]), xytext=(0, 10), textcoords="offset points", ha="center",
                fontsize=11, color=INK, weight="medium")
ax.set_ylim(0, 7)
ax.set_xticks(W5)
ax.set_yticks([0, 2, 4, 6])
ax.set_yticklabels([f"{v}%" for v in (0, 2, 4, 6)], color=MUTED)
ax.grid(axis="y", color=GRID, lw=0.8)
tidy(ax, xgrid=False)
ax.tick_params(axis="x", colors=INK)
save(fig, "fig_slide_tren")

# ── 2. forest plot of checks (high-hazard zone, intensity above V, district 95% CI) ────────────────────────────
Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & (Q40.populasi == "PU040") & (Q40.indeks == "MMI_SM")]
Q31 = pd.read_csv(TAB / "q31/q31_twfe.csv")
Q48 = pd.read_csv(TAB / "q48/q48_buang.csv")
Q48 = Q48[(Q48.populasi == "PU040") & (Q48.indeks == "MMI_SM")]
Q58 = pd.read_csv(TAB / "q58/q58_hasil.csv").query("populasi == 'PU040' and indeks == 'MMI_SM'")
Q61 = pd.read_csv(TAB / "q61/q61_hasil.csv").query("populasi == 'PU040' and indeks == 'MMI_SM'")
Q62 = pd.read_csv(TAB / "q62/q62_hasil.csv").query("populasi == 'PU040' and indeks == 'MMI_SM'")


def one(d, lo="ci_lo_kab", hi="ci_hi_kab"):
    assert len(d) == 1, len(d)
    r = d.iloc[0]
    return float(r.b), float(r[lo]), float(r[hi])


main = Q40[(Q40.spek == 2) & Q40.kontrol_pend2010]
ROWS = [("Spesifikasi utama", one(main, "ci_bawah", "ci_atas"), "utama"),
        ("Tanpa kontrol penduduk", one(Q40[(Q40.spek == 2) & ~Q40.kontrol_pend2010], "ci_bawah", "ci_atas"), ""),
        ("Satuan dari silsilah desa 2005", one(Q31[(Q31.basis == 2005) & (Q31.populasi == "PU040") & (Q31.indeks == "MMI_SM") & (Q31.spek == 2)],
                                               "ci_bawah", "ci_atas"), ""),
        ("+ kelas bahaya × gelombang", one(Q58[Q58.spek == "Hb"]), ""),
        ("Provinsi × kelas bahaya × gelombang", one(Q58[Q58.spek == "Hc"]), ""),
        ("+ kota × gelombang", one(Q61[Q61.spek == "Ka"]), ""),
        ("Waktu paruh 36 bulan", one(Q62[Q62.waktu_paruh_bln == 36]), ""),
        ("Waktu paruh 144 bulan", one(Q62[Q62.waktu_paruh_bln == 144]), ""),
        ("Tanpa sensus 2021", one(Q48[(Q48.uji == "tanpa_2021") & (Q48.koef == "G")]), ""),
        ("Kabupaten × gelombang", one(Q40[(Q40.spek == 4) & Q40.kontrol_pend2010], "ci_bawah", "ci_atas"), ""),
        ("Tanpa satu provinsi", one(Q48[(Q48.uji == "tanpa_sulteng") & (Q48.koef == "G")]), "tanpa")]
assert abs(ROWS[0][1][0] - num("VMainB" if "VMainB" in MAC else "VFortyMmiProvB")) < 0.006
fig, ax = plt.subplots(figsize=(5.6, 3.05))
n = len(ROWS)
bmain = ROWS[0][1][0]
ax.axvline(0, color=INK, lw=1)
ax.axvline(bmain, color=BATA, lw=1, ls=(0, (3, 3)), alpha=0.7)
for i, (lab, (b, lo, hi), kind) in enumerate(ROWS):
    y = n - 1 - i
    col = BATA if kind == "utama" else (LAUT if kind == "tanpa" else INK)
    ax.plot([lo, hi], [y, y], color=col, lw=2, solid_capstyle="round")
    ax.plot(b, y, "o", ms=6.5 if kind else 5.5, color=col, mec=PAPER, mew=1.8, zorder=3)
    ax.text(1.02, y, id_(f"{b:.2f}"), va="center", ha="left", fontsize=9, color=col if kind else INK,
            weight="semibold" if kind else "regular", transform=ax.get_yaxis_transform())
ax.set_yticks(range(n))
ax.set_yticklabels([r[0] for r in ROWS][::-1])
for t, (_, _, kind) in zip(ax.get_yticklabels(), ROWS[::-1]):
    if kind:
        t.set_color(BATA if kind == "utama" else LAUT)
        t.set_fontweight("semibold")
ax.set_xlabel("Poin per SD stok guncangan (CI 95%, klaster kabupaten)", fontsize=8.5, color=MUTED)
xs = ax.get_xticks(); ax.set_xticks(xs)
ax.set_xticklabels([id_(f"{x:g}") for x in xs])
ax.set_ylim(-0.7, n - 0.4)
ax.text(1.02, n - 0.35, "b", ha="left", va="bottom", fontsize=10, color=MUTED, style="italic", transform=ax.get_yaxis_transform())
tidy(ax)
save(fig, "fig_slide_hutan")
log.info("forest rows: " + "; ".join(f"{r[0]} {r[1][0]:.3f} [{r[1][1]:.3f}, {r[1][2]:.3f}]" for r in ROWS))

# ── 3. mechanism outcomes with and without the province ────────────────────────────────────────────────────────
Q60 = pd.read_csv(TAB / "q60/q60_hasil.csv").query("populasi == 'PU040'")
MO = [("konflik_vil", "Perkelahian antardesa"), ("konflik_grp", "Perkelahian antarkelompok warga"), ("kej_theft", "Pencurian"),
      ("gotong_umum_mayoritas", "Kegiatan bersama, kebanyakan warga"), ("gotong_musibah_mayoritas", "Bantuan musibah, kebanyakan warga"),
      ("gotong_musibah_ada", "Bantuan musibah, sebagian warga")]
fig, ax = plt.subplots(figsize=(5.6, 2.95))
ax.axvline(0, color=INK, lw=1)
for i, (o, lab) in enumerate(MO):
    y = len(MO) - 1 - i
    for uji, col, dy in (("penuh", BATA, 0.16), ("tanpa_prov72", LAUT, -0.16)):
        r = Q60[(Q60.luaran == o) & (Q60.uji == uji)].iloc[0]
        ax.plot([r.ci_lo_kab, r.ci_hi_kab], [y + dy, y + dy], color=col, lw=2, solid_capstyle="round", alpha=0.85)
        ax.plot(r.b, y + dy, "o", ms=6, color=col, mec=PAPER, mew=1.3, zorder=3)
ax.set_yticks(range(len(MO)))
ax.set_yticklabels([m[1] for m in MO][::-1])
ax.set_xlabel("Poin per SD stok guncangan (CI 95%, klaster kabupaten)", fontsize=8.5, color=MUTED)
xs = ax.get_xticks(); ax.set_xticks(xs)
ax.set_xticklabels([id_(f"{x:g}") for x in xs])
ax.plot([], [], "o-", color=BATA, lw=2, ms=7, label="Semua satuan")
ax.plot([], [], "o-", color=LAUT, lw=2, ms=7, label="Tanpa satu provinsi")
ax.legend(loc="lower left", frameon=False, fontsize=9, ncol=2, bbox_to_anchor=(0, 1.0), handlelength=1.6)
ax.set_ylim(-0.6, len(MO) - 0.4)
tidy(ax)
save(fig, "fig_slide_mekanisme")
log.info("# done (D223)")
