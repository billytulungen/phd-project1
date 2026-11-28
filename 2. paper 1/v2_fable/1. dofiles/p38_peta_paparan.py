"""
p38_peta_paparan.py  (v2_fable; figure of the report index, D77; exposure only, no outcome is used)
-------------------
Maps of the promotor exposure index used in the report (monthly accumulation, half-life 6 years, 15-year window,
Richter / hypocentral distance^2, epicentres within 100 km), for the 17,505 balanced high-hazard units at each wave
2011-2024, in SD units of the B11 panel. Grey background: all 46,882 KRB 3-4 units (location only). Open circles:
earthquakes M >= 6 since the previous enumeration start (new component of that wave). Last panel: distribution of the
index over unit-waves (log scale; zeros counted separately) and its mean by wave.
Input : 4. cleandata/{p29_promotor_tahunan_B11_bulan_hipo_r100_2000.dta (uid, t, g_sd), p17_kernel_tiga_v4.npz}
Output: 5. output/figures/p38_peta_paparan.{pdf,png}; quality_reports/laporan_promotor_2026-11-17/fig_peta.pdf
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p38_peta_paparan")
F = pd.read_stata(K.CLEAN / "p29_promotor_tahunan_B11_bulan_hipo_r100_2000.dta", columns=["uid", "t", "g_sd"])
Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, EN, WAVES = Z["uid"], Z["enum_days"], list(Z["waves"])
pos = pd.Index(UID)
lon_all, lat_all = Z["ulon"], Z["ulat"]
W11 = [w for w in WAVES if w >= 2011]
F["wave"] = F.t.map(dict(enumerate(W11, start=1)))
r = pos.get_indexer(F.uid)
assert (r >= 0).all()
F["lon"], F["lat"] = lon_all[r], lat_all[r]
log.info(f"unit-waves {len(F):,}; units {F.uid.nunique():,}; zero share {(F.g_sd == 0).mean():.3f}")

tq, mag, qlat, qlon = Z["tq"], Z["mag"], Z["qlat"], Z["qlon"]
pos_vals = F.g_sd[F.g_sd > 0]
norm = LogNorm(vmin=float(pos_vals.quantile(0.02)), vmax=float(pos_vals.quantile(0.995)))
cmap = plt.get_cmap("YlGnBu")
INK, SOFT = "#2f3e4e", "#9aa7b4"
plt.rcParams.update({"font.size": 8})
fig, axs = plt.subplots(3, 2, figsize=(11.5, 7.6))
fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.12, hspace=0.18, wspace=0.08)
axs = axs.ravel()
for ax, w in zip(axs[:5], W11):
    ax.scatter(lon_all, lat_all, s=0.15, color="#e3e7eb", rasterized=True, zorder=1)
    q = F[F.wave == w].sort_values("g_sd")
    z = q[q.g_sd == 0]
    p_ = q[q.g_sd > 0]
    ax.scatter(z.lon, z.lat, s=0.4, color="#c9ced3", rasterized=True, zorder=2)
    sc = ax.scatter(p_.lon, p_.lat, s=0.5, c=p_.g_sd, cmap=cmap, norm=norm, rasterized=True, zorder=3)
    c = WAVES.index(w)
    new = (tq > EN[c - 1]) & (tq <= EN[c]) & (mag >= 6.0)
    ax.scatter(qlon[new], qlat[new], s=3 * (mag[new] - 5.0) ** 3, facecolors="none", edgecolors="#c0553a",
               linewidths=0.6, zorder=4)
    ax.set_title(f"PODES {w}  (gempa M$\\geq$6 baru: {int(new.sum())})", fontsize=8.5, loc="left")
    ax.set_xlim(94.5, 141.5)
    ax.set_ylim(-11.5, 6.5)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
cax = fig.add_axes([0.06, 0.055, 0.42, 0.014])
cb = fig.colorbar(sc, cax=cax, orientation="horizontal")
cb.set_label("Indeks (satuan SD panel 2011–2024, skala log); abu-abu = nol: tidak ada gempa dalam 100 km", fontsize=7.5)

ax = axs[5]
bins = np.logspace(np.log10(pos_vals.min()), np.log10(pos_vals.max()), 50)
for w, col in zip(W11, plt.get_cmap("Blues")(np.linspace(0.35, 0.95, len(W11)))):
    v = F[(F.wave == w) & (F.g_sd > 0)].g_sd
    ax.hist(v, bins=bins, histtype="step", color=col, lw=1.1,
            label=f"{w}: rerata {F[F.wave == w].g_sd.mean():.2f}, nol {100 * (F[F.wave == w].g_sd == 0).mean():.1f}%".replace(".", ","))
ax.set_xscale("log")
ax.set_xlabel("Indeks (satuan SD, skala log)")
ax.set_ylabel("Jumlah satuan")
ax.set_title("Sebaran indeks per gelombang", fontsize=8.5, loc="left")
ax.legend(frameon=False, fontsize=7)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
fig.suptitle("Paparan gempa per desa (rumus promotor: Richter/$d^2$, jarak hiposentral, gempa dalam 100 km, "
             "akumulasi 15 tahun, waktu paruh 6 tahun, gempa sejak 2000)\n17.505 satuan KRB tinggi; lingkaran merah: gempa M$\\geq$6 "
             "sejak pencacahan sebelumnya", fontsize=9, color=INK)
axs[5].set_position([0.58, 0.12, 0.38, 0.22])
fig.savefig(K.FIG / "p38_peta_paparan.pdf", bbox_inches="tight", dpi=200)
fig.savefig(K.FIG / "p38_peta_paparan.png", bbox_inches="tight", dpi=150)
fig.savefig(K.V2 / "quality_reports/laporan_promotor_2026-11-17/fig_peta.pdf", bbox_inches="tight", dpi=200)
for w in W11:
    q = F[F.wave == w]
    log.info(f"{w}: mean {q.g_sd.mean():.3f}, median {q.g_sd.median():.3f}, p99 {q.g_sd.quantile(.99):.3f}, "
             f"zero {100 * (q.g_sd == 0).mean():.1f}%")
log.info("# done")
