"""
g5_09_global_indonesia.py
-------------------------
EKSPLORATIF E35-E37 (log_deviasi.md, 8 Nov 2026): desain global (PAP v1, bagian 3) dibatasi pada urutan gempa yang sel
T terpadatnya di Indonesia, dengan sel Indonesia saja. Modul beku diimpor tanpa diubah.

Output: 5. output/tables/g5_09_global_indonesia.csv, g5_09_urutan_indonesia.csv; log 2. log/g5_09_global_indonesia.log
"""
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402

PR = gd.PROJECT_ROOT
K, SEED, B = 1000, 20261107, 2000
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_09_global_indonesia.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g5_09")


def main() -> None:
    assert gd.pap_beku()
    S = gd.bangun("0.5")
    R = S.rows
    ctry = R[R["T"]].sort_values("pop", ascending=False).drop_duplicates("s").set_index("s").iso3
    idn_seq = np.array([ctry.get(s, "") == "IDN" for s in S.seqs.index])
    idn_row = (R.iso3.fillna(R.iso3_cell) == "IDN").to_numpy()
    T, C = R["T"].to_numpy(), (R.band == "C").to_numpy()
    a = gd.luaran(S, "n_all")
    act = S.seqs.month.to_numpy()

    def run(t):
        k0 = t.keep.copy()
        t.keep = k0 & idn_seq[t.s] & idn_row
        Y1 = t.win(a, 0, 35, "any") - t.win(a, -36, -1, "any")
        out = {"E35_H1_indonesia": t.kontras(Y1, T, C),
               "E36_bulanan_indonesia": t.kontras(t.win(a, 0, 36, "mean") - t.win(a, -36, -1, "mean"), T, C),
               "E37_pratren_indonesia": t.kontras(t.win(a, -18, -1, "any") - t.win(a, -36, -19, "any"), T, C)}
        pre = t.win(a, -36, -1, "any")
        M = T & t.keep
        sv = np.bincount(t.s[M], weights=pre[M], minlength=t.nS)
        n = np.bincount(t.s[M], minlength=t.nS)
        ok = ~np.isnan(out["E35_H1_indonesia"]) & (n > 0)
        out["base"] = float(np.mean(sv[ok] / n[ok])) if ok.any() else np.nan
        out["nT"], out["nC"] = int((T & t.keep).sum()), int((C & t.keep).sum())
        t.keep = k0
        return out
    A = run(gd.Tanggal(S, act, actual_ok=True))
    rng = np.random.default_rng(SEED)
    D = []
    for _ in range(K):
        dd = act.copy()
        dd[idn_seq] = rng.integers(gd.LO, gd.HI + 1, size=int(idn_seq.sum()))
        other = ~idn_seq
        dd[other] = rng.integers(gd.LO, gd.HI + 1, size=int(other.sum()))   # irrelevant (masked) but keeps the assertion
        r = run(gd.Tanggal(S, dd))
        D.append({k: np.nanmean(r[k]) for k in r if k.startswith("E")})
    D = pd.DataFrame(D)
    rb = np.random.default_rng(20261109)
    rows = []
    for k in [c for c in A if c.startswith("E")]:
        v = A[k]
        ok = ~np.isnan(v)
        est = float(np.nanmean(v))
        se = float(D[k].std(ddof=1))
        bs = v[ok][rb.integers(0, ok.sum(), size=(B, ok.sum()))].mean(axis=1)
        rows.append(dict(estimand=k, estimasi=est, n_urutan=int(ok.sum()), kontras_nol=int((v[ok] == 0).sum()),
                         se_ri=se, ci_ri_lo=est - 1.959964 * se, ci_ri_hi=est + 1.959964 * se,
                         p_ri=float(np.mean(np.abs(D[k] - D[k].mean()) >= abs(est - D[k].mean()))),
                         mean_plasebo=float(D[k].mean()), ci_boot_lo=float(np.percentile(bs, 2.5)),
                         ci_boot_hi=float(np.percentile(bs, 97.5)), dasar_pra_T=A["base"], sel_T=A["nT"], sel_C=A["nC"]))
    O = pd.DataFrame(rows)
    O.to_csv(PR / "5. output" / "tables" / "g5_09_global_indonesia.csv", index=False)
    per = S.seqs.loc[idn_seq, ["seq_id", "time", "mag", "place"]].copy()
    per["d_H1"] = A["E35_H1_indonesia"][idn_seq]
    per.to_csv(PR / "5. output" / "tables" / "g5_09_urutan_indonesia.csv", index=False)
    pd.set_option("display.width", 220)
    log.info(f"Indonesian sequences (main country IDN): {int(idn_seq.sum())}")
    log.info("\n" + O.round(4).to_string(index=False))
    log.info("\n" + per.assign(time=pd.to_datetime(per.time).dt.strftime("%Y-%m")).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
