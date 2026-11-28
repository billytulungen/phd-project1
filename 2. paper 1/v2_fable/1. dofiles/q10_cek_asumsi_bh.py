"""
q10_cek_asumsi_bh.py  (v2_fable; deviation D126, logged BEFORE this code; DIAGNOSTIC, no new main estimate)
--------------------
Checks of the Borusyak and Hull (2023, Econometrica 91(6)) assumptions for index 3 (GMPE-ensemble PGA, reference rock,
no threshold, rupture distance <= 300 km) and index 5 (same, MMI >= V), model M1, spec 1 (unit + wave FE) and spec 2
(unit + province x wave FE), 2011-anchored units, KRB high (18,819 units x 5 waves).
 (A) exact expected instrument: G = K @ W(t), linear in the quake weights, so mu = K @ E[W(t*)], with E over the S3
     process (sequence-head dates permuted within Slab2 zone) computed exactly; compared with the 2,000-draw q06 mu.
 (B) assignment process (BH Assumption 2; Sec. 3.5): r = 1 test (mean G typical among draws), r = mu test;
     head rate 1990-1999 vs 2000-2024 per zone (exact binomial) and head magnitudes by period (Mann-Whitney);
     Mantel (1967) space-time test of heads within zone: Spearman correlation of distance and |time gap|, 999 perms.
 (C) balance (BH Assumption 1; Sec. 3.5): recentred post-2011 exposure (waves 2014-2024) on 2011 traits (log
     population, log density, conflict 2011, latitude, longitude; missing -> mean + missing dummy), province x wave
     FE; joint RI with the sum of squared fitted values (BH fn. 30); unrecentred version for comparison.
 (D) RI confidence sets for the IV by test inversion (BH Lemma 2 statistic, sum z~(y - b x) after FE).
 (E) weak mutual dependence (BH Assumption 3): exact per-sequence decomposition of the recentred instrument,
     identifying-variance shares s_k, effective number 1/sum s_k^2, reduced-form contribution per sequence.
 (F) estimand weights E[(M z~)_it z~_it] (BH Sec. 3.6; Borusyak and Hull 2024, AEA P&P 114): share negative, by wave,
     by province; ex-post weights for comparison.
 (G) double robustness (BH Sec. 3.3): processes P1 (within zone, only among heads dated 2000 or later), P2 (within
     zone x regime), P3 (all zones pooled); exact mu of each, recentred IV and mu-controlled OLS, RI p with 2,000 draws
     of each process; OLS controlling for all four mu at once (RI under P0).
Seeds: P0 draws 20261212 (= q06 RI stream, so q06 RI p must be reproduced), Mantel 20261226, P1/P2/P3 20261227/28/29.
The q06 source is executed for units, outcome, points and the p82 chain (Scordilis patch); no q06 output is written.
Output: 5. output/tables/q10_{1_mu,2_proses,3_mantel,4_seimbang,5_iv_ci,6_rangkaian,7_bobot,8_alternatif,9_tambahan,cek}.csv;
        4. cleandata/q10_tarikan.npz (per-draw statistics, D126a)
"""
import os
import sys
import tempfile
import time
from pathlib import Path

import geopandas as gpd  # noqa: F401  (used by the executed q06 segment)
import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
SMOKE = os.environ.get("Q10_SMOKE", "0") == "1"
log = K.get_log("q10_cek_asumsi_bh" + ("_smoke" if SMOKE else ""))
NRI, NMANTEL = (10, 9) if SMOKE else (2000, 999)
SEED_P0, SEED_MANTEL, SEED_ALT = 20261212, 20261226, {"P1": 20261227, "P2": 20261228, "P3": 20261229}
OUT = Path(os.environ["Q10_OUT"]) if SMOKE else TAB
B11 = [2011, 2014, 2018, 2021, 2024]
GRID = np.round(np.arange(-8.0, 6.0 + 1e-9, 0.005), 3)
CEK = []
T_START = time.time()


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "q10_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    log.info(f"NOTE {butir}: {nilai} {ket}")


def save(nm, df):
    df.to_csv(OUT / f"q10_{nm}.csv", index=False)
    log.info(f"written q10_{nm}.csv ({len(df)} rows)")


# ═════ (0) units, outcome, p82 chain (q06 segment), rock-ensemble kernels ═══════════════════════════════════════
Q6 = (HERE / "q06_indeks_bertahap_2011.py").read_text()
seg = Q6[Q6.index("# ═════ (1) units, population, outcome"):Q6.index('KP = g["KER"]["P"]')]
ns = dict(globals())
exec(compile(seg, "q06_segment", "exec"), ns)
g, ME, EM, N, POP, Y, mem, AT = ns["g"], ns["ME"], ns["EM"], ns["N"], ns["POP"], ns["Y"], ns["mem"], ns["AT"]
ulon, ulat = ns["ulon"], ns["ulat"]
NQ = len(EM)
cB = g["cB"]


