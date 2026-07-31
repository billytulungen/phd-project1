"""
zz_fable2a_wald_units_check.py  (READ-ONLY diagnostic, fable2a audit)
For the 6 suspect 'linear' PGA rasters (max>150), decide the true unit by comparing
Wald-1999 MMI computed from the PGA raster against the event's own mmi_mean.flt,
pixel-by-pixel (same grid), under two hypotheses:
  H_pctg : raster is %g   -> cm/s2 = v * 9.80665   (current code's assumption)
  H_cmss : raster is cm/s2 -> cm/s2 = v
Wald: MMI = 3.66 log10(PGA_cmss) - 1.66 (valid roughly MMI V-VIII).
Also run the same check on 3 non-suspect linear rasters as control.
"""
import numpy as np
import rasterio

BASE = ("/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure")

SUSPECT = [
    "2000an/2009/usp000gtnc",
    "2010an/2012/official20120411083836720_20",
    "2010an/2012/usp000jdar",
    "2010an/2012/usp000jhjb",
    "2010an/2013/usb000kdb4",
    "2010an/2016/us10004u1y",
]
CONTROL = [
    "2010an/2018/us1000ce2h",
    "2010an/2014/usb000m4u9",
    "2010an/2017/us10007p3f",
]

def check(rel):
    ev = rel.split("/")[-1]
    with rasterio.open(f"{BASE}/{rel}/pga_mean.flt") as s1, \
         rasterio.open(f"{BASE}/{rel}/mmi_mean.flt") as s2:
        pga = s1.read(1)
        mmi = s2.read(1)
        same_grid = (s1.shape == s2.shape and s1.bounds == s2.bounds)
    if not same_grid:
        print(f"{ev}: grids differ, skip")
        return
    nd_mask = np.isfinite(pga) & np.isfinite(mmi) & (pga != 999.0) & (mmi != 999.0) & (pga > 0)
    sel = nd_mask & (mmi >= 5) & (mmi <= 8)
    if sel.sum() < 50:
        sel = nd_mask & (mmi >= 4)
    p = pga[sel]
    m = mmi[sel]
    mmi_pctg = 3.66 * np.log10(p * 9.80665) - 1.66
    mmi_cmss = 3.66 * np.log10(p) - 1.66
    print(f"{ev:<34} n={sel.sum():>8}  "
          f"bias(%g)={np.mean(mmi_pctg - m):+6.2f}  "
          f"bias(cm/s2)={np.mean(mmi_cmss - m):+6.2f}  "
          f"MAD(%g)={np.mean(np.abs(mmi_pctg-m)):5.2f}  MAD(cm/s2)={np.mean(np.abs(mmi_cmss-m)):5.2f}")

print("=== SUSPECT rasters (max>150) ===")
for r in SUSPECT:
    check(r)
print("\n=== CONTROL rasters (plausible %g) ===")
for r in CONTROL:
    check(r)
