"""
p39_kelengkapan_FI.py  (v2_fable; deviation D79, logged before this code; no outcome is read)
---------------------
Preparation for the PAP v5 draft (repeated earthquake exposure; frequency vs intensity), outcome-free:
(a) Catalogue completeness: ComCat events (type earthquake, M >= 4.5, 1990-2024, project download). Magnitude of
    completeness per 5-year period by maximum curvature (0.1 bins) + 0.2 (Woessner & Wiemer 2005); Aki-Utsu b-value
    above M 5.0; yearly counts M >= 5; magnitude-type mix.
(b) Exposure measures on panel B11 (17,505 units), monthly age weights exp(-ln2/72 * age), 180 months:
    F = number of Gardner-Knopoff sequences (p14; mainshock = largest member) whose mainshock epicentre lies within
        100 km of the unit point, weighted by the mainshock's age;
    I = sum over quakes within 100 km (epicentral) of M / r^2, r hypocentral (= D77 report index).
    New components (quakes since the previous enumeration start) and lead (after the enumeration start).
    Descriptives only: zero shares, correlations F-I (levels, new components, within-unit after unit and wave effects).
Input : 00. input/usgs_comcat_m45/*.csv; 4. cleandata/{p14_gempa_rangkaian.csv, p17_kernel_tiga_v4.npz,
        p29_promotor_tahunan_B11_bulan_hipo_r100.dta (uid only)}
Output: 5. output/tables/p39_kelengkapan.csv, p39_FI_deskripsi.csv; 4. cleandata/p39_FI_B11.parquet;
        2. log/p39_kelengkapan_FI.log
"""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p39_kelengkapan_FI")
CAT = K.V2.parent / "00. input/usgs_comcat_m45"

# (a) completeness
E = pd.concat([pd.read_csv(f, usecols=["time", "mag", "magType", "type"]) for f in sorted(glob.glob(str(CAT / "[12]*.csv")))],
              ignore_index=True)
E = E[(E.type == "earthquake") & (E.mag >= 4.5)].copy()
E["year"] = pd.to_datetime(E.time, format="ISO8601").dt.year
E["per"] = (E.year // 5) * 5
rows = []
for per, g in E.groupby("per"):
    m = np.round(g.mag.to_numpy(), 1)
    vals, cnt = np.unique(m, return_counts=True)
    maxc = float(vals[np.argmax(cnt)])
    mc = round(maxc + 0.2, 1)
    above = g.mag[g.mag >= 5.0]
    b = np.log10(np.e) / (above.mean() - (5.0 - 0.05)) if len(above) > 10 else np.nan
    mt = g.magType.str.lower().value_counts(normalize=True)
    rows.append(dict(periode=f"{per}-{per + 4}", n_m45=len(g), n_m5=int((g.mag >= 5).sum()),
                     n_m5_per_tahun=float((g.mag >= 5).sum() / g.year.nunique()), maxc=maxc, mc=mc, b_di_atas_5=b,
                     porsi_mb=float(mt.get("mb", 0)), porsi_mww_mw=float(mt[mt.index.str.startswith("mw")].sum())))
C = pd.DataFrame(rows)
C.to_csv(K.TAB / "p39_kelengkapan.csv", index=False)
with pd.option_context("display.width", 200):
    log.info("catalogue completeness by 5-year period:\n" + C.round(3).to_string(index=False))
log.info(f"max Mc over periods: {C.mc.max():.1f} (PAP rule: raise threshold if > 5.0)")

# (b) F and I on panel B11
Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, mag, EN, WAVES = Z["uid"], Z["tq"], Z["mag"], Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
Q = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
assert len(Q) == len(tq) and np.allclose(Q.mag.to_numpy(), mag)
seq, depth = Q.seq.to_numpy(), Q.depth.to_numpy(float)
heads = np.unique(seq)
assert (seq[heads] == heads).all() and all(mag[seq] <= mag[seq[seq]] + 1e-9)
units = pd.read_stata(K.CLEAN / "p29_promotor_tahunan_B11_bulan_hipo_r100.dta", columns=["uid"]).uid.unique()
rows_u = pd.Index(UID).get_indexer(units)
assert (rows_u >= 0).all()
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows_u]), np.radians(Z["ulon"][rows_u])


