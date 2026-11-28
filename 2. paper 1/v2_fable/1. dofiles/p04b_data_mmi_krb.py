"""
p04b_data_mmi_krb.py  (v2_fable; deviation D46)
------------------------------------------------
MMI counterpart of p04_data_ide3_krb.py, built so that ONLY the shaking measure differs from ide 3:
same units (balanced, krb_high = 1), same waves and enumeration dates, quakes since 1 Jan 2000, 15-year window,
half-life 6 years, same baselines and the same event rule.

  stok_it = sum_{k: time >= 2000, 0 < age <= 15} 2^(-age/6) * max(0, MMI_ik - 5)
  baru_it = same sum over quakes since the previous enumeration start (2005: since 2000-01-01)
  event   = first wave whose new quakes give the unit a ShakeMap MMI >= 6.0 (absorbing)
  n_vi15  = number of quakes in the 15-year window with MMI_ik >= 6.0 (frequency, descriptive)
MMI_ik = mean ShakeMap MMI over the unit (c11_mmi_satuan_gempa_CAS26). A unit outside a quake's ShakeMap footprint
gets 0 from it (structural: the footprint covers intensities well below V, so max(0, MMI - 5) = 0 there).

Variables are written under the names p05 reads (gempa, gempa_sd, baru_sd, ..., G, d, drop_bin) so the estimator
chain runs unchanged. Outcome and identifiers are taken from p04_ide3_krb_B*.dta (identical rows asserted).
Input (read only): 4. cleandata/{p04_ide3_krb_B05,B08,B11}.dta, c11_mmi_satuan_gempa_CAS26.parquet,
                   c11_mmi_gempa_ringkas_CAS26.parquet, d10_panel_paparan_v3_vi.dta (uid -> unit_id)
Output: 4. cleandata/p04_mmi_krb_B{05,08,11}.dta, p04b_banding_paparan.parquet (both measures, unit x wave);
        2. log/p04b_data_mmi_krb.log
"""
import hashlib
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CLEAN = V2 / "4. cleandata"
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM = pd.to_datetime(pd.Series(["2005-04-01", "2008-04-24", "2011-04-01", "2014-04-01", "2018-05-01",
                                 "2021-06-01", "2024-05-02"], index=WAVES))   # = d00_konfig_v3.ENUM_START
START = pd.Timestamp("2000-01-01")
M_YEARS, HALF, MMI_BASE, MMI_EVENT = 15.0, 6.0, 5.0, 6.0
BASES = {"B05": 2005, "B08": 2008, "B11": 2011}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p04b_data_mmi_krb.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p04b")
log.info(f"# p04b started; python {sys.version.split()[0]} pandas {pd.__version__}")

