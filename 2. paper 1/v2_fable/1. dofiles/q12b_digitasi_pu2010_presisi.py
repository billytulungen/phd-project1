"""
q12b_digitasi_pu2010_presisi.py  (v2_fable; deviation D141, logged BEFORE this code; DATA ONLY, no conflict outcome)
-------------------------------
High-precision re-digitisation of "Peta Hazard Gempa Indonesia 2010" (Tim Revisi Peta Gempa Indonesia, Kementerian PU,
July 2010; catalogue 1900-2009): PGA on bedrock S_B, 10% probability of exceedance in 50 years. q12 (D128) and its
outputs are left untouched; this script writes *_v2 / q12b_* files beside them.

Sources
  A  Pedoman PU 2010, Figure 3 (PDF p. 14), embedded lossless PNG 2788 x 1633 px (gambar3-000.png): MAIN.
  B  Ringkasan Hasil Studi Tim Revisi Peta Gempa Indonesia 2010 (Juli 2010; UNISDR 14654_AIFDR.pdf, created 11 Jul 2010),
     Figure 20 (PDF p. 30): an independent rendering of the same map (raster strips ~1,400 px wide, JPEG), rendered
     here at 300 dpi. Used only to MEASURE digitisation error and to check that source A (modified 2012) shows the
     July 2010 edition. The May 2011 second edition is not used (after the PODES 2011 enumeration start).

Steps (per source)
  (1) Georeference from the tick marks (as q12), tested plate carree vs Mercator on tick residuals; then refined by
      matching the map's black coastline to the BPS 2011 village-polygon coastline (sub-pixel, 4 parameters, robust
      truncated chamfer distance, Nelder-Mead from the tick solution). Rule fixed in D141: the refined georeference is
      used when it lowers the chamfer distance and moves no frame corner by more than MAXSHIFT_PX pixels.
  (2) Classes: legend pixels (A: exact RGB; B: nearest legend colour in CIELAB within DE_MAX, away from dark line
      pixels). Every other pixel takes the class of the nearest legend pixel (Euclidean distance transform); the
      source of each pixel is kept: 1 legend, 2 filled under a line/label/symbol on map land, 3 extrapolated over map
      sea (coast mismatch).
  (3) Continuous PGA: for a pixel of class k with bounds [lo, hi], d_lo = distance to the nearest legend pixel of a
      lower class, d_hi = to a higher class; PGA = lo + (hi - lo) d_lo / (d_lo + d_hi) when both are within R_KM;
      otherwise (one-sided band, class < 0.05 g, class > 0.6 g) the class midpoint (0.6 g for > 0.6 g), flagged.
      R_KM = 80 (main); 40 and 160 reported.
  (4) Villages (q02 2011 polygons): exact-area shares of each map pixel by adaptive supersampling (each polygon is
      rasterised in its own window at factor f so that it covers >= TARGET_SUB sub-cells, f <= FMAX); class shares,
      majority class (ties -> higher), area-mean continuous PGA, area-mean distance to a legend pixel, source shares.
      Villages located only by a district centroid (q02 points) take the pixel at that point; no location -> missing.
  (5) Units (q01): the q06 majority rule (a unit is flagged at threshold c when at least half of its classified 2011
      villages have majority-class lower bound >= c), thresholds 0.20/0.25/0.30/0.40 g; plus area-weighted unit PGA.
  (6) Validation: village and unit agreement A vs B and A(v2) vs q12; threshold-flag transitions; pixel agreement on
      land; georeference before/after.

Input : 0. dataset/gis/gempa bumi/peta_hazard_pu_2010/sumber/{gambar3-000.png, peta_gempa_indonesia_2010.pdf,
        ringkasan_tim_revisi_2010_unisdr.pdf}; 4. cleandata/{q02_peta_desa_2011.gpkg, q02_titik_desa_2011.parquet,
        q01_satuan_2011.parquet, q01_crosswalk_2011.parquet, q12_hazard_pu2010_desa.parquet, q12_hazard_pu2010_satuan.parquet}
Output: 0. dataset/gis/gempa bumi/peta_hazard_pu_2010/{pga_10pct50th_kelas_v2.tif, pga_10pct50th_kontinu_v2.tif,
        pga_10pct50th_kelas_unisdr.tif, sumber/gambar20_unisdr_300dpi.png, BACA_v2.md}
        4. cleandata/q12b_hazard_pu2010_{desa,satuan}.parquet
        5. output/tables/q12b/q12b_*.csv; 5. output/figures/q12b/q12b_*.png; 2. log/q12b_digitasi_pu2010_presisi.log
Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q12b_digitasi_pu2010_presisi.py"
"""
import hashlib
import subprocess
import sys
import time
from pathlib import Path

import rasterio  # noqa: I001  (before geopandas/pyogrio: GDAL conflict otherwise segfaults, see q11)
from rasterio.features import rasterize
from rasterio.transform import Affine
import cv2
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from scipy import ndimage, optimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

V2 = HERE.parent
CLEAN = V2 / "4. cleandata"
TAB, FIG = V2 / "5. output/tables/q12b", V2 / "5. output/figures/q12b"
TAB.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)
HZ = V2.parent.parent / "0. dataset" / "gis" / "gempa bumi" / "peta_hazard_pu_2010"
SRC_A = HZ / "sumber" / "gambar3-000.png"
PDF_A = HZ / "sumber" / "peta_gempa_indonesia_2010.pdf"
PDF_B = HZ / "sumber" / "ringkasan_tim_revisi_2010_unisdr.pdf"
PNG_B = HZ / "sumber" / "gambar20_unisdr_300dpi.png"
log = K.get_log("q12b_digitasi_pu2010_presisi")
t0 = time.time()

# ── constants (fixed before any output is seen; D141) ───────────────────────────────────────────────────────────────
LEG = {1: ((225, 225, 225), 0.00, 0.05), 2: ((0, 197, 255), 0.05, 0.10), 3: ((115, 223, 255), 0.10, 0.15),
       4: ((190, 232, 255), 0.15, 0.20), 5: ((163, 255, 115), 0.20, 0.25), 6: ((85, 255, 0), 0.25, 0.30),
       7: ((255, 255, 190), 0.30, 0.40), 8: ((255, 255, 0), 0.40, 0.50), 9: ((255, 211, 127), 0.50, 0.60),
       10: ((255, 167, 127), 0.60, np.inf)}
