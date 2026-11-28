"""
c10_eksplorasi_wasit.py  (v2_fable, Stage F: revision after the referee report E_referee_WD.md)
-----------------------------------------------------------------------------------------------
EXPLORATORY analyses outside PAP v2, each logged in quality_reports/log_deviasi_v2.md (2026-11-12 00:38) BEFORE
this script was first run. tau (PAP eq. 2, frozen RI) stays the primary estimand; nothing here replaces it.

  1. Per-episode leads (k = -5..-2) and k = 0 with unit-level Neyman SEs, group levels by wave, and the same
     contrast in every eligible placebo pair of the episode, marked before/after the quake.
  2. Reversal slope of pre-period T-C level gaps: placebo-cell contrast on the cell's pre gap (episode FE,
     weights 1/cells per episode, episode jackknife), three variants; plus the cross-episode actual-pair slope.
  3. Placebo-in-time inference with placebo pairs restricted to pairs entirely BEFORE each episode's quake
     (full enumeration), and uncentred intervals for the frozen result.
  4. Upper bound on increases as % of the 3.57 baseline under each inference procedure already in c02/c04;
     pre-trend power re-expressed against the 3.57 baseline; unit counts of the VI expansion row.

The frozen module c02_estimasi.py is imported, not edited: its sample builder, pair object, placebo eligibility
and Fisher function are reused so that every number here is computed by the frozen code paths. K.get_log is
redirected so that importing c02 does not overwrite the frozen log 2. log/c02_estimasi.log.

Input:  v2_fable/4. cleandata/c01_*.parquet, c02_ri_undian.parquet; 5. output/tables/c02_*.csv, c04_boottest.csv
Output: 5. output/tables/c10_lead_per_episode.csv, c10_level_per_gelombang.csv, c10_sel_plasebo.csv,
        c10_kemiringan_pembalikan.csv, c10_ri_varian.csv, c10_batas_inferensi.csv; log 2. log/c10_eksplorasi_wasit.log
Aggregates only: no village code or unit id leaves the script.
"""
from __future__ import annotations

import itertools
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import c00_konfig as K  # noqa: E402

_get_log = K.get_log
log = _get_log("c10_eksplorasi_wasit")
K.get_log = lambda name: log            # c02 calls K.get_log at import: keep its frozen log file untouched
sys.argv = [sys.argv[0], "--mode", "aktual"]
import c02_estimasi as M  # noqa: E402

K.get_log = _get_log
assert K.pap_beku(), "PAP v2 hash mismatch"
NAME = {64: "Yogyakarta 2006", 84: "West Sumatra 2009", 121: "Pidie Jaya 2016", 128: "Lombok 2018",
        129: "Palu 2018", 148: "Cianjur 2022", 149: "Maluku 2023"}


def neyman(v: np.ndarray, a: np.ndarray, b: np.ndarray):
    """Difference in means of v between rows a and b with the unit-level Neyman SE."""
    x, y = v[a & ~np.isnan(v)], v[b & ~np.isnan(v)]
    if len(x) < 2 or len(y) < 2:
        return np.nan, np.nan, len(x), len(y)
    return x.mean() - y.mean(), np.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)), len(x), len(y)


def fisher_all(est: float, ri: np.ndarray) -> dict:
    """Centred (frozen definition) and the two uncentred variants logged in log_deviasi_v2.md."""
    p, lo, hi, mu, sd = M.fisher(est, ri)
    q = float(np.quantile(np.abs(ri - mu), 0.95))
    q0 = float(np.quantile(np.abs(ri), 0.95))
    return dict(estimasi_pp=100 * est, rata_plasebo_pp=100 * mu, sd_plasebo_pp=100 * sd,
                n_nilai_unik=int(pd.Series(ri).round(10).nunique()), n_kombinasi=len(ri),
                p_terpusat=p, lo_terpusat_pp=100 * lo, hi_terpusat_pp=100 * hi,
                lo_u1_pp=100 * (est - q), hi_u1_pp=100 * (est + q),
                p_u2=float(np.mean(np.abs(ri) >= abs(est))), lo_u2_pp=100 * (est - q0), hi_u2_pp=100 * (est + q0))


def enumerasi(C: np.ndarray, el: list[list[int]], eps: list[int]) -> np.ndarray:
    """All combinations of eligible placebo pairs for the episodes in eps: equal-weight mean of C[j_e, e]."""
    vals = [C[el[e], e] for e in eps]
    assert all(len(v) > 0 and not np.isnan(v).any() for v in vals)
    return np.array([np.mean(c) for c in itertools.product(*vals)])


