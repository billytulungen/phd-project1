"""
d13_kisi_spesifikasi_v3.py  (v2_fable, deviation D4, exploratory; grid and reading rule logged before the run)
--------------------------
Specification grid for the earthquake -> mass-fight question, every cell reported:
  staggered / switching cells: exposure {FE first exposure, AB absorbing, NA non-absorbing} x treated threshold
    {>= VI, >= VII, >= VIII} x comparison {same province, national} x horizon {l = 0, 1}; placebos 1, 2.
    Estimator: did_multiplegt_dyn DID_l re-implemented in d13_dcdh.py (validated to 1e-7 pp against Stata, d11).
  episodic cells: the seven PAP v3 episodes, T >= VII or >= VIII vs C = IV-V same province, weights {equal, n_T},
    horizon {0, +1}, lead -2.
Inference: leave-one-earthquake-out jackknife (drop every treated unit whose defining shock is that earthquake), CV3,
t(E* - 1), E* = earthquakes contributing >= 20 treated units (min 2). Pre-trend: joint test of placebos 1-2 with the
jackknife covariance, F(q, E* - 1) with W/q; pre-trend MDE = (t_.975 + t_.80) x SE(placebo 1).
Reading rule (log_deviasi_v3, D4): a cell is evidence of a causal effect only if (i) pre-trend p > 0.10,
(ii) pre-trend MDE <= |effect|, (iii) effect CI excludes 0 after BH q = 0.10 over all effect cells, (iv) the effect
keeps its sign in every leave-one-earthquake-out estimate.

Exposure timing as in d10 (each shock placed against the PODES enumeration start dates), with two corrections found
in the code check of 13 Nov (log_deviasi_v3, D4): NA drops every unit with an ambiguous-timing shock at or above the
threshold (d10 only blanked the ambiguous wave, so Nias 2005 villages re-entered as controls from 2008), and FE now
sees VI-band shocks in the 61 days after the 2005 enumeration start (d10 ignored them; 3 units).
Output: 5. output/tables/d13_kisi_v3.csv, d13_kisi_jackknife_v3.csv; log 2. log/d13_kisi_spesifikasi_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d13_dcdh import dcdh  # noqa: E402

import logging  # noqa: E402
# the log file is opened only when d13 runs itself; importing modules (d14, d17) must not overwrite it
log = K.get_log("d13_kisi_spesifikasi_v3") if __name__ == "__main__" else logging.getLogger("d13_impor")
AMBIG = pd.Timedelta(days=61)
ENUM, WS, W, NW = K.ENUM_START, K.WIN_START, K.WAVES, K.NW
MPD = K.DAYS_PER_MONTH
MIN_EP_UNITS = 20
THRESHOLDS = {"VI": 6.0, "VII": 7.0, "VIII": 8.0}


def wave_seeing(dates) -> np.ndarray:
    """0-based index of the first wave whose enumeration starts strictly after each date (NW if none)"""
    return np.searchsorted(ENUM.to_numpy(), pd.to_datetime(pd.Series(dates)).to_numpy(), side="right")


# ── data ─────────────────────────────────────────────────────────────────────────────────────────────────────
A = pd.read_parquet(K.CLEAN / "d01_satuan_atribut_v3.parquet", columns=["unit_id", "adm1", "geo_src"])
A = A[(A.geo_src != "none") & ~A.adm1.isin(K.PROV_EXCLUDED)].reset_index(drop=True)
units = A.unit_id.to_numpy()
uidx = pd.Index(units)
prov = pd.factorize(A.adm1)[0]
P = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet", columns=["unit_id", "wave", "conf_any"])
Y0 = P.pivot(index="unit_id", columns="wave", values="conf_any").reindex(index=units, columns=W).to_numpy(float)
log.info(f"units {len(units)}; outcome array {Y0.shape}")

SH = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet")
EPI = pd.read_parquet(K.CLEAN / "c11_episode_CAS26.parquet", columns=["ep", "start", "end"])
SH = SH.merge(EPI, on="ep", how="left", validate="many_to_one")
SH = SH[SH.unit_id.isin(units)].copy()
assert (SH.start <= SH.date).all() and (SH.date <= SH.end).all()
SH["g"] = wave_seeing(SH.date)
en = ENUM.to_numpy()
dmin = np.full(len(SH), np.inf)
for c in ("start", "date", "end"):
    dmin = np.minimum(dmin, np.abs(SH[c].to_numpy()[:, None] - en[None, :]).min(1) / np.timedelta64(1, "D"))
SH["ambig"] = (dmin <= AMBIG.days) | (wave_seeing(SH.start) != SH.g) | (wave_seeing(SH.end) != SH.g)
gi = np.clip(SH.g.to_numpy(), 0, NW - 1)
SH["straddle"] = (SH.g < NW) & (SH.end.to_numpy() >= WS.to_numpy()[gi])
SH["g_lo"] = np.where(SH.ambig, wave_seeing(SH.start - AMBIG), wave_seeing(SH.start))
SH["u"] = uidx.get_indexer(SH.unit_id)
SH = SH.sort_values(["u", "date"])
PRE_LO, PRE_HI = pd.Timestamp("2001-04-01"), ENUM[2005] + AMBIG


def build(design: str, thr: float):
    """returns Y (outcome with censoring/drops), D (treatment path), ep_def (defining earthquake per unit, 0 = none)"""
    n = len(units)
    Y = Y0.copy()
    D = np.zeros((n, NW), int)
    ep_def = np.zeros(n, int)
    hit = SH.mmi >= thr
    pre = set(SH[hit & (SH.end >= PRE_LO) & (SH.start <= PRE_HI)].u)
    drop = np.zeros(n, bool)
    if design in ("FE", "AB"):
        drop[list(pre)] = True
        S = SH[(SH.start > ENUM[2005]) & (SH.g < NW)]
        if design == "AB":
            S = S[S.mmi >= thr]
        for u, d in S.groupby("u", sort=False):
            f = d.iloc[0]
            if f.ambig or f.straddle:                         # defining / first shock with unclear timing: drop
                drop[u] = True
                continue
            if f.mmi >= thr:
                D[u, int(f.g):] = 1
                ep_def[u] = int(f.ep)
                if design == "FE":
                    later = d[d.g > f.g]
                    if len(later):
                        Y[u, int(later.iloc[0].g_lo):] = np.nan
            else:                                             # FE: first shaking below threshold -> censored
                Y[u, int(f.g):] = np.nan
    else:                                                     # NA
        S = SH[hit & (SH.g < NW)]
        S = S[~((S.g == 0) & (S.date < ENUM[2005] - pd.DateOffset(years=3)))]
        drop[list(set(S[S.ambig].u) | pre)] = True            # whole unit out: ambiguous shock or pre-panel shaking
        for r in S[~S.ambig].itertuples():
            D[r.u, int(r.g)] = 1
        first_on = S[~S.ambig & (S.g >= 1)].groupby("u").ep.first()
        ep_def[first_on.index.to_numpy()] = first_on.to_numpy()
    Y[drop] = np.nan
    D[drop] = 0
    ep_def[drop] = 0
    return Y, D, ep_def


def jackknife(Y, D, cell, ep_def, L=2, P=2):
    """full-sample dCdH and leave-one-earthquake-out replicates over earthquakes with any switcher"""
    full = dcdh(Y, D, cell, L=L, P=P)
    D1 = D[:, 0]
    sw = (D1 == 0) & (D != D1[:, None]).any(1)
    eps = np.unique(ep_def[sw & (ep_def > 0)])
    reps = {}
    for e in eps:
        keep = ep_def != e
        reps[int(e)] = dcdh(Y[keep], D[keep], cell[keep], L=L, P=P)
    # earthquakes contributing >= MIN_EP_UNITS switchers with an observed first-period change
    F = np.where((D != D1[:, None]).any(1), (D != D1[:, None]).argmax(1), 99)
    obs = np.array([np.isfinite(Y[i, F[i]]) and np.isfinite(Y[i, F[i] - 1]) if sw[i] and F[i] >= 1 else False
                    for i in range(len(Y))])
    cnt = pd.Series(ep_def[sw & obs]).value_counts()
    E_star = max(int((cnt >= MIN_EP_UNITS).sum()), 2)
    return full, reps, E_star, cnt.to_dict()


def cv3_se(vals: np.ndarray) -> float:
    E = len(vals)
    return float(np.sqrt((E - 1) / E * ((vals - vals.mean()) ** 2).sum())) if E >= 2 else np.nan


def ringkas_sel(full: dict, reps: dict, E_star: int, cnt: dict, meta: dict) -> list[dict]:
    """one row per horizon (l = 0, 1) for a staggered / switching cell. CV3 SE per estimand over the earthquakes
    that contribute to it (replicate != full estimate); t(E* - 1); joint placebo test with the jackknife covariance
    over earthquakes contributing to both placebos."""
    df = max(E_star - 1, 1)
    keys = ["Effect_1", "Effect_2", "Placebo_1", "Placebo_2"]
    R = pd.DataFrame({e: {k: r[k] for k in keys} for e, r in reps.items()}).T.astype(float)
    for k in keys:
        R.loc[(R[k] - full[k]).abs() <= 1e-8, k] = np.nan   # non-contributing earthquake
    pk = [k for k in ("Placebo_1", "Placebo_2") if np.isfinite(full[k]) and R[k].notna().sum() >= 2]
    if len(pk) == 2 and len(R[pk].dropna()) < 3:
        pk = pk[:1]
    p_pre = np.nan
    if pk:
        p = np.array([full[k] for k in pk])
        Rm = R[pk].dropna().to_numpy(float)
        dev = Rm - Rm.mean(0)
        V = (len(Rm) - 1) / len(Rm) * dev.T @ dev
        Wst = float(p @ np.linalg.pinv(V) @ p)
        p_pre = float(1 - stats.f.cdf(Wst / len(pk), len(pk), df))
    se_p1 = cv3_se(R["Placebo_1"].dropna().to_numpy(float))
    tq, tp = stats.t.ppf(0.975, df), stats.t.ppf(0.80, df)
    out = []
    for l, k in ((0, "Effect_1"), (1, "Effect_2")):
        v = R[k].dropna().to_numpy(float)
        se = cv3_se(v); b = full[k]
        out.append(dict(**meta, horizon=l,
                        efek_pp=100 * b, se_cv3_pp=100 * se, ci_lo=100 * (b - tq * se), ci_hi=100 * (b + tq * se),
                        p_efek=float(2 * (1 - stats.t.cdf(abs(b / se), df))) if se > 0 else np.nan,
                        plasebo1_pp=100 * full["Placebo_1"], plasebo2_pp=100 * full["Placebo_2"],
                        se_plasebo1_pp=100 * se_p1, p_pratren=p_pre, mde_pratren_pp=100 * (tq + tp) * se_p1,
                        tanda_stabil=bool(len(v) > 0 and np.all(np.sign(v) == np.sign(b))),
                        loo_min_pp=100 * v.min() if len(v) else np.nan, loo_max_pp=100 * v.max() if len(v) else np.nan,
                        n_switcher=full[f"N_{k}"], E_kontribusi=len(v), E_star=E_star,
                        satuan_per_gempa=str({int(a): int(c) for a, c in cnt.items()})))
    return out


def main() -> None:
    rows, jrows = [], []
    for design in ("FE", "AB", "NA"):
        for tn, thr in THRESHOLDS.items():
            Y, D, ep_def = build(design, thr)
            for comp in ("provinsi", "nasional"):
                cell = prov if comp == "provinsi" else np.zeros(len(units), int)
                full, reps, E_star, cnt = jackknife(Y, D, cell, ep_def)
                for e, r in reps.items():
                    jrows.append(dict(definisi=design, ambang=tn, pembanding=comp, gempa_dibuang=e,
                                      **{k: 100 * r[k] for k in ("Effect_1", "Effect_2", "Placebo_1", "Placebo_2")}))
                rows += ringkas_sel(full, reps, E_star, cnt, dict(kisi="bertahap", definisi=design, ambang=tn,
                                                                    pembanding=comp, bobot="satuan"))
                log.info(f"{design} {tn} {comp}: eff1 {100 * full['Effect_1']:.2f} eff2 {100 * full['Effect_2']:.2f} "
                         f"pl1 {100 * full['Placebo_1']:.2f} pl2 {100 * full['Placebo_2']:.2f} E*={E_star} "
                         f"N={full['N_Effect_1']}")

    # ── episodic grid ──────────────────────────────────────────────────────────────────────────────────────────
    SE_ = pd.read_parquet(K.CLEAN / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "band", "mmi", "keep_act",
                                                                             "samep"])
    EPT = pd.read_csv(K.TAB / "D1_tabel_episode_v3.csv").set_index("ep")
    Ydf = pd.DataFrame(Y0, index=units, columns=W)
    SHall = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet")
    MAIN_EP = [64, 84, 121, 128, 129, 148, 149]


    def clean(ids: pd.Index, own: int, lo, hi) -> np.ndarray:
        s = SHall[(SHall.ep != own) & (SHall.mmi >= K.MMI_CONTAM) & (SHall.date >= lo) & (SHall.date < hi)]
        return ~ids.isin(set(s.unit_id))


    for tn, thr in (("VII", 7.0), ("VIII", 8.0)):
        per = []
        for e in MAIN_EP:
            pre = int(EPT.loc[e, "pra"]); ip = K.WIDX[pre]
            d = SE_[(SE_.ep == e) & SE_.keep_act & SE_.samep]
            T = pd.Index(d[(d.band == "T") & (d.mmi >= thr)].unit_id).intersection(units)
            C = pd.Index(d[d.band == "C"].unit_id).intersection(units)
            for k in (-2, 0, 1):
                iw = ip + 1 + k
                if iw < 0 or iw >= NW or (k < 0 and iw >= ip):
                    continue
                wk = W[iw]
                if k == 1:
                    lo, hi = WS[pre] - pd.DateOffset(months=K.CONTAM_MONTHS), ENUM[wk]
                elif k < 0:
                    lo, hi = WS[wk] - pd.DateOffset(months=K.CONTAM_MONTHS), ENUM[pre]
                if k != 0:
                    Tu, Cu = T[clean(T, e, lo, hi)], C[clean(C, e, lo, hi)]
                else:
                    Tu, Cu = T, C
                dT = (Ydf.loc[Tu, wk] - Ydf.loc[Tu, pre]).dropna()
                dC = (Ydf.loc[Cu, wk] - Ydf.loc[Cu, pre]).dropna()
                if len(dT) and len(dC):
                    per.append(dict(ep=e, k=k, nT=len(dT), beta=dT.mean() - dC.mean()))
        PE = pd.DataFrame(per)
        ok_eps = PE[(PE.k == 0) & (PE.nT >= K.MIN_T)].ep.tolist()            # PAP rule 4 (>= 10 T) at this threshold
        PE = PE[PE.ep.isin(ok_eps)]
        for wn in ("sama", "n_T"):
            res = {}
            for k in (-2, 0, 1):
                dk = PE[PE.k == k]
                if len(dk) < 3:
                    continue
                w = np.ones(len(dk)) if wn == "sama" else dk.nT.to_numpy(float)
                v = dk.beta.to_numpy()
                est = np.average(v, weights=w)
                loo = np.array([np.average(np.delete(v, i), weights=np.delete(w, i)) for i in range(len(v))])
                se = cv3_se(loo)
                res[k] = (est, se, len(v), loo)
            for l in (0, 1):
                if l not in res:
                    continue
                est, se, E, loo = res[l]
                df = E - 1
                tq, tp = stats.t.ppf(0.975, df), stats.t.ppf(0.80, df)
                pl = res.get(-2)
                rows.append(dict(
                    kisi="episodik", definisi="EP", ambang=tn, pembanding="provinsi", bobot=wn, horizon=l,
                    efek_pp=100 * est, se_cv3_pp=100 * se, ci_lo=100 * (est - tq * se), ci_hi=100 * (est + tq * se),
                    p_efek=float(2 * (1 - stats.t.cdf(abs(est / se), df))),
                    plasebo1_pp=100 * pl[0] if pl else np.nan, plasebo2_pp=np.nan,
                    se_plasebo1_pp=100 * pl[1] if pl else np.nan,
                    p_pratren=float(2 * (1 - stats.t.cdf(abs(pl[0] / pl[1]), pl[2] - 1))) if pl else np.nan,
                    mde_pratren_pp=100 * (stats.t.ppf(0.975, pl[2] - 1) + stats.t.ppf(0.80, pl[2] - 1)) * pl[1]
                    if pl else np.nan,
                    tanda_stabil=bool(np.all(np.sign(loo) == np.sign(est))), loo_min_pp=100 * loo.min(),
                    loo_max_pp=100 * loo.max(), n_switcher=int(PE[PE.k == l].nT.sum()), E_kontribusi=E, E_star=E,
                    satuan_per_gempa=str(dict(zip(PE[PE.k == l].ep, PE[PE.k == l].nT)))))
        log.info(f"EP {tn}: episodes {ok_eps}")

    G = pd.DataFrame(rows)
    # BH over all effect cells (q = 0.10)
    pv = G.p_efek.to_numpy()
    order = np.argsort(pv)
    m = np.isfinite(pv).sum()
    bh = np.full(len(pv), np.nan)
    ranked = pv[order]
    adj = np.minimum.accumulate((ranked * m / np.arange(1, len(pv) + 1))[::-1])[::-1]
    bh[order] = np.minimum(adj, 1)
    G["p_bh"] = bh
    G["lolos_i_pratren"] = G.p_pratren > 0.10
    G["lolos_ii_daya"] = G.mde_pratren_pp <= G.efek_pp.abs()
    G["lolos_iii_bh"] = G.p_bh < 0.10
    G["lolos_iv_tanda"] = G.tanda_stabil
    G["bukti_kausal"] = G[["lolos_i_pratren", "lolos_ii_daya", "lolos_iii_bh", "lolos_iv_tanda"]].all(1)
    G.to_csv(K.TAB / "d13_kisi_v3.csv", index=False)
    pd.DataFrame(jrows).to_csv(K.TAB / "d13_kisi_jackknife_v3.csv", index=False)
    pd.set_option("display.width", 260)
    show = ["kisi", "definisi", "ambang", "pembanding", "bobot", "horizon", "efek_pp", "ci_lo", "ci_hi", "p_efek", "p_bh",
            "plasebo1_pp", "p_pratren", "mde_pratren_pp", "tanda_stabil", "E_star", "n_switcher", "bukti_kausal"]
    log.info("grid:\n" + G[show].round(3).to_string(index=False))
    log.info(f"cells: {len(G)}; nominal p < 0.05: {(G.p_efek < 0.05).sum()}; BH q < 0.10: {(G.p_bh < 0.10).sum()}; "
             f"pre-trend p > 0.10: {G.lolos_i_pratren.sum()}; all four conditions: {G.bukti_kausal.sum()}")
    log.info("# done")


if __name__ == "__main__":
    main()
