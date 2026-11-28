"""
q09_paket_d123.py  (v2_fable; deviation D123, logged BEFORE this code; EXPLORATORY)
-----------------
Analysis package after the external evaluation, on the 2011-anchored units (Scordilis magnitudes, D122a):
 (A) radius: GMPE-ensemble PGA, reference rock, no threshold, rupture distance <= 100/200/300 km (300 = literature, D124a)
 (B) intensity: ensemble MMI on reference rock max(0, MMI-5); site MMI with thresholds IV and VI
 (C) age classes (0-1], (1-3], (3-6], >6 years, undecayed, for index 3 and index 5, jointly
 (D) 2021 tests for index 3 and 5: population / density quintile x wave FE, 2011 fight x wave FE, district x wave FE,
     exposure x 1{2021}, outcome without student-only fights
 (E) leave-one-sequence-out for the ten sequences with the largest index-5 new-shaking contribution
All recentred with RI (2,000 S3 draws, seed 20261212; mu 2,000 draws, seed 20261210); (A)/(B) also plain TWFE.
The q06 source is executed for units, outcome, points and the p82 chain (Scordilis patch); no q06 output is written.
Output: 5. output/tables/q09_{1_hasil,2_rangkaian,cek}.csv; 2. log/q09_paket_d123.log
"""
import os
import sys
import tempfile
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
SMOKE = os.environ.get("Q09_SMOKE", "0") == "1"
log = K.get_log("q09_paket_d123" + ("_smoke" if SMOKE else ""))
NMU, NRI = (10, 10) if SMOKE else (2000, 2000)
SEED_MU, SEED_RI = 20261210, 20261212
OUT = Path(os.environ["Q09_OUT"]) if SMOKE else TAB
B11 = [2011, 2014, 2018, 2021, 2024]
CEK = []
T_START = time.time()


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "q09_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    log.info(f"NOTE {butir}: {nilai} {ket}")


Q6 = (HERE / "q06_indeks_bertahap_2011.py").read_text()
seg = Q6[Q6.index("# ═════ (1) units, population, outcome"):Q6.index('KP = g["KER"]["P"]')]
ns = dict(globals())
exec(compile(seg, "q06_segment", "exec"), ns)
g, ME, EM, N, POP, Y, mem, AT = ns["g"], ns["ME"], ns["EM"], ns["N"], ns["POP"], ns["Y"], ns["mem"], ns["AT"]
ulon, ulat = ns["ulon"], ns["ulat"]
NQ = len(EM)
cB = g["cB"]
KP = g["KER"]["P"]


def loop(cm_for, sites):
    """All pairs within 700 km rupture distance: rows, cols, mean ln PGA of the GMPE set, rupture distance."""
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
        if (j + 1) % 5000 == 0:
            log.info(f"    loop {j + 1:,}/{NQ:,}, {time.time() - T_START:.0f} s")
    return np.concatenate(ri), np.concatenate(cj), np.concatenate(lv), np.concatenate(rr)


def spm(v, r, c):
    return sparse.csr_matrix((v, (r, c)), shape=(N, NQ))


log.info("rock ensemble, all pairs with rupture distance")
ri, cj, lv, rr = loop(lambda reg: g["CM"][reg], g["uniq_sites"](ulon, ulat, np.full(N, 760.0)))
pga, mmi = np.exp(lv).astype(np.float32), g["worden"](lv)
KER = {}
for R_ in (100, 200, 300):
    m = rr <= R_
    KER[f"R{R_}"] = spm(pga[m], ri[m], cj[m])
m = mmi >= 5.0
KER["RT"] = spm(pga[m], ri[m], cj[m])                                 # index 5
m = mmi > 5.0
KER["MMI_R5"] = spm((mmi[m] - 5.0).astype(np.float32), ri[m], cj[m])
note("radius", {f"R{R_}": KER[f"R{R_}"].nnz for R_ in (100, 200, 300)}, f"max rupture distance of MMI >= V pairs {float(rr[mmi >= 5].max()):.0f} km")
del ri, cj, lv, rr, pga, mmi
log.info("site ensemble, all pairs")
ri, cj, lv, rr = loop(lambda reg: g["CM"][reg], g["uniq_sites"](ulon, ulat, g["UV"]))
mmi = g["worden"](lv)
for kap in (4, 6):
    m = mmi > kap
    KER[f"MMI_S{kap}"] = spm((mmi[m] - kap).astype(np.float32), ri[m], cj[m])
