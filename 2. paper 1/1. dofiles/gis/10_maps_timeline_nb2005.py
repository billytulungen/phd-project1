#!/usr/bin/env python3
"""
10_maps_timeline_nb2005.py
--------------------------
Design-transparency figures (referee item: maps + timeline are part of
identification for an earthquake paper):

  fig_map_sample_nb2005.pdf   analysis sample (medium/high seismic hazard)
                              vs the rest of Indonesia
  fig_map_treated_nb2005.pdf  ever-treated villages by first-exposure cohort +
                              modal first-exposure earthquake epicenters
  fig_timeline_cohorts_nb2005.pdf  PODES waves, major events, cohort sizes

Design choices:
  - The full Indonesian archipelago is drawn as a filled light-grey landmass
    (every 2003-parent village polygon), so the country is clearly visible.
  - The analysis sample and treatment cohorts are drawn on top in strong,
    colorblind-safe, print-professional colours (Okabe-Ito).
Village geometry: constant 2003-parent polygons (3. temp/peta_desa_2003.gpkg,
  key id_parent_2003) = the estimation unit.
Cohorts: 3. temp/firstexp_windowed_nb2005.dta (g_wave 3..8).
Output: 5. output/figures/  (copies to 6. paper/figures by 11_export or manual)
"""
import os
import logging
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

B = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
FIG = B / "5. output/figures"

# Okabe-Ito colourblind-safe palette for cohorts
COHORT_COLORS = {3: "#0072B2", 4: "#E69F00", 5: "#009E73",
                 6: "#D55E00", 7: "#CC79A7", 8: "#56B4E9"}
COHORT_WAVE = {3: 2008, 4: 2011, 5: 2014, 6: 2018, 7: 2021, 8: 2024}

LAND_GREY   = "#d9d9d9"   # full-Indonesia landmass (clearly visible)
SAMPLE_BLUE = "#1f5fa8"   # analysis sample (strong professional blue)
HAZARD_GREY = "#b0b0b0"   # in-sample backdrop on the treated map
EDGE        = "none"

plt.rcParams.update({"font.family": "serif", "font.size": 9,
                     "axes.linewidth": 0.5, "pdf.fonttype": 42})

XLIM, YLIM = (94.5, 141.5), (-11.5, 6.5)

# ── data ─────────────────────────────────────────────────────────────────────
log.info("loading 2003-parent polygons...")
vil = gpd.read_file(B / "3. temp/peta_desa_2005.gpkg")
vil = vil[["id_parent_2005", "geometry"]].rename(columns={"id_parent_2005": "id_parent_2003"})
vil["id_parent_2003"] = vil["id_parent_2003"].astype(str)
if vil.crs is None:
    vil = vil.set_crs(epsg=4326)
elif vil.crs.to_epsg() != 4326:
    vil = vil.to_crs(epsg=4326)
# light topology-preserving simplification for fast rendering at national
# scale (visual only; keeps every polygon so village counts are unchanged)
vil["geometry"] = vil.geometry.simplify(0.002)
log.info(f"villages: {len(vil):,}")

panel = pd.read_stata(B / "4. cleandata/podes_mmi_native_b2005.dta",
                      columns=["id_parent_2003", "in_sample", "year_podes"])
samp = (panel[panel.year_podes == 2018].assign(
            id_parent_2003=lambda d: d.id_parent_2003.astype(str))
        .groupby("id_parent_2003", as_index=False)["in_sample"].max())
vil = vil.merge(samp, on="id_parent_2003", how="left")
log.info(f"in_sample==1 villages: {(vil.in_sample==1).sum():,}")

fe = pd.read_stata(B / "3. temp/firstexp_windowed_nb2005.dta")
fe["id_parent_2003"] = fe.id_parent_2003.astype(str)
vil = vil.merge(fe[["id_parent_2003", "g_wave"]], on="id_parent_2003", how="left")

# representative points (for the treated cohort dots)
pts = vil.geometry.representative_point()
vil["x"], vil["y"] = pts.x, pts.y

