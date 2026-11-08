"""
g5_08_acled_global.py
---------------------
EKSPLORATIF E31-E34 (log_deviasi.md, 8 Nov 2026): ACLED global (unduhan API 8 Nov 2026, jendela jejak gempa) sebagai
luaran desain global. Kontras sama dengan H1 (T = MMI >= VII vs C = IV-V di urutan yang sama, indikator >= 1 kejadian
di sel 0,5 derajat, bulan [0, 35] vs [-36, -1]), dibatasi pada sel yang negaranya tercakup ACLED untuk seluruh jendela
(daftar cakupan resmi ACLED) dan urutan yang negara utamanya tercakup pada tanggal aktual. RI: 1.000 tanggal plasebo
(seed 20261107) diambil per urutan dari bulan yang jendelanya tercakup untuk negara utama urutan itu.

Input : 00. input/acled_global/acled_global_1997-01-01_2025-11-08_unduh_2026-11-08.csv.gz (all countries, all
        events; the earlier footprint-window file was incomplete, see log_deviasi), acled_cakupan_negara_2026-11-08.csv;
        4. cleandata/global_*.parquet; Natural Earth (nama negara)
Output: 5. output/tables/g5_08_acled_global.csv; log 2. log/g5_08_acled_global.log
"""
import logging
import sys

import geopandas as gpd
import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402

PR = gd.PROJECT_ROOT
IN = PR / "00. input" / "acled_global"
LAST = (pd.Period("2025-10", "M") - gd.M0).n           # last month with complete lagged ACLED data
FULL = "acled_global_1997-01-01_2025-11-08_unduh_2026-11-08.csv.gz"   # full download, all countries (log_deviasi)
K, SEED, B = 1000, 20261107, 2000
POL = {"Battles", "Explosions/Remote violence", "Violence against civilians"}
DEM = {"Protests", "Riots"}
NAME_FIX = {"Dem. Rep. Congo": "Democratic Republic of Congo", "Congo": "Republic of Congo", "Bosnia and Herz.":
            "Bosnia and Herzegovina", "Dominican Rep.": "Dominican Republic", "Solomon Is.": "Solomon Islands",
            "N. Mariana Is.": "Northern Mariana Islands", "Turks and Caicos Is.": "Turks and Caicos Islands",
            "Somaliland": "Somalia", "eSwatini": "eSwatini", "Eq. Guinea": "Equatorial Guinea",
            "Côte d'Ivoire": "Ivory Coast", "Timor-Leste": "East Timor", "Lao PDR": "Laos"}
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_08_acled_global.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g5_08")


def coverage_by_iso3() -> pd.Series:
    cov = pd.read_csv(IN / "acled_cakupan_negara_2026-11-08.csv")
    cov["m"] = cov.coverage_start.map(lambda s: (pd.Period(f"{s.split('/')[1]}-{int(s.split('/')[0]):02d}", "M")
                                                 - gd.M0).n)
    cm = dict(zip(cov.country, cov.m))
    ne = gpd.read_file(f"zip://{PR / '00. input' / 'usgs_comcat_global_m55_1989_2024' / 'aux_naturalearth' / 'ne_50m_admin_0_countries.zip'}")
    out = {}
    for r in ne.itertuples():
        for nm in (NAME_FIX.get(r.NAME, r.NAME), r.NAME, r.NAME_LONG, r.ADMIN):
            if nm in cm:
                out[r.ADM0_A3] = cm[nm]
                break
    s = pd.Series(out)
    log.info(f"coverage mapped for {len(s)} Natural Earth countries")
    return s


def acled_cumsum(S: gd.Sampel) -> dict:
    A = pd.read_csv(IN / FULL, usecols=["event_id_cnty", "event_date", "event_type", "latitude", "longitude",
                                       "geo_precision"], dtype={"event_id_cnty": str, "event_type": str})
    n0 = len(A)
    A = A.drop_duplicates("event_id_cnty")
    A = A[A.geo_precision.isin([1, 2])]
    A["gid"] = (np.floor((A.latitude + 90) / 0.5).astype(int) * 720 + np.floor((A.longitude + 180) / 0.5).astype(int) + 1)
    A["mi"] = pd.to_datetime(A.event_date).dt.to_period("M").map(lambda p: (p - gd.M0).n)
    A = A[A.gid.isin(S.units) & (A.mi >= 0) & (A.mi < gd.NM)]
    log.info(f"ACLED rows {n0:,}; unique, geo_precision 1-2, in sample cells: {len(A):,}")
    upos = pd.Series(np.arange(len(S.units)), index=S.units)
    out = {}
    for name, mask in (("all", np.ones(len(A), bool)), ("pol", A.event_type.isin(POL).to_numpy()),
                       ("dem", A.event_type.isin(DEM).to_numpy())):
        Y = np.zeros((len(S.units), gd.NM), dtype=np.int8)
        Y[upos.loc[A.gid[mask]].to_numpy(), A.mi[mask].to_numpy()] = 1
        cs = np.zeros((len(S.units), gd.NM + 1), dtype=np.int32)
        cs[:, 1:] = np.cumsum(Y, axis=1)
        out[name] = cs
    return out