m = mmi > 5.0
e_ = abs(int(m.sum()) - KP.nnz)
cek("C1 site ensemble pairs with MMI > 5 = p82 P kernel pairs", f"{int(m.sum()):,} vs {KP.nnz:,}", e_ == 0)
del ri, cj, lv, rr, mmi
for k, v in KER.items():
    note(f"kernel {k}", f"{v.nnz:,}")

# ── weights ──────────────────────────────────────────────────────────────────────────────────────────────────
EN5 = g["EN"][cB]
BINS = [(0, 1), (1, 3), (3, 6), (6, 99)]


def weights(t):
    Wg, Wn = ME["w_gmpe"](t, 6.0)[:, cB], ME["w_new"](t)
    age = (EN5[None, :] - t[:, None]) / 365.25
    ok = (age > 0) & (t[:, None] >= U.T_MULAI)
    Wb = [np.where(ok & (age > a) & (age <= b), 1.0, 0.0) if a > 0 else np.where(ok & (age <= b), 1.0, 0.0) for a, b in BINS]
    return Wg, Wn, Wb


# sequences for leave-one-out: largest index-5 new-shaking sums
Wg0, Wn0, _ = weights(ME["tq"])
seqv = EM.seq.to_numpy()
contrib = np.asarray(KER["RT"].sum(0)).ravel() * (Wg0 * Wn0).sum(1)
sq = pd.Series(contrib).groupby(seqv).sum().sort_values(ascending=False)
TOP = sq.index[:10].to_numpy()
SQT = []
for s_ in TOP:
    j = np.flatnonzero(seqv == s_)
    jm = j[np.argmax(EM.mag.to_numpy()[j])]
    SQT.append(dict(rangkaian=int(s_), gempa_terbesar=f"Mw{EM.mag.iloc[jm]:.1f} {EM.time.iloc[jm]:%Y-%m-%d} ({EM.latitude.iloc[jm]:.2f}, {EM.longitude.iloc[jm]:.2f})",
                    n_gempa=len(j), pangsa_guncangan_baru_indeks5=float(sq[s_] / sq.sum())))
pd.DataFrame(SQT).to_csv(OUT / "q09_2_rangkaian.csv", index=False)
log.info("leave-one-out sequences:\n" + pd.DataFrame(SQT).to_string(index=False))
COLS_S = {int(s_): np.flatnonzero(seqv == s_) for s_ in TOP}


def ukur(t):
    Wg, Wn, Wb = weights(t)
    out = {}
    for k, KK in KER.items():
        out[k] = np.asarray(KK @ Wg, float)
    for k in ("R300", "RT"):
        for i, W in enumerate(Wb):
            out[f"{k}_b{i}"] = np.asarray(KER[k] @ W, float)
        for s_, cs in COLS_S.items():
            out[f"{k}_s{s_}"] = out[k] - np.asarray(KER[k][:, cs] @ Wg[cs], float)
    return out


OBS = ukur(ME["tq"])
Q6P = pd.read_parquet(CLEAN / "q06_indeks_2011.parquet")
piv = lambda c: Q6P.pivot(index="unit11_id", columns="wave", values=c).reindex(index=POP.unit11_id, columns=B11).to_numpy()  # noqa: E731
e_ = max(float(np.abs(OBS["R300"] - piv("G_PGA_R")).max()), float(np.abs(OBS["RT"] - piv("G_PGA_RT")).max()))
cek("C2 R300 and RT here = index 3 and index 5 of q06 (observed G)", f"{e_:.1e}", e_ < 1e-6)
MU = {k: np.zeros_like(v) for k, v in OBS.items()}
rng = np.random.default_rng(SEED_MU)
for b in range(NMU):
    D = ukur(ME["draw"](rng))
    for k in MU:
        MU[k] += D[k]
    if (b + 1) % 250 == 0:
        log.info(f"  mu {b + 1}/{NMU}, {time.time() - T_START:.0f} s")
for k in MU:
    MU[k] /= NMU
if not SMOKE:
    e_ = max(float(np.abs(MU["R300"] - piv("mu_G_PGA_R")).max()), float(np.abs(MU["RT"] - piv("mu_G_PGA_RT")).max()))
    cek("C3 mu R300 and RT = q06 mu of index 3 and 5", f"{e_:.1e}", e_ < 1e-6)
SD = {k: OBS[k].std(ddof=1) for k in OBS}

