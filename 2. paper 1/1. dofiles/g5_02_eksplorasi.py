"""
g5_02_eksplorasi.py
-------------------
Analisis EKSPLORATIF E1-E12 di luar PAP v1, dicatat di quality_reports/log_deviasi.md (8 Nov 2026) sebelum dijalankan,
sebagai respons atas simulasi referee (quality_reports/2026-11-08_simulasi_referee_JDE.md). Modul beku
(global_desain, indonesia_desain) diimpor tanpa diubah. Inferensi seperti PAP: RI 1.000 tanggal plasebo (seed
20261107) atau pasangan gelombang plasebo (seed 20261108), kecuali E3 dan E4.

Input : 4. cleandata/global_*.parquet, data desa (lewat indonesia_desain), 5. output/tables/g4_01_es_bV.csv
Output: 5. output/tables/g5_02_eksplorasi.csv; log 2. log/g5_02_eksplorasi.log
"""
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402
import indonesia_desain as idd  # noqa: E402

PR = gd.PROJECT_ROOT
TB = PR / "5. output" / "tables"
K, SEED_RI, SEED_BOOT, B = 1000, 20261107, 20261109, 2000
EXCL = 72
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_02_eksplorasi.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g5_02")


def tambahan(S: gd.Sampel) -> None:
    """Exposure-only extra columns: population share at MMI >= VII, sequence country, sequence masks."""
    X = pd.read_parquet(gd.CD / "global_paparan_sel_gempa.parquet", columns=["seq_id", "gid", "pop_mmi7"])
    p7 = X.groupby(["seq_id", "gid"]).pop_mmi7.max().rename("pop_mmi7").reset_index().rename(columns={"gid": "unit"})
    R = S.rows.merge(p7, on=["seq_id", "unit"], how="left")
    assert len(R) == len(S.rows)
    R["share7"] = np.where(R["pop"] > 0, R.pop_mmi7 / R["pop"].where(R["pop"] > 0, 1), np.nan)
    ctry = R[R["T"]].sort_values("pop", ascending=False).drop_duplicates("s").set_index("s").iso3
    S.seqs["ctry"] = ctry.reindex(S.seqs.index).to_numpy()
    R["same_ctry"] = R.iso3.to_numpy() == S.seqs.ctry.to_numpy()[R.s.to_numpy()]
    nT = R[R["T"]].groupby("s").size().reindex(S.seqs.index, fill_value=0)
    pop7 = R[R["T"]].groupby("s").pop_mmi7.sum().reindex(S.seqs.index, fill_value=0)
    S.seqs["nT_all"], S.seqs["pop7"] = nT.to_numpy(), pop7.to_numpy()
    S.rows = R


def spesifikasi(S: gd.Sampel, t: gd.Tanggal) -> dict:
    R = S.rows
    band = R.band.to_numpy()
    T, C = R["T"].to_numpy(), band == "C"
    a = gd.luaran(S, "n_all")
    cnt = gd.luaran(S, "n_all", "count")
    Y1 = t.win(a, 0, 35, "any") - t.win(a, -36, -1, "any")
    w18 = [t.win(a, x, x + 17, "any") for x in (-36, -18, 0, 18)]
    raw18 = (w18[2] + w18[3]) / 2 - (w18[0] + w18[1]) / 2
    adj18 = raw18 - 2 * (w18[1] - w18[0])
    prone = t.prone()
    sq_prone = np.bincount(t.s[prone & t.keep & (T | C)], minlength=t.nS) > 0
    lev = (np.log1p(cnt[t.g, t.d + 36] - cnt[t.g, t.d]) - np.log1p(cnt[t.g, t.d] - cnt[t.g, t.d - 36]))
    d = t.kontras(Y1, T, C)
    big = S.seqs.pop7.to_numpy() >= 100_000
    ge3 = S.seqs.nT_all.to_numpy() >= 3
    share = R.share7.to_numpy()
    return {
        "E1_18bln_tanpa_penyesuaian": t.kontras(raw18, T, C),
        "E1_18bln_disesuaikan_tren": t.kontras(adj18, T, C),
        "E5_pembanding_satu_negara": t.kontras(Y1, T, C & R.same_ctry.to_numpy()),
        "E6_T_mayoritas_penduduk_VII": t.kontras(Y1, T & (share >= 0.5), C),
        "E7_urutan_100rb_terpapar_VII": np.where(big, d, np.nan),
        "E8_urutan_3_sel_T": np.where(ge3, d, np.nan),
        "E10_urutan_jejak_rawan": np.where(sq_prone, d, np.nan),
        "E11_log_jumlah_kejadian": t.kontras(lev, T, C),
    }