I = {s: pd.read_stata(CLEAN / f"p04_ide3_krb_{s}.dta") for s in BASES}
uids = set(I["B05"].uid)
M = (pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid"))
M = M[M.uid.isin(uids)]
assert len(M) == len(uids)
log.info(f"sample units {len(M):,}")

E = pd.read_parquet(CLEAN / "c11_mmi_gempa_ringkas_CAS26.parquet", columns=["event_id", "time_utc", "mag"])
E["time"] = pd.to_datetime(E.time_utc, format="ISO8601").dt.tz_localize(None)
A = pd.read_parquet(CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
A = A[A.unit_id.isin(set(M.unit_id))].merge(E[["event_id", "time"]], on="event_id", how="left", validate="m:1")
assert A.time.notna().all()
A = A[A.time >= START]
log.info(f"ShakeMap events since 2000 touching the sample: {A.event_id.nunique():,}; unit-quake rows {len(A):,}; "
         f"rows with MMI >= 6: {int((A.mmi_mean >= MMI_EVENT).sum()):,}")

prev = {w: (ENUM[WAVES[i - 1]] if i else START) for i, w in enumerate(WAVES)}
rows = []
for w in WAVES:
    age = (ENUM[w] - A.time).dt.total_seconds() / (365.25 * 86400)
    a = A[(age > 0) & (age <= M_YEARS)].copy()
    a["age"] = age[(age > 0) & (age <= M_YEARS)]
    a["c"] = 2 ** (-a.age / HALF) * np.maximum(0, a.mmi_mean - MMI_BASE)
    a["new"] = a.time >= prev[w]
    g = a.groupby("unit_id")
    r = pd.DataFrame({"stok": g.c.sum(), "baru": a[a.new].groupby("unit_id").c.sum(),
                      "maxmmi_baru": a[a.new].groupby("unit_id").mmi_mean.max(),
                      "n_vi15": a[a.mmi_mean >= MMI_EVENT].groupby("unit_id").size()})
    r = r.reindex(M.unit_id).fillna({"stok": 0.0, "baru": 0.0, "n_vi15": 0})   # outside every footprint = 0
    r["wave"] = w
    rows.append(r.reset_index().rename(columns={"index": "unit_id"}))
    log.info(f"wave {w}: units with stok > 0 {int((r.stok > 0).sum()):,}; new MMI >= 6 {int((r.maxmmi_baru >= 6).sum()):,}")
X = pd.concat(rows, ignore_index=True).merge(M, on="unit_id", how="left", validate="m:1")
X["ev"] = X.maxmmi_baru >= MMI_EVENT
first = X[X.ev].groupby("unit_id").wave.min()
X["G_wave"] = X.unit_id.map(first).fillna(0).astype(int)
log.info("units by first MMI >= VI wave: " + str(X.drop_duplicates("unit_id").G_wave.value_counts().sort_index().to_dict()))
X = X.sort_values(["unit_id", "wave"]).reset_index(drop=True)
g = X.groupby("unit_id").baru
for k in (1, 2):
    X[f"baru_F{k}"] = g.shift(-k)
    X[f"baru_L{k}"] = g.shift(k)

# comparison file with both measures (ide 3 from the B05 panel, which holds all waves)
C = I["B05"][["uid", "wave", "gempa", "baru", "G_wave"]].rename(
    columns={"gempa": "ide3", "baru": "ide3_baru", "G_wave": "G_wave_ide3"})
C = C.merge(X[["uid", "wave", "stok", "baru", "maxmmi_baru", "n_vi15", "G_wave"]].rename(
    columns={"stok": "mmi_stok", "baru": "mmi_baru", "G_wave": "G_wave_mmi"}), on=["uid", "wave"], validate="1:1")
C.to_parquet(CLEAN / "p04b_banding_paparan.parquet", index=False)
log.info("Spearman ide3 vs mmi_stok by wave: " + str(C.groupby("wave").apply(
    lambda d: round(d.ide3.corr(d.mmi_stok, method="spearman"), 3)).to_dict()))

for nm, b in BASES.items():
    S = I[nm].drop(columns=["gempa", "gempa_sd", "baru", "lama", "baru_sd", "baru_F1_sd", "baru_F2_sd",
                            "baru_L1_sd", "baru_L2_sd", "G", "d", "drop_bin", "G_wave", "sd_gempa", "sd_baru",
                            "c_event"])
    n0 = len(S)
    S = S.merge(X[["uid", "wave", "stok", "baru", "baru_F1", "baru_F2", "baru_L1", "baru_L2", "G_wave", "n_vi15"]],
                on=["uid", "wave"], how="left", validate="1:1")
    assert len(S) == n0 and S.stok.notna().all()
    ws = [w for w in WAVES if w >= b]
    S["gempa"] = S.stok
    S["lama"] = S.stok - S.baru
    S["drop_bin"] = ((S.G_wave > 0) & (S.G_wave <= b)).astype(int)
    S["G"] = np.where(S.G_wave > b, S.G_wave.map({w: i + 1 for i, w in enumerate(ws)}), 0).astype(int)
    S["d"] = ((S.G > 0) & (S.t >= S.G)).astype(int)
    sd, sb = S.gempa.std(), S.baru.std()
    S["gempa_sd"] = S.gempa / sd
    for v in ["baru", "baru_F1", "baru_F2", "baru_L1", "baru_L2"]:
        S[v + "_sd"] = S[v] / sb
    S["sd_gempa"], S["sd_baru"], S["c_event"] = sd, sb, MMI_EVENT
    kept = S[S.drop_bin == 0].drop_duplicates("uid")
    log.info(f"{nm}: rows {len(S):,}; SD stok {sd:.4f}, SD baru {sb:.4f}; binary dropped (event <= {b}) "
             f"{int(S[S.drop_bin == 1].uid.nunique()):,}, kept {len(kept):,}, cohorts "
             + str(kept.G.value_counts().sort_index().to_dict()))
    S = S.drop(columns=["stok", "baru_F1", "baru_F2", "baru_L1", "baru_L2"])
    p = CLEAN / f"p04_mmi_krb_{nm}.dta"
    S.to_stata(p, write_index=False, version=118)
    log.info(f"written {p.name} rows {len(S):,} sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:16]}")
log.info("# done")
