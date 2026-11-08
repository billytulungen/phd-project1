"""
g5_10_isolasi_global.py
-----------------------
EKSPLORATIF E38-E44 (log_deviasi.md, 8 Nov 2026): isolasi efek gempa pada desain global.
  E38  2SLS di dalam urutan: perubahan Y1 sel pada MMI, instrumen log jarak hiposentral (FE urutan, bobot 1/n_s,
       SE klaster urutan); juga RI atas tanggal plasebo.
  E39  bentuk tereduksi biner: T-hat = MMI prediksi jarak >= 7, C-hat = 4-6 (regresi MMI ~ log jarak per urutan).
  E40  tanpa urutan bertanda tsunami (ComCat). E41 tanpa urutan yang jendelanya bersinggungan COVID 2020-03..2021-12.
  E42  urutan Indonesia (sel Indonesia) tanpa Aceh 2004 dan Nias 2005.
  E43  pembanding dicocokkan: per sel T hingga 3 sel C di urutan dan negara sama, strata riwayat konflik [-120,-37]
       sama, log penduduk terdekat.
  E44  uji pelaporan: jumlah sumber per kejadian dan pangsa lokasi presisi, T vs C, pra vs sesudah (bootstrap urutan).
Modul beku diimpor tanpa diubah. RI 1.000 tanggal plasebo (seed 20261107); bootstrap seed 20261109.

Output: 5. output/tables/g5_10_isolasi_global.csv; log 2. log/g5_10_isolasi_global.log
"""
import json
import logging
import sys
import zipfile

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402

PR = gd.PROJECT_ROOT
K, SEED, B = 1000, 20261107, 2000
COVID0, COVID1 = (pd.Period("2020-03", "M") - gd.M0).n, (pd.Period("2021-12", "M") - gd.M0).n
ACEH_NIAS = {"official20041226005853450_30", "official20050328160936530_30"}
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_10_isolasi_global.log", mode="w", delay=True),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g5_10")


def tsunami_flags() -> dict:
    out = {}
    for f in sorted((PR / "00. input" / "usgs_comcat_global_m55_1989_2024" / "search").glob("*.geojson")):
        for ft in json.load(open(f))["features"]:
            out[ft["id"]] = int(ft["properties"].get("tsunami") or 0)
    return out


def iv(y, x, z, s, w, cl=None):
    """Weighted 2SLS of y on x instrumented by z with fixed effects for groups s; cluster-robust SE by cl (default s)."""
    cl = s if cl is None else cl

    def dm(v):
        sw = np.bincount(s, weights=w)
        m = np.bincount(s, weights=w * v) / np.where(sw > 0, sw, 1)
        return v - m[s]
    yt, xt, zt = dm(y), dm(x), dm(z)
    szz = np.sum(w * zt * zt)
    pi = np.sum(w * zt * xt) / szz
    rho = np.sum(w * zt * yt) / szz
    beta = rho / pi
    e = xt - pi * zt
    u = yt - beta * xt
    se_pi = np.sqrt(np.sum(np.bincount(cl, weights=w * zt * e) ** 2)) / szz
    se_rho = np.sqrt(np.sum(np.bincount(cl, weights=w * zt * (yt - rho * zt)) ** 2)) / szz
    se_b = np.sqrt(np.sum(np.bincount(cl, weights=w * zt * u) ** 2)) / abs(np.sum(w * zt * xt))
    return dict(pi=pi, se_pi=se_pi, F=(pi / se_pi) ** 2, rho=rho, se_rho=se_rho, beta=beta, se_beta=se_b)