def dasar_rawan(S: gd.Sampel, t: gd.Tanggal) -> float:
    """E9: pre-period Y1 mean of conflict-prone T cells, equal weight over sequences with prone T and prone C cells."""
    R = S.rows
    T, C = R["T"].to_numpy(), R.band.to_numpy() == "C"
    a = gd.luaran(S, "n_all")
    prone = t.prone()
    pre = t.win(a, -36, -1, "any")
    both = (np.bincount(t.s[T & prone & t.keep], minlength=t.nS) > 0) & \
           (np.bincount(t.s[C & prone & t.keep], minlength=t.nS) > 0)
    M = T & prone & t.keep & both[t.s]
    sv = np.bincount(t.s[M], weights=pre[M], minlength=t.nS)
    n = np.bincount(t.s[M], minlength=t.nS)
    return float(np.mean(sv[n > 0] / n[n > 0]))


def global_part() -> list:
    S = gd.bangun("0.5")
    tambahan(S)
    act = S.seqs.month.to_numpy()
    t = gd.Tanggal(S, act, actual_ok=True)
    V = spesifikasi(S, t)
    est = {k: gd.rata(v) for k, v in V.items()}
    rng = np.random.default_rng(SEED_RI)
    D = pd.DataFrame([{k: gd.rata(v) for k, v in spesifikasi(S, gd.Tanggal(
        S, rng.integers(gd.LO, gd.HI + 1, size=len(act)))).items()} for _ in range(K)])
    rows = []
    for k, v in V.items():
        ri = D[k].to_numpy()
        se = np.nanstd(ri, ddof=1)
        rows.append(dict(estimand=k, estimasi=est[k], n=int((~np.isnan(v)).sum()), se_ri=se,
                         ci_lo=est[k] - 1.959964 * se, ci_hi=est[k] + 1.959964 * se,
                         p_ri=float(np.nanmean(np.abs(ri - np.nanmean(ri)) >= abs(est[k] - np.nanmean(ri)))),
                         catatan=""))
    # E3: RI with placebo dates outside +-72 months of each sequence's actual date
    a = gd.luaran(S, "n_all")
    T, C = S.rows["T"].to_numpy(), S.rows.band.to_numpy() == "C"

    def h1(tt):
        return gd.rata(tt.kontras(tt.win(a, 0, 35, "any") - tt.win(a, -36, -1, "any"), T, C))
    h1_act = h1(t)
    rng3 = np.random.default_rng(SEED_RI)
    draws = []
    for _ in range(K):
        dd = rng3.integers(gd.LO, gd.HI + 1, size=len(act))
        bad = np.abs(dd - act) <= EXCL
        while bad.any():
            dd[bad] = rng3.integers(gd.LO, gd.HI + 1, size=int(bad.sum()))
            bad = np.abs(dd - act) <= EXCL
        draws.append(h1(gd.Tanggal(S, dd)))
    se3 = float(np.std(draws, ddof=1))
    n_used = int((~np.isnan(t.kontras(t.win(a, 0, 35, "any") - t.win(a, -36, -1, "any"), T, C))).sum())
    rows.append(dict(estimand="E3_RI_tanpa_tumpang_tindih_72bln", estimasi=h1_act, n=n_used, se_ri=se3,
                     ci_lo=h1_act - 1.959964 * se3, ci_hi=h1_act + 1.959964 * se3,
                     p_ri=float(np.mean(np.abs(np.array(draws) - np.mean(draws)) >= abs(h1_act - np.mean(draws)))),
                     catatan="RI tanggal plasebo di luar +-72 bulan"))
    # E4: country bootstrap of H1
    d = t.kontras(t.win(a, 0, 35, "any") - t.win(a, -36, -1, "any"), T, C)
    ctry = S.seqs.ctry.to_numpy()
    ok = ~np.isnan(d)
    cs = np.unique(ctry[ok])
    idx = {c: np.where(ok & (ctry == c))[0] for c in cs}
    rb = np.random.default_rng(SEED_BOOT)
    bs = [np.mean(d[np.concatenate([idx[c] for c in rb.choice(cs, size=len(cs))])]) for _ in range(B)]
    rows.append(dict(estimand="E4_bootstrap_negara", estimasi=h1_act, n=len(cs), se_ri=float(np.std(bs, ddof=1)),
                     ci_lo=float(np.percentile(bs, 2.5)), ci_hi=float(np.percentile(bs, 97.5)), p_ri=np.nan,
                     catatan=f"{len(cs)} negara, persentil"))
    # E9
    rows.append(dict(estimand="E9_dasar_sel_T_rawan", estimasi=dasar_rawan(S, t), n=np.nan, se_ri=np.nan,
                     ci_lo=np.nan, ci_hi=np.nan, p_ri=np.nan, catatan="rata-rata pra Y1, bukan efek"))
    # E2: joint Wald test of the five pre bins
    bV = pd.read_csv(TB / "g4_01_es_bV.csv")
    pre = bV.bin.str.match(r"ES_-[2-6]$").to_numpy()
    b = bV.b.to_numpy()[pre]
    Vm = bV.drop(columns=["bin", "b"]).to_numpy()[np.ix_(pre, pre)]
    chi2 = float(b @ np.linalg.solve(Vm, b))
    k = len(b)
    p = gammaincc(k / 2, chi2 / 2)          # chi-square survival function, k degrees of freedom
    rows.append(dict(estimand="E2_uji_gabungan_bin_pra", estimasi=chi2, n=k, se_ri=np.nan, ci_lo=np.nan,
                     ci_hi=np.nan, p_ri=p, catatan="chi2 Wald, V bootstrap urutan"))
    log.info(f"sequences {len(act)}; pop7>=100k: {int((S.seqs.pop7 >= 1e5).sum())}; nT>=3: "
             f"{int((S.seqs.nT_all >= 3).sum())}; countries in bootstrap {len(cs)}")
    return rows


