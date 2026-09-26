#!/usr/bin/env python3
"""
115_map_cohorts_wd.py
---------------------
Peta wilayah studi untuk naskah World Development: desa sampel (zona rawan gempa
sedang/tinggi) menurut status paparan, desa terpapar per kohort, dan episentrum
gempa utama tiap kohort (untuk kohort 2021: Lombok, Palu dan Ambon).

Input:  3. temp/peta_desa_2005.gpkg (symlink ke drive BILLY; poligon induk 2005)
        4. cleandata/podes_mmi_p2005_b2005.dta (in_sample, id_parent_2005)
        3. temp/firstexp_windowed_p2005.dta (g_wave; kohort yang dipakai naskah WD)
        4. cleandata/mmi_event_raw.csv (episentrum; kunci id_parent_2003 berisi
          nilai native-2005, lihat CLAUDE.md Paper 1)
Output: 5. output/figures/fig_wd_map_cohorts.pdf

Notes:
  - Menggantikan fig_map_treated_nb2005.pdf (versi 11 Sep, sampel lama:
    37.845 desa, 2.928 terpapar). Jumlah di legenda dihitung dari data yang sama
    dengan naskah WD dan diperiksa dengan assert.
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
logging.getLogger("fontTools").setLevel(logging.WARNING)   # redam log subset font

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
FIG = PROJECT_ROOT / "5. output" / "figures"
GPKG = PROJECT_ROOT / "3. temp" / "peta_desa_2005.gpkg"
assert GPKG.exists(), "peta_desa_2005.gpkg tidak ada: pasang drive BILLY (symlink ke /Volumes/BILLY)"

COHORT_COLORS = {3: "#0072B2", 4: "#E69F00", 5: "#009E73",
                 6: "#D55E00", 7: "#CC79A7", 8: "#56B4E9"}
COHORT_WAVE = {3: 2008, 4: 2011, 5: 2014, 6: 2018, 7: 2021, 8: 2024}
LAND_GREY, NEVER_GREY, EARLY_GREY = "#e6e6e6", "#b5b5b5", "#8c8c8c"
XLIM, YLIM = (94.5, 141.5), (-11.5, 6.5)
EXPECTED = {"sample": 43351, "never": 30259, "early": 10097, "exposed": 2995}

plt.rcParams.update({"font.family": "serif", "font.size": 9,
                     "axes.linewidth": 0.5, "pdf.fonttype": 42})

# ── data ─────────────────────────────────────────────────────────────────────
vil = gpd.read_file(GPKG)[["id_parent_2005", "geometry"]]
vil["id_parent_2005"] = vil["id_parent_2005"].astype(str).str.zfill(10)
if vil.crs is None:
    vil = vil.set_crs(epsg=4326)
elif vil.crs.to_epsg() != 4326:
    vil = vil.to_crs(epsg=4326)
vil["geometry"] = vil.geometry.simplify(0.002)
log.info(f"poligon desa: {len(vil):,}")

panel = pd.read_stata(PROJECT_ROOT / "4. cleandata" / "podes_mmi_p2005_b2005.dta",
                      columns=["id_parent_2005", "in_sample"])
samp = panel[panel.in_sample == 1].drop_duplicates("id_parent_2005")[["id_parent_2005"]]
samp["id_parent_2005"] = samp["id_parent_2005"].astype(str).str.zfill(10)
fe = pd.read_stata(PROJECT_ROOT / "3. temp" / "firstexp_windowed_p2005.dta")
fe["id_parent_2005"] = fe["id_parent_2005"].astype(str).str.zfill(10)
samp = samp.merge(fe[["id_parent_2005", "g_wave"]], on="id_parent_2005", how="left")
samp["g_wave"] = samp["g_wave"].fillna(0).astype(int)
n = {"sample": len(samp), "never": int((samp.g_wave == 0).sum()),
     "early": int((samp.g_wave == 2).sum()), "exposed": int(samp.g_wave.between(3, 8).sum())}
log.info(f"hitungan sampel: {n}")
assert n == EXPECTED, f"hitungan tidak cocok dengan naskah WD: {n}"

vil = vil.merge(samp, on="id_parent_2005", how="left")
n_nogeom = n["sample"] - int(vil.g_wave.notna().sum())
log.info(f"desa sampel tanpa poligon: {n_nogeom:,} ({n_nogeom / n['sample']:.1%})")
assert n_nogeom / n["sample"] < 0.05, "terlalu banyak desa sampel tanpa poligon"
pts = vil.geometry.representative_point()
vil["x"], vil["y"] = pts.x, pts.y

# episentrum: gempa MMI>=VI pertama tiap desa, gempa terbanyak per kohort
ev = pd.read_csv(PROJECT_ROOT / "4. cleandata" / "mmi_event_raw.csv",
                 usecols=["id_parent_2003", "mmi_mean_event", "event_date",
                          "event_id", "mag", "lat_eq", "lon_eq"],
                 dtype={"id_parent_2003": str})
ev["id_parent_2005"] = ev["id_parent_2003"].str.zfill(10)
ev["event_date"] = pd.to_datetime(ev.event_date)
first = (ev[ev.mmi_mean_event >= 6].sort_values("event_date")
         .groupby("id_parent_2005").first().reset_index()
         .merge(samp, on="id_parent_2005"))
EP_NAME = {"us10007ghm": "Pidie Jaya 2016", "us1000g3ub": "Lombok 2018",
           "us1000h3p4": "Palu 2018"}
YEAR_NAME = {2006: "Yogyakarta 2006", 2009: "Padang 2009", 2011: "Aceh Singkil 2011",
             2019: "Ambon 2019", 2022: "Cianjur 2022"}
epis = []
for g in range(3, 9):
    top = (first[first.g_wave == g].groupby("event_id")
           .agg(n=("id_parent_2005", "count"), mag=("mag", "first"), lat=("lat_eq", "first"),
                lon=("lon_eq", "first"), date=("event_date", "first"))
           .sort_values("n", ascending=False))
    k = 3 if g == 7 else 1   # kohort 2021 digerakkan tiga gempa
    for eid, r in top.head(k).iterrows():
        name = EP_NAME.get(eid, YEAR_NAME.get(r.date.year, f"{r.date.year} M{r.mag:.1f}"))
        if g == 5:
            name = f"Central Sulawesi {r.date.year}"   # episentrum di Sulawesi Tengah (lat/lon dari katalog)
        epis.append(dict(g=g, name=name, n=int(r.n), lat=r.lat, lon=r.lon))
        log.info(f"kohort {COHORT_WAVE[g]}: {name}, {int(r.n)} desa")
epis = pd.DataFrame(epis)

# ── peta ─────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7.4, 4.5))
vil.plot(ax=ax, color=LAND_GREY, edgecolor="none", linewidth=0, rasterized=True)
vil[vil.g_wave == 0].plot(ax=ax, color=NEVER_GREY, edgecolor="none", linewidth=0, rasterized=True)
vil[vil.g_wave == 2].plot(ax=ax, color=EARLY_GREY, edgecolor="none", linewidth=0, rasterized=True)
handles = [
    Patch(facecolor=LAND_GREY, label="Outside the medium and high hazard zones"),
    Patch(facecolor=NEVER_GREY, label=f"Never exposed ({n['never']:,} villages)"),
    Patch(facecolor=EARLY_GREY, label=f"First exposed before 2005, excluded ({n['early']:,})"),
]
for g in range(3, 9):
    gg = vil[vil.g_wave == g]
    ax.scatter(gg.x, gg.y, s=3.4, c=COHORT_COLORS[g], linewidths=0, rasterized=True, zorder=4)
    handles.append(Line2D([], [], marker="o", linestyle="none", markersize=4.5,
                          markerfacecolor=COHORT_COLORS[g], markeredgecolor="none",
                          label=f"First exposed, {COHORT_WAVE[g]} wave "
                                f"({int((samp.g_wave == g).sum()):,} villages)"))
OFFSET = {"Palu 2018": (-30, 6), "Central Sulawesi 2012": (-52, -16), "Ambon 2019": (0, 9), "Lombok 2018": (0, -13),
          "Cianjur 2022": (0, 8), "Pidie Jaya 2016": (0, 8),
          "Aceh Singkil 2011": (0, 8), "Padang 2009": (0, 8)}
for _, e in epis.iterrows():
    ax.scatter([e.lon], [e.lat], marker="*", s=150, facecolor="white",
               edgecolor="#111111", linewidths=1.0, zorder=6)
    ax.annotate(e["name"], (e.lon, e.lat), textcoords="offset points",
                xytext=OFFSET.get(e["name"], (0, -12)), ha="center",
                fontsize=7.2, color="#111111", zorder=7)
handles.append(Line2D([], [], marker="*", linestyle="none", markersize=9,
                      markerfacecolor="white", markeredgecolor="#111111",
                      label="Epicentre of the main earthquake(s) behind each cohort"))
ax.set_xlim(*XLIM); ax.set_ylim(*YLIM); ax.set_aspect("equal"); ax.axis("off")
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2,
          frameon=False, fontsize=7.0, handlelength=1.1, handletextpad=0.5,
          labelspacing=0.45, columnspacing=1.4, borderaxespad=0.0)
out = FIG / "fig_wd_map_cohorts.pdf"
fig.savefig(out, dpi=300, bbox_inches="tight")
fig.savefig(out.with_suffix(".png"), dpi=150, bbox_inches="tight")
plt.close(fig)
assert out.exists()
log.info(f"[save] {out}")
