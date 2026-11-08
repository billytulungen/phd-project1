"""
g5_13_wasit_indonesia.py
------------------------
EKSPLORATIF E53-E57 (log_deviasi.md, 9 Nov 2026 06:45): analisis yang diminta simulasi wasit untuk desain desa Indonesia.
  E53  keanggotaan satuan tetap (n_vil = 1 di gelombang pra dan sesudah; varian: n_vil = 1 di semua gelombang)
  E54  kepekaan tren: estimasi dikurangi plasebo pasangan sebelumnya (RI), himpunan magnitudo relatif tau +- M|tau_pra|
  E55  tabel per episode: n, rata-rata dY T/C, kontras aktual, plasebo, tahap pertama, kontras semua pasangan
       non-aktual dan peringkat kontras aktual, cakupan pencocokan E47
  E56  mekanisme: (a) bantuan 2008/2011 T vs C (SE klaster kabupaten), (b) konflik desa T dengan/tanpa bantuan
       pemerintah vs C (deskriptif, syarat sesudah perlakuan), (c) sebab perkelahian 2008+ (RI)
  E57  uji langsung COVID: kontras pasangan 2018->2021 dan 2021->2024 pada himpunan desa episode lain, uji permutasi
Modul beku diimpor tanpa diubah; variabel tambahan masuk ke salinan kamus luaran S.Y. Keluaran agregat saja.

Output: 5. output/tables/g5_13_wasit_indonesia.csv, g5_13_per_episode.csv, g5_13_bantuan.csv, g5_13_covid.csv;
        log 2. log/g5_13_wasit_indonesia.log
"""
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402
import indonesia_desain as idd  # noqa: E402

PR = gd.PROJECT_ROOT
CD = PR / "4. cleandata"
TB = PR / "5. output" / "tables"
K, SEED, SEED_PERM = 1000, 20261108, 20261109
Z = 1.959964
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_13_wasit_indonesia.log", mode="w"),
                              logging.StreamHandler(sys.stdout)], force=True)
log = logging.getLogger("g5_13")
CAUSES = ["prop", "power", "love", "ideo", "crowd", "oth"]
AID = ["aid_comm", "aid_vgov", "aid_kab", "aid_prov", "aid_center", "aid_nongov", "dis_any", "aid_worst_eq"]
NP = len(idd.WAVES) - 1          # adjacent pairs j = 0..5


def matrices(S, cols):
    """unit x wave matrices for extra PODES columns (empty stays NaN)."""
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave"] + cols)
    P = P[P.unit_id.isin(S.units) & P.wave.isin(idd.WAVES)]
    upos = pd.Series(np.arange(len(S.units)), index=S.units)
    r = upos.loc[P.unit_id].to_numpy()
    c = P.wave.map({w: i for i, w in enumerate(idd.WAVES)}).to_numpy()
    out = {}
    for k in cols:
        M = np.full((len(S.units), len(idd.WAVES)), np.nan)
        M[r, c] = P[k].to_numpy(dtype=float)
        out[k] = M
    return out


def ols_cluster(y, X, cl):
    """OLS with cluster-robust (CR1) SEs."""
    XtX = np.linalg.inv(X.T @ X)
    b = XtX @ X.T @ y
    e = y - X @ b
    G = pd.Series(np.arange(len(y))).groupby(cl).indices
    meat = np.zeros((X.shape[1], X.shape[1]))
    for idx in G.values():
        s = X[idx].T @ e[idx]
        meat += np.outer(s, s)
    n, k, g = len(y), X.shape[1], len(G)
    V = XtX @ meat @ XtX * (g / (g - 1)) * ((n - 1) / (n - k))
    return b, np.sqrt(np.diag(V)), g


def ri_row(name, vec_act, draws, note=""):
    v = np.asarray(vec_act, float)
    okv = ~np.isnan(v)
    est = float(np.nanmean(v)) if okv.any() else np.nan
    d = np.asarray(draws, float)
    d = d[~np.isnan(d)]
    se = float(np.std(d, ddof=1))
    loo = [np.nanmean(np.where(np.arange(len(v)) == i, np.nan, v)) for i in np.where(okv)[0]]
    return dict(estimand=name, estimasi=est, n_episode=int(okv.sum()), se_ri=se, ci_lo=est - Z * se,
                ci_hi=est + Z * se, p_ri=float(np.mean(np.abs(d - d.mean()) >= abs(est - d.mean()))),
                mean_plasebo=float(d.mean()), n_undian=len(d),
                loo_min=float(np.min(loo)) if len(loo) > 1 else np.nan,
                loo_max=float(np.max(loo)) if len(loo) > 1 else np.nan, catatan=note)


