"""
d18_diagnostik_jel_v3.py  (v2_fable, deviation D7, exploratory; logged before the run)
------------------------
Diagnostics recommended by Baker, Callaway, Cunningham, Goodman-Bacon & Sant'Anna (2026, JEL 64(2)):
  (a) uniform (sup-t) bands for the L1 and L3 event studies, from the frozen b and jackknife V
      (d02_honestdid_bV_v3.csv); critical values by simulation (10^6 draws, seed 20261111), normal and multivariate
      t with E-1 degrees of freedom;
  (b) normalized differences T - C in CHANGES of covariates from the wave before the pre-wave to the pre-wave, on
      the L1 episodes, units passing the PAP v3 §7 lead rule; per episode and equal-weight mean;
  (c) Bilinski-Hatfield equivalence bounds theta* = |b| + t_{0.95,E-1} SE for pre-period coefficients;
  (e) episodic l = 0 vs l = +1 on the same five episodes, CV3 for both and for their difference;
  and exports the per-episode two-wave panel with 2005 covariates for DR-DiD (d19_drdid_v3.do).
Output: 5. output/tables/d18_*_v3.csv, 4. cleandata/d18_drdid_input_v3.dta; log 2. log/d18_diagnostik_jel_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d18_diagnostik_jel_v3")
rng = np.random.default_rng(20261111)
NDRAW = 1_000_000
W, ENUM, WS = K.WAVES, K.ENUM_START, K.WIN_START
MAIN_EP = [64, 84, 121, 128, 129, 148, 149]

# ── (a) uniform bands ────────────────────────────────────────────────────────────────────────────────────
F = pd.read_csv(K.TAB / "d02_honestdid_bV_v3.csv")
tmap = {"lead_m4": -4, "lead_m3": -3, "lead_m2": -2, "tau": 0}
rows = []
for h, d in F.groupby("himpunan"):
    d = d.sort_values("urut")
    k = len(d); E = int(d.n_episode.iloc[0]); df = E - 1
    V = d[[f"V_{j}" for j in range(1, k + 1)]].to_numpy(float); V = (V + V.T) / 2
    b = d.b.to_numpy(); se = np.sqrt(np.diag(V))
    Rm = V / np.outer(se, se)
    Lc = np.linalg.cholesky(Rm + 1e-12 * np.eye(k))
    Z = rng.standard_normal((NDRAW, k)) @ Lc.T
    c_norm = float(np.quantile(np.abs(Z).max(1), 0.95))
    Wchi = rng.chisquare(df, NDRAW) / df
    c_t = float(np.quantile((np.abs(Z) / np.sqrt(Wchi)[:, None]).max(1), 0.95))
    c_pt = float(stats.t.ppf(0.975, df))
    for i, r in enumerate(d.itertuples()):
        rows.append(dict(himpunan=h, t=tmap[r.koef], E=E, b_pp=100 * b[i], se_pp=100 * se[i],
                         titik_lo=100 * (b[i] - c_pt * se[i]), titik_hi=100 * (b[i] + c_pt * se[i]),
                         seragam_t_lo=100 * (b[i] - c_t * se[i]), seragam_t_hi=100 * (b[i] + c_t * se[i]),
                         seragam_normal_lo=100 * (b[i] - c_norm * se[i]), seragam_normal_hi=100 * (b[i] + c_norm * se[i]),
                         c_titik=c_pt, c_seragam_t=c_t, c_seragam_normal=c_norm))
A = pd.DataFrame(rows)
A.to_csv(K.TAB / "d18_pita_seragam_v3.csv", index=False)
log.info("(a) uniform bands (pp):\n" + A.round(3).to_string(index=False))

# ── data for (b), (e), DR export ──────────────────────────────────────────────────────────────────────────
P = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet")
SE_ = pd.read_parquet(K.CLEAN / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "band", "keep_act", "samep"])
EPT = pd.read_csv(K.TAB / "D1_tabel_episode_v3.csv").set_index("ep")
SH = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet")


def wide(col: str) -> pd.DataFrame:
    return P.pivot(index="unit_id", columns="wave", values=col).reindex(columns=W)


def clean(ids: pd.Index, own: int, lo, hi) -> pd.Index:
    s = SH[(SH.ep != own) & (SH.mmi >= K.MMI_CONTAM) & (SH.date >= lo) & (SH.date < hi)]
    return ids[~ids.isin(set(s.unit_id))]


def ndiff(t: pd.Series, c: pd.Series) -> float:
    t, c = t.dropna(), c.dropna()
    s = np.sqrt((t.var(ddof=1) + c.var(ddof=1)) / 2)
    return float((t.mean() - c.mean()) / s) if s > 0 else np.nan


# ── (b) balance in pre-period changes (L1 episodes, lead k = -2 rule) ─────────────────────────────────────
XV = {"conf_any": "perkelahian massal", "crime_theft": "pencurian", "crime_assault": "penganiayaan",
      "fac_pusk": "puskesmas", "fac_market": "pasar", "multi_ethnic": "multietnis", "agri_main": "pertanian"}
WX = {v: wide(v) for v in XV}
rows = []
for e in MAIN_EP:
    pre = int(EPT.loc[e, "pra"]); ip = K.WIDX[pre]
    if ip < 1:
        continue
    wl = W[ip - 1]
    d = SE_[(SE_.ep == e) & SE_.keep_act & SE_.samep]
    lo = WS[wl] - pd.DateOffset(months=K.CONTAM_MONTHS)
    T = clean(pd.Index(d[d.band == "T"].unit_id), e, lo, ENUM[pre])
    C = clean(pd.Index(d[d.band == "C"].unit_id), e, lo, ENUM[pre])
    for v, nm in XV.items():
        dx = WX[v][pre] - WX[v][wl]
        rows.append(dict(ep=e, label=K.EPISODE_LABEL[e], variabel=nm, gelombang=f"{wl}->{pre}",
                         nT=int(dx.reindex(T).notna().sum()), nC=int(dx.reindex(C).notna().sum()),
                         rata_T=dx.reindex(T).mean(), rata_C=dx.reindex(C).mean(),
                         nd=ndiff(dx.reindex(T), dx.reindex(C))))
B = pd.DataFrame(rows)
B.to_csv(K.TAB / "d18_keseimbangan_perubahan_per_episode_v3.csv", index=False)
BS = B.groupby("variabel", sort=False).agg(E=("ep", "nunique"), nd_rata=("nd", "mean"), nd_min=("nd", "min"),
                                             nd_maks=("nd", "max"),
                                             episode_abs_lebih_025=("nd", lambda s: int((s.abs() > 0.25).sum())))
BS.to_csv(K.TAB / "d18_keseimbangan_perubahan_v3.csv")
log.info("(b) normalized differences in pre-period changes, per episode:\n" + B.round(3).to_string(index=False))
log.info("(b) summary:\n" + BS.round(3).to_string())

# ── (c) Bilinski-Hatfield equivalence bounds ──────────────────────────────────────────────────────────────
I17 = pd.read_csv(K.TAB / "d17_input_pretrends_v3.csv")
rows = []
for h in ("L1", "L3"):
    d = A[(A.himpunan == h) & (A.t < 0)]
    df = int(d.E.iloc[0]) - 1
    for r in d.itertuples():
        rows.append(dict(koefisien=f"{h} lead t={r.t}", b_pp=r.b_pp, se_pp=r.se_pp, df=df,
                         theta_star_pp=abs(r.b_pp) + stats.t.ppf(0.95, df) * r.se_pp))
for s, nm in (("AB7_C1", "D5 menyerap VII, provinsi"), ("AB7_C5", "D5 menyerap VII, provinsi x luaran F-1")):
    d = I17[(I17.set == s) & (I17.t == -2)].iloc[0]
    k = int((I17.set == s).sum())
    V = I17[I17.set == s][[f"V{j}" for j in range(1, k + 1)]].to_numpy()
    se = np.sqrt(np.diag(V))[list(I17[I17.set == s].t).index(-2)]
    rows.append(dict(koefisien=f"{nm}, plasebo t=-2", b_pp=100 * d.b, se_pp=100 * se, df=6,
                     theta_star_pp=100 * abs(d.b) + stats.t.ppf(0.95, 6) * 100 * se))
C_ = pd.DataFrame(rows)
C_.to_csv(K.TAB / "d18_ekuivalensi_v3.csv", index=False)
log.info("(c) equivalence bounds (pp; non-inferiority of parallel pre-trends is established only for violations "
         "larger than theta*):\n" + C_.round(3).to_string(index=False))

# ── (e) episodic l = 0 vs l = +1 on the same episodes ────────────────────────────────────────────────────
EP = pd.read_csv(K.TAB / "d10_episodik_per_episode_v3.csv")
e1 = sorted(EP[EP.k == 1].ep)
b0 = EP[(EP.k == 0) & EP.ep.isin(e1)].set_index("ep").beta.reindex(e1).to_numpy()
b1 = EP[EP.k == 1].set_index("ep").beta.reindex(e1).to_numpy()


def cv3(v):
    E = len(v); loo = np.array([np.delete(v, i).mean() for i in range(E)])
    return v.mean(), np.sqrt((E - 1) / E * ((loo - loo.mean()) ** 2).sum())


rows = []
tq = stats.t.ppf(0.975, len(e1) - 1)
for nm, v in (("l=0 (lima episode)", b0), ("l=+1 (lima episode)", b1), ("selisih l=+1 - l=0", b1 - b0)):
    m, s = cv3(v)
    rows.append(dict(besaran=nm, E=len(v), estimasi_pp=100 * m, se_cv3_pp=100 * s, ci_lo=100 * (m - tq * s),
                     ci_hi=100 * (m + tq * s)))
EB = pd.DataFrame(rows)
EB.to_csv(K.TAB / "d18_episodik_seimbang_v3.csv", index=False)
log.info(f"(e) episodes {e1}:\n" + EB.round(3).to_string(index=False))

# ── export for DR-DiD ─────────────────────────────────────────────────────────────────────────────────────
XC = {"coastal": "pesisir", "agri_main": "pertanian", "multi_ethnic": "multietnis", "st_kel": "kelurahan",
      "urban": "perkotaan", "fac_pusk": "puskesmas", "fac_market": "pasar", "fac_sd_n": "jumlah_sd"}
X05 = P[P.wave == 2005].set_index("unit_id")[list(XC) + ["pop"]].rename(columns=XC)
X05["log_penduduk"] = np.log(X05.pop("pop").where(lambda s: s > 0))
AT = pd.read_parquet(K.CLEAN / "d01_satuan_atribut_v3.parquet", columns=["unit_id", "krb_high"]).set_index("unit_id")
Y = wide("conf_any")
out = []
for e in MAIN_EP:
    pre, post = int(EPT.loc[e, "pra"]), int(EPT.loc[e, "sesudah"])
    d = SE_[(SE_.ep == e) & SE_.keep_act & SE_.samep & SE_.band.isin(["T", "C"])].set_index("unit_id")
    dy = (Y.loc[d.index, post] - Y.loc[d.index, pre]).dropna()
    u = dy.index
    base = pd.DataFrame({"ep": e, "unit_id": u, "D": (d.loc[u, "band"] == "T").astype(int).to_numpy(),
                         "y_pra": Y.loc[u, pre].to_numpy(), "y_sesudah": Y.loc[u, post].to_numpy()})
    base = base.join(X05, on="unit_id").join(AT, on="unit_id")
    out.append(base)
DR = pd.concat(out, ignore_index=True)
DR["uid"] = pd.factorize(DR.unit_id.astype(str) + "_" + DR.ep.astype(str))[0] + 1
tau_chk = DR.assign(dy=DR.y_sesudah - DR.y_pra).groupby(["ep", "D"]).dy.mean().unstack()
tau_chk = (tau_chk[1] - tau_chk[0]).mean()
assert abs(100 * tau_chk - (-0.2307)) < 0.005, f"DR input does not reproduce tau: {100 * tau_chk}"
xcols = list(XC.values()) + ["log_penduduk"]
DR["x_lengkap"] = DR[xcols].notna().all(1).astype(int)
log.info(f"DR input: {len(DR)} unit-episodes, tau on it = {100 * tau_chk:.4f} pp (reproduces PAP); complete 2005 "
         f"covariates: {int(DR.x_lengkap.sum())}; by episode and arm:\n"
         + DR.groupby(["ep", "D"]).x_lengkap.agg(["size", "sum"]).to_string())
DR.drop(columns=["unit_id"]).to_stata(K.CLEAN / "d18_drdid_input_v3.dta", write_index=False, version=118)
log.info("# done")