def main() -> None:
    assert gd.pap_beku()
    S = gd.bangun("0.5")
    R = S.rows
    E = pd.read_parquet(gd.CD / "global_gempa.parquet")
    main_ev = E[E.is_main].set_index("id")
    dep = S.seqs.seq_id.map(main_ev.depth_km).fillna(10).to_numpy()
    band = R.band.to_numpy()
    fp = np.isin(band, ["C", "VI", "VII", "VIII"])
    T, C = R["T"].to_numpy(), band == "C"
    hd = np.sqrt(R.dist_km.to_numpy() ** 2 + dep[R.s.to_numpy()] ** 2)
    lz = np.log(np.maximum(hd, 1.0))
    mmi = R.mmi.to_numpy(dtype=float)
    # E39: per-sequence fitted MMI from log hypocentral distance (exposure only)
    fit = np.full(len(R), np.nan)
    for s_, idx in pd.Series(np.arange(len(R))[fp]).groupby(R.s.to_numpy()[fp]):
        ii = idx.to_numpy()
        if len(ii) >= 3 and np.ptp(lz[ii]) > 0:
            b1, b0 = np.polyfit(lz[ii], mmi[ii], 1)
            fit[ii] = b0 + b1 * lz[ii]
    That, Chat = fp & (fit >= 7), fp & (fit >= 4) & (fit < 6)
    # E40, E41, E42 sequence masks
    ts = tsunami_flags()
    seq_ts = E.assign(ts=E.id.map(ts).fillna(0)).groupby("seq_id").ts.max()
    no_ts = ~S.seqs.seq_id.map(seq_ts).fillna(0).astype(bool).to_numpy()
    m = S.seqs.month.to_numpy()
    no_covid = (m + 35 < COVID0) | (m - 36 > COVID1)
    ctry = R[R["T"]].sort_values("pop", ascending=False).drop_duplicates("s").set_index("s").iso3
    idn_seq = np.array([ctry.get(s, "") == "IDN" for s in S.seqs.index])
    idn_row = (R.iso3.fillna(R.iso3_cell) == "IDN").to_numpy()
    no_an = ~S.seqs.seq_id.isin(ACEH_NIAS).to_numpy()
    log.info(f"sequences: tsunami-flagged {int((~no_ts).sum())}; COVID-overlapping {int((~no_covid).sum())}; "
             f"Indonesian {int(idn_seq.sum())}; T-hat cells {int(That.sum())}, C-hat {int(Chat.sum())}")
    a = gd.luaran(S, "n_all")
    lpop = np.log1p(R["pop"].fillna(0).to_numpy())
    iso = R.iso3.fillna(R.iso3_cell).to_numpy()
    s_arr = R.s.to_numpy()
    Tidx_by_s = pd.Series(np.where(T)[0]).groupby(s_arr[T]).apply(np.array).to_dict()
    Cidx_by_s = pd.Series(np.where(C)[0]).groupby(s_arr[C]).apply(np.array).to_dict()

    def matched(t, Y1):
        prone = t.prone()
        d = np.full(t.nS, np.nan)
        for s_, ti in Tidx_by_s.items():
            ti = ti[t.keep[ti]]
            ci = Cidx_by_s.get(s_, np.array([], int))
            ci = ci[t.keep[ci]]
            if len(ti) == 0 or len(ci) == 0:
                continue
            tv, cv = [], []
            for i in ti:
                cand = ci[(iso[ci] == iso[i]) & (prone[ci] == prone[i])]
                if len(cand) == 0:
                    continue
                nn = cand[np.argsort(np.abs(lpop[cand] - lpop[i]))[:3]]
                tv.append(Y1[i])
                cv.append(Y1[nn].mean())
            if tv:
                d[s_] = np.mean(tv) - np.mean(cv)
        return d

    def run(t):
        Y1 = t.win(a, 0, 35, "any") - t.win(a, -36, -1, "any")
        base = t.kontras(Y1, T, C)
        out = {"E39_bentuk_tereduksi_jarak": t.kontras(Y1, That, Chat),
               "E40_tanpa_tsunami": np.where(no_ts, base, np.nan),
               "E41_tanpa_covid": np.where(no_covid, base, np.nan),
               "E43_pembanding_dicocokkan": matched(t, Y1)}
        k0 = t.keep.copy()
        t.keep = k0 & idn_seq[t.s] & idn_row
        out["E42_indonesia_tanpa_aceh_nias"] = np.where(no_an, t.kontras(Y1, T, C), np.nan)
        t.keep = k0
        sel = fp & t.keep
        ns = np.bincount(t.s[sel], minlength=t.nS)
        w = 1.0 / ns[t.s[sel]]
        r = iv(Y1[sel], mmi[sel], lz[sel], t.s[sel], w)
        return out, r
    act = S.seqs.month.to_numpy()
    A, IVa = run(gd.Tanggal(S, act, actual_ok=True))
    rng = np.random.default_rng(SEED)
    D, Div = [], []
    for k in range(K):
        o, r = run(gd.Tanggal(S, rng.integers(gd.LO, gd.HI + 1, size=len(act))))
        D.append({kk: np.nanmean(v) for kk, v in o.items()})
        Div.append(r["beta"])
        if (k + 1) % 250 == 0:
            log.info(f"  RI {k + 1}/{K}")
    D = pd.DataFrame(D)
    rb = np.random.default_rng(20261109)
    rows = []
    for kk, v in A.items():
        ok = ~np.isnan(v)
        est = float(np.nanmean(v))
        se = float(D[kk].std(ddof=1))
        bs = v[ok][rb.integers(0, ok.sum(), size=(B, ok.sum()))].mean(axis=1)
        rows.append(dict(estimand=kk, estimasi=est, n=int(ok.sum()), se_ri=se, ci_lo=est - 1.959964 * se,
                         ci_hi=est + 1.959964 * se,
                         p_ri=float(np.mean(np.abs(D[kk] - D[kk].mean()) >= abs(est - D[kk].mean()))),
                         mean_plasebo=float(D[kk].mean()), ci_boot_lo=float(np.percentile(bs, 2.5)),
                         ci_boot_hi=float(np.percentile(bs, 97.5)), catatan=""))
    se_iv_ri = float(np.std(Div, ddof=1))
    rows.append(dict(estimand="E38_2SLS_per_MMI", estimasi=IVa["beta"], n=int(len(S.seqs)), se_ri=se_iv_ri,
                     ci_lo=IVa["beta"] - 1.959964 * IVa["se_beta"], ci_hi=IVa["beta"] + 1.959964 * IVa["se_beta"],
                     p_ri=float(np.mean(np.abs(np.array(Div) - np.mean(Div)) >= abs(IVa["beta"] - np.mean(Div)))),
                     mean_plasebo=float(np.mean(Div)), ci_boot_lo=IVa["beta"] - 1.959964 * se_iv_ri,
                     ci_boot_hi=IVa["beta"] + 1.959964 * se_iv_ri,
                     catatan=f"first stage pi={IVa['pi']:.3f} (SE {IVa['se_pi']:.3f}, F={IVa['F']:.1f}); "
                             f"reduced form {IVa['rho']:.4f} (SE {IVa['se_rho']:.4f}); CI = cluster SE; "
                             f"ci_boot = RI SE"))
    rows += reporting_test(S, T, C)
    O = pd.DataFrame(rows)
    O.to_csv(PR / "5. output" / "tables" / "g5_10_isolasi_global.csv", index=False)
    pd.set_option("display.width", 250)
    log.info("\n" + O.drop(columns=["catatan"]).round(4).to_string(index=False))
    log.info("E38 note: " + O.loc[O.estimand == "E38_2SLS_per_MMI", "catatan"].iat[0])


