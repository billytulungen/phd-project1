#!/usr/bin/env python3
"""
138_fig_event_mmi_palu_nb2005.py
--------------------------------
Within-event intensity variation: do neighbouring villages receive different
shaking in the same earthquake? Illustrated with the 2018 Palu earthquake
(USGS us1000h3p4), post-2013 ShakeMap (station-constrained, not reconstructed).

  fig_event_mmi_palu_nb2005.pdf/.png
    (a) Central Sulawesi: village mean MMI + ShakeMap isoseismals + epicentre
    (b) Kota Palu on its own colour scale; every village's MMI printed (except
        urban kelurahan < 1.6 km2); the four adjacent pairs with the largest MMI
        gap (both villages in Kota Palu, disjoint) numbered and tabulated
    (c) |MMI difference| across adjacent village pairs with >= 1 village at MMI >= VI

Design choices:
  - Adjacency = shared border > 100 m, measured in UTM 50S (EPSG:32750); pairs
    touching only at a point are excluded.
  - Panel (c) and the pair search use villages inside the panel (a) extent only.
  - Isoseismals are drawn from the raw ShakeMap raster smoothed with a Gaussian
    (sigma = 1.5 cells) for legibility; village fills are the unsmoothed
    area-weighted village means used in estimation.
  - Kota Palu has a hole in the 2005 boundary map (no polygon); it is hatched.

Inputs:
  3. temp/mmi_event_native_b2005.csv   village x event MMI (native 2005; A.5a lineage)
  3. temp/peta_desa_2005.gpkg          village polygons (symlink to drive BILLY)
  4. cleandata/mmi_event_raw.csv       epicentre and magnitude
  ShakeMap raster mmi_mean.flt on drive BILLY (isoseismals only)
Output: 5. output/figures/fig_event_mmi_palu_nb2005.{pdf,png}
Log:    2. log/138_fig_event_mmi_palu_nb2005.log  (RESULT lines = every number in the figure)
Requires drive BILLY (same dependency as B6.3).
"""
import os
import logging
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
import shapely
from scipy.ndimage import gaussian_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mc
import matplotlib.patheffects as pe
from matplotlib.patches import Rectangle, Patch
from matplotlib.lines import Line2D

B = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
FIG = B / "5. output/figures"
LOG_FILE = B / "2. log/138_fig_event_mmi_palu_nb2005.log"
RAS = Path("/Volumes/BILLY/PhD-Archive/0. dataset/gis/gempa bumi/gempa bumi exposure/2010an/2018/us1000h3p4/mmi_mean.flt")

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
                              logging.StreamHandler()])
log = logging.getLogger(__name__)
logging.getLogger("fontTools").setLevel(logging.WARNING)      # PDF font-subsetting chatter

EV = "us1000h3p4"
A_BOX = (119.35, -1.75, 120.45, 0.05)        # regional extent (lon0, lat0, lon1, lat1)
B_BOX = (119.745, -0.965, 120.055, -0.62)    # Kota Palu
MIN_BORDER_M = 100                           # adjacency: shared border length
MIN_LABEL_KM2 = 1.6                          # print MMI only on villages at least this large
N_PAIRS = 4
KM_PER_DEG = 111.32
HALO = [pe.withStroke(linewidth=1.8, foreground="white")]

plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "font.size": 8, "axes.linewidth": 0.6,
                     "pdf.fonttype": 42})

# ── inputs ───────────────────────────────────────────────────────────────────
gpkg = B / "3. temp/peta_desa_2005.gpkg"
for f in (gpkg, RAS):
    if not f.exists():
        raise SystemExit(f"Missing input (is drive BILLY mounted?): {f}")

d = pd.read_csv(B / "3. temp/mmi_event_native_b2005.csv")
d = d[d.event_id == EV].copy()
d["id_parent_2005"] = d.id_parent_2005.astype(str)
log.info(f"event {EV}: {len(d):,} village-event rows")

