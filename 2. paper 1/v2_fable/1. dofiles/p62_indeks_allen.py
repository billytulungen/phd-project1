"""
p62_indeks_allen.py  (v2_fable; deviation D95, logged in log_deviasi_v3.md BEFORE this code; OUTCOME-FREE except the
D87 power rule; the Allen index is not regressed on conflict here, that waits for the PAP v6 freeze)
-------------------
Builds the Allen version of the exposure index, chosen by Billy on 23 Nov 2026 on outcome-free grounds (D94, p60:
the only candidate that is monotone in depth; stock correlation with ShakeMap 0.872 against 0.836 for the PGA index).

STOCK   z_it = sum_q 2^(-a_iq / 6) * max(0, MMI_hat_iq - 5),   quakes q with 2000-01-01 <= date_q < E_t
    MMI_hat = Allen, Wald & Worden (2012) AllenEtAl2012Rhypo, exactly as p60: ipe() of p04c (executed, not retyped),
    coefficients parsed from the stored OpenQuake source (hash checked); R = sqrt(epicentral^2 + depth^2), epicentral
    distance with the 0.1 km floor of p12; ComCat M >= 5; a = age in years (days / 365.25) at E_t, the start of the
    wave-t PODES enumeration; no maximum window.
SENSITIVITY CELL (threshold VI): the SAME transform, counting only pairs with MMI_hat >= 6:
    1{MMI_hat >= 6} * (MMI_hat - 5).  Reason: the dose scale stays identical, so the only thing that changes is the
    entry threshold (parallel to V against VI in the PGA index); max(0, MMI - 6) would change threshold and scale at once.
DECOMPOSITION by Gardner-Knopoff sequence s: z_its = sum_{q in s}(...). z_max_it = contribution of the sequence
    whose contribution AFTER decay is the largest at wave t (so the identity of that sequence can change between waves;
    Kern.comp of p56); z_ulang_it = z_it - z_max_it.
RECENTRING: mu of z_max and of z_ulang = mean over 2,000 counterfactual catalogues (draw() of p41: sequence start
    dates permuted within Slab2 zone; seed 20261210).
PLACEBO COMPONENT (built and saved, NOT regressed): sum of max(0, MMI_hat - 5) over quakes after E_t up to E_{t+1},
    weight 1, with its mu; missing for the last wave.
Data scenario (Billy): only PODES 2011-2024; analysis sample = the 17,505 balanced B11 KRB 4 units (flag `seimbang`
    of p17; no C00, no pre-2011 PODES). The index is saved for all 46,882 KRB 3-4 units x 7 waves.
G2 POWER (D87 rule; the only use of the outcome): observed y net of the fixed effects is regressed on COUNTERFACTUAL
    recentred exposures only (5,000 catalogues, seed 20261212); MDE = 2.8 x SD of the null coefficients, for
    beta_total (one regressor) and beta_max, beta_ulang (two regressors); spec (1) unit + wave, spec (2) unit +
    province x wave.
Kernel class, weights, draw() and the promotor / ShakeMap kernels are those of p56 (its code up to the kernel block
is executed, not copied). ShakeMap events for recentring as in p58 (separate generator, seed [seed, 58]).
Input : as p56; ../00. input/ipe_allen2012; 1. dofiles/p04c_data_ide3v2_krb.py (ipe() only);
        4. cleandata/{p56_indeks_v6.parquet, p17_perlakuan_tiga_v4.parquet (uid, wave, krb_high, seimbang)};
        5. output/tables/{p60_cakupan.csv, p60_stok_korelasi.csv} (checks);
        G2 only: 4. cleandata/p04_ide3_krb_B11.dta
Output: 4. cleandata/p62_indeks_allen.parquet (internal); 5. output/tables/p62_{deskripsi,korelasi,rangkaian,g2,
        gempa_m6,cek}.csv (aggregates only); 5. output/figures/p62_peta_allen.{pdf,png};
        quality_reports/laporan_promotor_2026-11-23/fig_peta_allen.pdf; 2. log/p62_indeks_allen.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p62_indeks_allen.py"  (smoke: P62_SMOKE=1 P62_OUT=dir)
"""
import hashlib
import re
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import sparse, stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402

HERE = Path(__file__).resolve().parent
src = (HERE / "p56_indeks_v6_g2.py").read_text()
head = src[src.index("import os\n"):src.index("OBS = {k: kern.waves(wf(tq))")]
for a, b in (('"p56_indeks_v6_g2" + ("_smoke" if SMOKE else "")', '"p62_indeks_allen" + ("_smoke" if SMOKE else "")'),
             ('os.environ.get("P56_SMOKE", "0")', 'os.environ.get("P62_SMOKE", "0")')):
    assert head.count(a) == 1, a
    head = head.replace(a, b)
