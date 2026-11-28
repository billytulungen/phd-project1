"""
p42_daya_validasi.py  (v2_fable; deviation D84, logged in log_deviasi_v3.md before this code)
--------------------
(a) Power of the D83 design (B11, unit + wave + C x wave, recentred report index; C = conflict 2005, conflict 2008,
    log population 2005, urban 2005): null distribution of the coefficient over 2,000 counterfactual catalogues
    (Gardner-Knopoff sequence start dates permuted within Slab2 zone, seed 20261213); MDE (80%, alpha 0.05) and power
    against -0.58 and -0.71. No new outcome is used.
(b) V1 ShakeMap validation (ShakeMap is NOT an input of the index): accumulations with the index's age weights
    (monthly, theta = ln2/72, 180 months, quakes since 2000): A1 = sum w max(MMI - 4, 0); A2 = sum w 1{MMI >= 5};
    compared with the promotor index (M / r_hypo^2, epicentre <= 100 km) and a catalogue-only physical sibling
    (Allen, Wald & Worden 2012 intensity from M and hypocentral distance: sum w max(I - 4, 0), epicentre <= 100 km).
    Correlations in levels and within unit (after unit + wave effects), B11 units, waves 2011-2024.
(c) V2 village reports: eq_rep_any (share of villages in the unit reporting an earthquake disaster, PODES) on the new
    component of each index per SD; unit + wave effects; kabupaten clusters; B11 and B05.
(d) Exogeneity of ShakeMap: unit-quake pairs (B11 units, epicentre <= 200 km): MMI_ShakeMap - I_Allen on log
    population 2005 and urban 2005, quake fixed effects, quake clusters.
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p04_ide3_krb_B{05,11}.dta,
        d24_kovariat2005_v3.dta, d10_panel_paparan_v3_vi.dta, d01_panel_satuan_v3.parquet,
        c11_mmi_satuan_gempa_CAS26.parquet}
Output: 5. output/tables/p42_{daya,v1_shakemap,v2_laporan,eksogenitas}.csv; 2. log/p42_daya_validasi.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p42_daya_validasi")
NMU, NRI, SEED_MU, SEED_RI = 2000, 2000, 20261210, 20261213
BLEN, MBLK, THETA = 30.4375, 180, np.log(2) / 72
T_MULAI = float((pd.Timestamp("2000-01-01") - pd.Timestamp("1990-01-01")).days)
IPE = (2.085, 1.428, -1.402, 0.078, -0.209, 2.042)      # AllenEtAl2012Rhypo
CVARS = ["k05", "k08", "log_pop", "urban"]

Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
Cq = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
assert len(Cq) == len(tq) and (Cq.seq.to_numpy() == seq).all()
depth = Cq.depth.to_numpy(float)


def ipe(m, rh):
    c0, c1, c2, c4, m1, m2 = IPE
    rm = m1 + m2 * np.exp(m - 5.0)
    return c0 + c1 * m + c2 * np.log(np.sqrt(rh ** 2 + rm ** 2)) + np.where(rh > 50, c4 * np.log(np.maximum(rh, 50.0) / 50.0), 0.0)


def load_set(s: str) -> dict:
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{s}.dta", columns=["uid", "wave", "prov", "kabn", "y"])
    Yw = S.pivot(index="uid", columns="wave", values="y")
    Yw = Yw[Yw.notna().all(axis=1)]
    U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
    return dict(uid=Yw.index.to_numpy(), Y=Yw.to_numpy(float), kab=U1.kabn.to_numpy(), years=list(Yw.columns),
                cols=[WAVES.index(w) for w in Yw.columns])


SETS = {s: load_set(s) for s in ("B11", "B05")}
units = np.union1d(SETS["B11"]["uid"], SETS["B05"]["uid"])
upos = pd.Index(units)
rows = pd.Index(UID).get_indexer(units)
assert (rows >= 0).all()
for P in SETS.values():
    P["r"] = upos.get_indexer(P["uid"])

# ── kernels (catalogue only): promotor and Allen sibling, epicentre <= 100 km; pairs <= 200 km for (d) ─────────
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
ii_, jj_, dd_ = [], [], []
for i0 in range(0, len(units), 2000):
    sl = slice(i0, min(i0 + 2000, len(units)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    a, b = np.nonzero(d <= 200.0)
    ii_.append(a + i0), jj_.append(b), dd_.append(d[a, b])
ii, jj, dd = np.concatenate(ii_), np.concatenate(jj_), np.concatenate(dd_)
del h, d
rh = np.sqrt(dd ** 2 + depth[jj] ** 2)
Ipred = ipe(mag[jj], rh)
in100 = dd <= 100.0
shape = (len(units), len(tq))
KM = sparse.csr_matrix(((mag[jj] / rh ** 2)[in100], (ii[in100], jj[in100])), shape=shape)
KI = sparse.csr_matrix((np.maximum(Ipred - 4, 0)[in100], (ii[in100], jj[in100])), shape=shape)
log.info(f"pairs <= 200 km {len(dd):,}; <= 100 km {in100.sum():,}")

# ShakeMap pairs (validation only)
D10 = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates()
u2uid = dict(zip(D10.unit_id.astype(str), D10.uid))
M = pd.read_parquet(K.CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
M["uid"] = M.unit_id.map(u2uid)
M["i"] = upos.get_indexer(M.uid)
M["j"] = pd.Index(Cq.id).get_indexer(M.event_id)
n0 = len(M)
M = M[(M.i >= 0) & (M.j >= 0) & M.mmi_mean.notna()]
log.info(f"ShakeMap pairs {n0:,}; on panel units and in the M >= 5 catalogue {len(M):,}; quakes {M.j.nunique():,}")
KS1 = sparse.csr_matrix((np.maximum(M.mmi_mean.to_numpy() - 4, 0), (M.i, M.j)), shape=shape)
KS2 = sparse.csr_matrix(((M.mmi_mean.to_numpy() >= 5).astype(float), (M.i, M.j)), shape=shape)
has_sm = np.zeros(len(tq), bool)
has_sm[M.j.unique()] = True
KMs = KM @ sparse.diags(has_sm.astype(float))


def weights(t: np.ndarray) -> np.ndarray:
    W = np.zeros((len(t), 2 * NW))
    for c in range(NW):
        days = EN[c] - t
        a = np.floor(days / BLEN)
        ok = (days > 0) & (a <= MBLK) & (t >= T_MULAI)
        g = np.where(ok, np.exp(-THETA * np.where(ok, a, 0.0)), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        W[:, c] = g
        W[:, NW + c] = np.where(t > prev, g, 0.0)
    return W


W0 = weights(tq)
IDX = {nm: np.asarray(Km @ W0) for nm, Km in
       [("promotor", KM), ("allen", KI), ("promotor_gempa_shakemap", KMs), ("shakemap_A1", KS1), ("shakemap_A2", KS2)]}


def dm(A: np.ndarray) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    return Ai - Ai.mean(0, keepdims=True)


# ── (b) V1 ────────────────────────────────────────────────────────────────────────────────────────────────────
P = SETS["B11"]
V1 = []
for ref in ("shakemap_A1", "shakemap_A2"):
    R = IDX[ref][P["r"]][:, P["cols"]]
    for nm in ("promotor", "promotor_gempa_shakemap", "allen"):
        A = IDX[nm][P["r"]][:, P["cols"]]
        V1.append(dict(pembanding=ref, indeks=nm, r_tingkat=np.corrcoef(A.ravel(), R.ravel())[0, 1],
                       rho_spearman=stats.spearmanr(A.ravel(), R.ravel())[0],
                       r_dalam_desa=np.corrcoef(dm(A).ravel(), dm(R).ravel())[0, 1],
                       r_baru_dalam=np.corrcoef(dm(IDX[nm][P["r"]][:, [NW + c for c in P["cols"]]]).ravel(),
                                                dm(IDX[ref][P["r"]][:, [NW + c for c in P["cols"]]]).ravel())[0, 1]))
V1df = pd.DataFrame(V1)

# ── (c) V2 ────────────────────────────────────────────────────────────────────────────────────────────────────
E = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet", columns=["wave", "unit_id", "eq_rep_any"])
E["uid"] = E.unit_id.astype(str).map(u2uid)
Ew = E.dropna(subset=["uid"]).pivot_table(index="uid", columns="wave", values="eq_rep_any", aggfunc="first")


def cl_se(x: np.ndarray, e: np.ndarray, g: np.ndarray) -> tuple:
    order = np.argsort(g, kind="stable")
    s_ = sum((x[b] @ e[b]) ** 2 for b in np.split(order, np.flatnonzero(np.diff(g[order])) + 1))
    G = len(np.unique(g))
    return np.sqrt(s_ * G / (G - 1)) / (x @ x), G


V2 = []
for s, P in SETS.items():
    Er = Ew.reindex(P["uid"])[P["years"]].to_numpy(float)
    okr = ~np.isnan(Er).any(axis=1)
    yt = dm(Er[okr]).ravel()
    g = np.repeat(P["kab"][okr], len(P["years"]))
    for nm in ("promotor", "allen", "shakemap_A1", "shakemap_A2"):
        Bn = IDX[nm][P["r"]][:, [NW + c for c in P["cols"]]][okr]
        x = dm(Bn / Bn.std(ddof=1)).ravel()
        b = (x @ yt) / (x @ x)
        se, G = cl_se(x, yt - b * x, g)
        V2.append(dict(set=s, indeks=nm, b_per_sd=b, se_kab=se, t=b / se, rerata_eq_rep=Er[okr].mean(),
                       r2_dalam=np.corrcoef(x, yt)[0, 1] ** 2, n_satuan=int(okr.sum()), n_kab=G))
V2df = pd.DataFrame(V2)

# ── (d) exogeneity of ShakeMap ────────────────────────────────────────────────────────────────────────────────
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")
pr = pd.DataFrame({"i": ii, "j": jj, "Ipred": Ipred, "d": dd})
pr = pr.merge(M[["i", "j", "mmi_mean"]], on=["i", "j"], how="inner")
pr["uid"] = units[pr.i]
pr = pr[pr.uid.isin(SETS["B11"]["uid"])]
pr["log_pop"] = pr.uid.map(X.log_pop)
pr["urban"] = pr.uid.map(X.urban)
pr = pr.dropna(subset=["log_pop", "urban"])
pr["res"] = pr.mmi_mean - pr.Ipred
EX = []
for lab, sub in (("semua <= 200 km", pr), ("<= 100 km", pr[pr.d <= 100])):
    Dd = sub[["res", "log_pop", "urban", "d"]].copy()
    Dd["logd"] = np.log(Dd.d)
    for c in ("res", "log_pop", "urban", "logd"):
        Dd[c] = Dd[c] - Dd.groupby(sub.j.to_numpy())[c].transform("mean")
    A = Dd[["log_pop", "urban", "logd"]].to_numpy()
    yv = Dd.res.to_numpy()
    b = np.linalg.lstsq(A, yv, rcond=None)[0]
    e = yv - A @ b
    gj = sub.j.to_numpy()
    XtXi = np.linalg.inv(A.T @ A)
    order = np.argsort(gj, kind="stable")
    Sm = np.zeros((3, 3))
    for blk in np.split(order, np.flatnonzero(np.diff(gj[order])) + 1):
        v = A[blk].T @ e[blk]
        Sm += np.outer(v, v)
    G = len(np.unique(gj))
    se = np.sqrt(np.diag(XtXi @ Sm @ XtXi) * G / (G - 1))
    for k, nm in enumerate(("log_pop", "urban", "log_jarak")):
        EX.append(dict(sampel=lab, variabel=nm, b=b[k], se_gempa=se[k], t=b[k] / se[k], n_pasangan=len(sub), n_gempa=G,
                       rerata_selisih=sub.res.mean(), sd_selisih=sub.res.std()))
EXdf = pd.DataFrame(EX)

# ── (a) power of the D83 design ───────────────────────────────────────────────────────────────────────────────
P = SETS["B11"]
X["k05"] = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"]).query("wave == 2005").set_index("uid").y
X["k08"] = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"]).query("wave == 2008").set_index("uid").y
Xu = X.reindex(P["uid"])[CVARS]
okc = Xu.notna().all(axis=1).to_numpy()
r11 = P["r"][okc]
Y11 = P["Y"][okc]
heads = np.unique(seq)
offset = tq - tq[seq]
pos = {hh: n for n, hh in enumerate(heads)}
member = np.array([pos[hh] for hh in seq])
byzone = [np.flatnonzero(zones[heads] == z) for z in np.unique(zones[heads])]


def draw(rng) -> np.ndarray:
    hs = tq[heads].copy()
    for idx in byzone:
        hs[idx] = tq[heads][rng.permutation(idx)]
    return hs[member] + offset


KM11 = KM[r11]
rng = np.random.default_rng(SEED_MU)
mu = np.zeros((len(r11), NW))
for _ in range(NMU):
    mu += np.asarray(KM11 @ weights(draw(rng))[:, :NW])
mu /= NMU
G0 = np.asarray(KM11 @ W0[:, :NW])
sdz = G0[:, P["cols"]].std(ddof=1)
SP = {}
for nm, cc in (("D83", P["cols"]), ("D83_tanpa2021", [c for c in P["cols"] if WAVES[c] != 2021])):
    ctrl = []
    for c_ in CVARS:
        xv = Xu.loc[okc, c_].to_numpy(float)
        for w in range(1, len(cc)):
            mm = np.zeros((len(r11), len(cc)))
            mm[:, w] = xv
            ctrl.append(dm(mm).ravel())
    Q = np.linalg.qr(np.column_stack(ctrl))[0]
    yy = Y11[:, [P["cols"].index(c) for c in cc]]
    pt = lambda v, Q=Q: v - Q @ (Q.T @ v)  # noqa: E731
    yt = pt(dm(yy).ravel())
    mo = pt(dm(mu[:, cc] / sdz).ravel())
    xo = pt(dm(G0[:, cc] / sdz).ravel()) - mo
    SP[nm] = dict(cc=cc, pt=pt, yt=yt, mo=mo, b=(xo @ yt) / (xo @ xo), ybar=yy.mean(), null=[])
rng = np.random.default_rng(SEED_RI)
for bb in range(NRI):
    Gb = np.asarray(KM11 @ weights(draw(rng))[:, :NW])
    for S_ in SP.values():
        x = S_["pt"](dm(Gb[:, S_["cc"]] / sdz).ravel()) - S_["mo"]
        S_["null"].append((x @ S_["yt"]) / (x @ x))
    if (bb + 1) % 500 == 0:
        log.info(f"  power draws {bb + 1}/{NRI}")
DY = []
for nm, S_ in SP.items():
    a = np.array(S_["null"])
    sd = a.std(ddof=1)
    q = np.quantile(np.abs(a - a.mean()), 0.95)
    rec = dict(spek=nm, b_teramati=S_["b"], rerata_y=S_["ybar"], sd_nol=sd, batas_kritis_ri=q,
               mde_80=(1.96 + 0.84) * sd, mde_80_pct=100 * (1.96 + 0.84) * sd / S_["ybar"])
    for beta in (-0.58, -0.71, -1.0):
        rec[f"daya_{beta}"] = float((np.abs(a - a.mean() + beta) > q).mean())
    # smallest |beta| with 80% power (empirical)
    grid = np.arange(0.0, 3.0, 0.01)
    pw = np.array([(np.abs(a - a.mean() - g_) > q).mean() for g_ in grid])
    rec["mde_80_empiris"] = float(grid[np.argmax(pw >= 0.8)]) if (pw >= 0.8).any() else np.nan
    DY.append(rec)
DYdf = pd.DataFrame(DY)

with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("(a) power:\n" + DYdf.round(4).to_string(index=False))
    log.info("(b) V1 ShakeMap:\n" + V1df.round(4).to_string(index=False))
    log.info("(c) V2 village earthquake reports:\n" + V2df.round(4).to_string(index=False))
    log.info("(d) ShakeMap minus catalogue prediction:\n" + EXdf.round(4).to_string(index=False))
DYdf.to_csv(K.TAB / "p42_daya.csv", index=False)
V1df.to_csv(K.TAB / "p42_v1_shakemap.csv", index=False)
V2df.to_csv(K.TAB / "p42_v2_laporan.csv", index=False)
EXdf.to_csv(K.TAB / "p42_eksogenitas.csv", index=False)
log.info("# done")
