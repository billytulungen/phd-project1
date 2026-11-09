"""
g5_15_artefak.py
----------------
EKSPLORATIF E59 (log_deviasi.md, 9 Nov 2026 11:12): apakah tanda negatif kontras utama artefak pengukuran?
  E59a  sebaran kontras T-C di pasangan gelombang non-aktual (semua / sebelum gempa / sesudah gempa)
  E59b  regresi ke rata-rata: (i) kemiringan kontras atas beda level pra G = Ybar_T,pra - Ybar_C,pra di sel non-aktual,
        efek tetap episode; (ii) kontras distandardisasi menurut nilai pra (dekomposisi), pasangan aktual dengan RI
  E59c  perubahan kata kuesioner 2011->2014: kontras j=2 dikurangi sel non-aktual lain yang tidak menyentuh 2021,
        permutasi eksak
Modul beku diimpor tanpa diubah. Delapan episode utama. Keluaran agregat saja (per episode / per sel).

Output: 5. output/tables/g5_15_artefak.csv, g5_15_artefak_sel.csv; log 2. log/g5_15_artefak.log
"""
import itertools
import logging
import sys

import numpy as np
import pandas as pd
from scipy import stats as sst

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402
import indonesia_desain as idd  # noqa: E402

PR = gd.PROJECT_ROOT
TB = PR / "5. output" / "tables"
K, SEED = 1000, 20261108
Z = 1.959964
NP = len(idd.WAVES) - 1
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_15_artefak.log", mode="w"),
                              logging.StreamHandler(sys.stdout)], force=True)
log = logging.getLogger("g5_15")


def gmean(v, M, e, nE):
    n = np.bincount(e[M], minlength=nE)
    s = np.bincount(e[M], weights=v[M], minlength=nE)
    return np.where(n > 0, s / np.where(n > 0, n, 1), np.nan), n


