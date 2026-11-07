"""
g2_01_gerbang_daya_global.py
----------------------------
Gerbang G2 desain global: struktur sampel, guncangan efektif, dan efek terkecil yang bisa dideteksi (MDE) lewat
penanggalan plasebo. Estimator TIDAK PERNAH dihitung pada tanggal gempa sebenarnya (asersi): luaran hanya dipasangkan
dengan tanggal acak. Spesifikasi di sini adalah spesifikasi gerbang, bukan PAP; PAP menetapkan versi final.

Desain gerbang (dicatat di quality_reports/rantai_desain_global.md):
  - Urutan gempa (Gardner-Knopoff, g1_02). Jejak urutan = MMI maksimum per sel atas semua gempa anggota.
  - Urutan layak: jejak punya >= 1 sel MMI >= 7 berpenduduk di negara sasaran; tanggal gempa utama 1992-01..2022-12
    (supaya +-36 bulan berada di dalam cakupan UCDP 1989-2025).
  - Sel perlakuan T: MMI jejak >= 7. Sel pembanding C: 4 <= MMI jejak < 6 (pita terasa). Pita VI tidak dipakai di
    kontras utama. Hanya sel di negara sasaran.
  - Kebersihan: sel dibuang dari tumpukan s bila terguncang MMI >= 6 oleh urutan lain dalam +-36 bulan dari s.
  - Luaran sel-bulan Y = 1{>= 1 kejadian UCDP GED dengan where_prec <= 2}. Statistik sel = rata-rata bulanan.
    Pra = bulan [-36,-1]; darurat = [0,6]; rekonstruksi = [7,36]; bulan 0 = bulan gempa.
  - Estimand: rata-rata atas urutan (bobot sama) dari d_s = mean_T(post - pra) - mean_C(post - pra).
    Uji pra-tren: [-18,-1] vs [-36,-19] dengan bentuk yang sama.
  - Penanggalan plasebo: urutan layak diberi bulan acak seragam di [1992-01, 2022-12]; urutan lain tetap pada tanggal
    aslinya (hanya sebagai pencemar). SE = sd atas undian; MDE = 2,80 x SE (dua sisi 5%, daya 80%).
  - Varian negara: (A) negara non-OECD (utama); (B) semua negara.

Input : 4. cleandata/global_gempa.parquet, global_paparan_sel_gempa.parquet, global_luaran_sel_bulan.parquet
Output: 5. output/tables/g2_01_gerbang_daya_global.csv; quality_reports/qa/g2_01_gerbang_daya_global.md;
        log 2. log/g2_01_gerbang_daya_global.log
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
M0, M1 = pd.Period("1989-01", "M"), pd.Period("2025-12", "M")
NM = (M1 - M0).n + 1
LO, HI = 36, NM - 1 - 36            # month indices allowed for the main shock
OECD = {"AUS", "AUT", "BEL", "CAN", "CHL", "COL", "CRI", "CZE", "DNK", "EST", "FIN", "FRA", "DEU", "GRC", "HUN",
        "ISL", "IRL", "ISR", "ITA", "JPN", "KOR", "LVA", "LTU", "LUX", "MEX", "NLD", "NZL", "NOR", "POL", "PRT",
        "SVK", "SVN", "ESP", "SWE", "CHE", "TUR", "GBR", "USA"}
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "g2_01_gerbang_daya_global.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g2_01")


def md(d: pd.DataFrame) -> str:
    """Plain markdown table."""
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]]
                     + ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])


def build(variant: str):
    """Footprints, eligible sequences, cell lists and contamination pairs (no outcome used)."""
    E = pd.read_parquet(CD / "global_gempa.parquet")
    X = pd.read_parquet(CD / "global_paparan_sel_gempa.parquet", columns=["id", "gid", "mmi_max", "pop", "iso3", "seq_id"])
    F = X.groupby(["seq_id", "gid"]).agg(mmi=("mmi_max", "max"), pop=("pop", "max"), iso3=("iso3", "first")).reset_index()
    main = E[E.is_main].set_index("id")
    F["month"] = F.seq_id.map(lambda s: (pd.Period(main.loc[s, "time"], "M") - M0).n)
    if variant == "A":
        F["target"] = ~F.iso3.isin(OECD)
    else:
        F["target"] = True
    seqs = F.groupby("seq_id").agg(month=("month", "first"))
    elig = F[(F.mmi >= 7) & (F["pop"] > 0) & F.target].seq_id.unique()
    seqs = seqs.loc[elig]
    seqs = seqs[(seqs.month >= LO) & (seqs.month <= HI)]
    S = list(seqs.index)
    Fe = F[F.seq_id.isin(S) & F.target & ((F.mmi >= 7) | ((F.mmi >= 4) & (F.mmi < 6)))].copy()
    Fe["T"] = Fe.mmi >= 7
    cells = np.sort(Fe.gid.unique())
    gpos = pd.Series(np.arange(len(cells)), index=cells)
    Fe["g"] = gpos.loc[Fe.gid].to_numpy()
    sidx = pd.Series(np.arange(len(S)), index=S)
    Fe["s"] = sidx.loc[Fe.seq_id].to_numpy()
    # contamination pairs: (row in Fe, other sequence r with MMI >= 6 at that cell)
    C6 = F[F.mmi >= 6][["seq_id", "gid", "month"]]
    P = Fe[["seq_id", "gid"]].reset_index().rename(columns={"index": "row"}).merge(
        C6.rename(columns={"seq_id": "r"}), on="gid")
    P = P[P.r != P.seq_id]
    P["r_elig"] = P.r.isin(S)
    P["r_s"] = P.r.map(sidx).fillna(-1).astype(int)
    rowpos = pd.Series(np.arange(len(Fe)), index=Fe.index)
    P["rowpos"] = rowpos.loc[P.row].to_numpy()
    actual = seqs.month.to_numpy()
    return Fe.reset_index(drop=True), cells, S, actual, P


def outcome_cumsum(cells: np.ndarray, col: str = "n_lp12") -> tuple[np.ndarray, float]:
    """Cumulative monthly indicator (events of subset `col`) for the given cells; base rate over these cells."""
    O = pd.read_parquet(CD / "global_luaran_sel_bulan.parquet", columns=["priogrid_gid", "ym", col])
    O = O[(O[col] > 0) & O.priogrid_gid.isin(cells)]
    gpos = pd.Series(np.arange(len(cells)), index=cells)
    mi = O.ym.map(lambda s: (pd.Period(s, "M") - M0).n).to_numpy()
    Y = np.zeros((len(cells), NM), dtype=np.int8)
    ok = (mi >= 0) & (mi < NM)
    Y[gpos.loc[O.priogrid_gid[ok]].to_numpy(), mi[ok]] = 1
    cs = np.zeros((len(cells), NM + 1), dtype=np.int32)
    cs[:, 1:] = np.cumsum(Y, axis=1)
    return cs, float(Y.mean())


def estimate(dates: np.ndarray, actual: np.ndarray, Fe: pd.DataFrame, P: pd.DataFrame, cs: np.ndarray,
             other_month: np.ndarray, stat: str = "mean") -> dict:
    """Equal-weight within-sequence DiD for each window at the given (placebo) dates."""
    assert not np.array_equal(dates, actual), "estimator called with the actual dates"
    assert np.mean(dates == actual) < 0.2, "placebo too close to the actual assignment"
    d = dates[Fe.s.to_numpy()]
    # contamination with these dates
    rm = np.where(P.r_elig.to_numpy(), dates[np.clip(P.r_s.to_numpy(), 0, None)], other_month)
    bad = np.abs(rm - d[P.rowpos.to_numpy()]) <= 36
    dirty = np.zeros(len(Fe), bool)
    dirty[P.rowpos.to_numpy()[bad]] = True
    g = Fe.g.to_numpy()

    def win(a, b):  # mean monthly indicator over months [d+a, d+b], or any event in the window
        n = cs[g, d + b + 1] - cs[g, d + a]
        return (n > 0).astype(float) if stat == "any" else n / (b - a + 1)
    pre = win(-36, -1)
    stats = {"darurat": win(0, 6) - pre, "rekonstruksi": win(7, 36) - pre, "gabung_0_36": win(0, 36) - pre,
             "pra_tren": win(-18, -1) - win(-36, -19)}
    if stat == "any":   # windows of unequal length: compare equal-length windows only
        stats = {"gabung_0_35": win(0, 35) - win(-36, -1), "pra_tren": win(-18, -1) - win(-36, -19)}
    keep = ~dirty
    T = Fe["T"].to_numpy()
    s = Fe.s.to_numpy()
    out = {}
    for k, v in stats.items():
        df = pd.DataFrame(dict(s=s[keep], T=T[keep], v=v[keep]))
        m = df.groupby(["s", "T"]).v.mean().unstack()
        m = m.dropna()
        out[k] = float((m[True] - m[False]).mean()) if len(m) else np.nan
        out[f"n_seq_{k}"] = int(len(m))
    out["n_T_cells"] = int((keep & T).sum())
    out["n_C_cells"] = int((keep & ~T).sum())
    return out


def main() -> None:
    rows, lines = [], ["# QA g2_01_gerbang_daya_global", "",
                       "Gerbang daya uji desain global, penanggalan plasebo saja; estimator tidak dihitung pada "
                       "tanggal sebenarnya. Luaran: sel-bulan dengan >= 1 kejadian UCDP GED where_prec <= 2.", ""]
    for variant, col, stat in (("A", "n_lp12", "mean"), ("B", "n_lp12", "mean"), ("A", "n_all", "mean"),
                               ("A", "n_lp12", "any"), ("A", "n_all", "any")):
        Fe, cells, S, actual, P = build(variant)
        E = pd.read_parquet(CD / "global_gempa.parquet")
        main = E[E.is_main].set_index("id")
        other_month = P.r.map(lambda r: (pd.Period(main.loc[r, "time"], "M") - M0).n).to_numpy()
        cs, base = outcome_cumsum(cells, col)
        if stat == "any":   # base = share of 36-month windows with >= 1 event, all start months, these cells
            w = cs[:, 36:] - cs[:, :-36]
            base = float((w > 0).mean())
        log.info(f"[{variant}] eligible sequences {len(S)}; footprint cells T {int(Fe['T'].sum()):,}, "
                 f"C {int((~Fe['T']).sum()):,}; contamination pairs {len(P):,}; base rate (all months, these cells) "
                 f"{base:.4f}")
        rng = np.random.default_rng(SEED)
        draws = []
        for k in range(K_DRAWS):
            dates = rng.integers(LO, HI + 1, size=len(S))
            draws.append(estimate(dates, actual, Fe, P, cs, other_month, stat))
            if (k + 1) % 250 == 0:
                log.info(f"  [{variant}] draws {k + 1}/{K_DRAWS}")
        D = pd.DataFrame(draws)
        for est in [c for c in D.columns if not c.startswith(("n_", "sel_"))]:
            se = D[est].std(ddof=1)
            rows.append(dict(varian=variant, luaran=col, statistik=stat, estimand=est, n_urutan_layak=len(S),
                             n_urutan_rata2=round(D[f"n_seq_{est}"].mean(), 1), sel_T_rata2=round(D.n_T_cells.mean()),
                             sel_C_rata2=round(D.n_C_cells.mean()), mean_plasebo=round(D[est].mean(), 5),
                             se=round(se, 5), mde=round(Z * se, 5), tingkat_dasar=round(base, 5),
                             mde_pct_dasar=round(100 * Z * se / base, 1)))
    R = pd.DataFrame(rows)
    R.to_csv(PROJECT_ROOT / "5. output" / "tables" / "g2_01_gerbang_daya_global.csv", index=False)
    lines += [md(R), "", "Varian A: negara non-OECD (utama); B: semua negara. MDE = 2,80 x SD undian plasebo "
              "(1.000 undian, seed 20261107). Tingkat dasar = rata-rata indikator sel-bulan atas semua bulan "
              "1989-2025 di sel jejak (T dan C digabung), tidak menurut status paparan.", ""]
    (PROJECT_ROOT / "quality_reports" / "qa" / "g2_01_gerbang_daya_global.md").write_text("\n".join(lines))
    log.info("\n" + R.to_string(index=False))


if __name__ == "__main__":
    main()
