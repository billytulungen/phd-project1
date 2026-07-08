#!/usr/bin/env python3
"""
10_maps_timeline_nb2005.py
--------------------------
Design-transparency figures (referee item: maps + timeline are part of
identification for an earthquake paper):

  fig_map_sample_nb2005.pdf   KRB Medium/High analysis sample vs excluded villages
  fig_map_treated_nb2005.pdf  ever-treated villages by first-exposure cohort +
                              modal first-exposure earthquake epicenters
  fig_timeline_cohorts_nb2005.pdf  PODES waves, major events, cohort sizes

Village geometry: NATIVE 2005 boundaries (3. temp/peta_desa_2005.gpkg,
  key id_parent_2005) — the polygons on which MMI/KRB exposure is computed.
  One dot per estimation unit (id_parent_2003 panel unit), positioned at the
  representative point of its largest native-2005 child polygon, so all
  counts match the estimation sample exactly.
Cohorts: 3. temp/firstexp_windowed_nb2005.dta (g_wave 3..8).
Palette: Okabe-Ito subset, colorblind-validated (CVD dE 20.7 light surface).
Output: 5. output/figures/  (copies to 6. paper/figures by 11_export or manual)
"""
import logging
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

B = Path("/Users/billytulungen/PhD Project/2. paper 1")
FIG = B / "5. output/figures"

COHORT_COLORS = {3: "#0072B2", 4: "#E69F00", 5: "#009E73",
                 6: "#D55E00", 7: "#CC79A7", 8: "#56B4E9"}
COHORT_WAVE = {3: 2008, 4: 2011, 5: 2014, 6: 2018, 7: 2021, 8: 2024}
GREY_BG = "#e4e4e4"
BLUE_SAMPLE = "#4477AA"

plt.rcParams.update({"font.family": "serif", "font.size": 9,
                     "axes.linewidth": 0.5, "pdf.fonttype": 42})

# ── data ─────────────────────────────────────────────────────────────────────
log.info("loading native 2005 polygons...")
nat = gpd.read_file(B / "3. temp/peta_desa_2005.gpkg")[["id_parent_2005", "geometry"]]
nat["id_parent_2005"] = nat["id_parent_2005"].astype(str)
if nat.crs is None:
    nat = nat.set_crs(epsg=4326)
elif nat.crs.to_epsg() != 4326:
    nat = nat.to_crs(epsg=4326)
log.info(f"native 2005 villages: {len(nat):,}")

# native 2005 code -> id_parent_2003 estimation unit (chain crosswalk, wave 2005)
xw = pd.read_csv(B / "3. temp/chain_crosswalk_nb2005.csv",
                 dtype={"wave_id": str, "id_parent_2003": str})
xw = (xw[xw.year_podes == 2005][["wave_id", "id_parent_2003"]]
      .rename(columns={"wave_id": "id_parent_2005"}))
nat = nat.merge(xw, on="id_parent_2005", how="left")
n_unmatched = nat.id_parent_2003.isna().sum()
log.info(f"native villages without 2003-parent link: {n_unmatched:,} "
         f"({n_unmatched/len(nat):.1%})")
nat.loc[nat.id_parent_2003.isna(), "id_parent_2003"] = \
    nat.loc[nat.id_parent_2003.isna(), "id_parent_2005"]

# one dot per estimation unit: representative point of largest native child
nat_m = nat.to_crs(epsg=3857)
nat["area"] = nat_m.geometry.area
nat = nat.sort_values("area", ascending=False)
vil = nat.drop_duplicates("id_parent_2003", keep="first").copy()
pts = vil.geometry.representative_point()
vil["x"], vil["y"] = pts.x, pts.y
log.info(f"estimation units with 2005 geometry: {len(vil):,}")

panel = pd.read_stata(B / "4. cleandata/podes_mmi_native_b2005.dta",
                      columns=["id_parent_2003", "in_sample", "year_podes"])
samp = (panel[panel.year_podes == 2018].assign(
            id_parent_2003=lambda d: d.id_parent_2003.astype(str))
        .groupby("id_parent_2003", as_index=False)["in_sample"].max())
