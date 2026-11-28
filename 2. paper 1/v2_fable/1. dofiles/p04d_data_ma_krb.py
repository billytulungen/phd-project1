"""
p04d_data_ma_krb.py  (v2_fable; deviation D48b)
-----------------------------------------------
Estimation panels for "ide 3 v3" (market access + Borusyak-Hull, p08) in the format p05 reads.
  continuous : gempa = MA* = MA - mu (recentered); baru = MA_baru - mu_baru; leads/lags of baru on the full waves
  binary     : event = first wave whose NEW quakes give I >= 6 under the D48a kernel (absorbing);
               BH sample: units with a positive probability of ever being treated across the permuted histories
               (pi_i > 0); units with pi_i = 0 are flagged drop_bin = 1 together with units treated at baseline.
The kernel, quake pool and permutations are rebuilt exactly as in p08 (same seed and draw order).
Input (read only): as p08, plus 4. cleandata/p08_paparan_ma_bh.parquet (for an identity check)
Output: 4. cleandata/p04_{ma,maall}_krb_B{05,08,11}.dta (maall = without the pi rule, D48c); 2. log/p04d_data_ma_krb.log
"""
import hashlib
import logging
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CLEAN = V2 / "4. cleandata"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p04d_data_ma_krb.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p04d")

# rebuild kernel, weights and permutations by executing p08 up to (not including) the estimation block
src = (V2 / "1. dofiles/p08_paparan_ma_bh.py").read_text()
cut = src.index("# ── 4. estimation")
ns: dict = {"__name__": "p08_part"}
exec(compile(src[:cut].replace('mode="w"', 'mode="a"').replace("p08_paparan_ma_bh.log", "p04d_data_ma_krb.log"),
             "p08_part", "exec"), ns)
U, E, WAVES, ENUM, KN, KA = ns["U"], ns["E"], ns["WAVES"], ns["ENUM"], ns["KN"], ns["KA"]
MA, MAn, mu, mun, weights, SEED, NDRAW = ns["MA"], ns["MAn"], ns["mu"], ns["mun"], ns["weights"], ns["SEED"], ns["NDRAW"]
chk = pd.read_parquet(CLEAN / "p08_paparan_ma_bh.parquet")
assert np.allclose(chk.pivot(index="uid", columns="wave", values="mu").reindex(U.uid).to_numpy(), mu)
log.info("p08 rebuild identical to p08_paparan_ma_bh.parquet (mu)")

# binary event: new strong shaking, observed and in permutations
t_obs = E.time.to_numpy()
_, Wn = weights(t_obs)
strong_new = (KN @ (Wn > 0).astype(float)) > 0                       # unit x wave: a new quake gives I >= 6
rng = np.random.default_rng(SEED + 1)
ever = np.zeros(len(U))
for r in range(NDRAW):
    _, Wnr = weights(rng.permutation(t_obs))
    ever += ((KN @ (Wnr > 0).astype(float)) > 0).any(axis=1)
pi = ever / NDRAW
log.info(f"pi_i (prob. ever treated 2005-2024 across {NDRAW} histories): zero {int((pi == 0).sum()):,}, "
         f"positive {int((pi > 0).sum()):,}; quartiles of positive {np.quantile(pi[pi > 0], [.25, .5, .75]).round(3).tolist()}")
first = np.where(strong_new.any(axis=1), np.array(WAVES)[strong_new.argmax(axis=1)], 0)
log.info("units by first strong wave (observed): " + str(pd.Series(first).value_counts().sort_index().to_dict())
         + f"; treated units with pi = 0: {int(((first > 0) & (pi == 0)).sum())}")

X = []
for c, w in enumerate(WAVES):
    X.append(pd.DataFrame({"uid": U.uid, "wave": w, "MAx": MA[:, c] - mu[:, c], "MAn_x": MAn[:, c] - mun[:, c]}))
X = pd.concat(X).sort_values(["uid", "wave"]).reset_index(drop=True)
g = X.groupby("uid").MAn_x
for k in (1, 2):
    X[f"F{k}"], X[f"L{k}"] = g.shift(-k), g.shift(k)
X["G_wave"] = X.uid.map(pd.Series(first, index=U.uid))
X["pi"] = X.uid.map(pd.Series(pi, index=U.uid))

for (nm, b), var in [(x, v) for v in ("ma", "maall") for x in {"B05": 2005, "B08": 2008, "B11": 2011}.items()]:
    S = pd.read_stata(CLEAN / f"p04_ide3_krb_{nm}.dta")
    S = S.drop(columns=["gempa", "gempa_sd", "baru", "lama", "baru_sd", "baru_F1_sd", "baru_F2_sd", "baru_L1_sd",
                        "baru_L2_sd", "G", "d", "drop_bin", "G_wave", "sd_gempa", "sd_baru", "c_event"])
    n0 = len(S)
    S = S.merge(X, on=["uid", "wave"], how="left", validate="1:1")
    assert len(S) == n0
    ws = [w for w in WAVES if w >= b]
    S["gempa"], S["baru"] = S.MAx, S.MAn_x
    S["lama"] = S.gempa - S.baru
    pirule = (S.pi == 0) if var == "ma" else False          # D48c: "maall" drops the BH pi rule
    S["drop_bin"] = (((S.G_wave > 0) & (S.G_wave <= b)) | pirule).astype(int)
    S["G"] = np.where(S.G_wave > b, S.G_wave.map({w: i + 1 for i, w in enumerate(ws)}), 0).astype(int)
    S["d"] = ((S.G > 0) & (S.t >= S.G)).astype(int)
    sd, sb = S.gempa.std(), S.baru.std()
    S["gempa_sd"], S["baru_sd"] = S.gempa / sd, S.baru / sb
    for k in (1, 2):
        S[f"baru_F{k}_sd"], S[f"baru_L{k}_sd"] = S[f"F{k}"] / sb, S[f"L{k}"] / sb
    S["sd_gempa"], S["sd_baru"], S["c_event"] = sd, sb, 6.0
    kept = S[S.drop_bin == 0].drop_duplicates("uid")
    log.info(f"{var} {nm}: rows {len(S):,}; dropped from binary: treated at/before {b} "
             f"{int(S[(S.G_wave > 0) & (S.G_wave <= b)].uid.nunique()):,}, pi = 0 "
             f"{int(S[(S.pi == 0) & ~((S.G_wave > 0) & (S.G_wave <= b))].uid.nunique()):,}; kept {len(kept):,}; "
             "cohorts " + str(kept.G.value_counts().sort_index().to_dict()))
    S = S.drop(columns=["MAx", "MAn_x", "F1", "F2", "L1", "L2", "pi"])
    p = CLEAN / f"p04_{var}_krb_{nm}.dta"
    S.to_stata(p, write_index=False, version=118)
    log.info(f"written {p.name} rows {len(S):,} sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:16]}")
log.info("# done")
