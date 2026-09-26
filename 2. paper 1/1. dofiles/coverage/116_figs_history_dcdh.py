"""
116_figs_history_dcdh.py
------------------------
Dua gambar untuk naskah World Development, DIBACA dari log Stata (tidak ada
angka yang diketik):

  fig_wd_history_length.pdf  estimasi desain stacked menurut panjang riwayat
                             konflik yang dikendalikan (tanpa, 1, 2, 3 gelombang,
                             seluruh jalur), gate dan komposit, SK 95% klaster
                             kabupaten. Sumber: 2. log/104_history_design_extensions_nb2005.log
  fig_wd_dcdh_episodic.pdf   estimasi dCdH untuk paparan episodik, tanpa tren
                             provinsi, klaster kabupaten, dengan gelombang tepat
                             sebelum guncangan sebagai rujukan.
                             Sumber: 2. log/111_dcdh_episodic_history_nb2005.log

Catatan waktu dCdH (did_multiplegt_dyn, help file): Placebo_l membandingkan
perubahan hasil dari F-1 ke F-1-l, Effect_l dari F-1 ke F-1+l. Dengan F-1 = 0,
Placebo_1 berada di F-2, Placebo_2 di F-3, Effect_1 di F.

Output: 5. output/figures/fig_wd_history_length.pdf, fig_wd_dcdh_episodic.pdf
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
logging.getLogger("fontTools").setLevel(logging.WARNING)   # redam log subset font

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = PROJECT_ROOT / "2. log"
FIG = PROJECT_ROOT / "5. output" / "figures"
OUTCOMES = [("conflict_gate", "Mass-brawl gate"), ("conflict_any", "Subtype composite")]
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.linewidth": 0.6,
                     "pdf.fonttype": 42})


def read_log(name: str) -> str:
    """Baca log dan sambung baris lanjutan Stata."""
    return (LOG / name).read_text(errors="ignore").replace("\n> ", "")


def save(fig, name: str) -> None:
    """Simpan PDF dan PNG pratinjau."""
    out = FIG / name
    fig.savefig(out, bbox_inches="tight")
    fig.savefig(out.with_suffix(".png"), dpi=150, bbox_inches="tight")
    plt.close(fig)
    assert out.exists()
    log.info(f"[save] {out}")


# ── Gambar 1: panjang riwayat ────────────────────────────────────────────────
t104 = read_log("104_history_design_extensions_nb2005.log")
LEVELS = [("none", "None"), ("1", "Last wave"), ("L", "Last two\nwaves"),
          ("3", "Last three\nwaves"), ("S", "Full\nhistory")]
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
for ax, (y, title) in zip(axes, OUTCOMES):
    b, s = [], []
    for code, _ in LEVELS:
        m = re.search(rf"RESULT len {y} hist={code} =\s*(-?[\d.]+) \(\s*([\d.]+)\)", t104)
        assert m, f"tidak terbaca: {y} {code}"
        b.append(100 * float(m.group(1)))
        s.append(100 * float(m.group(2)))
    log.info(f"{y}: {[round(v, 2) for v in b]}")
    x = list(range(len(LEVELS)))
    ax.axhline(0, color="#999999", lw=0.7)
    ax.errorbar(x, b, yerr=[1.96 * v for v in s], fmt="o-", color="black",
                ecolor="#777777", capsize=3, ms=4, lw=1)
    ax.set_xticks(x)
    ax.set_xticklabels([lab for _, lab in LEVELS], fontsize=7.5)
    ax.set_title(title, fontsize=9.5)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Estimated effect (percentage points)")
fig.text(0.5, -0.02, "Pre-exposure conflict history held fixed", ha="center", fontsize=8.5)
fig.tight_layout()
save(fig, "fig_wd_history_length.pdf")

# ── Gambar 2: dCdH episodik ──────────────────────────────────────────────────
t111 = (LOG / "111_dcdh_episodic_history_nb2005.log").read_text(errors="ignore")
# blok did_multiplegt_dyn berurutan: gate none, gate prov, any none, any prov, ...
eff = re.findall(r"^\s+Effect_(\d) \|\s+(-?[\d.]+)\s+([\d.]+)", t111, flags=re.M)
pla = re.findall(r"^\s+Placebo_(\d) \|\s+(-?[\d.]+)\s+([\d.]+)", t111, flags=re.M)
assert len(eff) >= 12 and len(pla) >= 8, "blok dCdH tidak lengkap"
BLOCK = {"conflict_gate": 0, "conflict_any": 2}   # tanpa tren provinsi
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
for ax, (y, title) in zip(axes, OUTCOMES):
    k = BLOCK[y]
    e = eff[3 * k: 3 * k + 3]
    p = pla[2 * k: 2 * k + 2]
    assert [r[0] for r in e] == ["1", "2", "3"] and [r[0] for r in p] == ["1", "2"]
    xs = [-3, -2, 0, 1, 2]
    bs = [100 * float(v) for v in (p[1][1], p[0][1], e[0][1], e[1][1], e[2][1])]
    ss = [100 * float(v) for v in (p[1][2], p[0][2], e[0][2], e[1][2], e[2][2])]
    log.info(f"{y}: {dict(zip(xs, [round(v, 2) for v in bs]))}")
    ax.axhline(0, color="#999999", lw=0.7)
    ax.axvline(-0.5, color="#b22222", lw=0.8, ls="--")
    ax.errorbar(xs, bs, yerr=[1.96 * v for v in ss], fmt="o", color="black",
                ecolor="#777777", capsize=3, ms=4)
    ax.plot([-1], [0], marker="o", mfc="white", mec="black", ms=4, ls="none")
    ax.set_xticks([-3, -2, -1, 0, 1, 2])
    ax.set_xticklabels(["$-3$", "$-2$", "$-1$\n(ref.)", "0", "+1", "+2"], fontsize=7.5)
    ax.set_title(title, fontsize=9.5)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Estimate (percentage points)")
fig.text(0.5, -0.02, "Census waves relative to the first wave recording fresh damaging shaking",
         ha="center", fontsize=8.5)
fig.tight_layout()
save(fig, "fig_wd_dcdh_episodic.pdf")
