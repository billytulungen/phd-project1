"""
g6_02_peta_desa_mmi.py
----------------------
Peta deskriptif (tanpa luaran): intensitas guncangan ShakeMap (MMI) di-overlay ke peta satuan desa (garis keturunan
2005). Panel A: MMI maksimum per satuan atas 11 episode layak 2005-2024. Panel B-D: MMI per satuan untuk Padang 2009,
Lombok 2018 dan Palu 2018, dengan batas satuan desa. Tidak ada kode desa yang ditampilkan.

Input : 4. cleandata/units_peta.gpkg, satuan_episode.parquet, episode.parquet (lewat indonesia_desain)
Output: 5. output/figures/fig_peta_desa_mmi.pdf (dan .png pratinjau); log 2. log/g6_02_peta_desa_mmi.log
"""
import logging
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import BoundaryNorm, ListedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import indonesia_desain as idd  # noqa: E402

PR = Path("/Users/billytulungen/PhD Project/2. paper 1")
FG = PR / "5. output" / "figures"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g6_02_peta_desa_mmi.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g6_02")
BOUNDS = [0, 4, 6, 7, 8, 11]
COLORS = ["#eef1f4", "#c9d9e6", "#f2c46d", "#e07b39", "#a3302a"]
LABELS = ["below IV", "IV-V (felt)", "VI", "VII (damaging)", "VIII and above"]
CMAP, NORM = ListedColormap(COLORS), BoundaryNorm(BOUNDS, len(COLORS))
ZOOM = {84: ("Padang, 30 Sep 2009 (M 7.6)", (99.4, 101.6, -2.4, 0.6)),
        128: ("Lombok, 28 Jul 2018 (M 6.9)", (115.8, 117.0, -9.0, -8.1)),
        129: ("Palu, 28 Sep 2018 (M 7.5)", (119.3, 120.6, -1.8, 0.4))}


def main() -> None:
    G = gpd.read_file(PR / "4. cleandata" / "units_peta.gpkg")[["unit_id", "geometry"]]
    G["geometry"] = G.geometry.force_2d().simplify(0.003)
    S = idd.bangun()
    SE = pd.read_parquet(PR / "4. cleandata" / "satuan_episode.parquet")
    elig = set(S.eps.ep)
    mx = SE[SE.ep.isin(elig)].groupby("unit_id").mmi.max()
    G["mmi_max"] = G.unit_id.map(mx).fillna(0)
    log.info(f"units mapped {len(G):,}; with MMI >= 7 in an eligible episode {int((G.mmi_max >= 7).sum()):,}")
    fig = plt.figure(figsize=(7.2, 7.4))
    ax0 = fig.add_axes([0.02, 0.48, 0.96, 0.50])
    G.plot(ax=ax0, column="mmi_max", cmap=CMAP, norm=NORM, linewidth=0, rasterized=True)
    ax0.set_xlim(94.5, 141.5)
    ax0.set_ylim(-11.5, 6.5)
    ax0.set_axis_off()
    ax0.set_title("A. Maximum shaking per village unit, 11 earthquake episodes, 2005-2024", fontsize=9, loc="left")
    for ep, (_, (x0, x1, y0, y1)) in ZOOM.items():
        ax0.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color="#2b3a4a", lw=0.6)
    for k, (ep, (title, (x0, x1, y0, y1))) in enumerate(ZOOM.items()):
        ax = fig.add_axes([0.02 + k * 0.33, 0.06, 0.30, 0.38])
        m = SE[SE.ep == ep].set_index("unit_id").mmi
        sub = G.cx[x0:x1, y0:y1].copy()
        sub["mmi_ep"] = sub.unit_id.map(m).fillna(0)
        sub.plot(ax=ax, column="mmi_ep", cmap=CMAP, norm=NORM, edgecolor="#ffffff", linewidth=0.08, rasterized=True)
        e = S.eps.set_index("ep").loc[ep]
        ax.plot(e.lon, e.lat, marker="*", color="#2b3a4a", ms=8, zorder=5, linestyle="none")
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_axis_off()
        ax.set_title(f"{'BCD'[k]}. {title}", fontsize=7.5, loc="left")
    fig.legend(handles=[Patch(color=c, label=f"MMI {lab}") for c, lab in zip(COLORS, LABELS)], loc="lower center",
               ncol=5, fontsize=7, frameon=False)
    fig.savefig(FG / "fig_peta_desa_mmi.pdf", dpi=300, metadata={"CreationDate": None})
    fig.savefig(FG / "fig_peta_desa_mmi.png", dpi=110)
    plt.close(fig)
    log.info("saved fig_peta_desa_mmi.pdf")


if __name__ == "__main__":
    main()