def loop(cm_for, sites):
    """All pairs within the p82 distance limit: rows, cols, mean ln PGA of the GMPE set, rupture distance (as q09)."""
    sc, inv, nu = sites
    ri, cj, lv, rr = [], [], [], []
    for j in range(NQ):
        r = g["RP"].loc[EM.id.iloc[j]]
        cm = cm_for(int(r.gset))
        ctxs = list(cm.genctxs([g["rupture"](r)], sc, -1))
        if not ctxs or len(ctxs[0]) == 0:
            continue
        lp = cm.get_mean_stds(ctxs)[0, :, 0, :].mean(0)
        rrup = np.asarray(ctxs[0].rrup, float)
        pos = np.full(nu, -1)
        pos[ctxs[0].sids.astype(int)] = np.arange(len(ctxs[0].sids))
        pp = pos[inv]
        m_ = np.flatnonzero(pp >= 0)
        ri.append(m_.astype(np.int32)), cj.append(np.full(len(m_), j, np.int32))
        lv.append(lp[pp[m_]].astype(np.float32)), rr.append(rrup[pp[m_]].astype(np.float32))
    return np.concatenate(ri), np.concatenate(cj), np.concatenate(lv), np.concatenate(rr)


def spm(v, r, c):
    return sparse.csr_matrix((v, (r, c)), shape=(N, NQ))


log.info("rock ensemble, all pairs with rupture distance")
ri, cj, lv, rr = loop(lambda reg: g["CM"][reg], g["uniq_sites"](ulon, ulat, np.full(N, 760.0)))
pga, mmi = np.exp(lv).astype(np.float32), g["worden"](lv)
m = rr <= 300.0
KER = {"PGA_R": spm(pga[m], ri[m], cj[m])}                            # index 3
m = mmi >= 5.0
KER["PGA_RT"] = spm(pga[m], ri[m], cj[m])                              # index 5
del ri, cj, lv, rr, pga, mmi
NAMA = {"PGA_R": "3. PGA GMPE, batuan, tanpa ambang", "PGA_RT": "5. PGA GMPE, batuan, ambang V"}
for k, v in KER.items():
    note(f"kernel {k}", f"{v.nnz:,} pasangan")
KCSC = {k: v.tocsc() for k, v in KER.items()}

# ── S3 machinery: heads, offsets, weights ─────────────────────────────────────────────────────────────────────
tq, seq, zones = ME["tq"], ME["seq"], ME["zones"]
heads = ME["heads"]
cek("C0 heads are their own heads and the earliest quake of their sequence",
    f"{int((seq[heads] != heads).sum())} / {int((tq - tq[seq] < -1e-9).sum())}", (seq[heads] == heads).all() and (tq - tq[seq] >= -1e-9).all())
hpos = np.searchsorted(heads, seq)
offset = tq - tq[seq]
th = tq[heads]
hz = zones[heads]
hreg = EM.regime.to_numpy()[heads]
hmag = EM.mag.to_numpy()[heads]
hlat, hlon = EM.latitude.to_numpy()[heads], EM.longitude.to_numpy()[heads]
EN11 = U.EN[U.WAVES.index(2011)]
T_END = U.EN[U.WAVES.index(2024)]


def wf(t):
    return ME["w_gmpe"](t, 6.0)[:, cB]


def wpost(t):
    return wf(t) * (t > EN11)[:, None]


GRP = {"P0": [np.flatnonzero(hz == z_) for z_ in np.unique(hz)]}
GRP["P1"] = [ix[th[ix] >= U.T_MULAI] for ix in GRP["P0"]]
GRP["P2"] = [np.flatnonzero((hz == z_) & (hreg == r_)) for z_ in np.unique(hz) for r_ in np.unique(hreg)]
GRP["P2"] = [ix for ix in GRP["P2"] if len(ix)]
GRP["P3"] = [np.arange(len(heads))]
DESK = {"P0": "dasar: di dalam zona Slab2 (S3)", "P1": "di dalam zona, hanya kepala >= 2000 (kepala 1990-an tetap)",
        "P2": "di dalam zona x rezim (kerak/antarmuka/intraslab)", "P3": "lintas semua zona"}


def make_draw(groups):
    def draw(rng):
        hs = th.copy()
        for ix in groups:
            hs[ix] = th[rng.permutation(ix)]
        return hs[hpos] + offset
    return draw


DRAW = {p: make_draw(gr) for p, gr in GRP.items()}
r1, r2 = np.random.default_rng(5), np.random.default_rng(5)
cek("C1 own P0 draw = ME draw of q06 (same stream)", "", np.array_equal(DRAW["P0"](r1), ME["draw"](r2)))