ev = pd.read_csv(B / "4. cleandata/mmi_event_raw.csv", usecols=["event_id", "mag", "lat_eq", "lon_eq"])
ev = ev[ev.event_id == EV].drop_duplicates()
assert len(ev) == 1, f"epicentre not unique for {EV}: {len(ev)} rows"
EPI, MAG = (float(ev.lon_eq.iloc[0]), float(ev.lat_eq.iloc[0])), float(ev.mag.iloc[0])
log.info(f"epicentre lon={EPI[0]} lat={EPI[1]} mag={MAG}")

g = gpd.read_file(gpkg)
g["id_parent_2005"] = g.id_parent_2005.astype(str)
g = g.cx[A_BOX[0]:A_BOX[2], A_BOX[1]:A_BOX[3]].merge(
    d[["id_parent_2005", "mmi_mean_event"]], on="id_parent_2005", how="left")
hit = g[g.mmi_mean_event.notna()].reset_index(drop=True)
log.info(f"RESULT villages_in_extent={len(g)} with_mmi={len(hit)}")

# ── adjacency ────────────────────────────────────────────────────────────────
m = hit.to_crs(32750)
sj = gpd.sjoin(m[["geometry"]], m[["geometry"]], predicate="intersects")
sj = sj[sj.index < sj.index_right]
sj["border_m"] = [m.geometry[i].boundary.intersection(m.geometry[j].boundary).length
                  for i, j in zip(sj.index, sj.index_right)]
sj = sj[sj.border_m > MIN_BORDER_M]
pr = pd.DataFrame({"i": sj.index.values, "j": sj.index_right.values})
for s in "ij":
    pr[f"mmi_{s}"] = hit.mmi_mean_event.values[pr[s]]
    pr[f"kab_{s}"] = hit.nm_kab.values[pr[s]]
pr["gap"] = (pr.mmi_i - pr.mmi_j).abs()
fp = pr[(pr.mmi_i >= 6) | (pr.mmi_j >= 6)]
straddle = int(((fp.mmi_i >= 6) != (fp.mmi_j >= 6)).sum())
log.info(f"RESULT adjacent_pairs_all={len(pr)} footprint_pairs={len(fp)} "
         f"median={fp.gap.median():.4f} p90={fp.gap.quantile(.9):.4f} max={fp.gap.max():.4f} "
         f"straddle_VI={straddle} share={straddle / len(fp):.4f}")

cand = pr[(pr.kab_i == "PALU") & (pr.kab_j == "PALU")].sort_values("gap", ascending=False)
used, hl = set(), []
for r in cand.itertuples():
    if r.i in used or r.j in used:
        continue
    hl.append(r)
    used |= {r.i, r.j}
    if len(hl) == N_PAIRS:
        break
for k, r in enumerate(hl, 1):
    log.info(f"RESULT pair{k} {hit.nm_desa[r.i].title()}={r.mmi_i:.4f} "
             f"{hit.nm_desa[r.j].title()}={r.mmi_j:.4f} gap={r.gap:.4f}")
palu_mmi = hit[hit.nm_kab == "PALU"].mmi_mean_event
log.info(f"RESULT kota_palu n={len(palu_mmi)} min={palu_mmi.min():.4f} max={palu_mmi.max():.4f}")

palu = g[g.nm_kab == "PALU"].union_all()
holes = gpd.GeoSeries([shapely.Polygon(r) for gg in getattr(palu, "geoms", [palu]) for r in gg.interiors],
                      crs=g.crs)
log.info(f"boundary-map holes inside Kota Palu: {len(holes)} "
         f"({holes.to_crs(32750).area.sum() / 1e6:.2f} km2)")

with rasterio.open(RAS) as src:
    z = src.read(1, masked=True).filled(np.nan)
    t = src.transform
    xs = t.c + t.a * (np.arange(src.width) + .5)
    ys = t.f + t.e * (np.arange(src.height) + .5)
zs = gaussian_filter(np.nan_to_num(z, nan=0), 1.5)

# ── figure ───────────────────────────────────────────────────────────────────
cmap = plt.get_cmap("YlOrRd")
normA = mc.Normalize(4.0, 8.3)
normB = mc.Normalize(7.2, 8.25)
roman = {5: "V", 6: "VI", 7: "VII", 8: "VIII"}

