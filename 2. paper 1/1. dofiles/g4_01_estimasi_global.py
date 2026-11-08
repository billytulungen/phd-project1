"""
g4_01_estimasi_global.py
------------------------
G4 desain global: semua estimand yang didaftarkan di PAP v1 (bagian 3 dan 5), dengan inferensi randomisasi
(1.000 penanggalan plasebo, seed 20261107) dan bootstrap urutan (2.000 ulangan, seed 20261109).

Mode:
  uji    : penugasan "aktual" diganti satu penanggalan plasebo (seed 1); untuk menguji kode sebelum PAP beku.
           Keluaran ditulis dengan akhiran _UJI dan tidak dipakai untuk apa pun.
  aktual : tanggal gempa sebenarnya. Hanya berjalan bila PAP_v1 beku (asersi hash di global_desain.pap_beku).

Input : 4. cleandata/global_*.parquet
Output: 5. output/tables/g4_01_estimasi_global{_UJI}.csv, g4_01_studi_peristiwa{_UJI}.csv,
        g4_01_per_urutan{_UJI}.csv, g4_01_es_bV{_UJI}.csv; log 2. log/g4_01_estimasi_global{_UJI}.log
"""
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402

PR = gd.PROJECT_ROOT
MODE = sys.argv[1] if len(sys.argv) > 1 else "uji"
assert MODE in ("uji", "aktual")
SUF = "_UJI" if MODE == "uji" else ""
K_RI, SEED_RI = 1000, 20261107
B_BOOT, SEED_BOOT = 2000, 20261109
BINS = list(range(-6, 6))            # 6-month bins [6b, 6b+5]; reference b = -1
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / f"g4_01_estimasi_global{SUF}.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g4_01")


def spesifikasi(S: gd.Sampel, t: gd.Tanggal, full: bool = True) -> dict:
    """All registered estimands at assignment t: name -> (per-sequence vector, sequence weights or None)."""
    R = S.rows
    band = R.band.to_numpy()
    T, C = R["T"].to_numpy(), band == "C"
    nb, far = R.nbT.to_numpy(), C & ~R.nbT.to_numpy()
    any_all, any_lp12 = gd.luaran(S, "n_all"), gd.luaran(S, "n_lp12")

    def y1(cs):
        return t.win(cs, 0, 35, "any") - t.win(cs, -36, -1, "any")
    Y1 = y1(any_all)
    pre_m = t.win(any_all, -36, -1, "mean")
    dar = t.win(any_all, 0, 6, "mean") - pre_m
    rek = t.win(any_all, 7, 36, "mean") - pre_m
    gab = t.win(any_all, 0, 36, "mean") - pre_m
    out = {"H1_utama": (t.kontras(Y1, T, C), None)}
    if not full:
        return out
    prone = t.prone()
    out.update({
        "P1_darurat": (t.kontras(dar, T, C), None),
        "P2_rekonstruksi": (t.kontras(rek, T, C), None),
        "P2_selisih_rek_dar": (t.kontras(rek, T, C) - t.kontras(dar, T, C), None),
        "S_gabung_bulanan_0_36": (t.kontras(gab, T, C), None),
        "P3_tetangga_darurat": (t.kontras(dar, nb, far), None),
        "P3_tetangga_Y1": (t.kontras(Y1, nb, far), None),
        "P5_terasa_vs_luar_Y1": (t.kontras(Y1, C, band == "R"), None),
        "P5_terasa_vs_luar_darurat": (t.kontras(dar, C, band == "R"), None),
        "D_VI_vs_C": (t.kontras(Y1, band == "VI", C), None),
        "D_VII_vs_C": (t.kontras(Y1, band == "VII", C), None),
        "D_VIII_vs_C": (t.kontras(Y1, band == "VIII", C), None),
        "M_rawan_Y1": (t.kontras(Y1, T & prone, C & prone), None),
        "M_tidak_rawan_Y1": (t.kontras(Y1, T & ~prone, C & ~prone), None),
        "M_selisih_Y1": (t.kontras(Y1, T & prone, C & prone) - t.kontras(Y1, T & ~prone, C & ~prone), None),
        "M_selisih_P2": ((t.kontras(rek, T & prone, C & prone) - t.kontras(dar, T & prone, C & prone))
                         - (t.kontras(rek, T & ~prone, C & ~prone) - t.kontras(dar, T & ~prone, C & ~prone)), None),
        "J_state_based": (t.kontras(y1(gd.luaran(S, "n_sb_all")), T, C), None),
        "J_non_state": (t.kontras(y1(gd.luaran(S, "n_ns_all")), T, C), None),
        "J_one_sided": (t.kontras(y1(gd.luaran(S, "n_os_all")), T, C), None),
        "PT_pra_tren": (t.kontras(t.win(any_all, -18, -1, "any") - t.win(any_all, -36, -19, "any"), T, C), None),
        "R1_lp12_Y1": (t.kontras(y1(any_lp12), T, C), None),
        "R2_lp12_bulanan_0_36": (t.kontras(t.win(any_lp12, 0, 36, "mean") - t.win(any_lp12, -36, -1, "mean"), T, C),
                                 None),
        "R3_pembanding_jauh": (t.kontras(Y1, T, far), None),
    })
    w = R["pop"].fillna(0).to_numpy()
    popT = np.bincount(t.s[T & t.keep], weights=w[T & t.keep], minlength=t.nS)
    out["R4_bobot_penduduk"] = (t.kontras(Y1, T, C, w=w), popT)
    era = S.seqs.era.to_numpy()
    d = t.kontras(Y1, T, C)
    out["R5_era_atlas"] = (np.where(era == "atlas", d, np.nan), None)
    out["R5_era_realtime"] = (np.where(era == "realtime", d, np.nan), None)
    ref = t.win(any_all, -6, -1, "mean")
    for b in BINS:
        if b == -1:
            continue
        out[f"ES_{b:+d}"] = (t.kontras(t.win(any_all, 6 * b, 6 * b + 5, "mean") - ref, T, C), None)
    return out