def ew_exact(groups, wfun):
    """Exact E[W(t*)] per quake: mean over the candidate head dates of its group (fixed heads keep their date)."""
    E = wfun(tq).copy()
    for ix in groups:
        dates = th[ix]
        qj = np.flatnonzero(np.isin(hpos, ix))
        for ch in np.array_split(qj, max(1, int(np.ceil(len(qj) * len(dates) / 2e6)))):
            T = (dates[:, None] + offset[ch][None, :]).ravel()
            E[ch] = wfun(T).reshape(len(dates), len(ch), -1).mean(0)
    return E


W_OBS, WP_OBS = wf(tq), wpost(tq)
EW = {p: ew_exact(gr, wf) for p, gr in GRP.items()}
EWP0 = ew_exact(GRP["P0"], wpost)
G = {k: np.asarray(KER[k] @ W_OBS, float) for k in KER}
GP = {k: np.asarray(KER[k] @ WP_OBS, float) for k in KER}
MUX = {(k, p): np.asarray(KER[k] @ EW[p], float) for k in KER for p in GRP}
MUP = {k: np.asarray(KER[k] @ EWP0, float) for k in KER}
Q6P = pd.read_parquet(CLEAN / "q06_indeks_2011.parquet")
piv = lambda c: Q6P.pivot(index="unit11_id", columns="wave", values=c).reindex(index=POP.unit11_id, columns=B11).to_numpy()  # noqa: E731
MUS = {k: piv(f"mu_G_{k}") for k in KER}
e_ = max(float(np.abs(G[k] - piv(f"G_{k}")).max()) for k in KER)
cek("C2 observed G here = q06 G of index 3 and 5", f"{e_:.1e}", e_ < 1e-6)
SD = {k: G[k].std(ddof=1) for k in KER}
SDP = {k: GP[k][:, 1:].std(ddof=1) for k in KER}

# (A) exact vs simulated mu
RA = []
for k in KER:
    d = MUX[k, "P0"] - MUS[k]
    RA.append(dict(kode=k, nama=NAMA[k], sd_G=SD[k], maks_abs_selisih_per_sd=np.abs(d).max() / SD[k], rms_selisih_per_sd=np.sqrt((d ** 2).mean()) / SD[k],
                   kor_mu_eksak_simulasi=np.corrcoef(MUX[k, "P0"].ravel(), MUS[k].ravel())[0, 1], rata_G=G[k].mean(), rata_mu_eksak=MUX[k, "P0"].mean(),
                   rata_mu_simulasi=MUS[k].mean(), kor_G_mu=np.corrcoef(G[k].ravel(), MUS[k].ravel())[0, 1],
                   pangsa_var_G_dijelaskan_mu=1 - ((G[k] - MUS[k]) - (G[k] - MUS[k]).mean()).var() / G[k].var()))
save("1_mu", pd.DataFrame(RA))
log.info("(A) mu exact vs simulated:\n" + pd.DataFrame(RA).round(4).to_string(index=False))

# ── FE, outcome, covariates ──────────────────────────────────────────────────────────────────────────────────
prov = POP.prov.astype(str).to_numpy()
pidx = np.unique(prov, return_inverse=True)[1]
GI_u = np.unique(POP.kab.astype(str).to_numpy(), return_inverse=True)[1]
NPV = np.bincount(pidx)


def pw(A):
    return np.vstack([np.bincount(pidx, A[:, j], minlength=len(NPV)) / NPV for j in range(A.shape[1])]).T[pidx]


def fe(A, sp):
    """As q06: spec 1 unit + wave FE, spec 2 unit + province x wave FE (balanced, exact)."""
    r = A - A.mean(1, keepdims=True)
    return r - r.mean(0, keepdims=True) if sp == 1 else r - pw(r)


SAMP = {"2011-2024": [0, 1, 2, 3, 4], "tanpa 2021": [0, 1, 2, 4]}
YT = {(sp, sn): fe(Y[:, c], sp).ravel() for sp in (1, 2) for sn, c in SAMP.items()}
XT = {(k, sp, sn): fe(G[k][:, c] / SD[k], sp).ravel() for k in KER for sp in (1, 2) for sn, c in SAMP.items()}
PD = pd.read_parquet(V2.parent / "4. cleandata/podes_desa_gelombang.parquet", columns=["code", "wave", "pop_m", "pop_f"])
p11 = PD[PD.wave == 2011].assign(pop=lambda d: d.pop_m + d.pop_f)
mm = mem[mem.unit11_id.isin(POP.unit11_id)].merge(p11[["code", "pop"]], left_on="code2011", right_on="code", how="left").merge(AT[["code2011", "area_km2"]], on="code2011", how="left")
ag = mm.groupby("unit11_id").agg(pop=("pop", lambda s: s.sum(min_count=len(s))), area=("area_km2", lambda s: s.sum(min_count=len(s)))).reindex(POP.unit11_id)
lpop = np.log(ag["pop"].where(ag["pop"] > 0)).to_numpy()
lden = np.log((ag["pop"] / ag["area"]).where((ag["pop"] > 0) & (ag["area"] > 0))).to_numpy()
COV = {"log penduduk 2011": lpop, "log kepadatan 2011": lden, "konflik 2011": (Y[:, 0] > 0).astype(float), "lintang": ulat, "bujur": ulon}
RC, RN = [], []
for nm_, v in COV.items():
    miss = np.isnan(v)
    vv = np.where(miss, np.nanmean(v), v)
    RC.append((vv - vv.mean()) / vv.std())
    RN.append(nm_)
    if miss.any():
        RC.append(miss.astype(float))
        RN.append(f"{nm_}: kosong")
        note("kovariat kosong", f"{nm_}: {int(miss.sum())} satuan", "diisi rata-rata + dummy kosong")


