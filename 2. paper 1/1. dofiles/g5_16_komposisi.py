"""
g5_16_komposisi.py
------------------
EKSPLORATIF E60 (log_deviasi.md, 9 Nov 2026 12:05): uji komposisi di desain di dalam gempa.
  E60a  per desa d(pencurian) - d(perkelahian massal); kontras T - C di dalam episode, bobot sama atas 8 episode, RI
  E60b  kontras tiap luaran dan selisih pencurian-perampokan, pencurian-penganiayaan, perampokan-perkelahian,
        penganiayaan-perkelahian; semua pada sampel bersama (keempat luaran terisi di gelombang pra dan sesudah)
Modul beku diimpor tanpa diubah; crime_robbery ditambahkan ke salinan kamus luaran (S.Y), seperti E49/E56.
RI 1.000 pasangan plasebo (seed 20261108). Keluaran agregat saja.

Output: 5. output/tables/g5_16_komposisi.csv; log 2. log/g5_16_komposisi.log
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
K, SEED, Z = 1000, 20261108, 1.959964
OUT = ["conf_any", "crime_theft", "crime_robbery", "crime_assault"]
STATS = {"E60a_pencurian_minus_perkelahian": ("crime_theft", "conf_any"),
         "E60b_perkelahian": ("conf_any", None), "E60b_pencurian": ("crime_theft", None),
         "E60b_perampokan": ("crime_robbery", None), "E60b_penganiayaan": ("crime_assault", None),
         "E60b_pencurian_minus_perampokan": ("crime_theft", "crime_robbery"),
         "E60b_pencurian_minus_penganiayaan": ("crime_theft", "crime_assault"),
         "E60b_perampokan_minus_perkelahian": ("crime_robbery", "conf_any"),
         "E60b_penganiayaan_minus_perkelahian": ("crime_assault", "conf_any")}
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_16_komposisi.log", mode="w"),
                              logging.StreamHandler(sys.stdout)], force=True)
log = logging.getLogger("g5_16")


def main() -> None:
    assert gd.pap_beku()
    S = idd.bangun()
    R, E = S.rows, S.eps
    nE = len(E)
    ep = E.ep.to_numpy()
    nT0 = R[R.band == "T"].groupby("e").size().reindex(range(nE), fill_value=0).to_numpy()
    main_ep = (nT0 >= 10) & (E.horizon_bln.to_numpy() >= 6.0)
    T, C = (R.band == "T").to_numpy(), (R.band == "C").to_numpy()
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave", "crime_robbery"])
    P = P[P.unit_id.isin(S.units) & P.wave.isin(idd.WAVES)]
    upos = pd.Series(np.arange(len(S.units)), index=S.units)
    M = np.full((len(S.units), len(idd.WAVES)), np.nan)
    M[upos.loc[P.unit_id].to_numpy(), P.wave.map({w: i for i, w in enumerate(idd.WAVES)}).to_numpy()] = \
        P.crime_robbery.to_numpy(dtype=float)
    S.Y = dict(S.Y, crime_robbery=M)        # copy of the outcome dict; frozen module untouched

    def stats(p):
        d = {c: p.delta(c) for c in OUT}
        common = np.logical_and.reduce([~np.isnan(d[c]) for c in OUT])
        o = {}
        for k, (a, b) in STATS.items():
            v = d[a] - (d[b] if b else 0.0)
            v = np.where(common, v, np.nan)
            o[k] = np.where(main_ep, p.kontras(v, T, C), np.nan)
        base = {}
        for c in OUT:
            pre = S.Y[c][p.u, p.jr]
            ok = T & p.keep & common
            per = pd.Series(pre[ok]).groupby(p.e[ok]).mean().reindex(np.where(main_ep)[0])
            base[c] = float(per.mean())
        return o, base, int((common & p.keep & (T | C) & main_ep[p.e]).sum())

    A, base, n_common = stats(idd.Pasangan(S, E.j.to_numpy(), actual_ok=True))
    rng = np.random.default_rng(SEED)
    D = pd.DataFrame([{k: np.nanmean(v) if (~np.isnan(v)).any() else np.nan
                       for k, v in stats(idd.Pasangan(S, idd.undi_plasebo(S, rng)))[0].items()} for _ in range(K)])
    rows = []
    for k, v in A.items():
        okv = ~np.isnan(v)
        est = float(np.nanmean(v))
        d = D[k].dropna().to_numpy()
        m, se = d.mean(), d.std(ddof=1)
        loo = [np.nanmean(np.where(np.arange(nE) == i, np.nan, v)) for i in np.where(okv)[0]]
        a, b = STATS[k]
        rows.append(dict(estimand=k, estimasi=est, n_episode=int(okv.sum()), se_ri=se, ci_lo=est - Z * se,
                         ci_hi=est + Z * se, p_ri=float(np.mean(np.abs(d - m) >= abs(est - m))), mean_plasebo=m,
                         n_undian=len(d), loo_min=min(loo), loo_max=max(loo), episode_positif=int((v[okv] > 0).sum()),
                         dasar_pra_T_a=base[a], dasar_pra_T_b=base[b] if b else np.nan))
    O = pd.DataFrame(rows)
    O.to_csv(TB / "g5_16_komposisi.csv", index=False)
    pd.set_option("display.width", 250)
    log.info(f"common-sample villages (T + C, primary episodes, actual pairs): {n_common:,}")
    log.info("\n" + O.round(4).to_string(index=False))
    v = A["E60a_pencurian_minus_perkelahian"]
    log.info("E60a by episode (pp): " + " ".join(f"{ep[i]}:{100 * v[i]:.2f}" for i in np.where(main_ep)[0]))
    f = A["E60b_perkelahian"]
    log.info("E60b fight on common sample by episode (pp): "
             + " ".join(f"{ep[i]}:{100 * f[i]:.2f}" for i in np.where(main_ep)[0]))


if __name__ == "__main__":
    main()
