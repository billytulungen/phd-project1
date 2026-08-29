# Forest plot pembanding estimator.
#
# KENAPA SKRIP INI ADA. Versi lama figur ini dibangun dari angka yang
# DI-HARDCODE di 10_eventstudy_estcomp_figs_nb2005.do. Tabel
# tab_estimator_comparison.tex sejak itu dibangun ulang, figurnya tidak, dan
# kedelapan barisnya menyimpang. Yang paling parah baris CS(2021): figur memuat
# -0.0108 (SE 0.0055) sehingga batas atas CI menyentuh nol, sementara tabel
# memuat -0.0150 (SE 0.0043) yang jelas mengecualikan nol. Teks paper mengklaim
# "every confidence interval lies below zero"; figurnya membantah klaim itu.
#
# Skrip ini MEMBACA tabel, jadi figur tidak bisa lagi menyimpang darinya, dan
# menolak menulis figur kalau ada satu CI saja yang memuat nol.
import re, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = "6. paper/tables/tab_estimator_comparison.tex"
OUT = "5. output/figures/fig_estimator_comparison_nb2005.pdf"
NAVY = "#1F3864"

# Label tampilan, dipetakan dari awalan baris di tabel. Angka SELALU dari tabel.
LABELS = [
    (r"TWFE ($D_{\text{treat}}$)",           "TWFE, absorbing (controls)"),
    (r"TWFE ($D_{\text{treat}}$, balanced)", "TWFE, absorbing (balanced, no controls)"),
    (r"CS(2021) overall ATT",                "CS(2021) overall ATT"),
    (r"BJS imputation (Borusyak et al.)",    "BJS imputation (controls)"),
    (r"Sun--Abraham IW, effect at $t_0$",    "Sun-Abraham IW, effect at t0"),
    (r"dCdH, Effect$_1$ (absorbing)",        "dCdH Effect(1), absorbing"),
    (r"TWFE ($D_{\text{interval}}$)",        "TWFE, episodic D_interval (controls)"),
    (r"dCdH, Effect$_1$ (switching)",        "dCdH Effect(1), switching (episodic)"),
]

rows = open(SRC, encoding="utf-8").read().split("\n")
num = re.compile(r"\$(-?\d*\.\d+)\^?\{?\**\}?\$\s*&\s*\$\((\d*\.\d+)\)\$")

found = {}
for line in rows:
    if "&" not in line:
        continue
    head = line.split("&")[0].strip()
    m = num.search(line)
    if not m:
        continue
    for key, disp in LABELS:
        if head == key:
            found[disp] = (float(m.group(1)), float(m.group(2)))

missing = [d for _, d in LABELS if d not in found]
if missing:
    sys.exit("BERHENTI. Baris tabel tidak terbaca: " + "; ".join(missing))

data = [(d, *found[d]) for _, d in LABELS]

# Gerbang mutu: paper mengklaim setiap CI ada di bawah nol. Buktikan dulu.
bad = [(d, b + 1.96 * se) for d, b, se in data if b + 1.96 * se >= 0]
if bad:
    sys.exit("BERHENTI. CI memuat nol, klaim paper tidak dapat didukung: " + str(bad))

plt.rcParams.update({"font.family": "serif", "font.size": 9,
                     "axes.edgecolor": "#333333", "axes.linewidth": 0.8})
fig, ax = plt.subplots(figsize=(8.2, 4.6))
for i, (lbl, b, se) in enumerate(data):
    y = -i
    ax.plot([b - 1.96 * se, b + 1.96 * se], [y, y], color=NAVY, lw=1.3,
            solid_capstyle="butt")
    for x in (b - 1.96 * se, b + 1.96 * se):
        ax.plot([x, x], [y - 0.14, y + 0.14], color=NAVY, lw=1.3)
    ax.plot(b, y, "o", color=NAVY, ms=5)

ax.axvline(0, color="#7F7F7F", lw=0.9)
ax.set_yticks([-i for i in range(len(data))])
ax.set_yticklabels([d[0] for d in data])
ax.set_ylim(-len(data) + 0.4, 0.6)
ax.set_xlabel("Estimated effect on P(any communal conflict)")
ax.set_title("Estimator Comparison: Eight Estimates, One Sign",
             fontsize=11, pad=18)
ax.text(0.5, 1.015, "nb2005 baseline; 95% confidence intervals",
        transform=ax.transAxes, ha="center", va="bottom",
        fontsize=8.5, color="#444444")
ax.grid(axis="x", color="#DDDDDD", lw=0.6, ls="--")
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(OUT)
print("ditulis:", OUT)
for lbl, b, se in data:
    print(f"  {lbl:44s} {b:8.4f} ({se:.4f})  CI [{b-1.96*se:.4f}, {b+1.96*se:.4f}]")
