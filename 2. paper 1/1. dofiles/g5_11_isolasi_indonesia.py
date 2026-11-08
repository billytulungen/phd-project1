"""
g5_11_isolasi_indonesia.py
--------------------------
EKSPLORATIF E45-E47 (log_deviasi.md, 8 Nov 2026): isolasi efek gempa pada desain desa Indonesia (8 episode utama).
  E45  2SLS: perubahan conf_any desa pada MMI, instrumen log jarak hiposentral ke gempa utama episode; FE episode,
       bobot 1/n_e, SE klaster kabupaten (dan klaster episode); juga RI atas pasangan gelombang plasebo.
  E46  tanpa Lombok dan Palu 2018 (gelombang sesudah = 2021, COVID; Palu juga tsunami); varian: tanpa desa pesisir Palu.
  E47  pembanding dicocokkan: per desa T hingga 3 desa C di episode dan provinsi sama, riwayat perkelahian massal sama
       (pernah ada di gelombang sebelum gelombang pra), log penduduk terdekat.
Modul beku diimpor tanpa diubah. RI 1.000 pasangan plasebo (seed 20261108). Keluaran agregat saja.

Output: 5. output/tables/g5_11_isolasi_indonesia.csv; log 2. log/g5_11_isolasi_indonesia.log
"""
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402
import indonesia_desain as idd  # noqa: E402
from g5_10_isolasi_global import iv  # noqa: E402

PR = gd.PROJECT_ROOT
CD = PR / "4. cleandata"
K, SEED = 1000, 20261108
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_11_isolasi_indonesia.log", mode="w"),
                              logging.StreamHandler(sys.stdout)], force=True)   # replaces g5_10's handlers set at import
log = logging.getLogger("g5_11")


