"""
p23_dosis_baru_dcdh.py  (v2_fable; deviation D61, logged in log_deviasi_v3.md before this code;
                         plan quality_reports/plans/2026-11-17_dosis_baru_dcdh_D61.md)
----------------------
New-shock dose with the promotor's formula and a felt threshold, de Chaisemartin-D'Haultfoeuille estimators for a
non-binary treatment, Borusyak-Hull recentring and randomization inference.
  C_it = sum over quakes after the baseline enumeration and up to enumeration t of M_k / max(d_ik, 10 km)^2
         x 1{MMI_hat_ik >= c}     (C = 0 at baseline for every unit; increases only with a new felt quake)
Comparison cells: province x history group, the history group being the felt promotor dose of the 15 years before the
baseline enumeration (discounted 2^(-age/6)): 0 = none, then positive doses split at their median.
DID_l (l = 0, 1, 2): switchers (first period F with C > 0) against units of the same cell whose C is still 0 at F + l,
long difference Y_{F+l} - Y_{F-1}; placebo p: Y_{F-1-p} - Y_{F-1} against units still at 0 at F-1+p.
Normalized: sum of switcher contrasts / sum over switchers of sum_{k=0..l} (C_{F+k} - C_{F-1}), reported per SD of the
first-switch dose. Not normalized: average effect of the first felt new shock (percentage points).
RI: 2,000 S3 draws (sequence start dates permuted within Slab2 zone, offsets kept), seed 20261206; the dose paths, the
history groups and the estimators are recomputed in every draw. Recentred = observed - mean of draws; two-sided p;
interval +- t16 x SD of draws (approximate).
Balance: 13 characteristics of 2005 (standardized) on the recentred final dose, province effects; joint RI statistic.
Variants: c = 4, 5 (main), 6 on B11; c = 5 on B08 and B05; c = 5 without history groups.
Input : 4. cleandata/{p22_kernel_mmi4.npz, p17_kernel_tiga_v4.npz (enumeration dates), p04_ide3_krb_B{05,08,11}.dta,
        d24_kovariat2005_v3.dta}
Output: 5. output/tables/{p23_dosis_baru_dcdh.csv, p23_keseimbangan.csv, p23_tarikan.csv},
        4. cleandata/p23_validasi_B11_c5.dta (for p23_validasi.do); 2. log/p23_dosis_baru_dcdh.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p23_dosis_baru_dcdh.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p23_dosis_baru_dcdh")
NDRAW, SEED = 2000, 20261206
TQ = stats.t.ppf(0.975, 16)
L_EFF, P_PLA = 2, 2
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

Z = np.load(K.CLEAN / "p22_kernel_mmi4.npz", allow_pickle=True)
ri, rj, mmi, term = Z["ri"], Z["rj"], Z["mmi"], Z["term"]
UID, tq, zones, seq = Z["uid"], Z["t_days"], Z["zone"], Z["seq"]
Z17 = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
EN_ALL, WAVES = Z17["enum_days"], list(Z17["waves"])
NU = len(UID)

SETS = {}
for s in ("B11", "B08", "B05"):
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{s}.dta", columns=["uid", "wave", "prov", "y"])
    Yw = S.pivot(index="uid", columns="wave", values="y")
    Yw = Yw[Yw.notna().all(axis=1)]
    rows = pd.Index(UID).get_indexer(Yw.index)
    assert (rows >= 0).all()
    prov = S.drop_duplicates("uid").set_index("uid").prov.reindex(Yw.index).to_numpy()
    EN = np.array([EN_ALL[WAVES.index(w)] for w in Yw.columns])
    SETS[s] = dict(uid=Yw.index.to_numpy(), rows=rows, Y=Yw.to_numpy(float), prov=prov, EN=EN, waves=list(Yw.columns))
    log.info(f"{s}: units {len(Yw):,}; waves {list(Yw.columns)}")


def paths(t: np.ndarray, s: str, c: float):
    """Dose path C (units x periods) and history group for set s, threshold c, quake times t."""
    P = SETS[s]
    keep = mmi >= c
    ii, jj, w = ri[keep], rj[keep], term[keep]
    tt = t[jj]
    pos = np.full(NU, -1)
    pos[P["rows"]] = np.arange(len(P["rows"]))
    inset = pos[ii] >= 0
    ii, tt, w = pos[ii[inset]], tt[inset], w[inset]
    EN = P["EN"]
    C = np.zeros((len(P["rows"]), len(EN)))
    for p in range(1, len(EN)):
        m = (tt > EN[0]) & (tt <= EN[p])
        C[:, p] = np.bincount(ii[m], weights=w[m], minlength=len(P["rows"]))
    age = (EN[0] - tt) / 365.25
    m = (age > 0) & (age <= 15)
    H = np.bincount(ii[m], weights=w[m] * 2.0 ** (-age[m] / 6), minlength=len(P["rows"]))
    hg = np.zeros(len(H), int)
    if (H > 0).any():
        med = np.median(H[H > 0])
        hg = np.where(H <= 0, 0, np.where(H <= med, 1, 2))
    return C, hg


def dcdh(Y: np.ndarray, C: np.ndarray, cell: np.ndarray) -> dict:
    """Non-binary DID_l and placebos with not-yet-switched comparisons in the same cell; raw and normalized."""
    T = C.shape[1]
    chg = C > C[:, [0]] + 1e-15
    F = np.where(chg.any(1), chg.argmax(1), T + 99)
    out = {}
    for kind, rng in (("E", range(0, L_EFF + 1)), ("P", range(1, P_PLA + 1))):
        for l in rng:
            num = den_n = 0.0
            nsw = 0
            for f in np.unique(F[F < T]):
                a = f - 1
                b = f + l if kind == "E" else f - 1 - l
                lim = f + l if kind == "E" else f - 1 + l
                if b < 0 or b >= T or lim >= T:
                    continue
                sw = F == f
                ctrl = F > lim
                dy = Y[:, b] - Y[:, a]
                cs = pd.Series(dy[ctrl]).groupby(cell[ctrl]).mean()
                mc = cs.reindex(cell[sw]).to_numpy()
                ok = np.isfinite(mc)
                if not ok.any():
                    continue
                contr = dy[sw][ok] - mc[ok]
                kmax = l + 1 if kind == "E" else l           # effect l: periods F..F+l; placebo p: as effect p-1
                dose = (C[sw][ok][:, f:f + kmax] - C[sw][ok][:, [a]]).sum(1)
                num += contr.sum()
                den_n += dose.sum()
                nsw += int(ok.sum())
            key = ("eff", l) if kind == "E" else ("pla", l)
            if nsw:
                out[key + ("raw",)] = num / nsw
                out[key + ("norm",)] = num / den_n if den_n > 0 else np.nan
                out[key + ("n",)] = nsw
    return out


def run(t: np.ndarray, s: str, c: float, cells: bool, sd_first=None) -> dict:
    P = SETS[s]
    C, hg = paths(t, s, c)
    cell = P["prov"] * 3 + (hg if cells else 0)
    r = dcdh(P["Y"], C, cell)
    chg = C > 0
    F = np.where(chg.any(1), chg.argmax(1), -1)
    first = np.where(F >= 0, C[np.arange(len(F)), np.maximum(F, 0)], np.nan)
    r[("sd_first",)] = float(np.nanstd(first, ddof=1)) if np.isfinite(first).sum() > 1 else np.nan
    r[("final",)] = C[:, -1]
    r[("n_switch",)] = int((F >= 0).sum())
    return r


VARIANTS = [("B11_c5", "B11", 5.0, True), ("B11_c4", "B11", 4.0, True), ("B11_c6", "B11", 6.0, True),
            ("B08_c5", "B08", 5.0, True), ("B05_c5", "B05", 5.0, True), ("B11_c5_tanpa_sejarah", "B11", 5.0, False)]
OBS = {v[0]: run(tq, v[1], v[2], v[3]) for v in VARIANTS}
for nm, r in OBS.items():
    log.info(f"{nm}: switchers {r[('n_switch',)]:,}; SD first dose {r[('sd_first',)]:.5f}; " + "; ".join(
        f"{k[0]}{k[1]} raw {v:.3f}" for k, v in r.items() if len(k) == 3 and k[2] == "raw"))

# data for the Stata cross-check (main variant)
P = SETS["B11"]
C, hg = paths(tq, "B11", 5.0)
V = pd.DataFrame({"uid": np.repeat(P["uid"], C.shape[1]), "t": np.tile(np.arange(1, C.shape[1] + 1), len(P["uid"])),
                  "y": P["Y"].ravel(), "C": C.ravel(),
                  "cell": np.repeat(P["prov"] * 3 + hg, C.shape[1])})
V.to_stata(K.CLEAN / "p23_validasi_B11_c5.dta", write_index=False)

heads = np.unique(seq)
head_zone = zones[heads]
offset = tq - tq[seq]
pos_of_head = {h: n for n, h in enumerate(heads)}
member_head = np.array([pos_of_head[h] for h in seq])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}
rng = np.random.default_rng(SEED)
DRAWS = {nm: [] for nm in OBS}
FINAL = []
for b in range(NDRAW):
    hstart = tq[heads].copy()
    for idx in head_by_zone.values():
        hstart[idx] = tq[heads][rng.permutation(idx)]
    td = hstart[member_head] + offset
    for v in VARIANTS:
        r = run(td, v[1], v[2], v[3])
        DRAWS[v[0]].append({f"{k[0]}{k[1]}_{k[2]}": val for k, val in r.items() if len(k) == 3})
        if v[0] == "B11_c5":
            FINAL.append(r[("final",)])
    if (b + 1) % 250 == 0:
        log.info(f"  {b + 1}/{NDRAW} draws")

rows_out = []
for nm, r in OBS.items():
    D = pd.DataFrame(DRAWS[nm])
    sd1 = r[("sd_first",)]
    for k, v in r.items():
        if len(k) != 3 or k[2] == "n":
            continue
        col = f"{k[0]}{k[1]}_{k[2]}"
        d = D[col].to_numpy(float)
        d = d[np.isfinite(d)]
        sc = sd1 if k[2] == "norm" else 1.0
        m, sd = d.mean(), d.std(ddof=1)
        rows_out.append(dict(varian=nm, jenis=k[0], horizon=k[1], skala="per SD dosis pertama" if k[2] == "norm" else "pp",
                             b=sc * v, rata_tarikan=sc * m, b_rekentering=sc * (v - m), sd_tarikan=sc * sd,
                             lo=sc * (v - m - TQ * sd), hi=sc * (v - m + TQ * sd),
                             p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-15).mean()),
                             n_switcher=r.get((k[0], k[1], "n")), tarikan=len(d)))
    # joint placebo (raw), Hotelling-type with the draw covariance
    cols = [f"pla{p}_raw" for p in range(1, P_PLA + 1) if f"pla{p}_raw" in D]
    if cols:
        o = np.array([r[("pla", int(c[3]), "raw")] for c in cols])
        Dm = D[cols].dropna().to_numpy()
        mu, Vc = Dm.mean(0), np.cov(Dm, rowvar=False)
        stat_o = float((o - mu) @ np.linalg.pinv(np.atleast_2d(Vc)) @ (o - mu))
        stat_d = np.einsum("ij,jk,ik->i", Dm - mu, np.linalg.pinv(np.atleast_2d(Vc)), Dm - mu)
        rows_out.append(dict(varian=nm, jenis="plasebo_gabungan", horizon=np.nan, skala="pp", b=stat_o,
                             p_ri=float((stat_d >= stat_o - 1e-12).mean()), tarikan=len(Dm)))
R = pd.DataFrame(rows_out)
R.to_csv(K.TAB / "p23_dosis_baru_dcdh.csv", index=False)
pd.concat({nm: pd.DataFrame(v) for nm, v in DRAWS.items()}, names=["varian", "tarikan"]).to_csv(K.TAB / "p23_tarikan.csv")
with pd.option_context("display.width", 230, "display.max_rows", 200):
    log.info("estimates (recentred on S3 draws):\n" + R.round(4).to_string(index=False))

# balance on the recentred final dose (main variant)
P = SETS["B11"]
FIN = np.array(FINAL)
fo = OBS["B11_c5"][("final",)]
mu = FIN.mean(0)
X5 = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV].reindex(P["uid"])
okx = X5.notna().all(axis=1).to_numpy()
Xs = ((X5 - X5.mean()) / X5.std(ddof=1)).to_numpy()[okx]
pv = P["prov"][okx]
Xd = Xs - pd.DataFrame(Xs).groupby(pv).transform("mean").to_numpy()


def bal(final: np.ndarray) -> np.ndarray:
    x = (final - mu)[okx]
    x = x - pd.Series(x).groupby(pv).transform("mean").to_numpy()
    return (Xd * x[:, None]).sum(0) / (x * x).sum()


bo = bal(fo)
BB = np.array([bal(f) for f in FIN])
mB, sB = BB.mean(0), BB.std(0, ddof=1)
pk = (np.abs(BB - mB) >= np.abs(bo - mB) - 1e-15).mean(0)
Jo = float((((bo - mB) / sB) ** 2).sum())
Jb = (((BB - mB) / sB) ** 2).sum(1)
Bal = pd.DataFrame({"kovariat": COV, "koef": bo, "rata_tarikan": mB, "sd_tarikan": sB, "p_ri": pk})
Bal.loc[len(Bal)] = dict(kovariat="GABUNGAN", koef=Jo, p_ri=float((Jb >= Jo - 1e-12).mean()))
Bal.to_csv(K.TAB / "p23_keseimbangan.csv", index=False)
log.info("balance of 2005 characteristics on the recentred final dose (B11, c = 5):\n" + Bal.round(4).to_string(index=False))
log.info("# done")
