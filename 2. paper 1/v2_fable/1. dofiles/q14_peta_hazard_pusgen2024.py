"""
q14_peta_hazard_pusgen2024.py  (v2_fable; deviation D130, logged BEFORE this code; DATA + DESCRIPTIVE, no conflict outcome)
-----------------------------
Third hazard map for the comparison of D128-D129: PuSGeN 2024 (Peta Sumber dan Bahaya Gempa Indonesia Tahun 2024,
PuSGeN / Kementerian PU, signed 10 Dec 2024; catalogue to 2022), Figure L6.6 (PDF page 650): PGA on bedrock S_BC,
10% probability of exceedance in 50 years (475-year return period), the same level as Figure 3 of PU 2010 (q12).
PuSGeN 2024 uses data after 2011, so it is NOT predetermined: it serves as a benchmark of a bedrock map that carries
post-2011 knowledge and no site amplification.

Digitising
 - Source: embedded JPEG (pdfimages -j, 1693 x 740 px, 200 dpi); no watermark in the raster (the watermark is a
   separate PDF layer).
 - Georeference: tick marks left/right (6 N .. 12 S, every 2 deg) and bottom (96 .. 142 E, every 2 deg); linear fits.
 - Classes: 19 legend boxes sampled (median RGB of each box centre); every map pixel is classified to the nearest
   legend colour in CIE Lab if Delta E < DE_MAX, then a 5 x 5 majority filter over classified pixels removes JPEG
   ringing (grey class 1 kept only in areas >= OPEN_PX wide: graticule, hatching and blurred lines are grey too);
   pixels still unclassified and not white take the nearest classified pixel within FILL_PX.
   Harmonised class (hz10): classes below 0.6 g have the same bounds and colours as PU 2010 (1..9); >= 0.6 g -> 10.
 - Villages and units as in q12: majority over pixel centres in the 2011 polygon; point; nearest <= NEAR_PX.

Comparisons (village level as in q13; units balanced, q06 majority rule)
 (a) cross-tabs PU 2010 x PuSGeN 2024 x KRB; Spearman; units by threshold; by province.
 (b) soil: 1{PuSGeN >= 0.4 g} on NEHRP site class with PU 2010 class FE (+ province FE). A bedrock map should not
     respond to soil; KRB did (q13).
 (c) pre/post: shaking (ShakeMap q04a; count MMI >= VI, sum max(0, MMI - 5)), 2000-2010 vs 2011-2024-05, divided
     by the mean, on 1{PuSGeN >= 0.4 g} with PU 2010 class FE + province FE; and on 1{KRB = 4} with PU 2010 class FE
     + PuSGeN 2024 class FE + province FE. R^2 of shaking on each map's class FE alone.
SEs clustered by 2011 kabupaten (CR1), descriptive only (few events).

Output: 0. dataset/gis/gempa bumi/peta_hazard_pusgen_2024/pga_10pct50th_kelas{,_mentah}.tif
        4. cleandata/q14_hazard_pusgen2024_{desa,satuan}.parquet
        5. output/tables/q14_{georef,legenda,cek,sebaran_desa,silang_desa,satuan,provinsi,tanah,prapasca,r2}.csv
        5. output/figures/q14_{peta_rekonstruksi,banding_sulawesi}.png;  2. log/q14_peta_hazard_pusgen2024.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q14_peta_hazard_pusgen2024.py"
"""
import hashlib
import sys
from pathlib import Path

import rasterio  # noqa: I001  (before pyogrio/fiona: GDAL conflict otherwise segfaults, see q11)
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
HZ = V2.parent.parent / "0. dataset" / "gis" / "gempa bumi" / "peta_hazard_pusgen_2024"
SRC_PDF, SRC_IMG = HZ / "sumber" / "BUKU_PETA_SUMBER_DAN_BAHAYA_GEMPA_2024.pdf", HZ / "sumber" / "l6_6-000.jpg"
log = K.get_log("q14_peta_hazard_pusgen2024")

DE_MAX, FILL_PX, NEAR_PX, MODE_K, OPEN_PX = 14.0, 3, 6, 5, 6
BOUNDS = [0.01, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.20, 1.50, 2.00,
          2.50, 3.00, 4.00]
