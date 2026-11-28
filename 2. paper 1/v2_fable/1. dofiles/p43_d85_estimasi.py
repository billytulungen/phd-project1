"""
p43_d85_estimasi.py  (v2_fable; deviation D85a, D85c, D85d, logged in log_deviasi_v3.md before this code; exploratory)
-------------------
Additional analyses for the v5 manuscript. The D83 specification, sample and controls are NOT changed.
Sample throughout: B11 panel (waves 2011-2024), 17,333 units with complete C; C = {k05, k08, log_pop, urban} x wave.
The data loading, kernel, weights(), expo(), draw(), demean(), cl_se(), ctrlQ(), part() and inv_ci() are those of the
frozen p41_kausal_bersyarat.py: its source is parsed and only its set-up statements and function definitions are
executed here (not its estimation block; p41 is not modified and its log is not touched).

  D85a  first-difference estimator of the D83 specification: Delta y on Delta z~ per SD, period effects,
        C x period, kabupaten clusters; (i) with C, (ii) without C, (iii) with C, waves 2011, 2014, 2018, 2024.
  D85c  the D83 static specifications and the distributed lag with the catalogue-only physical sibling index
        (Allen, Wald & Worden 2012 intensity from M and hypocentral distance: sum w max(I - 4, 0), epicentre <= 100 km).
  D85d  the D83 static specifications with half-life 3 years, 12 years, no decay (window 180 months) and with
        window 120 months (half-life 6 years).
Each index variant has its own expected exposure mu (2,000 counterfactual catalogues, seed 20261210) and its own SD.
Randomization inference: 5,000 counterfactual catalogues, seed 20261212 (the D83 draws: Gardner-Knopoff sequence
start dates permuted within Slab2 zone); two-sided p; 95% set by test inversion under a constant effect; conditional
p on the 10% of draws closest (Mahalanobis) to the observed imbalance vector of the baseline index (as in D83).
Identity check: the baseline variant must reproduce 5. output/tables/p41_estimasi.csv and p41_dl.csv; otherwise stop.
Everything is reported whatever the result.

Input : 1. dofiles/p41_kausal_bersyarat.py, p42_daya_validasi.py (source, read only);
        4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p04_ide3_krb_B{05,11}.dta, d24_kovariat2005_v3.dta}
Output: 5. output/tables/p43_{statis,dl,fd}.csv; 4. cleandata/p43_indeks_varian_B11.parquet (no outcome);
        4. cleandata/p43_d85b_B11.dta (input of p43_d85b_bobot.do); 2. log/p43_d85_estimasi.log
Seeds : 20261210 (mu), 20261212 (randomization inference). Run: /Users/billytulungen/gis-env/bin/python3 -I p43_d85_estimasi.py
"""
import ast
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p43_d85_estimasi")
NMU = int(os.environ.get("P43_NMU", "2000"))      # smoke test only; the full run uses 2000 and 5000
NRI = int(os.environ.get("P43_NRI", "5000"))
FULL = (NMU == 2000 and NRI == 5000)
SEED_MU, SEED_RI, KEEP = 20261210, 20261212, 0.10
log.info(f"seeds: mu {SEED_MU}, RI {SEED_RI}; draws mu {NMU}, RI {NRI}; full run {FULL}")


# ── reuse the frozen p41 set-up and functions (source executed up to, not including, its estimation block) ──────
def reuse(path: Path, stop_marker: str | None, extra_funcs: tuple, base: dict | None = None) -> dict:
    src = path.read_text()
    tree = ast.parse(src)
    body = []
    for node in tree.body:
        seg = ast.get_source_segment(src, node) or ""
        if stop_marker is not None and seg.startswith(stop_marker):
            break
        if isinstance(node, ast.Expr) and isinstance(getattr(node, "value", None), ast.Constant):
            continue                                              # module docstring
        if isinstance(node, ast.Assign) and seg.startswith("log = K.get_log"):
            continue                                              # keep the frozen script's log file untouched
        body.append(node)
    if stop_marker is None:
        body = []
    body += [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in extra_funcs
             and n not in body]
    ns = dict(base or {})
    ns.update({"__file__": str(path), "__name__": f"reused_{path.stem}", "log": log})
    exec(compile(ast.Module(body=body, type_ignores=[]), str(path), "exec"), ns)
    return ns