assert head.count('os.environ["P56_OUT"]') == 2
head = head.replace('os.environ["P56_OUT"]', 'os.environ["P62_OUT"]')
ns: dict = {"__name__": "p56_head", "__file__": str(HERE / "p56_indeks_v6_g2.py")}
exec(compile(head, "p56_head", "exec"), ns)
log, K, cek, CEK, SMOKE, Kern = ns["log"], ns["K"], ns["cek"], ns["CEK"], ns["SMOKE"], ns["Kern"]
UID, tq, zones, EN, WAVES, NW, NU, NQ, NR = (ns[k] for k in ("UID", "tq", "zones", "EN", "WAVES", "NW", "NU", "NQ", "NR"))
heads, draw, w_gmpe, Z, T_MULAI, mag, depth = (ns[k] for k in ("heads", "draw", "w_gmpe", "Z", "T_MULAI", "mag", "depth"))
NMU, NRI, SEED_MU, SEED_RI, OUT_TAB, OUT_CLEAN = (ns[k] for k in ("NMU", "NRI", "SEED_MU", "SEED_RI", "OUT_TAB", "OUT_CLEAN"))
SIDX, NS_, SEQ_LABEL, sq_codes, MAIN56 = ns["SIDX"], ns["NS"], ns["SEQ_LABEL"], ns["sq_codes"], ns["MAIN"]
ulat_r, ulon_r, qlat_r, qlon_r = (ns[k] for k in ("ulat_r", "ulon_r", "qlat_r", "qlon_r"))
log.info("p62: p56 code executed up to the kernel block (Kern, weights, draw(); its checks above refer to the PGA kernel)")
HALF, THR, THR6 = 6.0, 5.0, 6.0
B11 = [2011, 2014, 2018, 2021, 2024]
cB = [WAVES.index(w) for w in B11]
OUT_FIG = OUT_TAB if SMOKE else K.FIG
REP = OUT_TAB if SMOKE else K.V2 / "quality_reports/laporan_promotor_2026-11-23"

# ── Allen, Wald & Worden (2012) Rhypo: coefficients from the stored OpenQuake source, formula from p04c (as p60)
IPE = K.INPUT / "ipe_allen2012"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()   # noqa: E731
assert sha(IPE / "allen_2012_ipe_openquake.py") == (IPE / "SHA256SUMS").read_text().split()[0]
oq = (IPE / "allen_2012_ipe_openquake.py").read_text()
blk = oq[oq.index("class AllenEtAl2012Rhypo"):]
tb = [l.split() for l in blk[blk.index('table="""'):].splitlines()[1:3]]
AL = dict(zip(tb[0][1:], map(float, tb[1][1:])))
assert tb[0][0] == "IMT" and tb[1][0] == "mmi" and "rhypo[idx] / 50." in oq and "C[\"m1\"] + C[\"m2\"] * np.exp(mag - 5.)" in oq
p04c = (HERE / "p04c_data_ide3v2_krb.py").read_text()
mm = re.search(r"C0, C1, C2, C4, M1, M2 = ([-\d., ]+?)\s+# AllenEtAl2012Rhypo", p04c)
assert tuple(float(x) for x in mm.group(1).split(",")) == tuple(AL[k] for k in ("c0", "c1", "c2", "c4", "m1", "m2"))
NS_A = dict(np=np, **{k.upper(): AL[k] for k in ("c0", "c1", "c2", "c4", "m1", "m2")})
exec(compile(p04c[p04c.index("def ipe("):p04c.index("man = pd.read_csv(CAT")], "p04c_ipe", "exec"), NS_A)
ipe = NS_A["ipe"]
cek("A0 Allen 2012 Rhypo coefficients: stored OpenQuake source (hash ok) = p04c constants", str(AL), True)
log.info("worked values of MMI_hat (M, hypocentral km): " + ", ".join(
    f"M{m_:.1f}@{r_:.0f}km={float(ipe(np.array([m_]), np.array([r_]))[0]):.2f}"
    for m_, r_ in ((6.0, 10), (6.0, 30), (6.0, 100), (7.0, 30), (7.0, 100), (7.5, 200), (9.1, 300))))