def kemiringan(c: np.ndarray, g: np.ndarray, e: np.ndarray, fe: bool) -> dict:
    """WLS slope of the cell contrast c on the cell pre gap g, weights 1/cells per episode, episode jackknife."""
    ue = np.unique(e)
    w = np.concatenate([np.full((e == k).sum(), 1.0 / (e == k).sum()) for k in ue])
    order = np.concatenate([np.flatnonzero(e == k) for k in ue])
    c, g, e = c[order], g[order], e[order]

    def fit(keep: np.ndarray) -> float:
        cc, gg, ww, ee = c[keep], g[keep], w[keep], e[keep]
        if fe:
            for k in np.unique(ee):
                m = ee == k
                cc = np.where(m, cc - cc[m].mean(), cc); gg = np.where(m, gg - gg[m].mean(), gg)
        else:
            cc = cc - np.average(cc, weights=ww); gg = gg - np.average(gg, weights=ww)
        return float(np.sum(ww * cc * gg) / np.sum(ww * gg * gg))
    b = fit(np.ones(len(c), bool))
    loo = np.array([fit(e != k) for k in ue])
    se = float(np.sqrt((len(ue) - 1) / len(ue) * np.sum((loo - loo.mean()) ** 2)))
    tq = stats.t.ppf(0.975, len(ue) - 1)
    return dict(kemiringan=b, se_jk=se, lo=b - tq * se, hi=b + tq * se, n_episode=len(ue), n_sel=len(c),
                loo_min=float(loo.min()), loo_max=float(loo.max()))