def pwd(A):
    """Province x wave demeaning (no unit FE), flattened unit-major."""
    return (A - pw(A)).ravel()


RR = np.column_stack([pwd(np.column_stack([c] * 4)) for c in RC])      # covariates repeated over waves 2014-2024
RRinv = np.linalg.inv(RR.T @ RR)


def bal(z):
    c_ = RRinv @ RR.T @ z
    return c_, float(z @ RR @ c_)


# ═════ (B, D, F, G) draws ═══════════════════════════════════════════════════════════════════════════════════════
ZT = {}                                  # observed recentred instruments (P0: q06 mu; Pa: exact mu)
for k in KER:
    for sp in (1, 2):
        for sn, c in SAMP.items():
            ZT[k, sp, sn, "P0"] = fe((G[k] - MUS[k])[:, c] / SD[k], sp).ravel()
        for p in ("P1", "P2", "P3"):
            ZT[k, sp, "2011-2024", p] = fe((G[k] - MUX[k, p]) / SD[k], sp).ravel()
MCT = {(k, sp, p): fe(MUX[k, p] / SD[k], sp).ravel() for k in KER for sp in (1, 2) for p in GRP}
MC4 = {k: np.column_stack([MCT[k, 2, q] for q in GRP]) for k in KER}
C20 = SAMP["tanpa 2021"]
MCN = {(k, sp): fe(MUX[k, "P0"][:, C20] / SD[k], sp).ravel() for k in KER for sp in (1, 2)}     # D126a
MR2 = {k: fe(MUS[k] / SD[k], 2).ravel() for k in KER}


def ctrl_coef(x, Mc, y):
    """Coefficient on x after partialling out the columns of Mc (all already FE-residualised)."""
    xr_ = x - Mc @ np.linalg.lstsq(Mc, x, rcond=None)[0]
    return (xr_ @ y) / (xr_ @ xr_)


ST = {}                                  # per-draw statistics
OMEGA = {k: np.zeros((N, 5)) for k in KER}
for p in ("P0", "P1", "P2", "P3"):
    rng = np.random.default_rng(SEED_P0 if p == "P0" else SEED_ALT[p])
    for b in range(NRI):
        t = DRAW[p](rng)
        W = wf(t)
        if p == "P0":
            WPd = W * (t > EN11)[:, None]
        for k in KER:
            Gs = np.asarray(KER[k] @ W, float)
            if p == "P0":
                zs = (Gs - MUS[k]) / SD[k]
                for sp in (1, 2):
                    for sn, c in SAMP.items():
                        zr = fe(zs[:, c], sp).ravel()
                        ST.setdefault((k, sp, sn, "P0"), []).append((zr @ YT[sp, sn], zr @ XT[k, sp, sn], zr @ zr))
                zr2 = fe(zs, 2)
                OMEGA[k] += zr2 * zs
                ST.setdefault((k, "r1"), []).append(np.r_[Gs.mean(), Gs.mean(0)])
                ST.setdefault((k, "rmu"), []).append((((Gs - MUS[k]) * MUS[k]).mean(), zr2.ravel() @ MR2[k]))
                zp = pwd(((np.asarray(KER[k] @ WPd, float) - MUP[k]) / SDP[k])[:, 1:])
                cb_, ssb_ = bal(zp)
                ST.setdefault((k, "bal"), []).append(np.r_[cb_, ssb_])
                x2 = fe(Gs / SD[k], 2).ravel()
                ST.setdefault((k, "ctrl4"), []).append(ctrl_coef(x2, MC4[k], YT[2, "2011-2024"]))
                for sp in (1, 2):
                    xs = fe(Gs / SD[k], sp).ravel()
                    ST.setdefault((k, sp, "ctrl", "P0"), []).append(ctrl_coef(xs, MCT[k, sp, "P0"][:, None], YT[sp, "2011-2024"]))
                    xn = fe(Gs[:, C20] / SD[k], sp).ravel()                                            # D126a: without 2021
                    ST.setdefault((k, sp, "ctrl", "P0", "tanpa 2021"), []).append(ctrl_coef(xn, MCN[k, sp][:, None], YT[sp, "tanpa 2021"]))
            else:
                zs = (Gs - MUX[k, p]) / SD[k]
                for sp in (1, 2):
                    zr = fe(zs, sp).ravel()
                    ST.setdefault((k, sp, "2011-2024", p), []).append((zr @ YT[sp, "2011-2024"], zr @ XT[k, sp, "2011-2024"], zr @ zr))
                    xs = fe(Gs / SD[k], sp).ravel()
                    ST.setdefault((k, sp, "ctrl", p), []).append(ctrl_coef(xs, MCT[k, sp, p][:, None], YT[sp, "2011-2024"]))
        if (b + 1) % 250 == 0:
            log.info(f"  draws {p}: {b + 1}/{NRI}, {time.time() - T_START:.0f} s")
