"""
p17_perlakuan_tiga_v4.py  (v2_fable; deviation D54, logged in log_deviasi_v3.md before this code)
------------------------
Three earthquake treatment variables built with ONE set of rules, data only (no outcome is read):
  MMI   = sum_k w_kt * max(0, MMI_ik - 5)            ShakeMap mean MMI over the unit (c11; 0 outside a footprint)
  PROM  = sum_k w_kt * M_k / max(d_ik, 10 km)^2       promotor's formula (p03): ComCat magnitude, epicentral distance
  PGA   = sum_k w_kt * PGA_ik * 1{MMI_hat_ik >= 5}    exposure v4.1 (p14): Zhao 2006, ps2ff, Vs30, STREC/Slab2
  w_kt  = 2^(-a_kt/6) for 0 < a_kt <= 15 years, a_kt = age of quake k at the start of the wave-t enumeration;
          quakes since 1990-01-01 (catalogue: ComCat M >= 5 up to the 2024 enumeration start).
Components: BARU (quakes since the previous enumeration start; 2005: the 3 years before), LAMA = total - BARU,
DEPAN (quakes after the wave-t enumeration start up to the next one, weight 1; placebo; missing for 2024).
Borusyak-Hull expectation mu (scheme S3: Gardner-Knopoff sequence start dates permuted within Slab2 zone, offsets
within sequences kept; 2,000 draws, seed 20261118 = p14). Exposure is linear in the quake weights, so
mu_it = sum_k K_ik E[w_kt(draw)]: the draws give E[w] per quake, and mu needs one product with each kernel.
ShakeMap events are matched to catalogue quakes by id, then by time (<= 120 s) and distance (<= 100 km); an
unmatched event is its own sequence in the zone of the nearest catalogue epicentre and its expected weight is exact
(uniform over the zone's sequence start dates, itself included).
Population: the 46,882 hazard-zone (KRB 3-4) units; flags krb_high and seimbang (the 17,505 units of the p04 panels).
Checks: PGA total and its mu equal p14 on the 17,505 units (<= 1e-10).
Input : as p14 (via p12/p14 code); 4. cleandata/{d21b_krb_satuan_v3.dta, c11_mmi_satuan_gempa_CAS26.parquet,
        c11_mmi_gempa_ringkas_CAS26.parquet, p14_paparan_v41.parquet, p04_ide3_krb_B05.dta}
Output: 4. cleandata/p17_perlakuan_tiga_v4.parquet (uid, wave, flags, 3 treatments x 4 components, their mu),
        4. cleandata/p17_kernel_tiga_v4.npz (sparse MMI and PGA kernels, quake meta) for randomization inference,
        5. output/tables/p17_ringkas_perlakuan_v4.csv; 2. log/p17_perlakuan_tiga_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p17_perlakuan_tiga_v4.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
SCR_OLD = "/private/tmp/claude-501/-Users-billytulungen/dcbbca04-14e3-49e9-a913-2bbcf2310897/scratchpad/slab2"
SCR_NEW = "/private/tmp/claude-501/-Users-billytulungen/d88d0e90-4801-48ea-82d4-2fcefd110620/scratchpad/slab2"
P04_OLD = 'P04 = pd.read_stata(CLEAN / "p04_ide3_krb_B05.dta", columns=["uid"])'
P04_NEW = 'P04 = pd.read_stata(CLEAN / "d21b_krb_satuan_v3.dta").query("krb_sedang_tinggi == 1")[["uid"]]'
NDRAW, SEED = 2000, 20261118

# ── catalogue, sequences and the PGA kernel: p14's own code, on the 46,882 units ─────────────────────────────
src = (V2 / "1. dofiles/p14_paparan_v41.py").read_text()
head = src[src.index("import logging"):src.index("# ── assignment schemes")]
old_chain = '.replace("p12_paparan_gmpe.log", "p14_paparan_v41.log")'
assert head.count(old_chain) == 1
new_chain = (f'.replace("p12_paparan_gmpe.log", "p17_perlakuan_tiga_v4.log").replace({SCR_OLD!r}, {SCR_NEW!r})'
             f'.replace({P04_OLD!r}, {P04_NEW!r})')
head = (head.replace(old_chain, new_chain)
        .replace('"2. log/p14_paparan_v41.log"', '"2. log/p17_perlakuan_tiga_v4.log"')
        .replace('log = logging.getLogger("p14")', 'log = logging.getLogger("p17")')
        .replace('E[["id", "time", "mag", "depth", "regime", "zone", "seq"]].to_csv(CLEAN / "p14_gempa_rangkaian.csv", '
                 'index=False)', "pass"))
assert "p14_gempa_rangkaian.csv" not in head and P04_OLD in (V2 / "1. dofiles/p12_paparan_gmpe.py").read_text()
ns: dict = {"__name__": "p17"}
exec(compile(head, "p14_head", "exec"), ns)
log, KP, E, U, WAVES, ENUM, wd = ns["log"], ns["KP"], ns["E"], ns["U"], ns["WAVES"], ns["ENUM"], ns["wd"]
assert len(U) == 46882, len(U)
NW, NU, NQ = len(WAVES), len(U), len(E)
T0 = np.datetime64("1990-01-01")
tq = ((E.time.to_numpy() - T0) / np.timedelta64(1, "D")).astype(float)
EN = np.array([(np.datetime64(ENUM[w]) - T0) / np.timedelta64(1, "D") for w in WAVES], float)
log.info(f"p17: units {NU:,}; quakes {NQ:,}; PGA pairs with MMI >= 5: {KP.nnz:,}")


def weights(t: np.ndarray) -> np.ndarray:
    """Quake x (4 components x NW): total, BARU, LAMA, DEPAN (DEPAN of the last wave = 0, set missing later)."""
    W = np.zeros((len(t), 4 * NW))
    for c in range(NW):
        age = (EN[c] - t) / 365.25
        ok = (age > 0) & (age <= 15)
        g = np.where(ok, 2.0 ** (-np.where(ok, age, 0.0) / 6), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        new = np.where(ok & (t > prev), g, 0.0)
        W[:, c], W[:, NW + c], W[:, 2 * NW + c] = g, new, g - new
        if c < NW - 1:
            W[:, 3 * NW + c] = ((t > EN[c]) & (t <= EN[c + 1])).astype(float)
    return W


# ── S3 draws: expected weights per catalogue quake (same rng stream as p14) ─────────────────────────────────
zones, seq = E.zone.to_numpy(), E.seq.to_numpy()
heads = np.unique(seq)
head_zone = zones[heads]
offset = tq - tq[seq]
pos_of_head = {h: n for n, h in enumerate(heads)}
member_head = np.array([pos_of_head[h] for h in seq])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}
rng = np.random.default_rng(SEED)
OMEGA = np.zeros((NQ, 4 * NW))
for _ in range(NDRAW):
    hstart = tq[heads].copy()
    for idx in head_by_zone.values():
        hstart[idx] = tq[heads][rng.permutation(idx)]
    OMEGA += weights(hstart[member_head] + offset)
OMEGA /= NDRAW
WOBS = weights(tq)
log.info(f"S3 expected weights from {NDRAW} draws (seed {SEED})")


def finish(M: np.ndarray) -> np.ndarray:
    M = np.asarray(M, float).reshape(-1, 4, NW).copy()
    M[:, 3, NW - 1] = np.nan
    return M


# ── PGA (v4.1) ───────────────────────────────────────────────────────────────────────────────────────────────
PGA, MU_PGA = finish(KP @ WOBS), finish(KP @ OMEGA)

# ── promotor: M / max(d, 10)^2 for every pair, in chunks (dense kernel not stored) ───────────────────────────
qlat, qlon = np.radians(E.latitude.to_numpy()), np.radians(E.longitude.to_numpy())
ulat, ulon = np.radians(U.lat.to_numpy()), np.radians(U.lon.to_numpy())
mag = E.mag.to_numpy()
PROM, MU_PROM = np.zeros((NU, 4 * NW)), np.zeros((NU, 4 * NW))
for i0 in range(0, NU, 2000):
    sl = slice(i0, min(i0 + 2000, NU))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    Kc = mag[None, :] / np.maximum(d, 10.0) ** 2
    PROM[sl], MU_PROM[sl] = Kc @ WOBS, Kc @ OMEGA
PROM, MU_PROM = finish(PROM), finish(MU_PROM)
log.info("promotor kernel done (chunks of 2,000 units)")

# ── MMI (ShakeMap) ───────────────────────────────────────────────────────────────────────────────────────────
R = pd.read_parquet(CLEAN / "c11_mmi_gempa_ringkas_CAS26.parquet", columns=["event_id", "time_utc", "lat", "lon", "mag"])
R["t"] = (pd.to_datetime(R.time_utc, utc=True, format="ISO8601").dt.tz_localize(None).to_numpy() - T0) / np.timedelta64(1, "D")
R = R[(R.t >= 0)].reset_index(drop=True)
idpos = pd.Series(np.arange(NQ), index=E.id.astype(str))
R["j"] = R.event_id.map(idpos)
by_id = int(R.j.notna().sum())
rl, rn = np.radians(R.lat.to_numpy()), np.radians(R.lon.to_numpy())
for r in np.flatnonzero(R.j.isna().to_numpy()):
    hh = (np.sin((qlat - rl[r]) / 2) ** 2 + np.cos(rl[r]) * np.cos(qlat) * np.sin((qlon - rn[r]) / 2) ** 2)
    dist = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(hh, 0, 1)))
    cand = np.flatnonzero((np.abs(tq - R.t[r]) * 86400 <= 120) & (dist <= 100))
    if len(cand):
        R.loc[r, "j"] = cand[np.argmin(dist[cand])]
    else:
        R.loc[r, "zone_near"] = zones[int(np.argmin(dist))]
by_time = int(R.j.notna().sum()) - by_id
log.info(f"ShakeMap events {len(R):,}: matched by id {by_id:,}, by time/distance {by_time:,}, own sequence "
         f"{int(R.j.isna().sum()):,}")
OM_R = np.zeros((len(R), 4 * NW))
W_R = weights(R.t.to_numpy())
for r in range(len(R)):
    if pd.notna(R.j[r]):
        OM_R[r] = OMEGA[int(R.j[r])]                              # the matched catalogue quake's expected weights
    else:
        z = R.zone_near[r]
        starts = np.append(tq[heads][head_zone == z], R.t[r])
        OM_R[r] = weights(starts).mean(0)
M = pd.read_parquet(CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
M = M[M.mmi_mean > 5]
upos = pd.Series(np.arange(NU), index=U.unit_id.astype(str))
rpos = pd.Series(np.arange(len(R)), index=R.event_id)
M = M[M.unit_id.isin(upos.index) & M.event_id.isin(rpos.index)]
KM = sparse.csr_matrix(((M.mmi_mean - 5).to_numpy(), (upos[M.unit_id].to_numpy(), rpos[M.event_id].to_numpy())),
                       shape=(NU, len(R)))
MMI, MU_MMI = finish(KM @ W_R), finish(KM @ OM_R)
log.info(f"MMI kernel: unit x event pairs with MMI > 5: {KM.nnz:,}")

# ── checks against p14 ───────────────────────────────────────────────────────────────────────────────────────
P14 = pd.read_parquet(CLEAN / "p14_paparan_v41.parquet")
rows = pd.Index(U.uid.to_numpy()).get_indexer(np.sort(P14.uid.unique()))
assert (rows >= 0).all()
for col, arr in (("Gempa", PGA), ("mu_S3", MU_PGA)):
    ref = P14.pivot(index="uid", columns="wave", values=col).reindex(columns=WAVES).to_numpy()
    d = float(np.nanmax(np.abs(arr[rows, 0, :] - ref)))
    log.info(f"check {col}: max |p17 - p14| on the 17,505 units = {d:.2e}")
    assert d < 1e-10

# ── output ───────────────────────────────────────────────────────────────────────────────────────────────────
K = pd.read_stata(CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid")
seimbang = set(pd.read_stata(CLEAN / "p04_ide3_krb_B05.dta", columns=["uid"]).uid)
comp = ["", "_baru", "_lama", "_depan"]
frames = []
for c, w in enumerate(WAVES):
    df = pd.DataFrame({"uid": U.uid.to_numpy(), "wave": w})
    for nm, A, MU in (("mmi", MMI, MU_MMI), ("prom", PROM, MU_PROM), ("pga", PGA, MU_PGA)):
        for k, sfx in enumerate(comp):
            df[f"{nm}{sfx}"] = A[:, k, c]
            df[f"mu_{nm}{sfx}"] = MU[:, k, c]
    frames.append(df)
OUT = pd.concat(frames, ignore_index=True)
OUT["krb_high"] = OUT.uid.map(K.krb_high).astype(int)
OUT["seimbang"] = OUT.uid.isin(seimbang).astype(int)
OUT.to_parquet(CLEAN / "p17_perlakuan_tiga_v4.parquet", index=False)
np.savez_compressed(CLEAN / "p17_kernel_tiga_v4.npz",
                    pga_data=KP.data, pga_indices=KP.indices, pga_indptr=KP.indptr,
                    mmi_data=KM.data, mmi_indices=KM.indices, mmi_indptr=KM.indptr,
                    nu=NU, nq=NQ, nr=len(R), uid=U.uid.to_numpy(), tq=tq, zone=zones.astype(str), seq=seq, mag=mag,
                    qlat=E.latitude.to_numpy(), qlon=E.longitude.to_numpy(), ulat=U.lat.to_numpy(),
                    ulon=U.lon.to_numpy(), r_t=R.t.to_numpy(), r_j=R.j.fillna(-1).to_numpy(int),
                    r_zone=R.get("zone_near", pd.Series([""] * len(R))).fillna("").astype(str).to_numpy(),
                    enum_days=EN, waves=np.array(WAVES))

S = []
for nm in ("mmi", "prom", "pga"):
    for sub, m in (("KRB 3-4", OUT.uid.notna()), ("seimbang", OUT.seimbang == 1)):
        x = OUT.loc[m, nm]
        S.append(dict(perlakuan=nm, sampel=sub, rerata=x.mean(), sd=x.std(), p50=x.median(), p90=x.quantile(.9),
                      p99=x.quantile(.99), share_pos=(x > 0).mean(), korelasi_mu=np.corrcoef(x, OUT.loc[m, f"mu_{nm}"])[0, 1]))
Sm = pd.DataFrame(S)
C = OUT[["mmi", "prom", "pga"]].corr(method="spearman")
log.info("summary (unit-waves):\n" + Sm.round(4).to_string(index=False))
log.info("Spearman correlations between the three totals:\n" + C.round(3).to_string())
rc = pd.DataFrame({nm: OUT[nm] - OUT[f"mu_{nm}"] for nm in ("mmi", "prom", "pga")}).corr(method="spearman")
log.info("Spearman correlations between the recentred totals:\n" + rc.round(3).to_string())
Sm.to_csv(TAB / "p17_ringkas_perlakuan_v4.csv", index=False)
log.info(f"wrote p17_perlakuan_tiga_v4.parquet ({len(OUT):,} unit-waves) and p17_kernel_tiga_v4.npz")
log.info("# done")