def gammaincc(a: float, x: float) -> float:
    """Regularized upper incomplete gamma Q(a, x) by series/continued fraction (Numerical Recipes)."""
    from math import exp, lgamma, log
    if x < a + 1:
        s, term, n = 1 / a, 1 / a, a
        while abs(term) > 1e-15 * abs(s):
            n += 1
            term *= x / n
            s += term
        return 1 - s * exp(-x + a * log(x) - lgamma(a))
    b, c, d = x + 1 - a, 1e300, 1 / (x + 1 - a)
    h, i = d, 1
    while True:
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
        i += 1
    return exp(-x + a * log(x) - lgamma(a)) * h


def indonesia_part() -> list:
    S = idd.bangun()
    R = S.rows
    T, C = (R.band == "T").to_numpy(), (R.band == "C").to_numpy()
    nT = R[R.band == "T"].groupby("e").size().reindex(range(len(S.eps)), fill_value=0).to_numpy()
    main = (nT >= 10) & (S.eps.horizon_bln.to_numpy() >= 6.0)

    def stat(p):
        v = p.kontras(p.delta("crime_theft") - p.delta("crime_assault"), T, C)
        return gd.rata(np.where(main, v, np.nan))
    est = stat(idd.Pasangan(S, S.eps.j.to_numpy(), actual_ok=True))
    rng = np.random.default_rng(20261108)
    D = np.array([stat(idd.Pasangan(S, idd.undi_plasebo(S, rng))) for _ in range(K)])
    se = np.nanstd(D, ddof=1)
    return [dict(estimand="E12_P4_pencurian_minus_penganiayaan", estimasi=est, n=int(main.sum()), se_ri=se,
                 ci_lo=est - 1.959964 * se, ci_hi=est + 1.959964 * se,
                 p_ri=float(np.nanmean(np.abs(D - np.nanmean(D)) >= abs(est - np.nanmean(D)))),
                 catatan="Indonesia, episode utama")]


def main() -> None:
    assert gd.pap_beku()
    O = pd.DataFrame(global_part() + indonesia_part())
    O.to_csv(TB / "g5_02_eksplorasi.csv", index=False)
    pd.set_option("display.width", 220)
    log.info("\n" + O.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