ST = {kk: np.array(v) for kk, v in ST.items()}
np.savez_compressed(CLEAN / ("q10_tarikan" + ("_smoke" if SMOKE else "") + ".npz"), **{"|".join(map(str, kk)): v for kk, v in ST.items()})   # D126a
log.info(f"per-draw statistics saved: {len(ST)} arrays")
for k in KER:
    OMEGA[k] /= NRI


def bt(pv):
    return "" if not np.isfinite(pv) else "***" if pv < 0.01 else "**" if pv < 0.05 else "*" if pv < 0.10 else ""


def ptwo(stat_draws, stat_obs, tol=1e-15):
    """Two-sided RI p as in q06: share of draws with |statistic| >= |observed| (same tolerance as q06)."""
    return float((np.abs(stat_draws) >= np.abs(stat_obs) - tol).mean())


def ci_inv(A0, B0, ABC):
    A, B = ABC[:, 0], ABC[:, 1]
    T0 = A0 - GRID * B0
    Ts = A[:, None] - GRID[None, :] * B[:, None]
    pv = (np.abs(Ts) >= np.abs(T0)[None, :] - 1e-12).mean(0)
    acc = np.flatnonzero(pv > 0.05)
    if len(acc) == 0:
        return pv, np.nan, np.nan, False, False
    connected = bool((np.diff(acc) == 1).all())
    edge = bool(acc[0] == 0 or acc[-1] == len(GRID) - 1)
    return pv, GRID[acc[0]], GRID[acc[-1]], connected, edge


# (D) IV, RF, RI p, inversion; reproduce q06
Q6M = pd.read_csv(TAB / "q06_1_model.csv")
Q6IV = pd.read_csv(TAB / "q06_2_iv.csv")
Q6L = pd.read_csv(TAB / "q06_3_lowo.csv")
RD_ = []
for k in KER:
    for sp in (1, 2):
        for sn in SAMP:
            z, y, x = ZT[k, sp, sn, "P0"], YT[sp, sn], XT[k, sp, sn]
            ABC = ST[k, sp, sn, "P0"]
            b_rf, b_iv = (z @ y) / (z @ z), (z @ y) / (z @ x)
            p_rf = ptwo(ABC[:, 0] / ABC[:, 2], b_rf)
            pv, lo, hi, conn, edge = ci_inv(z @ y, z @ x, ABC)
            p_iv0 = float(pv[np.argmin(np.abs(GRID))])
            q = Q6L if sn == "tanpa 2021" else Q6M
            r6 = q[(q.sampel == sn) & (q.spek == sp) & (q.kode == k) & (q.model == "M1") & (q.bentuk == "recentered")].iloc[0]
            cek(f"C3 RF b and RI p = q06 ({k}, spek {sp}, {sn})", f"b {b_rf:.6f} vs {r6.b:.6f}; p {p_rf:.4f} vs {r6.p_ri:.4f}",
                abs(b_rf - r6.b) < 1e-9 and (SMOKE or abs(p_rf - r6.p_ri) < 1e-12))
            r7 = Q6IV[(Q6IV.sampel == sn) & (Q6IV.spek == sp) & (Q6IV.kode == k)]
            if len(r7):
                cek(f"C4 IV b = q06 ({k}, spek {sp}, {sn})", f"{b_iv:.6f} vs {r7.b_iv.iloc[0]:.6f}", abs(b_iv - r7.b_iv.iloc[0]) < 1e-9)
            band = (b_rf - r6.ri_q95, b_rf + r6.ri_q95) if "ri_q95" in q.columns and np.isfinite(r6.get("ri_q95", np.nan)) else (np.nan, np.nan)
            RD_.append(dict(kode=k, nama=NAMA[k], spek=sp, sampel=sn, b_rf=b_rf, p_ri_rf=p_rf, b_iv=b_iv, p_ri_iv_b0=p_iv0, bintang=bt(p_rf),
                            ci_iv_bawah=lo, ci_iv_atas=hi, ci_tersambung=conn, ci_menyentuh_batas_grid=edge,
                            pita_lama_rf_bawah=band[0], pita_lama_rf_atas=band[1], n_tarikan=NRI))
DCI = pd.DataFrame(RD_)
save("5_iv_ci", DCI)
log.info("(D) IV and RI confidence sets:\n" + DCI.round(3).to_string(index=False))

