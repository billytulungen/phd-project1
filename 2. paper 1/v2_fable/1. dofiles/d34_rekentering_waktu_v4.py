"""
d34_rekentering_waktu_v4.py  (v2_fable; PAP v4 §4, frozen 15 Nov 2026 07:48, sha256 548f1983...)
---------------------------
Time recentering of earthquake exposure (Borusyak and Hull 2023) for the A1 main specification.

Where each earthquake shakes (its unit footprint and MMI) is fixed; WHEN it happens is treated as random. Each of the
153 episodes of c11_episode_CAS26 (Apr 1990 - Sep 2024) is moved as a whole (main date, start, end shifted by one
offset) to a main date drawn uniformly in [1990-01-01, 2025-01-01), independently across episodes, with wrap-around.
For every draw the A1 first-exposure panel is rebuilt with the exact d10 rules (THR = 6): wave that sees the shock,
ambiguity <= 61 days, straddling the recall window, pre-panel drop (Apr 2001 - enum 2005 + 61 d), first exposure,
censoring at the next shock. Observed outcomes are held fixed (sharp null).

Two stages, run separately (PAP v4 §4.6: the gate is read before any statistic that uses the outcome):
  --tahap diagnostik : draws of treatment only (no outcome): mu_i = P(unit is a switcher), centred-variance share V_c,
                       within-province balance of 2005 covariates on 1[G>0] and on 1[G>0] - mu_i. Saves the draws.
  --tahap estimasi   : dCdH-P (d31 dcdh_g, province cells, minc 0 and 30, l = 0, 1, placebo 1) on the observed
                       assignment (identity check against d24) and on every draw; tau_rc = tau_hat - mean(draws);
                       randomization p; approximate interval tau_rc +- t(16) * SD(draws); MDE = 2.8 SD(draws).
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d01_guncangan_v3.parquet,
        c11_episode_CAS26.parquet, d24_kovariat2005_v3.dta}, 5. output/tables/d24_utama_v3.csv
Output: 4. cleandata/d34_tarikan_waktu_v4.npz, 5. output/tables/d34_{diagnostik,keseimbangan,hasil,tarikan}_v4.csv;
        logs 2. log/d34_rekentering_waktu_v4_<tahap>.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d34_rekentering_waktu_v4.py" --tahap diagnostik
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d31_endogenitas_v3 import dcdh_g  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tahap", choices=["diagnostik", "estimasi"], required=True)
ap.add_argument("--B", type=int, default=1000)
TAHAP = ap.parse_args().tahap
B = ap.parse_args().B
log = K.get_log(f"d34_rekentering_waktu_v4_{TAHAP}")
assert (K.QR / "PAP_v4.sha256").read_text().split()[0] == K.sha256(K.QR / "PAP_v4.md"), "PAP v4 changed"
SEED, MINC, T, NW = 20261115, 30, 7, K.NW
ESTAR = 17
TQ = stats.t.ppf(0.975, ESTAR - 1)
LO, HI = np.datetime64("1990-01-01"), np.datetime64("2025-01-01")
DAY = np.timedelta64(1, "D")
AMB = 61
NPZ = K.CLEAN / "d34_tarikan_waktu_v4.npz"


def days(x) -> np.ndarray:
    """datetime64 -> int64 days since 1970-01-01"""
    return (np.asarray(x, dtype="datetime64[ns]").astype("datetime64[D]") - np.datetime64("1970-01-01")) // DAY


# ── population A1 (as d31/d32) ──────────────────────────────────────────────────────────────────────────────────
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov = U1.prov.to_numpy(int)
unit = U1.unit_id.to_numpy()
upos = pd.Series(np.arange(n), index=unit)
log.info(f"A1 population (KRB 3-4): {n:,} units")

# ── shocks (unit x episode, MMI >= VI) with episode start/end ──────────────────────────────────────────────────
EPI = pd.read_parquet(K.CLEAN / "c11_episode_CAS26.parquet", columns=["ep", "start", "end"])
SHall = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet")
main = SHall.groupby("ep").date.agg(["min", "max"])
assert (main["min"] == main["max"]).all(), "main date must be unique per episode"
EPI = EPI.merge(main["min"].rename("main"), left_on="ep", right_index=True, how="left", validate="one_to_one")
assert EPI.main.notna().all() and len(EPI) == 153, len(EPI)
EPI = EPI.sort_values("ep").reset_index(drop=True)
SH = SHall[SHall.unit_id.isin(upos.index)].merge(EPI[["ep", "start", "end"]], on="ep", how="left")
assert SH.start.notna().all()
r_u = upos[SH.unit_id].to_numpy()
r_e = pd.Index(EPI.ep).get_indexer(SH.ep)
r_main, r_start, r_end = days(SH.date), days(SH.start), days(SH.end)
e_main, e_start, e_end = days(EPI.main), days(EPI.start), days(EPI.end)
log.info(f"shock rows in A1 population: {len(SH):,}; episodes touching it: {SH.ep.nunique()} of {len(EPI)}")

ENUM = days(K.ENUM_START.to_numpy())
WS = days(K.WIN_START.to_numpy())
PRE_LO = days(np.array(["2001-04-01"], dtype="datetime64[ns]"))[0]
PRE_HI = ENUM[0] + AMB
LOd, HId = days(np.array([LO]))[0], days(np.array([HI]))[0]
LEN = HId - LOd


def assign(off: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """d10 first-exposure rules (THR 6) for episode offsets `off` (days, one per EPI row).
    Returns G (0 = never, else 0-based wave index of first treated wave), cens (first censored wave index; NW = none),
    drop (bool)."""
    o = off[r_e]
    d, s, e = r_main + o, r_start + o, r_end + o
    g = np.searchsorted(ENUM, d, side="right")
    gs = np.searchsorted(ENUM, s, side="right")
    ge = np.searchsorted(ENUM, e, side="right")
    dist = np.minimum(np.minimum(np.abs(s[:, None] - ENUM[None]).min(1), np.abs(e[:, None] - ENUM[None]).min(1)),
                      np.abs(d[:, None] - ENUM[None]).min(1))
    amb = (dist <= AMB) | (g != ge) | (g != gs)
    gi = np.minimum(g, NW - 1)
    strad = (g < NW) & (e >= WS[gi])
    drop = np.zeros(n, bool)
    drop[np.unique(r_u[(e >= PRE_LO) & (s <= PRE_HI)])] = True
    m = (s > ENUM[0]) & (g < NW)
    idx = np.flatnonzero(m)
    idx = idx[np.lexsort((d[idx], r_u[idx]))]                 # sort by unit, then date
    uu = r_u[idx]
    first = np.r_[True, uu[1:] != uu[:-1]]
    fi = idx[first]
    fu = r_u[fi]
    G = np.zeros(n, int)
    cens = np.full(n, NW, int)
    bad = strad[fi] | amb[fi]
    drop[fu[bad]] = True
    okf = ~bad
    G[fu[okf]] = g[fi[okf]]
    # censoring: first later row (by date) with g > g of the first shock
    gf = np.zeros(n, int)
    gf[fu] = g[fi]
    later = idx[(g[idx] > gf[uu])]
    if len(later):
        lu = r_u[later]
        f2 = np.r_[True, lu[1:] != lu[:-1]]
        li = later[f2]
        lu = r_u[li]
        cg = np.where(amb[li], np.searchsorted(ENUM, s[li] - AMB, side="right"), g[li])
        keep = ~drop[lu] & (G[lu] > 0)
        cens[lu[keep]] = cg[keep]
    G[drop] = 0
    return G, cens, drop


def shifted_offsets(rng: np.random.Generator) -> np.ndarray:
    newm = LOd + rng.integers(0, LEN, size=len(EPI))
    off = newm - e_main
    hi_out = e_end + off >= HId
    off = np.where(hi_out, off - LEN, off)
    lo_out = (e_start + off < LOd) & ~hi_out
    return np.where(lo_out, off + LEN, off)


# identity: offset zero must reproduce the d10 panel
G0, C0, DR0 = assign(np.zeros(len(EPI), int))
ti = np.arange(T)[None, :]
Yraw = wide("y")
Yfe0 = np.where((ti < C0[:, None]) & ~DR0[:, None], Yraw, np.nan)
assert np.array_equal(np.isnan(Yfe0), np.isnan(wide("y_fe"))) and np.allclose(np.nan_to_num(Yfe0),
                                                                                 np.nan_to_num(wide("y_fe")))
assert np.array_equal(np.where(G0 > 0, G0 + 1, 0), U1.G_fe.to_numpy(int))
log.info(f"check: offset-0 assignment reproduces d10 y_fe and G_fe exactly; switchers {int((G0 > 0).sum()):,}, "
         f"dropped {int(DR0.sum()):,}")

if TAHAP == "diagnostik":
    rng = np.random.default_rng(SEED)
    Gb = np.zeros((B, n), np.int8)
    Cb = np.zeros((B, n), np.int8)
    Db = np.zeros((B, n), bool)
    for b in range(B):
        Gb[b], Cb[b], Db[b] = assign(shifted_offsets(rng))
        if (b + 1) % 250 == 0:
            log.info(f"  {b + 1}/{B} draws")
    np.savez_compressed(NPZ, G=Gb, C=Cb, D=Db, uids=uids, seed=SEED)
    s0 = (G0 > 0).astype(float)
    sb = (Gb > 0).astype(float)
    mu = sb.mean(0)
    vc = sb.var(0).sum() / ((s0 - s0.mean()) ** 2).sum()
    drop_mu = Db.mean(0)
    rows = [dict(ukuran="switcher teramati", nilai=int(s0.sum())),
            dict(ukuran="rata-rata switcher per tarikan", nilai=float(sb.sum(1).mean())),
            dict(ukuran="sd switcher per tarikan", nilai=float(sb.sum(1).std(ddof=1))),
            dict(ukuran="satuan dengan 0 < mu < 1", nilai=int(((mu > 0) & (mu < 1)).sum())),
            dict(ukuran="satuan dengan mu = 0", nilai=int((mu == 0).sum())),
            dict(ukuran="mu rata-rata (semua satuan)", nilai=float(mu.mean())),
            dict(ukuran="mu rata-rata switcher teramati", nilai=float(mu[s0 == 1].mean())),
            dict(ukuran="mu rata-rata bukan switcher", nilai=float(mu[s0 == 0].mean())),
            dict(ukuran="pangsa varians terpusat V_c", nilai=float(vc)),
            dict(ukuran="gerbang V_c >= 0,05 lolos", nilai=bool(vc >= 0.05)),
            dict(ukuran="satuan dibuang teramati", nilai=int(DR0.sum())),
            dict(ukuran="rata-rata satuan dibuang per tarikan", nilai=float(Db.sum(1).mean())),
            dict(ukuran="kohort teramati (gelombang: n)", nilai=str(pd.Series(G0[G0 > 0]).map(
                lambda g: K.WAVES[g]).value_counts().sort_index().to_dict())),
            dict(ukuran="kohort rata-rata per tarikan", nilai=str({K.WAVES[g]: round(float((Gb == g).sum(1).mean()), 1)
                                                                 for g in range(1, NW)}))]
    DG = pd.DataFrame(rows)
    DG.to_csv(K.TAB / "d34_diagnostik_v4.csv", index=False)
    log.info("treatment-only diagnostics (no outcome used):\n" + DG.to_string(index=False))
    pd.DataFrame({"uid": uids, "mu": mu, "p_dibuang": drop_mu, "switcher": s0}).to_parquet(
        K.CLEAN / "d34_mu_v4.parquet", index=False)

    # balance of 2005 covariates, within province, on s and on s - mu
    X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)
    cov = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
           "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
    keep = ~DR0
    out = []
    for c in cov:
        x = X[c].to_numpy(float)
        ok = keep & np.isfinite(x)
        df = pd.DataFrame({"x": x[ok], "s": s0[ok], "r": (s0 - mu)[ok], "mu": mu[ok], "p": prov[ok]})
        dm = df[["x", "s", "r", "mu"]] - df.groupby("p")[["x", "s", "r", "mu"]].transform("mean")
        sdx = df.x.std(ddof=1)
        out.append(dict(kovariat=c, n=int(ok.sum()), sd=sdx,
                        selisih_sd_switcher=float((dm.x * dm.s).sum() / (dm.s ** 2).sum() / sdx),
                        selisih_sd_terekentering=float((dm.x * dm.r).sum() / (dm.r ** 2).sum() / sdx),
                        korelasi_mu=float(np.corrcoef(dm.x, dm.mu)[0, 1])))
    BAL = pd.DataFrame(out)
    BAL.to_csv(K.TAB / "d34_keseimbangan_v4.csv", index=False)
    log.info("2005 covariates, within province, in SD of x per unit of regressor: switcher (1[G>0]) vs recentred "
             "(1[G>0] - mu); corr with mu:\n" + BAL.round(3).to_string(index=False))
    log.info("# done (diagnostik)")
    sys.exit(0)

# ── estimasi ────────────────────────────────────────────────────────────────────────────────────────────────────
Z = np.load(NPZ)
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
B = len(Gb)
KEYS = [("Effect_1", "l=0"), ("Effect_2", "l=1"), ("Placebo_1", "k=-2")]


def stat(G: np.ndarray, C: np.ndarray, Dr: np.ndarray) -> dict:
    Y = np.where((ti < C[:, None]) & ~Dr[:, None], Yraw, np.nan)
    D = ((G[:, None] > 0) & (ti >= G[:, None])).astype(int)
    o = {}
    for minc in (0, MINC):
        r = dcdh_g(Y, D, prov, minc=minc, L_=2, P_=1)
        for k, h in KEYS:
            o[f"{h}|{minc}"] = 100 * r[k]
    return o


obs = stat(G0, C0, DR0)
M24 = pd.read_csv(K.TAB / "d24_utama_v3.csv")
M24 = M24[M24.desain == "fe"]
for key, v in obs.items():
    h, minc = key.split("|")
    ref = M24[(M24.aturan_overlap == int(minc)) & (M24.horizon == h)].b.iloc[0]
    assert abs(v - ref) < 1e-6, (key, v, ref)
log.info("check: observed statistics reproduce d24_utama_v3.csv: " + str({k: round(v, 3) for k, v in obs.items()}))
draws = []
for b in range(B):
    draws.append(stat(Gb[b], Cb[b], Db[b]))
    if (b + 1) % 250 == 0:
        log.info(f"  {b + 1}/{B} draws")
DR = pd.DataFrame(draws)
DR.to_csv(K.TAB / "d34_tarikan_v4.csv", index=False)
rows = []
for key, v in obs.items():
    h, minc = key.split("|")
    d = DR[key].to_numpy(float)
    d = d[np.isfinite(d)]
    m, sd = d.mean(), d.std(ddof=1)
    rc = v - m
    ref = M24[(M24.aturan_overlap == int(minc)) & (M24.horizon == h)].iloc[0]
    loo = np.array([ref.loo_min, ref.loo_max]) - m
    rows.append(dict(horizon=h, aturan_overlap=int(minc), tau_hat=v, ci_cv3_lo=ref.lo, ci_cv3_hi=ref.hi,
                     tarikan=len(d), rata_tarikan=m, sd_tarikan=sd, tau_rc=rc, lo_rc=rc - TQ * sd, hi_rc=rc + TQ * sd,
                     p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()),
                     theta_star=abs(rc) + stats.t.ppf(0.95, ESTAR - 1) * sd if h == "k=-2" else np.nan,
                     tanda_stabil_loo=bool(np.all(np.sign(loo) == np.sign(rc))), mde=2.8 * sd))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d34_hasil_v4.csv", index=False)
log.info(f"time recentering, {B} draws, seed {SEED} (pp; interval = tau_rc +- t(16) SD of draws, normal approx.):\n"
         + R.round(3).to_string(index=False))
log.info("# done (estimasi)")