NCL = len(BOUNDS) - 1                       # 19 classes
LEG_X0, LEG_W, LEG_Y = 67, 32.68, (672, 685)  # legend bar: first box left edge, box width, rows sampled
LEG_AREA = (630, 700, 55, 700)              # rows, cols of the legend and its labels (excluded from the map)
TITLE_AREA = (545, 580, 60, 330)            # "Hazard PGA 10% in 50y (g)"
THR = [0.20, 0.25, 0.30, 0.40]
LO19 = {k + 1: BOUNDS[k] for k in range(NCL)}
LO10 = {k: v for k, v in {1: 0.0, 2: 0.05, 3: 0.10, 4: 0.15, 5: 0.20, 6: 0.25, 7: 0.30, 8: 0.40, 9: 0.50,
                          10: 0.60}.items()}
VS_CUTS, VS_LAB = [-np.inf, 180, 360, 760, np.inf], ["E <180", "D 180-360", "C 360-760", "B >=760"]
PRE = (pd.Timestamp("2000-01-01", tz="UTC"), pd.Timestamp("2011-01-01", tz="UTC"))
POST = (pd.Timestamp("2011-01-01", tz="UTC"), pd.Timestamp("2024-05-02", tz="UTC"))
CEK = []


def sha(p: Path) -> str:
    """sha256 of a file."""
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cek(nama: str, nilai, lolos: bool, ket: str = "") -> None:
    """Record and assert a check."""
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(TAB / "q14_cek.csv", index=False)
    assert lolos, nama


def runs(mask: np.ndarray) -> list:
    """Centres of runs of True."""
    out, s = [], None
    for i, v in enumerate(mask):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s + i - 1) / 2)
            s = None
    return out


def dummies(s: pd.Series, prefix: str, drop: str | None = None) -> pd.DataFrame:
    """Dummy columns, dropping the given (or first) level."""
    d = pd.get_dummies(s.astype(str), prefix=prefix, dtype=float)
    return d.drop(columns=[f"{prefix}_{drop}" if drop is not None else d.columns[0]])


def ols_cl(y: np.ndarray, X: pd.DataFrame, cl: np.ndarray) -> tuple[pd.Series, pd.Series, float]:
    """OLS with constant, CR1 cluster-robust SE; returns (b, se, R2)."""
    Xm = np.column_stack([np.ones(len(y)), X.to_numpy(float)])
    names = ["const"] + list(X.columns)
    XtX_inv = np.linalg.pinv(Xm.T @ Xm)
    b = XtX_inv @ Xm.T @ y
    u = y - Xm @ b
    S = pd.DataFrame(Xm * u[:, None]).groupby(cl).sum().to_numpy()
    n, k, g = len(y), Xm.shape[1], len(np.unique(cl))
    V = XtX_inv @ (S.T @ S) @ XtX_inv * (g / (g - 1)) * ((n - 1) / (n - k))
    return pd.Series(b, names), pd.Series(np.sqrt(np.diag(V)), names), 1 - (u @ u) / ((y - y.mean()) @ (y - y.mean()))


def r2_only(y: np.ndarray, X: pd.DataFrame) -> float:
    """R^2 of OLS with constant."""
    Xm = np.column_stack([np.ones(len(y)), X.to_numpy(float)])
    b, *_ = np.linalg.lstsq(Xm, y, rcond=None)
    u = y - Xm @ b
    return 1 - (u @ u) / ((y - y.mean()) @ (y - y.mean()))


