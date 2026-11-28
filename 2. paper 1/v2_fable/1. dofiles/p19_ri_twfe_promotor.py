"""
p19_ri_twfe_promotor.py  (v2_fable; deviation D57, logged in log_deviasi_v3.md before this code)
-----------------------
Earthquake-level inference for the continuous TWFE with the promotor's exposure (since 1990; p17 `prom`):
randomization inference over 2,000 counterfactual earthquake histories (scheme S3: Gardner-Knopoff sequence start
dates permuted within Slab2 zone, within-sequence offsets kept). In each draw the promotor exposure
  Gempa_it = sum_k 2^(-age/6) M_k / max(d_ik, 10 km)^2  (0 < age <= 15) and its new component
is recomputed from the dense kernel M/max(d,10)^2 (balanced high-hazard units x catalogue quakes), and the TWFE
regressions of p18 are re-estimated: static (per 1 SD of the index) and distributed lag on the new component (F1 =
quakes after the enumeration, placebo; L0; L1; L2; per 1 SD of the new component), with unit + wave (N) or
unit + province x wave (P) effects. Within-province two-way demeaning is exact for the balanced panel.
Reported: observed coefficient, mean and SD over draws, recentred estimate (observed - mean), two-sided RI p
(|b_draw - mean| >= |b_obs - mean|), approximate interval recentred +- t16 x SD.
Sets: B11 main; B05, B08 (units with a missing outcome dropped). Check: observed = p18 version 1990 (B11).
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p17_perlakuan_tiga_v4.parquet, p04_ide3_krb_B05,B08,B11.dta},
        5. output/tables/p18_twfe_promotor.csv (check)
Output: 5. output/tables/{p19_ri_twfe_promotor.csv, p19_tarikan_promotor.csv}; 2. log/p19_ri_twfe_promotor.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p19_ri_twfe_promotor.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p19_ri_twfe_promotor")
NDRAW, SEED = 2000, 20261205
TQ = stats.t.ppf(0.975, 16)

Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID_ALL, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
qlat, qlon, EN, WAVES = np.radians(Z["qlat"]), np.radians(Z["qlon"]), Z["enum_days"], list(Z["waves"])
NW = len(WAVES)

SETS = {}
for s in ("B11", "B05", "B08"):
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{s}.dta", columns=["uid", "wave", "prov", "y"])
    Yw = S.pivot(index="uid", columns="wave", values="y")
    Yw = Yw[Yw.notna().all(axis=1)]
    prov = S.drop_duplicates("uid").set_index("uid").prov.reindex(Yw.index).to_numpy()
    SETS[s] = dict(uid=Yw.index.to_numpy(), Y=Yw.to_numpy(float), prov=prov, cols=[WAVES.index(w) for w in Yw.columns])
    log.info(f"{s}: units {len(Yw):,}, waves {list(Yw.columns)}")
UNITS = np.sort(SETS["B05"]["uid"].tolist() + [u for u in SETS["B11"]["uid"] if u not in set(SETS["B05"]["uid"])])
rows = pd.Index(UID_ALL).get_indexer(UNITS)
assert (rows >= 0).all()
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])

# dense kernel M / max(d, 10)^2, float32
KD = np.empty((len(UNITS), len(tq)), np.float32)
for i0 in range(0, len(UNITS), 2000):
    sl = slice(i0, min(i0 + 2000, len(UNITS)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    KD[sl] = (mag[None, :] / np.maximum(d, 10.0) ** 2).astype(np.float32)
log.info(f"dense kernel {KD.shape[0]:,} x {KD.shape[1]:,} ({KD.nbytes / 1e6:.0f} MB)")


def weights(t: np.ndarray) -> np.ndarray:
    """Quake x (total, new) x waves, as p17."""
    W = np.zeros((len(t), 2 * NW), np.float32)
    for c in range(NW):
        age = (EN[c] - t) / 365.25
        ok = (age > 0) & (age <= 15)
        g = np.where(ok, 2.0 ** (-np.where(ok, age, 0.0) / 6), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        W[:, c] = g
        W[:, NW + c] = np.where(ok & (t > prev), g, 0.0)
    return W


def exposure(t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    X = (KD @ weights(t)).astype(float)
    return X[:, :NW], X[:, NW:]


G0, B0 = exposure(tq)
P17 = pd.read_parquet(K.CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "prom", "prom_baru"])
ref = P17.pivot(index="uid", columns="wave", values="prom").reindex(index=UNITS, columns=WAVES).to_numpy()
d = np.nanmax(np.abs(ref - G0) / np.maximum(ref, 1e-12))
log.info(f"check: promotor exposure from the float32 kernel vs p17, max relative difference {d:.1e}")
assert d < 1e-5

upos = pd.Index(UNITS)


def demean(X: np.ndarray, prov: np.ndarray, fe: str) -> np.ndarray:
    Xi = X - X.mean(-1, keepdims=True)
    if fe == "N":
        return Xi - Xi.mean(0, keepdims=True)
    out = np.empty_like(Xi)
    for p in np.unique(prov):
        m = prov == p
        out[m] = Xi[m] - Xi[m].mean(0, keepdims=True)
    return out


def stats_for(G: np.ndarray, B: np.ndarray, sd_obs: dict) -> dict:
    out = {}
    for s, P in SETS.items():
        r = upos.get_indexer(P["uid"])
        g = G[r][:, P["cols"]] / sd_obs[(s, "g")]
        for fe in ("N", "P"):
            yt = demean(P["Y"], P["prov"], fe)
            x = demean(g, P["prov"], fe)
            out[(s, fe, "statis")] = float((yt * x).sum() / (x * x).sum())
        # distributed lag on the waves that have F1 and L2 (2011-2021), full-series leads/lags of the new component
        bb = B[r] / sd_obs[(s, "b")]
        wv = [c for c in range(2, NW - 1)]
        if not all(c in P["cols"] for c in wv):
            continue
        yc = P["Y"][:, [P["cols"].index(c) for c in wv]]
        regs = [bb[:, [c + 1 for c in wv]], bb[:, wv], bb[:, [c - 1 for c in wv]], bb[:, [c - 2 for c in wv]]]
        for fe in ("N", "P"):
            yt = demean(yc, P["prov"], fe)
            A = np.column_stack([demean(x, P["prov"], fe).ravel() for x in regs])
            b = np.linalg.lstsq(A, yt.ravel(), rcond=None)[0]
            for k, nm in enumerate(("F1", "L0", "L1", "L2")):
                out[(s, fe, nm)] = float(b[k])
    return out


SD = {}
for s, P in SETS.items():
    r = upos.get_indexer(P["uid"])
    SD[(s, "g")] = float(np.std(G0[r][:, P["cols"]], ddof=1))
    SD[(s, "b")] = float(np.std(B0[r][:, P["cols"]], ddof=1))
obs = stats_for(G0, B0, SD)
P18 = pd.read_csv(K.TAB / "p18_twfe_promotor.csv")
P18 = P18[(P18.set == "B11") & (P18.versi == 1990)].set_index(["spek", "koef"]).b
for fe in ("N", "P"):
    for k in ("statis", "F1", "L0", "L1", "L2"):
        d = abs(obs[("B11", fe, k)] - P18[(fe, k)])
        log.info(f"check B11 {fe} {k}: p19 {obs[('B11', fe, k)]:.6f} vs p18 {P18[(fe, k)]:.6f} (diff {d:.1e})")
        assert d < 1e-3

heads = np.unique(seq)
head_zone = zones[heads]
offset = tq - tq[seq]
pos_of_head = {h: n for n, h in enumerate(heads)}
member_head = np.array([pos_of_head[h] for h in seq])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}
rng = np.random.default_rng(SEED)
draws = []
for b in range(NDRAW):
    hstart = tq[heads].copy()
    for idx in head_by_zone.values():
        hstart[idx] = tq[heads][rng.permutation(idx)]
    G, B = exposure(hstart[member_head] + offset)
    draws.append(stats_for(G, B, SD))
    if (b + 1) % 250 == 0:
        log.info(f"  {b + 1}/{NDRAW} draws")
DR = pd.DataFrame(draws)
DR.columns = ["|".join(c) for c in DR.columns]
DR.to_csv(K.TAB / "p19_tarikan_promotor.csv", index=False)
rows_out = []
for key, v in obs.items():
    d = DR["|".join(key)].to_numpy()
    m, sd = d.mean(), d.std(ddof=1)
    rows_out.append(dict(set=key[0], spek=key[1], koef=key[2], b_teramati=v, rata_tarikan=m, sd_tarikan=sd,
                         b_rekentering=v - m, lo=v - m - TQ * sd, hi=v - m + TQ * sd,
                         p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-15).mean()),
                         p_ri_tanpa_pusat=float((np.abs(d) >= abs(v) - 1e-15).mean())))
R = pd.DataFrame(rows_out)
R.to_csv(K.TAB / "p19_ri_twfe_promotor.csv", index=False)
with pd.option_context("display.width", 200):
    log.info("randomization inference (per 1 SD; S3, 2,000 draws):\n" + R.round(4).to_string(index=False))
log.info("# done")
