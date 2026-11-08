"""
g5_03_ekspor_tumpukan.py
------------------------
EKSPLORATIF (log_deviasi.md, 8 Nov 2026, E13-E22). Mengekspor data tumpukan untuk estimator alternatif di Stata
(g5_04_estimator_alternatif.do). Modul beku diimpor tanpa diubah; tanggal aktual hanya dipakai karena PAP beku.

Keluaran (4. cleandata, data terbatas; tidak dibagikan karena memuat kode satuan desa):
  global_tumpukan.dta      sel x urutan x periode (pra/sesudah 36 bulan): any, jumlah, T, mmi, bobot, negara
  indonesia_tumpukan.dta   satuan x episode x gelombang (episode utama): conf_any, T, bobot, kabupaten, waktu relatif
  indonesia_staggered.dta  satuan x gelombang 2005-2024: conf_any, kohort (indeks gelombang pertama sesudah MMI >= VII)
Log: 2. log/g5_03_ekspor_tumpukan.log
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
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_03_ekspor_tumpukan.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g5_03")


def global_stack() -> None:
    S = gd.bangun("0.5")
    t = gd.Tanggal(S, S.seqs.month.to_numpy(), actual_ok=True)
    R = S.rows.copy()
    a, n = gd.luaran(S, "n_all"), gd.luaran(S, "n_all", "count")
    R["y_pre"], R["y_post"] = t.win(a, -36, -1, "any"), t.win(a, 0, 35, "any")
    R["n_pre"] = n[t.g, t.d] - n[t.g, t.d - 36]
    R["n_post"] = n[t.g, t.d + 36] - n[t.g, t.d]
    R = R[t.keep & R.band.isin(["C", "VI", "VII", "VIII"])].copy()
    ctry = R[R["T"]].sort_values("pop", ascending=False).drop_duplicates("s").set_index("s").iso3
    R["ctry"] = R.s.map(ctry)
    nT = R[R["T"]].groupby("s").size()
    nC = R[R.band == "C"].groupby("s").size()
    both = nT.index.intersection(nC.index)
    R["both"] = R.s.isin(both)
    R["w_eq"] = np.where(R["T"], 1 / R.s.map(nT), np.where(R.band == "C", 1 / R.s.map(nC), np.nan))
    R["w_eq"] = R.w_eq.where(R.both & R.band.isin(["C", "VII", "VIII"]))
    L = []
    for p, (yc, nc) in enumerate((("y_pre", "n_pre"), ("y_post", "n_post"))):
        X = R[["s", "unit", "band", "mmi", "ctry", "w_eq", "both"]].copy()
        X["post"], X["y"], X["n"] = p, R[yc].to_numpy(), R[nc].to_numpy()
        L.append(X)
    D = pd.concat(L, ignore_index=True)
    D["T"] = D.band.isin(["VII", "VIII"]).astype(int)
    D["both"] = D.both.astype(int)
    D = D.rename(columns={"s": "seq", "unit": "cell"})
    D["mmi"] = D.mmi.astype(float)
    D.to_stata(CD / "global_tumpukan.dta", write_index=False, version=118)
    chk = D[D.band.isin(["C", "VII", "VIII"]) & (D.both == 1)]
    w = chk.pivot_table(index=["seq", "cell", "T"], columns="post", values="y").reset_index()
    w["dy"] = w[1] - w[0]
    tau = w.groupby(["seq", "T"]).dy.mean().unstack().pipe(lambda m: (m[1] - m[0]).mean())
    log.info(f"global stack rows {len(D):,}; sequences with T and C {len(both)}; tau check {tau:.6f} "
             f"(PAP H1 -0.000638)")


def kab_of_units() -> pd.Series:
    c = pd.read_parquet(CD / "crosswalk_unit_induk2005.parquet", columns=["wave", "code", "unit_id"])
    c = c[c.wave == 2005].dropna()
    c["kab"] = c.code.str[:4]
    return c.groupby("unit_id").kab.agg(lambda x: x.mode().iat[0])


def indonesia_stack() -> None:
    S = idd.bangun()
    R = S.rows
    kab = kab_of_units()
    nT_all = R[R.band == "T"].groupby("e").size().reindex(range(len(S.eps)), fill_value=0).to_numpy()
    main = (nT_all >= 10) & (S.eps.horizon_bln.to_numpy() >= 6.0)
    J = S.enum
    es, ws = J.enum_start.to_numpy(), J.win_start.to_numpy()
    sh = S.shocks
    L = []
    for e in np.where(main)[0]:
        j = int(S.eps.j.iat[e])
        rel = [k for k in (-2, -1, 0, 1) if 0 <= j + 1 + k < len(idd.WAVES)]   # 0 = first post wave (index j+1)
        lo = ws[j + 1 + min(rel)] - np.timedelta64(36 * 30, "D")
        hi = es[j + 1 + max(rel)]
        rows = R[(R.e == e) & R.band.isin(["T", "C"])]
        ep = int(S.eps.ep.iat[e])
        bad = sh[(sh.ep != ep) & (sh.start.to_numpy() >= lo) & (sh.start.to_numpy() <= hi)].u.unique()
        # pair-only contamination (as PAP) for the two-wave stack
        lo2, hi2 = ws[j] - np.timedelta64(36 * 30, "D"), es[j + 1]
        bad2 = sh[(sh.ep != ep) & (sh.start.to_numpy() >= lo2) & (sh.start.to_numpy() <= hi2)].u.unique()
        rows = rows.assign(keep_pair=~rows.u.isin(bad2), keep_es=~rows.u.isin(bad))
        nT = int(((rows.band == "T") & rows.keep_pair).sum())
        nC = int(((rows.band == "C") & rows.keep_pair).sum())
        for k in rel:
            wi = j + 1 + k
            X = rows[["u", "band", "mmi", "adm1", "keep_pair", "keep_es"]].copy()
            X["ep"], X["rel"], X["wave"] = ep, k, idd.WAVES[wi]
            X["conf_any"] = S.Y["conf_any"][X.u.to_numpy(), wi]
            X["w_eq"] = np.where(X.band == "T", 1 / max(nT, 1), 1 / max(nC, 1))
            L.append(X)
    D = pd.concat(L, ignore_index=True)
    D["T"] = (D.band == "T").astype(int)
    D["unit_id"] = S.units[D.u.to_numpy()]
    D["kab"] = D.unit_id.map(kab)
    D["keep_pair"], D["keep_es"] = D.keep_pair.astype(int), D.keep_es.astype(int)
    D = D.drop(columns=["band"]).rename(columns={"u": "unit"})
    D.to_stata(CD / "indonesia_tumpukan.dta", write_index=False, version=118)
    chk = D[(D.keep_pair == 1) & D.rel.isin([-1, 0])].pivot_table(index=["ep", "unit", "T"], columns="rel",
                                                                  values="conf_any").reset_index().dropna()
    chk["dy"] = chk[0] - chk[-1]
    tau = chk.groupby(["ep", "T"]).dy.mean().unstack().pipe(lambda m: (m[1] - m[0]).mean())
    log.info(f"indonesia stack rows {len(D):,}; episodes {D.ep.nunique()}; tau check {tau:.6f} (PAP I_H -0.014373); "
             f"kab missing {D.kab.isna().mean():.3%}")


def indonesia_staggered() -> None:
    J = pd.read_csv(CD / "jadwal_pencacahan.csv", parse_dates=["enum_start"]).set_index("wave").loc[idd.WAVES]
    es = J.enum_start.to_numpy()
    SE = pd.read_parquet(CD / "satuan_episode.parquet")
    SE = SE[(SE.start >= pd.Timestamp("2002-01-01")) & (SE.start <= pd.Timestamp(es[-1]))]
    first7 = SE[SE.mmi >= 7].groupby("unit_id").start.min()
    any6 = set(SE[SE.mmi >= 6].unit_id)
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave", "conf_any"])
    P = P[P.wave.isin(idd.WAVES)].copy()
    P["t"] = P.wave.map({w: i + 1 for i, w in enumerate(idd.WAVES)})
    u = pd.DataFrame({"unit_id": P.unit_id.unique()})
    u["first7"] = u.unit_id.map(first7)
    u["g"] = np.where(u.first7.isna(), 0, np.searchsorted(es, u.first7.to_numpy(dtype="datetime64[ns]"), side="left") + 1)
    u.loc[u.first7.isna(), "g"] = 0
    pre2005 = u.first7.notna() & (u.first7 <= pd.Timestamp(es[0]))
    partial = u.first7.isna() & u.unit_id.isin(any6)
    log.info(f"staggered: units {len(u):,}; treated {int(u.first7.notna().sum()):,} (before 2005 wave, dropped: "
             f"{int(pre2005.sum()):,}); shaken VI-VII never VII (dropped) {int(partial.sum()):,}; "
             f"never shaken >= VI {int((u.first7.isna() & ~partial).sum()):,}")
    u = u[~pre2005 & ~partial]
    u["g"] = u.g.astype(int)
    log.info("cohorts (wave index -> units): " + str(u[u.g > 0].g.value_counts().sort_index().to_dict()))
    kab = kab_of_units()
    D = P.merge(u[["unit_id", "g"]], on="unit_id")
    D["kab"] = D.unit_id.map(kab)
    D["D"] = ((D.g > 0) & (D.t >= D.g)).astype(int)
    D.to_stata(CD / "indonesia_staggered.dta", write_index=False, version=118)
    log.info(f"staggered panel rows {len(D):,}; kab missing {D.kab.isna().mean():.3%}")


def main() -> None:
    assert gd.pap_beku()
    global_stack()
    indonesia_stack()
    indonesia_staggered()


if __name__ == "__main__":
    main()