P41 = reuse(HERE / "p41_kausal_bersyarat.py", "G0, B0 = expo(tq)", ("part", "inv_ci"))
P42 = reuse(HERE / "p42_daya_validasi.py", None, ("ipe",), base={"np": np, "IPE": (2.085, 1.428, -1.402, 0.078, -0.209, 2.042)})
assert "IPE = (2.085, 1.428, -1.402, 0.078, -0.209, 2.042)" in (HERE / "p42_daya_validasi.py").read_text()
tq, seq, mag, depth, Z = P41["tq"], P41["seq"], P41["mag"], P41["depth"], P41["Z"]
EN, WAVES, NW = P41["EN"], P41["WAVES"], P41["NW"]
uid, Y, prov, kab, Xu = P41["uid"], P41["Y"], P41["prov"], P41["kab"], P41["Xu"]
years, cols, rows = P41["years"], P41["cols"], P41["rows"]
CVARS, IMB, GRID = P41["CVARS"], P41["IMB"], P41["GRID"]
draw, demean, cl_se, ctrlQ, part, inv_ci = (P41[k] for k in ("draw", "demean", "cl_se", "ctrlQ", "part", "inv_ci"))
N = len(uid)
assert N == 17333 and years == [2011, 2014, 2018, 2021, 2024], (N, years)
log.info(f"reused p41 set-up: units {N:,}; waves {years}; baseline mean y {Y.mean():.4f}")

# ── kernels: promotor (from p41, checked) and Allen sibling ───────────────────────────────────────────────────
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
ii_, jj_, dd_ = [], [], []
for i0 in range(0, N, 2000):
    sl = slice(i0, min(i0 + 2000, N))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    a, b = np.nonzero(d <= 100.0)
    ii_.append(a + i0), jj_.append(b), dd_.append(d[a, b])
ii, jj, dd = np.concatenate(ii_), np.concatenate(jj_), np.concatenate(dd_)
del h, d
rh = np.sqrt(dd ** 2 + depth[jj] ** 2)
KM = sparse.csr_matrix((mag[jj] / rh ** 2, (ii, jj)), shape=(N, len(tq)))
assert abs(KM - P41["KM"]).max() < 1e-15, "promotor kernel differs from p41"
KI = sparse.csr_matrix((np.maximum(P42["ipe"](mag[jj], rh) - 4, 0), (ii, jj)), shape=(N, len(tq)))
log.info(f"pairs within 100 km {len(dd):,}; Allen kernel positive pairs {(KI.data > 0).sum():,}")

LN2 = np.log(2)
VAR = {  # name: (kernel, theta per month, window in months, label)
    "dasar": (KM, LN2 / 72, 180, "promotor index, half-life 6 years, window 180 months (D83)"),
    "allen": (KI, LN2 / 72, 180, "Allen et al. (2012) sibling, half-life 6 years, window 180 months"),
    "hl3": (KM, LN2 / 36, 180, "promotor index, half-life 3 years, window 180 months"),
    "hl12": (KM, LN2 / 144, 180, "promotor index, half-life 12 years, window 180 months"),
    "tanpa_peluruhan": (KM, 0.0, 180, "promotor index, no decay, window 180 months"),
    "jendela120": (KM, LN2 / 72, 120, "promotor index, half-life 6 years, window 120 months"),
}
WKEY = sorted({(th, mb) for _, th, mb, _ in VAR.values()})


def expo_all(t: np.ndarray) -> dict:
    """Total and new-component exposure of every variant for catalogue dates t (p41 weights(), parameters set)."""
    Wd = {}
    for th, mb in WKEY:
        P41["THETA"], P41["MBLK"] = th, mb
        Wd[(th, mb)] = P41["weights"](t)
    P41["THETA"], P41["MBLK"] = LN2 / 72, 180
    out = {}
    for nm, (Km, th, mb, _) in VAR.items():
        A = np.asarray(Km @ Wd[(th, mb)])
        out[nm] = (A[:, :NW], A[:, NW:])
    return out


OBS = expo_all(tq)
G0p, B0p = P41["expo"](tq)
assert np.allclose(OBS["dasar"][0], G0p, atol=1e-15) and np.allclose(OBS["dasar"][1], B0p, atol=1e-15)

rng = np.random.default_rng(SEED_MU)
MU = {nm: [np.zeros((N, NW)), np.zeros((N, NW))] for nm in VAR}
for _ in range(NMU):
    E = expo_all(draw(rng))
    for nm in VAR:
        MU[nm][0] += E[nm][0]
        MU[nm][1] += E[nm][1]
for nm in VAR:
    MU[nm] = (MU[nm][0] / NMU, MU[nm][1] / NMU)