# (B) process tests
RB = []
for k in KER:
    r1d = ST[k, "r1"]
    obs = np.r_[G[k].mean(), G[k].mean(0)]
    for j, nm_ in enumerate(["semua gelombang"] + [str(w) for w in B11]):
        dd = r1d[:, j]
        RB.append(dict(kode=k, uji="r = 1: rata-rata G", bagian=nm_, teramati=obs[j], rata_tarikan=dd.mean(), sd_tarikan=dd.std(ddof=1),
                       z=(obs[j] - dd.mean()) / dd.std(ddof=1), p_ri=ptwo(dd - dd.mean(), obs[j] - dd.mean())))
    rm = ST[k, "rmu"]
    o1 = float(((G[k] - MUS[k]) * MUS[k]).mean())
    o2 = float(ZT[k, 2, "2011-2024", "P0"] @ fe(MUS[k] / SD[k], 2).ravel())
    for j, (nm_, o) in enumerate([("tanpa FE", o1), ("FE spek 2", o2)]):
        dd = rm[:, j]
        RB.append(dict(kode=k, uji="r = mu: kovarians z~ dan mu", bagian=nm_, teramati=o, rata_tarikan=dd.mean(), sd_tarikan=dd.std(ddof=1),
                       z=(o - dd.mean()) / dd.std(ddof=1), p_ri=ptwo(dd - dd.mean(), o - dd.mean())))
# head rates and magnitudes per zone
share90 = U.T_MULAI / T_END
for z_ in list(np.unique(hz)) + ["semua"]:
    ix = np.arange(len(heads)) if z_ == "semua" else np.flatnonzero(hz == z_)
    a90 = th[ix] < U.T_MULAI
    n90, n = int(a90.sum()), len(ix)
    pb = stats.binomtest(n90, n, share90).pvalue if n else np.nan
    pm = stats.mannwhitneyu(hmag[ix][a90], hmag[ix][~a90]).pvalue if (a90.sum() > 0 and (~a90).sum() > 0) else np.nan
    RB.append(dict(kode="katalog", uji="laju kepala rangkaian 1990-1999 vs 2000-2024", bagian=str(z_), teramati=n90, rata_tarikan=n * share90,
                   sd_tarikan=np.sqrt(n * share90 * (1 - share90)), z=np.nan, p_ri=pb, n_kepala=n,
                   laju_per_tahun_1990an=n90 / (U.T_MULAI / 365.25), laju_per_tahun_2000an=(n - n90) / ((T_END - U.T_MULAI) / 365.25),
                   median_mw_1990an=float(np.median(hmag[ix][a90])) if n90 else np.nan, median_mw_2000an=float(np.median(hmag[ix][~a90])) if n > n90 else np.nan,
                   p_mannwhitney_mw=pm))
DB = pd.DataFrame(RB)
save("2_proses", DB)
log.info("(B) process tests:\n" + DB.round(4).to_string(index=False))

# Mantel space-time test within zone
rngm = np.random.default_rng(SEED_MANTEL)
RM, POOL_O, POOL_D = [], 0.0, np.zeros(NMANTEL)
for z_ in np.unique(hz):
    ix = np.flatnonzero(hz == z_)
    n = len(ix)
    if n < 4:
        continue
    iu = np.triu_indices(n, 1)
    la, lo_ = np.radians(hlat[ix]), np.radians(hlon[ix])
    dl = (np.sin((la[:, None] - la[None, :]) / 2) ** 2 + np.cos(la[:, None]) * np.cos(la[None, :]) * np.sin((lo_[:, None] - lo_[None, :]) / 2) ** 2)
    dist = 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(dl, 0, 1)))
    rd = stats.rankdata(dist[iu])
    rd = (rd - rd.mean()) / rd.std()
    dtm = np.abs(th[ix][:, None] - th[ix][None, :])
    rt_u = stats.rankdata(dtm[iu])
    RT = np.zeros((n, n))
    RT[iu] = (rt_u - rt_u.mean()) / rt_u.std()
    RT = RT + RT.T
    rho = float(rd @ RT[iu]) / len(rd)
    dr = np.empty(NMANTEL)
    for s in range(NMANTEL):
        pi_ = rngm.permutation(n)
        dr[s] = float(rd @ RT[np.ix_(pi_, pi_)][iu]) / len(rd)
    POOL_O += rho * len(rd)
    POOL_D += dr * len(rd)
    RM.append(dict(zona=str(z_), n_kepala=n, n_pasangan=len(rd), rho_spearman=rho, rata_perm=dr.mean(), sd_perm=dr.std(ddof=1),
                   p_dua_sisi=(1 + (np.abs(dr) >= abs(rho) - 1e-12).sum()) / (1 + NMANTEL)))
