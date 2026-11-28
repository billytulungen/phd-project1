"""
p34_radius_kedalaman.py  (v2_fable; deviation D71, logged before this code; ShakeMap only, no outcome)
-----------------------
Radius around a village from the project's USGS ShakeMaps, and the role of focal depth.
Pairs = unit x quake with the unit inside the ShakeMap footprint (c11: area-mean MMI per unit, 2,114 maps).
(1) coverage: share of MMI >= VI / >= V pairs within epicentral (and hypocentral) distance R; R reaching 50/75/90/95%,
    overall and by depth class; (2) precision: share of pairs within R that reach VI / V;
(3) per quake: log of the largest distance of a unit at >= VI / >= V on M and depth -> predicted radius;
(4) per pair: MMI on M and ln distance (epicentral vs hypocentral) and depth;
(5) Spearman correlation of the promotor term M / max(d, 10)^2 (epicentral) and M / r^2 (hypocentral) with MMI,
    by depth class.
Input : 4. cleandata/{c11_mmi_satuan_gempa_CAS26, c11_mmi_gempa_ringkas_CAS26, c11_units_titik_CAS26}.parquet
Output: 5. output/tables/p34_cakupan_radius.csv, p34_radius_prediksi.csv, p34_regresi_mmi.csv, p34_korelasi_promotor.csv;
        5. output/figures/p34_mmi_jarak_kedalaman.pdf/.png; 2. log/p34_radius_kedalaman.log
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p34_radius_kedalaman")
S = pd.read_parquet(K.CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
Q = pd.read_parquet(K.CLEAN / "c11_mmi_gempa_ringkas_CAS26.parquet", columns=["event_id", "lat", "lon", "mag", "depth_km"])
T = pd.read_parquet(K.CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lat", "lon"]).dropna()
S = S.dropna(subset=["mmi_mean"]).merge(Q, on="event_id").merge(T, on="unit_id", suffixes=("_q", "_u"))
la1, lo1, la2, lo2 = (np.radians(S[c].to_numpy()) for c in ("lat_q", "lon_q", "lat_u", "lon_u"))
hv = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
S["d"] = 2 * 6371.0088 * np.arcsin(np.sqrt(hv))
S["h"] = S.depth_km.clip(lower=0)
S["r"] = np.sqrt(S.d ** 2 + S.h ** 2)
S["kh"] = pd.cut(S.h, [-1, 35, 70, 1000], labels=["<=35 km", "35-70 km", ">70 km"])
log.info(f"pairs {len(S):,}; quakes {S.event_id.nunique():,}; MMI >= VI pairs {int((S.mmi_mean >= 6).sum()):,}; "
         f">= V {int((S.mmi_mean >= 5).sum()):,}")

# (1)-(2) coverage and precision
rows = []
for grp, g in [("semua", S)] + [(str(k), x) for k, x in S.groupby("kh", observed=True)]:
    for thr in (6.0, 5.0):
        hit = g.mmi_mean >= thr
        if hit.sum() == 0:
            continue
        for dist in ("d", "r"):
            q = g.loc[hit, dist].quantile([.5, .75, .9, .95]).to_numpy()
            rec = dict(kedalaman=grp, ambang=f"MMI>={int(thr)}", jarak="episentral" if dist == "d" else "hiposentral",
                       n_pasangan=int(hit.sum()), r50=q[0], r75=q[1], r90=q[2], r95=q[3])
            for R in (25, 50, 75, 100, 150, 200):
                inR = g[dist] <= R
                rec[f"cakupan_{R}"] = float((g.loc[hit, dist] <= R).mean())
                rec[f"presisi_{R}"] = float(hit[inR].mean()) if inR.any() else np.nan
            rows.append(rec)
C = pd.DataFrame(rows)
C.to_csv(K.TAB / "p34_cakupan_radius.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("coverage (share of hits within R) and precision (share within R that are hits):\n" + C.round(3).to_string(index=False))

# (3) per-quake radius on M and depth
E = Q.set_index("event_id")[["mag", "depth_km"]].copy()
E["r6"] = S[S.mmi_mean >= 6].groupby("event_id").d.max()
E["r5"] = S[S.mmi_mean >= 5].groupby("event_id").d.max()
E["h"] = E.depth_km.clip(lower=0)
pred = []
for col in ("r6", "r5"):
    e = E[E[col].notna() & (E[col] > 0)]
    X = np.column_stack([np.ones(len(e)), e.mag, e.h])
    b, *_ = np.linalg.lstsq(X, np.log(e[col]), rcond=None)
    res = np.log(e[col]) - X @ b
    r2 = 1 - res.var() / np.log(e[col]).var()
    log.info(f"ln {col} = {b[0]:.3f} + {b[1]:.3f} M + {b[2]:.4f} depth ; n quakes {len(e)}, R2 {r2:.3f}; "
             f"one km of depth changes the radius by {100 * (np.exp(b[2]) - 1):.2f}%")
    for m in (5.5, 6.0, 6.5, 7.0, 7.5, 8.0):
        for h in (10, 35, 70, 150):
            pred.append(dict(radius=col, magnitudo=m, kedalaman_km=h, radius_km=float(np.exp(b[0] + b[1] * m + b[2] * h)),
                             koef_M=b[1], koef_kedalaman=b[2], r2=r2, n_gempa=len(e)))
P = pd.DataFrame(pred)
P.to_csv(K.TAB / "p34_radius_prediksi.csv", index=False)
log.info("predicted radius (km) where the farthest unit reaches VI / V:\n"
         + P.pivot_table(index=["magnitudo"], columns=["radius", "kedalaman_km"], values="radius_km").round(0).to_string())

# (4) pair-level MMI regressions
reg = []
for nm, cols in (("episentral", ["mag", "lnd"]), ("hiposentral", ["mag", "lnr"]), ("episentral + kedalaman", ["mag", "lnd", "h"]),
                 ("hiposentral + kedalaman", ["mag", "lnr", "h"])):
    Z = S.assign(lnd=np.log(np.maximum(S.d, 1.0)), lnr=np.log(np.maximum(S.r, 1.0)))
    X = np.column_stack([np.ones(len(Z))] + [Z[c].to_numpy() for c in cols])
    y = Z.mmi_mean.to_numpy()
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r2 = 1 - ((y - X @ b) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    reg.append(dict(model=nm, **{f"b_{c}": v for c, v in zip(["konstanta"] + cols, b)}, r2=r2, n=len(y)))
R = pd.DataFrame(reg)
R.to_csv(K.TAB / "p34_regresi_mmi.csv", index=False)
log.info("pair-level MMI regressions:\n" + R.round(4).to_string(index=False))

# (5) promotor term vs MMI
S["prom_epi"] = S.mag / np.maximum(S.d, 10.0) ** 2
S["prom_hipo"] = S.mag / S.r ** 2
kor = []
for grp, g in [("semua", S)] + [(str(k), x) for k, x in S.groupby("kh", observed=True)]:
    kor.append(dict(kedalaman=grp, n=len(g), rho_epi=stats.spearmanr(g.prom_epi, g.mmi_mean)[0],
                    rho_hipo=stats.spearmanr(g.prom_hipo, g.mmi_mean)[0],
                    mmi_median=g.mmi_mean.median(), pct_vi=100 * (g.mmi_mean >= 6).mean()))
Kr = pd.DataFrame(kor)
Kr.to_csv(K.TAB / "p34_korelasi_promotor.csv", index=False)
log.info("Spearman correlation of the promotor term with unit MMI:\n" + Kr.round(3).to_string(index=False))
# same epicentral distance band, MMI by depth
band = S[(S.d <= 50) & S.mag.between(6.0, 6.99)]
log.info("M 6.0-6.99, epicentral distance <= 50 km: unit MMI by depth class\n"
         + band.groupby("kh", observed=True).mmi_mean.describe()[["count", "50%", "mean"]].round(2).to_string()
         + "\nshare >= VI: " + band.groupby("kh", observed=True).mmi_mean.apply(lambda v: round(100 * (v >= 6).mean(), 1)).to_string())

# figure: MMI vs epicentral distance by depth class, M 6-7
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
col = {"<=35 km": "#1B3A5C", "35-70 km": "#8c6d31", ">70 km": "#9a3b3b"}
for ax, (lo, hi) in zip(axs, ((6.0, 6.5), (6.5, 7.0))):
    g = S[S.mag.between(lo, hi - 1e-9) & (S.d <= 300)]
    for k, x in g.groupby("kh", observed=True):
        bins = pd.cut(x.d, np.arange(0, 301, 20))
        m = x.groupby(bins, observed=True).mmi_mean.median()
        ax.plot([iv.mid for iv in m.index], m.values, "o-", ms=3, color=col[str(k)], label=f"kedalaman {k}")
    ax.axhline(6, color="#777", lw=0.7, ls="--")
    ax.axhline(5, color="#bbb", lw=0.7, ls=":")
    ax.set_title(f"M {lo}–{hi}")
    ax.set_xlabel("Jarak episentral ke titik desa (km)")
axs[0].set_ylabel("MMI satuan (median ShakeMap)")
axs[0].legend(frameon=False, fontsize=7)
for a in axs:
    a.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(K.FIG / "p34_mmi_jarak_kedalaman.pdf")
fig.savefig(K.FIG / "p34_mmi_jarak_kedalaman.png", dpi=150)
log.info("# done")

# (1b) coverage by magnitude class (epicentral) for the radius choice
S["km"] = pd.cut(S.mag, [4.5, 6.0, 6.5, 7.0, 7.5, 8.0, 9.5], right=False,
                 labels=["<6", "6-6,5", "6,5-7", "7-7,5", "7,5-8", ">=8"])
rows = []
for k, g in S.groupby("km", observed=True):
    for thr in (6.0, 5.0):
        hit = g.mmi_mean >= thr
        if hit.sum() == 0:
            continue
        q = g.loc[hit, "d"].quantile([.5, .9, .95]).to_numpy()
        rec = dict(kelas_m=str(k), ambang=f"MMI>={int(thr)}", n_gempa=g.loc[hit, "event_id"].nunique(),
                   n_pasangan=int(hit.sum()), r50=q[0], r90=q[1], r95=q[2])
        for R in (25, 50, 75, 100, 150, 200):
            rec[f"cakupan_{R}"] = float((g.loc[hit, "d"] <= R).mean())
        rows.append(rec)
CM = pd.DataFrame(rows)
CM.to_csv(K.TAB / "p34_cakupan_per_magnitudo.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("coverage by magnitude class (epicentral):\n" + CM.round(3).to_string(index=False))
top = S[S.mmi_mean >= 6].groupby("event_id").size().sort_values(ascending=False).head(6)
log.info("quakes with most unit pairs at >= VI:\n" + Q.set_index("event_id").loc[top.index, ["mag", "depth_km"]]
         .assign(n_vi=top, r6=S[S.mmi_mean >= 6].groupby("event_id").d.max().loc[top.index].round(0)).to_string())
sub = S[S.mag < 8.0]
hit = sub.mmi_mean >= 6
log.info(f"excluding M >= 8: >= VI pairs {int(hit.sum()):,}; r50 {sub.loc[hit, 'd'].median():.1f}, r90 "
         f"{sub.loc[hit, 'd'].quantile(.9):.1f}, r95 {sub.loc[hit, 'd'].quantile(.95):.1f}; coverage 50 km "
         f"{(sub.loc[hit, 'd'] <= 50).mean():.3f}, 100 km {(sub.loc[hit, 'd'] <= 100).mean():.3f}")
hit5 = sub.mmi_mean >= 5
log.info(f"excluding M >= 8: >= V pairs {int(hit5.sum()):,}; r50 {sub.loc[hit5, 'd'].median():.1f}, r90 "
         f"{sub.loc[hit5, 'd'].quantile(.9):.1f}; coverage 50 km {(sub.loc[hit5, 'd'] <= 50).mean():.3f}, "
         f"100 km {(sub.loc[hit5, 'd'] <= 100).mean():.3f}")
log.info("# done (by magnitude)")