# ── kernel: all unit x quake pairs with MMI_hat > 5, every quake of the catalogue (draws move dates) ─────────
ai_, aj_, av_ = [], [], []
for j0 in range(0, NQ, 300):
    jq = np.arange(j0, min(j0 + 300, NQ))
    hh = (np.sin((qlat_r[None, jq] - ulat_r[:, None]) / 2) ** 2
          + np.cos(ulat_r[:, None]) * np.cos(qlat_r[None, jq]) * np.sin((qlon_r[None, jq] - ulon_r[:, None]) / 2) ** 2)
    rep = np.maximum(2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(hh, 0, 1))), 0.1)
    ma = ipe(np.broadcast_to(mag[None, jq], rep.shape), np.sqrt(rep ** 2 + depth[None, jq] ** 2))
    a_, b_ = np.nonzero(ma > THR)
    ai_.append(a_), aj_.append(jq[b_]), av_.append(ma[a_, b_] - THR)
au, aq, av = np.concatenate(ai_).astype(np.int64), np.concatenate(aj_).astype(np.int64), np.concatenate(av_)
del ai_, aj_, av_, hh, rep, ma
s00 = (tq[aq] >= T_MULAI) & (tq[aq] < EN[-1])
log.info(f"Allen kernel: pairs with MMI_hat > 5: {len(av):,} ({int(s00.sum()):,} with quakes since 2000 before the 2024 "
         f"enumeration); with MMI_hat >= 6: {int((av >= 1).sum()):,} ({int((s00 & (av >= 1)).sum()):,}); MMI_hat - 5 of the "
         f"pairs since 2000: median {np.median(av[s00]):.2f}, p90 {np.quantile(av[s00], .9):.2f}, max {av[s00].max():.2f}; "
         f"quake depth median {np.median(depth[aq][s00]):.0f} km; Spearman(MMI_hat, depth) within M [6, 7): "
         f"{stats.spearmanr(av[s00 & (mag[aq] >= 6) & (mag[aq] < 7)], depth[aq][s00 & (mag[aq] >= 6) & (mag[aq] < 7)]).statistic:.3f}")
KA = {"V": Kern(au, aq, av, NU), "VI": Kern(au[av >= THR6 - THR], aq[av >= THR6 - THR], av[av >= THR6 - THR], NU)}
KA_csr = sparse.csr_matrix((av, (au, aq)), shape=(NU, NQ))


# ── toy check: one unit, two sequences ───────────────────────────────────────────────────────────────────────
def toy() -> None:
    d0 = lambda s_: float((pd.Timestamp(s_) - pd.Timestamp("1990-01-01")).days)   # noqa: E731
    tt = np.array([d0("2003-01-01"), d0("2003-02-01"), d0("2012-01-01")])
    vals = (1.5, 0.4, 0.8)                                        # MMI_hat - 5: A mainshock, A aftershock, B
    keep = ns["SIDX"]
    ns["SIDX"] = np.array([0, 0, 1])
    kt = Kern(np.zeros(3, np.int64), np.arange(3), np.array(vals), 1)
    ns["SIDX"] = keep
    dates = pd.to_datetime([f"{y}-07-01" for y in range(2002, 2021)])
    en = np.array([d0(d) for d in dates])
    W = w_gmpe(tt, HALF, en)
    z = np.array([kt.comp(W[:, c])[0][0] for c in range(len(en))])
    zm = np.array([kt.comp(W[:, c])[1][0] for c in range(len(en))])
    zu, yrs = z - zm, dates.year.to_numpy()
    exact = sum(v * (en > tt[j]) * 2.0 ** (-np.maximum(en - tt[j], 0) / 365.25 / HALF) for j, v in enumerate(vals))
    log.info("toy unit (MMI_hat 6.5 on 2003-01-01 and 5.4 aftershock on 2003-02-01 = sequence A; MMI_hat 5.8 on 2012-01-01 = "
             "sequence B; half-life 6):\n" + pd.DataFrame({"1 Jul": yrs, "z": z.round(4), "z_max": zm.round(4),
                                                           "z_ulang": zu.round(4)}).to_string(index=False))
    one, two = (yrs >= 2003) & (yrs <= 2011), yrs >= 2012
    ok = (np.abs(z - exact).max() < 1e-12 and (z[yrs <= 2002] == 0).all() and (np.diff(z[one]) < 0).all()
          and (zu[one] == 0).all() and z[yrs == 2012][0] > z[yrs == 2011][0] and (np.diff(z[two]) < 0).all()
          and (zu[two] > 0).all()
          and np.allclose(z[one][1:] / z[one][:-1], 2.0 ** (-(np.diff(en[one]) / 365.25) / HALF)))
    cek("B toy (Allen values): zero before the first quake, decay with half-life 6 y, jump at the second sequence, "
        "z_ulang = 0 with one sequence and > 0 with two", f"z 2011 {z[yrs == 2011][0]:.4f} -> 2012 {z[yrs == 2012][0]:.4f}", ok)


toy()

# ── sample flag (no outcome file), ShakeMap events ───────────────────────────────────────────────────────────
seim = (pd.read_parquet(K.CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "krb_high", "seimbang"])
        .query("wave == 2011").set_index("uid").reindex(UID))