# ── covariates and alternative outcome ───────────────────────────────────────────────────────────────────────
kab = POP.kab.astype(str).to_numpy()
GI_u = np.unique(kab, return_inverse=True)[1]
pidx = np.unique(POP.prov.astype(str).to_numpy(), return_inverse=True)[1]
kidx = GI_u
PD = pd.read_parquet(V2.parent / "4. cleandata/podes_desa_gelombang.parquet", columns=["code", "wave", "conf_any", "conf_n_stu", "conf_n_total", "pop_m", "pop_f"])
p11 = PD[PD.wave == 2011].assign(pop=lambda d: d.pop_m + d.pop_f)
mm = mem[mem.unit11_id.isin(POP.unit11_id)].merge(p11[["code", "pop"]], left_on="code2011", right_on="code", how="left").merge(AT[["code2011", "area_km2"]], on="code2011", how="left")
ag = mm.groupby("unit11_id").agg(pop=("pop", lambda s: s.sum(min_count=len(s))), area=("area_km2", lambda s: s.sum(min_count=len(s)))).reindex(POP.unit11_id)
dens = ag["pop"] / ag["area"]
qpop = pd.qcut(ag["pop"], 5, labels=False).to_numpy()
qden = pd.qcut(dens, 5, labels=False).to_numpy()
note("kovariat 2011", f"penduduk kosong {int(np.isnan(qpop).sum())}; kepadatan kosong {int(np.isnan(qden).sum())}", "kosong menjadi kelompok sendiri")
qpop = np.where(np.isnan(qpop), 5, qpop).astype(int)
qden = np.where(np.isnan(qden), 5, qden).astype(int)
y11 = (Y[:, 0] > 0).astype(int)
# outcome without student-only fights (strict unit rule)
XW = ns["XW"]
v = PD[PD.wave.isin(B11)].copy()
v["ns"] = np.where(v.conf_any.isna(), np.nan, np.where(v.conf_any == 1, np.where(v.conf_n_total.isna() | v.conf_n_stu.isna(), np.nan,
                   ((v.conf_n_total - v.conf_n_stu) > 0).astype(float)), 0.0))
xw = XW[XW.has_podes.astype(bool) & XW.unit11_id.isin(POP.unit11_id)][["wave", "code", "unit11_id"]]
vv = xw.merge(v[["code", "wave", "ns"]], on=["code", "wave"], how="left")
un_ = vv.groupby(["unit11_id", "wave"]).ns.agg(lambda s: np.nan if s.isna().any() else float(s.max())).unstack().reindex(index=POP.unit11_id, columns=B11)
YNS = 100 * un_.to_numpy()
okns = ~np.isnan(YNS).any(1)
note("luaran tanpa perkelahian antarpelajar saja", f"satuan lengkap {int(okns.sum()):,} dari {N:,}", f"rata-rata {np.nanmean(YNS[okns]):.3f} vs utama {Y[okns].mean():.3f}")


def fe(A, sets, rows=None):
    """Unit FE plus group x wave FE for every group array in sets (balanced; alternating projections)."""
    A = A.copy() if rows is None else A[rows].copy()
    gs = [s_ if rows is None else s_[rows] for s_ in sets]
    for _ in range(1000):
        d0 = A.mean(1, keepdims=True)
        A = A - d0
        mx = np.abs(d0).max()
        for gi in gs:
            cnt = np.bincount(gi)
            pm = np.vstack([np.bincount(gi, A[:, j], minlength=len(cnt)) / np.maximum(cnt, 1) for j in range(A.shape[1])]).T
            A = A - pm[gi]
            mx = max(mx, np.abs(pm).max())
        if mx < 1e-10:
            break
    return A


ONE = np.zeros(N, int)
SPEC = {1: [ONE], 2: [pidx]}
FES = {"d1 penduduk": [pidx, qpop], "d2 kepadatan": [pidx, qden], "d3 konflik 2011": [pidx, y11], "d4 kabupaten x gelombang": [kidx]}


def xr(D, k, form="recentered"):
    return (D[k] - (MU[k] if form == "recentered" else 0.0)) / SD[k]


MODELS = {}
for k in ("R100", "R200", "R300", "MMI_R5", "MMI_S4", "MMI_S6"):
    for sp in (1, 2):
        MODELS[f"{k}|spek{sp}"] = dict(reg=lambda D, f_, k=k: [xr(D, k, f_)], sets=SPEC[sp], y=Y, rows=None, biasa=True, labels=[k])
