"""
q12_peta_hazard_pu2010.py  (v2_fable; deviation D128; DATA ONLY, no conflict outcome used)
-------------------------
Digitises Figure 3 of "Peta Hazard Gempa Indonesia 2010" (Tim Revisi Peta Gempa Indonesia, Kementerian Pekerjaan
Umum, July 2010; catalogue 1900-2009): PGA on bedrock S_B (Vs >= 750 m/s) with 10% probability of exceedance in
50 years (500-year return period). The map was published before the 2011 base year, so a hazard class built from it
is predetermined with respect to every exposure in 2011-2024, unlike the PVMBG KRB raster (compiled 2021-2023, D127).

Steps
 (1) Source image: page 14 of the PDF, embedded PNG (pdfimages -png, lossless, 2788 x 1633 px, 200 dpi).
 (2) Georeference: the map is plate carree. Tick marks outside the blue frame are located from the image
     (95..140 E at the bottom and top, 5 N..10 S on the left and right); lon and lat are linear least-squares fits
     of tick degree on tick pixel. Residuals are reported.
 (3) Classes: the ten legend colours are exact RGB values (read from the legend boxes and asserted). A map pixel
     inside the frame gets a class only when its RGB equals a legend colour (raw raster). Contour lines, labels,
     city symbols and boundaries are not legend colours; in the clean raster such non-white pixels take the class
     of the nearest legend-coloured pixel within FILL_PX pixels. White (sea, outside Indonesia) stays 0 = no data.
 (4) Villages (q02 2011 polygons): area-majority class over clean pixels whose centre falls inside the polygon
     (ties -> higher class); polygons without a pixel centre take the pixel at the representative point (q02 point),
     or the nearest classified pixel within NEAR_PX pixels (10 px ~ 20 km; distance kept in hz_jarak_km);
     otherwise missing (not zero). Villages without any location stay missing (as in q03).
 (5) Units (q01): same majority rule as q06 for KRB: a unit is flagged at threshold c when at least half of its
     classified 2011 villages have class lower bound >= c. Thresholds 0.20 / 0.25 / 0.30 / 0.40 g; the Worden et
     al. (2012) PGA->MMI relation gives about 6.9 / 7.2 / 7.5 / 8.0 (rock PGA, so only a rough analogue of the
     surface-intensity KRB classes).
 (6) Checks: georeference residuals; share of village points on a classified pixel and distance otherwise;
     land-mask shift test (BPS 2011 polygons rasterised on the map grid vs map land, IoU for shifts -6..6 px);
     cross-tab against PVMBG KRB (q03 krb_maj, q06 unit rule). Figures for visual inspection.

Input : 0. dataset/gis/gempa bumi/peta_hazard_pu_2010/sumber/{peta_gempa_indonesia_2010.pdf, gambar3-000.png}
        4. cleandata/{q02_peta_desa_2011.gpkg, q02_titik_desa_2011.parquet, q01_satuan_2011.parquet,
                      q01_crosswalk_2011.parquet, q03_atribut_desa_2011.parquet}
Output: 0. dataset/gis/gempa bumi/peta_hazard_pu_2010/pga_10pct50th_{kelas_mentah,kelas}.tif
        4. cleandata/q12_hazard_pu2010_{desa,satuan}.parquet
        5. output/tables/q12_{georef,legenda,cek,sebaran_desa,satuan,silang_krb}.csv
        5. output/figures/q12_{peta_rekonstruksi,banding_sulawesi,banding_sumatra}.png
        2. log/q12_peta_hazard_pu2010.log
"""
import hashlib
import sys
from pathlib import Path

import rasterio  # noqa: I001  (imported before pyogrio/fiona: GDAL conflict otherwise segfaults, see q11)
from rasterio.features import rasterize
from rasterio.transform import Affine
import cv2
import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

V2 = HERE.parent
CLEAN, TAB, FIG = V2 / "4. cleandata", V2 / "5. output/tables", V2 / "5. output/figures"
HZ = V2.parent.parent / "0. dataset" / "gis" / "gempa bumi" / "peta_hazard_pu_2010"
SRC_PDF, SRC_PNG = HZ / "sumber" / "peta_gempa_indonesia_2010.pdf", HZ / "sumber" / "gambar3-000.png"
log = K.get_log("q12_peta_hazard_pu2010")