SD = {nm: (OBS[nm][0][:, cols].std(ddof=1), OBS[nm][1][:, cols].std(ddof=1)) for nm in VAR}
for nm in VAR:
    log.info(f"{nm:16s} SD index {SD[nm][0]:.5f}; SD new component {SD[nm][1]:.5f}; "
             f"share of unit-waves at zero {100 * (OBS[nm][0][:, cols] == 0).mean():.2f}%")

# ── static D83 specifications, every variant ──────────────────────────────────────────────────────────────────
no21 = [c for c in cols if WAVES[c] != 2021]
QN, QP, QN4 = ctrlQ(len(cols), "N"), ctrlQ(len(cols), "P"), ctrlQ(len(no21), "N")
SPECS = [dict(nama="B11_N", fe="N", cc=cols, Q=None), dict(nama="B11_N_C", fe="N", cc=cols, Q=QN),
         dict(nama="B11_P_C", fe="P", cc=cols, Q=QP), dict(nama="B11_N_C_tanpa2021", fe="N", cc=no21, Q=QN4)]
for S_ in SPECS:
    yy = Y[:, [cols.index(c) for c in S_["cc"]]]
    S_["ybar"] = yy.mean()
    S_["yt"] = part(demean(yy, S_["fe"]).ravel(), S_["Q"])
ST = {}
for nm in VAR:
    for S_ in SPECS:
        ST[(nm, S_["nama"])] = dict(
            mo=part(demean(MU[nm][0][:, S_["cc"]] / SD[nm][0], S_["fe"]).ravel(), S_["Q"]),
            zo=part(demean(OBS[nm][0][:, S_["cc"]] / SD[nm][0], S_["fe"]).ravel(), S_["Q"]))


def stat(nm: str, S_: dict, Gb: np.ndarray) -> tuple:
    T = ST[(nm, S_["nama"])]
    x = part(demean(Gb[:, S_["cc"]] / SD[nm][0], S_["fe"]).ravel(), S_["Q"]) - T["mo"]
    dd_ = x @ x
    return (x @ S_["yt"]) / dd_, (x @ T["zo"]) / dd_


# ── distributed lag with C (baseline as check, Allen for D85c) ────────────────────────────────────────────────
WV = list(range(2, NW - 1))
DLV = ("dasar", "allen")
DL = {}
for fe in ("N", "P"):
    Q = ctrlQ(len(WV), fe)
    yc = part(demean(Y[:, [cols.index(c) for c in WV]], fe).ravel(), Q)
    for nm in DLV:
        mreg = [part(demean((MU[nm][1] / SD[nm][1])[:, [c + k for c in WV]], fe).ravel(), Q) for k in (1, 0, -1, -2)]
        DL[(nm, fe)] = dict(Q=Q, yc=yc, mreg=mreg)


def dl(nm: str, fe: str, Bb: np.ndarray) -> tuple:
    D = DL[(nm, fe)]
    A = np.column_stack([part(demean((Bb / SD[nm][1])[:, [c + k for c in WV]], fe).ravel(), D["Q"]) - m
                         for k, m in zip((1, 0, -1, -2), D["mreg"])])
    return np.linalg.lstsq(A, D["yc"], rcond=None)[0], A


# ── D85a: first differences of the D83 specification (baseline index) ─────────────────────────────────────────
def fd_setup(cc: list, with_c: bool) -> dict:
    T = len(cc) - 1
    cm = lambda A: A - A.mean(0, keepdims=True)                   # period effects  # noqa: E731
    Q = None
    if with_c:
        ctrl = []
        for c_ in CVARS:
            xv = Xu[c_].to_numpy(float)
            for p in range(T):
                mm = np.zeros((N, T))
                mm[:, p] = xv
                ctrl.append(cm(mm).ravel())
        Q = np.linalg.qr(np.column_stack(ctrl))[0]
    pr = lambda A: part(cm(np.diff(A, axis=1)).ravel(), Q)        # noqa: E731
    yy = Y[:, [cols.index(c) for c in cc]]
    return dict(cc=cc, pr=pr, yt=pr(yy), mo=pr(MU["dasar"][0][:, cc] / SD["dasar"][0]),
                zo=pr(OBS["dasar"][0][:, cc] / SD["dasar"][0]), ybar=yy.mean(), T=T)


FD = {"FD_C": fd_setup(cols, True), "FD_tanpaC": fd_setup(cols, False), "FD_C_tanpa2021": fd_setup(no21, True)}


def fd_stat(F: dict, Gb: np.ndarray) -> tuple:
    x = F["pr"](Gb[:, F["cc"]] / SD["dasar"][0]) - F["mo"]
    dd_ = x @ x
    return (x @ F["yt"]) / dd_, (x @ F["zo"]) / dd_


