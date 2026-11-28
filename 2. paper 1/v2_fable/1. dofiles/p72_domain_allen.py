"""
p72_domain_allen.py  (v2_fable; deviation D103, logged in log_deviasi_v3.md BEFORE this code; descriptive
measurement check, NO conflict data; 23 Nov 2026)
-------------------
Where the Allen, Wald & Worden (2012) Rhyp intensity prediction equation is used outside the range it was built for
(shallow active crustal quakes, depth below about 20 km, Mw 5.0-7.9, R below 300 km; J Seismol 16:409-433, pp. 411,
413, 430), and what the ComCat download box leaves out.
  1. Share of the Allen stock at each enumeration start (schedule v2) by validity group (M <= 7.9 and R <= 300;
     M > 7.9; M <= 7.9 and R > 300) and by depth class (<= 20, 20-70, 70-300, > 300 km).
  2. Check: the 2011 stock rebuilt here equals p62 z_V for 2011 (2011 start date is the same in both schedules).
  3. Correlation of the main stock with (a) a capped variant (M capped at 7.9, pairs with R > 300 km dropped) and
     (b) an expected-exceedance variant E[max(0, I - 5)], I ~ N(MMI_hat, sigma(R)), sigma = s1 + s2 / (1 + (R/s3)^2),
     s1 0.82, s2 0.37, s3 22.9 (Allen Table 3, Rhyp), in levels and within unit (unit means removed).
  4. ShakeMap MMI against Allen MMI by epicentral distance for quakes M >= 7.5 since 2000, sample units.
  5. ShakeMap events outside the ComCat box (lat -12..7, lon 94..142) that give MMI >= V on sample units.
Input : 00. input/usgs_comcat_m45/*.csv (manifest hashes checked); 4. cleandata/{p17_perlakuan_tiga_v4.parquet,
        d10_panel_paparan_v3_vi.dta (uid, unit_id only), c11_units_titik_CAS26.parquet, c11_mmi_gempa_ringkas_CAS26.parquet,
        c11_mmi_satuan_gempa_CAS26.parquet, p62_indeks_allen.parquet, jadwal_pencacahan_v2.csv}
Output: 5. output/tables/p72_{rentang,kedalaman,varian,shakemap,luar_kotak,cek}.csv (aggregates only, no unit ids);
        2. log/p72_domain_allen.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p72_domain_allen.py"
"""
import glob
import hashlib
import logging
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CL, TAB, CAT = V2 / "4. cleandata", V2 / "5. output/tables", V2.parent / "00. input/usgs_comcat_m45"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p72_domain_allen.log", mode="w"), logging.StreamHandler()])
log = logging.getLogger("p72")
C0, C1, C2, C4, M1, M2 = 2.085, 1.428, -1.402, 0.078, -0.209, 2.042    # Allen et al. (2012) Table 2, Rhyp
S1, S2, S3 = 0.82, 0.37, 22.9                                           # Allen et al. (2012) Table 3, Rhyp
HALF, BOX = 6.0, dict(lat=(-12, 7), lon=(94, 142))
CEK = []


def ipe(m, r):
    rm = M1 + M2 * np.exp(m - 5.0)
    i = C0 + C1 * m + C2 * np.log(np.sqrt(r ** 2 + rm ** 2))
    return i + np.where(r > 50.0, C4 * np.log(np.maximum(r, 50.0) / 50.0), 0.0)


def hav(lo1, la1, lo2, la2):
    lo1, la1, lo2, la2 = map(np.radians, (lo1, la1, lo2, la2))
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


# ── units and schedule ──────────────────────────────────────────────────────────────────────────────────────
P = pd.read_parquet(CL / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "krb_high", "seimbang"])
P = P[(P.krb_high == 1) & (P.seimbang == 1)]
ID = pd.read_stata(CL / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
ID = ID[ID.uid.isin(P.uid.unique())]
T = pd.read_parquet(CL / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lon", "lat"])
U = ID.merge(T, on="unit_id", how="left", validate="1:1").reset_index(drop=True)
assert len(U) == 17_505 and U[["lon", "lat"]].notna().all().all()
J = pd.read_csv(CL / "jadwal_pencacahan_v2.csv")
J = J[J.wave.isin([2011, 2014, 2018, 2021, 2024])]
EST = pd.to_datetime(J.enum_start).to_numpy()
log.info(f"units {len(U):,}; enumeration starts {[str(x)[:10] for x in EST]}")

# ── catalogue as p04c ───────────────────────────────────────────────────────────────────────────────────────
man = pd.read_csv(CAT / "manifest.csv")
for _, r in man.iterrows():
    assert hashlib.sha256((CAT / r.file).read_bytes()).hexdigest() == r.sha256, r.file
E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(CAT / "[12]*.csv")))], ignore_index=True)
E["time"] = pd.to_datetime(E.time, utc=True).dt.tz_localize(None)
E = E[(E.type == "earthquake") & (E.mag >= 5.0) & (E.time >= "2000-01-01") & (E.time < EST[-1])].reset_index(drop=True)
log.info(f"ComCat M >= 5 quakes 2000-01-01 to {str(EST[-1])[:10]}: {len(E):,}; M > 7.9: {(E.mag > 7.9).sum()}; "
         f"depth > 20 km: {(E.depth > 20).mean():.3f}")
