"""
p09_verifikasi_dosis.py  (v2_fable; deviation D49)
--------------------------------------------------
Checks that the "ide 3 v3" exposure (p08: calibrated kernel, amplitude 10^((I-6)/3.66), I >= 5) responds to
distance, depth and the number of quakes, and builds the DOSE panels for the dCdH continuous estimator.

 1. Kernel response table: predicted I and amplitude for M 5.5/6.5/7.5 x epicentral distance 10/50/100/200 km
    x depth 10/50/150 km.
 2. Depth: MA recomputed with epicentral distance only (depth set to 0) vs the actual MA; share of units whose
    MA changes by > 25%, and the correlation of the change with the depth of the quakes reaching them.
 3. Frequency: MA_it = n_it * abar_it, n_it = discounted number of quakes reaching the unit at I >= 5, abar_it =
    mean amplitude per quake; variance shares of log n and log abar in log MA (units with MA > 0), and the
    distribution of the undiscounted count of quakes at I >= 5 / I >= 6 in the 15-year window.
 4. Dose panels: cumulative dose C_it = sum of amplitudes of all quakes since 2000 before the enumeration of t
    (no discount, no window: it rises only when a new quake reaches the unit), its Borusyak-Hull expectation muC
    over the same 2,000 permutations (seed and order of p08), plus MA* from p08.
Kernel, pool and permutations are rebuilt by executing p08 up to its estimation block (identity asserted).
Output: 5. output/tables/p09_{kernel,kedalaman,frekuensi}.csv; 4. cleandata/p09_dosis_krb_B{05,08,11}.dta;
        2. log/p09_verifikasi_dosis.log
"""
import hashlib
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p09_verifikasi_dosis.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p09")
pd.set_option("display.width", 200)

src = (V2 / "1. dofiles/p08_paparan_ma_bh.py").read_text()
ns: dict = {"__name__": "p08_part"}
exec(compile(src[:src.index("# ── 4. estimation")].replace('mode="w"', 'mode="a"')
             .replace("p08_paparan_ma_bh.log", "p09_verifikasi_dosis.log"), "p08_part", "exec"), ns)
U, E, WAVES, ENUM, KA, KN = ns["U"], ns["E"], ns["WAVES"], ns["ENUM"], ns["KA"], ns["KN"]
MA, mu, coef, design, rhypo = ns["MA"], ns["mu"], ns["coef"], ns["design"], ns["rhypo"]
weights, SEED, NDRAW, START = ns["weights"], ns["SEED"], ns["NDRAW"], ns["START"]
I_FLOOR, WALD = ns["I_FLOOR"], ns["WALD_SLOPE"]
assert np.allclose(pd.read_parquet(CLEAN / "p08_paparan_ma_bh.parquet").pivot(index="uid", columns="wave", values="mu")
                   .reindex(U.uid).to_numpy(), mu)
log.info("p08 rebuild identical (mu); kernel coefficients " + ", ".join(f"{c:.3f}" for c in coef))

# ── 1. kernel response ───────────────────────────────────────────────────────────────────────────────────────
rows = []
for m in (5.5, 6.5, 7.5):
    for dep in (10, 50, 150):
        for de in (10, 50, 100, 200):
            r = np.sqrt(de ** 2 + dep ** 2)
            i = float((design(np.array([m]), np.array([r])) @ coef)[0])
            rows.append(dict(M=m, kedalaman_km=dep, jarak_episentral_km=de, R_hiposentral=round(r, 1), I_prediksi=i,
                             amplitudo=10 ** ((i - 6) / WALD) if i >= I_FLOOR else 0.0))
KR = pd.DataFrame(rows)
KR.to_csv(TAB / "p09_kernel.csv", index=False)
log.info("kernel response (amplitude 0 = below I 5):\n" + KR.pivot_table(
    index=["M", "kedalaman_km"], columns="jarak_episentral_km", values="I_prediksi").round(2).to_string()
         + "\namplitude:\n" + KR.pivot_table(index=["M", "kedalaman_km"], columns="jarak_episentral_km",
                                              values="amplitudo").round(3).to_string())

# ── 2. depth: MA with epicentral distance only ─────────────────────────────────────────────────────────────
t_obs = E.time.to_numpy()
W, _ = weights(t_obs)
dep0 = E.copy()
ri, rj, ra = [], [], []
lat, lon = ns["ulat"], ns["ulon"]
for j0 in range(0, len(E), 400):
    j = np.arange(j0, min(j0 + 400, len(E)))
    ii, jj = np.meshgrid(np.arange(len(U)), j, indexing="ij")
    ii, jj = ii.ravel(), jj.ravel()
    r_epi = np.sqrt(np.maximum(rhypo(ii, jj) ** 2 - E.depth.to_numpy()[jj] ** 2, 0))
    I0 = design(E.mag.to_numpy()[jj], r_epi) @ coef
    k = I0 >= I_FLOOR
    ri.append(ii[k]), rj.append(jj[k]), ra.append(10 ** ((I0[k] - 6) / WALD))
K0 = sparse.csr_matrix((np.concatenate(ra), (np.concatenate(ri), np.concatenate(rj))), shape=KA.shape)
MA0 = K0 @ W
pos = (MA > 0) | (MA0 > 0)
ratio = MA0[pos] / np.where(MA[pos] > 0, MA[pos], np.nan)
log.info(f"depth check: kernel pairs at I >= 5 with depth {KA.nnz:,} vs epicentral only {K0.nnz:,}; unit-waves with "
         f"exposure {int(pos.sum()):,}; MA(no depth)/MA median {np.nanmedian(ratio):.2f}, p90 {np.nanquantile(ratio, .9):.2f}; "
         f"share changing > 25% {np.nanmean(np.abs(ratio - 1) > .25):.3f}; exposed only when depth ignored "
         f"{int(((MA0 > 0) & (MA == 0)).sum()):,} unit-waves")