def main() -> None:
    K.check_crosswalk(log)
    S = M.bangun("c01_panel_satuan.parquet", "c01_satuan_episode.parquet", log)
    m = S.masks; T, Cs = m["T"], m["Cs"]
    utama = S.eps.utama.to_numpy()
    ME = [int(e) for e in np.flatnonzero(utama)]
    lab = {e: NAME[int(S.eps.ep.iloc[e])] for e in ME}
    j_act = S.j_act
    el = M.pasangan_layak(S, log)

    # ── actual pairs: frozen per-episode contrasts must be reproduced exactly ─────────────────────────────────
    p0 = M.Pasangan(S, j_act.copy(), allow_actual=True)
    dY0 = p0.delta("conf_any")
    tau_e = p0.kontras(dY0, T, Cs); tauA_e = p0.ancova(T, Cs)
    PE = pd.read_csv(K.TAB / "c02_per_episode.csv").set_index("ep")
    for e in ME:
        ep = int(S.eps.ep.iloc[e])
        assert abs(100 * tau_e[e] - PE.loc[ep, "tau_pp"]) < 1e-9, f"tau_e mismatch for {ep}"
        assert abs(100 * tauA_e[e] - PE.loc[ep, "tau_A_pp"]) < 1e-9, f"tau_A_e mismatch for {ep}"
    log.info("actual-pair tau_e and tau_A_e equal c02_per_episode.csv for all seven episodes")

    # ── 1. per-episode leads and levels ───────────────────────────────────────────────────────────────────────
    rows, lev = [], []
    pre0 = p0.pre("conf_any"); post0 = p0.post("conf_any")
    for e in ME:
        ie = (S.e == e) & p0.keep
        for k in (-5, -4, -3, -2):
            v = p0.lead("conf_any", k)
            b, se, nT, nC = neyman(v, ie & T, ie & Cs)
            w = j_act[e] + k + 1
            if w < 0 or np.isnan(b):
                continue
            ok = ~np.isnan(v)
            yw = p0.Yw("conf_any", np.full(len(v), w))
            rows.append(dict(episode=lab[e], k=k, gelombang=K.WAVES[w], kontras_pp=100 * b, se_neyman_pp=100 * se,
                             lo_pp=100 * (b - 1.96 * se), hi_pp=100 * (b + 1.96 * se), n_T=nT, n_C=nC,
                             c02_pp=PE.loc[int(S.eps.ep.iloc[e]), f"lead_m{-k}_pp"]))
            for g, A in (("T", T), ("C", Cs)):
                lev.append(dict(episode=lab[e], gelombang=K.WAVES[w], k=k, kelompok=g, n=int((ie & A & ok).sum()),
                                rata_pp=100 * yw[ie & A & ok].mean(), rata_pra_sampel_sama_pp=100 * pre0[ie & A & ok].mean()))
        b, se, nT, nC = neyman(dY0, ie & T, ie & Cs)
        rows.append(dict(episode=lab[e], k=0, gelombang=K.WAVES[j_act[e] + 1], kontras_pp=100 * b, se_neyman_pp=100 * se,
                         lo_pp=100 * (b - 1.96 * se), hi_pp=100 * (b + 1.96 * se), n_T=nT, n_C=nC,
                         c02_pp=PE.loc[int(S.eps.ep.iloc[e]), "tau_pp"]))
        ok = ~np.isnan(dY0)
        for g, A in (("T", T), ("C", Cs)):
            for kk, y in ((-1, pre0), (0, post0)):
                lev.append(dict(episode=lab[e], gelombang=K.WAVES[j_act[e] + kk + 1], k=kk, kelompok=g,
                                n=int((ie & A & ok).sum()), rata_pp=100 * y[ie & A & ok].mean(),
                                rata_pra_sampel_sama_pp=100 * pre0[ie & A & ok].mean()))
    L = pd.DataFrame(rows)
    assert np.allclose(L.kontras_pp, L.c02_pp, atol=1e-9), "per-episode leads differ from c02_per_episode.csv"
    L.drop(columns="c02_pp").to_csv(K.TAB / "c10_lead_per_episode.csv", index=False)
    pd.DataFrame(lev).to_csv(K.TAB / "c10_level_per_gelombang.csv", index=False)
    log.info("1. per-episode leads (pp), Neyman SE within episode; all equal to c02_per_episode.csv:\n"
             + L.drop(columns="c02_pp").round(2).to_string(index=False))
    log.info("   group levels by wave (pp):\n" + pd.DataFrame(lev).round(2).to_string(index=False))

    # ── placebo cells: contrast, ANCOVA contrast, pre gap and lead k=-2 for every eligible placebo pair ────────
    NP = K.NW - 1
    Ct = np.full((NP, S.nE), np.nan); Ca = np.full((NP, S.nE), np.nan); G = np.full((NP, S.nE), np.nan)
    cells = []
    for jj in range(NP):
        j = np.full(S.nE, jj); j[j_act == jj] = -1
        p = M.Pasangan(S, j)
        d = p.delta("conf_any")
        c = p.kontras(d, T, Cs); a = p.ancova(T, Cs)
        pre = np.where(np.isnan(d), np.nan, p.pre("conf_any"))
        gT, nT = p.mean_e(pre, T); gC, nC = p.mean_e(pre, Cs)
        l2 = p.kontras(p.lead("conf_any", -2), T, Cs)
        for e in ME:
            if jj not in el[e]:
                continue
            Ct[jj, e], Ca[jj, e], G[jj, e] = c[e], a[e], gT[e] - gC[e]
            cells.append(dict(episode=lab[e], pasangan=f"{K.WAVES[jj]}-{K.WAVES[jj + 1]}",
                              letak="sebelum gempa" if jj < j_act[e] else "sesudah gempa", n_T=int(nT[e]), n_C=int(nC[e]),
                              beda_pra_pp=100 * (gT[e] - gC[e]), kontras_pp=100 * c[e], kontras_A_pp=100 * a[e],
                              lead_m2_pp=100 * l2[e]))
    CL = pd.DataFrame(cells)
    CL.to_csv(K.TAB / "c10_sel_plasebo.csv", index=False)
    n_post = int((CL.letak == "sesudah gempa").sum())
    log.info(f"placebo cells of the seven main episodes: {len(CL)} eligible, {n_post} after the quake, "
             f"{len(CL) - n_post} before:\n" + CL.round(2).to_string(index=False))
    log.info("   per episode: " + "; ".join(
        f"{k}: {int((g.letak == 'sebelum gempa').sum())} before / {int((g.letak == 'sesudah gempa').sum())} after"
        for k, g in CL.groupby("episode", sort=False)))

    # ── 2. reversal slope ─────────────────────────────────────────────────────────────────────────────────────
    ee = np.array([e for jj in range(NP) for e in ME if jj in el[e]])
    jj_ = np.array([jj for jj in range(NP) for e in ME if jj in el[e]])
    cc, gg = Ct[jj_, ee], G[jj_, ee]
    pra = jj_ < j_act[ee]
    SL = []
    for nm, keep, fe in (("semua sel plasebo layak, efek tetap episode", np.ones(len(ee), bool), True),
                         ("hanya sel sebelum gempa, efek tetap episode", pra, True),
                         ("semua sel plasebo layak, tanpa efek tetap episode", np.ones(len(ee), bool), False)):
        if fe:      # an episode needs two cells to contribute within-episode variation
            cnt = pd.Series(ee[keep]).value_counts()
            keep = keep & np.isin(ee, cnt[cnt >= 2].index)
        SL.append(dict(varian=nm, **kemiringan(cc[keep], gg[keep], ee[keep], fe)))
    g7 = np.array([(p0.mean_e(np.where(np.isnan(dY0), np.nan, pre0), T)[0] - p0.mean_e(np.where(np.isnan(dY0), np.nan, pre0), Cs)[0])[e] for e in ME])
    t7 = tau_e[ME]
    SL.append(dict(varian="pasangan aktual, lintas tujuh episode (deskriptif)",
                   **kemiringan(t7, g7, np.arange(7), False)))
    SLd = pd.DataFrame(SL)
    SLd.to_csv(K.TAB / "c10_kemiringan_pembalikan.csv", index=False)
    log.info("2. reversal slope of the pre-period T-C gap (-1 = full reversal, 0 = permanent):\n" + SLd.round(3).to_string(index=False))
    log.info("   actual pairs: pre gap (pp) " + ", ".join(f"{lab[e]} {100 * g:+.2f}" for e, g in zip(ME, g7))
             + f"; mean absolute pre gap {100 * np.abs(g7).mean():.2f} pp; share of the pre gap closed "
             + ", ".join(f"{lab[e]} {(-t / g) if g else np.nan:+.2f}" for e, t, g in zip(ME, t7, g7)))

    # ── 3. placebo-in-time inference variants ─────────────────────────────────────────────────────────────────
    D = pd.read_parquet(K.CLEAN / "c02_ri_undian.parquet")
    est = pd.read_csv(K.TAB / "c02_estimasi.csv").set_index("estimand")
    RV = []
    for nm, C_, vec, col in (("tau", Ct, tau_e, "tau"), ("tau_A", Ca, tauA_e, "tau_A")):
        e7 = float(np.mean(vec[ME]))
        assert abs(100 * e7 - est.loc[col, "estimasi_pp"]) < 1e-9
        ri_fz = D[col].to_numpy()
        en_all = enumerasi(C_, el, ME)
        assert set(np.round(ri_fz, 10)) <= set(np.round(en_all, 10)), "a frozen draw is not among the enumerated combinations"
        RV.append(dict(estimand=nm, varian="semua pasangan layak, 2.000 undian beku (c02)", n_episode=7, **fisher_all(e7, ri_fz)))
        RV.append(dict(estimand=nm, varian="semua pasangan layak, enumerasi penuh", n_episode=7, **fisher_all(e7, en_all)))
        el_pre = [[j for j in el[e] if j < j_act[e]] for e in range(S.nE)]
        ep_pre = [e for e in ME if len(el_pre[e])]
        gugur = [lab[e] for e in ME if not len(el_pre[e])]
        e6 = float(np.mean(vec[ep_pre]))
        en_pre = enumerasi(C_, el_pre, ep_pre)
        RV.append(dict(estimand=nm, varian=f"hanya pasangan sebelum gempa, enumerasi penuh (gugur: {', '.join(gugur)})",
                       n_episode=len(ep_pre), **fisher_all(e6, en_pre)))
        # same six episodes with all eligible pairs, for a like-for-like comparison
        en6 = enumerasi(C_, el, ep_pre)
        RV.append(dict(estimand=nm, varian="enam episode yang sama, semua pasangan layak, enumerasi penuh",
                       n_episode=len(ep_pre), **fisher_all(e6, en6)))
        log.info(f"   {nm}: pre-quake pairs per episode " + ", ".join(f"{lab[e]} {len(el_pre[e])}" for e in ME)
                 + f"; dropped: {gugur}")
    RVd = pd.DataFrame(RV)
    base7, base6 = est.loc["tau", "dasar_pra_pp"], est.loc["tau_lead7", "dasar_pra_pp"]
    RVd["dasar_pp"] = np.where(RVd.n_episode == 7, base7, base6)
    RVd["hi_terpusat_pct_dasar"] = 100 * RVd.hi_terpusat_pp / RVd.dasar_pp
    RVd.to_csv(K.TAB / "c10_ri_varian.csv", index=False)
    log.info("3. placebo-in-time inference variants (pp):\n" + RVd.round(3).to_string(index=False))

    # ── 4. bound on increases under each inference procedure; power against the 3.57 baseline; R4 unit counts ──
    B4 = pd.read_csv(K.TAB / "c04_boottest.csv").iloc[0]
    t = est.loc["tau"]
    r_pre = RVd[(RVd.estimand == "tau") & RVd.varian.str.startswith("hanya pasangan sebelum")].iloc[0]
    r_all = RVd[(RVd.estimand == "tau") & RVd.varian.str.startswith("semua pasangan layak, 2.000")].iloc[0]
    BT = [("Placebo-in-time (frozen primary), centred on the placebo mean", 7, t.estimasi_pp, t.ci95_fisher_lo_pp, t.ci95_fisher_hi_pp, base7),
          ("Placebo-in-time, not centred (u1)", 7, t.estimasi_pp, r_all.lo_u1_pp, r_all.hi_u1_pp, base7),
          ("Placebo-in-time, placebo distribution as is (u2)", 7, t.estimasi_pp, r_all.lo_u2_pp, r_all.hi_u2_pp, base7),
          ("Normal, +/- 1.96 placebo SD", 7, t.estimasi_pp, t.ci95_normal_lo_pp, t.ci95_normal_hi_pp, base7),
          ("Jackknife CV3, t(6)", 7, t.estimasi_pp, t.ci95_cv3_lo_pp, t.ci95_cv3_hi_pp, base7),
          ("Wild cluster bootstrap WCR-C (Webb)", 7, B4.tau_pp, B4.ci_wcr_c_lo_pp, B4.ci_wcr_c_hi_pp, base7),
          ("Placebo-in-time, pre-quake pairs only (six episodes), centred", 6, r_pre.estimasi_pp, r_pre.lo_terpusat_pp, r_pre.hi_terpusat_pp, base6),
          ("Placebo-in-time, pre-quake pairs only (six episodes), not centred (u1)", 6, r_pre.estimasi_pp, r_pre.lo_u1_pp, r_pre.hi_u1_pp, base6)]
    BTd = pd.DataFrame(BT, columns=["prosedur", "n_episode", "estimasi_pp", "lo_pp", "hi_pp", "dasar_pp"])
    BTd["batas_kenaikan_pct_dasar"] = 100 * BTd.hi_pp / BTd.dasar_pp
    BTd["batas_penurunan_pct_dasar"] = 100 * BTd.lo_pp / BTd.dasar_pp
    PW = pd.read_csv(K.TAB / "c02_daya_pratren.csv")
    for r in PW.itertuples():
        BTd.loc[len(BTd)] = [f"pre-trend power {r.daya:.3f}: trend gamma {r.gamma_pp:.3f} pp as % of the 3.57 baseline",
                             7, np.nan, np.nan, r.gamma_pp, base7, 100 * r.gamma_pp / base7, np.nan]
    MD = pd.read_csv(K.TAB / "c02_mde.csv").set_index("estimand")
    for nm in ("tau", "tau_A"):
        BTd.loc[len(BTd)] = [f"MDE of {nm} ({MD.loc[nm, 'mde_pp']:.3f} pp; {MD.loc[nm, 'mde_pct_dasar']:.1f}% of the placebo-pair "
                             f"baseline {MD.loc[nm, 'dasar_plasebo_pp']:.3f}) as % of the 3.57 baseline",
                             7, np.nan, np.nan, MD.loc[nm, "mde_pp"], base7, 100 * MD.loc[nm, "mde_pp"] / base7, np.nan]
    pV = p0
    use = utama | S.eps.perluasan_VI.to_numpy()
    nT6 = int((pV.keep & m["T6"] & ~np.isnan(dY0) & use[S.e]).sum()); nC6 = int((pV.keep & Cs & ~np.isnan(dY0) & use[S.e]).sum())
    BTd.loc[len(BTd)] = ["R4 VI expansion (11 episodes): treated units (MMI >= VI) = lo_pp, comparison units = hi_pp",
                         int(use.sum()), np.nan, nT6, nC6, np.nan, np.nan, np.nan]
    BTd.to_csv(K.TAB / "c10_batas_inferensi.csv", index=False)
    log.info("4. bounds by inference procedure (pp and % of the treated pre-wave baseline):\n" + BTd.round(3).to_string(index=False))
    log.info("done")


if __name__ == "__main__":
    main()
