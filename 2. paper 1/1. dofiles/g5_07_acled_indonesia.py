"""
g5_07_acled_indonesia.py
------------------------
EKSPLORATIF E27-E30 (log_deviasi.md, 8 Nov 2026): ACLED Indonesia (2015-01 s.d. 2025-10) sebagai luaran desain
pendamping desa, dengan waktu bulanan. Kejadian ditempatkan ke tepat satu satuan desa (titik-dalam-poligon; bila
tumpang tindih, poligon terkecil). Estimand: rata-rata atas episode (bobot sama) dari selisih T (MMI >= VII) - C (IV-V)
dalam perubahan indikator >= 1 kejadian antara bulan [0, 23] dan [-24, -1]. RI 1.000 tanggal plasebo (seed 20261108).

Input : 00. input/acled/acled_indonesia_2015-01-01_2025-10-07_downloaded_2026-10-07.csv; 4. cleandata/units_peta.gpkg,
        satuan_episode.parquet, episode.parquet (lewat indonesia_desain)
Output: 5. output/tables/g5_07_acled_indonesia.csv, g5_07_acled_episode.csv; log 2. log/g5_07_acled_indonesia.log
"""
import logging
import sys

import geopandas as gpd
import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402
import indonesia_desain as idd  # noqa: E402

PR = gd.PROJECT_ROOT
ACLED = PR / "00. input" / "acled" / "acled_indonesia_2015-01-01_2025-10-07_downloaded_2026-10-07.csv"
M0, M1 = pd.Period("2015-01", "M"), pd.Period("2025-09", "M")
NM = (M1 - M0).n + 1
W = 24
K, SEED = 1000, 20261108
VIOL = {"Riots", "Violence against civilians", "Battles", "Explosions/Remote violence"}
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_07_acled_indonesia.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g5_07")


def load_events(units: np.ndarray) -> dict:
    A = pd.read_csv(ACLED, low_memory=False, encoding="utf-8-sig")
    n0 = len(A)
    A = A[A.geo_precision.isin([1, 2])].copy()
    A["mi"] = pd.to_datetime(A.event_date).dt.to_period("M").map(lambda p: (p - M0).n)
    A = A[(A.mi >= 0) & (A.mi < NM)]
    G = gpd.read_file(PR / "4. cleandata" / "units_peta.gpkg")[["unit_id", "area_km2", "geometry"]]
    P = gpd.GeoDataFrame(A[["event_id_cnty", "event_type", "mi"]],
                         geometry=gpd.points_from_xy(A.longitude, A.latitude), crs="EPSG:4326")
    J = gpd.sjoin(P, G, how="left", predicate="within")
    J = J.sort_values("area_km2").drop_duplicates("event_id_cnty")
    log.info(f"ACLED rows {n0:,}; geo_precision 1-2 in 2015-01..2025-09: {len(A):,}; matched to a unit "
             f"{J.unit_id.notna().mean():.1%}; events in >1 polygon resolved to the smallest")
    J = J[J.unit_id.notna()]
    upos = pd.Series(np.arange(len(units)), index=units)
    J = J[J.unit_id.isin(units)]
    out = {}
    for name, mask in (("all", np.ones(len(J), bool)), ("viol", J.event_type.isin(VIOL).to_numpy()),
                       ("prot", (J.event_type == "Protests").to_numpy())):
        Y = np.zeros((len(units), NM), dtype=np.int8)
        Y[upos.loc[J.unit_id[mask]].to_numpy(), J.mi[mask].to_numpy()] = 1
        cs = np.zeros((len(units), NM + 1), dtype=np.int32)
        cs[:, 1:] = np.cumsum(Y, axis=1)
        out[name] = cs
        log.info(f"  {name}: events {int(mask.sum()):,}; unit-months with >= 1 event {int(Y.sum()):,}")
    return out