SEIM = seim.seimbang.to_numpy() == 1
ROWS = np.flatnonzero(SEIM)
N = len(ROWS)
cek("A1 balanced KRB 4 units flagged in p17 (no outcome file opened)", N, N == 17505 and (seim.krb_high[SEIM] == 1).all())
KMMs = ns["KMM"][ROWS]
r_t, r_j, r_zone = Z["r_t"].astype(float), Z["r_j"].astype(int), Z["r_zone"].astype(str)
unm = np.flatnonzero(r_j < 0)
POOL = {z_: tq[heads][zones[heads] == z_] for z_ in np.unique(r_zone[unm])}


def ev_times(t: np.ndarray, rng2=None) -> np.ndarray:
    """ShakeMap event dates for catalogue dates t (p58): unmatched events observed or drawn within zone."""
    te = np.where(r_j >= 0, t[np.maximum(r_j, 0)], r_t)
    if rng2 is not None:
        for r in unm:
            pool = POOL[r_zone[r]]
            k = int(rng2.integers(0, len(pool) + 1))
            te[r] = pool[k] if k < len(pool) else r_t[r]
    return te


def w_fut(t: np.ndarray) -> np.ndarray:
    """Weight 1 for quakes after the wave-t enumeration start up to the next one (last wave: zero, set missing)."""
    W = np.zeros((len(t), NW))
    for c in range(NW - 1):
        W[:, c] = ((t > EN[c]) & (t <= EN[c + 1]) & (t >= T_MULAI)).astype(float)
    return W


def build(t: np.ndarray, rng2=None) -> dict:
    """All pieces for one catalogue: (z, z_max) of both cells, future component, ShakeMap stock on the sample."""
    Wg = w_gmpe(t, HALF)
    out = {c: KA[c].waves(Wg) for c in KA}
    out["fut"] = np.asarray(KA_csr @ w_fut(t))
    out["sm"] = np.asarray(KMMs @ w_gmpe(ev_times(t, rng2), HALF))
    return out


OBS = build(tq)
rng, rng2 = np.random.default_rng(SEED_MU), np.random.default_rng([SEED_MU, 58])
MU = {c: [np.zeros((NU, NW)), np.zeros((NU, NW))] for c in KA}
MU["fut"], MU["sm"] = np.zeros((NU, NW)), np.zeros((N, NW))
for b in range(NMU):
    D = build(draw(rng), rng2)
    for c in KA:
        MU[c][0] += D[c][1]
        MU[c][1] += D[c][0] - D[c][1]
    MU["fut"] += D["fut"]
    MU["sm"] += D["sm"]
    if (b + 1) % 250 == 0:
        log.info(f"  mu: {b + 1}/{NMU}")
for c in KA:
    MU[c][0] /= NMU
    MU[c][1] /= NMU
MU["fut"] /= NMU
MU["sm"] /= NMU
sdB = OBS["V"][0][np.ix_(ROWS, cB)].std(ddof=1)                    # SD on the analysis sample, B11 waves
frames = []
for c, w in enumerate(WAVES):
    df = pd.DataFrame({"uid": UID, "wave": w, "seimbang_b11": SEIM.astype(int)})
    for cell in KA:
        z, zm = OBS[cell]
        df[f"z_{cell}"], df[f"zmax_{cell}"], df[f"zulang_{cell}"] = z[:, c], zm[:, c], z[:, c] - zm[:, c]
        df[f"mu_max_{cell}"], df[f"mu_ulang_{cell}"] = MU[cell][0][:, c], MU[cell][1][:, c]
    df["z_V_sd_b11"] = OBS["V"][0][:, c] / sdB
    df["depan_V"] = OBS["fut"][:, c] if c < NW - 1 else np.nan       # placebo component, missing for the last wave
    df["mu_depan_V"] = MU["fut"][:, c] if c < NW - 1 else np.nan
    frames.append(df)
PQ = pd.concat(frames, ignore_index=True)
assert PQ.drop(columns=["depan_V", "mu_depan_V"]).notna().all().all()
pq_path = OUT_CLEAN / "p62_indeks_allen.parquet"
PQ.to_parquet(pq_path, index=False)
log.info(f"written {pq_path.name}: {len(PQ):,} unit-waves x {PQ.shape[1]} columns; mu from {NMU} draws (seed {SEED_MU}); "
         f"SD of z on the 17,505 sample, B11 waves: {sdB:.4f}")
del frames, PQ