# ═════ (1) source and georeference ══════════════════════════════════════════════════════════════════════════════
log.info(f"PDF sha256 {sha(SRC_PDF)}; JPEG sha256 {sha(SRC_IMG)}")
IM = cv2.imread(str(SRC_IMG))[:, :, ::-1].astype(np.int16)
H, W, _ = IM.shape
cek("ukuran gambar", f"{W}x{H}", (W, H) == (1693, 740))
dark = IM.sum(2) < 250
tl = runs(dark[:, 40:47].sum(1) >= 6)
tr = runs(dark[:, 1666:1675].sum(1) >= 8)
tb = runs(dark[696:705, :].sum(0) >= 7)
LATS, LONS = np.arange(6, -13, -2), np.arange(96, 143, 2)
cek("tick lintang kiri=kanan (10)", f"{len(tl)}/{len(tr)}", len(tl) == 10 and np.allclose(tl, tr, atol=1))
cek("tick bujur bawah (24)", len(tb), len(tb) == 24)
bx, ax_ = np.polyfit(tb, LONS, 1)
by, ay = np.polyfit(tl, LATS, 1)
res = max(np.abs(LONS - (ax_ + bx * np.array(tb))).max() / bx, np.abs(LATS - (ay + by * np.array(tl))).max() / -by)
geo = pd.DataFrame([dict(sumbu="bujur", px_per_deg=1 / bx, intersep=ax_), dict(sumbu="lintang", px_per_deg=1 / by,
                                                                             intersep=ay)])
geo["resid_maks_px"] = res
geo.to_csv(TAB / "q14_georef.csv", index=False)
log.info("georeference\n" + geo.to_string(index=False))
cek("skala sama kedua sumbu", f"{1 / bx:.3f} vs {-1 / by:.3f}", abs(1 / bx + 1 / by) < 0.3)
cek("residu tick < 1 px", f"{res:.3f}", res < 1)
TR = Affine(bx, 0, ax_ - bx / 2, 0, by, ay - by / 2)
KM_PX = bx * 111.32

# ═════ (2) classes ══════════════════════════════════════════════════════════════════════════════════════════════
lab = cv2.cvtColor(IM.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
lab[:, :, 0] *= 100 / 255
lab[:, :, 1:] -= 128
legrgb, leglab = [], []
for k in range(NCL):
    c0 = int(round(LEG_X0 + (k + 0.5) * LEG_W))
    patch = IM[LEG_Y[0]:LEG_Y[1], c0 - 8:c0 + 8].reshape(-1, 3)
    legrgb.append(np.median(patch, 0))
    leglab.append(np.median(lab[LEG_Y[0]:LEG_Y[1], c0 - 8:c0 + 8].reshape(-1, 3), 0))
legrgb, leglab = np.array(legrgb), np.array(leglab)
dl = np.sqrt(((leglab[:, None, :] - leglab[None, :, :]) ** 2).sum(2)) + np.eye(NCL) * 1e9
pd.DataFrame(dict(kelas=range(1, NCL + 1), pga_bawah=BOUNDS[:-1], pga_atas=BOUNDS[1:],
                  rgb=[str(tuple(int(v) for v in r)) for r in legrgb], dE_tetangga_min=dl.min(1).round(1))
             ).to_csv(TAB / "q14_legenda.csv", index=False)
log.info(f"legend: min Delta E between two legend colours {dl.min():.1f} (classes "
         f"{np.unravel_index(dl.argmin(), dl.shape)[0] + 1} and {np.unravel_index(dl.argmin(), dl.shape)[1] + 1})")
dh = dl.copy()
dh[9:, 9:] = 1e9                     # pairs both >= 0.6 g are merged in the harmonised class: not needed
cek("warna legenda terpisah untuk kelas harmonis (Delta E min > DE_MAX)", f"{dh.min():.1f}", dh.min() > DE_MAX)

fb = np.abs(IM - np.array([0, 0, 0])).sum(2) < 250
inside = np.zeros((H, W), bool)
inside[20:690, 54:1659] = True
inside[LEG_AREA[0]:LEG_AREA[1], LEG_AREA[2]:LEG_AREA[3]] = False
inside[TITLE_AREA[0]:TITLE_AREA[1], TITLE_AREA[2]:TITLE_AREA[3]] = False
de = np.sqrt(((lab[:, :, None, :] - leglab[None, None, :, :]) ** 2).sum(3))
kmin, dmin = de.argmin(2) + 1, de.min(2)
white = (IM >= 240).all(2)
RAW = np.where(inside & (dmin < DE_MAX) & ~white, kmin, 0).astype(np.uint8)
# grey (class 1, 0.01-0.05 g) is achromatic like the graticule, hatching, labels and JPEG-blurred black lines:
# keep it only where it forms an area at least OPEN_PX wide (morphological opening removes thin lines)
g1 = (RAW == 1).astype(np.uint8)
g1o = cv2.morphologyEx(g1, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (OPEN_PX, OPEN_PX)))
log.info(f"grey pixels {int(g1.sum()):,}; kept after opening {int(g1o.sum()):,}")
RAW[(g1 == 1) & (g1o == 0)] = 0
votes = np.stack([cv2.blur((RAW == k).astype(np.float32), (MODE_K, MODE_K)) for k in range(1, NCL + 1)])
MOD = np.where((RAW > 0) | (inside & ~white & (votes.max(0) > 0.5)), votes.argmax(0) + 1, 0).astype(np.uint8)
MOD[votes.max(0) == 0] = 0
dist, (ii, jj) = ndimage.distance_transform_edt(MOD == 0, return_indices=True)
CLN = MOD.copy()
fill = inside & (MOD == 0) & ~white & (dist <= FILL_PX)
CLN[fill] = MOD[ii[fill], jj[fill]]
dist, (ii, jj) = ndimage.distance_transform_edt(CLN == 0, return_indices=True)
log.info(f"inside {int(inside.sum()):,} px: classified raw {(RAW > 0).sum():,}, after mode {(MOD > 0).sum():,}, "
         f"after fill {(CLN > 0).sum():,}; white {int((white & inside).sum()):,}")