def ringkas(vecs: dict) -> dict:
    return {k: gd.rata(v, w) for k, (v, w) in vecs.items()}


def dasar(S: gd.Sampel, t: gd.Tanggal) -> dict:
    """Pre-window mean of the outcome among group A, equal weight over sequences (for magnitudes)."""
    R = S.rows
    T = R["T"].to_numpy()
    any_all = gd.luaran(S, "n_all")
    z = np.zeros(len(R), bool)
    out = {}
    for nm, v, A in (("Y1", t.win(any_all, -36, -1, "any"), T), ("bulanan", t.win(any_all, -36, -1, "mean"), T),
                     ("Y1_C", t.win(any_all, -36, -1, "any"), R.band.to_numpy() == "C")):
        M = A & t.keep
        sv = np.bincount(t.s[M], weights=v[M], minlength=t.nS)
        n = np.bincount(t.s[M], minlength=t.nS)
        out[nm] = float(np.mean(sv[n > 0] / n[n > 0]))
    del z
    return out


def jalankan(S: gd.Sampel, dates: np.ndarray, actual_ok: bool, full: bool, label: str) -> pd.DataFrame:
    t = gd.Tanggal(S, dates, actual_ok=actual_ok)
    vecs = spesifikasi(S, t, full)
    est = ringkas(vecs)
    base = dasar(S, t)
    rng = np.random.default_rng(SEED_RI)
    actual = S.seqs.month.to_numpy()
    draws = []
    for k in range(K_RI):
        dd = rng.integers(gd.LO, gd.HI + 1, size=len(actual))
        if MODE == "uji":                       # never use the actual dates in test mode
            assert np.mean(dd == actual) < 0.2
        draws.append(ringkas(spesifikasi(S, gd.Tanggal(S, dd, actual_ok=False), full)))
        if (k + 1) % 250 == 0:
            log.info(f"  [{label}] RI draws {k + 1}/{K_RI}")
    D = pd.DataFrame(draws)
    rngb = np.random.default_rng(SEED_BOOT)
    nS = len(S.seqs)
    idx = rngb.integers(0, nS, size=(B_BOOT, nS))
    rows = []
    for k, (v, w) in vecs.items():
        bs = np.array([gd.rata(v[i], None if w is None else w[i]) for i in idx])
        ri = D[k].to_numpy()
        se_ri = np.nanstd(ri, ddof=1)
        rows.append(dict(spesifikasi=label, estimand=k, estimasi=est[k], n_urutan=int((~np.isnan(v)).sum()),
                         se_ri=se_ri, ci_ri_lo=est[k] - 1.959964 * se_ri, ci_ri_hi=est[k] + 1.959964 * se_ri,
                         p_ri=float(np.nanmean(np.abs(ri - np.nanmean(ri)) >= abs(est[k] - np.nanmean(ri)))),
                         mean_plasebo=float(np.nanmean(ri)), se_boot=float(np.nanstd(bs, ddof=1)),
                         ci_boot_lo=float(np.nanpercentile(bs, 2.5)), ci_boot_hi=float(np.nanpercentile(bs, 97.5)),
                         dasar_Y1_T=base["Y1"], dasar_bulanan_T=base["bulanan"], dasar_Y1_C=base["Y1_C"]))
    out = pd.DataFrame(rows)
    if full:
        # per-sequence vectors for the event study (bootstrap covariance) and the main estimand (influence)
        es = [k for k in vecs if k.startswith("ES_")]
        M = np.column_stack([vecs[k][0] for k in es])
        okr = ~np.isnan(M).any(axis=1)
        bsm = np.array([np.nanmean(M[okr][i % okr.sum()], axis=0) for i in rngb.integers(0, okr.sum(),
                                                                                           size=(B_BOOT, okr.sum()))])
        V = np.cov(bsm, rowvar=False)
        bV = pd.DataFrame(V, columns=es)
        bV.insert(0, "b", np.nanmean(M[okr], axis=0))
        bV.insert(0, "bin", es)
        bV.to_csv(PR / "5. output" / "tables" / f"g4_01_es_bV{SUF}.csv", index=False)
        per = S.seqs[["seq_id", "time", "mag", "place", "era"]].copy()
        per["d_H1"] = vecs["H1_utama"][0]
        per["n_T"] = np.bincount(t.s[S.rows["T"].to_numpy() & t.keep], minlength=nS)
        per.to_csv(PR / "5. output" / "tables" / f"g4_01_per_urutan{SUF}.csv", index=False)
    return out