def reporting_test(S, T, C) -> list:
    """E44: change in sources per event and share precisely located, T vs C cells, within sequence (bootstrap)."""
    with zipfile.ZipFile(PR / "00. input" / "ucdp_ged" / "raw" / "ged261-csv.zip") as z:
        with z.open("GEDEvent_v26_1.csv") as f:
            G = pd.read_csv(f, usecols=["priogrid_gid", "date_start", "number_of_sources", "where_prec"],
                            low_memory=False)
    G = G.dropna(subset=["priogrid_gid"])
    G["mi"] = pd.to_datetime(G.date_start).dt.to_period("M").map(lambda p: (p - gd.M0).n)
    G["src"] = pd.to_numeric(G.number_of_sources, errors="coerce")
    G["prec"] = (G.where_prec <= 2).astype(float)
    t = gd.Tanggal(S, S.seqs.month.to_numpy(), actual_ok=True)
    R = S.rows.assign(keep=t.keep, d=t.d, grp=np.where(T, "T", np.where(C, "C", "")))
    R = R[R.keep & (R.grp != "")][["s", "unit", "d", "grp"]]
    J = R.merge(G.rename(columns={"priogrid_gid": "unit"}), on="unit")
    J["rel"] = J.mi - J.d
    J = J[(J.rel >= -36) & (J.rel <= 35)]
    J["post"] = J.rel >= 0
    out = []
    rb = np.random.default_rng(20261109)
    for var in ("src", "prec"):
        g = J.groupby(["s", "grp", "post"])[var].mean().unstack(["grp", "post"])
        need = [("T", True), ("T", False), ("C", True), ("C", False)]
        g = g.dropna(subset=[c for c in need if c in g.columns])
        if not all(c in g.columns for c in need) or len(g) == 0:
            out.append(dict(estimand=f"E44_pelaporan_{var}", estimasi=np.nan, n=0, catatan="tidak cukup data"))
            continue
        dd = ((g[("T", True)] - g[("T", False)]) - (g[("C", True)] - g[("C", False)])).to_numpy()
        bs = dd[rb.integers(0, len(dd), size=(B, len(dd)))].mean(axis=1)
        base = float(g[("T", False)].mean())
        out.append(dict(estimand=f"E44_pelaporan_{var}", estimasi=float(dd.mean()), n=len(dd), se_ri=np.nan,
                        ci_lo=float(np.percentile(bs, 2.5)), ci_hi=float(np.percentile(bs, 97.5)), p_ri=np.nan,
                        mean_plasebo=np.nan, ci_boot_lo=float(np.percentile(bs, 2.5)),
                        ci_boot_hi=float(np.percentile(bs, 97.5)),
                        catatan=f"sequences with events in all four groups; pre-period T mean {base:.3f}"))
    return out


if __name__ == "__main__":
    main()