dd = E.depth.to_numpy()
depth_w = (KA.multiply(dd[None, :]) @ W) / np.where(MA > 0, MA, np.nan)          # amplitude-weighted mean depth
dfq = pd.DataFrame({"kedalaman_rata2": depth_w[pos], "rasio": MA0[pos] / np.where(MA[pos] > 0, MA[pos], np.nan)}).dropna()
dfq["kelompok"] = pd.cut(dfq.kedalaman_rata2, [0, 30, 70, 150, 700])
T2 = dfq.groupby("kelompok", observed=True).rasio.agg(["size", "median"])
T2.to_csv(TAB / "p09_kedalaman.csv")
log.info("MA(no depth) / MA by amplitude-weighted depth of the quakes reaching the unit:\n" + T2.round(2).to_string())

# ── 3. frequency ─────────────────────────────────────────────────────────────────────────────────────────────
KB = KA.copy()
KB.data[:] = 1.0                                                           # 1 per quake reaching I >= 5
n_disc = KB @ W
abar = np.where(n_disc > 0, MA / np.where(n_disc > 0, n_disc, 1), np.nan)
p = MA > 0
lma, ln, la = np.log(MA[p]), np.log(n_disc[p]), np.log(abar[p])
c = np.cov(np.vstack([lma, ln, la]))
share_n, share_a = (c[0, 1]) / c[0, 0], (c[0, 2]) / c[0, 0]
W15 = (W > 0).astype(float)
cnt5, cnt6 = KB @ W15, KN @ W15
F = pd.DataFrame({"wave": np.repeat([WAVES], len(U), axis=0).ravel(), "n_I5": cnt5.ravel(), "n_I6": cnt6.ravel()})
TF = pd.concat([F.groupby("wave").n_I5.apply(lambda s: s.clip(upper=5).value_counts().sort_index()).unstack(fill_value=0)
                .add_prefix("I>=5: "),
                F.groupby("wave").n_I6.apply(lambda s: s.clip(upper=3).value_counts().sort_index()).unstack(fill_value=0)
                .add_prefix("I>=6: ")], axis=1)
TF.to_csv(TAB / "p09_frekuensi.csv")
log.info(f"frequency: var share of log MA from log(number of quakes) {share_n:.3f}, from log(mean amplitude) "
         f"{share_a:.3f} (unit-waves with MA > 0: {int(p.sum()):,}); corr(MA, n) {np.corrcoef(MA[p], n_disc[p])[0, 1]:.3f}")
log.info("count of quakes reaching the unit in the 15-year window (5 = 5+, 3 = 3+):\n" + TF.to_string())

# ── 4. dose panels ───────────────────────────────────────────────────────────────────────────────────────────
def cumw(times: np.ndarray) -> np.ndarray:
    """Quake x wave indicator: quake before the enumeration start of the wave (all since 2000)."""
    return np.column_stack([(times < np.datetime64(ENUM[w])).astype(float) for w in WAVES])


C = KA @ cumw(t_obs)
rng = np.random.default_rng(SEED)
sC = np.zeros_like(C)
for r in range(NDRAW):
    sC += KA @ cumw(rng.permutation(t_obs))
muC = sC / NDRAW
log.info(f"cumulative dose C: units with C = 0 in 2024 {int((C[:, -1] == 0).sum()):,}; units whose C changes "
         f"between waves at least once {int((np.diff(C, axis=1) > 0).any(axis=1).sum()):,}; corr(C, muC) "
         f"{np.corrcoef(C.ravel(), muC.ravel())[0, 1]:.3f}")
X = pd.concat([pd.DataFrame({"uid": U.uid, "wave": w, "C": C[:, k], "muC": muC[:, k], "MAx": MA[:, k] - mu[:, k]})
               for k, w in enumerate(WAVES)], ignore_index=True)
for nm, b in {"B05": 2005, "B08": 2008, "B11": 2011}.items():
    S = pd.read_stata(CLEAN / f"p04_ide3_krb_{nm}.dta", columns=["uid", "t", "wave", "prov", "kabn", "y"])
    S = S.merge(X, on=["uid", "wave"], how="left", validate="1:1")
    assert S.C.notna().all()
    sc = S.C.std()
    S["C_sd"], S["muC_sd"], S["Cx_sd"] = S.C / sc, S.muC / sc, (S.C - S.muC) / sc
    S["MAx_sd"] = S.MAx / S.MAx.std()
    S["C_sdval"] = sc
    first = S[S.t == 1].set_index("uid").C
    S["C0_pos"] = S.uid.map(first > 0).astype(int)
    stay = S.groupby("uid").C.apply(lambda s: s.nunique() == 1)
    log.info(f"{nm}: units {S.uid.nunique():,}; period-one dose zero {int((first == 0).sum()):,}; dose never changes "
             f"in the set {int(stay.sum()):,}; SD C {sc:.3f}")
    p_ = CLEAN / f"p09_dosis_krb_{nm}.dta"
    S.to_stata(p_, write_index=False, version=118)
    log.info(f"written {p_.name} rows {len(S):,} sha256 {hashlib.sha256(p_.read_bytes()).hexdigest()[:16]}")
log.info("# done")