FRAME_RGB = (0, 38, 115)
FILL_PX, NEAR_PX = 4, 10
KM_PX = 2.06   # one map pixel ~ 0.0186 deg ~ 2.06 km
# legend: class -> (RGB, lower g, upper g, label); colours read from the legend boxes, asserted in (3)
LEG = {1: ((225, 225, 225), 0.00, 0.05, "< 0.05 g"), 2: ((0, 197, 255), 0.05, 0.10, "0.05 - 0.1 g"),
       3: ((115, 223, 255), 0.10, 0.15, "0.1 - 0.15 g"), 4: ((190, 232, 255), 0.15, 0.20, "0.15 - 0.2 g"),
       5: ((163, 255, 115), 0.20, 0.25, "0.2 - 0.25 g"), 6: ((85, 255, 0), 0.25, 0.30, "0.25 - 0.3 g"),
       7: ((255, 255, 190), 0.30, 0.40, "0.3 - 0.4 g"), 8: ((255, 255, 0), 0.40, 0.50, "0.4 - 0.5 g"),
       9: ((255, 211, 127), 0.50, 0.60, "0.5 - 0.6 g"), 10: ((255, 167, 127), 0.60, np.inf, "> 0.6 g")}
LEG_BOX = {1: (1343, 310), 2: (1380, 310), 3: (1343, 465), 4: (1380, 465), 5: (1343, 620), 6: (1380, 620),
           7: (1343, 775), 8: (1380, 775), 9: (1343, 930), 10: (1380, 930)}   # (row, col) of each legend box centre
THR = [0.20, 0.25, 0.30, 0.40]
LOD = {k: v[1] for k, v in LEG.items()}
HID = {k: v[2] for k, v in LEG.items()}
CEK = []


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(TAB / "q12_cek.csv", index=False)
    assert lolos, nama


def runs(mask):
    out, s = [], None
    for i, v in enumerate(mask):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s + i - 1) / 2)
            s = None
    return out


# ═════ (1) source ═══════════════════════════════════════════════════════════════════════════════════════════════
log.info(f"PDF sha256 {sha(SRC_PDF)}; PNG sha256 {sha(SRC_PNG)}")
IM = cv2.imread(str(SRC_PNG))[:, :, ::-1].astype(np.int16)
H, W, _ = IM.shape
cek("ukuran gambar", f"{W}x{H}", (W, H) == (2788, 1633))

# ═════ (2) georeference ═════════════════════════════════════════════════════════════════════════════════════════
fb = (np.abs(IM - np.array(FRAME_RGB)).sum(2) < 40)
fr = np.where(fb.sum(1) > 1200)[0]
fc = np.where(fb.sum(0) > 500)[0]
top, bot, lef, rig = fr.min(), fr.max(), fc.min(), fc.max()
log.info(f"blue frame rows {top}..{bot}, cols {lef}..{rig}")
dark = IM.sum(2) < 150
tb = [x for x in runs(dark[bot + 4:bot + 10, :].sum(0) >= 4) if lef < x < rig]
tt = [x for x in runs(dark[top - 10:top - 4, :].sum(0) >= 4) if lef < x < rig]
tl = [y for y in runs(dark[:, lef - 10:lef - 4].sum(1) >= 4) if top < y < bot]
tr = [y for y in runs(dark[:, rig + 4:rig + 10].sum(1) >= 4) if top < y < bot]
cek("tick bujur (bawah=atas)", f"{len(tb)} / {len(tt)}", len(tb) == 10 and np.allclose(tb, tt, atol=1))
cek("tick lintang (kiri=kanan)", f"{len(tl)} / {len(tr)}", len(tl) == 4 and np.allclose(tl, tr, atol=1))
LONS, LATS = np.arange(95, 141, 5), np.array([5, 0, -5, -10])
bx, ax_ = np.polyfit(tb, LONS, 1)            # lon = ax_ + bx * col  (col = pixel centre index)
by, ay = np.polyfit(tl, LATS, 1)             # lat = ay + by * row
res_lon = LONS - (ax_ + bx * np.array(tb))
res_lat = LATS - (ay + by * np.array(tl))
geo = pd.DataFrame([dict(sumbu="bujur", deg_per_px=bx, px_per_deg=1 / bx, intersep=ax_,
                         resid_maks_deg=np.abs(res_lon).max(), resid_maks_km=np.abs(res_lon).max() * 111.32),
                    dict(sumbu="lintang", deg_per_px=by, px_per_deg=1 / by, intersep=ay,
                         resid_maks_deg=np.abs(res_lat).max(), resid_maks_km=np.abs(res_lat).max() * 110.6)])