def main() -> None:
    log.info(f"MODE {MODE}")
    S = gd.bangun("0.5")
    if MODE == "aktual":
        assert gd.pap_beku(), "PAP_v1 not frozen"
        dates, ok = S.seqs.month.to_numpy(), True
    else:
        dates, ok = np.random.default_rng(1).integers(gd.LO, gd.HI + 1, size=len(S.seqs)), False
    res = [jalankan(S, dates, ok, True, "utama")]
    S1 = gd.bangun("1")
    d1 = S1.seqs.month.to_numpy() if MODE == "aktual" else np.random.default_rng(1).integers(gd.LO, gd.HI + 1,
                                                                                               size=len(S1.seqs))
    res.append(jalankan(S1, d1, ok, False, "R6_sel_1_derajat"))
    SB = gd.bangun("0.5", semua_negara=True)
    dB = SB.seqs.month.to_numpy() if MODE == "aktual" else np.random.default_rng(1).integers(gd.LO, gd.HI + 1,
                                                                                               size=len(SB.seqs))
    res.append(jalankan(SB, dB, ok, False, "R7_semua_negara"))
    O = pd.concat(res, ignore_index=True)
    # Benjamini-Hochberg q within the mechanism family (registered)
    fam = O.estimand.isin(["P1_darurat", "P2_selisih_rek_dar", "P3_tetangga_darurat", "P5_terasa_vs_luar_Y1",
                           "M_selisih_P2"]) & (O.spesifikasi == "utama")
    p = O.loc[fam, "p_ri"].to_numpy()
    order = np.argsort(p)
    q = np.empty_like(p)
    m = len(p)
    q[order] = np.minimum.accumulate((p[order] * m / np.arange(1, m + 1))[::-1])[::-1]
    O["q_bh_mekanisme"] = np.nan
    O.loc[fam, "q_bh_mekanisme"] = np.minimum(q, 1)
    O.to_csv(PR / "5. output" / "tables" / f"g4_01_estimasi_global{SUF}.csv", index=False)
    pd.set_option("display.width", 250)
    log.info("\n" + O[["spesifikasi", "estimand", "estimasi", "n_urutan", "se_ri", "p_ri", "se_boot", "ci_boot_lo",
                       "ci_boot_hi", "mean_plasebo"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