def main() -> None:
    assert gd.pap_beku()
    S = idd.bangun()
    R, E = S.rows, S.eps
    nE = len(E)
    ep = E.ep.to_numpy()
    act = E.j.to_numpy()
    nT = R[R.band == "T"].groupby("e").size().reindex(range(nE), fill_value=0).to_numpy()
    main_ep = (nT >= 10) & (E.horizon_bln.to_numpy() >= 6.0)
    band = R.band.to_numpy()
    T, C = band == "T", band == "C"
    X = matrices(S, ["n_vil"] + [f"conf_cause_{c}" for c in CAUSES] + AID)
    for c in CAUSES:
        S.Y[f"cause_{c}"] = X[f"conf_cause_{c}"]
    nv = X["n_vil"]
    strict_single = np.nanmax(np.where(np.isnan(nv), 0, nv), axis=1) == 1
    log.info(f"units in the design: {len(S.units):,}; single-member in every wave they appear: "
             f"{strict_single.mean():.4f}")

    def single_pair(p):
        return (nv[p.u, p.jr] == 1) & (nv[p.u, p.jr + 1] == 1)

    def stats(p):
        dy, fs = p.delta("conf_any"), p.delta("eq_rep_any")
        sp, ss = single_pair(p), strict_single[p.u]
        o = {"E53_satu_desa_pra_sesudah": p.kontras(dy, T & sp, C & sp),
             "E53_satu_desa_pra_sesudah_tahap_pertama": p.kontras(fs, T & sp, C & sp),
             "E53_satu_desa_semua_gelombang": p.kontras(dy, T & ss, C & ss),
             "E53_satu_desa_semua_gelombang_tahap_pertama": p.kontras(fs, T & ss, C & ss)}
        for c in CAUSES:
            o[f"E56c_sebab_{c}"] = p.kontras(p.delta(f"cause_{c}"), T, C)
        return {k: np.where(main_ep, v, np.nan) for k, v in o.items()}

    # pair contrasts for every adjacent pair j and every episode (main outcome, first stage)
    PAIR = [idd.Pasangan(S, np.full(nE, j), actual_ok=True) for j in range(NP)]
    CJ = np.vstack([p.kontras(p.delta("conf_any"), T, C) for p in PAIR])          # NP x nE
    FJ = np.vstack([p.kontras(p.delta("eq_rep_any"), T, C) for p in PAIR])
    # PAIR[j] exempts the focal episode from contamination only where j is its actual pair; elsewhere its own
    # T units are dropped if inside the window, exactly as in a placebo draw
    c_act = CJ[act, np.arange(nE)]

    p0 = idd.Pasangan(S, act, actual_ok=True)
    A = stats(p0)
    rng = np.random.default_rng(SEED)
    D, D54, D54_7 = [], [], []
    has_pre = main_ep & (act >= 1)
    for _ in range(K):
        jd = idd.undi_plasebo(S, rng)
        o = stats(idd.Pasangan(S, jd))
        D.append({k: np.nanmean(v) if (~np.isnan(v)).any() else np.nan for k, v in o.items()})
        cd = CJ[jd, np.arange(nE)]
        cpre = np.where((jd >= 1) & (jd - 1 != act), CJ[np.maximum(jd - 1, 0), np.arange(nE)], np.nan)   # never the actual pair
        diff = np.where(has_pre, cd - cpre, np.nan)
        D54.append(np.nanmean(diff) if (~np.isnan(diff)).any() else np.nan)
        D54_7.append(np.nanmean(np.where(has_pre, cd, np.nan)))
    D = pd.DataFrame(D)
    rows = [ri_row(k, v, D[k]) for k, v in A.items()]

    # E54 trend sensitivity
    c_pre = np.where(has_pre, CJ[np.maximum(act - 1, 0), np.arange(nE)], np.nan)
    tau7 = float(np.nanmean(np.where(has_pre, c_act, np.nan)))
    pre7 = float(np.nanmean(c_pre))
    rows.append(ri_row("E54a_estimasi_minus_plasebo", np.where(has_pre, c_act - c_pre, np.nan), D54,
                       "episode yang punya pasangan sebelumnya"))
    se7 = float(np.nanstd(D54_7, ddof=1))
    rows.append(ri_row("E54_ref_estimasi_7_episode", np.where(has_pre, c_act, np.nan), D54_7))
    rows.append(ri_row("E54_ref_plasebo_7_episode", c_pre, D54_7))
    for M in (0.0, 0.5, 1.0, 1.5, 2.0):
        w = M * abs(pre7)
        rows.append(dict(estimand=f"E54b_magnitudo_relatif_M{M:g}", estimasi=tau7, n_episode=int(has_pre.sum()),
                         se_ri=se7, ci_lo=tau7 - w - Z * (se7 + M * se7), ci_hi=tau7 + w + Z * (se7 + M * se7),
                         p_ri=np.nan, mean_plasebo=np.nan, n_undian=K, loo_min=tau7 - w, loo_max=tau7 + w,
                         catatan="loo_min/loo_max = batas himpunan teridentifikasi tau -+ M|tau_pra|"))

    # E55 per-episode table
    kab = pd.read_parquet(CD / "crosswalk_unit_induk2005.parquet", columns=["wave", "code", "unit_id"])
    kab = kab[kab.wave == 2005].dropna()
    kab = kab.assign(k=kab.code.str[:4]).groupby("unit_id").k.agg(lambda x: x.mode().iat[0])
    uid = S.units[p0.u]
    kabc = pd.Series(uid).map(kab).fillna("NA").to_numpy()
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave", "pop_m", "pop_f"])
    P = P[P.unit_id.isin(S.units)]
    pop = (P.pop_m + P.pop_f).groupby(P.unit_id).mean().reindex(uid).to_numpy()
    lpop = np.log1p(np.nan_to_num(pop, nan=np.nanmedian(pop)))
    adm1 = R.adm1.fillna("NA").to_numpy()
    Yc = S.Y["conf_any"]
    hist = np.zeros(len(R))
    for k in range(len(idd.WAVES)):
        m_ = p0.jr > k
        hist[m_] = np.maximum(hist[m_], np.nan_to_num(Yc[p0.u[m_], k]))
    dy0 = p0.delta("conf_any")
    ok0 = ~np.isnan(dy0) & p0.keep
    per = []
    for e_ in np.where(main_ep)[0]:
        ti = np.where(T & ok0 & (p0.e == e_))[0]
        ci = np.where(C & ok0 & (p0.e == e_))[0]
        matched = sum(((adm1[ci] == adm1[i]) & (hist[ci] == hist[i])).any() for i in ti)
        others = [CJ[j, e_] for j in range(NP) if j != act[e_] and not np.isnan(CJ[j, e_])]
        allc = np.array(others + [c_act[e_]])
        per.append(dict(ep=int(ep[e_]), provinsi=pd.Series(adm1[ti]).mode().iat[0] if len(ti) else "",
                        tanggal=E.start.iat[e_].date(), pasangan=f"{idd.WAVES[act[e_]]}-{idd.WAVES[act[e_] + 1]}",
                        n_T=len(ti), n_C=len(ci), dY_T=float(dy0[ti].mean()), dY_C=float(dy0[ci].mean()),
                        kontras=float(c_act[e_]), plasebo_sebelumnya=float(c_pre[e_]) if has_pre[e_] else np.nan,
                        tahap_pertama=float(FJ[act[e_], e_]), n_pasangan_nonaktual=len(others),
                        nonaktual_min=float(min(others)) if others else np.nan,
                        nonaktual_maks=float(max(others)) if others else np.nan,
                        peringkat_aktual=int((allc < c_act[e_]).sum() + 1),
                        p_permutasi=float(np.mean(np.abs(allc - allc.mean()) >= abs(c_act[e_] - allc.mean()) - 1e-12)),
                        cakupan_cocok=matched / len(ti) if len(ti) else np.nan))
    PE = pd.DataFrame(per)
    PE.to_csv(TB / "g5_13_per_episode.csv", index=False)

    # E56a/b aid, episodes 64 (post 2008) and 84 (post 2011, pre 2008)
    aid_rows = []
    for epn in (64, 84):
        e_ = int(np.where(ep == epn)[0][0])
        jpost = act[e_] + 1
        sel = (T | C) & p0.keep & (p0.e == e_)
        for v in AID:
            for lab, mat in (("level_sesudah", X[v][p0.u, jpost]),
                             ("perubahan", X[v][p0.u, jpost] - X[v][p0.u, jpost - 1])):
                m = sel & ~np.isnan(mat)
                if m.sum() == 0 or (lab == "perubahan" and idd.WAVES[jpost - 1] == 2005):
                    continue
                Xd = np.column_stack([np.ones(m.sum()), T[m].astype(float)])
                b, se, g = ols_cluster(mat[m], Xd, kabc[m])
                aid_rows.append(dict(bagian="E56a", ep=epn, gelombang_sesudah=idd.WAVES[jpost], butir=v, ukuran=lab,
                                     rata_T=float(mat[m & T].mean()), rata_C=float(mat[m & C].mean()),
                                     beda=b[1], se_klaster_kab=se[1], ci_lo=b[1] - Z * se[1], ci_hi=b[1] + Z * se[1],
                                     n_T=int((m & T).sum()), n_C=int((m & C).sum()), n_klaster=g))
        gov = np.nanmax(np.vstack([X[v][p0.u, jpost] for v in ("aid_kab", "aid_prov", "aid_center")]), axis=0)
        m = sel & ~np.isnan(dy0) & (C | ~np.isnan(gov))
        Ta, Tn = m & T & (gov == 1), m & T & (gov == 0)
        groups = [(nm, M) for nm, M in (("T_bantuan_pemerintah_vs_C", Ta), ("T_tanpa_bantuan_pemerintah_vs_C", Tn))]
        live = [M for _, M in groups if M.sum() > 0]          # an empty group (e.g. every T unit aided) gets n = 0
        Xd = np.column_stack([np.ones(m.sum())] + [M[m].astype(float) for M in live])
        b, se, g = ols_cluster(dy0[m], Xd, kabc[m])
        i = 0
        for nm, M in groups:
            if M.sum() > 0:
                i += 1
                bb, ss = b[i], se[i]
            else:
                bb = ss = np.nan
            aid_rows.append(dict(bagian="E56b", ep=epn, gelombang_sesudah=idd.WAVES[jpost], butir="conf_any",
                                 ukuran=nm, rata_T=float(dy0[M].mean()) if M.sum() else np.nan,
                                 rata_C=float(dy0[m & C].mean()), beda=bb, se_klaster_kab=ss, ci_lo=bb - Z * ss,
                                 ci_hi=bb + Z * ss, n_T=int(M.sum()), n_C=int((m & C).sum()), n_klaster=g))
    AD = pd.DataFrame(aid_rows)
    AD.to_csv(TB / "g5_13_bantuan.csv", index=False)

    # E57 direct COVID test
    rngp = np.random.default_rng(SEED_PERM)
    cov_rows = []
    for jc, jx, nm in ((4, 5, "E57_pasangan_2018_2021"), (5, 4, "E57_pasangan_2021_2024")):
        elig, Q = [], {}
        for e_ in np.where(main_ep)[0]:
            if act[e_] == jc or np.isnan(CJ[jc, e_]):
                continue
            q = [j for j in range(NP) if j != act[e_] and j != jx and not np.isnan(CJ[j, e_])]
            if len(q) < 2:
                continue
            elig.append(e_)
            Q[e_] = q

        def theta(lab):
            return np.mean([CJ[lab[e_], e_] - np.mean([CJ[j, e_] for j in Q[e_] if j != lab[e_]]) for e_ in elig])
        th = theta({e_: jc for e_ in elig})
        dist = np.array([theta({e_: Q[e_][rngp.integers(len(Q[e_]))] for e_ in elig}) for _ in range(K)])
        cov_rows.append(dict(estimand=nm, estimasi=th, n_episode=len(elig), episode=" ".join(str(ep[e]) for e in elig),
                             mean_kontras_pasangan=float(np.mean([CJ[jc, e] for e in elig])),
                             se_perm=float(dist.std(ddof=1)), ci_lo=th - Z * dist.std(ddof=1),
                             ci_hi=th + Z * dist.std(ddof=1),
                             p_perm=float(np.mean(np.abs(dist - dist.mean()) >= abs(th - dist.mean()))),
                             per_episode=" ".join(f"{ep[e]}:{CJ[jc, e]:+.4f}" for e in elig)))
    CV = pd.DataFrame(cov_rows)
    CV.to_csv(TB / "g5_13_covid.csv", index=False)

    O = pd.DataFrame(rows)
    O.to_csv(TB / "g5_13_wasit_indonesia.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    log.info("E53, E54, E56c\n" + O.drop(columns=["catatan"]).round(4).to_string(index=False))
    log.info(f"E54 inputs: tau over 7 episodes {tau7:.4f}, placebo over 7 episodes {pre7:.4f}, RI SE {se7:.4f}")
    log.info("E55 per episode\n" + PE.round(4).to_string(index=False))
    log.info("E56 aid\n" + AD.round(4).to_string(index=False))
    log.info("E57 COVID\n" + CV.round(4).to_string(index=False))
    # descriptive context for E53 and E56c
    for nm, M in (("T", T), ("C", C)):
        s = M & p0.keep & main_ep[p0.e]
        sp = single_pair(p0)
        log.info(f"{nm} rows of primary episodes: {int(s.sum()):,}; single-member at pre and post "
                 f"{sp[s].mean():.4f}; single-member in every wave {strict_single[p0.u][s].mean():.4f}")
    for c in CAUSES:
        m = T & p0.keep & main_ep[p0.e] & (p0.jr >= 1)
        log.info(f"pre-wave share with cause {c}, T rows of episodes with pre wave >= 2008: "
                 f"{np.nanmean(S.Y[f'cause_{c}'][p0.u[m], p0.jr[m]]):.4f}")


if __name__ == "__main__":
    main()