geo.to_csv(TAB / "q12_georef.csv", index=False)
log.info("georeference\n" + geo.to_string(index=False))
cek("skala sama di kedua sumbu (plate carree)", f"{1 / bx:.3f} vs {-1 / by:.3f} px/deg", abs(1 / bx + 1 / by) < 0.5)
cek("residu tick < 1 px (rasterisasi tick 1 px)", f"{max(np.abs(res_lon).max() / bx, np.abs(res_lat).max() / -by):.3f} px",
    max(np.abs(res_lon).max() / bx, np.abs(res_lat).max() / -by) < 1.0)
TR = Affine(bx, 0, ax_ - bx / 2, 0, by, ay - by / 2)   # pixel (col,row) corner -> lon/lat

# ═════ (3) classes ══════════════════════════════════════════════════════════════════════════════════════════════
legtab = []
for k, (rgb, lo, hi, lab) in LEG.items():
    r, c = LEG_BOX[k]
    got = tuple(int(v) for v in IM[r, c])
    legtab.append(dict(kelas=k, label=lab, pga_bawah=lo, pga_atas=hi, rgb=str(rgb), rgb_kotak=str(got)))
    cek(f"warna legenda kelas {k}", f"{got}", got == rgb, lab)
pd.DataFrame(legtab).to_csv(TAB / "q12_legenda.csv", index=False)

inside = np.zeros((H, W), bool)
inside[top + 3:bot - 2, lef + 3:rig - 2] = True
RAW = np.zeros((H, W), np.uint8)
for k, (rgb, *_ ) in LEG.items():
    RAW[(IM == np.array(rgb)).all(2) & inside] = k
white = (IM >= 245).all(2)
noise = inside & (RAW == 0) & ~white
dist, (ii, jj) = ndimage.distance_transform_edt(RAW == 0, return_indices=True)
CLN = RAW.copy()
fill = noise & (dist <= FILL_PX)
CLN[fill] = RAW[ii[fill], jj[fill]]
n_in = int(inside.sum())
log.info(f"inside frame {n_in:,} px: legend colour {(RAW > 0).sum():,}, white {int((white & inside).sum()):,}, "
         f"other {int(noise.sum()):,} (filled {int(fill.sum()):,})")
prof = dict(crs="EPSG:4326", transform=TR, width=W, height=H, count=1, dtype="uint8", nodata=0,
            driver="GTiff", compress="deflate")
for nm, arr in (("pga_10pct50th_kelas_mentah.tif", RAW), ("pga_10pct50th_kelas.tif", CLN)):
    with rasterio.open(HZ / nm, "w", **prof) as dst:
        dst.write(arr, 1)
        dst.update_tags(1, **{f"kelas_{k}": v[3] for k, v in LEG.items()},
                        sumber="Peta Hazard Gempa Indonesia 2010, Kementerian PU, Gambar 3 (PDF hlm 14)",
                        level="PGA batuan dasar SB, 10% dalam 50 tahun (500 tahun)")
    log.info(f"written {nm}")

# ═════ (4) villages ═════════════════════════════════════════════════════════════════════════════════════════════
D = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg")
T = pd.read_parquet(CLEAN / "q02_titik_desa_2011.parquet")
log.info(f"q02 polygons {len(D):,}, points {len(T):,}")
D = D.reset_index(drop=True)
ID = rasterize(((g, i + 1) for i, g in enumerate(D.geometry)), out_shape=(H, W), transform=TR, fill=0,
               dtype="int32", all_touched=False)
