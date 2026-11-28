"""
p04c_data_ide3v2_krb.py  (v2_fable; deviation D47)
--------------------------------------------------
"Ide 3 v2": the promotor's catalogue-only exposure, with magnitude and distance combined through an intensity
prediction equation instead of M/d^2. Same units, waves, catalogue (USGS ComCat M >= 5 since 2000), window,
discount, baselines and event rule as p04/p04b, so only the exposure measure differs.

  I_ik  = c0 + c1 M + c2 ln(sqrt(R^2 + Rm^2)) [+ c4 ln(R/50) if R > 50],  Rm = m1 + m2 exp(M - 5)
          R = hypocentral distance sqrt(d_epi^2 + depth^2) (km); Allen, Wald & Worden (2012), Rhypo version,
          coefficients from OpenQuake (00. input/ipe_allen2012, sha256 checked)
  S_it  = sum_{k: time >= 2000, 0 < age <= 15} 2^(-age/6) * max(0, I_ik - 5)   (intensity stock: distance + dose
                                                                               + accumulation)
  N_it  = sum_k 2^(-age/6) * 1(I_ik >= 6)          (discounted count of strong shakings: frequency)
  N15_it= sum_k 1(I_ik >= 6)                        (plain count in the 15-year window)
  event = first wave whose NEW quakes give I_ik >= 6 (absorbing)
Estimation files use the variable names p05 reads: gempa = S, baru = new part of S.

Validation (no outcome): unit-quake I_ik against ShakeMap MMI where both exist (c11_mmi_satuan_gempa_CAS26).
Input (read only): ../00. input/usgs_comcat_m45, ../00. input/ipe_allen2012, 4. cleandata/{p04_ide3_krb_B*.dta,
  c11_units_titik_CAS26.parquet, d10_panel_paparan_v3_vi.dta, c11_mmi_satuan_gempa_CAS26.parquet,
  p04b_banding_paparan.parquet}
Output: 4. cleandata/p04_ide3v2_krb_B{05,08,11}.dta, p04c_paparan_ide3v2.parquet; 2. log/p04c_data_ide3v2_krb.log
"""
import glob
import hashlib
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CAT = V2.parent / "00. input/usgs_comcat_m45"
IPE = V2.parent / "00. input/ipe_allen2012"
CLEAN = V2 / "4. cleandata"
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM = pd.to_datetime(pd.Series(["2005-04-01", "2008-04-24", "2011-04-01", "2014-04-01", "2018-05-01",
                                 "2021-06-01", "2024-05-02"], index=WAVES))   # = d00_konfig_v3.ENUM_START
START = pd.Timestamp("2000-01-01")
M_MIN, M_YEARS, HALF, I_BASE, I_EVENT, R_EARTH = 5.0, 15.0, 6.0, 5.0, 6.0, 6371.0088
C0, C1, C2, C4, M1, M2 = 2.085, 1.428, -1.402, 0.078, -0.209, 2.042   # AllenEtAl2012Rhypo
BASES = {"B05": 2005, "B08": 2008, "B11": 2011}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p04c_data_ide3v2_krb.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p04c")
log.info(f"# p04c started; python {sys.version.split()[0]} pandas {pd.__version__} numpy {np.__version__}")

# coefficients: check against the stored OpenQuake source
src = (IPE / "allen_2012_ipe_openquake.py").read_text()
assert hashlib.sha256((IPE / "allen_2012_ipe_openquake.py").read_bytes()).hexdigest() == \
    (IPE / "SHA256SUMS").read_text().split()[0]
assert "mmi  2.085  1.428  -1.402  0.0  0.078  -0.209   2.042" in src, "Rhypo coefficients differ from the source"
log.info("IPE coefficients match the stored OpenQuake source (AllenEtAl2012Rhypo)")


def ipe(mag: np.ndarray, r: np.ndarray) -> np.ndarray:
    """Allen, Wald & Worden (2012) MMI from magnitude and hypocentral distance (km)."""
    rm = M1 + M2 * np.exp(mag - 5.0)
    i = C0 + C1 * mag + C2 * np.log(np.sqrt(r ** 2 + rm ** 2))
    return i + np.where(r > 50.0, C4 * np.log(np.maximum(r, 50.0) / 50.0), 0.0)


man = pd.read_csv(CAT / "manifest.csv")
for _, r in man.iterrows():
    assert hashlib.sha256((CAT / r.file).read_bytes()).hexdigest() == r.sha256, r.file
