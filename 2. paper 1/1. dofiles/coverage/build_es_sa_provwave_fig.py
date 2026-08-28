#!/usr/bin/env python3
"""Figur event study Sun-Abraham dengan province x wave.

Sumber: 3. temp/es_sa_provwave_nb2005.csv, ditulis oleh
1. dofiles/41_eventstudy_robust_provwave_nb2005.do.

Ini menjadi figur event study utama karena ia satu-satunya spesifikasi yang
sekaligus (i) menyerap counterfactual province x wave yang dipilih Bagian 4.1
atas dasar ekonomi, dan (ii) kebal terhadap heterogenitas efek pada desain
staggered. csdid tidak punya opsi absorb() sehingga tidak bisa memenuhi (i);
TWFE dinamis memenuhi (i) tetapi tidak (ii).
"""
import csv, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "3. temp" / "es_sa_provwave_nb2005.csv"
OUT = ROOT / "5. output" / "figures" / "fig_eventstudy_sa_provwave_nb2005.pdf"

rows = list(csv.DictReader(SRC.open()))
pts = []
for r in rows:
    t = r["term"]
    k = int(t[1:-1])
    rel = -k if t[0] == "F" else k
    pts.append((rel, float(r["coef"]), float(r["se"])))
pts.append((-1, 0.0, 0.0))          # periode referensi
pts.sort()

x = [p[0] for p in pts]
b = [p[1] for p in pts]
lo = [p[1] - 1.96 * p[2] for p in pts]
hi = [p[1] + 1.96 * p[2] for p in pts]

fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.axhline(0, color="black", lw=0.8, zorder=1)
ax.axvline(-0.5, color="0.55", lw=0.8, ls="--", zorder=1)
ax.vlines(x, lo, hi, color="0.35", lw=1.4, zorder=2)
ax.plot(x, b, "o", color="black", ms=5, zorder=3)
ax.set_xlabel("PODES waves relative to first damage-level exposure")
ax.set_ylabel("Effect on reported communal conflict")
ax.set_xticks(x)
ax.grid(axis="y", color="0.9", lw=0.6)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT)
print(f"ditulis: {OUT}")
print(f"  lead (rel<-1): {[(p[0], round(p[1],5)) for p in pts if p[0] < -1]}")
print(f"  lag  (rel>=0): {[(p[0], round(p[1],5)) for p in pts if p[0] >= 0]}")
