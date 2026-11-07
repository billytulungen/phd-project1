"""
g1_03_luaran_global.py
----------------------
Panel luaran global: kejadian UCDP GED 26.1 (1989-2025) per sel PRIO-GRID 0,5 derajat x bulan. Hanya data luaran;
TIDAK ada data gempa yang dibaca (G1, sebelum PAP). Panel paparan dan luaran disimpan terpisah dan baru digabung
sesudah PAP dibekukan.

Definisi (codebook GED 26.1, `00. input/ucdp_ged/dok/ged261_codebook.pdf`):
  type_of_violence 1 = state-based, 2 = non-state, 3 = one-sided.
  where_prec 1 = lokasi persis, 2 = dalam 25 km, 3 = admin tingkat 2, 4 = admin tingkat 1, 5 = garis/area,
             6 = negara, 7 = laut/udara internasional.
  date_prec  1 = tanggal persis, 2 = 2-6 hari, 3 = 8-30 hari dalam satu bulan, 4 = satu bulan tetapi tanggal
             tidak jelas, 5 = lebih dari satu bulan.
  Bulan kejadian = bulan date_start. Kejadian date_prec 5 ditandai (bulannya tidak pasti).
Semua kombinasi presisi disimpan sebagai kolom terpisah; batas presisi untuk analisis ditetapkan di PAP.
Sel tanpa baris berarti tidak ada kejadian GED tercatat (nol struktural menurut definisi GED, bukan data hilang),
selama sel itu berada di wilayah cakupan GED (global).

Input : 00. input/ucdp_ged/raw/ged261-csv.zip (GEDEvent_v26_1.csv)
Output: 4. cleandata/global_luaran_sel_bulan.parquet (hanya sel x bulan dengan >= 1 kejadian)
        quality_reports/qa/g1_03_luaran_global_qa.md; log 2. log/g1_03_luaran_global.log
"""
import logging
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
ZIP = PROJECT_ROOT / "00. input" / "ucdp_ged" / "raw" / "ged261-csv.zip"
OUT = PROJECT_ROOT / "4. cleandata" / "global_luaran_sel_bulan.parquet"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "g1_03_luaran_global_qa.md"
COLS = ["id", "year", "active_year", "type_of_violence", "where_prec", "date_prec", "date_start", "date_end",
        "priogrid_gid", "country", "country_id", "region", "best", "event_clarity"]
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "g1_03_luaran_global.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g1_03")


def md(d: pd.DataFrame) -> str:
    """Plain markdown table."""
    d = d.reset_index()
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]]
                     + ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])


def main() -> None:
    with zipfile.ZipFile(ZIP) as z:
        with z.open("GEDEvent_v26_1.csv") as f:
            G = pd.read_csv(f, usecols=COLS, low_memory=False)
    log.info(f"GED events read: {len(G):,}")
    G["date_start"] = pd.to_datetime(G.date_start, errors="coerce")
    assert G.date_start.notna().all(), "unparsed date_start"
    G["ym"] = G.date_start.dt.to_period("M")
    nogid = G.priogrid_gid.isna()
    log.info(f"events without priogrid_gid: {int(nogid.sum()):,} (where_prec: "
             f"{G.loc[nogid, 'where_prec'].value_counts().to_dict()})")
    G = G[~nogid].copy()
    G["priogrid_gid"] = G.priogrid_gid.astype(int)
    G["lp12"] = G.where_prec <= 2
    G["lp123"] = G.where_prec <= 3
    G["dp4"] = G.date_prec <= 4
    tv = {1: "sb", 2: "ns", 3: "os"}

    def agg(mask: pd.Series, suf: str) -> pd.DataFrame:
        g = G[mask].groupby(["priogrid_gid", "ym"])
        a = g.size().rename(f"n_{suf}").to_frame()
        a[f"deaths_{suf}"] = g.best.sum()
        for k, t in tv.items():
            a[f"n_{t}_{suf}"] = G[mask & (G.type_of_violence == k)].groupby(["priogrid_gid", "ym"]).size()
        return a

    parts = [agg(pd.Series(True, index=G.index), "all"),
             agg(G.lp123, "lp123"),
             agg(G.lp12, "lp12"),
             agg(G.lp12 & G.dp4, "lp12_dp4")]
    P = pd.concat(parts, axis=1)
    cnt = [c for c in P.columns if c.startswith(("n_", "deaths_"))]
    P[cnt] = P[cnt].fillna(0).astype("int64")      # zero = no GED event of that subset in a cell-month with >= 1 event
    P["n_date_prec5"] = G[G.date_prec == 5].groupby(["priogrid_gid", "ym"]).size()
    P["n_date_prec5"] = P.n_date_prec5.fillna(0).astype("int64")
    P["n_active_year"] = G[G.active_year.astype(str).str.lower() == "true"].groupby(["priogrid_gid", "ym"]).size()
    P["n_active_year"] = P.n_active_year.fillna(0).astype("int64")
    ctry = G.groupby(["priogrid_gid", "ym"]).country_id.agg(lambda s: s.mode().iat[0]).rename("country_id_mode")
    P = P.join(ctry).reset_index()
    P["year"] = P.ym.dt.year.astype(int)
    P["month"] = P.ym.dt.month.astype(int)
    P["ym"] = P.ym.astype(str)
    assert P.duplicated(["priogrid_gid", "ym"]).sum() == 0
    assert (P.n_all >= P.n_lp123).all() and (P.n_lp123 >= P.n_lp12).all() and (P.n_lp12 >= P.n_lp12_dp4).all()
    P.to_parquet(OUT, index=False)
    log.info(f"Output: {OUT.name} {len(P):,} cell-months with >= 1 event; cells {P.priogrid_gid.nunique():,}")

    by_prec = pd.crosstab(G.where_prec, G.date_prec, margins=True)
    by_year = G.groupby("year").agg(events=("id", "size"), lp12=("lp12", "sum"), deaths=("best", "sum"))
    by_type = G.groupby("type_of_violence").agg(events=("id", "size"), lp12=("lp12", "sum"))
    lines = ["# QA g1_03_luaran_global", "",
             "Hanya luaran; tidak ada data gempa dibaca. UCDP GED 26.1, 1989-2025.", "",
             f"- Kejadian GED: {len(G) + int(nogid.sum()):,}; tanpa priogrid_gid (dibuang): {int(nogid.sum()):,}.",
             f"- Sel x bulan dengan >= 1 kejadian: {len(P):,}; sel unik: {P.priogrid_gid.nunique():,}.",
             f"- Kejadian lokasi presisi <= 25 km (where_prec 1-2): {int(G.lp12.sum()):,} "
             f"({G.lp12.mean():.1%}); tanggal tidak dalam satu bulan (date_prec 5): {int((G.date_prec == 5).sum()):,}.",
             "", "## Presisi lokasi (baris) x presisi tanggal (kolom)", "", md(by_prec), "",
             "## Per jenis kekerasan", "", md(by_type), "", "## Per tahun", "", md(by_year), ""]
    QA.write_text("\n".join(lines))
    log.info("\n".join(lines[:8]))


if __name__ == "__main__":
    main()