RM.append(dict(zona="gabungan (bobot jumlah pasangan)", n_kepala=len(heads), n_pasangan=np.nan, rho_spearman=POOL_O, rata_perm=POOL_D.mean(),
               sd_perm=POOL_D.std(ddof=1), p_dua_sisi=(1 + (np.abs(POOL_D) >= abs(POOL_O) - 1e-12).sum()) / (1 + NMANTEL)))
DM = pd.DataFrame(RM)
save("3_mantel", DM)
log.info("(B) Mantel:\n" + DM.round(4).to_string(index=False))

# (C) balance
RCB = []
for k in KER:
    gp = pwd((GP[k] / SDP[k])[:, 1:])
    zp = pwd(((GP[k] - MUP[k]) / SDP[k])[:, 1:])
    GI4 = np.tile(GI_u, 4)
    NG = GI4.max() + 1
    bd = ST[k, "bal"]
    for form, v in (("tanpa recentering", gp), ("recentered", zp)):
        c_, ssf = bal(v)
        e = v - RR @ c_
        Sg = np.column_stack([np.bincount(GI4, RR[:, j] * e, minlength=NG) for j in range(RR.shape[1])])
        se = np.sqrt(np.diag(RRinv @ (Sg.T @ Sg) @ RRinv * NG / (NG - 1)))
        r2 = ssf / (v @ v)
        for j, nm_ in enumerate(RN):
            row = dict(kode=k, nama=NAMA[k], bentuk=form, kovariat=nm_, koef=c_[j], se_kab=se[j], p_t_kab=2 * stats.t.sf(abs(c_[j] / se[j]), NG - 1), r2=r2)
            if form == "recentered":
                row["p_ri"] = ptwo(bd[:, j], c_[j])
                row["p_ri_gabungan"] = float((bd[:, -1] >= ssf - 1e-12).mean())
            RCB.append(row)
DC = pd.DataFrame(RCB)
save("4_seimbang", DC)
log.info("(C) balance:\n" + DC.round(4).to_string(index=False))

# (E) per-sequence decomposition (P0, exact mu), spec 2, full sample
RE = []
DEL = W_OBS - EW["P0"]
order = np.argsort(hpos, kind="stable")
bounds = np.searchsorted(hpos[order], np.arange(len(heads) + 1))
for k in KER:
    zt = fe((G[k] - MUX[k, "P0"]) / SD[k], 2)
    zz = float((zt * zt).sum())
    yt2 = fe(Y, 2)
    tot_s, tot_r, rows = 0.0, 0.0, []
    for h in range(len(heads)):
        cols = order[bounds[h]:bounds[h + 1]]
        Kc = KCSC[k][:, cols]
        if Kc.nnz == 0:
            continue
        zk = fe(np.asarray(Kc @ DEL[cols], float) / SD[k], 2)
        s_k, r_k = float((zk * zt).sum()) / zz, float((zk * yt2).sum()) / zz
        tot_s += s_k
        tot_r += r_k
        rows.append(dict(kode=k, kepala=int(heads[h]), label=ME["label"][h], zona=str(hz[h]), mw_kepala=hmag[h], n_gempa=len(cols), pangsa_variansi=s_k,
                         sumbangan_rf=r_k, pangsa_var_mandiri=float((zk * zk).sum()) / zz))
    b_ex = float((zt * yt2).sum()) / zz
    cek(f"C5 decomposition sums ({k}): sum s_k = 1, sum rf_k = RF with exact mu", f"{tot_s:.6f}; {tot_r:.6f} vs {b_ex:.6f}",
        abs(tot_s - 1) < 1e-6 and abs(tot_r - b_ex) < 1e-6)
    df = pd.DataFrame(rows).sort_values("pangsa_variansi", ascending=False)
    s = df.pangsa_variansi.to_numpy()
    a_ = np.sort(np.abs(s))[::-1]
    cum = np.cumsum(a_) / a_.sum()
    note(f"(E) {k}", f"rangkaian berkontribusi {len(df):,}; efektif 1/sum s^2 = {1 / (s ** 2).sum():.1f}; pangsa negatif {(-s[s < 0]).sum():.3f}; "
         f"rangkaian untuk 50%/80%/90% |s|: {int(np.searchsorted(cum, .5)) + 1}/{int(np.searchsorted(cum, .8)) + 1}/{int(np.searchsorted(cum, .9)) + 1}; "
         f"RF eksak {b_ex:.4f}")
    df["efektif_1_per_sum_s2"] = 1 / (s ** 2).sum()
    df["rf_eksak"] = b_ex
    RE.append(df)
DE = pd.concat(RE, ignore_index=True)
save("6_rangkaian", DE)
log.info("(E) top sequences:\n" + DE.groupby("kode").head(12).round(4).to_string(index=False))

