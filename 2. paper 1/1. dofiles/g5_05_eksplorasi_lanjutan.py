"""
g5_05_eksplorasi_lanjutan.py
----------------------------
EKSPLORATIF E23, E24, E26 (log_deviasi.md, 8 Nov 2026; respons simulasi referee kedua). Modul beku diimpor tanpa
diubah. RI 1.000 tanggal plasebo (seed 20261107) dan 1.000 pasangan plasebo (seed 20261108).

Output: 5. output/tables/g5_05_eksplorasi_lanjutan.csv; log 2. log/g5_05_eksplorasi_lanjutan.log
"""
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402
import indonesia_desain as idd  # noqa: E402

PR = gd.PROJECT_ROOT
K = 1000
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_05_eksplorasi_lanjutan.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g5_05")


def row(name, est, n, D, note=""):
    D = np.asarray(D, float)
    se = np.nanstd(D, ddof=1)
    return dict(estimand=name, estimasi=est, n=n, se_ri=se, ci_lo=est - 1.959964 * se, ci_hi=est + 1.959964 * se,
                p_ri=float(np.nanmean(np.abs(D - np.nanmean(D)) >= abs(est - np.nanmean(D)))), catatan=note)


def global_part() -> list:
    S = gd.bangun("0.5")
    R = S.rows
    band = R.band.to_numpy()
    T, C, VI = R["T"].to_numpy(), band == "C", band == "VI"
    maxT = R[R["T"]].groupby("s").dist_km.max()
    near = C & (R.dist_km.to_numpy() <= R.s.map(maxT).fillna(-1).to_numpy())
    a = gd.luaran(S, "n_all")

    def spec(t):
        Y1 = t.win(a, 0, 35, "any") - t.win(a, -36, -1, "any")
        return {"E23_pembanding_sejarak": t.kontras(Y1, T, near), "E24_pembanding_pita_VI": t.kontras(Y1, T, VI)}
    act = S.seqs.month.to_numpy()
    V = spec(gd.Tanggal(S, act, actual_ok=True))
    rng = np.random.default_rng(20261107)
    D = pd.DataFrame([{k: gd.rata(v) for k, v in spec(gd.Tanggal(S, rng.integers(gd.LO, gd.HI + 1, size=len(act))))
                       .items()} for _ in range(K)])
    out = [row(k, gd.rata(v), int((~np.isnan(v)).sum()), D[k]) for k, v in V.items()]
    t = gd.Tanggal(S, act, actual_ok=True)
    mC = np.bincount(t.s[near & t.keep], minlength=t.nS)
    log.info(f"E23: near felt cells kept {int((near & t.keep).sum()):,} (all felt {int((C & t.keep).sum()):,}); "
             f"sequences with near C {int((mC > 0).sum())}")
    return out


def indonesia_part() -> list:
    S = idd.bangun()
    R = S.rows
    T, C = (R.band == "T").to_numpy(), (R.band == "C").to_numpy()
    nT = R[R.band == "T"].groupby("e").size().reindex(range(len(S.eps)), fill_value=0).to_numpy()
    main = (nT >= 10) & (S.eps.horizon_bln.to_numpy() >= 6.0)
    act = S.eps.j.to_numpy()

    def preceding(j, actual_ok=False):
        """I_H contrast evaluated at pair j-1; NaN where j-1 < 0 or j-1 is the actual pair."""
        jj = j - 1
        bad = (jj < 0) | (jj == act)
        ph = np.where(act == 0, 1, 0)                 # any valid non-actual index as placeholder
        jj = np.where(bad, ph, jj)
        p = idd.Pasangan(S, jj, actual_ok=False)
        v = p.kontras(p.delta("conf_any"), T, C)
        return np.where(main & ~bad, v, np.nan)
    est_v = preceding(act)
    rng = np.random.default_rng(20261108)
    D = [gd.rata(preceding(idd.undi_plasebo(S, rng))) for _ in range(K)]
    return [row("E26_I_PT_pasangan_sebelumnya_RI_sendiri", gd.rata(est_v), int((~np.isnan(est_v)).sum()), D,
                "RI dihitung untuk statistik plasebo itu sendiri")]


def main() -> None:
    assert gd.pap_beku()
    O = pd.DataFrame(global_part() + indonesia_part())
    O.to_csv(PR / "5. output" / "tables" / "g5_05_eksplorasi_lanjutan.csv", index=False)
    log.info("\n" + O.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