def main() -> None:
    assert gd.pap_beku()
    S = idd.bangun()
    R, E = S.rows, S.eps
    nE = len(E)
    ep = E.ep.to_numpy()
    act = E.j.to_numpy()
    nT0 = R[R.band == "T"].groupby("e").size().reindex(range(nE), fill_value=0).to_numpy()
    main_ep = (nT0 >= 10) & (E.horizon_bln.to_numpy() >= 6.0)
    band = R.band.to_numpy()
    T, C = band == "T", band == "C"
    Yc = S.Y["conf_any"]

    def cell(p):
        """raw contrast, pre-level gap G, pre-stratified contrast; per episode."""
        dy = p.delta("conf_any")
        ok = ~np.isnan(dy) & p.keep
        ypre = Yc[p.u, p.jr]
        raw = p.kontras(dy, T, C)
        gT, _ = gmean(ypre, T & ok, p.e, nE)
        gC, _ = gmean(ypre, C & ok, p.e, nE)
        num, den = np.zeros(nE), np.zeros(nE)
        for s in (ypre == 0, ypre == 1):
            mT, nT = gmean(dy, T & ok & s, p.e, nE)
            mC, nC = gmean(dy, C & ok & s, p.e, nE)
            live = (nT > 0) & (nC > 0)
            num += np.where(live, nT * (mT - mC), 0.0)
            den += np.where(live, nT, 0.0)
        strat = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
        return raw, gT - gC, strat

    CJ, GJ, SJ = (np.full((NP, nE), np.nan) for _ in range(3))
    for j in range(NP):
        CJ[j], GJ[j], SJ[j] = cell(idd.Pasangan(S, np.full(nE, j), actual_ok=True))
    m_idx = np.where(main_ep)[0]
    jj = np.arange(NP)[:, None]
    nonact = (jj != act[None, :]) & main_ep[None, :] & ~np.isnan(CJ)
    pre_m, post_m = nonact & (jj < act[None, :]), nonact & (jj > act[None, :])

    # cell table (aggregate)
    sel = pd.DataFrame([dict(ep=int(ep[e]), pasangan=f"{idd.WAVES[j]}-{idd.WAVES[j + 1]}",
                             posisi="aktual" if j == act[e] else ("sebelum" if j < act[e] else "sesudah"),
                             kontras=CJ[j, e], beda_level_pra=GJ[j, e], kontras_strata_pra=SJ[j, e])
                        for e in m_idx for j in range(NP) if not np.isnan(CJ[j, e])])
    sel.to_csv(TB / "g5_15_artefak_sel.csv", index=False)
    rows = []

    # E59a
    def ep_means(mask, X):
        v = np.array([np.nanmean(X[mask[:, e], e]) if mask[:, e].any() else np.nan for e in range(nE)])
        return v[main_ep]

    for nm, M in (("semua", nonact), ("sebelum_gempa", pre_m), ("sesudah_gempa", post_m)):
        v = ep_means(M, CJ)
        v = v[~np.isnan(v)]
        se = v.std(ddof=1) / np.sqrt(len(v))
        tq = sst.t.ppf(0.975, len(v) - 1)
        rows.append(dict(estimand=f"E59a_plasebo_{nm}", estimasi=v.mean(), n_episode=len(v), n_sel=int(M.sum()),
                         se=se, ci_lo=v.mean() - tq * se, ci_hi=v.mean() + tq * se,
                         p=float(2 * sst.t.sf(abs(v.mean() / se), len(v) - 1)),
                         catatan=f"pangsa sel negatif {np.mean(CJ[M] < 0):.3f}"))

    # E59b(i): slope of contrast on G, episode FE, weight 1/cells per episode
    cs, gs, ws, es = [], [], [], []
    for e in m_idx:
        m = nonact[:, e] & ~np.isnan(GJ[:, e])
        if m.sum() < 2:
            continue
        c, g = CJ[m, e], GJ[m, e]
        cs.append(c - c.mean())
        gs.append(g - g.mean())
        ws.append(np.full(m.sum(), 1.0 / m.sum()))
        es.append(np.full(m.sum(), e))
    c, g, w, ee = map(np.concatenate, (cs, gs, ws, es))
    slope = float(np.sum(w * c * g) / np.sum(w * g * g))
    ue = np.unique(ee)
    loo = np.array([np.sum((w * c * g)[ee != k]) / np.sum((w * g * g)[ee != k]) for k in ue])
    se_jk = float(np.sqrt((len(ue) - 1) / len(ue) * np.sum((loo - loo.mean()) ** 2)))
    tq = sst.t.ppf(0.975, len(ue) - 1)
    rows.append(dict(estimand="E59b_kemiringan_kontras_atas_beda_pra", estimasi=slope, n_episode=len(ue),
                     n_sel=len(c), se=se_jk, ci_lo=slope - tq * se_jk, ci_hi=slope + tq * se_jk,
                     p=float(2 * sst.t.sf(abs(slope / se_jk), len(ue) - 1)), catatan="SE jackknife episode, t"))

    # E59b(ii): pre-stratified contrast, actual pair, RI
    def summ(p):
        raw, G, st = cell(p)
        return np.nanmean(np.where(main_ep, raw, np.nan)), np.nanmean(np.where(main_ep, st, np.nan)), \
            np.nanmean(np.where(main_ep, G, np.nan))
    p0 = idd.Pasangan(S, act, actual_ok=True)
    raw0, st0, G0 = summ(p0)
    rng = np.random.default_rng(SEED)
    D = np.array([summ(idd.Pasangan(S, idd.undi_plasebo(S, rng))) for _ in range(K)])
    for k, (nm, est) in enumerate((("E59b_ref_kontras_utama", raw0), ("E59b_kontras_strata_pra", st0),
                                   ("E59b_beda_level_pra_aktual", G0))):
        d = D[:, k]
        d = d[~np.isnan(d)]
        m, se = d.mean(), d.std(ddof=1)
        rows.append(dict(estimand=nm, estimasi=est, n_episode=int(main_ep.sum()), n_sel=int(main_ep.sum()), se=se,
                         ci_lo=est - Z * se, ci_hi=est + Z * se,
                         p=float(np.mean(np.abs(d - m) >= abs(est - m))), catatan=f"RI {len(d)} undian, rata-rata {m:.5f}"))
    vs = ep_means(nonact, SJ)
    vs = vs[~np.isnan(vs)]
    rows.append(dict(estimand="E59b_kontras_strata_pra_plasebo_semua", estimasi=vs.mean(), n_episode=len(vs),
                     n_sel=int(nonact.sum()), se=vs.std(ddof=1) / np.sqrt(len(vs)), ci_lo=np.nan, ci_hi=np.nan,
                     p=np.nan, catatan="rata-rata episode atas sel non-aktual"))

    # E59c: wording change 2011->2014 (j = 2), exact permutation
    sets, j2 = [], []
    for e in m_idx:
        comp = [j for j in range(NP) if j not in (2, 4, 5) and j != act[e] and not np.isnan(CJ[j, e])]
        if np.isnan(CJ[2, e]) or not comp:
            continue
        L = [2] + comp
        vals = CJ[L, e]
        sets.append([vals[i] - np.delete(vals, i).mean() for i in range(len(L))])
        j2.append(int(ep[e]))
    obs = np.mean([s[0] for s in sets])
    perm = np.array([np.mean(c) for c in itertools.product(*sets)])
    mp = perm.mean()
    rows.append(dict(estimand="E59c_perubahan_kata_2011_2014", estimasi=obs, n_episode=len(sets), n_sel=len(perm),
                     se=perm.std(ddof=0), ci_lo=np.nan, ci_hi=np.nan,
                     p=float(np.mean(np.abs(perm - mp) >= abs(obs - mp) - 1e-12)),
                     catatan=f"permutasi eksak {len(perm)} kombinasi, rata-rata {mp:.5f}; n_sel = jumlah kombinasi"))

    O = pd.DataFrame(rows)
    O.to_csv(TB / "g5_15_artefak.csv", index=False)
    pd.set_option("display.width", 250)
    log.info("\n" + O.round(5).to_string(index=False))
    log.info(f"check vs g4_02: E59b_ref {raw0:.6f} (g4_02 -0.014401), RI SE {D[:, 0].std(ddof=1):.6f} (0.015636)")
    log.info("per episode (pp): ep | actual pair | contrast | G pre-level gap | pre-stratified | mean placebo before | "
             "mean placebo after | 2011-14")
    for e in m_idx:
        a = act[e]
        log.info(f"  {ep[e]} {idd.WAVES[a]}-{idd.WAVES[a + 1]} {100 * CJ[a, e]:7.2f} {100 * GJ[a, e]:7.2f} "
                 f"{100 * SJ[a, e]:7.2f} {100 * np.nanmean(CJ[pre_m[:, e], e]) if pre_m[:, e].any() else np.nan:7.2f} "
                 f"{100 * np.nanmean(CJ[post_m[:, e], e]) if post_m[:, e].any() else np.nan:7.2f} "
                 f"{100 * CJ[2, e]:7.2f}")
    log.info(f"E59c episodes: {j2}")


if __name__ == "__main__":
    main()
