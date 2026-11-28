"""
p77c_bagian2b_5_6.py  (v2_fable; deviations D108, D108b and D109, logged BEFORE this code; EXPLORATORY)
--------------------
D108 parts 2b, 4, 5 and 6 (everything that needs a new mu or a new scheme), with the corrected province code (D109).
  2b  grid {with, without wave 2021} x {with, without the Palu and Lombok sequences}; the sequences get weight zero in
      the observed and counterfactual catalogues, mu recomputed (2,000); all four cells with the first 1,000 RI draws.
  4   placebo redesign for M1 and M2, read from the p78 tables (no new estimation): half-width of the placebo RI set,
      smallest placebo effect that is excluded, ratio |placebo| / |main|, bias that makes the main RI set contain zero.
  5   scheme S5: sequence start dates permuted within zone x period (2000-2007, 2008-2015, 2016-2024; earlier starts
      among themselves); mu 2,000, RI 5,000 for M1, M2 and d; design-based size from 400 stored catalogues.
  6   K: threshold VI; Uhrhammer (1986) windows (distance exp(-1.024 + 0.804 M) km, time exp(-2.87 + 1.235 M) days,
      as in OpenQuake hmtk; clustering algorithm of p14, S3 draw on the new sequences); placebo K (decayed count of
      sequences whose FIRST qualifying quake at the unit falls in [E_t, E_{t+1})). mu 2,000, RI 1,000.
Stars from the RI p-value (method A; d: method B); RI sets rounded outwards.
Output: 5. output/tables/p77_{c_estimasi,4_plasebo,5_ukuran,c_catatan,c_cek}.csv; 2. log/p77c_bagian2b_5_6.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p77c_bagian2b_5_6.py"   (smoke: P77_SMOKE=1 P77_OUT=dir)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p76_umum as E  # noqa: E402
import p77_umum as E7  # noqa: E402

K, U, N, NW5, B11, SPECS, EN, cB, cP, HALF = E.K, E.U, E.N, E.NW5, E.B11, E.SPECS, E.EN, E.cB, E.cP, E.HALF
SMOKE = os.environ.get("P77_SMOKE", "0") == "1"
log = K.get_log("p77c_bagian2b_5_6" + ("_smoke" if SMOKE else ""))
NMU, NRI1, NRI5, NSTORE = (20, 30, 30, 12) if SMOKE else (2000, 1000, 5000, 400)
SEED_MU, SEED_RI = 20261210, 20261212
OUT = Path(os.environ["P77_OUT"]) if SMOKE else K.TAB
CEK, NOTE, R = [], [], []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=nilai, keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")


KOR = E7.koreksi_provinsi()
cek("X0 province correction of D109", str(KOR), KOR["n_dikoreksi"] == 9 and (E.PROV != 0).all())
EL, KA, tq, w_gmpe, T_MULAI = E.EL, E.KA, E.tq, E.w_gmpe, E.T_MULAI
lab, SIDX, hdq = E.ML["label"], E.ML["SIDX"], E.EL.iloc[E.ML["sq_codes"]]
PAP = E.Paparan(KA)
OBS = PAP.ukur(tq)
P74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "K", "mu_G", "mu_N", "mu_L", "mu_NL", "mu_K"])
piv = lambda c: P74.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=B11).to_numpy()   # noqa: E731
MU0 = {k: piv("mu_" + k) for k in ("G", "N", "L", "NL", "K")}
MUK = MU0.pop("K")                                                 # kept apart: E.harap expects exposure terms only
SD0 = E.skala(OBS)
ALL, NO21, W4S = E.Sampel("semua"), E.Sampel("tanpa 2021", cols=[0, 1, 2, 4]), E.Sampel("tanpa 2024", cols=[0, 1, 2, 3])
GI = np.repeat(np.unique(E.KAB, return_inverse=True)[1], NW5)
NG = int(GI.max()) + 1

# ── exposures and counting kernels ───────────────────────────────────────────────────────────────────────────
ym = hdq.time.dt.strftime("%Y-%m").to_numpy()
sPL = (lab == "M7.5 2018-09 luar_slab") | (np.isin(ym, ["2018-07", "2018-08"]) & hdq.latitude.between(-9.5, -7.5).to_numpy()
                                             & hdq.longitude.between(115.5, 118.0).to_numpy() & (hdq.mag.to_numpy() >= 6.0))
qPL = sPL[SIDX]
note("2b rangkaian yang dibuang (Palu dan Lombok)", str(lab[sPL].tolist()), f"{int(qPL.sum())} gempa; satuan sampel terkena {int((np.asarray(KA[:, qPL].sum(1)).ravel() > 0).sum()):,}")
PAPX = E.Paparan((KA @ sparse.diags((~qPL).astype(float))).tocsr())
OBSX = PAPX.ukur(tq)


def buat_frek(kern_) -> tuple:
    gst = np.flatnonzero(np.r_[True, np.diff(kern_.gid) > 0])
    ns = dict(np=np, cB=cB, N=N, NW5=NW5, kern=kern_, GST=gst)
    exec(compile(E.P74[E.P74.index("def frek(Wg"):E.P74.index("def ukur(t")], "p74_frek", "exec"), ns)
    return ns["frek"], gst


kern = E.kern
frek0, GST0 = buat_frek(kern)
K_obs = frek0(w_gmpe(tq, HALF))
cek("X1 K recomputed here = p74 (max |diff|)", f"{np.abs(K_obs - piv('K')).max():.1e}", np.abs(K_obs - piv("K")).max() < 1e-10)
coo = KA.tocoo()
m6 = coo.data >= 1.0
kernVI = E.ML["Kern"](coo.row[m6].astype(np.int64), coo.col[m6].astype(np.int64), coo.data[m6], N)
frekVI, _ = buat_frek(kernVI)
# Uhrhammer (1986) windows in place of Gardner-Knopoff, same algorithm (p14 segment with two lines replaced)
seg = U.P14[U.P14.index("mag, tdays = E.mag.to_numpy()"):U.P14.index('sz = E.groupby("seq").size()')]
for a, b in (("L = 10 ** (0.1238 * mag + 0.983)", "L = np.exp(-1.024 + 0.804 * mag)"),
             ("T = np.where(mag >= 6.5, 10 ** (0.032 * mag + 2.7389), 10 ** (0.5409 * mag - 0.547))", "T = np.exp(-2.87 + 1.235 * mag)")):
    assert seg.count(a) == 1, a
    seg = seg.replace(a, b)
ELU = EL.copy()
exec(compile(seg, "p14_uhrhammer", "exec"), dict(np=np, E=ELU))
MLU = U.mesin(ELU)
kernU = MLU["Kern"](coo.row.astype(np.int64), coo.col.astype(np.int64), coo.data, N)
frekU, _ = buat_frek(kernU)
note("6 rangkaian: Gardner-Knopoff lawan Uhrhammer", f"{len(E.ML['sq_codes']):,} lawan {len(MLU['sq_codes']):,}",
     f"kelompok satuan x rangkaian {kern.G:,} lawan {kernU.G:,}; gempa dengan kepala rangkaian berbeda {int((EL.seq.to_numpy() != ELU.seq.to_numpy()).sum()):,} dari {len(EL):,}")
DEC = PAP.dec


def k_baru(t: np.ndarray) -> np.ndarray:
    """Decayed count of sequences whose FIRST qualifying quake (since 2000) at the unit falls in [E_{t-1}, E_t)."""
    tmin = np.minimum.reduceat(np.where(t[kern.q] >= T_MULAI, t[kern.q], np.inf), GST0)
    out = np.zeros((N, NW5))
    for j in range(NW5):
        m = (tmin >= EN[cP[j]]) & (tmin < EN[cB[j]])
        out[:, j] = np.bincount(kern.gu[m], 2.0 ** (-(EN[cB[j]] - tmin[m]) / 365.25 / HALF), minlength=N)
    return out


def k_semua(t: np.ndarray) -> np.ndarray:
    tmin = np.minimum.reduceat(np.where(t[kern.q] >= T_MULAI, t[kern.q], np.inf), GST0)
    return np.column_stack([np.bincount(kern.gu[tmin < EN[c]], 2.0 ** (-(EN[c] - tmin[tmin < EN[c]]) / 365.25 / HALF), minlength=N) for c in cB])


cek("X2 K from first-qualifying dates = K of p74 (max |diff|)", f"{np.abs(k_semua(tq) - K_obs).max():.1e}", np.abs(k_semua(tq) - K_obs).max() < 1e-10)
geser = lambda A: np.column_stack([A[:, 1:], np.zeros(N)])        # noqa: E731  value of the next wave; last column unused
# S5: permutation of sequence start dates within zone x period
heads, member, offset, zones = E.heads, E.member, E.offset, E.zones
h0 = tq[heads]
per = np.digitize(h0, [T_MULAI, float((pd.Timestamp("2008-01-01") - U.T0).days), float((pd.Timestamp("2016-01-01") - U.T0).days)])
STRATA = [np.flatnonzero((zones[heads] == z_) & (per == p_)) for z_ in np.unique(zones[heads]) for p_ in range(4)]
STRATA = [s_ for s_ in STRATA if len(s_)]
note("5 skema S5: sel zona x periode", len(STRATA), f"rangkaian per sel: min {min(map(len, STRATA))}, median {int(np.median(list(map(len, STRATA))))}, maks {max(map(len, STRATA))}; "
     f"sel dengan < 10 rangkaian {sum(len(s_) < 10 for s_ in STRATA)}")


def draw5(rng) -> np.ndarray:
    hs = h0.copy()
    for idx in STRATA:
        hs[idx] = h0[rng.permutation(idx)]
    return hs[member] + offset


# ── expectations ─────────────────────────────────────────────────────────────────────────────────────────────
def rata(fun, drawer, tag: str) -> dict:
    rng, acc = np.random.default_rng(SEED_MU), {}
    for b in range(NMU):
        for k, v in fun(drawer(rng)).items():
            acc[k] = acc.get(k, 0.0) + v
        if (b + 1) % 500 == 0:
            log.info(f"  mu {tag}: {b + 1}/{NMU}")
    return {k: v / NMU for k, v in acc.items()}


def gnl_nl(pap, t) -> dict:
    d = pap.ukur(t)
    d["NL"] = d["N"] * d["L"]
    return d


def s3_semua(t: np.ndarray) -> dict:
    d = {"main_" + k: v for k, v in gnl_nl(PAP, t).items()}
    d.update({"x_" + k: v for k, v in gnl_nl(PAPX, t).items()})
    d["KVI"], d["KB"] = frekVI(w_gmpe(t, HALF)), k_baru(t)
    return d


M3 = rata(s3_semua, E.DRAW["S3"], "S3 (tanpa Palu/Lombok, K ambang VI, K baru)")
if not SMOKE:
    e_ = max(np.abs(M3["main_" + k] - MU0[k]).max() for k in ("G", "N", "L", "NL"))
    cek("X3 mu of the main exposure in this stream = p74 (max |diff|)", f"{e_:.1e}", e_ < 1e-9)
MUX = {k: M3["x_" + k] for k in ("G", "N", "L", "NL")}
MKU = rata(lambda t: {"KU": frekU(w_gmpe(t, HALF))}, MLU["draw"], "S3 pada rangkaian Uhrhammer")["KU"]
MU5 = rata(lambda t: gnl_nl(PAP, t), draw5, "S5")
KVI_o, KU_o, KB_o = frekVI(w_gmpe(tq, HALF)), frekU(w_gmpe(tq, HALF)), k_baru(tq)
sdK, sdKVI, sdKU, sdPK = K_obs.std(ddof=1), KVI_o.std(ddof=1), KU_o.std(ddof=1), geser(KB_o)[:, :-1].std(ddof=1)
note("6 K: rata-rata teramati dan mu", f"K {K_obs.mean():.3f} / {MUK.mean():.3f}; K ambang VI {KVI_o.mean():.3f} / {M3['KVI'].mean():.3f}; K Uhrhammer {KU_o.mean():.3f} / {MKU.mean():.3f}; "
     f"K baru {KB_o.mean():.3f} / {M3['KB'].mean():.3f}", f"korelasi K dengan K VI {np.corrcoef(K_obs.ravel(), KVI_o.ravel())[0, 1]:.3f}, dengan K Uhrhammer {np.corrcoef(K_obs.ravel(), KU_o.ravel())[0, 1]:.3f}")
note("5 mu S5 lawan S3", f"rata-rata mu_G {MU5['G'].mean():.3f} lawan {MU0['G'].mean():.3f}; mu_N {MU5['N'].mean():.3f} lawan {MU0['N'].mean():.3f} (teramati G {OBS['G'].mean():.3f}, N {OBS['N'].mean():.3f})",
     f"korelasi G - mu S5 dengan S3: tingkat {np.corrcoef((OBS['G'] - MU5['G']).ravel(), (OBS['G'] - MU0['G']).ravel())[0, 1]:.4f}, spek 2 "
     f"{np.corrcoef(ALL.dm(OBS['G'] - MU5['G'], 'P'), ALL.dm(OBS['G'] - MU0['G'], 'P'))[0, 1]:.4f}")


def kumpul(est, bagian, varian, pakai="A", sama=False, sets=True):
    rows = est.rows(E.LAB, E.UNI, sets=sets)
    if sama:
        rows[0].update(koef="d = gamma_N/SD(N) - gamma_L/SD(L)", satuan="pp per satuan dosis mentah")
        rows = E.rapikan(rows[:1], "B")
    else:
        rows = E.rapikan(rows, pakai)
    for r in rows:
        R.append(dict(bagian=bagian, varian=varian, **r))


# ── part 2b and part 6 (threshold VI, placebo K): first 1,000 draws of the S3 stream ─────────────────────────
GNL = ["G", "N", "L"]
MOD = {"M1 G": ["G"], "M2 N, L": ["N", "L"]}
CELLS = {("dengan 2021", "dengan Palu dan Lombok"): (ALL, OBS, MU0, "main"), ("tanpa 2021", "dengan Palu dan Lombok"): (NO21, OBS, MU0, "main"),
         ("dengan 2021", "tanpa Palu dan Lombok"): (ALL, OBSX, MUX, "x"), ("tanpa 2021", "tanpa Palu dan Lombok"): (NO21, OBSX, MUX, "x")}
E2 = {}
for cell, (smp, ob, mu, _) in CELLS.items():
    To, Eo = E.suku(ob, mu, SD0), E.harap(mu, SD0)
    for sp, fe in SPECS.items():
        t_, e_ = smp.dms(To, fe, GNL), smp.dms(Eo, fe, GNL)
        for mn, ks in MOD.items():
            E2[cell, sp, mn] = smp.Est(mn, sp, ks, t_, e_, smp.yt[fe])
E6 = {}
for sp, fe in SPECS.items():
    E6["K ambang VI", sp] = ALL.Est("M4a K (ambang VI)", sp, ["K"], {"K": ALL.dm(KVI_o / sdKVI, fe)}, {"K": ALL.dm(M3["KVI"] / sdKVI, fe)}, ALL.yt[fe])
    E6["plasebo K", sp] = W4S.Est("M4a K + plasebo K", sp, ["K", "P"], {"K": W4S.dm(K_obs / sdK, fe), "P": W4S.dm(geser(KB_o) / sdPK, fe)},
                                  {"K": W4S.dm(MUK / sdK, fe), "P": W4S.dm(geser(M3["KB"]) / sdPK, fe)}, W4S.yt[fe])
rng = np.random.default_rng(SEED_RI)
for b in range(NRI1):
    t = E.DRAW["S3"](rng)
    D = {"main": PAP.ukur(t), "x": PAPX.ukur(t)}
    for cell, (smp, _, mu, src) in CELLS.items():
        T = E.suku(D[src], mu, SD0)
        for sp, fe in SPECS.items():
            t_ = smp.dms(T, fe, GNL)
            for mn in MOD:
                E2[cell, sp, mn].add(t_)
    Wg = w_gmpe(t, HALF)
    kv, kb, k0 = frekVI(Wg), geser(k_baru(t)), frek0(Wg)
    for sp, fe in SPECS.items():
        E6["K ambang VI", sp].add({"K": ALL.dm(kv / sdKVI, fe)})
        E6["plasebo K", sp].add({"K": W4S.dm(k0 / sdK, fe), "P": W4S.dm(kb / sdPK, fe)})
    if (b + 1) % 100 == 0:
        log.info(f"  RI parts 2b and 6 (S3): {b + 1}/{NRI1} draws")
for (cell, sp, mn), est in E2.items():
    kumpul(est, "2b kisi 2021 x Palu/Lombok", f"{cell[0]}, {cell[1]}")
EU = {sp: ALL.Est("M4a K (jendela Uhrhammer)", sp, ["K"], {"K": ALL.dm(KU_o / sdKU, fe)}, {"K": ALL.dm(MKU / sdKU, fe)}, ALL.yt[fe]) for sp, fe in SPECS.items()}
rng = np.random.default_rng(SEED_RI)
for b in range(NRI1):
    ku = frekU(w_gmpe(MLU["draw"](rng), HALF))
    for sp, fe in SPECS.items():
        EU[sp].add({"K": ALL.dm(ku / sdKU, fe)})
    if (b + 1) % 250 == 0:
        log.info(f"  RI part 6 (Uhrhammer sequences): {b + 1}/{NRI1} draws")
for (var, sp), est in E6.items():
    kumpul(est, "6 K", var)
for sp, est in EU.items():
    kumpul(est, "6 K", "K jendela Uhrhammer")
for r in R:
    if r["bagian"] == "6 K" and r["koef"].startswith("plasebo"):
        r["koef"] = "plasebo K (rangkaian baru masa depan)"

# ── part 5: scheme S5 (RI 5,000) and its design-based size ───────────────────────────────────────────────────
E5 = {}
To5, Eo5 = E.suku(OBS, MU5, SD0), E.harap(MU5, SD0)
for sp, fe in SPECS.items():
    t_, e_ = ALL.dms(To5, fe, GNL), ALL.dms(Eo5, fe, GNL)
    E5[sp, "M1 G"] = ALL.Est("M1 G", sp, ["G"], t_, e_, ALL.yt[fe])
    E5[sp, "M2 N, L"] = ALL.Est("M2 N, L", sp, ["N", "L"], t_, e_, ALL.yt[fe])
    E5[sp, "M2 kesamaan"] = ALL.Est("M2 kesamaan per satuan mentah", sp, ["N", "L"], t_, e_, ALL.yt[fe], E.a_sama(SD0))
XS = {sp: np.empty((N * NW5, NSTORE * 3), np.float32) for sp in SPECS}
QS = {sp: np.empty((NSTORE, NG, 3)) for sp in SPECS}
RS = {sp: np.empty((NSTORE, NG, 3, 3)) for sp in SPECS}
Mo5 = {sp: np.column_stack([ALL.dm(Eo5[k], fe) for k in GNL]) for sp, fe in SPECS.items()}
csum = lambda v: np.bincount(GI, v, minlength=NG)                  # noqa: E731
rng = np.random.default_rng(SEED_RI)
for b in range(NRI5):
    T = E.suku(PAP.ukur(draw5(rng)), MU5, SD0)
    for sp, fe in SPECS.items():
        t_ = ALL.dms(T, fe, GNL)
        for mn in ("M1 G", "M2 N, L", "M2 kesamaan"):
            E5[sp, mn].add(t_)
        if b < NSTORE:                                             # the outcome is paired with COUNTERFACTUAL catalogues only
            Xb = np.column_stack([t_[k] for k in GNL]) - Mo5[sp]
            XS[sp][:, 3 * b:3 * b + 3] = Xb
            QS[sp][b] = np.column_stack([csum(Xb[:, j] * ALL.yt[fe]) for j in range(3)])
            for i in range(3):
                for j in range(i, 3):
                    RS[sp][b, :, i, j] = RS[sp][b, :, j, i] = csum(Xb[:, i] * Xb[:, j])
    if (b + 1) % 250 == 0:
        log.info(f"  RI part 5 (S5): {b + 1}/{NRI5} draws")
for (sp, mn), est in E5.items():
    kumpul(est, "5 skema S5", "S5: permutasi dalam zona x periode", sama=mn.endswith("kesamaan"))


def rate(p: np.ndarray) -> dict:
    out = {}
    for a_ in (0.05, 0.10):
        r = float((p < a_).mean())
        out[f"tolak_{int(a_ * 100)}pct"], out[f"se_mc_{int(a_ * 100)}pct"] = r, float(np.sqrt(r * (1 - r) / len(p)))
    return out


UK = []
cvec = np.array([1 / SD0["N"], -1 / SD0["L"]])
SCL = np.array([SD0["N"], SD0["L"]])
for sp, fe in SPECS.items():
    GR = (XS[sp].T @ XS[sp]).astype(float).reshape(NSTORE, 3, NSTORE, 3)
    pu = (XS[sp].T @ ALL.yt[fe].astype(np.float32)).astype(float).reshape(NSTORE, 3)
    Q, RR, keep = QS[sp], RS[sp], np.ones(NSTORE, bool)
    P = {k: [] for k in ("G RI", "G t", "N A", "N B", "N t", "L A", "L B", "L t", "d B", "d t")}
    GiG = 1.0 / np.array([GR[b, 0, b, 0] for b in range(NSTORE)])
    Gi2 = np.linalg.inv(np.array([GR[b, 1:, b, 1:] for b in range(NSTORE)]))
    for r in range(NSTORE):
        keep[:] = True
        keep[r] = False
        g = GR[r, 0, r, 0]
        bs = pu[r, 0] / g
        Sg = Q[r][:, 0] - RR[r][:, 0, 0] * bs
        P["G t"].append(2 * stats.t.sf(abs(bs / np.sqrt((Sg @ Sg) / g ** 2 * NG / (NG - 1))), NG - 1))
        P["G RI"].append(float((np.abs(pu[keep, 0] * GiG[keep]) >= abs(bs) - 1e-15).mean()))
        Grr = GR[r, 1:, r, 1:]
        Gri = np.linalg.inv(Grr)
        Xy = pu[r, 1:]
        b2 = Gri @ Xy
        S2 = Q[r][:, 1:] - RR[r][:, 1:, 1:] @ b2
        V = Gri @ (S2.T @ S2) @ Gri * NG / (NG - 1)
        Cbr = GR[:, 1:, r, 1:]
        for k_, nm in ((0, "N"), (1, "L")):
            o = 1 - k_
            P[f"{nm} t"].append(2 * stats.t.sf(abs(b2[k_] / np.sqrt(V[k_, k_])), NG - 1))
            bt = Xy[o] / Grr[o, o]
            for m_, bo, tobs in (("A", b2[o], b2[k_]), ("B", bt, (Gri @ (Xy - Grr[:, o] * bt))[k_])):
                Tb = np.einsum("bij,bj->bi", Gi2, pu[:, 1:] - Cbr[:, :, o] * bo)[keep, k_]
                P[f"{nm} {m_}"].append(float((np.abs(Tb) >= abs(tobs) - 1e-15).mean()))
        tobs = float(cvec @ b2)
        P["d t"].append(2 * stats.t.sf(abs(tobs / np.sqrt(cvec @ V @ cvec)), NG - 1))
        bt = float(SCL @ Xy) / float(SCL @ Grr @ SCL)
        Tb = (np.einsum("bij,bj->bi", Gi2, pu[:, 1:] - bt * (Cbr @ SCL)) @ cvec)[keep]
        P["d B"].append(float((np.abs(Tb) >= abs(tobs) - 1e-15).mean()))
    for k, v in P.items():
        hyp, met = k.split()
        UK.append(dict(skema="S5", spek=sp, hipotesis={"G": "beta_G = 0 (M1)", "N": "gamma_N = 0 (M2)", "L": "gamma_L = 0 (M2)", "d": "gamma_N/SD(N) = gamma_L/SD(L)"}[hyp],
                       metode={"RI": "RI (satu regresor)", "A": "RI A (plug-in tak terbatas)", "B": "RI B (plug-in terbatas)", "t": "uji t klaster kabupaten"}[met],
                       **rate(np.array(v)), n_replikasi=NSTORE))
    del GR
UKdf = pd.DataFrame(UK)
UKdf.to_csv(OUT / "p77_5_ukuran.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("part 5: design-based size under S5 (outcome fixed, realised exposure = a counterfactual catalogue):\n" + UKdf.round(4).to_string(index=False))

# ── part 4: placebo redesign, from the p78 tables (no new estimation) ────────────────────────────────────────
RC = pd.DataFrame(R)[["bagian", "varian", "model", "spek", "koef", "b", "bintang", "pct_rata", "p_ri", "p_ri_A", "lo_ri_A", "hi_ri_A", "p_ri_B", "se_kab", "mde_pct",
                      "n_satuan", "n_kab", "n_tarikan"]]
RC.to_csv(OUT / "p77_c_estimasi.csv", index=False)
with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 400, "display.max_colwidth", 50):
    log.info("PARTS 2b, 5, 6 (EXPLORATORY; corrected province code):\n" + RC[["bagian", "varian", "model", "spek", "koef", "b", "bintang", "p_ri", "lo_ri_A", "hi_ri_A",
                                                                              "n_tarikan"]].round(3).to_string(index=False))
if not SMOKE:
    UT, PG = pd.read_csv(K.TAB / "p78_utama.csv"), pd.read_csv(K.TAB / "p78_plasebo_gerbang.csv")
    P4 = []
    for mdl, kf in (("M1 G", "beta_G"), ("M2 N, L", "gamma_N")):
        for sp in SPECS:
            m = UT[(UT.skema == "S3") & (UT.model == mdl) & (UT.spek == sp) & (UT.koef == kf)].iloc[0]
            p = PG[(PG.model == mdl + " + plasebo") & (PG.spek == sp) & PG.koef.str.startswith("plasebo")].iloc[0]
            P4.append(dict(model=mdl, spek=sp, koef_utama=kf, b_utama=m.b, bintang_utama=m.bintang if isinstance(m.bintang, str) else "", p_ri_utama=m.p_ri_A,
                           lo_ri_utama=m.lo_ri_A, hi_ri_utama=m.hi_ri_A, b_plasebo=p.b, p_ri_plasebo=p.p_ri_A, lo_ri_plasebo=p.lo_ri_A, hi_ri_plasebo=p.hi_ri_A,
                           setengah_lebar_plasebo=(p.hi_ri_A - p.lo_ri_A) / 2, efek_plasebo_terkecil_yang_tersingkir=max(abs(p.lo_ri_A), abs(p.hi_ri_A)),
                           rasio_plasebo_thd_utama=abs(p.b) / abs(m.b),
                           plasebo_dapat_menyingkirkan_efek_sebesar_utama=bool(max(abs(p.lo_ri_A), abs(p.hi_ri_A)) < abs(m.b)),
                           bias_agar_himpunan_utama_memuat_nol=0.0 if m.lo_ri_A <= 0 <= m.hi_ri_A else min(abs(m.lo_ri_A), abs(m.hi_ri_A)),
                           gerbang_lama=p.gerbang))
    P4df = pd.DataFrame(P4)
    P4df.to_csv(OUT / "p77_4_plasebo.csv", index=False)
    with pd.option_context("display.width", 330, "display.max_columns", 40):
        log.info("part 4: placebo redesign (from p78 tables; the old gate stays reported):\n" + P4df.round(3).to_string(index=False))
pd.DataFrame(NOTE).to_csv(OUT / "p77_c_catatan.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "p77_c_cek.csv", index=False)
for f in ("c_estimasi", "4_plasebo", "5_ukuran", "c_catatan", "c_cek"):
    if (OUT / f"p77_{f}.csv").exists():
        log.info(f"output p77_{f}.csv  sha256 {K.sha256(OUT / f'p77_{f}.csv')}")
log.info("# done (parts 2b, 4, 5, 6)")