m = (ID > 0) & (CLN > 0)
cnt = pd.DataFrame({"pid": ID[m] - 1, "k": CLN[m]}).value_counts().rename("n").reset_index()
cnt = cnt.sort_values(["pid", "n", "k"], ascending=[True, False, False])
maj = cnt.drop_duplicates("pid").set_index("pid")
npx = cnt.groupby("pid").n.sum()
kmax = cnt.groupby("pid").k.max()
V = pd.DataFrame({"code2011": D.code2011})
V["hz_kelas"] = maj.k.reindex(V.index)
V["hz_kelas_max"] = kmax.reindex(V.index)
V["hz_n_px"] = npx.reindex(V.index).fillna(0).astype(int)
V["hz_metode"] = pd.Series(np.where(V.hz_kelas.notna(), "mayoritas", None), dtype="object")
V = V.drop_duplicates("code2011")
V = T[["code2011", "lon", "lat", "geo_src"]].merge(V, on="code2011", how="left")
need = V.hz_kelas.isna() & V.lon.notna()
col = np.floor((V.loc[need, "lon"].to_numpy() - TR.c) / TR.a).astype(int)
row = np.floor((V.loc[need, "lat"].to_numpy() - TR.f) / TR.e).astype(int)
ok = (col >= 0) & (col < W) & (row >= 0) & (row < H)
kpt = np.zeros(need.sum(), np.uint8)
dpt = np.full(need.sum(), np.inf)
kpt[ok] = CLN[row[ok], col[ok]]
dpt[ok] = dist[row[ok], col[ok]]
knear = np.zeros(need.sum(), np.uint8)
knear[ok] = RAW[ii[row[ok], col[ok]], jj[row[ok], col[ok]]]
idx = V.index[need]
pt = kpt > 0
V.loc[idx[pt], "hz_kelas"] = kpt[pt].astype(float)
V.loc[idx[pt], "hz_metode"] = "titik"
V["hz_jarak_km"] = np.where(V.hz_kelas.notna(), 0.0, np.nan)
V.loc[idx[pt], "hz_jarak_km"] = 0.0
nr = ~pt & (dpt <= NEAR_PX)
V.loc[idx[nr], "hz_kelas"] = knear[nr].astype(float)
V.loc[idx[nr], "hz_metode"] = "terdekat"
V.loc[idx[nr], "hz_jarak_km"] = dpt[nr] * KM_PX
V["hz_kelas"] = pd.to_numeric(V.hz_kelas).astype("Int64")
V.loc[V.hz_metode.isin(["titik", "terdekat"]), "hz_kelas_max"] = V.hz_kelas
V["hz_kelas_max"] = pd.to_numeric(V.hz_kelas_max).astype("Int64")
V["hz_pga_bawah"] = V.hz_kelas.astype(float).map(LOD)
V["hz_pga_atas"] = V.hz_kelas.astype(float).map(HID)
sb = V.groupby("hz_metode", dropna=False).size().rename("desa").reset_index()
log.info("village method\n" + sb.to_string(index=False))
sd = V.hz_kelas.value_counts(dropna=False).sort_index().rename("desa").reset_index()
sd["label"] = sd.hz_kelas.map(lambda k: LEG[k][3] if pd.notna(k) else "kosong")
sd.to_csv(TAB / "q12_sebaran_desa.csv", index=False)
log.info("villages by class\n" + sd.to_string(index=False))
loc_ = V.lon.notna()
log.info(f"villages without any location (also KRB-missing in q03): {int((~loc_).sum()):,}")
log.info("nearest-pixel distance (km), method terdekat\n" + V.loc[V.hz_metode == "terdekat", "hz_jarak_km"].describe().to_string())
cek("desa berlokasi tanpa kelas < 5%", f"{V.loc[loc_, 'hz_kelas'].isna().mean():.4f} ({int(V.loc[loc_, 'hz_kelas'].isna().sum()):,})",
    V.loc[loc_, "hz_kelas"].isna().mean() < 0.05)
