# Figur komposisi gangguan, dua panel.
# Panel A: lima outcome pada common sample (sumber: tab_composition_common_nb2005).
# Panel B: 19 divergensi per gempa (sumber: 3. temp/comp_event.dta).
# Nama gempa sengaja TIDAK dilabelkan: urutan baris comp_event vs
# stacked_event_specific tidak dapat diverifikasi 1:1 (sampel common lebih ketat),
# dan salah label akan menjadi kesalahan faktual. Nama ada di Figure 2 dan
# tabel audit gempa di appendix.
# [2026-09-21] Panel A and the bootstrap CI were TYPED constants (theft 0.0576,
# CI [0.020, 0.155]) that no longer matched the tables they claimed as source
# (theft 0.0429; CI [0.010, 0.142] after the 7-wave crime module). Both are now
# parsed from the exporter tables, so the figure cannot drift from Table 2 again.
# Registered as master step B5.6b (after B5.5 writes tab_composition_common and
# B5.6 writes tab_composition_shocklevel + comp_event.dta).
import os, re, sys
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1")
os.chdir(ROOT)

NAVY, MAROON, GREY = "#1F3864", "#8B1A1A", "#7F7F7F"
plt.rcParams.update({"font.family":"serif","font.size":9,
    "axes.edgecolor":"#333333","axes.linewidth":0.8})

# --- Panel A: common sample, village+wave FE, no controls ---
# Source: 5. output/tables/tab_composition_common_nb2005.tex (B5.5). Column order
# is read from the header row, coefficients from the "Absorbing $D_{treat}$" row
# and SEs from the parenthesised row that follows it.
def _cells(line):
    return [c.strip() for c in line.rstrip("\\\n ").split("&")]
_num = re.compile(r"-?\d+\.\d+")
TAB_A = "5. output/tables/tab_composition_common_nb2005.tex"
lines = open(TAB_A, encoding="utf-8").read().splitlines()
hdr = next(l for l in lines if "Communal" in l and "Theft" in l)
names = [re.sub(r"\\multicolumn\{1\}\{c\}\{(.*?)\}", r"\1", c) for c in _cells(hdr)[1:]]
i_b = next(i for i, l in enumerate(lines) if l.startswith("Absorbing $D_{treat}$"))
betas = [float(_num.search(c).group()) for c in _cells(lines[i_b])[1:]]
ses   = [float(_num.search(c).group()) for c in _cells(lines[i_b + 1])[1:]]
if not (len(names) == len(betas) == len(ses) == 5):
    sys.exit(f"GAGAL membaca Panel A dari {TAB_A}: {names} {betas} {ses}")
# plotting order: Theft on top, then the rest as in the original figure
order = ["Theft", "Assault", "Warga", "Robbery", "Communal"]
_d = dict(zip(names, zip(betas, ses)))
outc = [(nm, _d[nm][0], _d[nm][1]) for nm in order]
print("Panel A (from table):", outc)

# --- Panel B ---
d = pd.read_stata("3. temp/comp_event.dta").sort_values("d_e").reset_index(drop=True)
tvw = (d.d_e*d.n_treat).sum()/d.n_treat.sum()
eqm = d.d_e.mean()
# Earthquake bootstrap CI (9,999 draws, seed 42), read from B5.6's table rather
# than typed: rows "95\% CI lower bound" / "95\% CI upper bound", Divergence column.
TAB_B = "5. output/tables/tab_composition_shocklevel_nb2005.tex"
_tb = open(TAB_B, encoding="utf-8").read().splitlines()
def _row(label):
    l = next(x for x in _tb if x.startswith(label))
    return float(_num.search(_cells(l)[-1]).group())
CI_LO, CI_HI = _row("95\\% CI lower bound"), _row("95\\% CI upper bound")
print(f"bootstrap CI (from table): [{CI_LO:.3f}, {CI_HI:.3f}]")

fig, (axA, axB) = plt.subplots(1, 2, figsize=(11, 4.4),
                               gridspec_kw={"width_ratios":[1, 1.15]})

# Panel A
y = np.arange(len(outc))[::-1]
for i,(nm,b,se) in enumerate(outc):
    c = MAROON if nm == "Theft" else NAVY
    axA.plot([b-1.96*se, b+1.96*se], [y[i], y[i]], color=c, lw=1.8, solid_capstyle="round")
    axA.plot(b, y[i], "o", color=c, ms=6, zorder=3)
axA.axvline(0, color=GREY, lw=1)
axA.set_yticks(y); axA.set_yticklabels([o[0] for o in outc])
axA.set_xlabel("Treatment effect on reported incidence")
axA.set_title("A. Five outcomes, identical villages and waves", fontsize=9.5, loc="left")
axA.set_xlim(-0.03, 0.08)
axA.set_xticks([-0.02,0,0.02,0.04,0.06,0.08])
axA.spines[["top","right"]].set_visible(False)

# Panel B
axB.axvspan(CI_LO, CI_HI, color=MAROON, alpha=0.09, lw=0)
sizes = 18 + 170*(d.n_treat/d.n_treat.max())
axB.scatter(d.d_e, np.arange(len(d)), s=sizes, facecolor=NAVY,
            edgecolor="white", linewidth=0.5, zorder=3)
axB.axvline(0, color=GREY, lw=1)
axB.axvline(tvw, color=MAROON, lw=1.6)
axB.axvline(eqm, color=NAVY, lw=1.4, ls=(0,(4,2)))
axB.set_yticks([]); axB.set_ylim(-1, len(d))
axB.set_xlabel(r"Per-earthquake divergence  $D_e = ATT^{theft}_e - ATT^{warga}_e$")
axB.set_title("B. The same divergence, one estimate per earthquake", fontsize=9.5, loc="left")
axB.spines[["top","right","left"]].set_visible(False)
axB.legend(handles=[
    Line2D([],[],color=MAROON,lw=1.6,label=f"Treated-village-weighted  {tvw:+.3f}"),
    Line2D([],[],color=NAVY,lw=1.4,ls=(0,(4,2)),label=f"Equal-event mean  {eqm:+.3f}"),
    Line2D([],[],color=MAROON,lw=6,alpha=0.18,label="95% earthquake bootstrap CI"),
], loc="lower right", frameon=True, framealpha=0.92, edgecolor="none",
    fontsize=7.6, handlelength=2.4)

fig.tight_layout()
out = "5. output/figures/fig_composition_nb2005.pdf"
fig.savefig(out, bbox_inches="tight")
print(f"tersimpan: {out}")
print(f"  TVW={tvw:.4f}  equal-event={eqm:.4f}  positif={(d.d_e>0).sum()}/{len(d)}")