def main() -> None:
    assert gd.pap_beku()
    S = idd.bangun()
    R = S.rows
    eps = S.eps.copy()
    eps["m"] = eps.start.dt.to_period("M").map(lambda p: (p - M0).n)
    ok = (eps.m - W >= 0) & (eps.m + W - 1 < NM)
    E = eps[ok].reset_index(drop=True)
    log.info(f"episodes with full +-{W}-month windows: {len(E)}: " + ", ".join(f"{s:%Y-%m}" for s in E.start))
    Rr = R[R.ep.isin(E.ep) & R.band.isin(["T", "C"])].copy()
    Rr["e"] = Rr.ep.map(pd.Series(np.arange(len(E)), index=E.ep))
    units = S.units
    cs = load_events(units)
    sh = S.shocks.copy()
    sh["m"] = sh.start.dt.to_period("M").map(lambda p: (p - M0).n)
    u, e = Rr.u.to_numpy(), Rr.e.to_numpy()
    T = (Rr.band == "T").to_numpy()
    ep_of = Rr.ep.to_numpy()
    shp = sh[["u", "ep", "m"]].merge(Rr[["u", "ep"]].reset_index().rename(columns={"index": "row", "ep": "focal"}),
                                     on="u")
    shp = shp[shp.ep != shp.focal]
    rowpos = pd.Series(np.arange(len(Rr)), index=Rr.index)
    shp["rp"] = rowpos.loc[shp.row].to_numpy()
    nE = len(E)

    def stats(mdates: np.ndarray) -> dict:
        d = mdates[e]
        keep = np.ones(len(Rr), bool)
        bad = np.abs(shp.m.to_numpy() - d[shp.rp.to_numpy()]) <= W
        keep[shp.rp.to_numpy()[bad]] = False
        res = {}

        def win(c, a, b):
            return ((c[u, d + b + 1] - c[u, d + a]) > 0).astype(float)
        for name in ("all", "viol", "prot"):
            c = cs[name]
            v = win(c, 0, W - 1) - win(c, -W, -1)
            res[name] = contrast(v, keep)
        c = cs["all"]
        res["pt"] = contrast(win(c, -12, -1) - win(c, -24, -13), keep)
        res["base_all"] = contrast_level(win(cs["all"], -W, -1), keep)
        return res

    def contrast(v, keep):
        out = []
        for M in (T & keep, ~T & keep):
            n = np.bincount(e[M], minlength=nE)
            sv = np.bincount(e[M], weights=v[M], minlength=nE)
            out.append(np.where(n > 0, sv / np.where(n > 0, n, 1), np.nan))
        return out[0] - out[1]

    def contrast_level(v, keep):
        M = T & keep
        n = np.bincount(e[M], minlength=nE)
        sv = np.bincount(e[M], weights=v[M], minlength=nE)
        return np.where(n > 0, sv / np.where(n > 0, n, 1), np.nan)

    act = E.m.to_numpy()
    A = stats(act)
    rng = np.random.default_rng(SEED)
    lo, hi = W, NM - W
    draws = []
    for _ in range(K):
        dd = rng.integers(lo, hi, size=nE)
        bad = np.abs(dd - act) <= W
        while bad.any():
            dd[bad] = rng.integers(lo, hi, size=int(bad.sum()))
            bad = np.abs(dd - act) <= W
        r = stats(dd)
        draws.append({k: np.nanmean(v) for k, v in r.items() if k != "base_all"})
    D = pd.DataFrame(draws)
    rows = []
    names = {"all": "E27_ACLED_semua", "viol": "E28_ACLED_kekerasan_kolektif", "prot": "E29_ACLED_protes",
             "pt": "E30_ACLED_pra_tren"}
    for k, nm in names.items():
        v = A[k]
        est = float(np.nanmean(v))
        ri = D[k].to_numpy()
        se = float(np.nanstd(ri, ddof=1))
        okv = ~np.isnan(v)
        loo = [np.nanmean(np.where(np.arange(nE) == i, np.nan, v)) for i in np.where(okv)[0]]
        rows.append(dict(estimand=nm, estimasi=est, n_episode=int(okv.sum()), se_ri=se, ci_lo=est - 1.959964 * se,
                         ci_hi=est + 1.959964 * se,
                         p_ri=float(np.nanmean(np.abs(ri - np.nanmean(ri)) >= abs(est - np.nanmean(ri)))),
                         loo_min=float(np.min(loo)), loo_max=float(np.max(loo)),
                         dasar_T_semua=float(np.nanmean(A["base_all"]))))
    O = pd.DataFrame(rows)
    O.to_csv(PR / "5. output" / "tables" / "g5_07_acled_indonesia.csv", index=False)
    per = E[["ep", "start", "mag"]].copy()
    keep_act = None
    for k in ("all", "viol", "prot"):
        per[f"d_{k}"] = A[k]
    per["dasar_T_semua"] = A["base_all"]
    per["n_T"] = np.bincount(e[T], minlength=nE)
    per["n_C"] = np.bincount(e[~T], minlength=nE)
    del keep_act
    per.to_csv(PR / "5. output" / "tables" / "g5_07_acled_episode.csv", index=False)
    pd.set_option("display.width", 220)
    log.info("\n" + O.round(4).to_string(index=False))
    log.info("\n" + per.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
