"""
p04_data_ide3_krb.py  (v2_fable; deviation D45, plan quality_reports/plans/2026-11-16_ide3_did_krb_tinggi.md)
-------------------------------------------------------------------------------------------------------------
Three estimation panels (baseline 2005, 2008, 2011 -> 2024) on the balanced units (p01) with krb_high = 1,
treatment = "ide exposure 3" index computed from quakes since 1 Jan 2000 only.

  gempa_it = sum_{k: 0 < age <= 15, time >= 2000-01-01} exp(-ln2/6 * age) * M_k / max(d_ik, 10 km)^2
  baru_it  = same sum over quakes since the previous enumeration start (2005: since 2000-01-01)
  lama_it  = gempa_it - baru_it

Binary event (for the heterogeneity-robust estimators): first wave with baru_it >= c, c = 90th percentile of baru
pooled over waves 2008-2024 in the sample (one number for all sets). In set Bb, units whose event wave is <= b
are flagged drop_bin = 1 (already treated at baseline). Continuous TWFE uses all units.
Outcome y = 100 * conf_any_ada (any member village reports a mass fight; strict version), missing kept missing.

Input (read only): ../00. input/usgs_comcat_m45 (hash-checked), 4. cleandata/{c11_units_titik_CAS26.parquet,
  p01_panel_seimbang_2005_2024.parquet, d21b_krb_satuan_v3.dta, d10_panel_paparan_v3_vi.dta (uid, prov, kabn)}
Output: 4. cleandata/p04_ide3_krb_B{05,08,11}.dta; 2. log/p04_data_ide3_krb.log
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
CLEAN = V2 / "4. cleandata"
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM = pd.to_datetime(pd.Series(["2005-04-01", "2008-04-24", "2011-04-01", "2014-04-01", "2018-05-01",
                                 "2021-06-01", "2024-05-02"], index=WAVES))   # = d00_konfig_v3.ENUM_START
START = pd.Timestamp("2000-01-01")
M_MIN, M_YEARS, D_MIN, HALF, R_EARTH = 5.0, 15.0, 10.0, 6.0, 6371.0088
P_EVENT = 0.90
BASES = {"B05": 2005, "B08": 2008, "B11": 2011}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p04_data_ide3_krb.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p04")
log.info(f"# p04 started; python {sys.version.split()[0]} pandas {pd.__version__} numpy {np.__version__}")

# ── catalogue ───────────────────────────────────────────────────────────────────────────────────────────────
man = pd.read_csv(CAT / "manifest.csv")
for _, r in man.iterrows():
    assert hashlib.sha256((CAT / r.file).read_bytes()).hexdigest() == r.sha256, r.file
E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(CAT / "[12]*.csv")))], ignore_index=True)
E["time"] = pd.to_datetime(E.time, utc=True).dt.tz_localize(None)
E = E[(E.type == "earthquake") & (E.mag >= M_MIN) & (E.time >= START)].reset_index(drop=True)
log.info(f"quakes M >= {M_MIN} since {START:%Y-%m-%d}: {len(E):,} (hashes OK)")

# ── sample: balanced units with krb_high = 1 ────────────────────────────────────────────────────────────────
B = pd.read_parquet(CLEAN / "p01_panel_seimbang_2005_2024.parquet",
                    columns=["unit_id", "wave", "n_vil", "conf_any_ada", "conf_any_ada_lg"])
KRB = pd.read_stata(CLEAN / "d21b_krb_satuan_v3.dta")[["unit_id", "krb_high"]]
U = pd.DataFrame({"unit_id": B.unit_id.unique()}).merge(KRB, on="unit_id", how="left", validate="1:1")
log.info(f"balanced units {len(U):,}; krb_high 1/0/missing: {int((U.krb_high == 1).sum()):,} / "
         f"{int((U.krb_high == 0).sum()):,} / {int(U.krb_high.isna().sum()):,}")
U = U[U.krb_high == 1][["unit_id"]]                       # keep: KRB high (Billy); others out of this sample
T = pd.read_parquet(CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lon", "lat"])
U = U.merge(T, on="unit_id", how="left", validate="1:1")
assert U[["lon", "lat"]].notna().all().all()
ID = (pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id", "prov", "kabn"])
      .drop_duplicates("unit_id"))
U = U.merge(ID, on="unit_id", how="left", validate="1:1")
assert U[["uid", "prov", "kabn"]].notna().all().all()
log.info(f"sample units {len(U):,}; kabupaten {U.kabn.nunique()}; provinces {U.prov.nunique()}")

# ── index per unit-wave ─────────────────────────────────────────────────────────────────────────────────────
ulat, ulon = np.radians(U.lat.to_numpy())[:, None], np.radians(U.lon.to_numpy())[:, None]
prev = {w: (ENUM[WAVES[i - 1]] if i else START) for i, w in enumerate(WAVES)}
rows = []
for w in WAVES:
    age = (ENUM[w] - E.time).dt.total_seconds().to_numpy() / (365.25 * 86400)
    s = (age > 0) & (age <= M_YEARS)
    Ew, a = E[s], age[s]
    elat, elon = np.radians(Ew.latitude.to_numpy())[None, :], np.radians(Ew.longitude.to_numpy())[None, :]
    h = np.sin((elat - ulat) / 2) ** 2 + np.cos(ulat) * np.cos(elat) * np.sin((elon - ulon) / 2) ** 2
    d = 2 * R_EARTH * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    c = (Ew.mag.to_numpy() * np.exp(-np.log(2) / HALF * a))[None, :] / np.maximum(d, D_MIN) ** 2
    new = (Ew.time >= prev[w]).to_numpy()
    rows.append(pd.DataFrame({"unit_id": U.unit_id, "wave": w, "gempa": c.sum(1), "baru": c[:, new].sum(1)}))
    log.info(f"wave {w}: quakes in window {len(Ew):,} (oldest {Ew.time.min():%Y-%m-%d}); new since "
             f"{prev[w]:%Y-%m-%d}: {int(new.sum()):,}")
X = pd.concat(rows, ignore_index=True)
X["lama"] = X.gempa - X.baru
X = X.merge(U[["unit_id", "uid", "prov", "kabn"]], on="unit_id", how="left", validate="m:1")
X = X.merge(B, on=["unit_id", "wave"], how="left", validate="1:1")
assert X.n_vil.notna().all()
X["y"] = 100 * X.conf_any_ada
X["y_lg"] = 100 * X.conf_any_ada_lg
log.info("y missing by wave: " + str(X[X.y.isna()].groupby("wave").size().reindex(WAVES, fill_value=0).to_dict()))
log.info("index by wave (mean / p50 / p90 / max):\n" + X.groupby("wave").gempa.describe(
    percentiles=[.5, .9])[["mean", "50%", "90%", "max"]].round(4).to_string())

# leads/lags of the new component on the full 2005-2024 wave sequence (wave index, consecutive)
X = X.sort_values(["unit_id", "wave"]).reset_index(drop=True)
X["wi"] = X.wave.map({w: i for i, w in enumerate(WAVES)})
g = X.groupby("unit_id").baru
for k in (1, 2):
    X[f"baru_F{k}"] = g.shift(-k)        # lead: new shock k waves ahead (missing beyond 2024)
    X[f"baru_L{k}"] = g.shift(k)         # lag: new shock k waves before (missing before 2005)

# ── binary event ───────────────────────────────────────────────────────────────────────────────────────────
c = X[X.wave >= 2008].baru.quantile(P_EVENT)
X["ev"] = X.baru >= c
first = X[X.ev].groupby("unit_id").wave.min()
X["G_wave"] = X.unit_id.map(first).fillna(0).astype(int)
log.info(f"event threshold c = p{int(P_EVENT * 100)} of baru (2008-2024) = {c:.6f}; units by first event wave: "
         + str(X.drop_duplicates('unit_id').G_wave.value_counts().sort_index().to_dict()))

for nm, b in BASES.items():
    S = X[X.wave >= b].copy()
    ws = [w for w in WAVES if w >= b]
    S["t"] = S.wave.map({w: i + 1 for i, w in enumerate(ws)})
    S["drop_bin"] = ((S.G_wave > 0) & (S.G_wave <= b)).astype(int)
    S["G"] = np.where(S.G_wave > b, S.G_wave.map({w: i + 1 for i, w in enumerate(ws)}), 0).astype(int)
    S["d"] = ((S.G > 0) & (S.t >= S.G)).astype(int)
    sd = S.gempa.std()
    S["gempa_sd"] = S.gempa / sd
    sb = S.baru.std()
    for v in ["baru", "baru_F1", "baru_F2", "baru_L1", "baru_L2"]:
        S[v + "_sd"] = S[v] / sb
    S["sd_gempa"], S["sd_baru"], S["c_event"] = sd, sb, c
    n_u = S.unit_id.nunique()
    kept = S[S.drop_bin == 0].drop_duplicates("unit_id")
    log.info(f"{nm}: waves {ws}; units {n_u:,}, rows {len(S):,}, y non-missing {int(S.y.notna().sum()):,}; "
             f"SD gempa {sd:.5f}, SD baru {sb:.5f}; binary: dropped (event <= {b}) "
             f"{int(S[S.drop_bin == 1].unit_id.nunique()):,}, kept {len(kept):,}, cohorts (t of event) "
             + str(kept.G.value_counts().sort_index().to_dict()))
    out = S[["uid", "unit_id", "t", "wave", "prov", "kabn", "n_vil", "y", "y_lg", "gempa", "gempa_sd", "baru",
             "lama", "baru_sd", "baru_F1_sd", "baru_F2_sd", "baru_L1_sd", "baru_L2_sd", "G", "d", "drop_bin",
             "G_wave", "sd_gempa", "sd_baru", "c_event"]].copy()
    out["uid"] = out.uid.astype("int32")
    out = out.drop(columns="unit_id")       # no unit codes in the estimation file beyond the numeric uid
    p = CLEAN / f"p04_ide3_krb_{nm}.dta"
    out.to_stata(p, write_index=False, version=118)
    log.info(f"written {p.name} rows {len(out):,} sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:16]}")
log.info("# done")