# modal first-exposure event per cohort (epicenters)
ev = pd.read_csv(B / "4. cleandata/mmi_event_raw.csv",
                 usecols=["id_parent_2003", "mmi_mean_event", "event_date",
                          "event_id", "mag", "lat_eq", "lon_eq"],
                 dtype={"id_parent_2003": str})
ev["event_date"] = pd.to_datetime(ev.event_date)
sub = ev[ev.mmi_mean_event >= 6].sort_values("event_date")
first = sub.groupby("id_parent_2003").first().reset_index()
first = first.merge(fe[["id_parent_2003", "g_wave"]], on="id_parent_2003")
EP_NAME = {"us10007ghm": "Pidie Jaya 2016", "us1000g3ub": "Lombok 2018",
           "us1000h3p4": "Palu 2018"}
YEAR_NAME = {2006: "Yogyakarta 2006", 2009: "Padang 2009",
             2011: "Aceh Singkil 2011", 2022: "Cianjur 2022"}
epis = []
for g in range(3, 9):
    gg = first[first.g_wave == g]
    if not len(gg):
        continue
    top = gg.groupby("event_id").agg(n=("id_parent_2003", "count"),
                                     mag=("mag", "first"), lat=("lat_eq", "first"),
                                     lon=("lon_eq", "first"),
                                     date=("event_date", "first")).sort_values("n").iloc[-1]
    name = EP_NAME.get(top.name,
                       YEAR_NAME.get(top.date.year, f"{top.date.year} M{top.mag:.1f}"))
    epis.append(dict(g=g, name=name, n=int(top.n), mag=top.mag,
                     lat=top.lat, lon=top.lon, year=top.date.year))
    log.info(f"cohort G{g}: modal event {name} villages={top.n}")
epis = pd.DataFrame(epis)


def style_axis(ax):
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
    ax.set_aspect("equal"); ax.axis("off")


# ── Map 1: analysis sample vs rest of Indonesia ──────────────────────────────
fig, ax = plt.subplots(figsize=(7.4, 3.9))
outside = vil[vil.in_sample != 1]
insamp  = vil[vil.in_sample == 1]
outside.plot(ax=ax, color=LAND_GREY, edgecolor=EDGE, linewidth=0, rasterized=True)
insamp.plot(ax=ax, color=SAMPLE_BLUE, edgecolor=EDGE, linewidth=0, rasterized=True)
style_axis(ax)
handles = [
    Patch(facecolor=LAND_GREY, edgecolor="none",
          label=f"Village outside the hazard-zone sample ({len(outside):,} villages)"),
    Patch(facecolor=SAMPLE_BLUE, edgecolor="none",
          label=f"Village in the analysis sample: medium/high seismic-hazard zone "
                f"({len(insamp):,} villages)"),
]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.01),
          ncol=1, frameon=False, fontsize=8, handlelength=1.1,
          handletextpad=0.5, labelspacing=0.5, borderaxespad=0.0)
fig.savefig(FIG / "fig_map_sample_nb2005.pdf", dpi=300, bbox_inches="tight")
plt.close(fig)
log.info("[save] fig_map_sample_nb2005.pdf")

# ── Map 2: treated villages by cohort + epicenters ───────────────────────────
fig, ax = plt.subplots(figsize=(7.4, 4.4))
vil.plot(ax=ax, color=LAND_GREY, edgecolor=EDGE, linewidth=0, rasterized=True)
insamp.plot(ax=ax, color=HAZARD_GREY, edgecolor=EDGE, linewidth=0, rasterized=True)
tr = vil[(vil.in_sample == 1) & (vil.g_wave >= 3) & (vil.g_wave <= 8)]
cohort_handles = [
    Patch(facecolor=LAND_GREY, edgecolor="none", label="Rest of Indonesia"),
    Patch(facecolor=HAZARD_GREY, edgecolor="none",
          label="Analysis sample, never exposed"),
]
for g in range(3, 9):
    gg = tr[tr.g_wave == g]
    ax.scatter(gg.x, gg.y, s=3.4, c=COHORT_COLORS[g], linewidths=0, rasterized=True)
    cohort_handles.append(Line2D([], [], marker="o", linestyle="none",
                                 markersize=4.5, markerfacecolor=COHORT_COLORS[g],
                                 markeredgecolor="none",
                                 label=f"First treated {COHORT_WAVE[g]} "
                                       f"({len(gg):,} villages, cohort G{g})"))