for k in ("R300", "RT"):
    for sp in (1, 2):
        MODELS[f"{k} umur|spek{sp}"] = dict(reg=lambda D, f_, k=k: [xr(D, f"{k}_b{i}", f_) for i in range(4)], sets=SPEC[sp], y=Y, rows=None, biasa=False,
                                           labels=[f"{k} umur {a}-{b}" for a, b in BINS])
    for nm, st in FES.items():
        MODELS[f"{k} {nm}|spek2"] = dict(reg=lambda D, f_, k=k: [xr(D, k, f_)], sets=st, y=Y, rows=None, biasa=False, labels=[k])
    I21 = np.zeros((N, 5))
    I21[:, 3] = 1.0
    MODELS[f"{k} d5 interaksi 2021|spek2"] = dict(reg=lambda D, f_, k=k: [xr(D, k, f_), xr(D, k, f_) * I21], sets=SPEC[2], y=Y, rows=None, biasa=False,
                                                labels=[k, f"{k} x 2021"])
    MODELS[f"{k} d6 tanpa antarpelajar|spek2"] = dict(reg=lambda D, f_, k=k: [xr(D, k, f_)], sets=SPEC[2], y=YNS, rows=okns, biasa=False, labels=[k])
    for s_ in COLS_S:
        MODELS[f"{k} tanpa rangkaian {s_}|spek2"] = dict(reg=lambda D, f_, k=k, s_=s_: [xr(D, f"{k}_s{s_}", f_)], sets=SPEC[2], y=Y, rows=None, biasa=False,
                                                     labels=[f"{k} tanpa {s_}"])


def build(m, D, form):
    rows = m["rows"]
    return np.column_stack([fe(x, m["sets"], rows).ravel() for x in m["reg"](D, form)])


RES, RI = [], {}
for name, m in MODELS.items():
    rows = m["rows"]
    yv = m["y"] if rows is None else m["y"][rows]
    yt = fe(m["y"], m["sets"], rows).ravel()
    GI = np.repeat(GI_u if rows is None else GI_u[rows], 5)
    NG = GI.max() + 1
    for form in (("biasa", "recentered") if m["biasa"] else ("recentered",)):
        X = build(m, OBS, form)
        XtXi = np.linalg.inv(X.T @ X)
        b = XtXi @ X.T @ yt
        e = yt - X @ b
        Sg = np.column_stack([np.bincount(GI, X[:, j] * e, minlength=NG) for j in range(X.shape[1])])
        se = np.sqrt(np.diag(XtXi @ (Sg.T @ Sg) @ XtXi * NG / (NG - 1)))
        p = 2 * stats.t.sf(np.abs(b / se), NG - 1)
        for j, lab in enumerate(m["labels"]):
            RES.append(dict(model=name.split("|")[0], spek=name.split("|")[1], koef=lab, bentuk=form, b=b[j], se_kab=se[j], p_t_kab=p[j],
                            rata_y=yv.mean(), n_satuan=len(yv), n_kab=NG))
        if form == "recentered":
            KK_ = X.shape[1]
            RI[name] = dict(b=b, yA=[yt - X[:, [i for i in range(KK_) if i != j]] @ b[[i for i in range(KK_) if i != j]] for j in range(KK_)], st=[])
log.info(f"{len(MODELS)} models fitted on the observed catalogue; RI follows")
rng = np.random.default_rng(SEED_RI)
for bb in range(NRI):
    D = ukur(ME["draw"](rng))
    for name, r in RI.items():
        Xb = build(MODELS[name], D, "recentered")
        Gb = Xb.T @ Xb
        r["st"].append([np.linalg.solve(Gb, Xb.T @ r["yA"][j])[j] for j in range(Xb.shape[1])])
    if (bb + 1) % 100 == 0:
        log.info(f"  RI {bb + 1}/{NRI}, {time.time() - T_START:.0f} s")
RD = pd.DataFrame(RES)
RD["p_ri"] = np.nan
for name, r in RI.items():
    st = np.array(r["st"])
    for j, lab in enumerate(MODELS[name]["labels"]):
        msk = (RD.model == name.split("|")[0]) & (RD.spek == name.split("|")[1]) & (RD.koef == lab) & (RD.bentuk == "recentered")
        RD.loc[msk, "p_ri"] = float((np.abs(st[:, j]) >= abs(r["b"][j]) - 1e-15).mean())
        RD.loc[msk, "ri_sd_nol"] = float(st[:, j].std(ddof=1))
RD["p_bintang"] = np.where(RD.bentuk == "biasa", RD.p_t_kab, RD.p_ri)
RD["bintang"] = RD.p_bintang.map(lambda p: "" if not np.isfinite(p) else "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else "")
RD.to_csv(OUT / "q09_1_hasil.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 500):
    log.info("q09_1_hasil:\n" + RD[["model", "spek", "koef", "bentuk", "b", "bintang", "p_t_kab", "p_ri"]].round(4).to_string(index=False))
ns["TD"].cleanup()
for f in ("1_hasil", "2_rangkaian", "cek"):
    log.info(f"output q09_{f}.csv sha256 {K.sha256(OUT / f'q09_{f}.csv')}")
log.info(f"# done (D123) in {time.time() - T_START:.0f} s")
