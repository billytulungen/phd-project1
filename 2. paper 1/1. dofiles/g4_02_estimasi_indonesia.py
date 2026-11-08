"""
g4_02_estimasi_indonesia.py
---------------------------
G4 desain pendamping desa Indonesia (PODES 2005-2024): estimand yang didaftarkan di PAP v1 bagian 4, dengan
inferensi randomisasi lewat pasangan gelombang plasebo (1.000 undian, seed 20261108) dan buang-satu-episode.

Mode "uji": pasangan "aktual" diganti pasangan plasebo (seed 1), keluaran berakhiran _UJI. Mode "aktual": hanya bila
PAP_v1 beku. Keluaran agregat saja (tidak ada kode desa).

Input : 4. cleandata/episode, satuan_episode, units_titik, podes_satuan_gelombang (.parquet), jadwal_pencacahan.csv
Output: 5. output/tables/g4_02_estimasi_indonesia{_UJI}.csv, g4_02_per_episode{_UJI}.csv;
        log 2. log/g4_02_estimasi_indonesia{_UJI}.log
"""
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402
import indonesia_desain as idd  # noqa: E402

PR = idd.PROJECT_ROOT
MODE = sys.argv[1] if len(sys.argv) > 1 else "uji"
SUF = "_UJI" if MODE == "uji" else ""
K, SEED = 1000, 20261108
MIN_T, MIN_H = 10, 6.0
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / f"g4_02_estimasi_indonesia{SUF}.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g4_02")


def spesifikasi(S: idd.SampelID, p: idd.Pasangan) -> dict:
    R = S.rows
    band = R.band.to_numpy()
    T, C, Rr = band == "T", band == "C", band == "R"
    nT = R[R.band == "T"].groupby("e").size().reindex(range(len(S.eps)), fill_value=0).to_numpy()
    main = (nT >= MIN_T) & (S.eps.horizon_bln.to_numpy() >= MIN_H)
    padang = S.eps.ep.to_numpy() == 84
    # same-province comparison: C units in a province that has T units in the same episode
    tp = set(zip(R.e[T], R.adm1[T]))
    samep = np.array([(e, a) in tp for e, a in zip(R.e, R.adm1)])

    def k(col, A=T, B=C, sel=main):
        v = p.kontras(p.delta(col), A, B)
        return np.where(sel, v, np.nan)
    allE = np.ones(len(S.eps), bool)
    return {
        "I_H_konflik": (k("conf_any"), None),
        "I_S_semua_episode": (k("conf_any", sel=allE), None),
        "I_S_bobot_desa_T": (k("conf_any", sel=allE), nT.astype(float)),
        "I_F_laporan_gempa": (k("eq_rep_any"), None),
        "I_P4_pencurian": (k("crime_theft"), None),
        "I_P4_penganiayaan": (k("crime_assault"), None),
        "I_P5_terasa_vs_luar": (k("conf_any", C, Rr), None),
        "I_R_provinsi_sama": (k("conf_any", T, C & samep), None),
        "I_R_tanpa_padang": (k("conf_any", sel=main & ~padang), None),
        "I_R_kematian": (k("conf_death_any"), None),
    }


def ringkas(vecs):
    return {k: gd.rata(v, w) for k, (v, w) in vecs.items()}


def main() -> None:
    log.info(f"MODE {MODE}")
    S = idd.bangun()
    act = S.eps.j.to_numpy()
    if MODE == "aktual":
        assert gd.pap_beku(), "PAP_v1 not frozen"
        j, ok = act, True
    else:
        j, ok = idd.undi_plasebo(S, np.random.default_rng(1)), False
    p = idd.Pasangan(S, j, actual_ok=ok)
    vecs = spesifikasi(S, p)
    est = ringkas(vecs)
    # pre-trend: the pair immediately before the actual pair (placebo in time), same unit sets
    jpre = j - 1
    has_pre = jpre >= 0
    ppre = idd.Pasangan(S, np.where(has_pre, jpre, np.where(act == 0, 1, 0)), actual_ok=False) if MODE == "aktual" \
        else idd.Pasangan(S, np.where(has_pre & (jpre != act), jpre, np.where(act == 0, 1, 0)), actual_ok=False)
    vpre = spesifikasi(S, ppre)["I_H_konflik"][0]
    vecs["I_PT_pasangan_sebelumnya"] = (np.where(has_pre, vpre, np.nan), None)
    est["I_PT_pasangan_sebelumnya"] = gd.rata(*vecs["I_PT_pasangan_sebelumnya"])
    rng = np.random.default_rng(SEED)
    D = pd.DataFrame([ringkas(spesifikasi(S, idd.Pasangan(S, idd.undi_plasebo(S, rng)))) for _ in range(K)])
    R = S.rows
    T = (R.band == "T").to_numpy()
    rows = []
    for k_, (v, w) in vecs.items():
        ri = D[k_].to_numpy() if k_ in D else D["I_H_konflik"].to_numpy()
        se = np.nanstd(ri, ddof=1)
        okv = ~np.isnan(v)
        loo = [gd.rata(np.where(np.arange(len(v)) == i, np.nan, v), w) for i in np.where(okv)[0]]
        col = {"I_F_laporan_gempa": "eq_rep_any", "I_P4_pencurian": "crime_theft",
               "I_P4_penganiayaan": "crime_assault", "I_R_kematian": "conf_death_any"}.get(k_, "conf_any")
        pre = S.Y[col][p.u, p.jr]
        m = T & p.keep & ~np.isnan(pre)
        base = pd.Series(pre[m]).groupby(p.e[m]).mean().reindex(np.where(okv)[0]).mean()
        rows.append(dict(estimand=k_, estimasi=est[k_], n_episode=int(okv.sum()), se_ri=se,
                         ci_ri_lo=est[k_] - 1.959964 * se, ci_ri_hi=est[k_] + 1.959964 * se,
                         p_ri=float(np.nanmean(np.abs(ri - np.nanmean(ri)) >= abs(est[k_] - np.nanmean(ri)))),
                         mean_plasebo=float(np.nanmean(ri)), loo_min=float(np.nanmin(loo)) if loo else np.nan,
                         loo_max=float(np.nanmax(loo)) if loo else np.nan, dasar_pra_T=float(base)))
    O = pd.DataFrame(rows)
    O.to_csv(PR / "5. output" / "tables" / f"g4_02_estimasi_indonesia{SUF}.csv", index=False)
    per = S.eps[["ep", "start", "mag", "horizon_bln"]].copy()
    per["d_konflik"] = p.kontras(p.delta("conf_any"), T, (R.band == "C").to_numpy())
    per["d_laporan_gempa"] = p.kontras(p.delta("eq_rep_any"), T, (R.band == "C").to_numpy())
    per["n_T_bersih"] = np.bincount(p.e[T & p.keep], minlength=len(S.eps))
    per.to_csv(PR / "5. output" / "tables" / f"g4_02_per_episode{SUF}.csv", index=False)
    pd.set_option("display.width", 250)
    log.info("\n" + O.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