# ── descriptives on the analysis sample (exposure only) ──────────────────────────────────────────────────────
P56 = pd.read_parquet(K.CLEAN / "p56_indeks_v6.parquet",
                      columns=["uid", "wave", "shakemap_h6", f"z_{MAIN56}", "z_prom", f"mu_max_{MAIN56}",
                               f"mu_ulang_{MAIN56}", "mu_max_prom", "mu_ulang_prom"])
piv = lambda col: P56.pivot(index="uid", columns="wave", values=col).reindex(index=UID[ROWS], columns=B11).to_numpy()  # noqa: E731
REF = {"pga_p56": (piv(f"z_{MAIN56}"), piv(f"mu_max_{MAIN56}") + piv(f"mu_ulang_{MAIN56}")),
       "promotor": (piv("z_prom"), piv("mu_max_prom") + piv("mu_ulang_prom")),
       "shakemap": (OBS["sm"][:, cB], MU["sm"][:, cB])}
sm56 = piv("shakemap_h6")
del P56


def within(A: np.ndarray) -> np.ndarray:
    A = A - A.mean(1, keepdims=True)
    return (A - A.mean(0, keepdims=True)).ravel()


DES, SUBK = [], {}
for cell in KA:
    z, zm = OBS[cell][0][np.ix_(ROWS, cB)], OBS[cell][1][np.ix_(ROWS, cB)]
    zu = z - zm
    mM, mU = MU[cell][0][np.ix_(ROWS, cB)], MU[cell][1][np.ix_(ROWS, cB)]
    xm, xu = (zm - mM) / zm.std(ddof=1), (zu - mU) / zu.std(ddof=1)
    ks = KA[cell].sub(ROWS)
    SUBK[cell] = ks
    live = (tq[ks.q] >= T_MULAI) & (tq[ks.q] < EN[cB[-1]])
    DES.append(dict(sel=cell, n_satuan=N, n_gelombang=len(cB), pangsa_z_pos=(z > 0).mean(),
                    pangsa_satuan_pernah_pos=(z > 0).any(1).mean(), pangsa_zulang_pos=(zu > 0).mean(),
                    pangsa_zulang_pos_bila_z_pos=(zu[z > 0] > 0).mean(), median_z_pos=np.median(z[z > 0]),
                    p90_z_pos=np.quantile(z[z > 0], 0.9), median_z_pos_sd=np.median(z[z > 0]) / z.std(ddof=1),
                    p90_z_pos_sd=np.quantile(z[z > 0], 0.9) / z.std(ddof=1), pangsa_indeks_zulang=zu.sum() / z.sum(),
                    kor_xmax_xulang=np.corrcoef(xm.ravel(), xu.ravel())[0, 1],
                    kor_xmax_xulang_dalam=np.corrcoef(within(xm), within(xu))[0, 1],
                    n_gempa_menyumbang=len(np.unique(ks.q[live])), n_rangkaian_menyumbang=len(np.unique(SIDX[ks.q[live]])),
                    n_pasangan=int(live.sum()), pangsa_satuan_z_naik=(np.diff(z, axis=1) > 0).any(1).mean(),
                    pangsa_satuan_zulang_naik=(np.diff(zu, axis=1) > 0).any(1).mean(),
                    sd_z=z.std(ddof=1), sd_zmax=zm.std(ddof=1), sd_zulang=zu.std(ddof=1),
                    rata_z_per_gelombang=str(dict(zip(B11, z.mean(0).round(3)))),
                    pangsa_z_pos_per_gelombang=str(dict(zip(B11, (z > 0).mean(0).round(3))))))
DESdf = pd.DataFrame(DES)
with pd.option_context("display.width", 320, "display.max_columns", 40, "display.max_colwidth", 120):
    log.info("descriptives, 17,505 balanced B11 units, waves 2011-2024 (exposure only):\n" + DESdf.round(4).T.to_string())
DESdf.to_csv(OUT_TAB / "p62_deskripsi.csv", index=False)
c60 = pd.read_csv(K.TAB / "p60_cakupan.csv")
c60 = c60[(c60.sampel.str.startswith("B11")) & (c60.indeks == "opsi2")].iloc[0]
k60 = pd.read_csv(K.TAB / "p60_stok_korelasi.csv")
k60 = k60[(k60.sampel.str.startswith("B11")) & (k60.indeks == "opsi2") & (k60.terhadap == "shakemap")].iloc[0]
zA = OBS["V"][0][np.ix_(ROWS, cB)]
e_ = (abs(DES[0]["pangsa_z_pos"] - c60.pangsa_positif_B11), abs(DES[0]["n_gempa_menyumbang"] - c60.n_gempa_menyumbang),
      abs(np.corrcoef(zA.ravel(), sm56.ravel())[0, 1] - k60.pearson))