V.drop(columns=["lon", "lat"]).to_parquet(CLEAN / "q12_hazard_pu2010_desa.parquet", index=False)

# ═════ (6a) georeference checks with village data ═══════════════════════════════════════════════════════════════
P = V[V.geo_src.astype(str).str.contains("poly", case=False, na=False) | (V.hz_metode == "mayoritas")]
col = np.clip(np.floor((P.lon.to_numpy() - TR.c) / TR.a).astype(int), 0, W - 1)
row = np.clip(np.floor((P.lat.to_numpy() - TR.f) / TR.e).astype(int), 0, H - 1)
on = CLN[row, col] > 0
dkm = dist[row, col] * (-TR.e) * 110.6
log.info(f"village points with polygon: {len(P):,}; on a classified pixel {on.mean():.4f}; off-pixel distance "
         f"median {np.median(dkm[~on]):.2f} km, p95 {np.percentile(dkm[~on], 95):.2f} km")
land_bps = rasterize(((g, 1) for g in D.geometry), out_shape=(H, W), transform=TR, fill=0, dtype="uint8") > 0
land_map = (CLN > 0)
sh = []
for dy in range(-6, 7):
    for dx in range(-6, 7):
        b = np.roll(np.roll(land_bps, dy, 0), dx, 1)
        sh.append(dict(geser_baris=dy, geser_kolom=dx, iou=(b & land_map).sum() / (b | land_map).sum()))
sh = pd.DataFrame(sh).sort_values("iou", ascending=False)
best = sh.iloc[0]
log.info(f"land-mask IoU at (0,0) {sh.query('geser_baris==0 & geser_kolom==0').iou.iloc[0]:.4f}; best "
         f"{best.iou:.4f} at rows {int(best.geser_baris)}, cols {int(best.geser_kolom)}")
cek("geser terbaik <= 1 px", f"({int(best.geser_baris)}, {int(best.geser_kolom)})",
    abs(best.geser_baris) <= 1 and abs(best.geser_kolom) <= 1)
sh.head(10).to_csv(TAB / "q12_georef_geser.csv", index=False)

# ═════ (5) units ═══════════════════════════════════════════════════════════════════════════════════════════════
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet")
XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet")
AT = pd.read_parquet(CLEAN / "q03_atribut_desa_2011.parquet")
mem = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
mem = mem.merge(V[["code2011", "hz_kelas"]], on="code2011", how="left")
mem = mem.merge(AT[["code2011", "krb_maj"]], on="code2011", how="left")
mem["lo"] = mem.hz_kelas.astype(float).map(LOD)
hz = mem.dropna(subset=["lo"]).groupby("unit11_id").agg(
    hz_n_kelas=("lo", "size"), hz_kelas_med=("hz_kelas", "median"), hz_kelas_max=("hz_kelas", "max"),
    **{f"hz_n_ge{int(c * 100):03d}": ("lo", (lambda s, c=c: (s >= c - 1e-9).sum())) for c in THR})
kr = mem.assign(kb=mem.krb_maj.astype("Float64").astype(float)).dropna(subset=["kb"]).groupby("unit11_id").agg(
    n_kelas=("kb", "size"), n4=("kb", lambda s: (s == 4).sum()), n34=("kb", lambda s: (s >= 3).sum()))
U = SAT[["unit11_id", "balanced", "prov"]].merge(hz, on="unit11_id", how="left").merge(kr, on="unit11_id", how="left")
for c in THR:
    t = f"{int(c * 100):03d}"
    U[f"hz_ge{t}"] = np.where(U.hz_n_kelas > 0, (U[f"hz_n_ge{t}"] >= U.hz_n_kelas / 2).astype(float), np.nan)
U["krb_tinggi"] = np.where(U.n_kelas > 0, (U.n4 >= U.n_kelas / 2).astype(float), np.nan)
U["krb_st"] = np.where(U.n_kelas > 0, (U.n34 >= U.n_kelas / 2).astype(float), np.nan)
cek("satuan KRB tinggi seimbang = q06/q11 (18.819)", int(((U.balanced == 1) & (U.krb_tinggi == 1)).sum()),
    int(((U.balanced == 1) & (U.krb_tinggi == 1)).sum()) == 18819)
