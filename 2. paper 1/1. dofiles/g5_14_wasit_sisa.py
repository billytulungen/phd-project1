"""
g5_14_wasit_sisa.py
-------------------
EKSPLORATIF E58 (log_deviasi.md, 9 Nov 2026 08:02): sisa permintaan wasit untuk desain desa Indonesia.
  E58a  kontras utama berbobot jumlah desa T per episode (8 episode), RI
  E58b  pesisir: (i) hanya desa bukan pesisir; (ii) kontras distandardisasi menurut pesisir di dalam episode, RI
  E58c  pencocokan E47 dengan penduduk 2005 (bukan rata-rata 2005-2011, yang memuat gelombang sesudah gempa untuk
        Yogyakarta dan Sumatra Barat; penduduk hanya tersedia 2005-2011), RI, cakupan
  E58d  inferensi alternatif estimasi utama: jackknife atas episode (CV3) dan selang RI hasil inversi Fisher
  E58e  jawaban conf_any kosong di 2008, desa T dan C episode Yogyakarta dan Sumatra Barat (deskriptif)
Modul beku diimpor tanpa diubah. Keluaran agregat saja.

Output: 5. output/tables/g5_14_wasit_sisa.csv; log 2. log/g5_14_wasit_sisa.log
"""
import logging
import sys

import numpy as np
import pandas as pd
from scipy import stats as sst

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402
import indonesia_desain as idd  # noqa: E402

PR = gd.PROJECT_ROOT
CD = PR / "4. cleandata"
TB = PR / "5. output" / "tables"
K, SEED = 1000, 20261108
Z = 1.959964
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_14_wasit_sisa.log", mode="w"),
                              logging.StreamHandler(sys.stdout)], force=True)
log = logging.getLogger("g5_14")


def group_means(v: np.ndarray, M: np.ndarray, e: np.ndarray, nE: int) -> tuple[np.ndarray, np.ndarray]:
    """per-episode mean of v over rows in M, and the row count."""
    n = np.bincount(e[M], minlength=nE)
    s = np.bincount(e[M], weights=v[M], minlength=nE)
    return np.where(n > 0, s / np.where(n > 0, n, 1), np.nan), n