fig = plt.figure(figsize=(7.2, 7.6))
gs = fig.add_gridspec(3, 2, height_ratios=[1, .045, .42], hspace=.42, wspace=.16)
axA, axB, axC = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[2, :])
caxA, caxB = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])


def base(ax, box, norm, lw, dec):
    ax.set_facecolor("#dfe9f2")                                     # sea
    g.plot(ax=ax, color="#ececec", edgecolor="white", linewidth=lw)
    hit.plot(ax=ax, column="mmi_mean_event", cmap=cmap, norm=norm, edgecolor="white", linewidth=lw)
    ax.set_xlim(box[0], box[2]); ax.set_ylim(box[1], box[3]); ax.set_aspect("equal")
    ax.tick_params(labelsize=6.3, length=2)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.{dec}f}°E")
    ax.yaxis.set_major_formatter(lambda v, _: f"{abs(v):.{dec}f}°{'S' if v < 0 else 'N'}")


def scalebar(ax, box, km, loc):
    x0 = box[0] + loc[0] * (box[2] - box[0]); y0 = box[1] + loc[1] * (box[3] - box[1])
    w = km / KM_PER_DEG
    ax.plot([x0, x0 + w], [y0, y0], color="k", lw=1.8, solid_capstyle="butt", zorder=7)
    ax.text(x0 + w / 2, y0 + .015 * (box[3] - box[1]), f"{km} km", ha="center", va="bottom",
            fontsize=6.3, path_effects=HALO, zorder=7)


def cbar(cax, norm, label):
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=norm), cax=cax, orientation="horizontal",
                      extend="both" if norm.vmin > 5 else "min")
    cb.set_label(label, fontsize=6.8); cb.ax.tick_params(labelsize=6.3, length=2)


# (a) regional
base(axA, A_BOX, normA, .08, 1)
axA.set_xticks([119.5, 120.0]); axA.set_yticks([0, -.5, -1, -1.5])
cs = axA.contour(xs, ys, zs, levels=[5, 6, 7, 8], colors="k", linewidths=[.45, 1.0, .45, .45],
                 linestyles=["--", "-", "--", "--"], zorder=4)
for tl in axA.clabel(cs, fmt=roman, fontsize=6.3, inline_spacing=3):
    tl.set_path_effects(HALO)
axA.plot(*EPI, marker="*", ms=12, mfc="white", mec="k", mew=.8, zorder=6)
axA.annotate(f"Epicentre\n$M_w$ {MAG}", EPI, xytext=(9, -2), textcoords="offset points",
             fontsize=6.5, va="center", path_effects=HALO, zorder=6)
axA.add_patch(Rectangle(B_BOX[:2], B_BOX[2] - B_BOX[0], B_BOX[3] - B_BOX[1],
                        fill=False, ec="k", lw=1, zorder=6))
axA.text(B_BOX[0] - .02, B_BOX[3], "(b)", fontsize=7, ha="right", va="top", path_effects=HALO, zorder=6)
scalebar(axA, A_BOX, 25, (.06, .035))
axA.legend(handles=[Line2D([], [], color="k", lw=1.0, label="MMI VI isoseismal (exposure threshold)"),
                    Line2D([], [], color="k", lw=.45, ls="--", label="MMI V, VII, VIII isoseismals")],
           loc="upper right", fontsize=5.8, framealpha=.92, edgecolor="none")
axA.set_title("(a) Central Sulawesi: village mean MMI", fontsize=8, loc="left")
cbar(caxA, normA, "Village mean MMI")