# (F) weights
RW = []
for k in KER:
    om = OMEGA[k]
    ep = fe((G[k] - MUS[k]) / SD[k], 2) * (G[k] / SD[k])
    tot = om.sum()
    row = dict(kode=k, nama=NAMA[k], jumlah_bobot=tot, pangsa_obs_negatif=float((om < 0).mean()),
               pangsa_bobot_negatif=float(-om[om < 0].sum() / np.abs(om).sum()),
               pangsa_obs_negatif_ex_post=float((ep < 0).mean()), pangsa_bobot_negatif_ex_post=float(-ep[ep < 0].sum() / np.abs(ep).sum()))
    for j, w in enumerate(B11):
        row[f"pangsa_{w}"] = float(om[:, j].sum() / tot)
    pv_ = pd.Series(om.sum(1)).groupby(prov).sum().sort_values(ascending=False) / tot
    row["provinsi_teratas"] = "; ".join(f"{a}: {b:.3f}" for a, b in pv_.head(6).items())
    row["n_provinsi_untuk_80pct"] = int(np.searchsorted(np.cumsum(pv_.to_numpy()), .8)) + 1
    RW.append(row)
DW = pd.DataFrame(RW)
save("7_bobot", DW)
log.info("(F) weights:\n" + DW.T.to_string())

# (G) alternative processes, exact mu
RG = []
for k in KER:
    for sp in (1, 2):
        y = YT[sp, "2011-2024"]
        x = XT[k, sp, "2011-2024"]
        for p in GRP:
            z = ZT[k, sp, "2011-2024", p]                                   # P0: q06 (simulated) mu, as in the report
            ABC = ST[k, sp, "2011-2024", p]
            b_rf, b_iv = (z @ y) / (z @ z), (z @ y) / (z @ x)
            p_rf = ptwo(ABC[:, 0] / ABC[:, 2], b_rf)
            pv, lo, hi, conn, edge = ci_inv(z @ y, z @ x, ABC)
            bc = ctrl_coef(x, MCT[k, sp, p][:, None], y)
            p_c = ptwo(ST[k, sp, "ctrl", p], bc)
            RG.append(dict(kode=k, nama=NAMA[k], spek=sp, proses=p, deskripsi=DESK[p], n_kelompok=len(GRP[p]), kor_mu_dengan_mu_P0=np.corrcoef(MUX[k, p].ravel(), MUX[k, "P0"].ravel())[0, 1],
                           b_rf_recentered=b_rf, p_ri_rf=p_rf, bintang_rf=bt(p_rf), b_iv=b_iv, ci_iv_bawah=lo, ci_iv_atas=hi, ci_tersambung=conn,
                           b_kontrol_mu=bc, p_ri_kontrol_mu=p_c, bintang_kontrol=bt(p_c)))
        if sp == 2:
            Mc4 = np.column_stack([MCT[k, 2, q] for q in GRP])
            b4 = ctrl_coef(x, Mc4, y)
            p4 = ptwo(ST[k, "ctrl4"], b4)
            RG.append(dict(kode=k, nama=NAMA[k], spek=2, proses="P0-P3", deskripsi="OLS dengan kontrol keempat mu sekaligus (RI di bawah P0)",
                           b_kontrol_mu=b4, p_ri_kontrol_mu=p4, bintang_kontrol=bt(p4)))
DG = pd.DataFrame(RG)
save("8_alternatif", DG)
log.info("(G) alternative processes:\n" + DG.drop(columns=["deskripsi"]).round(4).to_string(index=False))
# D126a: scale of the observed instrument among draws; mu-control and RF without 2021
R9 = []
for k in KER:
    for sp in (1, 2):
        for sn in SAMP:
            z = ZT[k, sp, sn, "P0"]
            czz = ST[k, sp, sn, "P0"][:, 2]
            row = dict(kode=k, nama=NAMA[k], spek=sp, sampel=sn, sum_z2_teramati=float(z @ z), sum_z2_median_tarikan=float(np.median(czz)),
                       persentil_sum_z2=float((czz <= z @ z).mean()))
            row["b_rf"] = float((z @ YT[sp, sn]) / (z @ z))
            row["p_ri_rf"] = ptwo(ST[k, sp, sn, "P0"][:, 0] / czz, row["b_rf"])
            if sn == "2011-2024":
                bc = ctrl_coef(XT[k, sp, sn], MCT[k, sp, "P0"][:, None], YT[sp, sn])
                pc = ptwo(ST[k, sp, "ctrl", "P0"], bc)
            else:
                bc = ctrl_coef(XT[k, sp, sn], MCN[k, sp][:, None], YT[sp, sn])
                pc = ptwo(ST[k, sp, "ctrl", "P0", "tanpa 2021"], bc)
            row.update(b_kontrol_mu=bc, p_ri_kontrol_mu=pc, bintang_kontrol=bt(pc), bintang_rf=bt(row["p_ri_rf"]))
            R9.append(row)
D9 = pd.DataFrame(R9)
save("9_tambahan", D9)
log.info("(D126a) scale and mu-control without 2021:\n" + D9.drop(columns=["nama"]).round(4).to_string(index=False))
log.info(f"# done (D126, D126a) in {time.time() - T_START:.0f} s")