def main() -> None:
    assert gd.pap_beku()
    S = idd.bangun()
    R = S.rows.copy()
    nT = R[R.band == "T"].groupby("e").size().reindex(range(len(S.eps)), fill_value=0).to_numpy()
    main_ep = (nT >= 10) & (S.eps.horizon_bln.to_numpy() >= 6.0)
    # geography: unit points, main-event hypocentre
    U = pd.read_parquet(CD / "units_titik.parquet", columns=["unit_id", "lon", "lat"]).set_index("unit_id")
    M = pd.read_parquet(CD / "mmi_gempa_ringkas.parquet").set_index("event_id")
    ev = S.eps.main_event.map(lambda x: x)
    hy = M.loc[ev, ["lat", "lon", "depth_km"]].reset_index(drop=True)
    uid = S.units[R.u.to_numpy()]
    lat, lon = U.reindex(uid).lat.to_numpy(), U.reindex(uid).lon.to_numpy()
    e = R.e.to_numpy()
    dkm = gd.haversine_km(lat, lon, hy.lat.to_numpy()[e], hy.lon.to_numpy()[e])
    lz = np.log(np.maximum(np.sqrt(dkm ** 2 + hy.depth_km.fillna(10).to_numpy()[e] ** 2), 1.0))
    # covariates: kabupaten, coastal, population, conflict history
    c = pd.read_parquet(CD / "crosswalk_unit_induk2005.parquet", columns=["wave", "code", "unit_id"])
    c = c[c.wave == 2005].dropna()
    kab = c.assign(k=c.code.str[:4]).groupby("unit_id").k.agg(lambda x: x.mode().iat[0])
    kabc = pd.Series(uid).map(kab).fillna("NA").astype("category").cat.codes.to_numpy()
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave", "coastal", "pop_m", "pop_f"])
    P = P[P.unit_id.isin(S.units)]
    coastal = P.groupby("unit_id").coastal.max().reindex(uid).fillna(0).to_numpy()
    pop = (P.pop_m + P.pop_f).groupby(P.unit_id).mean().reindex(uid).to_numpy()
    lpop = np.log1p(np.nan_to_num(pop, nan=np.nanmedian(pop)))
    band = R.band.to_numpy()
    T, C = band == "T", band == "C"
    fpd = np.isin(band, ["T", "VI", "C"])
    mmi = R.mmi.to_numpy(dtype=float)
    adm1 = R.adm1.fillna("NA").to_numpy()
    ep = S.eps.ep.to_numpy()
    no_lp = ~np.isin(ep, [128, 129])
    palu_coast = (ep[e] == 129) & (coastal == 1)
    Ty = S.Y["conf_any"]

    def history(p):
        """1 if a mass fight was reported in any wave before the pre wave of this assignment."""
        h = np.zeros(len(R))
        for k in range(len(idd.WAVES)):
            m_ = p.jr > k
            h[m_] = np.maximum(h[m_], np.nan_to_num(Ty[p.u[m_], k]))
        return h

    def stats(p):
        dy = p.delta("conf_any")
        out = {}
        base = p.kontras(dy, T, C)
        out["E46_tanpa_lombok_palu"] = np.where(main_ep & no_lp, base, np.nan)
        out["E46_tanpa_desa_pesisir_palu"] = np.where(main_ep, p.kontras(dy, T & ~palu_coast, C & ~palu_coast), np.nan)
        # E47 matched
        hist = history(p)
        ok = ~np.isnan(dy) & p.keep
        d = np.full(len(S.eps), np.nan)
        for e_ in np.where(main_ep)[0]:
            ti = np.where(T & ok & (e == e_))[0]
            ci = np.where(C & ok & (e == e_))[0]
            if len(ti) == 0 or len(ci) == 0:
                continue
            tv, cv = [], []
            for i in ti:
                cand = ci[(adm1[ci] == adm1[i]) & (hist[ci] == hist[i])]
                if len(cand) == 0:
                    continue
                nn = cand[np.argsort(np.abs(lpop[cand] - lpop[i]))[:3]]
                tv.append(dy[i])
                cv.append(dy[nn].mean())
            if tv:
                d[e_] = np.mean(tv) - np.mean(cv)
        out["E47_pembanding_dicocokkan"] = d
        # E45 IV
        sel = fpd & ok & main_ep[e]
        ne = np.bincount(e[sel], minlength=len(S.eps))
        w = 1.0 / ne[e[sel]]
        r = iv(dy[sel], mmi[sel], lz[sel], e[sel], w, cl=kabc[sel])
        r_ep = iv(dy[sel], mmi[sel], lz[sel], e[sel], w)
        return out, r, r_ep, int(sel.sum())
    A, IVa, IVe, nsel = stats(idd.Pasangan(S, S.eps.j.to_numpy(), actual_ok=True))
    rng = np.random.default_rng(SEED)
    D, Div = [], []
    for _ in range(K):
        o, r, _, _ = stats(idd.Pasangan(S, idd.undi_plasebo(S, rng)))
        D.append({k: np.nanmean(v) if (~np.isnan(v)).any() else np.nan for k, v in o.items()})
        Div.append(r["beta"])
    D = pd.DataFrame(D)
    rows = []
    for k, v in A.items():
        okv = ~np.isnan(v)
        est = float(np.nanmean(v))
        se = float(D[k].std(ddof=1))
        loo = [np.nanmean(np.where(np.arange(len(v)) == i, np.nan, v)) for i in np.where(okv)[0]]
        rows.append(dict(estimand=k, estimasi=est, n=int(okv.sum()), se_ri=se, ci_lo=est - 1.959964 * se,
                         ci_hi=est + 1.959964 * se,
                         p_ri=float(np.mean(np.abs(D[k] - D[k].mean()) >= abs(est - D[k].mean()))),
                         loo_min=float(np.min(loo)) if len(loo) > 1 else np.nan,
                         loo_max=float(np.max(loo)) if len(loo) > 1 else np.nan, catatan=""))
    se_ri = float(np.nanstd(Div, ddof=1))
    rows.append(dict(estimand="E45_2SLS_per_MMI_desa", estimasi=IVa["beta"], n=nsel, se_ri=se_ri,
                     ci_lo=IVa["beta"] - 1.959964 * IVa["se_beta"], ci_hi=IVa["beta"] + 1.959964 * IVa["se_beta"],
                     p_ri=float(np.mean(np.abs(np.array(Div) - np.nanmean(Div)) >= abs(IVa["beta"] - np.nanmean(Div)))),
                     loo_min=np.nan, loo_max=np.nan,
                     catatan=f"first stage pi={IVa['pi']:.3f} (SE kab {IVa['se_pi']:.3f}, F={IVa['F']:.1f}; "
                             f"F with episode clusters {IVe['F']:.1f}); reduced form {IVa['rho']:.4f} "
                             f"(SE {IVa['se_rho']:.4f}); beta SE kab {IVa['se_beta']:.4f}, episode "
                             f"{IVe['se_beta']:.4f}, RI {se_ri:.4f}"))
    O = pd.DataFrame(rows)
    O.to_csv(PR / "5. output" / "tables" / "g5_11_isolasi_indonesia.csv", index=False)
    pd.set_option("display.width", 250)
    log.info("\n" + O.drop(columns=["catatan"]).round(4).to_string(index=False))
    log.info("E45 note: " + O.catatan.iat[-1])


if __name__ == "__main__":
    main()