prof = dict(crs="EPSG:4326", transform=TR, width=W, height=H, count=1, dtype="uint8", nodata=0, driver="GTiff",
            compress="deflate")
for nm, arr in (("pga_10pct50th_kelas_mentah.tif", RAW), ("pga_10pct50th_kelas.tif", CLN)):
    with rasterio.open(HZ / nm, "w", **prof) as dst:
        dst.write(arr, 1)
        dst.update_tags(1, **{f"kelas_{k + 1}": f"{BOUNDS[k]}-{BOUNDS[k + 1]} g" for k in range(NCL)},
                        sumber="PuSGeN 2024, Gambar L6.6 (PDF hlm 650)", level="PGA S_BC, 10% dalam 50 tahun (475 th)")
    log.info(f"written {nm}")

# ═════ (3) villages and units ═══════════════════════════════════════════════════════════════════════════════════
D = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg").reset_index(drop=True)
T = pd.read_parquet(CLEAN / "q02_titik_desa_2011.parquet")
ID = rasterize(((g, i + 1) for i, g in enumerate(D.geometry)), out_shape=(H, W), transform=TR, fill=0, dtype="int32")
m = (ID > 0) & (CLN > 0)
cnt = pd.DataFrame({"pid": ID[m] - 1, "k": CLN[m]}).value_counts().rename("n").reset_index()
maj = cnt.sort_values(["pid", "n", "k"], ascending=[True, False, False]).drop_duplicates("pid").set_index("pid")
V = pd.DataFrame({"code2011": D.code2011.astype(str)})
V["ps_kelas"] = maj.k.reindex(V.index).astype(float)
V["ps_metode"] = pd.Series(np.where(V.ps_kelas.notna(), "mayoritas", None), dtype="object")
V = V.drop_duplicates("code2011")
T["code2011"] = T.code2011.astype(str)
V = T[["code2011", "lon", "lat"]].merge(V, on="code2011", how="left")
need = V.ps_kelas.isna() & V.lon.notna()
col = np.floor((V.loc[need, "lon"].to_numpy() - TR.c) / TR.a).astype(int)
row = np.floor((V.loc[need, "lat"].to_numpy() - TR.f) / TR.e).astype(int)
ok = (col >= 0) & (col < W) & (row >= 0) & (row < H)
kpt, dpt, knr = np.zeros(need.sum()), np.full(need.sum(), np.inf), np.zeros(need.sum())
kpt[ok], dpt[ok] = CLN[row[ok], col[ok]], dist[row[ok], col[ok]]
knr[ok] = CLN[ii[row[ok], col[ok]], jj[row[ok], col[ok]]]
idx = V.index[need]
pt, nr = kpt > 0, (kpt == 0) & (dpt <= NEAR_PX)
V.loc[idx[pt], "ps_kelas"], V.loc[idx[pt], "ps_metode"] = kpt[pt], "titik"
V.loc[idx[nr], "ps_kelas"], V.loc[idx[nr], "ps_metode"] = knr[nr], "terdekat"
V["ps_kelas"] = V.ps_kelas.astype("Int64")
V["ps_kelas10"] = V.ps_kelas.clip(upper=10).astype("Int64")
V["ps_pga_bawah"] = V.ps_kelas.astype(float).map(LO19)
log.info("village method\n" + V.ps_metode.value_counts(dropna=False).to_string())
loc_ = V.lon.notna()
cek("desa berlokasi tanpa kelas < 5%", f"{V.loc[loc_, 'ps_kelas'].isna().mean():.4f}",
    V.loc[loc_, "ps_kelas"].isna().mean() < 0.05)
