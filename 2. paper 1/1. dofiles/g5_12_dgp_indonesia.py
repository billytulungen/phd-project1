"""
g5_12_dgp_indonesia.py
----------------------
EKSPLORATIF E48-E52 (log_deviasi.md, 8 Nov 2026 17:40): proses pembangkit data PODES pada desain desa Indonesia.
  E48  linimasa per episode: jendela ingatan konflik pra/sesudah (bulan relatif terhadap gempa), apakah gempa masuk
       jendela ingatan pertanyaan bencana gelombang sesudah, irisan jendela konflik dengan masa COVID (2020-03..2021-12)
  E49  kontras T-C dalam perubahan indikator conf_any kosong (pencatatan diferensial)
  E50  kontras utama hanya pada episode yang jendela konflik pra dan sesudahnya di luar masa COVID
  E51  tahap pertama (eq_rep_any) hanya pada episode yang tanggal gempanya masuk jendela ingatan bencana gelombang sesudah
  E52  keseimbangan desa T vs C di gelombang pra (deskriptif)
Jendela ingatan bencana dari kuesioner desa: 2005/2008/2011 "3 tahun terakhir"; 2014 kolom 2011-2013; 2018 2015-2017;
2021 2020 s.d. Mei 2021; 2024 2023 s.d. Apr 2024. Konflik: "selama setahun terakhir" di semua gelombang.
Modul beku diimpor tanpa diubah. RI 1.000 pasangan plasebo (seed 20261108). Keluaran agregat saja.

Output: 5. output/tables/g5_12_dgp_linimasa.csv, g5_12_dgp_indonesia.csv, g5_12_keseimbangan.csv;
        log 2. log/g5_12_dgp_indonesia.log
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
K, SEED = 1000, 20261108
DAY = 30.44
COVID = (pd.Timestamp("2020-03-01"), pd.Timestamp("2021-12-31"))
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_12_dgp_indonesia.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g5_12")


def disaster_window(wave: int, enum_start: pd.Timestamp) -> tuple:
    """Recall window of the village disaster question in the questionnaire of this wave."""
    fixed = {2014: ("2011-01-01", "2013-12-31"), 2018: ("2015-01-01", "2017-12-31"),
             2021: ("2020-01-01", "2021-05-31"), 2024: ("2023-01-01", "2024-04-30")}
    if wave in fixed:
        return tuple(pd.Timestamp(x) for x in fixed[wave])
    return enum_start - pd.DateOffset(years=3), enum_start


def overlaps(a, b, c, d) -> bool:
    return (a <= d) and (c <= b)


def main() -> None:
    assert gd.pap_beku()
    S = idd.bangun()
    R = S.rows
    E = S.eps
    nT = R[R.band == "T"].groupby("e").size().reindex(range(len(E)), fill_value=0).to_numpy()
    main_ep = (nT >= 10) & (E.horizon_bln.to_numpy() >= 6.0)
    es, ws = S.enum.enum_start, S.enum.win_start
    prov = R[R.band == "T"].groupby("e").adm1.agg(lambda x: x.mode().iat[0] if x.notna().any() else "")

    # E48 timeline
    rows = []
    for i, r in E.iterrows():
        j, t = int(r.j), r.start
        pre_a, pre_b, post_a, post_b = ws[j], es[j], ws[j + 1], es[j + 1]
        da, db = disaster_window(idd.WAVES[j + 1], es[j + 1])
        rows.append(dict(ep=r.ep, provinsi=prov.get(i, ""), tanggal=t.date(), utama=bool(main_ep[i]),
                         gel_pra=idd.WAVES[j], gel_sesudah=idd.WAVES[j + 1],
                         pra_dari=(pre_a - t).days / DAY, pra_sampai=(pre_b - t).days / DAY,
                         sesudah_dari=(post_a - t).days / DAY, sesudah_sampai=(post_b - t).days / DAY,
                         gempa_di_ingatan_bencana=bool(da <= t <= db),
                         covid_pra=overlaps(pre_a, pre_b, *COVID), covid_sesudah=overlaps(post_a, post_b, *COVID),
                         n_T=int(nT[i])))
    L = pd.DataFrame(rows)
    L.to_csv(TB / "g5_12_dgp_linimasa.csv", index=False)
    pd.set_option("display.width", 250)
    log.info("E48 timeline (months relative to the quake)\n" + L.round(1).to_string(index=False))
    no_covid = ~(L.covid_pra | L.covid_sesudah).to_numpy()
    in_recall = L.gempa_di_ingatan_bencana.to_numpy()

    # E49 needs a missingness matrix; added to a copy of the outcome dict, frozen module untouched
    S.Y["miss_conf"] = np.isnan(S.Y["conf_any"]).astype(float)
    band = R.band.to_numpy()
    T, C = band == "T", band == "C"

    def stats(p):
        out = {}
        dy = p.delta("conf_any")
        base = p.kontras(dy, T, C)
        out["E49_kontras_conf_kosong"] = np.where(main_ep, p.kontras(p.delta("miss_conf"), T, C), np.nan)
        out["E50_tanpa_covid"] = np.where(main_ep & no_covid, base, np.nan)
        fs = p.kontras(p.delta("eq_rep_any"), T, C)
        out["E51_tahap_pertama_gempa_dalam_ingatan"] = np.where(main_ep & in_recall, fs, np.nan)
        out["ref_tahap_pertama_utama"] = np.where(main_ep, fs, np.nan)
        out["ref_utama"] = np.where(main_ep, base, np.nan)
        return out
    A = stats(idd.Pasangan(S, E.j.to_numpy(), actual_ok=True))
    rng = np.random.default_rng(SEED)
    D = []
    for _ in range(K):
        o = stats(idd.Pasangan(S, idd.undi_plasebo(S, rng)))
        D.append({k: np.nanmean(v) if (~np.isnan(v)).any() else np.nan for k, v in o.items()})
    D = pd.DataFrame(D)
    out = []
    for k, v in A.items():
        okv = ~np.isnan(v)
        est = float(np.nanmean(v))
        se = float(D[k].std(ddof=1))
        loo = [np.nanmean(np.where(np.arange(len(v)) == i, np.nan, v)) for i in np.where(okv)[0]]
        out.append(dict(estimand=k, estimasi=est, n_episode=int(okv.sum()),
                        episode=" ".join(str(x) for x in E.ep[okv]), se_ri=se, ci_lo=est - 1.959964 * se,
                        ci_hi=est + 1.959964 * se,
                        p_ri=float(np.mean(np.abs(D[k] - D[k].mean()) >= abs(est - D[k].mean()))),
                        mean_plasebo=float(D[k].mean()),
                        loo_min=float(np.min(loo)) if len(loo) > 1 else np.nan,
                        loo_max=float(np.max(loo)) if len(loo) > 1 else np.nan))
    O = pd.DataFrame(out)
    O.to_csv(TB / "g5_12_dgp_indonesia.csv", index=False)
    log.info("E49-E51\n" + O.round(4).to_string(index=False))
    p0 = idd.Pasangan(S, E.j.to_numpy(), actual_ok=True)
    for nm, M in (("T", T), ("C", C)):
        sel = M & p0.keep & main_ep[p0.e]
        log.info(f"conf_any missing, {nm} villages of primary episodes: pre "
                 f"{np.isnan(S.Y['conf_any'][p0.u[sel], p0.jr[sel]]).mean():.4f}, post "
                 f"{np.isnan(S.Y['conf_any'][p0.u[sel], p0.jr[sel] + 1]).mean():.4f} (n={int(sel.sum())})")

    # E52 balance at the pre wave, actual pairs, primary episodes
    uid = S.units[p0.u]
    U = pd.read_parquet(CD / "units_titik.parquet", columns=["unit_id", "lon", "lat"]).set_index("unit_id")
    M_ = pd.read_parquet(CD / "mmi_gempa_ringkas.parquet").set_index("event_id")
    hy = M_.loc[E.main_event, ["lat", "lon", "depth_km"]].reset_index(drop=True)
    e = p0.e
    dkm = gd.haversine_km(U.reindex(uid).lat.to_numpy(), U.reindex(uid).lon.to_numpy(),
                          hy.lat.to_numpy()[e], hy.lon.to_numpy()[e])
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave", "coastal", "pop_m", "pop_f"])
    P = P[P.unit_id.isin(S.units)]
    pop05 = P[P.wave == 2005].assign(p=lambda d: d.pop_m + d.pop_f).set_index("unit_id").p
    coastal = P.groupby("unit_id").coastal.max()
    Yc = S.Y["conf_any"]
    hist = np.full(len(R), np.nan)
    for k in range(len(idd.WAVES)):
        m = p0.jr > k
        col = Yc[p0.u[m], k]
        hist[m] = np.fmax(np.nan_to_num(hist[m], nan=-1), col)
    hist[hist < 0] = np.nan
    X = {"Mass fight in the pre-wave year": Yc[p0.u, p0.jr],
         "Mass fight in any earlier wave": hist,
         "Log population, 2005": np.log(pop05.reindex(uid).to_numpy()),
         "Coastal village": coastal.reindex(uid).to_numpy(dtype=float),
         "Hypocentral distance (km)": np.sqrt(dkm ** 2 + hy.depth_km.fillna(10).to_numpy()[e] ** 2)}
    bal = []
    for nm, x in X.items():
        mt, mc, sd = [], [], []
        for e_ in np.where(main_ep)[0]:
            a = x[T & p0.keep & (e == e_)]
            b = x[C & p0.keep & (e == e_)]
            a, b = a[~np.isnan(a)], b[~np.isnan(b)]
            if len(a) == 0 or len(b) == 0:
                continue
            mt.append(a.mean())
            mc.append(b.mean())
            sd.append(np.sqrt((a.var(ddof=1) if len(a) > 1 else 0) / 2 + b.var(ddof=1) / 2))
        mt, mc, sd = map(np.array, (mt, mc, sd))
        std = np.where(sd > 0, (mt - mc) / np.where(sd > 0, sd, 1), np.nan)
        bal.append(dict(variabel=nm, rata_T=mt.mean(), rata_C=mc.mean(), beda_standar=float(np.nanmean(std)),
                        n_episode=len(mt)))
    B = pd.DataFrame(bal)
    B.to_csv(TB / "g5_12_keseimbangan.csv", index=False)
    log.info("E52 balance (equal-weight averages over primary episodes)\n" + B.round(3).to_string(index=False))

    # national share of units reporting a mass fight, by wave (descriptive, no exposure; log_deviasi 18:25)
    N = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave", "conf_any"])
    N = N[N.wave.isin(idd.WAVES)].groupby("wave").agg(satuan=("unit_id", "nunique"), konflik=("conf_any", "mean"),
                                                      kosong=("conf_any", lambda x: x.isna().mean()))
    N.to_csv(TB / "g5_12_konflik_nasional.csv")
    log.info("national share reporting a mass fight, by wave\n" + N.round(4).to_string())


if __name__ == "__main__":
    main()
