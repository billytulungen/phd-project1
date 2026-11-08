"""
g2_02_pilihan_daya_global.py
----------------------------
Gerbang G2 putaran 2: MDE untuk 12 kandidat spesifikasi desain global, lewat penanggalan plasebo. Himpunan kandidat,
estimand yang dinilai, ambang (MDE <= 50% dari tingkat dasar), dan urutan preferensi ditetapkan lebih dulu di
quality_reports/aturan_berhenti_daya_global.md (hash SHA-256 di log sesi 2026-11-08). Estimator TIDAK PERNAH dihitung
pada tanggal gempa sebenarnya (asersi).

Kandidat = unit {0,5 deg, 1 deg} x sampel {semua, rawan} x luaran {ind_lp12, any36_all, count_lp12}.
  - Blok 1 deg = 2 x 2 sel PRIO-GRID: MMI = maks sel anggota, penduduk = jumlah, negara = negara sel anggota
    terpadat; luaran = gabungan kejadian sel anggota.
  - Rawan = >= 1 kejadian GED (semua presisi) di bulan [d-120, d-37] (dipotong di 1989-01), berlaku untuk T dan C.
  - Sisanya sama dengan g2_01: urutan Gardner-Knopoff, populasi varian A (non-OECD), T = MMI >= 7, C = 4 <= MMI < 6,
    sel tercemar urutan lain MMI >= 6 dalam +-36 bulan dibuang, estimand rata-rata per urutan (bobot sama).
Tingkat dasar (penilaian) = rata-rata luaran pra [-36,-1] sel T, bobot sama per urutan, rata-rata atas undian.

Input : 4. cleandata/global_gempa.parquet, global_paparan_sel_gempa.parquet, global_luaran_sel_bulan.parquet
Output: 5. output/tables/g2_02_pilihan_daya_global.csv; quality_reports/qa/g2_02_pilihan_daya_global.md;
        log 2. log/g2_02_pilihan_daya_global.log
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
K_DRAWS = 1000
SEED = 20261107
Z = 1.959964 + 0.841621
THRESH = 0.50                       # MDE / base, aturan berhenti
BIAS_TOL = 0.25                     # |mean placebo| / SE
M0, M1 = pd.Period("1989-01", "M"), pd.Period("2025-12", "M")
NM = (M1 - M0).n + 1
LO, HI = 36, NM - 1 - 36
PRONE_FROM, PRONE_TO = -120, -37
OECD = {"AUS", "AUT", "BEL", "CAN", "CHL", "COL", "CRI", "CZE", "DNK", "EST", "FIN", "FRA", "DEU", "GRC", "HUN",
        "ISL", "IRL", "ISR", "ITA", "JPN", "KOR", "LVA", "LTU", "LUX", "MEX", "NLD", "NZL", "NOR", "POL", "PRT",
        "SVK", "SVN", "ESP", "SWE", "CHE", "TUR", "GBR", "USA"}
PREF = [("0.5", "semua", "ind_lp12"), ("0.5", "semua", "any36_all"), ("1", "semua", "ind_lp12"),
        ("1", "semua", "any36_all"), ("0.5", "semua", "count_lp12"), ("1", "semua", "count_lp12"),
        ("0.5", "rawan", "ind_lp12"), ("0.5", "rawan", "any36_all"), ("1", "rawan", "ind_lp12"),
        ("1", "rawan", "any36_all"), ("0.5", "rawan", "count_lp12"), ("1", "rawan", "count_lp12")]
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "g2_02_pilihan_daya_global.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g2_02")


def md(d: pd.DataFrame) -> str:
    """Plain markdown table."""
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]]
                     + ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])


def block_of(gid: np.ndarray) -> np.ndarray:
    """PRIO-GRID 0.5 deg gid -> 1 deg block id (2 x 2 cells)."""
    r, c = (gid - 1) // 720, (gid - 1) % 720
    return (r // 2) * 360 + (c // 2) + 1


def build(res: str):
    """Footprints at the chosen unit, eligible sequences, cell lists, contamination pairs (no outcome used)."""
    E = pd.read_parquet(CD / "global_gempa.parquet")
    X = pd.read_parquet(CD / "global_paparan_sel_gempa.parquet", columns=["gid", "mmi_max", "pop", "iso3", "seq_id"])
    F = X.groupby(["seq_id", "gid"]).agg(mmi=("mmi_max", "max"), pop=("pop", "max"), iso3=("iso3", "first")).reset_index()
    if res == "1":
        F["unit"] = block_of(F.gid.to_numpy())
        F = F.sort_values("pop", ascending=False)
        F = F.groupby(["seq_id", "unit"]).agg(mmi=("mmi", "max"), pop=("pop", "sum"), iso3=("iso3", "first")).reset_index()
    else:
        F["unit"] = F.gid
    main = E[E.is_main].set_index("id")
    mon = {s: (pd.Period(main.loc[s, "time"], "M") - M0).n for s in F.seq_id.unique()}
    F["month"] = F.seq_id.map(mon)
    F["target"] = ~F.iso3.isin(OECD)
    seqs = F.groupby("seq_id").agg(month=("month", "first"))
    seqs = seqs.loc[F[(F.mmi >= 7) & (F["pop"] > 0) & F.target].seq_id.unique()]
    seqs = seqs[(seqs.month >= LO) & (seqs.month <= HI)]
    S = list(seqs.index)
    Fe = F[F.seq_id.isin(S) & F.target & ((F.mmi >= 7) | ((F.mmi >= 4) & (F.mmi < 6)))].copy()
    Fe["T"] = Fe.mmi >= 7
    units = np.sort(Fe.unit.unique())
    upos = pd.Series(np.arange(len(units)), index=units)
    Fe["g"] = upos.loc[Fe.unit].to_numpy()
    sidx = pd.Series(np.arange(len(S)), index=S)
    Fe["s"] = sidx.loc[Fe.seq_id].to_numpy()
    C6 = F[F.mmi >= 6][["seq_id", "unit", "month"]]
    P = Fe[["seq_id", "unit"]].reset_index().rename(columns={"index": "row"}).merge(
        C6.rename(columns={"seq_id": "r"}), on="unit")
    P = P[P.r != P.seq_id]
    P["r_elig"] = P.r.isin(S)
    P["r_s"] = P.r.map(sidx).fillna(-1).astype(int)
    rowpos = pd.Series(np.arange(len(Fe)), index=Fe.index)
    P["rowpos"] = rowpos.loc[P.row].to_numpy()
    other_month = P.month.to_numpy()
    Fe = Fe.reset_index(drop=True)
    return Fe, units, S, seqs.month.to_numpy(), P, other_month


def outcome_cumsum(units: np.ndarray, res: str, col: str, kind: str) -> np.ndarray:
    """Cumulative unit-month outcome: kind 'ind' = indicator of >= 1 event, 'count' = number of events."""
    O = pd.read_parquet(CD / "global_luaran_sel_bulan.parquet", columns=["priogrid_gid", "ym", col])
    O = O[O[col] > 0].copy()
    O["unit"] = block_of(O.priogrid_gid.to_numpy()) if res == "1" else O.priogrid_gid
    O = O[O.unit.isin(units)]
    O["mi"] = O.ym.map(lambda s: (pd.Period(s, "M") - M0).n)
    O = O[(O.mi >= 0) & (O.mi < NM)].groupby(["unit", "mi"])[col].sum().reset_index()
    upos = pd.Series(np.arange(len(units)), index=units)
    Y = np.zeros((len(units), NM), dtype=np.int32)
    Y[upos.loc[O.unit].to_numpy(), O.mi.to_numpy()] = (O[col] > 0).astype(int) if kind == "ind" else O[col]
    cs = np.zeros((len(units), NM + 1), dtype=np.int64)
    cs[:, 1:] = np.cumsum(Y, axis=1)
    return cs


def seq_contrast(v: np.ndarray, s: np.ndarray, T: np.ndarray, keep: np.ndarray, nS: int):
    """Equal-weight mean over sequences of mean_T(v) - mean_C(v); also equal-weight mean of mean_T(v)."""
    k = keep
    key = s[k] * 2 + T[k].astype(int)
    sm = np.bincount(key, weights=v[k], minlength=2 * nS).reshape(nS, 2)
    n = np.bincount(key, minlength=2 * nS).reshape(nS, 2)
    ok = (n[:, 0] > 0) & (n[:, 1] > 0)
    if not ok.any():
        return np.nan, np.nan, 0
    m = sm[ok] / n[ok]
    return float((m[:, 1] - m[:, 0]).mean()), float(m[:, 1].mean()), int(ok.sum())


def estimate(dates, actual, Fe, P, other_month, cs, cs_prone, stat, prone_only) -> dict:
    """Within-sequence DiD at placebo dates for the pooled window, phases and pre-trend."""
    assert not np.array_equal(dates, actual), "estimator called with the actual dates"
    assert np.mean(dates == actual) < 0.2, "placebo too close to the actual assignment"
    d = dates[Fe.s.to_numpy()]
    rm = np.where(P.r_elig.to_numpy(), dates[np.clip(P.r_s.to_numpy(), 0, None)], other_month)
    bad = np.abs(rm - d[P.rowpos.to_numpy()]) <= 36
    keep = np.ones(len(Fe), bool)
    keep[P.rowpos.to_numpy()[bad]] = False
    g = Fe.g.to_numpy()
    if prone_only:
        lo = np.clip(d + PRONE_FROM, 0, None)
        keep &= (cs_prone[g, d + PRONE_TO + 1] - cs_prone[g, lo]) > 0

    def win(a, b):
        n = cs[g, d + b + 1] - cs[g, d + a]
        return (n > 0).astype(float) if stat == "any" else n / (b - a + 1)
    pre = win(-36, -1)
    if stat == "any":
        stats = {"gabung": win(0, 35) - pre, "pra_tren": win(-18, -1) - win(-36, -19)}
    else:
        stats = {"gabung": win(0, 36) - pre, "darurat": win(0, 6) - pre, "rekonstruksi": win(7, 36) - pre,
                 "pra_tren": win(-18, -1) - win(-36, -19)}
    s, T, nS = Fe.s.to_numpy(), Fe["T"].to_numpy(), int(Fe.s.max()) + 1
    out = {}
    for k, v in stats.items():
        out[k], _, out[f"n_seq_{k}"] = seq_contrast(v, s, T, keep, nS)
    _, out["base_pre_T"], _ = seq_contrast(pre, s, T, keep, nS)
    out["n_T"], out["n_C"] = int((keep & T).sum()), int((keep & ~T).sum())
    return out


def main() -> None:
    spec = {"ind_lp12": ("n_lp12", "ind", "mean"), "any36_all": ("n_all", "ind", "any"),
            "count_lp12": ("n_lp12", "count", "mean")}
    rows = []
    for res in ("0.5", "1"):
        Fe, units, S, actual, P, other_month = build(res)
        log.info(f"[{res} deg] sequences {len(S)}; units T {int(Fe['T'].sum()):,} C {int((~Fe['T']).sum()):,}; "
                 f"contamination pairs {len(P):,}")
        cs_prone = outcome_cumsum(units, res, "n_all", "ind")
        for yname, (col, kind, stat) in spec.items():
            cs = outcome_cumsum(units, res, col, kind)
            Y = np.diff(cs[np.unique(Fe.g)], axis=1)      # round-1 style base: footprint units, all months
            if stat == "any":
                w = cs[np.unique(Fe.g)][:, 36:] - cs[np.unique(Fe.g)][:, :-36]
                base_r1 = float((w > 0).mean())
            else:
                base_r1 = float(Y.mean())
            for samp in ("semua", "rawan"):
                rng = np.random.default_rng(SEED)
                D = pd.DataFrame([estimate(rng.integers(LO, HI + 1, size=len(S)), actual, Fe, P, other_month, cs,
                                           cs_prone, stat, samp == "rawan") for _ in range(K_DRAWS)])
                base = D.base_pre_T.mean()
                for est in [c for c in D.columns if not c.startswith(("n_", "base_"))]:
                    se = D[est].std(ddof=1)
                    rows.append(dict(unit=res, sampel=samp, luaran=yname, estimand=est, n_urutan_layak=len(S),
                                     n_urutan_rata2=round(D[f"n_seq_{est}"].mean(), 1), sel_T_rata2=round(D.n_T.mean()),
                                     sel_C_rata2=round(D.n_C.mean()), mean_plasebo=round(D[est].mean(), 5),
                                     se=round(se, 5), mde=round(Z * se, 5), dasar_pra_T=round(base, 5),
                                     mde_pct_dasar=round(100 * Z * se / base, 1), dasar_putaran1=round(base_r1, 5),
                                     mde_pct_dasar_putaran1=round(100 * Z * se / base_r1, 1),
                                     bias_per_se=round(abs(D[est].mean()) / se, 3)))
                g = rows[-len([c for c in D.columns if not c.startswith(("n_", "base_"))])]
                log.info(f"  {res} deg | {samp} | {yname}: gabung MDE {g['mde']} / dasar {g['dasar_pra_T']} = "
                         f"{g['mde_pct_dasar']}% (urutan rata2 {g['n_urutan_rata2']}, T {g['sel_T_rata2']})")
    R = pd.DataFrame(rows)
    R.to_csv(PROJECT_ROOT / "5. output" / "tables" / "g2_02_pilihan_daya_global.csv", index=False)
    G = R[R.estimand == "gabung"].copy()
    G["lolos"] = (G.mde_pct_dasar <= 100 * THRESH) & (G.bias_per_se <= BIAS_TOL)
    G["pref"] = [PREF.index((u, s, y)) + 1 for u, s, y in zip(G.unit, G.sampel, G.luaran)]
    G = G.sort_values("pref")
    pick = G[G.lolos].head(1)
    verdict = (f"Terpilih: kandidat {int(pick.pref.iat[0])} ({pick.unit.iat[0]} deg, {pick.sampel.iat[0]}, "
               f"{pick.luaran.iat[0]}), MDE {pick.mde_pct_dasar.iat[0]}% dari dasar." if len(pick) else
               "Tidak ada kandidat yang lolos: desain global didaftarkan sebagai nol berbatas dengan kandidat 1.")
    log.info(verdict)
    cols = ["pref", "unit", "sampel", "luaran", "n_urutan_rata2", "sel_T_rata2", "sel_C_rata2", "mde",
            "dasar_pra_T", "mde_pct_dasar", "mde_pct_dasar_putaran1", "bias_per_se", "lolos"]
    lines = ["# QA g2_02_pilihan_daya_global", "",
             "Penanggalan plasebo saja (1.000 undian, seed 20261107); aturan di "
             "quality_reports/aturan_berhenti_daya_global.md. Estimand gabungan.", "", md(G[cols]), "",
             verdict, "", "## Semua estimand", "", md(R), ""]
    (PROJECT_ROOT / "quality_reports" / "qa" / "g2_02_pilihan_daya_global.md").write_text("\n".join(lines))
    log.info("\n" + G[cols].to_string(index=False))


if __name__ == "__main__":
    main()