def main() -> None:
    assert gd.pap_beku()
    S = idd.bangun()
    R, E = S.rows, S.eps
    nE = len(E)
    ep = E.ep.to_numpy()
    nT0 = R[R.band == "T"].groupby("e").size().reindex(range(nE), fill_value=0).to_numpy()
    main_ep = (nT0 >= 10) & (E.horizon_bln.to_numpy() >= 6.0)
    band = R.band.to_numpy()
    T, C = band == "T", band == "C"
    e = R.e.to_numpy()
    uid = S.units[R.u.to_numpy()]
    adm1 = R.adm1.fillna("NA").to_numpy()
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave", "coastal", "pop_m", "pop_f"])
    P = P[P.unit_id.isin(S.units) & P.wave.isin(idd.WAVES)]
    coastal = (P.groupby("unit_id").coastal.max().reindex(uid).fillna(0).to_numpy() == 1)
    upos = pd.Series(np.arange(len(S.units)), index=S.units)
    POP = np.full((len(S.units), len(idd.WAVES)), np.nan)
    POP[upos.loc[P.unit_id].to_numpy(), P.wave.map({w: i for i, w in enumerate(idd.WAVES)}).to_numpy()] = \
        (P.pop_m + P.pop_f).to_numpy(dtype=float)
    Yc = S.Y["conf_any"]

    def stats(p):
        dy = p.delta("conf_any")
        ok = ~np.isnan(dy) & p.keep
        out = {}
        base = np.where(main_ep, p.kontras(dy, T, C), np.nan)
        out["E58_ref_utama"] = base
        # E58a: weights = damaging villages per episode in this assignment
        _, nT = group_means(dy, T & ok, p.e, nE)
        out["_bobot_T"] = np.where(main_ep, nT, np.nan)
        # E58b
        out["E58b_bukan_pesisir"] = np.where(main_ep, p.kontras(dy, T & ~coastal, C & ~coastal), np.nan)
        num, den = np.zeros(nE), np.zeros(nE)
        for s in (coastal, ~coastal):
            mT, nTs = group_means(dy, T & ok & s, p.e, nE)
            mC, nCs = group_means(dy, C & ok & s, p.e, nE)
            live = (nTs > 0) & (nCs > 0)
            num += np.where(live, nTs * (mT - mC), 0.0)
            den += np.where(live, nTs, 0.0)
        out["E58b_standar_pesisir"] = np.where(main_ep & (den > 0), num / np.where(den > 0, den, 1), np.nan)
        # E58c: matching on 2005 population (precedes every primary episode; population exists only 2005-2011)
        hist = np.zeros(len(R))
        for k in range(len(idd.WAVES)):
            m_ = p.jr > k
            hist[m_] = np.maximum(hist[m_], np.nan_to_num(Yc[p.u[m_], k]))
        lpop = np.log1p(POP[p.u, 0])
        d = np.full(nE, np.nan)
        cov = np.full(nE, np.nan)
        for e_ in np.where(main_ep)[0]:
            ti = np.where(T & ok & (p.e == e_))[0]
            ci = np.where(C & ok & (p.e == e_) & ~np.isnan(lpop))[0]
            if len(ti) == 0 or len(ci) == 0:
                continue
            tv, cv = [], []
            for i in ti:
                if np.isnan(lpop[i]):
                    continue
                cand = ci[(adm1[ci] == adm1[i]) & (hist[ci] == hist[i])]
                if len(cand) == 0:
                    continue
                nn = cand[np.argsort(np.abs(lpop[cand] - lpop[i]), kind="stable")[:3]]
                tv.append(dy[i])
                cv.append(dy[nn].mean())
            cov[e_] = len(tv) / len(ti)
            if tv:
                d[e_] = np.mean(tv) - np.mean(cv)
        out["E58c_cocok_penduduk_2005"] = d
        out["_cakupan"] = cov
        return out

    def summarise(o):
        r = {k: np.nanmean(v) for k, v in o.items() if not k.startswith("_")}
        w = o["_bobot_T"]
        b = o["E58_ref_utama"]
        okw = ~np.isnan(b) & ~np.isnan(w)
        r["E58a_bobot_desa_T"] = float(np.sum(w[okw] * b[okw]) / np.sum(w[okw]))
        return r

    p0 = idd.Pasangan(S, E.j.to_numpy(), actual_ok=True)
    A = stats(p0)
    a = summarise(A)
    rng = np.random.default_rng(SEED)
    D = pd.DataFrame([summarise(stats(idd.Pasangan(S, idd.undi_plasebo(S, rng)))) for _ in range(K)])
    rows = []
    for k, est in a.items():
        d = D[k].dropna().to_numpy()
        m, se = d.mean(), d.std(ddof=1)
        q = np.quantile(np.abs(d - m), 0.95)
        nep = int(np.sum(~np.isnan(A["E58_ref_utama" if k == "E58a_bobot_desa_T" else k])))
        rows.append(dict(estimand=k, estimasi=est, n_episode=nep, se_ri=se, ci_lo=est - Z * se, ci_hi=est + Z * se,
                         p_ri=float(np.mean(np.abs(d - m) >= abs(est - m))), mean_plasebo=m,
                         fisher_lo=est - m - q, fisher_hi=est - m + q, n_undian=len(d)))
    # E58d jackknife over the 8 episodes (equal-weight primary)
    v = A["E58_ref_utama"][main_ep]
    Ee = len(v)
    loo = np.array([np.delete(v, i).mean() for i in range(Ee)])
    se_jk = float(np.sqrt((Ee - 1) / Ee * np.sum((loo - loo.mean()) ** 2)))
    tq = sst.t.ppf(0.975, Ee - 1)
    rows.append(dict(estimand="E58d_jackknife_episode_CV3", estimasi=float(v.mean()), n_episode=Ee, se_ri=se_jk,
                     ci_lo=v.mean() - tq * se_jk, ci_hi=v.mean() + tq * se_jk,
                     p_ri=float(2 * sst.t.sf(abs(v.mean() / se_jk), Ee - 1)), mean_plasebo=np.nan,
                     fisher_lo=np.nan, fisher_hi=np.nan, n_undian=0))
    O = pd.DataFrame(rows)
    O.to_csv(TB / "g5_14_wasit_sisa.csv", index=False)
    pd.set_option("display.width", 250)
    log.info("\n" + O.round(4).to_string(index=False))
    ref = O.set_index("estimand").loc["E58_ref_utama"]
    log.info(f"check vs g4_02: estimate {ref.estimasi:.6f} (g4_02 -0.014401), RI SE {ref.se_ri:.6f} (g4_02 0.015636)")
    log.info("E58c matching coverage by episode (actual pair): "
             + " ".join(f"{ep[i]}:{A['_cakupan'][i]:.3f}" for i in np.where(main_ep)[0]))
    log.info(f"jackknife: t critical value {tq:.3f} with {Ee - 1} df")
    # E58b context: coastal shares of T and C rows in the primary sample
    s = p0.keep & main_ep[p0.e]
    log.info(f"coastal share, primary sample: T {coastal[s & T].mean():.4f}, C {coastal[s & C].mean():.4f}")
    nc = A["E58b_bukan_pesisir"]
    log.info("E58b non-coastal contrast by episode (pp): "
             + " ".join(f"{ep[i]}:{100 * nc[i]:.2f}" for i in np.where(main_ep)[0]))
    # E58e missing conf_any in 2008 (wave index 1)
    for epn in (64, 84):
        e_ = int(np.where(ep == epn)[0][0])
        for nm, M in (("T", T), ("C", C)):
            sel = M & p0.keep & (p0.e == e_)
            miss = np.isnan(Yc[p0.u[sel], 1])
            log.info(f"E58e episode {epn} {nm}: units {int(sel.sum()):,}, conf_any missing in 2008 {int(miss.sum())}")
    m08 = np.isnan(Yc[:, 1]) & ~np.isnan(np.nanmax(np.where(np.isnan(Yc), -1, Yc), axis=1))
    log.info(f"E58e all design units: missing in 2008 {int(np.isnan(Yc[:, 1]).sum()):,} of {len(S.units):,} "
             f"(of which with another wave observed {int(m08.sum()):,})")


if __name__ == "__main__":
    main()