V.groupby("ps_kelas", dropna=False).size().rename("desa").to_csv(TAB / "q14_sebaran_desa.csv")
V.drop(columns=["lon", "lat"]).to_parquet(CLEAN / "q14_hazard_pusgen2024_desa.parquet", index=False)

# georeference check against the BPS 2011 coastline
land_bps = rasterize(((g, 1) for g in D.geometry), out_shape=(H, W), transform=TR, fill=0, dtype="uint8") > 0
land_map = CLN > 0
sh = []
for dy in range(-4, 5):
    for dx in range(-4, 5):
        b = np.roll(np.roll(land_bps, dy, 0), dx, 1)
        sh.append(dict(geser_baris=dy, geser_kolom=dx, iou=(b & land_map).sum() / (b | land_map).sum()))
sh = pd.DataFrame(sh).sort_values("iou", ascending=False)
log.info(f"land IoU at (0,0) {sh.query('geser_baris==0&geser_kolom==0').iou.iloc[0]:.4f}; best {sh.iou.iloc[0]:.4f} "
         f"at ({int(sh.geser_baris.iloc[0])},{int(sh.geser_kolom.iloc[0])})")
cek("geser terbaik <= 1 px", f"({int(sh.geser_baris.iloc[0])},{int(sh.geser_kolom.iloc[0])})",
    abs(sh.geser_baris.iloc[0]) <= 1 and abs(sh.geser_kolom.iloc[0]) <= 1)

AT = pd.read_parquet(CLEAN / "q03_atribut_desa_2011.parquet",
                     columns=["code2011", "lon", "prov2011", "kab2011", "krb_maj", "vs30"])
AT["code2011"] = AT.code2011.astype(str)
PU = pd.read_parquet(CLEAN / "q12_hazard_pu2010_desa.parquet", columns=["code2011", "hz_kelas"])
PU["code2011"] = PU.code2011.astype(str)
A = AT.merge(PU, on="code2011", how="left", validate="1:1").merge(V[["code2011", "ps_kelas", "ps_kelas10"]],
                                                                    on="code2011", how="left", validate="1:1")
A = A[A.lon.notna()].dropna(subset=["krb_maj", "hz_kelas", "ps_kelas"]).copy()   # all three maps needed
A["krb"], A["hz"], A["ps"] = A.krb_maj.astype(int), A.hz_kelas.astype(int), A.ps_kelas10.astype(int)
A["krb4"] = (A.krb == 4).astype(float)
A["ps040"] = (A.ps_kelas.astype(float).map(LO19) >= 0.40 - 1e-9).astype(float)
A["pu040"] = (A.hz.map(LO10) >= 0.40 - 1e-9).astype(float)
log.info(f"villages with all three maps: {len(A):,}")
sp = A[["hz", "ps", "krb"]].corr(method="spearman")
log.info("Spearman (villages)\n" + sp.round(3).to_string())
xt = pd.crosstab(A.hz, A.ps)
xt.to_csv(TAB / "q14_silang_desa.csv")
log.info("villages PU 2010 class (rows) x PuSGeN 2024 class (cols, >=0.6 g merged)\n" + xt.to_string())
log.info(f"PuSGeN higher than PU {(A.ps > A.hz).mean():.3f}, equal {(A.ps == A.hz).mean():.3f}, lower {(A.ps < A.hz).mean():.3f}")
sp.to_csv(TAB / "q14_spearman.csv")

SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "balanced", "prov"])
XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet")
mem = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
mem["code2011"] = mem.code2011.astype(str)
mem = mem.merge(V[["code2011", "ps_kelas"]], on="code2011", how="left")
mem["lo"] = mem.ps_kelas.astype(float).map(LO19)
g = mem.dropna(subset=["lo"]).groupby("unit11_id")
U = g.size().rename("ps_n_kelas").to_frame()
for c in THR:
    U[f"ps_ge{int(c * 100):03d}"] = (g.lo.apply(lambda s, c=c: (s >= c - 1e-9).sum()) >= U.ps_n_kelas / 2).astype(float)
U = U.reset_index()
U.to_parquet(CLEAN / "q14_hazard_pusgen2024_satuan.parquet", index=False)
PUu = pd.read_parquet(CLEAN / "q12_hazard_pu2010_satuan.parquet")
U = SAT.merge(U, on="unit11_id", how="left").merge(PUu, on="unit11_id", how="left")
mem2 = mem.merge(AT[["code2011", "krb_maj"]], on="code2011", how="left").dropna(subset=["krb_maj"])
kr = mem2.groupby("unit11_id").agg(n=("krb_maj", "size"), n4=("krb_maj", lambda s: (s == 4).sum()))
U = U.merge(((kr.n4 >= kr.n / 2).astype(float)).rename("krb_tinggi"), left_on="unit11_id", right_index=True, how="left")
B = U[U.balanced == 1]
cek("satuan KRB tinggi seimbang = 18.819", int((B.krb_tinggi == 1).sum()), int((B.krb_tinggi == 1).sum()) == 18819)
rows = []
for c in THR:
    t = f"{int(c * 100):03d}"
    rows.append(dict(ambang_g=c, pu2010=int((B[f"hz_ge{t}"] == 1).sum()), pusgen2024=int((B[f"ps_ge{t}"] == 1).sum()),
                     irisan_pu_pusgen=int(((B[f"hz_ge{t}"] == 1) & (B[f"ps_ge{t}"] == 1)).sum()),
                     irisan_krb_tinggi_pu=int(((B.krb_tinggi == 1) & (B[f"hz_ge{t}"] == 1)).sum()),
                     irisan_krb_tinggi_pusgen=int(((B.krb_tinggi == 1) & (B[f"ps_ge{t}"] == 1)).sum())))
R = pd.DataFrame(rows)
R["krb_tinggi"] = int((B.krb_tinggi == 1).sum())
R.to_csv(TAB / "q14_satuan.csv", index=False)
log.info("balanced units\n" + R.to_string(index=False))
pr = B.groupby("prov").agg(krb_tinggi=("krb_tinggi", "sum"), pu_ge025=("hz_ge025", "sum"), ps_ge025=("ps_ge025", "sum"),
                           pu_ge040=("hz_ge040", "sum"), ps_ge040=("ps_ge040", "sum")).astype(int)
pr.to_csv(TAB / "q14_provinsi.csv")
log.info("by province (top 14 by KRB tinggi)\n" + pr.sort_values("krb_tinggi", ascending=False).head(14).to_string())

# ═════ (4) soil and pre/post ════════════════════════════════════════════════════════════════════════════════════
T1 = A[np.isfinite(A.vs30) & (A.vs30 > 0)].copy()
T1["site"] = pd.cut(T1.vs30, VS_CUTS, labels=VS_LAB, right=False).astype(str)
rows = []
for yname in ("ps040", "krb4"):
    for fe in ("PU", "PU + provinsi"):
        X = pd.concat([dummies(T1.site, "site", "C 360-760"), dummies(T1.hz, "hz")]
                      + ([dummies(T1.prov2011, "prov")] if fe != "PU" else []), axis=1)
        b, se, r2 = ols_cl(T1[yname].to_numpy(float), X, T1.kab2011.to_numpy())
        for v in [c for c in X.columns if c.startswith("site_")]:
            rows.append(dict(luaran=yname, fe=fe, kelas_tanah=v[5:], koef=b[v], se=se[v], rata=T1[yname].mean(),
                             n=len(T1)))