E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(CAT / "[12]*.csv")))], ignore_index=True)
E["time"] = pd.to_datetime(E.time, utc=True).dt.tz_localize(None)
E = E[(E.type == "earthquake") & (E.mag >= M_MIN) & (E.time >= START)].reset_index(drop=True)
log.info(f"quakes M >= {M_MIN} since 2000: {len(E):,}")

I = {s: pd.read_stata(CLEAN / f"p04_ide3_krb_{s}.dta") for s in BASES}
M = pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
M = M[M.uid.isin(set(I["B05"].uid))]
T = pd.read_parquet(CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lon", "lat"])
U = M.merge(T, on="unit_id", how="left", validate="1:1")
assert U[["lon", "lat"]].notna().all().all() and len(U) == 17_505
ulat, ulon = np.radians(U.lat.to_numpy())[:, None], np.radians(U.lon.to_numpy())[:, None]

# ── validation: predicted vs ShakeMap MMI for unit-quake pairs present in both ───────────────────────────────
A = pd.read_parquet(CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
A = A[A.unit_id.isin(set(U.unit_id)) & A.event_id.isin(set(E.id))]
A = A.merge(E[["id", "mag", "depth", "latitude", "longitude"]], left_on="event_id", right_on="id")
A = A.merge(U[["unit_id", "lat", "lon"]], on="unit_id")
la1, lo1, la2, lo2 = map(np.radians, (A.lat, A.lon, A.latitude, A.longitude))
h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
A["R"] = np.sqrt((2 * R_EARTH * np.arcsin(np.sqrt(h))) ** 2 + A.depth ** 2)
A["I_pred"] = ipe(A.mag.to_numpy(), A.R.to_numpy())
A["ide3_term"] = A.mag / np.maximum(2 * R_EARTH * np.arcsin(np.sqrt(h)), 10.0) ** 2
v = A[["mmi_mean", "I_pred", "ide3_term"]].corr(method="spearman").round(3)
bias = (A.I_pred - A.mmi_mean)
hit = pd.crosstab(A.mmi_mean >= 6, A.I_pred >= 6, rownames=["ShakeMap >= VI"], colnames=["prediksi >= VI"])
log.info(f"validation pairs (unit x quake with ShakeMap): {len(A):,}; Spearman with ShakeMap MMI: I_pred "
         f"{v.loc['mmi_mean', 'I_pred']}, ide3 term M/d^2 {v.loc['mmi_mean', 'ide3_term']}; I_pred - MMI mean "
         f"{bias.mean():+.2f}, median {bias.median():+.2f}, MAE {bias.abs().mean():.2f}")
log.info("strong shaking agreement (pairs):\n" + hit.to_string())
for lo_, hi_ in ((0, 70), (70, 300), (300, 800)):
    s = A[(A.depth >= lo_) & (A.depth < hi_)]
    log.info(f"  depth {lo_}-{hi_} km: pairs {len(s):,}, bias {(s.I_pred - s.mmi_mean).mean():+.2f}, "
             f"Spearman {s.I_pred.corr(s.mmi_mean, method='spearman'):.3f}")

# ── exposure per unit-wave ───────────────────────────────────────────────────────────────────────────────────
prev = {w: (ENUM[WAVES[i - 1]] if i else START) for i, w in enumerate(WAVES)}
rows = []
for w in WAVES:
    age = (ENUM[w] - E.time).dt.total_seconds().to_numpy() / (365.25 * 86400)
    s = (age > 0) & (age <= M_YEARS)
    Ew, a = E[s], age[s]
    elat, elon = np.radians(Ew.latitude.to_numpy())[None, :], np.radians(Ew.longitude.to_numpy())[None, :]
    hh = np.sin((elat - ulat) / 2) ** 2 + np.cos(ulat) * np.cos(elat) * np.sin((elon - ulon) / 2) ** 2
    R = np.sqrt((2 * R_EARTH * np.arcsin(np.sqrt(np.clip(hh, 0, 1)))) ** 2 + Ew.depth.to_numpy()[None, :] ** 2)
    Ip = ipe(Ew.mag.to_numpy()[None, :], R)
    wdisc = (2.0 ** (-a / HALF))[None, :]
    new = (Ew.time >= prev[w]).to_numpy()
    dose = np.maximum(0.0, Ip - I_BASE) * wdisc
    strong = Ip >= I_EVENT
    rows.append(pd.DataFrame({"uid": U.uid.to_numpy(), "wave": w,
                              "S": dose.sum(1), "S_baru": dose[:, new].sum(1),
                              "N": (strong * wdisc).sum(1), "N15": strong.sum(1),
                              "imax_baru": Ip[:, new].max(1) if new.any() else np.nan}))
    log.info(f"wave {w}: quakes {len(Ew):,} (new {int(new.sum()):,}); units with new I >= 6 "
             f"{int((rows[-1].imax_baru >= I_EVENT).sum()):,}; N15 distribution "
             + str(rows[-1].N15.clip(upper=4).value_counts().sort_index().to_dict()))
X = pd.concat(rows, ignore_index=True).sort_values(["uid", "wave"]).reset_index(drop=True)
first = X[X.imax_baru >= I_EVENT].groupby("uid").wave.min()
X["G_wave"] = X.uid.map(first).fillna(0).astype(int)
log.info("units by first predicted I >= VI wave: "
         + str(X.drop_duplicates("uid").G_wave.value_counts().sort_index().to_dict()))
g = X.groupby("uid").S_baru
for k in (1, 2):
    X[f"S_baru_F{k}"] = g.shift(-k)
    X[f"S_baru_L{k}"] = g.shift(k)
C = pd.read_parquet(CLEAN / "p04b_banding_paparan.parquet")
C = C.merge(X[["uid", "wave", "S", "S_baru", "N", "N15", "G_wave"]].rename(columns={"G_wave": "G_wave_v2"}),
            on=["uid", "wave"], validate="1:1")
C.to_parquet(CLEAN / "p04c_paparan_ide3v2.parquet", index=False)
log.info("Spearman by wave, S (v2) vs ShakeMap stock / vs ide3: " + str({w: (
    round(d.S.corr(d.mmi_stok, method='spearman'), 3), round(d.S.corr(d.ide3, method='spearman'), 3))
    for w, d in C.groupby("wave")}))

for nm, b in BASES.items():
    S = I[nm].drop(columns=["gempa", "gempa_sd", "baru", "lama", "baru_sd", "baru_F1_sd", "baru_F2_sd",
                            "baru_L1_sd", "baru_L2_sd", "G", "d", "drop_bin", "G_wave", "sd_gempa", "sd_baru",
                            "c_event"])
    n0 = len(S)
    S = S.merge(X, on=["uid", "wave"], how="left", validate="1:1")
    assert len(S) == n0 and S.S.notna().all()
    ws = [w for w in WAVES if w >= b]
    S["gempa"], S["baru"], S["lama"] = S.S, S.S_baru, S.S - S.S_baru
    S["drop_bin"] = ((S.G_wave > 0) & (S.G_wave <= b)).astype(int)
    S["G"] = np.where(S.G_wave > b, S.G_wave.map({w: i + 1 for i, w in enumerate(ws)}), 0).astype(int)
    S["d"] = ((S.G > 0) & (S.t >= S.G)).astype(int)
    sd, sb = S.gempa.std(), S.baru.std()
    S["gempa_sd"] = S.gempa / sd
    S["baru_sd"] = S.baru / sb
    for k in (1, 2):
        S[f"baru_F{k}_sd"] = S[f"S_baru_F{k}"] / sb
        S[f"baru_L{k}_sd"] = S[f"S_baru_L{k}"] / sb
    S["N_sd"] = S.N / S.N.std()
    S["sd_gempa"], S["sd_baru"], S["c_event"] = sd, sb, I_EVENT
    kept = S[S.drop_bin == 0].drop_duplicates("uid")
    log.info(f"{nm}: rows {len(S):,}; SD S {sd:.4f}, SD S_baru {sb:.4f}, SD N {S.N.std():.4f}; binary dropped "
             f"(event <= {b}) {int(S[S.drop_bin == 1].uid.nunique()):,}, kept {len(kept):,}, cohorts "
             + str(kept.G.value_counts().sort_index().to_dict()))
    S = S.drop(columns=["S", "S_baru", "S_baru_F1", "S_baru_F2", "S_baru_L1", "S_baru_L2", "imax_baru"])
    p = CLEAN / f"p04_ide3v2_krb_{nm}.dta"
    S.to_stata(p, write_index=False, version=118)
    log.info(f"written {p.name} rows {len(S):,} sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:16]}")
log.info("# done")