keep = ["unit11_id", "hz_n_kelas", "hz_kelas_med", "hz_kelas_max"] + [f"hz_ge{int(c * 100):03d}" for c in THR]
U[keep].to_parquet(CLEAN / "q12_hazard_pu2010_satuan.parquet", index=False)
B = U[U.balanced == 1]
rows = []
for c in THR:
    f = f"hz_ge{int(c * 100):03d}"
    rows.append(dict(ambang_g=c, satuan_seimbang_ya=int((B[f] == 1).sum()), tidak=int((B[f] == 0).sum()),
                     kosong=int(B[f].isna().sum())))
rows.append(dict(ambang_g="KRB tinggi (4)", satuan_seimbang_ya=int((B.krb_tinggi == 1).sum()),
                 tidak=int((B.krb_tinggi == 0).sum()), kosong=int(B.krb_tinggi.isna().sum())))
rows.append(dict(ambang_g="KRB sedang-tinggi (3-4)", satuan_seimbang_ya=int((B.krb_st == 1).sum()),
                 tidak=int((B.krb_st == 0).sum()), kosong=int(B.krb_st.isna().sum())))
pd.DataFrame(rows).to_csv(TAB / "q12_satuan.csv", index=False)
log.info("balanced units by rule\n" + pd.DataFrame(rows).to_string(index=False))
sil = []
for c in THR:
    f = f"hz_ge{int(c * 100):03d}"
    for krb in ("krb_tinggi", "krb_st"):
        ct = pd.crosstab(B[krb].fillna(-1), B[f].fillna(-1))
        for a in ct.index:
            for b in ct.columns:
                sil.append(dict(ambang_g=c, krb=krb, krb_nilai=a, hz_nilai=b, satuan=int(ct.loc[a, b])))
S = pd.DataFrame(sil)
S.to_csv(TAB / "q12_silang_krb.csv", index=False)
both = mem.dropna(subset=["hz_kelas", "krb_maj"])
rho = both[["hz_kelas", "krb_maj"]].astype(float).corr(method="spearman").iloc[0, 1]
log.info(f"village-level Spearman(hazard class, KRB class) = {rho:.3f} on {len(both):,} villages")
xt = pd.crosstab(both.krb_maj.astype(int), both.hz_kelas.astype(int))
log.info("villages: KRB class (rows) x hazard class (cols)\n" + xt.to_string())
xt.to_csv(TAB / "q12_desa_krb_x_hazard.csv")
pr = B.groupby("prov").agg(krb_tinggi=("krb_tinggi", "sum"), hz_ge025=("hz_ge025", "sum"),
                           hz_ge040=("hz_ge040", "sum")).astype(int)
pr.to_csv(TAB / "q12_satuan_per_provinsi.csv")

# ═════ (6b) figures ═════════════════════════════════════════════════════════════════════════════════════════════
PAL = np.zeros((11, 3), np.uint8)
for k, (rgb, *_ ) in LEG.items():
    PAL[k] = rgb
rec = PAL[CLN]
rec[CLN == 0] = 255
cont = cv2.Canny(land_bps.astype(np.uint8) * 255, 50, 150) > 0
ov = rec.copy()
ov[cont] = (0, 0, 0)
cv2.imwrite(str(FIG / "q12_peta_rekonstruksi.png"), ov[top:bot, lef:rig, ::-1])
for nm, (r0, r1, c0, c1) in {"sulawesi": (440, 900, 1440, 1900), "sumatra": (300, 900, 300, 1100)}.items():
    a = IM[r0:r1, c0:c1].astype(np.uint8)
    b = ov[r0:r1, c0:c1]
    cv2.imwrite(str(FIG / f"q12_banding_{nm}.png"), np.hstack([a, np.full((r1 - r0, 8, 3), 255, np.uint8), b])[:, :, ::-1])
log.info("figures written")
log.info("# q12 done")