vil = vil.merge(samp, on="id_parent_2003", how="inner")  # plot panel villages only
log.info(f"panel villages plotted: {len(vil):,}; "
         f"in_sample==1: {(vil.in_sample==1).sum():,}; "
         f"in_sample!=1: {(vil.in_sample!=1).sum():,}")
kal = vil[(vil.in_sample == 1) & vil.id_parent_2005.str[:2].isin(["61","62","63","64","65"])]
log.info(f"in-sample villages with Kalimantan province code: {len(kal):,}")

fe = pd.read_stata(B / "3. temp/firstexp_windowed_nb2005.dta")
fe["id_parent_2003"] = fe.id_parent_2003.astype(str)
vil = vil.merge(fe[["id_parent_2003", "g_wave"]], on="id_parent_2003", how="left")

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
    epis.append(dict(g=g, event_id=top.name, name=name, n=int(top.n),
                     mag=top.mag, lat=top.lat, lon=top.lon, year=top.date.year))
    log.info(f"cohort G{g}: modal event {top.name} ({name}) villages={top.n}")
epis = pd.DataFrame(epis)

XLIM, YLIM = (94.5, 141.5), (-11.5, 6.5)

# ── Map 1: analysis sample ───────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7.4, 3.9))
o = vil[vil.in_sample != 1]
s = vil[vil.in_sample == 1]
ax.scatter(o.x, o.y, s=0.35, c=GREY_BG, linewidths=0, rasterized=True,
           label=f"Village outside the hazard-zone sample ({len(o):,} villages)")
ax.scatter(s.x, s.y, s=0.45, c=BLUE_SAMPLE, linewidths=0, rasterized=True,
           label=f"Village in the analysis sample: medium/high "
                 f"seismic-hazard zone ({len(s):,} villages)")
ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
ax.set_aspect("equal"); ax.axis("off")
leg = ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=1,
                frameon=False, markerscale=11, fontsize=8,
                handletextpad=0.4, labelspacing=0.5, borderaxespad=0.0)
fig.savefig(FIG / "fig_map_sample_nb2005.pdf", dpi=300, bbox_inches="tight")
plt.close(fig)
log.info("[save] fig_map_sample_nb2005.pdf")

# ── Map 2: treated villages by cohort + epicenters ───────────────────────────
fig, ax = plt.subplots(figsize=(7.4, 4.4))
ax.scatter(s.x, s.y, s=0.30, c=GREY_BG, linewidths=0, rasterized=True,
           label="Village in the analysis sample, never exposed")
tr = vil[(vil.in_sample == 1) & (vil.g_wave >= 3) & (vil.g_wave <= 8)]
for g in range(3, 9):
    gg = tr[tr.g_wave == g]
    ax.scatter(gg.x, gg.y, s=3.2, c=COHORT_COLORS[g], linewidths=0,
               label=f"First treated {COHORT_WAVE[g]} "
                     f"({len(gg):,} villages, cohort G{g})")
ax.scatter([], [], marker="*", s=30, facecolor="white",
           edgecolor="#222222", linewidths=0.8,
           label="Epicentre of the main earthquake behind each cohort")
LABEL_ABOVE = {"Cianjur 2022", "Pidie Jaya 2016", "Aceh Singkil 2011",
               "Padang 2009"}
for _, e in epis.iterrows():
    ax.scatter([e.lon], [e.lat], marker="*", s=130, facecolor="white",
               edgecolor="#222222", linewidths=0.9, zorder=5)
    above = e["name"] in LABEL_ABOVE
    ax.annotate(e["name"], (e.lon, e.lat), textcoords="offset points",
                xytext=(0, 8 if above else -12), ha="center",
                fontsize=7.2, color="#222222")
ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
ax.set_aspect("equal"); ax.axis("off")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2,
          frameon=False, markerscale=2.4, fontsize=7.0,
          handletextpad=0.4, labelspacing=0.45, columnspacing=1.4,
          borderaxespad=0.0)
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
counts = {3: 530, 4: 724, 5: 161, 6: 634, 7: 676, 8: 203}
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
