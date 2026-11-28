"""
p14_paparan_v41.py  (v2_fable; deviation D52, response to the external assessment)
-----------------------------------------------------------------------------------
Exposure v4.1 = v4 (p12: STREC/Slab2 regime, ps2ff distance, Zhao 2006 PGA with Vs30, Worden 2012 MMI) with:
 1. catalogue from 1990-01-01, so the 15-year window is complete for every PODES wave (no left truncation);
 2. earthquake sequences by Gardner & Knopoff (1974) declustering (windows as in OpenQuake hmtk; aftershocks only);
 3. Borusyak-Hull expected exposure under three assignment schemes, 2,000 draws each:
      S1 global permutation of quake dates (as before);
      S2 permutation of quake dates within tectonic zone (Slab2 zone; quakes outside any slab form one zone);
      S3 permutation of SEQUENCE start dates within zone, keeping each quake's offset from its sequence start.
Gempa_it = sum_{k: 0 < age <= 15} 2^(-age/6) PGA_ik 1{MMI_ik >= 5}. No outcome is read.
Input (read only): as p12 (re-executed up to the ShakeMap validation block with START = 1990).
Output: 4. cleandata/p14_paparan_v41.parquet (uid, wave, Gempa, mu_S1, mu_S2, mu_S3, N15),
        4. cleandata/p14_gempa_rangkaian.csv (quake, zone, sequence; no unit codes),
        5. output/tables/p14_skema_bh.csv; 2. log/p14_paparan_v41.log
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p14_paparan_v41.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p14")

src = (V2 / "1. dofiles/p12_paparan_gmpe.py").read_text()
cut = src.index("# ── validation against ShakeMap")
part = (src[:cut].replace('mode="w"', 'mode="a"').replace("p12_paparan_gmpe.log", "p14_paparan_v41.log")
        .replace('START = pd.Timestamp("2000-01-01")', 'START = pd.Timestamp("1990-01-01")')
        .replace('E[["id", "time", "latitude", "longitude", "depth", "mag", "regime", "slab_zone", "slab_depth"]].to_csv(\n'
                 '    CLEAN / "p12_gempa_rezim.csv", index=False)', "pass"))
assert 'START = pd.Timestamp("1990-01-01")' in part and '"p12_gempa_rezim.csv", index=False' not in part
ns: dict = {"__name__": "p12_part"}
exec(compile(part, "p12_part", "exec"), ns)
E, U, WAVES, ENUM, ground = ns["E"], ns["U"], ns["WAVES"], ns["ENUM"], ns["ground"]
log.info(f"v4.1 quake pool 1990-01-01 to {ENUM[2024]:%Y-%m-%d}: {len(E):,}; regimes "
         + str(E.regime.map({0: 'kerak', 1: 'antarmuka', 2: 'intraslab'}).value_counts().to_dict()))

# ── Gardner-Knopoff declustering (aftershocks only) ─────────────────────────────────────────────────────────
mag, tdays = E.mag.to_numpy(), (E.time - E.time.min()).dt.total_seconds().to_numpy() / 86400
lat, lon = np.radians(E.latitude.to_numpy()), np.radians(E.longitude.to_numpy())
L = 10 ** (0.1238 * mag + 0.983)
T = np.where(mag >= 6.5, 10 ** (0.032 * mag + 2.7389), 10 ** (0.5409 * mag - 0.547))
seq = np.full(len(E), -1)
for j in np.argsort(-mag, kind="stable"):                       # largest first
    if seq[j] >= 0:
        continue
    seq[j] = j
    dt = tdays - tdays[j]
    cand = np.flatnonzero((seq < 0) & (dt >= 0) & (dt <= T[j]))
    if len(cand):
        h = (np.sin((lat[cand] - lat[j]) / 2) ** 2
             + np.cos(lat[j]) * np.cos(lat[cand]) * np.sin((lon[cand] - lon[j]) / 2) ** 2)
        d = 2 * 6371.0088 * np.arcsin(np.sqrt(h))
        seq[cand[d <= L[j]]] = j
E["seq"] = seq
E["zone"] = np.where(E.slab_zone.astype(str) == "", "luar_slab", E.slab_zone.astype(str))
sz = E.groupby("seq").size()
log.info(f"sequences {sz.size:,} for {len(E):,} quakes; quakes in multi-quake sequences {int(sz[sz > 1].sum()):,}; "
         f"largest sequences: " + str(sz.sort_values(ascending=False).head(5).rename(
             lambda j: f"M{mag[j]:.1f} {E.time.iloc[j]:%Y-%m}").to_dict()))
log.info("quakes by zone: " + str(E.zone.value_counts().to_dict()))
E[["id", "time", "mag", "depth", "regime", "zone", "seq"]].to_csv(CLEAN / "p14_gempa_rangkaian.csv", index=False)

# ── kernel (as p12) ─────────────────────────────────────────────────────────────────────────────────────────
ri, rj, rp, rs = [], [], [], []
for j0 in range(0, len(E), 300):
    j = np.arange(j0, min(j0 + 300, len(E)))
    ii, jj = np.meshgrid(np.arange(len(U)), j, indexing="ij")
    ii, jj = ii.ravel(), jj.ravel()
    pga, mmi = ground(ii, jj)
    k = mmi >= 5.0
    ri.append(ii[k]), rj.append(jj[k]), rp.append(pga[k]), rs.append((mmi[k] >= 6.0).astype(float))
ri, rj = np.concatenate(ri), np.concatenate(rj)
KP = sparse.csr_matrix((np.concatenate(rp), (ri, rj)), shape=(len(U), len(E)))
KS = sparse.csr_matrix((np.concatenate(rs), (ri, rj)), shape=(len(U), len(E)))
log.info(f"pairs with predicted MMI >= 5: {KP.nnz:,}; >= 6: {int(KS.sum()):,}")


def wd(times: np.ndarray) -> np.ndarray:
    """Quake x wave discounted window weights 2^(-age/6), 0 < age <= 15."""
    W = np.zeros((len(times), len(WAVES)))
    for c, w in enumerate(WAVES):
        age = (np.datetime64(ENUM[w]) - times) / np.timedelta64(1, "D") / 365.25
        ok = (age > 0) & (age <= 15)
        W[ok, c] = 2.0 ** (-age[ok] / 6)
    return W


t_obs = E.time.to_numpy()
G = KP @ wd(t_obs)
W15 = (wd(t_obs) > 0).astype(float)
N15 = KS @ W15
log.info("window completeness: oldest quake in window by wave " + str(
    {w: str((ENUM[w] - pd.DateOffset(years=15)).date()) for w in WAVES}) + f"; catalogue starts {E.time.min():%Y-%m-%d}")

# ── assignment schemes ───────────────────────────────────────────────────────────────────────────────────────
zones = E.zone.to_numpy()
zone_idx = {z: np.flatnonzero(zones == z) for z in np.unique(zones)}
seq_ids = E.seq.to_numpy()
heads = np.unique(seq_ids)                                      # sequence id = index of its mainshock
head_zone = zones[heads]
offset = t_obs - t_obs[seq_ids]                                  # time since own mainshock (>= 0)
pos_of_head = {h: n for n, h in enumerate(heads)}
member_head = np.array([pos_of_head[h] for h in seq_ids])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}


def draw(scheme: str, rng: np.random.Generator) -> np.ndarray:
    """One counterfactual vector of quake dates."""
    if scheme == "S1":
        return rng.permutation(t_obs)
    t = t_obs.copy()
    if scheme == "S2":
        for idx in zone_idx.values():
            t[idx] = t_obs[rng.permutation(idx)]
        return t
    hstart = t_obs[heads].copy()                                 # S3: permute mainshock dates within zone
    for idx in head_by_zone.values():
        hstart[idx] = t_obs[heads][rng.permutation(idx)]
    return hstart[member_head] + offset


MU, STATS = {}, []
for k_s, scheme in enumerate(("S1", "S2", "S3")):
    rng = np.random.default_rng(20261116 + k_s)
    acc = np.zeros_like(G)
    for r in range(2000):
        acc += KP @ wd(draw(scheme, rng))
    MU[scheme] = acc / 2000
    rho = np.corrcoef(G.ravel(), MU[scheme].ravel())[0, 1]
    STATS.append(dict(skema=scheme, korelasi_gempa_mu=rho, varians_dijelaskan=rho ** 2,
                      rerata_mu=MU[scheme].mean(), rerata_gempa=G.mean()))
    log.info(f"{scheme}: corr(Gempa, mu) {rho:.3f}; mean mu {MU[scheme].mean():.4f} vs mean Gempa {G.mean():.4f}")
S = pd.DataFrame(STATS)
for a, b in (("S1", "S2"), ("S1", "S3"), ("S2", "S3")):
    xa, xb = (G - MU[a]).ravel(), (G - MU[b]).ravel()
    S.loc[len(S)] = dict(skema=f"corr(Gempa*_{a}, Gempa*_{b})", korelasi_gempa_mu=np.corrcoef(xa, xb)[0, 1])
S.to_csv(TAB / "p14_skema_bh.csv", index=False)
log.info("schemes:\n" + S.round(3).to_string(index=False))

old = pd.read_parquet(CLEAN / "p12_paparan_gmpe.parquet", columns=["uid", "wave", "MA"])
out = pd.concat([pd.DataFrame({"uid": U.uid, "wave": w, "Gempa": G[:, c], "mu_S1": MU["S1"][:, c],
                               "mu_S2": MU["S2"][:, c], "mu_S3": MU["S3"][:, c], "N15": N15[:, c]})
                 for c, w in enumerate(WAVES)], ignore_index=True)
cmp = out.merge(old, on=["uid", "wave"])
log.info("v4.1 (from 1990) vs v4 (from 2000), mean Gempa by wave: " + str(
    cmp.groupby("wave")[["Gempa", "MA"]].mean().round(4).to_dict("index")))
log.info("N15 (>= VI in 15 y) in 2005 and 2024: " + str(
    {w: out[out.wave == w].N15.clip(upper=3).value_counts().sort_index().to_dict() for w in (2005, 2024)}))
out.to_parquet(CLEAN / "p14_paparan_v41.parquet", index=False)
log.info("# done")