def weights(t):
    W = np.zeros((len(t), 3 * NW))
    for c in range(NW):
        days = EN[c] - t
        a = np.floor(days / 30.4375)
        ok = (days > 0) & (a <= 180)
        g = np.where(ok, np.exp(-np.log(2) / 72 * np.where(ok, a, 0.0)), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        nxt = EN[c + 1] if c + 1 < NW else np.inf
        W[:, c] = g
        W[:, NW + c] = np.where(t > prev, g, 0.0)
        W[:, 2 * NW + c] = ((t > EN[c]) & (t <= nxt)).astype(float)        # lead: after this enumeration
    return W


W = weights(tq)
Wh = W[heads]
KI = np.zeros((len(units), len(tq)), np.float32)
KF = np.zeros((len(units), len(heads)), np.float32)
for i0 in range(0, len(units), 2000):
    sl = slice(i0, min(i0 + 2000, len(units)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    KI[sl] = np.where(d <= 100.0, mag[None, :] / (d ** 2 + depth[None, :] ** 2), 0.0)
    KF[sl] = (d[:, heads] <= 100.0)
I = (KI @ W).astype(float)
F = (KF @ Wh).astype(float)
cols = [WAVES.index(w) for w in WAVES if w >= 2011]
out = []
for c in cols:
    out.append(pd.DataFrame({"uid": units, "wave": WAVES[c], "F": F[:, c], "F_baru": F[:, NW + c], "F_depan": F[:, 2 * NW + c],
                             "I": I[:, c], "I_baru": I[:, NW + c], "I_depan": I[:, 2 * NW + c]}))
P = pd.concat(out, ignore_index=True)
P.to_parquet(K.CLEAN / "p39_FI_B11.parquet", index=False)
# check: I equals the D77 report index up to scale (correlation 1)
G = pd.read_stata(K.CLEAN / "p29_promotor_tahunan_B11_bulan_hipo_r100.dta", columns=["uid", "t", "g_sd"])
G["wave"] = G.t.map(dict(enumerate([WAVES[c] for c in cols], start=1)))
chk = P.merge(G, on=["uid", "wave"])
rho = np.corrcoef(chk.I, chk.g_sd)[0, 1]
log.info(f"check: I vs D77 index correlation {rho:.6f}")
assert rho > 0.999999


def within(df, col):
    x = df.pivot(index="uid", columns="wave", values=col).to_numpy()
    x = x - x.mean(1, keepdims=True)
    return (x - x.mean(0, keepdims=True)).ravel()


D = []
for a_, b_ in (("F", "I"), ("F_baru", "I_baru"), ("F_depan", "I_depan")):
    D.append(dict(pasangan=f"{a_}-{b_}", kor_tingkat=float(np.corrcoef(P[a_], P[b_])[0, 1]),
                  kor_spearman=float(P[[a_, b_]].corr(method="spearman").iloc[0, 1]),
                  kor_dalam_desa=float(np.corrcoef(within(P, a_), within(P, b_))[0, 1]),
                  pct_nol_a=100 * float((P[a_] == 0).mean()), pct_nol_b=100 * float((P[b_] == 0).mean()),
                  sd_dalam_a=float(within(P, a_).std()), sd_dalam_b=float(within(P, b_).std())))
D = pd.DataFrame(D)
D.to_csv(K.TAB / "p39_FI_deskripsi.csv", index=False)
with pd.option_context("display.width", 200):
    log.info("F and I descriptives (B11 panel, 2011-2024):\n" + D.round(3).to_string(index=False))
log.info("F (weighted sequence count) by wave:\n" + P.groupby("wave").F.describe()[["mean", "50%", "max"]].round(2).to_string())
log.info("# done")