tq = E.time.to_numpy()
AGE = np.stack([np.where(tq < e, (e - tq) / np.timedelta64(1, "D") / 365.25, np.nan) for e in EST])   # waves x quakes
W = np.where(np.isnan(AGE), 0.0, 2.0 ** (-np.nan_to_num(AGE) / HALF))

# ── unit x quake pass ───────────────────────────────────────────────────────────────────────────────────────
GRP = {"rentang": ["dalam rentang (M <= 7,9; R <= 300 km)", "M > 7,9", "M <= 7,9; R > 300 km"],
       "kedalaman": ["<= 20 km", "20-70 km", "70-300 km", "> 300 km"]}
acc = {k: np.zeros((len(EST), len(U), len(v))) for k, v in GRP.items()}
cap = np.zeros((len(EST), len(U)))
exc = np.zeros((len(EST), len(U)))
ulon, ulat = U.lon.to_numpy()[:, None], U.lat.to_numpy()[:, None]
dk_edges = np.array([20.0, 70.0, 300.0])
for j0 in range(0, len(E), 250):
    e = E.iloc[j0:j0 + 250]
    m, dep = e.mag.to_numpy()[None, :], e.depth.to_numpy()[None, :]
    d = hav(ulon, ulat, e.longitude.to_numpy()[None, :], e.latitude.to_numpy()[None, :])
    R = np.sqrt(d ** 2 + dep ** 2)
    I = ipe(m, R)
    g = np.maximum(0.0, I - 5.0)
    gc = np.maximum(0.0, ipe(np.minimum(m, 7.9), R) - 5.0) * (R <= 300.0)
    sg = S1 + S2 / (1.0 + (R / S3) ** 2)
    z = (I - 5.0) / sg
    ge = np.where(I > 5.0 - 4.0 * sg, (I - 5.0) * stats.norm.cdf(z) + sg * stats.norm.pdf(z), 0.0)
    vb = np.where(m > 7.9, 1, np.where(R > 300.0, 2, 0))
    db = np.searchsorted(dk_edges, np.broadcast_to(dep, g.shape), side="left")
    for w in range(len(EST)):
        wv = W[w, j0:j0 + 250]
        if not wv.any():
            continue
        for k in range(3):
            acc["rentang"][w, :, k] += (g * (vb == k)) @ wv
        for k in range(4):
            acc["kedalaman"][w, :, k] += (g * (db == k)) @ wv
        cap[w] += gc @ wv
        exc[w] += ge @ wv
stock = acc["rentang"].sum(axis=2)
assert np.allclose(stock, acc["kedalaman"].sum(axis=2))

# check against p62 (2011)
P62 = pd.read_parquet(CL / "p62_indeks_allen.parquet", columns=["uid", "wave", "z_V"])
z11 = P62[P62.wave == 2011].set_index("uid").z_V.reindex(U.uid).to_numpy()
dif = np.abs(z11 - stock[0])
CEK.append(dict(cek="stok 2011 di sini = p62 z_V 2011 (max |selisih|; korelasi)", nilai=f"{dif.max():.2e}; "
                f"{np.corrcoef(z11, stock[0])[0, 1]:.6f}", lolos=bool(np.corrcoef(z11, stock[0])[0, 1] > 0.999)))
log.info(f"check vs p62 2011: max |diff| {dif.max():.3e}, mean |diff| {dif.mean():.3e}, corr "
         f"{np.corrcoef(z11, stock[0])[0, 1]:.6f}, mean here {stock[0].mean():.4f} vs p62 {np.nanmean(z11):.4f}")

rows = []
for k, labs in GRP.items():
    for w, wave in enumerate(J.wave):
        tot = acc[k][w].sum()
        for c, lab in enumerate(labs):
            rows.append(dict(jenis=k, gelombang=int(wave), kelompok=lab, pangsa_stok=acc[k][w, :, c].sum() / tot))
    for c, lab in enumerate(labs):           # pooled over waves (as the regressions pool unit-waves)
        rows.append(dict(jenis=k, gelombang="semua", kelompok=lab, pangsa_stok=acc[k][:, :, c].sum() / acc[k].sum()))
SH = pd.DataFrame(rows)
log.info("stock shares:\n" + SH.pivot_table(index=["jenis", "kelompok"], columns="gelombang", values="pangsa_stok",
                                            aggfunc="first").round(3).to_string())