# (b) Kota Palu
base(axB, B_BOX, normB, .4, 2)
axB.set_xticks([119.8, 119.9, 120.0]); axB.set_yticks([-.9, -.8, -.7])
g[g.nm_kab == "PALU"].dissolve().boundary.plot(ax=axB, color="k", lw=.8, ls="--", zorder=4)
holes.plot(ax=axB, facecolor="white", edgecolor="#666666", hatch="//////", lw=.3, zorder=4)
rp = hit.representative_point()
for idx in hit.index:
    p = rp[idx]
    if not (B_BOX[0] < p.x < B_BOX[2] and B_BOX[1] < p.y < B_BOX[3]):
        continue
    if m.geometry[idx].area < MIN_LABEL_KM2 * 1e6 or idx in used:
        continue
    axB.text(p.x, p.y, f"{hit.mmi_mean_event[idx]:.2f}", fontsize=4.6, ha="center", va="center",
             color="#333333", zorder=5)
rows = []
for k, r in enumerate(hl, 1):
    hit.loc[[r.i, r.j]].plot(ax=axB, facecolor="none", edgecolor="k", lw=1.2, zorder=5)
    shared = hit.geometry[r.i].boundary.intersection(hit.geometry[r.j].boundary)
    c = shared.interpolate(.5, normalized=True) if shared.length > 0 else shared.centroid
    axB.text(c.x, c.y, str(k), fontsize=6.5, weight="bold", ha="center", va="center", zorder=7,
             bbox=dict(boxstyle="circle,pad=0.18", fc="white", ec="k", lw=.6))
    a, b = (r.i, r.j) if r.mmi_i >= r.mmi_j else (r.j, r.i)
    # Delta from the printed (2-dp) values, so the row's own arithmetic checks out;
    # the unrounded gap is in the RESULT line.
    ma, mb = round(hit.mmi_mean_event[a], 2), round(hit.mmi_mean_event[b], 2)
    rows.append(f"{k}  {hit.nm_desa[a].title()} {ma:.2f}  vs  "
                f"{hit.nm_desa[b].title()} {mb:.2f}   ($\\Delta$ = {ma - mb:.2f})")
axB.text(0, -.065, "Numbered adjacent pairs (largest MMI gap within Kota Palu)\n" + "\n".join(rows),
         transform=axB.transAxes, fontsize=5.9, va="top", ha="left", linespacing=1.25)
axB.legend(handles=[Line2D([], [], color="k", lw=.8, ls="--", label="Kota Palu boundary"),
                    Patch(fc="white", ec="#666666", hatch="//////", lw=.3, label="No polygon in 2005 map")],
           loc="upper right", fontsize=5.6, framealpha=.93, edgecolor="none")
scalebar(axB, B_BOX, 5, (.25, .60))
axB.set_title("(b) Kota Palu: village MMI (rescaled)", fontsize=8, loc="left")
cbar(caxB, normB, "Village mean MMI (panel b scale)")

# (c) neighbour gaps
bins = np.arange(0, fp.gap.max() + .05, .05)
axC.hist(fp.gap, bins=bins, color="#bd0026", alpha=.85, edgecolor="white", lw=.4)
ytop = axC.get_ylim()[1]
for v, lab in ((fp.gap.median(), "Median"), (fp.gap.quantile(.9), "90th percentile")):
    axC.axvline(v, color="k", lw=.7, ls="--")
    axC.text(v + .012, ytop * .95, f"{lab}: {v:.2f}", fontsize=6.3, va="top")
axC.set_xlabel("Absolute MMI difference between adjacent villages", fontsize=7)
axC.set_ylabel("Adjacent pairs", fontsize=7)
axC.tick_params(labelsize=6.3, length=2)
axC.spines[["top", "right"]].set_visible(False)
axC.set_title("(c) How much do neighbouring villages differ?", fontsize=8, loc="left")
axC.text(.98, .62, f"{len(fp):,} adjacent pairs with at least one village at MMI $\\geq$ VI\n"
         f"{straddle} pairs ({straddle / len(fp):.1%}) lie on opposite sides of the MMI VI threshold",
         transform=axC.transAxes, ha="right", va="top", fontsize=6.3)

out = FIG / "fig_event_mmi_palu_nb2005"
fig.savefig(out.with_suffix(".pdf"), bbox_inches="tight")
fig.savefig(out.with_suffix(".png"), dpi=300, bbox_inches="tight")
log.info(f"saved {out}.pdf / .png")