# ── imbalance vector of the baseline index (for the conditional p; D83 definition) ────────────────────────────
yr = np.array(years, float)
ycoef = (yr - yr.mean()) / ((yr - yr.mean()) ** 2).sum()
Im = Xu[IMB].to_numpy(float)
Im = (Im - Im.mean(0)) / Im.std(0)
mu_slope = MU["dasar"][0][:, cols] @ ycoef


def imbalance(Gb: np.ndarray) -> np.ndarray:
    s = Gb[:, cols] @ ycoef - mu_slope
    s = (s - s.mean()) / s.std()
    return Im.T @ s / len(s)


IMB0 = imbalance(OBS["dasar"][0])
log.info("observed imbalance (k05, k08, log_pop): " + ", ".join(f"{v:.4f}" for v in IMB0) + "  [p41 log: 0.0415, 0.0680, 0.2548]")

# ── observed statistics and randomization draws ───────────────────────────────────────────────────────────────
OS = {(nm, S_["nama"]): stat(nm, S_, OBS[nm][0]) for nm in VAR for S_ in SPECS}
ODL = {(nm, fe): dl(nm, fe, OBS[nm][1]) for nm in DLV for fe in ("N", "P")}
OFD = {k: fd_stat(F, OBS["dasar"][0]) for k, F in FD.items()}
rng = np.random.default_rng(SEED_RI)
RS = {k: np.empty((NRI, 2)) for k in OS}
RDL = {k: np.empty((NRI, 4)) for k in ODL}
RFD = {k: np.empty((NRI, 2)) for k in OFD}
RIMB = np.empty((NRI, len(IMB)))
for bb in range(NRI):
    E = expo_all(draw(rng))
    for nm in VAR:
        for S_ in SPECS:
            RS[(nm, S_["nama"])][bb] = stat(nm, S_, E[nm][0])
    for nm in DLV:
        for fe in ("N", "P"):
            RDL[(nm, fe)][bb] = dl(nm, fe, E[nm][1])[0]
    for k, F in FD.items():
        RFD[k][bb] = fd_stat(F, E["dasar"][0])
    RIMB[bb] = imbalance(E["dasar"][0])
    if (bb + 1) % 500 == 0:
        log.info(f"  RI: {bb + 1}/{NRI} draws")
Vi = np.linalg.inv(np.cov(RIMB.T))
dist = np.einsum("ij,jk,ik->i", RIMB - IMB0, Vi, RIMB - IMB0)
keep = dist <= np.quantile(dist, KEEP)
log.info(f"conditional RI: kept {keep.sum()} of {NRI} draws")


def row(a: float, c: float, R: np.ndarray, x: np.ndarray, yt: np.ndarray, g: np.ndarray, ybar: float) -> dict:
    se, G_ = cl_se(x[:, None], yt - a * x, g, 1)
    t_ = stats.t.ppf(0.975, G_ - 1)
    lo, hi = inv_ci(a, c, R[:, 0], R[:, 1])
    loc, hic = inv_ci(a, c, R[keep, 0], R[keep, 1])
    return dict(b=a, pct_dasar=100 * a / ybar, se_kab=se[0], lo_kab=a - t_ * se[0], hi_kab=a + t_ * se[0],
                p_ri=float((np.abs(R[:, 0]) >= abs(a) - 1e-15).mean()), lo_ri=lo, hi_ri=hi,
                p_ri_bersyarat=float((np.abs(R[keep, 0]) >= abs(a) - 1e-15).mean()), lo_ri_bersyarat=loc,
                hi_ri_bersyarat=hic, rata_tarikan=R[:, 0].mean(), sd_tarikan=R[:, 0].std(ddof=1), rerata_y=ybar, n_kab=G_)


OUT = []
for nm in VAR:
    for S_ in SPECS:
        a, c = OS[(nm, S_["nama"])]
        T = ST[(nm, S_["nama"])]
        x = T["zo"] - T["mo"]
        r = row(a, c, RS[(nm, S_["nama"])], x, S_["yt"], np.repeat(kab, len(S_["cc"])), S_["ybar"])
        OUT.append(dict(varian=nm, keterangan=VAR[nm][3], spek=S_["nama"], **r, sd_indeks=SD[nm][0], n_satuan=N,
                        n_gelombang=len(S_["cc"])))