LO = {k: v[1] for k, v in LEG.items()}
HI = {k: v[2] for k, v in LEG.items()}
MID = {k: (0.025 if k == 1 else 0.60 if k == 10 else (LO[k] + HI[k]) / 2) for k in LEG}
LEG_BOX_A = {1: (1343, 310), 2: (1380, 310), 3: (1343, 465), 4: (1380, 465), 5: (1343, 620), 6: (1380, 620),
             7: (1343, 775), 8: (1380, 775), 9: (1343, 930), 10: (1380, 930)}          # (row, col), as q12
LEG_BOX_B = {1: (1818, 1180), 3: (1818, 1425), 5: (1818, 1670), 7: (1818, 1915), 9: (1818, 2145),
             2: (1878, 1180), 4: (1878, 1425), 6: (1878, 1670), 8: (1878, 1915), 10: (1878, 2145)}  # 300-dpi page
FRAME_RGB = (0, 38, 115)
LONS, LATS = np.arange(95, 141, 5), np.array([5, 0, -5, -10])
THR = [0.20, 0.25, 0.30, 0.40]
R_KM, R_ALT = 80.0, (40.0, 160.0)
DE_MAX = 14.0               # source B: max CIELAB distance to a legend colour
DE_GREY = 5.0               # source B: class 1 (achromatic) only this close (D141a)
TRUNC_KM = 5.0              # chamfer truncation
MAXSHIFT_PX = 2.0           # refined georeference accepted only within this corner displacement
TARGET_SUB, FMAX, MAXCELLS = 1000, 128, 20_000_000
BPS_RES, BPS_BOX = 0.004, (94.0, 142.0, -11.5, 7.0)   # hi-res BPS land grid (deg)
CEK = []


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(TAB / "q12b_cek.csv", index=False)
    assert lolos, nama


def runs(mask):
    out, s = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s + i - 1) / 2)
            s = None
    return out


def merc(lat):
    return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))


def imerc(y):
    return np.degrees(np.arctan(np.sinh(np.radians(y))))


# ═════ BPS land and coastline (hi-res, built once) ══════════════════════════════════════════════════════════════════
D = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg").reset_index(drop=True)
TPT = pd.read_parquet(CLEAN / "q02_titik_desa_2011.parquet")
log.info(f"q02 polygons {len(D):,}; points {len(TPT):,} ({TPT.geo_src.value_counts().to_dict()})")
bx0, bx1, by0, by1 = BPS_BOX
BW, BH = int(round((bx1 - bx0) / BPS_RES)), int(round((by1 - by0) / BPS_RES))
BTR = Affine(BPS_RES, 0, bx0, 0, -BPS_RES, by1)
LAND = rasterize(((g, 1) for g in D.geometry), out_shape=(BH, BW), transform=BTR, fill=0, dtype="uint8") > 0
COAST = LAND & ~ndimage.binary_erosion(LAND)
EDT_BPS = ndimage.distance_transform_edt(~COAST).astype(np.float32) * BPS_RES * 111.0   # km (approx.)
del COAST
log.info(f"BPS land grid {BW} x {BH} at {BPS_RES} deg; land cells {int(LAND.sum()):,}  [{time.time() - t0:.0f} s]")


def bps_dist(lon, lat):
    c = (lon - bx0) / BPS_RES - 0.5
    r = (by1 - lat) / BPS_RES - 0.5
    return ndimage.map_coordinates(EDT_BPS, [r, c], order=1, mode="nearest")


# ═════ per-source digitisation ══════════════════════════════════════════════════════════════════════════════════════
def georef(IM, frame_tol, tag):
    """Frame, ticks, plate carree vs Mercator fit; returns dict."""
    fb = (np.abs(IM.astype(int) - np.array(FRAME_RGB)).sum(2) < frame_tol)
    H, W = fb.shape
    fr = np.where(fb.sum(1) > 0.45 * W)[0]
    fc = np.where(fb.sum(0) > 0.30 * H)[0]
    top, bot, lef, rig = fr.min(), fr.max(), fc.min(), fc.max()
    dark = IM.astype(int).sum(2) < 150
    best = None
    for off in range(3, 9):                       # tick window just outside the frame
        tb = [x for x in runs(dark[bot + off:bot + off + 6, :].sum(0) >= 4) if lef < x < rig]
        tt = [x for x in runs(dark[top - off - 6:top - off, :].sum(0) >= 4) if lef < x < rig]
        tl = [y for y in runs(dark[:, lef - off - 6:lef - off].sum(1) >= 4) if top < y < bot]
        tr = [y for y in runs(dark[:, rig + off:rig + off + 6].sum(1) >= 4) if top < y < bot]
        if len(tb) == 10 and len(tl) == 4:
            best = (off, tb, tt, tl, tr)
            break
    assert best is not None, f"{tag}: ticks not found"
    off, tb, tt, tl, tr = best
    cek(f"{tag} tick bujur 10 (bawah) dan atas sama", f"{len(tb)} / {len(tt)}",
        len(tb) == 10 and (len(tt) != 10 or np.allclose(tb, tt, atol=1.5)))
    cek(f"{tag} tick lintang 4 (kiri) dan kanan sama", f"{len(tl)} / {len(tr)}",
        len(tl) == 4 and (len(tr) != 4 or np.allclose(tl, tr, atol=1.5)))
    bx, ax = np.polyfit(tb, LONS, 1)
    by, ay = np.polyfit(tl, LATS, 1)
    bym, aym = np.polyfit(tl, merc(LATS), 1)
    r_lon = np.abs(LONS - (ax + bx * np.array(tb))).max() / bx
    r_pc = np.abs(LATS - (ay + by * np.array(tl))).max() / -by
    r_me = np.abs(merc(LATS) - (aym + bym * np.array(tl))).max() / -bym
    log.info(f"{tag}: frame rows {top}..{bot} cols {lef}..{rig}; {1 / bx:.3f} px/deg lon, {-1 / by:.3f} px/deg lat; "
             f"tick residual max lon {r_lon:.3f} px, lat plate carree {r_pc:.3f} px, Mercator {r_me:.3f} px")
    return dict(top=top, bot=bot, lef=lef, rig=rig, ax=ax, bx=bx, ay=ay, by=by, aym=aym, bym=bym,
                r_lon=r_lon, r_pc=r_pc, r_me=r_me, n_tb=len(tb), n_tl=len(tl))