cek("A2 Allen stock = opsi 2 of p60 (D94): |diff| share positive, contributing quakes, Pearson with the p56 ShakeMap column",
    f"{e_[0]:.2e}; {e_[1]:.0f}; {e_[2]:.2e}", e_[0] < 1e-12 and e_[1] == 0 and e_[2] < 1e-10)

KOR = []
xA = zA - MU["V"][0][np.ix_(ROWS, cB)] - MU["V"][1][np.ix_(ROWS, cB)]
for nm, (zz, mu_) in REF.items():
    KOR.append(dict(terhadap=nm, pearson_mentah=np.corrcoef(zA.ravel(), zz.ravel())[0, 1],
                    spearman_mentah=stats.spearmanr(zA.ravel(), zz.ravel()).statistic,
                    pearson_terekentering=np.corrcoef(xA.ravel(), (zz - mu_).ravel())[0, 1],
                    pearson_dalam_satuan=np.corrcoef(within(zA), within(zz))[0, 1],
                    pearson_terekentering_dalam_satuan=np.corrcoef(within(xA), within(zz - mu_))[0, 1], n_satuan=N))
z6 = OBS["VI"][0][np.ix_(ROWS, cB)]
x6 = z6 - MU["VI"][0][np.ix_(ROWS, cB)] - MU["VI"][1][np.ix_(ROWS, cB)]
KOR.append(dict(terhadap="allen_ambang_VI", pearson_mentah=np.corrcoef(zA.ravel(), z6.ravel())[0, 1],
                spearman_mentah=stats.spearmanr(zA.ravel(), z6.ravel()).statistic,
                pearson_terekentering=np.corrcoef(xA.ravel(), x6.ravel())[0, 1],
                pearson_dalam_satuan=np.corrcoef(within(zA), within(z6))[0, 1],
                pearson_terekentering_dalam_satuan=np.corrcoef(within(xA), within(x6))[0, 1], n_satuan=N))
KORdf = pd.DataFrame(KOR)
log.info("correlations of the Allen stock (17,505 units, B11 waves; within = unit and wave effects removed; ShakeMap "
         "stock with catalogue dates for matched events, as p58):\n" + KORdf.round(4).to_string(index=False))
KORdf.to_csv(OUT_TAB / "p62_korelasi.csv", index=False)

# ── map (style of p38) ───────────────────────────────────────────────────────────────────────────────────────
lon_all, lat_all, qlat, qlon = Z["ulon"], Z["ulat"], Z["qlat"], Z["qlon"]
gs = zA / sdB
pos_vals = gs[gs > 0]
norm = LogNorm(vmin=float(np.quantile(pos_vals, 0.02)), vmax=float(np.quantile(pos_vals, 0.995)))
cmap = plt.get_cmap("YlGnBu")
plt.rcParams.update({"font.size": 8})
fig, axs = plt.subplots(3, 2, figsize=(11.5, 7.6))
fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.12, hspace=0.18, wspace=0.08)
axs = axs.ravel()
M6 = []
for ax, w, j in zip(axs[:5], B11, range(5)):
    ax.scatter(lon_all, lat_all, s=0.15, color="#e3e7eb", rasterized=True, zorder=1)
    o = np.argsort(gs[:, j])
    g_, lo_, la_ = gs[o, j], lon_all[ROWS][o], lat_all[ROWS][o]
    ax.scatter(lo_[g_ == 0], la_[g_ == 0], s=0.4, color="#c9ced3", rasterized=True, zorder=2)
    sc = ax.scatter(lo_[g_ > 0], la_[g_ > 0], s=0.5, c=g_[g_ > 0], cmap=cmap, norm=norm, rasterized=True, zorder=3)
    c = WAVES.index(w)
    new = (tq > EN[c - 1]) & (tq <= EN[c]) & (mag >= 6.0)
    ax.scatter(qlon[new], qlat[new], s=3 * (mag[new] - 5.0) ** 3, facecolors="none", edgecolors="#c0553a",
               linewidths=0.6, zorder=4)
    M6.append(dict(gelombang=w, n_gempa_m6_sejak_pencacahan_sebelumnya=int(new.sum()),
                   n_m7=int((new & (mag >= 7.0)).sum()), m_maks=float(mag[new].max()) if new.any() else np.nan,
                   rata_stok_sd=float(gs[:, j].mean()), median_stok_sd=float(np.median(gs[:, j])),
                   p99_stok_sd=float(np.quantile(gs[:, j], .99)), pangsa_nol=float((gs[:, j] == 0).mean())))
    ax.set_title(f"PODES {w}  (gempa M$\\geq$6 baru: {int(new.sum())})", fontsize=8.5, loc="left")
    ax.set_xlim(94.5, 141.5)
    ax.set_ylim(-11.5, 6.5)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