OUTdf = pd.DataFrame(OUT)
FDout = []
for k, F in FD.items():
    a, c = OFD[k]
    r = row(a, c, RFD[k], F["zo"] - F["mo"], F["yt"], np.repeat(kab, F["T"]), F["ybar"])
    FDout.append(dict(spek=k, **r, n_satuan=N, n_selisih=F["T"]))
FDdf = pd.DataFrame(FDout)
DLout = []
for nm in DLV:
    for fe in ("N", "P"):
        b, A = ODL[(nm, fe)]
        se, G_ = cl_se(A, DL[(nm, fe)]["yc"] - A @ b, np.repeat(kab, len(WV)), 4)
        R = RDL[(nm, fe)]
        for k, kn in enumerate(("F1", "L0", "L1", "L2")):
            d_ = R[:, k]
            DLout.append(dict(varian=nm, spek=f"{fe}_C", koef=kn, b=b[k], se_kab=se[k],
                              p_ri=float((np.abs(d_ - d_.mean()) >= abs(b[k] - d_.mean()) - 1e-15).mean()),
                              p_ri_bersyarat=float((np.abs(d_[keep] - d_[keep].mean())
                                                    >= abs(b[k] - d_[keep].mean()) - 1e-15).mean()),
                              sd_baru=SD[nm][1], n_kab=G_))
DLdf = pd.DataFrame(DLout)

# ── identity check against the frozen D83 outputs ─────────────────────────────────────────────────────────────
E41 = pd.read_csv(K.TAB / "p41_estimasi.csv").set_index("spek")
D41 = pd.read_csv(K.TAB / "p41_dl.csv").set_index(["spek", "koef"])
B = OUTdf[OUTdf.varian == "dasar"].set_index("spek")
chk = ["b", "se_kab"] + (["p_ri", "lo_ri", "hi_ri", "p_ri_bersyarat"] if FULL else [])
dev = max(float(np.abs(B.loc[E41.index, c] - E41[c]).max()) for c in chk)
Dd = DLdf[DLdf.varian == "dasar"].set_index(["spek", "koef"])
dchk = ["b", "se_kab"] + (["p_ri", "p_ri_bersyarat"] if FULL else [])
dev_dl = max(float(np.abs(Dd.loc[D41.index, c] - D41[c]).max()) for c in dchk)
log.info(f"IDENTITY CHECK vs p41 ({'full run, binding' if FULL else 'smoke test, not binding'}): "
         f"max abs deviation static {dev:.2e}, distributed lag {dev_dl:.2e}")
assert (not FULL) or (dev < 1e-9 and dev_dl < 1e-9), "baseline does not reproduce p41"

with pd.option_context("display.width", 280, "display.max_columns", 40):
    log.info("D85c and D85d, static specifications (per SD of each index, recentred):\n"
             + OUTdf.drop(columns="keterangan").round(4).to_string(index=False))
    log.info("D85a first differences (baseline index, per SD):\n" + FDdf.round(4).to_string(index=False))
    log.info("distributed lag with C (dasar = check, allen = D85c):\n" + DLdf.round(4).to_string(index=False))
if FULL:
    OUTdf.to_csv(K.TAB / "p43_statis.csv", index=False)
    FDdf.to_csv(K.TAB / "p43_fd.csv", index=False)
    DLdf.to_csv(K.TAB / "p43_dl.csv", index=False)
    # exposures of every variant (no outcome) for p44; input of the weights do-file (D85b)
    recs = []
    for nm in VAR:
        for c, w in zip(cols, years):
            recs.append(pd.DataFrame({"uid": uid, "wave": w, "varian": nm, "indeks": OBS[nm][0][:, c],
                                      "baru": OBS[nm][1][:, c], "mu": MU[nm][0][:, c]}))
    pd.concat(recs).to_parquet(K.CLEAN / "p43_indeks_varian_B11.parquet", index=False)
    St = pd.DataFrame({"uid": np.repeat(uid, len(cols)), "t": np.tile(years, N), "y": Y.ravel(),
                       "kabn": np.repeat(kab, len(cols)), "g_sd": (OBS["dasar"][0][:, cols] / SD["dasar"][0]).ravel()})
    for c_ in CVARS:
        for w in years[1:]:
            St[f"c_{c_}_{w}"] = np.repeat(Xu[c_].to_numpy(float), len(cols)) * (St.t == w)
    St.to_stata(K.CLEAN / "p43_d85b_B11.dta", write_index=False, version=118)
    log.info("written: p43_statis.csv, p43_fd.csv, p43_dl.csv, p43_indeks_varian_B11.parquet, p43_d85b_B11.dta")
log.info("# done")