def main() -> None:
    assert gd.pap_beku()
    S = gd.bangun("0.5")
    R = S.rows
    cov = coverage_by_iso3()
    iso = R.iso3.fillna(R.iso3_cell)
    row_cov = iso.map(cov).fillna(10 ** 6).to_numpy()            # uncovered country: never covered
    ctry = R[R["T"]].sort_values("pop", ascending=False).drop_duplicates("s").set_index("s").iso3
    seq_cov = S.seqs.index.map(ctry).map(cov).fillna(10 ** 6).to_numpy() if False else \
        np.array([cov.get(ctry.get(s, ""), 10 ** 6) for s in S.seqs.index])
    act = S.seqs.month.to_numpy()
    lo_s = np.maximum(gd.LO, seq_cov + 36)
    hi_s = np.minimum(gd.HI, LAST - 35)
    elig = (act - 36 >= seq_cov) & (act + 35 <= LAST)
    log.info(f"sequences eligible for ACLED (main country covered over the actual window): {int(elig.sum())} of {len(act)}")
    cs = acled_cumsum(S)
    T, C = R["T"].to_numpy(), (R.band == "C").to_numpy()

    def run(t: gd.Tanggal) -> dict:
        keep0 = t.keep.copy()
        t.keep = keep0 & elig[t.s] & (row_cov <= t.d - 36) & (t.d + 35 <= LAST)
        out = {}
        for k in ("all", "pol", "dem"):
            y = t.win(cs[k], 0, 35, "any") - t.win(cs[k], -36, -1, "any")
            out[k] = t.kontras(y, T, C)
        out["pt"] = t.kontras(t.win(cs["all"], -18, -1, "any") - t.win(cs["all"], -36, -19, "any"), T, C)
        pre = t.win(cs["all"], -36, -1, "any")
        M = T & t.keep
        sv = np.bincount(t.s[M], weights=pre[M], minlength=t.nS)
        n = np.bincount(t.s[M], minlength=t.nS)
        both = ~np.isnan(out["all"])
        out["base"] = float(np.mean(sv[both & (n > 0)] / n[both & (n > 0)])) if both.any() else np.nan
        out["nT"], out["nC"] = int((T & t.keep).sum()), int((C & t.keep).sum())
        t.keep = keep0
        return out
    A = run(gd.Tanggal(S, act, actual_ok=True))
    rng = np.random.default_rng(SEED)
    draws = []
    ok_range = hi_s >= lo_s
    for _ in range(K):
        dd = np.where(ok_range, rng.integers(np.where(ok_range, lo_s, gd.LO), np.where(ok_range, hi_s, gd.HI) + 1),
                      rng.integers(gd.LO, gd.HI + 1, size=len(act)))
        r = run(gd.Tanggal(S, dd))
        draws.append({k: np.nanmean(r[k]) for k in ("all", "pol", "dem", "pt")})
    D = pd.DataFrame(draws)
    rb = np.random.default_rng(20261109)
    rows = []
    names = {"all": "E31_ACLED_global_semua", "pol": "E32_ACLED_global_kekerasan_politik",
             "dem": "E33_ACLED_global_demonstrasi", "pt": "E34_ACLED_global_pra_tren"}
    for k, nm in names.items():
        v = A[k]
        okv = ~np.isnan(v)
        est = float(np.nanmean(v))
        se = float(np.nanstd(D[k], ddof=1))
        idx = rb.integers(0, okv.sum(), size=(B, okv.sum()))
        bs = v[okv][idx].mean(axis=1)
        rows.append(dict(estimand=nm, estimasi=est, n_urutan=int(okv.sum()), se_ri=se, ci_ri_lo=est - 1.959964 * se,
                         ci_ri_hi=est + 1.959964 * se,
                         p_ri=float(np.mean(np.abs(D[k] - D[k].mean()) >= abs(est - D[k].mean()))),
                         ci_boot_lo=float(np.percentile(bs, 2.5)), ci_boot_hi=float(np.percentile(bs, 97.5)),
                         dasar_pra_T=A["base"], sel_T=A["nT"], sel_C=A["nC"], mean_plasebo=float(D[k].mean()),
                         bias_per_se=float(abs(D[k].mean()) / se)))
    O = pd.DataFrame(rows)
    O.to_csv(PR / "5. output" / "tables" / "g5_08_acled_global.csv", index=False)
    used = S.seqs[~np.isnan(A["all"])]
    log.info(f"sequences used {len(used)}; countries {used.index.map(ctry).nunique()}; years "
             f"{pd.to_datetime(used.time).dt.year.value_counts().sort_index().to_dict()}")
    pd.set_option("display.width", 220)
    log.info("\n" + O.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
