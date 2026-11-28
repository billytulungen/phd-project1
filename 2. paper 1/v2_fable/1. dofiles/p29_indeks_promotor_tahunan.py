"""
p29_indeks_promotor_tahunan.py  (D72: env P29_BLOK=bulan gives monthly blocks, theta = ln2/72, m = 180, outputs *_bulan)
  (v2_fable; deviation D67, logged in log_deviasi_v3.md before this code)
------------------------------
Main index of the promotor report, in the promotor's notation with the time index read as the slide text says
("since m years before year t"):
  Gempa_it = sum_{t'=t-m}^{t} exp(-theta (t - t')) sum_{k in K_t'} Richter_k / d_ik^2
- year t' = 12-month block counted back from the start of the wave-t enumeration (t' = t: 0-12 months before the
  enumeration); age a = t - t' = floor(days / 365.25); m = 15 (16 yearly blocks); theta = ln 2 / 6 (half-life 6 years);
- Richter_k = ComCat magnitude (M >= 5, catalogue since 1990);
- d_ik = epicentral great-circle distance (haversine, R = 6371.0088 km) from the ComCat epicentre to the
  representative point of the unit polygon; no floor; all quakes, no radius.
Analyses (as in the report): static TWFE per SD (B11, B08, B05; unit + wave = N, unit + province x wave = P);
distributed lag on the new component (quakes since the previous enumeration; F1 = next wave's new component,
placebo; L0; L1; L2); 2005 characteristics x wave controls; randomization inference over 2,000 S3 histories (sequence
start dates permuted within Slab2 zone; seed 20261210); radius 25-200 km with frequency (number of quakes, same
discount); distance variants (floor 10 km; hypocentral sqrt(d^2 + depth^2)); descriptives; B11 file for
twowayfeweights (p29_bobot.do).
Check: the continuous-age index with a 10 km floor (p17 `prom`) reproduces p18 version 1990 (b and se, B11 N).
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p04_ide3_krb_B{05,08,11}.dta,
        d24_kovariat2005_v3.dta}, 5. output/tables/p18_twfe_promotor.csv
Output: 5. output/tables/{p29_twfe.csv, p29_ri.csv, p29_radius.csv, p29_deskripsi.csv};
        4. cleandata/p29_promotor_tahunan_B11.dta; 2. log/p29_indeks_promotor_tahunan.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

import os  # noqa: E402
BLOK = os.environ.get("P29_BLOK", "tahun")          # D72: "bulan" = monthly blocks
assert BLOK in ("tahun", "bulan")
SFX = "" if BLOK == "tahun" else "_bulan"
JARAK = os.environ.get("P29_JARAK", "epi")         # D73: "hipo" = hypocentral main kernel
assert JARAK in ("epi", "hipo")
SFX += "" if JARAK == "epi" else "_hipo"
RAD = os.environ.get("P29_RAD", "none")            # D76: "ipeV" = felt radius (Allen et al. 2012, MMI >= V)
assert RAD in ("none", "ipeV", "r100") and (RAD in ("none", "r100") or JARAK == "hipo")   # D81: epi + r100 allowed
SFX += {"none": "", "ipeV": "_ipeV", "r100": "_r100"}[RAD]   # D77: r100 = fixed 100 km radius, no MMI
MULAI = int(os.environ.get("P29_MULAI", "1990"))   # D80: first year of quakes counted (catalogue starts 1990)
assert MULAI in (1990, 2000)
SFX += "" if MULAI == 1990 else f"_{MULAI}"
T_MULAI = float((pd.Timestamp(f"{MULAI}-01-01") - pd.Timestamp("1990-01-01")).days)   # tq is days since 1990-01-01 (p17)
log = K.get_log(f"p29_indeks_promotor_tahunan{SFX}")
NDRAW, SEED = 2000, 20261210
# block length (days), window m (blocks) and decay per block; half-life 6 years in both versions
BLEN, M_YEARS, THETA = (365.25, 15, np.log(2) / 6) if BLOK == "tahun" else (30.4375, 180, np.log(2) / 72)
log.info(f"time blocks: {BLOK} ({BLEN} days), m = {M_YEARS} blocks, theta = {THETA:.6f} per block; main distance {JARAK}")
RADII = [25, 50, 75, 100, 150, 200]
if RAD == "ipeV":
    RADII = RADII + ["V"]                            # D76: felt radius as an extra entry
IPE = (2.085, 1.428, -1.402, 0.078, -0.209, 2.042)   # AllenEtAl2012Rhypo: c0 c1 c2 c4 m1 m2 (00. input/ipe_allen2012)


def ipe_mmi(m, rh):
    """Allen, Wald & Worden (2012) median intensity at hypocentral distance rh (km)."""
    c0, c1, c2, c4, m1, m2 = IPE
    rm = m1 + m2 * np.exp(m - 5.0)
    f = c2 * np.log(np.sqrt(rh ** 2 + rm ** 2)) + np.where(rh > 50, c4 * np.log(np.maximum(rh, 50.0) / 50.0), 0.0)
    return c0 + c1 * m + f
TQ16 = stats.t.ppf(0.975, 16)
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
C = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
assert len(C) == len(tq) and np.allclose(C.mag.to_numpy(), mag) and (C.seq.to_numpy() == seq).all()
depth = C.depth.to_numpy(float)

SETS = {}
for s in ("B11", "B08", "B05"):
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{s}.dta", columns=["uid", "wave", "prov", "kabn", "y"])
    Yw = S.pivot(index="uid", columns="wave", values="y")
    Yw = Yw[Yw.notna().all(axis=1)]
    U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
    SETS[s] = dict(uid=Yw.index.to_numpy(), Y=Yw.to_numpy(float), prov=U1.prov.to_numpy(), kab=U1.kabn.to_numpy(),
                   cols=[WAVES.index(w) for w in Yw.columns])
    log.info(f"{s}: units {len(Yw):,}, waves {list(Yw.columns)}")
units = np.union1d(SETS["B05"]["uid"], SETS["B11"]["uid"])
rows = pd.Index(UID).get_indexer(units)
assert (rows >= 0).all()
upos = pd.Index(units)

X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV]
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05[B05.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y")
X["k05"], X["k08"] = pre[2005], pre[2008]

# ── kernels ──────────────────────────────────────────────────────────────────────────────────────────────────
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
VAR = ["utama", "lantai10", "hiposentral"]
KD = {v: np.empty((len(units), len(tq)), np.float32) for v in VAR}
parts = {R: ([], [], []) for R in RADII}
dmin = np.inf
for i0 in range(0, len(units), 2000):
    sl = slice(i0, min(i0 + 2000, len(units)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    dmin = min(dmin, float(d.min()))
    assert d.min() > 0, "zero epicentral distance: the unfloored index is undefined"
    k_epi = mag[None, :] / d ** 2
    k_hip = mag[None, :] / (d ** 2 + depth[None, :] ** 2)
    kc = k_epi if JARAK == "epi" else k_hip
    felt = ipe_mmi(mag[None, :], np.sqrt(d ** 2 + depth[None, :] ** 2)) >= 5.0
    if RAD == "ipeV":
        kc = k_hip * felt
    elif RAD == "r100":
        kc = (k_hip if JARAK == "hipo" else k_epi) * (d <= 100.0)   # D81: epicentral, no floor, when JARAK = epi
    kr = k_hip if RAD == "r100" else kc          # D77: fixed radii applied to the unrestricted hypocentral term
    KD["utama"][sl] = kc
    KD["lantai10"][sl] = mag[None, :] / np.maximum(d, 10.0) ** 2 * ((d <= 100.0) if (RAD == "r100" and JARAK == "epi") else 1.0)
    # D73: with a hypocentral main kernel the third variant is the unfloored epicentral kernel (label kept)
    KD["hiposentral"][sl] = k_hip if (JARAK == "epi" or RAD != "none") else k_epi   # D76/D77: unrestricted hypocentral
    for R in RADII:
        ii, jj = np.nonzero(felt) if R == "V" else np.nonzero(d <= R)
        parts[R][0].append(ii + i0), parts[R][1].append(jj), parts[R][2].append(kr[ii, jj])
del h, d, kc, kr, k_epi, k_hip, felt
log.info(f"minimum epicentral distance over unit-quake pairs: {dmin:.3f} km")
KR, KN = {}, {}
for R, (a, b, c) in parts.items():
    KR[R] = sparse.csr_matrix((np.concatenate(c), (np.concatenate(a), np.concatenate(b))), shape=(len(units), len(tq)))
    KN[R] = KR[R].copy()
    KN[R].data = np.ones_like(KN[R].data)
    log.info(f"R = {R} km: unit-quake pairs {KR[R].nnz:,}")
del parts


def weights(t: np.ndarray) -> np.ndarray:
    """Quake x (total, new) x waves: yearly blocks back from the enumeration start, weight exp(-theta * age)."""
    W = np.zeros((len(t), 2 * NW), np.float32)
    for c in range(NW):
        days = EN[c] - t
        a = np.floor(days / BLEN)
        ok = (days > 0) & (a <= M_YEARS) & (t >= T_MULAI)
        g = np.where(ok, np.exp(-THETA * np.where(ok, a, 0.0)), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        W[:, c] = g
        W[:, NW + c] = np.where(t > prev, g, 0.0)
    return W


def weights_cont(t: np.ndarray) -> np.ndarray:
    """Continuous-age weights of p17/p19 (for the check only)."""
    W = np.zeros((len(t), 2 * NW), np.float32)
    for c in range(NW):
        age = (EN[c] - t) / 365.25
        ok = (age > 0) & (age <= 15)
        g = np.where(ok, 2.0 ** (-np.where(ok, age, 0.0) / 6), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        W[:, c] = g
        W[:, NW + c] = np.where(ok & (t > prev), g, 0.0)
    return W


def exposures(W: np.ndarray, which: tuple = ("utama", "lantai10", "hiposentral"), radii: bool = True) -> dict:
    out = {}
    for v in which:
        A = (KD[v] @ W).astype(float)
        out[v] = (A[:, :NW], A[:, NW:])
    if radii:
        for R in RADII:
            A = np.asarray(KR[R] @ W, float)
            out[R] = (A[:, :NW], A[:, NW:])
            out[("n", R)] = np.asarray(KN[R] @ W[:, :NW], float)
    return out


def demean(A: np.ndarray, prov: np.ndarray, fe: str) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    if fe == "N":
        return Ai - Ai.mean(0, keepdims=True)
    out = np.empty_like(Ai)
    for p in np.unique(prov):
        m = prov == p
        out[m] = Ai[m] - Ai[m].mean(0, keepdims=True)
    return out


def ols_cl(yt: np.ndarray, regs: list, cl: np.ndarray, extra: np.ndarray | None = None):
    """OLS of demeaned y on demeaned regressors (+ demeaned controls); cluster-robust SE, G/(G-1)."""
    A = np.column_stack([r.ravel() for r in regs] + ([extra] if extra is not None else []))
    b = np.linalg.lstsq(A, yt.ravel(), rcond=None)[0]
    e = yt.ravel() - A @ b
    g = np.repeat(cl, yt.shape[1])
    XtX_inv = np.linalg.pinv(A.T @ A)
    S_ = np.zeros((A.shape[1], A.shape[1]))
    for c in np.unique(g):
        m = g == c
        v = A[m].T @ e[m]
        S_ += np.outer(v, v)
    G = len(np.unique(g))
    V = XtX_inv @ S_ @ XtX_inv * G / (G - 1)
    k = len(regs)
    return b[:k], np.sqrt(np.diag(V)[:k]), G


WV = list(range(2, NW - 1))


def dl_regs(Bf: np.ndarray) -> list:
    return [Bf[:, [c + 1 for c in WV]], Bf[:, WV], Bf[:, [c - 1 for c in WV]], Bf[:, [c - 2 for c in WV]]]


# ── check: continuous-age, 10 km floor = p18 version 1990 ───────────────────────────────────────────────────
P = SETS["B11"]
r11 = upos.get_indexer(P["uid"])
Gc = (KD["lantai10"] @ weights_cont(tq)[:, :NW]).astype(float)[r11][:, P["cols"]]
b, se, _ = ols_cl(demean(P["Y"], P["prov"], "N"), [demean(Gc / Gc.std(ddof=1), P["prov"], "N")], P["kab"])
P18 = pd.read_csv(K.TAB / "p18_twfe_promotor.csv")
ref = P18[(P18.set == "B11") & (P18.versi == 1990) & (P18.spek == "N") & (P18.koef == "statis")].iloc[0]
log.info(f"check vs p18 (B11 N, 1990): b {b[0]:.6f} vs {ref.b:.6f}; se {se[0]:.6f} vs {ref.se:.6f}")
if RAD == "r100" and JARAK == "epi":
    log.info("check skipped: in the D81 epicentral run the floor-10 kernel is restricted to 100 km by design")
else:
    assert abs(b[0] - ref.b) < 1e-3 and abs(se[0] / ref.se - 1) < 0.02
del Gc

# ── observed ────────────────────────────────────────────────────────────────────────────────────────────────
E0 = exposures(weights(tq))
SD, TW, RADR, DESC = {}, [], [], []


def add(s, v, fe, k, b_, se_, G_, sdx):
    tq_ = stats.t.ppf(0.975, G_ - 1)
    yb = SETS[s]["Y"].mean()
    TW.append(dict(set=s, varian=v, spek=fe, koef=k, b=b_, se=se_, lo=b_ - tq_ * se_, hi=b_ + tq_ * se_, n_kab=G_,
                   rerata_y=yb, sd_x=sdx, pct_dasar=100 * b_ / yb))


for s, P in SETS.items():
    r = upos.get_indexer(P["uid"])
    Xs = X.reindex(P["uid"])
    okx = Xs.notna().all(axis=1).to_numpy()
    for v in (VAR if s == "B11" else ["utama"]):
        G, Bf = E0[v][0][r], E0[v][1][r]
        g = G[:, P["cols"]]
        sdG, sdB = g.std(ddof=1), Bf[:, P["cols"]].std(ddof=1)
        SD[(s, v, "g")], SD[(s, v, "b")] = sdG, sdB
        for fe in ("N", "P"):
            yt = demean(P["Y"], P["prov"], fe)
            b, se, G_ = ols_cl(yt, [demean(g / sdG, P["prov"], fe)], P["kab"])
            add(s, v, fe, "statis", b[0], se[0], G_, sdG)
            if v == "utama":
                Yk, gk, pk = P["Y"][okx], (g / sdG)[okx], P["prov"][okx]
                ctrl = []
                for c_ in Xs.columns:
                    xv = Xs.loc[okx, c_].to_numpy()
                    for w in range(1, Yk.shape[1]):
                        mm = np.zeros_like(Yk)
                        mm[:, w] = xv
                        ctrl.append(demean(mm, pk, fe).ravel())
                b, se, G_ = ols_cl(demean(Yk, pk, fe), [demean(gk, pk, fe)], P["kab"][okx], np.column_stack(ctrl))
                add(s, v, fe, "statis_X", b[0], se[0], G_, sdG)
            if all(c in P["cols"] for c in WV) and (v == "utama" or fe == "N"):
                yc = P["Y"][:, [P["cols"].index(c) for c in WV]]
                b, se, G_ = ols_cl(demean(yc, P["prov"], fe), [demean(x, P["prov"], fe) for x in dl_regs(Bf / sdB)],
                                   P["kab"])
                for k, nm in enumerate(("F1", "L0", "L1", "L2")):
                    add(s, v, fe, nm, b[k], se[k], G_, sdB)
        flat = g.ravel()
        dE = np.diff(G[:, P["cols"]], axis=1)
        newc = Bf[:, P["cols"]][:, 1:]
        DESC.append(dict(set=s, varian=v, sd=sdG, minimum=flat.min(), median=np.median(flat),
                         maks_per_median=flat.max() / np.median(flat),
                         porsi_1pct=np.sort(flat)[-flat.size // 100:].sum() / flat.sum(),
                         pct_nol=100 * np.mean(flat == 0), pct_turun=100 * np.mean(dE < 0),
                         rata_baru=newc.mean(), rata_peluruhan=(dE - newc).mean()))
    if s == "B11":
        yt = demean(P["Y"], P["prov"], "N")
        for R in RADII:
            G, Bf, Nc = E0[R][0][r][:, P["cols"]], E0[R][1][r], E0[("n", R)][r][:, P["cols"]]
            sdG, sdN, sdB = G.std(ddof=1), Nc.std(ddof=1), Bf[:, P["cols"]].std(ddof=1)
            SD[(s, R, "g")], SD[(s, R, "b")] = sdG, sdB
            rec = dict(radius=R, pct_tanpa_gempa=100 * float((G == 0).mean()), sd_G=sdG)
            b, se, G_ = ols_cl(yt, [demean(G / sdG, P["prov"], "N")], P["kab"])
            t_ = stats.t.ppf(0.975, G_ - 1)
            rec.update(b_N=b[0], lo_N=b[0] - t_ * se[0], hi_N=b[0] + t_ * se[0])
            Yk, gk, pk = P["Y"][okx], (G / sdG)[okx], P["prov"][okx]
            ctrl = []
            for c_ in Xs.columns:
                xv = Xs.loc[okx, c_].to_numpy()
                for w in range(1, Yk.shape[1]):
                    mm = np.zeros_like(Yk)
                    mm[:, w] = xv
                    ctrl.append(demean(mm, pk, "N").ravel())
            b, se, G_ = ols_cl(demean(Yk, pk, "N"), [demean(gk, pk, "N")], P["kab"][okx], np.column_stack(ctrl))
            rec.update(bX_N=b[0], loX_N=b[0] - t_ * se[0], hiX_N=b[0] + t_ * se[0])
            b, se, _ = ols_cl(yt, [demean(Nc / sdN, P["prov"], "N")], P["kab"])
            rec.update(b_frekuensi=b[0], se_frekuensi=se[0])
            b, se, _ = ols_cl(yt, [demean(Nc / sdN, P["prov"], "N"), demean(G / sdG, P["prov"], "N")], P["kab"])
            rec.update(b_frek_bersama=b[0], se_frek_bersama=se[0], b_G_bersama=b[1], se_G_bersama=se[1])
            yc = P["Y"][:, [P["cols"].index(c) for c in WV]]
            b, se, G_ = ols_cl(demean(yc, P["prov"], "N"), [demean(x, P["prov"], "N") for x in dl_regs(Bf / sdB)],
                               P["kab"])
            rec.update(dl_F1=b[0], dl_F1_lo=b[0] - t_ * se[0], dl_F1_hi=b[0] + t_ * se[0])
            RADR.append(rec)
TWdf = pd.DataFrame(TW)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("TWFE (per SD):\n" + TWdf.round(4).to_string(index=False))
    log.info("descriptives:\n" + pd.DataFrame(DESC).round(4).to_string(index=False))
    log.info("radius:\n" + pd.DataFrame(RADR).round(3).to_string(index=False))

# B11 file for twowayfeweights
P = SETS["B11"]
g = E0["utama"][0][r11][:, P["cols"]] / SD[("B11", "utama", "g")]
F = pd.DataFrame({"uid": np.repeat(P["uid"], len(P["cols"])), "t": np.tile(np.arange(1, len(P["cols"]) + 1), len(P["uid"])),
                  "kabn": np.repeat(P["kab"], len(P["cols"])), "y": P["Y"].ravel(), "g_sd": g.ravel()})
F.to_stata(K.CLEAN / f"p29_promotor_tahunan_B11{SFX}.dta", write_index=False)


# ── randomization inference ──────────────────────────────────────────────────────────────────────────────────
def ri_stats(E: dict) -> dict:
    out = {}
    for s, P in SETS.items():
        r = upos.get_indexer(P["uid"])
        for v in (VAR if s == "B11" else ["utama"]):
            g = E[v][0][r][:, P["cols"]] / SD[(s, v, "g")]
            Bf = E[v][1][r] / SD[(s, v, "b")]
            for fe in (("N", "P") if v == "utama" else ("N",)):
                yt = demean(P["Y"], P["prov"], fe)
                x = demean(g, P["prov"], fe)
                out[(s, v, fe, "statis")] = float((yt * x).sum() / (x * x).sum())
                if s == "B11":
                    yc = demean(P["Y"][:, [P["cols"].index(c) for c in WV]], P["prov"], fe)
                    A = np.column_stack([demean(q, P["prov"], fe).ravel() for q in dl_regs(Bf)])
                    out[(s, v, fe, "F1")] = float(np.linalg.lstsq(A, yc.ravel(), rcond=None)[0][0])
    P = SETS["B11"]
    r = upos.get_indexer(P["uid"])
    yt = demean(P["Y"], P["prov"], "N")
    yc = demean(P["Y"][:, [P["cols"].index(c) for c in WV]], P["prov"], "N")
    for R in RADII:
        x = demean(E[R][0][r][:, P["cols"]] / SD[("B11", R, "g")], P["prov"], "N")
        out[("B11", R, "N", "statis")] = float((yt * x).sum() / (x * x).sum())
        A = np.column_stack([demean(q, P["prov"], "N").ravel() for q in dl_regs(E[R][1][r] / SD[("B11", R, "b")])])
        out[("B11", R, "N", "F1")] = float(np.linalg.lstsq(A, yc.ravel(), rcond=None)[0][0])
    return out


obs = ri_stats(E0)
del E0
heads = np.unique(seq)
head_zone = zones[heads]
offset = tq - tq[seq]
pos_of_head = {hh: n for n, hh in enumerate(heads)}
member_head = np.array([pos_of_head[hh] for hh in seq])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}
rng = np.random.default_rng(SEED)
draws = []
for bb in range(NDRAW):
    hs = tq[heads].copy()
    for idx in head_by_zone.values():
        hs[idx] = tq[heads][rng.permutation(idx)]
    draws.append(ri_stats(exposures(weights(hs[member_head] + offset))))
    if (bb + 1) % 250 == 0:
        log.info(f"  {bb + 1}/{NDRAW} draws")
Dd = pd.DataFrame(draws)
RI = []
for key, v in obs.items():
    d = Dd[key].to_numpy()
    m, sd = d.mean(), d.std(ddof=1)
    RI.append(dict(set=key[0], varian=str(key[1]), spek=key[2], koef=key[3], b_teramati=v, rata_tarikan=m,
                   sd_tarikan=sd, b_rekentering=v - m, lo=v - m - TQ16 * sd, hi=v - m + TQ16 * sd,
                   p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-15).mean())))
RIdf = pd.DataFrame(RI)
RD = pd.DataFrame(RADR)
RD["radius"] = RD.radius.astype(str)
for k in ("statis", "F1"):
    q = RIdf[(RIdf.koef == k) & RIdf.varian.isin([str(R) for R in RADII])].copy()
    q["radius"] = q.varian.astype(str)
    RD = RD.merge(q[["radius", "b_rekentering", "p_ri"]].rename(columns={"b_rekentering": f"ri_rekentering_{k}",
                                                                          "p_ri": f"ri_p_{k}"}), on="radius")
TWdf.to_csv(K.TAB / f"p29_twfe{SFX}.csv", index=False)
RIdf.to_csv(K.TAB / f"p29_ri{SFX}.csv", index=False)
RD.to_csv(K.TAB / f"p29_radius{SFX}.csv", index=False)
pd.DataFrame(DESC).to_csv(K.TAB / f"p29_deskripsi{SFX}.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("randomization inference:\n" + RIdf.round(4).to_string(index=False))
    log.info("radius with RI:\n" + RD.round(3).to_string(index=False))
log.info("# done")