cax = fig.add_axes([0.06, 0.055, 0.42, 0.014])
cb = fig.colorbar(sc, cax=cax, orientation="horizontal")
cb.set_label("Indeks (satuan SD panel 2011–2024, skala log)\nabu-abu = nol: tidak ada guncangan prediksi di atas MMI V", fontsize=7.5)
ax = axs[5]
bins = np.logspace(np.log10(pos_vals.min()), np.log10(pos_vals.max()), 50)
for j, (w, col) in enumerate(zip(B11, plt.get_cmap("Blues")(np.linspace(0.35, 0.95, 5)))):
    ax.hist(gs[:, j][gs[:, j] > 0], bins=bins, histtype="step", color=col, lw=1.1,
            label=f"{w}: rerata {gs[:, j].mean():.2f}, nol {100 * (gs[:, j] == 0).mean():.1f}%".replace(".", ","))
ax.set_xscale("log")
ax.set_xlabel("Indeks (satuan SD, skala log)")
ax.set_ylabel("Jumlah satuan")
ax.set_title("Sebaran indeks per gelombang", fontsize=8.5, loc="left")
ax.legend(frameon=False, fontsize=7)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
fig.suptitle("Paparan gempa per desa, indeks Allen: $\\sum 2^{-a/6}\\,\\max(0,\\mathrm{MMI}-5)$, MMI prediksi Allen et al. (2012), "
             "jarak hiposentral, gempa sejak 2000\n17.505 satuan KRB tinggi; lingkaran merah: gempa M$\\geq$6 sejak "
             "pencacahan sebelumnya", fontsize=9, color="#2f3e4e")
axs[5].set_position([0.58, 0.12, 0.38, 0.22])
fig.savefig(OUT_FIG / "p62_peta_allen.pdf", bbox_inches="tight", dpi=200)
fig.savefig(OUT_FIG / "p62_peta_allen.png", bbox_inches="tight", dpi=150)
fig.savefig(REP / "fig_peta_allen.pdf", bbox_inches="tight", dpi=200)
plt.close(fig)
M6df = pd.DataFrame(M6)
log.info("map data by wave (stock in SD units of the B11 panel; quakes M >= 6 since the previous enumeration):\n"
         + M6df.round(3).to_string(index=False))
M6df.to_csv(OUT_TAB / "p62_gempa_m6.csv", index=False)
cek("A3 index, mu, descriptives, correlations and map finished before the outcome file is opened", pq_path.name, True)

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# G2: the only part that opens the outcome file (D87 rule: y residual x COUNTERFACTUAL exposures only)
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = S.pivot(index="uid", columns="wave", values="y")
Yw = Yw[Yw.notna().all(axis=1)]
assert (Yw.index.to_numpy() == UID[ROWS]).all() and [int(c) for c in Yw.columns] == B11
Y = Yw.to_numpy(float)
U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
prov_i = np.unique(U1.prov.to_numpy(), return_inverse=True)[1]
prov_n = np.bincount(prov_i).astype(float)
ybar = Y.mean()
log.info(f"G2 sample: {N:,} units, {len(np.unique(U1.kabn))} districts, {len(prov_n)} provinces, mean y {ybar:.4f}")


def demean(A: np.ndarray, fe: str) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    if fe == "N":
        return (Ai - Ai.mean(0, keepdims=True)).ravel()
    out = np.empty_like(Ai)
    for j in range(Ai.shape[1]):
        out[:, j] = Ai[:, j] - (np.bincount(prov_i, Ai[:, j]) / prov_n)[prov_i]
    return out.ravel()