for _, e in epis.iterrows():
    ax.scatter([e.lon], [e.lat], marker="*", s=150, facecolor="white",
               edgecolor="#111111", linewidths=1.0, zorder=6)
    above = e["name"] in {"Cianjur 2022", "Pidie Jaya 2016", "Aceh Singkil 2011",
                          "Padang 2009"}
    ax.annotate(e["name"], (e.lon, e.lat), textcoords="offset points",
                xytext=(0, 8 if above else -12), ha="center",
                fontsize=7.2, color="#111111", zorder=7)
cohort_handles.append(Line2D([], [], marker="*", linestyle="none", markersize=9,
                             markerfacecolor="white", markeredgecolor="#111111",
                             label="Epicentre of the main earthquake behind each cohort"))
style_axis(ax)
ax.legend(handles=cohort_handles, loc="upper center", bbox_to_anchor=(0.5, -0.01),
          ncol=2, frameon=False, fontsize=7.0, handlelength=1.1,
          handletextpad=0.5, labelspacing=0.45, columnspacing=1.4, borderaxespad=0.0)
fig.savefig(FIG / "fig_map_treated_nb2005.pdf", dpi=300, bbox_inches="tight")
plt.close(fig)
log.info("[save] fig_map_treated_nb2005.pdf")

# ── Timeline ─────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7.2, 2.6))
waves = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
for w in waves:
    ax.axvline(w + 5/12, color="#bbbbbb", lw=0.6, zorder=1)
    ax.text(w + 5/12, 1.02, f"PODES\n{w}", ha="center", va="bottom",
            fontsize=6.3, color="#555555", transform=ax.get_xaxis_transform())
counts = {g: int((tr.g_wave == g).sum()) for g in range(3, 9)}  # from the same treated layer as the map, so counts match Fig. of the treated map
maxn = max(counts.values())
for g in range(3, 9):
    e = epis[epis.g == g]
    h = counts[g] / maxn * 0.62
    x = COHORT_WAVE[g] + 5/12
    ax.bar(x, h, width=0.65, bottom=0, color=COHORT_COLORS[g], zorder=3)
    ax.text(x, h + 0.03, f"{counts[g]:,} villages\n(cohort G{g})",
            ha="center", va="bottom", fontsize=6.2, color="#333333")
    if len(e):
        ee = e.iloc[0]
        ylab = -0.22 if g % 2 == 1 else -0.40
        ax.annotate("", xy=(x - 0.08, 0.0), xytext=(ee.year + 0.5, ylab),
                    arrowprops=dict(arrowstyle="->", color=COHORT_COLORS[g],
                                    lw=0.9, shrinkA=0, shrinkB=0), zorder=2)
        ax.text(ee.year + 0.5, ylab - 0.08, f"{ee['name']} (M{ee.mag:.1f})",
                ha="center", va="top", fontsize=6.0, color="#333333")
ax.set_xlim(2004.2, 2025.4)
ax.set_ylim(-0.78, 0.95)
ax.set_yticks([])
ax.set_xticks(range(2005, 2025, 2))
ax.tick_params(axis="x", labelsize=6.5, length=2, width=0.5)
for sp in ["left", "right", "top"]:
    ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_position(("data", -0.78))
fig.tight_layout(pad=0.3)
fig.savefig(FIG / "fig_timeline_cohorts_nb2005.pdf", dpi=300, bbox_inches="tight")
plt.close(fig)
log.info("[save] fig_timeline_cohorts_nb2005.pdf")
log.info("[DONE]")