R1 = pd.DataFrame(rows)
R1.to_csv(TAB / "q14_tanah.csv", index=False)
log.info("soil (ref C)\n" + R1.round(4).to_string(index=False))

SM = pd.read_parquet(CLEAN / "q04a_shakemap_desa_2011.parquet", columns=["time_utc", "code2011", "mmi_mean"])
SM["code2011"] = SM.code2011.astype(str)
SM = SM[SM.code2011.isin(A.code2011)]
SM["ge6"], SM["dose"] = (SM.mmi_mean >= 6).astype(float), np.maximum(0, SM.mmi_mean - 5)
SM["per"] = np.where(SM.time_utc < PRE[1], "pra", "pasca")
cek("q04a dalam 2000-01-01..2024-05-01", f"{SM.time_utc.min()} .. {SM.time_utc.max()}",
    SM.time_utc.min() >= PRE[0] and SM.time_utc.max() < POST[1])
agg = SM.groupby(["code2011", "per"])[["ge6", "dose"]].sum().unstack("per")
agg.columns = [f"{a}_{p}" for a, p in agg.columns]
A = A.merge(agg, left_on="code2011", right_index=True, how="left")
for c in ("ge6_pra", "ge6_pasca", "dose_pra", "dose_pasca"):
    A[c] = A[c].fillna(0.0)                       # outside every event grid: structural zero
specs = {"PuSGeN>=0,4 | PU + prov": ("ps040", [dummies(A.hz, "hz"), dummies(A.prov2011, "prov")]),
         "KRB=4 | PU + prov": ("krb4", [dummies(A.hz, "hz"), dummies(A.prov2011, "prov")]),
         "KRB=4 | PU + PuSGeN + prov": ("krb4", [dummies(A.hz, "hz"), dummies(A.ps, "ps"), dummies(A.prov2011, "prov")])}
rows = []
for nm, (x, fes) in specs.items():
    X = pd.concat([A[[x]]] + fes, axis=1)
    for out in ("ge6", "dose"):
        for per in ("pra", "pasca"):
            y = A[f"{out}_{per}"].to_numpy(float)
            b, se, _ = ols_cl(y / y.mean(), X, A.kab2011.to_numpy())
            rows.append(dict(spesifikasi=nm, luaran=out, periode=per, koef_relatif=b[x], se=se[x], n=len(A)))
R2 = pd.DataFrame(rows)
R2.to_csv(TAB / "q14_prapasca.csv", index=False)
log.info("pre/post (coefficient relative to the outcome mean)\n" + R2.round(4).to_string(index=False))
rows = []
for out in ("ge6", "dose"):
    for per in ("pra", "pasca"):
        y = A[f"{out}_{per}"].to_numpy(float)
        rows.append(dict(luaran=out, periode=per, r2_pu2010=r2_only(y, dummies(A.hz, "hz")),
                         r2_pusgen2024=r2_only(y, dummies(A.ps, "ps")), r2_krb=r2_only(y, dummies(A.krb, "krb"))))
R3 = pd.DataFrame(rows)
R3.to_csv(TAB / "q14_r2.csv", index=False)
log.info("R2 by map\n" + R3.round(4).to_string(index=False))

# ═════ (5) figures ══════════════════════════════════════════════════════════════════════════════════════════════
PAL = np.full((NCL + 1, 3), 255, np.uint8)
PAL[1:] = legrgb.astype(np.uint8)
ov = PAL[CLN]
ov[cv2.Canny(land_bps.astype(np.uint8) * 255, 50, 150) > 0] = (0, 0, 0)
cv2.imwrite(str(FIG / "q14_peta_rekonstruksi.png"), ov[20:690, 54:1659, ::-1])
r0, r1, c0, c1 = 230, 520, 880, 1180
cv2.imwrite(str(FIG / "q14_banding_sulawesi.png"),
            np.hstack([IM[r0:r1, c0:c1].astype(np.uint8), np.full((r1 - r0, 6, 3), 255, np.uint8), ov[r0:r1, c0:c1]])[:, :, ::-1])
log.info("# q14 done")
