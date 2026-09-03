# Figur komposisi gangguan, dua panel.
# Panel A: lima outcome pada common sample (sumber: tab_composition_common_nb2005).
# Panel B: 19 divergensi per gempa (sumber: 3. temp/comp_event.dta).
# Nama gempa sengaja TIDAK dilabelkan: urutan baris comp_event vs
# stacked_event_specific tidak dapat diverifikasi 1:1 (sampel common lebih ketat),
# dan salah label akan menjadi kesalahan faktual. Nama ada di Figure 2 dan
# tabel audit gempa di appendix.
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

NAVY, MAROON, GREY = "#1F3864", "#8B1A1A", "#7F7F7F"
plt.rcParams.update({"font.family":"serif","font.size":9.5,
    "axes.edgecolor":"#333333","axes.linewidth":0.8})

# --- Panel A: common sample, village+wave FE, no controls ---
outc = [("Theft",0.0576,0.0086),("Assault",-0.0035,0.0047),
        ("Civilian communal",-0.0054,0.0027),("Robbery",-0.0137,0.0036),
        ("Communal",-0.0152,0.0036)]

# --- Panel B ---
d = pd.read_stata("3. temp/comp_event.dta").sort_values("d_e").reset_index(drop=True)
tvw = (d.d_e*d.n_treat).sum()/d.n_treat.sum()
eqm = d.d_e.mean()
CI_LO, CI_HI = 0.020, 0.155          # bootstrap gempa, 9.999 draw, seed 42

fig, (axA, axB) = plt.subplots(1, 2, figsize=(8.4, 3.5),
                               gridspec_kw={"width_ratios":[1, 1.15], "wspace":0.30})

# Panel A
y = np.arange(len(outc))[::-1]
for i,(nm,b,se) in enumerate(outc):
    c = MAROON if nm == "Theft" else NAVY
    axA.plot([b-1.96*se, b+1.96*se], [y[i], y[i]], color=c, lw=1.8, solid_capstyle="round")
    axA.plot(b, y[i], "o", color=c, ms=6, zorder=3)
axA.axvline(0, color=GREY, lw=1)
axA.set_yticks(y); axA.set_yticklabels([o[0] for o in outc])
axA.set_xlabel("Treatment effect on reported incidence")
axA.set_title("A. Five outcomes, same villages and waves", fontsize=9.5, loc="left")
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
axB.set_xlabel("Theft minus civilian communal, per earthquake")
axB.set_title("B. The same divergence, one estimate per earthquake", fontsize=9.5, loc="left")
axB.spines[["top","right","left"]].set_visible(False)
axB.legend(handles=[
    Line2D([],[],color=MAROON,lw=1.6,label=f"Treated-village-weighted  {tvw:+.3f}"),
    Line2D([],[],color=NAVY,lw=1.4,ls=(0,(4,2)),label=f"Equal-event mean  {eqm:+.3f}"),
    Line2D([],[],color=MAROON,lw=6,alpha=0.18,label="95% earthquake bootstrap CI"),
], loc="lower right", frameon=True, framealpha=0.92, edgecolor="none",
    fontsize=7.2, handlelength=2.2)

fig.tight_layout(w_pad=1.6)
out = "/Users/billytulungen/PhD Project/0. administrasi/UNU-WIDER Fellowship/fig_composition_proposal.pdf"
fig.savefig(out, bbox_inches="tight")
print(f"tersimpan: {out}")
print(f"  TVW={tvw:.4f}  equal-event={eqm:.4f}  positif={(d.d_e>0).sum()}/{len(d)}")