SH[SH.jenis == "rentang"].to_csv(TAB / "p72_rentang.csv", index=False)
SH[SH.jenis == "kedalaman"].to_csv(TAB / "p72_kedalaman.csv", index=False)


def within(x):
    return (x - x.mean(axis=0, keepdims=True)).ravel()


VR = []
for nm, alt in (("terpotong (M 7,9; R <= 300 km)", cap), ("expected exceedance (sigma Allen)", exc)):
    VR.append(dict(varian=nm, korelasi_tingkat=np.corrcoef(stock.ravel(), alt.ravel())[0, 1],
                   korelasi_dalam_satuan=np.corrcoef(within(stock), within(alt))[0, 1],
                   rasio_rata_rata=alt.mean() / stock.mean(), pangsa_positif_utama=(stock > 0).mean(),
                   pangsa_positif_varian=(alt > 0).mean()))
VR = pd.DataFrame(VR)
log.info("variants:\n" + VR.round(3).to_string())
VR.to_csv(TAB / "p72_varian.csv", index=False)

# ── ShakeMap comparison and events outside the box ───────────────────────────────────────────────────────────
S = pd.read_parquet(CL / "c11_mmi_gempa_ringkas_CAS26.parquet", columns=["event_id", "lat", "lon", "mag", "depth_km", "time_utc"])
S["t"] = pd.to_datetime(S.time_utc, utc=True, format="ISO8601").dt.tz_localize(None)
S = S[(S.t >= "2000-01-01") & (S.t < EST[-1])]
S["luar"] = (S.lon < BOX["lon"][0]) | (S.lon > BOX["lon"][1]) | (S.lat < BOX["lat"][0]) | (S.lat > BOX["lat"][1])
A = pd.read_parquet(CL / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
A = A[A.unit_id.astype(str).isin(set(U.unit_id.astype(str)))]
A = A.assign(unit_id=A.unit_id.astype(str)).merge(S, on="event_id")
A = A.merge(U.assign(unit_id=U.unit_id.astype(str))[["unit_id", "lon", "lat"]].rename(columns={"lon": "ulon", "lat": "ulat"}),
            on="unit_id", validate="m:1")
A["d"] = hav(A.ulon, A.ulat, A.lon, A.lat)
A["allen"] = ipe(A.mag.to_numpy(), np.sqrt(A.d ** 2 + A.depth_km ** 2).to_numpy())
B = A[A.mag >= 7.5].copy()
B["kelas_m"] = np.where(B.mag > 7.9, "M > 7,9", "M 7,5-7,9")
B["jarak"] = pd.cut(B.d, [0, 100, 200, 300, 500, 800, 2000], labels=["0-100", "100-200", "200-300", "300-500", "500-800", "> 800"])
SM = (B.groupby(["kelas_m", "jarak"], observed=True)
      .agg(n_pasangan=("allen", "size"), n_gempa=("event_id", "nunique"), mmi_shakemap=("mmi_mean", "mean"),
           mmi_allen=("allen", "mean"), pangsa_shakemap_ge_V=("mmi_mean", lambda v: (v >= 5).mean()),
           pangsa_allen_ge_V=("allen", lambda v: (v >= 5).mean())).reset_index())
SM["selisih_allen_minus_shakemap"] = SM.mmi_allen - SM.mmi_shakemap
log.info("ShakeMap vs Allen, M >= 7.5:\n" + SM.round(2).to_string(index=False))
SM.to_csv(TAB / "p72_shakemap.csv", index=False)

V = A[A.mmi_mean >= 5.0].assign(g=lambda x: x.mmi_mean - 5.0)
LB = (V[V.luar].groupby(["event_id", "t", "mag", "lat", "lon"], as_index=False)
      .agg(n_satuan_ge_V=("unit_id", "nunique"), mmi_maks=("mmi_mean", "max")))
LB["pangsa_dosis_shakemap"] = LB.event_id.map(V[V.luar].groupby("event_id").g.sum()) / V.g.sum()
LB.loc[len(LB)] = dict(event_id="(total)", t=pd.NaT, mag=np.nan, lat=np.nan, lon=np.nan,
                       n_satuan_ge_V=V[V.luar].unit_id.nunique(), mmi_maks=V[V.luar].mmi_mean.max(),
                       pangsa_dosis_shakemap=V[V.luar].g.sum() / V.g.sum())
log.info(f"ShakeMap events since 2000 with a sample unit at MMI >= V: inside box {V[~V.luar].event_id.nunique()}, "
         f"outside {V[V.luar].event_id.nunique()}\n" + LB.to_string(index=False))
LB.to_csv(TAB / "p72_luar_kotak.csv", index=False)
pd.DataFrame(CEK).to_csv(TAB / "p72_cek.csv", index=False)
for f in sorted(TAB.glob("p72_*.csv")):
    log.info(f"output {f.name}  sha256 {hashlib.sha256(f.read_bytes()).hexdigest()}")
log.info("# done (descriptive, no conflict data)")