SPECS = {"1_FE": "N", "2_ProvGel": "P"}
# sequences that carry the identifying variation (observed exposure only; shares sum to one)
SEQ = []
for cell in KA:
    ks = SUBK[cell]
    Wf = w_gmpe(tq, HALF)
    z, zm = OBS[cell][0][np.ix_(ROWS, cB)], OBS[cell][1][np.ix_(ROWS, cB)]
    for sp, fe in SPECS.items():
        for comp_nm, target in (("total", z), ("ulang", z - zm), ("max", zm)):
            R = demean(target, fe).reshape(N, len(cB))
            num, anyc = np.zeros(NS_), np.zeros(NS_, bool)
            for j, c in enumerate(cB):
                zs = ks.comp(Wf[:, c])[2]
                ismax = zs >= zm[ks.gu, j] - 1e-15
                use = {"total": zs, "ulang": np.where(ismax, 0.0, zs), "max": np.where(ismax, zs, 0.0)}[comp_nm]
                num += np.bincount(ks.gs, use * R[ks.gu, j], minlength=NS_)
                anyc |= np.bincount(ks.gs, use > 0, minlength=NS_) > 0
            tot = float((R ** 2).sum())
            assert abs(num.sum() - tot) <= 1e-6 * tot, (cell, sp, comp_nm, num.sum(), tot)
            sh = num / tot
            o = np.argsort(-sh)
            cum = np.cumsum(sh[o])
            SEQ.append(dict(sel=cell, spek=sp, komponen=comp_nm, n_rangkaian_menyumbang=int(anyc.sum()),
                            n_pangsa_di_atas_1pct=int((sh > 0.01).sum()), n_efektif_varians=1.0 / (sh ** 2).sum(),
                            n_untuk_50pct=int(np.searchsorted(cum, 0.5) + 1), n_untuk_90pct=int(np.searchsorted(cum, 0.9) + 1),
                            pangsa_terbesar=sh[o[0]], pangsa_rangkaian_sebelum_2011=sh[tq[sq_codes] < EN[cB[0]]].sum(),
                            lima_terbesar="; ".join(f"{SEQ_LABEL[s_]} {100 * sh[s_]:.1f}%" for s_ in o[:5])))
SEQdf = pd.DataFrame(SEQ)
with pd.option_context("display.width", 320, "display.max_columns", 40, "display.max_colwidth", 200):
    log.info("sequences carrying the identifying variation (share of sequence s = <z_s, Mz> / <Mz, Mz>, M = the fixed "
             "effects of the spec; pangsa_rangkaian_sebelum_2011 = sequences that start before the 2011 enumeration, whose "
             "variation inside the panel is decay only):\n" + SEQdf.round(3).to_string(index=False))
SEQdf.to_csv(OUT_TAB / "p62_rangkaian.csv", index=False)

z, zm = OBS["V"][0][np.ix_(ROWS, cB)], OBS["V"][1][np.ix_(ROWS, cB)]
SD = dict(max=zm.std(ddof=1), ulang=(z - zm).std(ddof=1), total=z.std(ddof=1))
mM, mU = MU["V"][0][np.ix_(ROWS, cB)], MU["V"][1][np.ix_(ROWS, cB)]
ST = {sp: dict(fe=fe, yt=demean(Y, fe), mo=dict(max=demean(mM / SD["max"], fe), ulang=demean(mU / SD["ulang"], fe),
                                               total=demean((mM + mU) / SD["total"], fe))) for sp, fe in SPECS.items()}
KS = SUBK["V"]
rng = np.random.default_rng(SEED_RI)
NULL2, NULL1 = {sp: [] for sp in SPECS}, {sp: [] for sp in SPECS}
for b in range(NRI):
    zb, zmb = KS.waves(w_gmpe(draw(rng), HALF)[:, cB])
    for sp, S_ in ST.items():
        pc = {c: demean(v / SD[c], S_["fe"]) - S_["mo"][c] for c, v in (("max", zmb), ("ulang", zb - zmb), ("total", zb))}
        NULL2[sp].append(np.linalg.lstsq(np.column_stack([pc["max"], pc["ulang"]]), S_["yt"], rcond=None)[0])
        NULL1[sp].append((pc["total"] @ S_["yt"]) / (pc["total"] @ pc["total"]))     # y residual x COUNTERFACTUAL only
    if (b + 1) % 500 == 0:
        log.info(f"  null draws: {b + 1}/{NRI}")
G2 = []
for sp in SPECS:
    n2, n1 = np.array(NULL2[sp]), np.array(NULL1[sp])
    for koef, sd_ in (("beta_total", n1.std(ddof=1)), ("beta_max", n2[:, 0].std(ddof=1)), ("beta_ulang", n2[:, 1].std(ddof=1))):
        G2.append(dict(spek=sp, koef=koef, sd_nol=sd_, mde_pp=2.8 * sd_, rata_y=ybar, mde_pct=100 * 2.8 * sd_ / ybar,
                       n_satuan=N, n_gelombang=len(cB), n_tarikan=NRI))
G2df = pd.DataFrame(G2)
log.info("G2 power of the Allen index, D87 rule (observed y residual x counterfactual exposures only; MDE = 2.8 x SD "
         "null; per SD of each component on the sample):\n" + G2df.round(4).to_string(index=False))
G2df.to_csv(OUT_TAB / "p62_g2.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT_TAB / "p62_cek.csv", index=False)
for f in [pq_path, OUT_FIG / "p62_peta_allen.pdf", REP / "fig_peta_allen.pdf"] + [
        OUT_TAB / f"p62_{x}.csv" for x in ("deskripsi", "korelasi", "rangkaian", "g2", "gempa_m6", "cek")]:
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done; the observed Allen index was not paired with the outcome")