def coast_points(IM, RAW, inside, white):
    dark = IM.max(2) < 110
    nearW = ndimage.maximum_filter(white, size=5)
    nearL = ndimage.maximum_filter(RAW > 0, size=9)
    m = dark & nearW & nearL & inside
    r, c = np.nonzero(m)
    return c.astype(float), r.astype(float)


def chamfer(theta, c, r, mercator=False):
    ax, bx, ay, by = theta
    lon = ax + bx * c
    lat = imerc(ay + by * r) if mercator else ay + by * r
    return float(np.minimum(bps_dist(lon, lat), TRUNC_KM).mean())


def classify(IM, tag, exact, legbox, frame):
    H, W, _ = IM.shape
    inside = np.zeros((H, W), bool)
    inside[frame["top"] + 3:frame["bot"] - 2, frame["lef"] + 3:frame["rig"] - 2] = True
    white = (IM >= (245 if exact else 235)).all(2)
    RAW = np.zeros((H, W), np.uint8)
    legtab = []
    if exact:
        for k, (rgb, *_ ) in LEG.items():
            r, c = legbox[k]
            got = tuple(int(v) for v in IM[r, c])
            cek(f"{tag} warna legenda kelas {k}", got, got == rgb)
            RAW[(IM == np.array(rgb)).all(2) & inside] = k
            legtab.append(dict(sumber=tag, kelas=k, rgb_legenda=str(rgb), rgb_kotak=str(got)))
        n_drop = drop_small(RAW, 1, 4)          # D141a: anti-aliased grey along black lines can equal class 1
        log.info(f"{tag}: class-1 pixels in components <= 4 px dropped: {n_drop}")
    else:
        lab = cv2.cvtColor(IM.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
        lab[..., 0] *= 100 / 255
        lab[..., 1:] -= 128
        cols = {}
        for k, (r, c) in legbox.items():
            box = IM[r - 10:r + 11, c - 25:c + 26].reshape(-1, 3)
            med = np.median(box, 0)
            cols[k] = med
            lb = cv2.cvtColor(med.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)[0, 0]
            lb[0] *= 100 / 255
            lb[1:] -= 128
            cols[k] = (med, lb)
            de_ref = np.sqrt(((np.array(cv2.cvtColor(np.array(LEG[k][0], np.uint8).reshape(1, 1, 3), cv2.COLOR_RGB2LAB)
                                       [0, 0], np.float32) * np.array([100 / 255, 1, 1]) - np.array([0, 128, 128])
                               - lb) ** 2).sum())
            legtab.append(dict(sumber=tag, kelas=k, rgb_legenda=str(LEG[k][0]), rgb_kotak=str(tuple(med.astype(int))),
                               de_ke_legenda_A=round(float(de_ref), 2)))
        dmin = np.full(lab.shape[:2], np.inf, np.float32)
        kk = np.zeros(lab.shape[:2], np.uint8)
        for k in range(1, 11):                     # per class, to keep memory low
            d2 = ((lab - cols[k][1]) ** 2).sum(-1)
            b = d2 < dmin
            dmin[b], kk[b] = d2[b], k
        de = np.sqrt(dmin)
        darkline = ndimage.binary_dilation(IM.max(2) < 140, iterations=2)          # D141a
        ok = inside & (de <= DE_MAX) & ~darkline & ~white & ~((kk == 1) & (de > DE_GREY))
        RAW[ok] = kk[ok]
        nd = sum(drop_small(RAW, k, 4) for k in range(1, 11)) + drop_small(RAW, 1, 16)
        log.info(f"{tag}: legend pixels in small components dropped (all <= 4 px, class 1 <= 16 px): {nd}")
        cek(f"{tag} legenda terbaca (DE kotak ke legenda A < 12 untuk semua kelas)",
            max(t["de_ke_legenda_A"] for t in legtab), max(t["de_ke_legenda_A"] for t in legtab) < 12)
    dist, (ii, jj) = ndimage.distance_transform_edt(RAW == 0, return_indices=True)
    CL = RAW[ii, jj]
    CL[~inside] = 0
    src = np.where(RAW > 0, 1, np.where(white, 3, 2)).astype(np.uint8)
    src[~inside] = 0
    return RAW, CL, dist, src, inside, white, legtab


def drop_small(RAW, k, size):
    """Set legend pixels of class k in 8-connected components of <= size pixels to 0; returns pixels dropped."""
    lab, n = ndimage.label(RAW == k, structure=np.ones((3, 3)))
    if n == 0:
        return 0
    sz = np.bincount(lab.ravel())
    small = (sz <= size)
    small[0] = False
    m = small[lab]
    RAW[m] = 0
    return int(m.sum())


def continuous(RAW, CL, km_px, R):
    """Within-class interpolation by distance to lower/higher legend pixels."""
    P = np.full(RAW.shape, np.nan, np.float32)
    two = np.zeros(RAW.shape, bool)
    for k in range(1, 11):
        m = CL == k
        if not m.any():
            continue
        lo_d = ndimage.distance_transform_edt(~((RAW > 0) & (RAW < k)))[m] * km_px if k > 1 else np.full(m.sum(), np.inf)
        hi_d = ndimage.distance_transform_edt(~(RAW > k))[m] * km_px if k < 10 else np.full(m.sum(), np.inf)
        both = (lo_d <= R) & (hi_d <= R)
        v = np.full(m.sum(), MID[k], np.float32)
        v[both] = LO[k] + (HI[k] - LO[k]) * lo_d[both] / (lo_d[both] + hi_d[both])
        P[m] = v
        two[m] = both
    return P, two


def run_source(tag, IM, exact, legbox, frame_tol):
    g = georef(IM, frame_tol, tag)
    RAW, CL, dist, src, inside, white, legtab = classify(IM, tag, exact, legbox, g)
    cpc, cpr = coast_points(IM, RAW, inside, white)
    th0 = np.array([g["ax"], g["bx"], g["ay"], g["by"]])
    thm = np.array([g["ax"], g["bx"], g["aym"], g["bym"]])
    f0, fm0 = chamfer(th0, cpc, cpr), chamfer(thm, cpc, cpr, True)
    sc = np.array([abs(g["bx"]) * 0.5, abs(g["bx"]) * 1e-3, abs(g["by"]) * 0.5, abs(g["by"]) * 1e-3])
    best = {}
    for mer, start in ((False, th0), (True, thm)):
        res = optimize.minimize(lambda z: chamfer(start + z * sc, cpc, cpr, mer), np.zeros(4), method="Nelder-Mead",
                                options=dict(xatol=1e-3, fatol=1e-6, maxiter=4000, maxfev=8000))
        best[mer] = (start + res.x * sc, res.fun)
    corners = np.array([[g["lef"], g["top"]], [g["rig"], g["top"]], [g["lef"], g["bot"]], [g["rig"], g["bot"]]], float)

    def shift_px(th, mer, base, bmer):
        lon1, lon0 = th[0] + th[1] * corners[:, 0], base[0] + base[1] * corners[:, 0]
        y1 = th[2] + th[3] * corners[:, 1]
        y0 = base[2] + base[3] * corners[:, 1]
        lat1 = imerc(y1) if mer else y1
        lat0 = imerc(y0) if bmer else y0
        return float(max(np.abs(lon1 - lon0).max() / abs(g["bx"]), np.abs(lat1 - lat0).max() / abs(g["by"])))

    sh_pc = shift_px(best[False][0], False, th0, False)
    rows = [dict(sumber=tag, model="tick, plate carree", chamfer_km=f0, residu_tick_lintang_px=g["r_pc"],
                 geser_sudut_px=0.0, titik_pantai=len(cpc)),
            dict(sumber=tag, model="tick, Mercator", chamfer_km=fm0, residu_tick_lintang_px=g["r_me"],
                 geser_sudut_px=np.nan, titik_pantai=len(cpc)),
            dict(sumber=tag, model="pantai, plate carree", chamfer_km=best[False][1], residu_tick_lintang_px=np.nan,
                 geser_sudut_px=sh_pc, titik_pantai=len(cpc)),
            dict(sumber=tag, model="pantai, Mercator", chamfer_km=best[True][1], residu_tick_lintang_px=np.nan,
                 geser_sudut_px=shift_px(best[True][0], True, th0, False), titik_pantai=len(cpc))]
    G = pd.DataFrame(rows)
    log.info(f"{tag} georeference candidates\n" + G.round(4).to_string(index=False))
    cek(f"{tag} plate carree tidak lebih buruk dari Mercator (tick dan pantai)",
        f"tick {g['r_pc']:.3f} vs {g['r_me']:.3f} px; pantai {best[False][1]:.4f} vs {best[True][1]:.4f} km",
        g["r_pc"] <= g["r_me"] + 0.25 and best[False][1] <= best[True][1] + 0.01,
        "Mercator would need resampling; not implemented")
    use_ref = best[False][1] < f0 and sh_pc <= MAXSHIFT_PX
    th = best[False][0] if use_ref else th0
    log.info(f"{tag}: refined georeference {'USED' if use_ref else 'NOT used'} (chamfer {f0:.4f} -> "
             f"{best[False][1]:.4f} km, corner shift {sh_pc:.3f} px)")
    G["dipakai"] = [not use_ref, False, use_ref, False]
    r = best[False][0]
    for nm_, (cx, cy) in {"kiri-atas": (g["lef"], g["top"]), "kanan-atas": (g["rig"], g["top"]),
                          "tengah": ((g["lef"] + g["rig"]) / 2, (g["top"] + g["bot"]) / 2),
                          "kiri-bawah": (g["lef"], g["bot"]), "kanan-bawah": (g["rig"], g["bot"])}.items():
        dxp = ((r[0] + r[1] * cx) - (th0[0] + th0[1] * cx)) / g["bx"]
        dyp = ((r[2] + r[3] * cy) - (th0[2] + th0[3] * cy)) / g["by"]
        log.info(f"{tag} pantai vs tick at {nm_}: lon shift {dxp:+.3f} px, lat shift {dyp:+.3f} px "
                 f"(positive = map content sits right/down of the tick grid)")
    log.info(f"{tag} scale pantai/tick: lon {r[1] / th0[1]:.5f}, lat {r[3] / th0[3]:.5f}")
    ax, bx, ay, by = th
    ax0, bx0_, ay0, by0_ = th0
    TR_tick = Affine(bx0_, 0, ax0 - bx0_ / 2, 0, by0_, ay0 - by0_ / 2)
    TR = Affine(bx, 0, ax - bx / 2, 0, by, ay - by / 2)
    km_px = float(np.sqrt(abs(bx * 111.32 * np.cos(np.radians(2.5)) * by * 110.6)))
    P, two = continuous(RAW, CL, km_px, R_KM)
    PA = {R: continuous(RAW, CL, km_px, R)[0] for R in R_ALT}
    n_in = int(inside.sum())
    log.info(f"{tag}: inside frame {n_in:,} px; legend {(RAW > 0).sum():,}; white {int((white & inside).sum()):,}; "
             f"pixel ~{km_px:.3f} km; coast points {len(cpc):,}")
    return dict(tag=tag, IM=IM, g=g, TR=TR, TR_tick=TR_tick, RAW=RAW, CL=CL, dist=dist, src=src, inside=inside, white=white, P=P,
                two=two, PA=PA, km_px=km_px, G=G, legtab=legtab)


# ── source A ─────────────────────────────────────────────────────────────────────────────────────────────────────
log.info(f"A: PDF sha256 {sha(PDF_A)}; PNG sha256 {sha(SRC_A)}")
IMA = cv2.imread(str(SRC_A))[:, :, ::-1].astype(np.int16)
cek("A ukuran gambar", f"{IMA.shape[1]}x{IMA.shape[0]}", IMA.shape[:2] == (1633, 2788))
A = run_source("A", IMA, True, LEG_BOX_A, 40)
q12geo = pd.read_csv(V2 / "5. output/tables/q12_georef.csv")
cek("A georeferensi tick = q12", f"{A['g']['bx']:.10f} / {A['g']['by']:.10f}",
    np.isclose(A["g"]["bx"], q12geo.deg_per_px.iloc[0]) and np.isclose(A["g"]["by"], q12geo.deg_per_px.iloc[1]))

# ── source B ─────────────────────────────────────────────────────────────────────────────────────────────────────
log.info(f"B: PDF sha256 {sha(PDF_B)}")
pv = subprocess.run(["pdftocairo", "-v"], capture_output=True, text=True).stderr.splitlines()[0]
tmp = PNG_B.with_suffix("")
subprocess.run(["pdftocairo", "-png", "-r", "300", "-f", "30", "-l", "30", "-singlefile", str(PDF_B), str(tmp)], check=True)
log.info(f"B rendered with {pv}; {PNG_B.name} sha256 {sha(PNG_B)}")
IMB = cv2.imread(str(PNG_B))[:, :, ::-1].astype(np.int16)
B = run_source("B", IMB, False, LEG_BOX_B, 90)
pd.concat([A["G"], B["G"]]).to_csv(TAB / "q12b_1_georef.csv", index=False)
pd.DataFrame(A["legtab"] + B["legtab"]).to_csv(TAB / "q12b_2_legenda.csv", index=False)
log.info(f"[{time.time() - t0:.0f} s] both sources digitised")

# ── rasters ──────────────────────────────────────────────────────────────────────────────────────────────────────
for S, nm in ((A, "pga_10pct50th_kelas_v2.tif"), (B, "pga_10pct50th_kelas_unisdr.tif")):
    H, W = S["CL"].shape
    prof = dict(crs="EPSG:4326", transform=S["TR"], width=W, height=H, count=2, dtype="uint8", nodata=0,
                driver="GTiff", compress="deflate")
    with rasterio.open(HZ / nm, "w", **prof) as dst:
        dst.write(S["CL"], 1)
        dst.write(S["src"], 2)
        dst.set_band_description(1, "kelas PGA 1..10 (lihat BACA_v2.md)")
        dst.set_band_description(2, "sumber piksel: 1 legenda, 2 diisi (garis/label/simbol), 3 ekstrapolasi laut")
H, W = A["CL"].shape
LANDLIKE = (A["src"] == 1) | ((A["src"] == 2) & (A["dist"] <= 6))   # excludes hatched neighbours and sea labels
Pm = np.where(LANDLIKE, A["P"], np.nan).astype(np.float32)
with rasterio.open(HZ / "pga_10pct50th_kontinu_v2.tif", "w", crs="EPSG:4326", transform=A["TR"], width=W, height=H,
                   count=1, dtype="float32", nodata=np.nan, driver="GTiff", compress="deflate") as dst:
    dst.write(Pm, 1)
    dst.set_band_description(1, f"PGA (g) kontinu, interpolasi dalam kelas, R = {R_KM:.0f} km; darat peta saja")

# ═════ (4) villages: exact-area shares by adaptive supersampling ══════════════════════════════════════════════════
def village_stats(S, geoms):
    TR, CL, P, dist, src, two = S["TR"], S["CL"], S["P"], S["dist"] * S["km_px"], S["src"], S["two"]
    PA = S["PA"]
    H, W = CL.shape
    inv = ~TR
    px_area = abs(TR.a * TR.e)
    out = np.full((len(geoms), 10), 0.0)
    pga = np.full(len(geoms), np.nan)
    pga_alt = {R: np.full(len(geoms), np.nan) for R in PA}
    dkm = np.full(len(geoms), np.nan)
    s_src = np.zeros((len(geoms), 3))
    s_two = np.full(len(geoms), np.nan)
    nsub = np.zeros(len(geoms), int)
    fused = np.zeros(len(geoms), int)
    for i, gm in enumerate(geoms):
        x0, y0, x1, y1 = gm.bounds
        c0, r0 = inv * (x0, y1)
        c1, r1 = inv * (x1, y0)
        c0, r0 = max(int(np.floor(c0)), 0), max(int(np.floor(r0)), 0)
        c1, r1 = min(int(np.ceil(c1)), W), min(int(np.ceil(r1)), H)
        if c1 <= c0 or r1 <= r0:
            continue
        a_px = gm.area / px_area
        f = int(min(FMAX, max(1, np.ceil(np.sqrt(TARGET_SUB / max(a_px, 1e-6))))))
        f = max(1, min(f, int(np.sqrt(MAXCELLS / ((r1 - r0) * (c1 - c0))))))   # window memory cap
        wt = TR * Affine.translation(c0, r0) * Affine.scale(1 / f)
        sub = rasterize([(gm, 1)], out_shape=((r1 - r0) * f, (c1 - c0) * f), transform=wt, fill=0, dtype="uint8")
        if sub.sum() == 0:
            sub = rasterize([(gm, 1)], out_shape=((r1 - r0) * f, (c1 - c0) * f), transform=wt, fill=0, dtype="uint8",
                            all_touched=True)
        w = sub.reshape(r1 - r0, f, c1 - c0, f).sum((1, 3)).astype(float)
        tot = w.sum()
        if tot == 0:
            continue
        nsub[i], fused[i] = int(tot), f
        cl = CL[r0:r1, c0:c1]
        ok = cl > 0
        if not (w * ok).sum():
            continue
        ww = w * ok
        out[i] = np.bincount(cl[ok].ravel(), weights=w[ok].ravel(), minlength=11)[1:] / ww.sum()
        pga[i] = (P[r0:r1, c0:c1][ok] * w[ok]).sum() / ww.sum()
        for R in PA:
            pga_alt[R][i] = (PA[R][r0:r1, c0:c1][ok] * w[ok]).sum() / ww.sum()
        dkm[i] = (dist[r0:r1, c0:c1][ok] * w[ok]).sum() / ww.sum()
        sr = src[r0:r1, c0:c1]
        s_src[i] = [(w[ok & (sr == j)]).sum() / ww.sum() for j in (1, 2, 3)]
        s_two[i] = (two[r0:r1, c0:c1][ok] * w[ok]).sum() / ww.sum()
        if i % 10000 == 0:
            log.info(f"  {S['tag']} village {i:,}/{len(geoms):,}  [{time.time() - t0:.0f} s]")
    return out, pga, pga_alt, dkm, s_src, s_two, nsub, fused


def to_frame(S, sh, pga, pga_alt, dkm, s_src, s_two, nsub, fused, codes, pref):
    F = pd.DataFrame(sh, columns=[f"{pref}_pangsa_k{k:02d}" for k in range(1, 11)])
    has = sh.sum(1) > 0
    # majority class, ties -> higher class
    rev = sh[:, ::-1]
    F[f"{pref}_kelas"] = np.where(has, 10 - rev.argmax(1), np.nan)
    F[f"{pref}_kelas_max"] = np.where(has, 10 - (rev > 0).argmax(1), np.nan)
    F[f"{pref}_pga"] = pga
    for R, v in pga_alt.items():
        F[f"{pref}_pga_R{int(R)}"] = v
    for c in THR:
        F[f"{pref}_luas_ge{int(c * 100):03d}"] = np.where(
            has, sh[:, [k - 1 for k in LEG if LO[k] >= c - 1e-9]].sum(1), np.nan)
    F[f"{pref}_jarak_km"] = dkm
    F[f"{pref}_pangsa_legenda"], F[f"{pref}_pangsa_isi"], F[f"{pref}_pangsa_ekstrapolasi"] = s_src.T
    F[f"{pref}_pangsa_dua_sisi"] = s_two
    F[f"{pref}_subsel"], F[f"{pref}_faktor"] = nsub, fused
    F[f"{pref}_metode"] = np.where(has, "luas", None)
    F.insert(0, "code2011", codes)
    return F


geoms = D.geometry.values
VA = to_frame(A, *village_stats(A, geoms), D.code2011.values, "hz2")
log.info(f"[{time.time() - t0:.0f} s] villages A done")
VB = to_frame(B, *village_stats(B, geoms), D.code2011.values, "hzb")
log.info(f"[{time.time() - t0:.0f} s] villages B done")


def point_fill(V, S, pref):
    """Villages without a polygon value: pixel at the q02 point (district centroid or polygon point)."""
    V = TPT[["code2011", "lon", "lat", "geo_src"]].merge(V, on="code2011", how="left")
    need = V[f"{pref}_kelas"].isna() & V.lon.notna()
    inv = ~S["TR"]
    cc, rr = inv * (V.loc[need, "lon"].to_numpy(), V.loc[need, "lat"].to_numpy())
    cc, rr = np.floor(cc).astype(int), np.floor(rr).astype(int)
    H, W = S["CL"].shape
    ok = (cc >= 0) & (cc < W) & (rr >= 0) & (rr < H)
    idx = V.index[need][ok]
    k = S["CL"][rr[ok], cc[ok]].astype(float)
    k[k == 0] = np.nan
    V.loc[idx, f"{pref}_kelas"] = k
    V.loc[idx, f"{pref}_kelas_max"] = k
    V.loc[idx, f"{pref}_pga"] = S["P"][rr[ok], cc[ok]]
    V.loc[idx, f"{pref}_jarak_km"] = S["dist"][rr[ok], cc[ok]] * S["km_px"]
    V.loc[idx[~np.isnan(k)], f"{pref}_metode"] = "titik"
    return V


VT = to_frame(A, *village_stats(dict(A, TR=A["TR_tick"]), geoms), D.code2011.values, "hzt")
log.info(f"[{time.time() - t0:.0f} s] villages A with tick-only georeference done (sensitivity)")
VA = point_fill(VA, A, "hz2")
VT = point_fill(VT, dict(A, TR=A["TR_tick"]), "hzt")
VB = point_fill(VB, B, "hzb")
for c in THR:
    t = f"{int(c * 100):03d}"
    VA[f"hz2_ge{t}"] = (VA.hz2_kelas.map(LO) >= c - 1e-9).astype(float).where(VA.hz2_kelas.notna())
    VB[f"hzb_ge{t}"] = (VB.hzb_kelas.map(LO) >= c - 1e-9).astype(float).where(VB.hzb_kelas.notna())
met = VA.groupby(["geo_src", "hz2_metode"], dropna=False).size().rename("desa").reset_index()
log.info("A village method by location source\n" + met.to_string(index=False))
loc_ = VA.lon.notna()
cek("A desa berlokasi tanpa kelas < 1%", f"{VA.loc[loc_, 'hz2_kelas'].isna().mean():.4%}",
    VA.loc[loc_, "hz2_kelas"].isna().mean() < 0.01)
cek("A pangsa kelas desa berjumlah 1", f"{np.nanmax(np.abs(VA.filter(like='hz2_pangsa_k').sum(1)[VA.hz2_metode == 'luas'] - 1)):.2e}",
    np.nanmax(np.abs(VA.filter(like="hz2_pangsa_k").sum(1)[VA.hz2_metode == "luas"] - 1)) < 1e-9)
sq = VA.loc[VA.hz2_metode == "luas", "hz2_subsel"]
log.info(f"sub-cells per village: min {sq.min()}, p1 {sq.quantile(0.01):.0f}, p5 {sq.quantile(0.05):.0f}, median {sq.median():.0f}; "
         f"villages < 100 sub-cells {int((sq < 100).sum())}")
cek("A subsel per desa: persentil 1 >= 300 (ketelitian luas)", f"{sq.quantile(0.01):.0f}", sq.quantile(0.01) >= 300)
VA.drop(columns=["lon", "lat"]).to_parquet(CLEAN / "q12b_hazard_pu2010_desa.parquet", index=False)

# ═════ (5) units ═════════════════════════════════════════════════════════════════════════════════════════════════
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet")
XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet")
mem = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
Q12 = pd.read_parquet(CLEAN / "q12_hazard_pu2010_desa.parquet")[["code2011", "hz_kelas"]]
area = D[["code2011"]].assign(luas=D.to_crs(6933).area.values / 1e6)
mem = (mem.merge(VA[["code2011", "hz2_kelas", "hz2_pga"]], on="code2011", how="left")
          .merge(VB[["code2011", "hzb_kelas"]], on="code2011", how="left")
          .merge(VT[["code2011", "hzt_kelas"]], on="code2011", how="left")
          .merge(Q12, on="code2011", how="left").merge(area, on="code2011", how="left"))


def unit_flags(mem, kcol, pref):
    lo = mem[kcol].astype(float).map(LO)
    d = mem.assign(lo=lo).dropna(subset=["lo"])
    g = d.groupby("unit11_id")
    U = pd.DataFrame({f"{pref}_n_kelas": g.size()})
    for c in THR:
        t = f"{int(c * 100):03d}"
        n = g.lo.apply(lambda s, c=c: (s >= c - 1e-9).sum())
        U[f"{pref}_ge{t}"] = (n >= U[f"{pref}_n_kelas"] / 2).astype(float)
    return U


U2 = unit_flags(mem, "hz2_kelas", "hz2")
UB = unit_flags(mem, "hzb_kelas", "hzb")
U1 = unit_flags(mem, "hz_kelas", "hz1")
UT = unit_flags(mem, "hzt_kelas", "hzt")
pw = mem.dropna(subset=["hz2_pga"])
pw = pw.assign(w=pw.luas.fillna(pw.luas.median()))
U2["hz2_pga_satuan"] = pw.groupby("unit11_id").apply(lambda d: np.average(d.hz2_pga, weights=d.w), include_groups=False)
U = SAT[["unit11_id", "balanced", "prov"]].set_index("unit11_id").join([U2, UB, U1, UT], how="left").reset_index()
q12s = pd.read_parquet(CLEAN / "q12_hazard_pu2010_satuan.parquet")
chk = U[["unit11_id", "hz1_ge040"]].merge(q12s[["unit11_id", "hz_ge040"]], on="unit11_id", how="left")
cek("aturan satuan direproduksi pada kelas q12 (ge040 sama dengan q12)",
    int((chk.hz1_ge040.fillna(-1) != chk.hz_ge040.fillna(-1)).sum()), (chk.hz1_ge040.fillna(-1) == chk.hz_ge040.fillna(-1)).all())
U.drop(columns=[c for c in U.columns if c.startswith(("hz1_", "hzb_", "hzt_"))]).to_parquet(
    CLEAN / "q12b_hazard_pu2010_satuan.parquet", index=False)

# ═════ (6) validation ════════════════════════════════════════════════════════════════════════════════════════════
def agree(a, b):
    m = a.notna() & b.notna()
    x, y = a[m].astype(int), b[m].astype(int)
    return dict(n=int(m.sum()), sama=float((x == y).mean()), beda_1=float((np.abs(x - y) == 1).mean()),
                beda_2plus=float((np.abs(x - y) >= 2).mean()))


V = VA.merge(VB[["code2011", "hzb_kelas", "hzb_pga"] + [f"hzb_ge{int(c * 100):03d}" for c in THR]], on="code2011",
             how="left").merge(Q12, on="code2011", how="left")
rows = [dict(banding="desa: v2 (A) vs rendering Juli 2010 (B)", **agree(V.hz2_kelas, V.hzb_kelas)),
        dict(banding="desa: v2 (A) vs q12", **agree(V.hz2_kelas, V.hz_kelas)),
        dict(banding="desa: q12 vs rendering Juli 2010 (B)", **agree(V.hz_kelas, V.hzb_kelas))]
for c in THR:
    t = f"{int(c * 100):03d}"
    for lab, a, b in (("v2 vs B", V[f"hz2_ge{t}"], V[f"hzb_ge{t}"]),
                      ("v2 vs q12", V[f"hz2_ge{t}"], (V.hz_kelas.map(LO) >= c - 1e-9).astype(float).where(V.hz_kelas.notna()))):
        m = a.notna() & b.notna()
        rows.append(dict(banding=f"desa ambang {c:.2f} g: {lab}", n=int(m.sum()), sama=float((a[m] == b[m]).mean())))
Bal = U[U.balanced == 1]
for c in THR:
    t = f"{int(c * 100):03d}"
    for lab, a, b in (("v2 vs B", Bal[f"hz2_ge{t}"], Bal[f"hzb_ge{t}"]), ("v2 vs q12", Bal[f"hz2_ge{t}"], Bal[f"hz1_ge{t}"]),
                      ("v2 vs v2 georef tick saja", Bal[f"hz2_ge{t}"], Bal[f"hzt_ge{t}"])):
        m = a.notna() & b.notna()
        rows.append(dict(banding=f"satuan seimbang ambang {c:.2f} g: {lab}", n=int(m.sum()), sama=float((a[m] == b[m]).mean()),
                         ya_kiri=int((a == 1).sum()), ya_kanan=int((b == 1).sum()),
                         kiri_saja=int(((a == 1) & (b == 0)).sum()), kanan_saja=int(((a == 0) & (b == 1)).sum())))
AG = pd.DataFrame(rows)
AG.to_csv(TAB / "q12b_3_kesepakatan.csv", index=False)
log.info("agreement\n" + AG.round(4).to_string(index=False))
pd.crosstab(V.hz2_kelas, V.hzb_kelas, dropna=True).to_csv(TAB / "q12b_4_silang_v2_unisdr.csv")
pd.crosstab(V.hz2_kelas, V.hz_kelas, dropna=True).to_csv(TAB / "q12b_5_silang_v2_q12.csv")
m = V.hz2_pga.notna() & V.hzb_pga.notna()
log.info(f"village continuous PGA A vs B: corr {np.corrcoef(V.hz2_pga[m], V.hzb_pga[m])[0, 1]:.4f}; "
         f"mean abs diff {np.abs(V.hz2_pga[m] - V.hzb_pga[m]).mean():.4f} g; p95 {np.percentile(np.abs(V.hz2_pga[m] - V.hzb_pga[m]), 95):.4f} g")
# disagreement by province (cluster check for an edition change)
V["prov"] = V.code2011.astype(str).str[:2]
dp = V.dropna(subset=["hz2_kelas", "hzb_kelas"]).groupby("prov").apply(
    lambda d: pd.Series(dict(desa=len(d), sama=(d.hz2_kelas == d.hzb_kelas).mean(),
                             rerata_selisih_kelas=(d.hz2_kelas - d.hzb_kelas).mean())), include_groups=False)
dp.to_csv(TAB / "q12b_6_kesepakatan_provinsi.csv")
log.info("A vs B by province (signed mean class difference flags a systematic edition change)\n" + dp.round(3).to_string())
# pixel-level agreement on land (B resampled onto A's grid by nearest lon/lat)
rr, cc = np.nonzero(A["inside"] & ~A["white"] & (A["RAW"] > 0))
lon, lat = A["TR"] * (cc + 0.5, rr + 0.5)
cb, rb = (~B["TR"]) * (lon, lat)
cb, rb = np.floor(cb).astype(int), np.floor(rb).astype(int)
okb = (cb >= 0) & (cb < B["CL"].shape[1]) & (rb >= 0) & (rb < B["CL"].shape[0])
ka, kb = A["RAW"][rr[okb], cc[okb]], B["CL"][rb[okb], cb[okb]]
okk = kb > 0
log.info(f"pixel agreement on A legend pixels: {np.mean(ka[okk] == kb[okk]):.4f} same class, "
         f"{np.mean(np.abs(ka[okk].astype(int) - kb[okk]) <= 1):.4f} within one class (n {okk.sum():,})")
pd.DataFrame([dict(piksel=int(okk.sum()), sama=float(np.mean(ka[okk] == kb[okk])),
                   dalam_satu_kelas=float(np.mean(np.abs(ka[okk].astype(int) - kb[okk]) <= 1)))]).to_csv(
    TAB / "q12b_7_piksel.csv", index=False)
# unit counts
cnt = []
for c in THR:
    t = f"{int(c * 100):03d}"
    cnt.append(dict(ambang_g=c, q12=int((Bal[f"hz1_ge{t}"] == 1).sum()), v2=int((Bal[f"hz2_ge{t}"] == 1).sum()),
                    v2_tick=int((Bal[f"hzt_ge{t}"] == 1).sum()),
                    unisdr=int((Bal[f"hzb_ge{t}"] == 1).sum()), v2_kosong=int(Bal[f"hz2_ge{t}"].isna().sum())))
CN = pd.DataFrame(cnt)
CN.to_csv(TAB / "q12b_8_satuan.csv", index=False)
log.info("balanced units by threshold\n" + CN.to_string(index=False))
cek("satuan q12 ge040 = 7.409 (populasi D131)", int(CN.loc[CN.ambang_g == 0.40, "q12"].iloc[0]),
    int(CN.loc[CN.ambang_g == 0.40, "q12"].iloc[0]) == 7409)
ds = VA.loc[VA.hz2_metode == "luas", ["hz2_jarak_km", "hz2_pangsa_legenda", "hz2_pangsa_isi", "hz2_pangsa_ekstrapolasi",
                                      "hz2_pangsa_dua_sisi", "hz2_faktor", "hz2_subsel"]].describe(percentiles=[.5, .9, .99]).T
ds.to_csv(TAB / "q12b_9_desa_deskripsi.csv")
log.info("A villages (area method)\n" + ds.round(3).to_string())

# ═════ figures ══════════════════════════════════════════════════════════════════════════════════════════════════
PAL = np.zeros((11, 3), np.uint8)
for k, (rgb, *_ ) in LEG.items():
    PAL[k] = rgb
for S in (A,):
    rec = PAL[S["CL"]]
    rec[S["white"] | ~S["inside"]] = 255
    g = S["g"]
    for nm, (r0, r1, c0, c1) in {"sulawesi": (440, 900, 1440, 1900), "sumatra": (300, 900, 300, 1100),
                                  "jawa": (850, 1050, 500, 1300)}.items():
        a = S["IM"][r0:r1, c0:c1].astype(np.uint8)
        b = rec[r0:r1, c0:c1]
        cv2.imwrite(str(FIG / f"q12b_banding_{nm}.png"), np.hstack([a, np.full((r1 - r0, 8, 3), 255, np.uint8), b])[:, :, ::-1])
    p = np.where(LANDLIKE, S["P"], np.nan)
    norm = np.clip(np.nan_to_num(p, nan=0) / 0.7, 0, 1)
    cm = cv2.applyColorMap((norm * 255).astype(np.uint8), cv2.COLORMAP_TURBO)
    cm[np.isnan(p)] = 255
    cv2.imwrite(str(FIG / "q12b_pga_kontinu.png"), cm[g["top"]:g["bot"], g["lef"]:g["rig"]])

(HZ / "BACA_v2.md").write_text(
    "# Peta Hazard Gempa Indonesia 2010, digitasi presisi (q12b, D141)\n\n"
    "Dibuat oleh `2. paper 1/v2_fable/1. dofiles/q12b_digitasi_pu2010_presisi.py`. Jangan disunting manual.\n\n"
    f"- `pga_10pct50th_kelas_v2.tif`: band 1 kelas 1..10 (sama dengan BACA.md), diisi ke seluruh bingkai dari piksel legenda "
    "terdekat; band 2 sumber piksel (1 legenda, 2 diisi di bawah garis/label/simbol, 3 ekstrapolasi di laut peta).\n"
    f"- `pga_10pct50th_kontinu_v2.tif`: PGA (g) kontinu, interpolasi di dalam kelas menurut jarak ke kelas lebih rendah dan "
    f"lebih tinggi (R = {R_KM:.0f} km); pita satu sisi, <0,05 g, dan >0,6 g = nilai tengah kelas (0,6 g untuk >0,6 g). Darat peta saja.\n"
    "- `pga_10pct50th_kelas_unisdr.tif`: rendering kedua, Gambar 20 Ringkasan Tim Revisi Juli 2010 "
    f"(`sumber/ringkasan_tim_revisi_2010_unisdr.pdf`, sha256 {sha(PDF_B)[:16]}…, https://www.unisdr.org/files/14654_AIFDR.pdf), "
    "hanya untuk mengukur galat digitasi.\n- Georeferensi: tick + penyelarasan garis pantai BPS 2011 (lihat 5. output/tables/q12b/q12b_1_georef.csv).\n")
log.info(f"# q12b done in {time.time() - t0:.0f} s")
