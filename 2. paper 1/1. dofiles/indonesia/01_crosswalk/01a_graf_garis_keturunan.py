# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01a_graf_garis_keturunan.py, diubah: path saja
"""
01a_graf_garis_keturunan.py
---------------------------
Stage 1a: village lineage graph from the official BPS history tables (copied from drive BILLY).
Each table row is one lineage with a village code per vintage (semester); a split village carries its parent's code
in the vintages before the split. Nodes are (vintage, code); edges join consecutive non-empty codes in a row.
Sources sharing a vintage (e.g. 2010_1 in both 1998-2013 and 2010-2015) meet at the same node, so the union of all
tables is one graph over 1998-2021. Connected components = lineage clusters.

Input:  00. input/billy/Crosswalks/village_crosswalk_{1998_2013,2010_2015,2013_2018,2014_2021}/
Output: 3. temp/cw/nodes.parquet (node, vintage, code, name, source), 3. temp/cw/edges.parquet (a, b, source),
        3. temp/cw/components.parquet (node, comp), quality_reports/qa/01a_graf_qa.md

Notes:
  - Only village-level codes (10 digits, last three digits not '000') are kept.
  - Vintage labels: 'YYYY' (annual), 'YYYY_s' (semester), PODES2008/PODES2011/PODES2014 (codes used in those PODES),
    SE2006, RD2010, SP2010, PPLS2011. Column order inside each table is chronological and is kept as the edge order.
"""
import glob
import logging
import re
import sys
from datetime import date
from pathlib import Path

import dbfread
import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CW = PROJECT_ROOT / "00. input" / "Crosswalks"
TMP = PROJECT_ROOT / "3. temp" / "cw"
TMP.mkdir(parents=True, exist_ok=True)
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01a_graf_qa.md"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "01a_graf_garis_keturunan.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
# census-specific numbering columns are skipped when edges are built (their codes follow other numberings; 01e,
# 27 Oct), so rows link 2006 -> 2007 directly; they remain available as nodes for matching only
CENSUS_COLS = {"SE2006", "RD2010", "SP2010", "PPLS2011"}
SPECIAL = {"IDPODES": "PODES2008", "IDPODES11": "PODES2011", "IDPODES14": "PODES2014", "ID_SE06": "SE2006",
           "ID_RD2010": "RD2010", "ID_SP2010": "SP2010", "ID_PPLS11": "PPLS2011"}


def vintage_of(col: str):
    """Vintage label for an ID column, or None for non-ID columns."""
    c = col.upper()
    if c in SPECIAL:
        return SPECIAL[c]
    m = re.fullmatch(r"(?:ID|DESA)(\d{4})(?:_(\d))?", c)
    if m:
        return m.group(1) + (f"_{m.group(2)}" if m.group(2) else "")
    return None


def name_col(cols, idc):
    """Matching name column for an ID column."""
    c = idc.upper()
    cand = [c.replace("ID", "NM", 1), c.replace("DESA", "NMDS", 1), c.replace("ID_", "NM_", 1),
            "NMSP2010" if c == "ID_SP2010" else "", "NMPODES" + c[7:] if c.startswith("IDPODES") else ""]
    up = {x.upper(): x for x in cols}
    for k in cand:
        if k and k != c and k in up:
            return up[k]
    return None


def clean_code(s: pd.Series) -> pd.Series:
    s = s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    s = s.where(s.str.fullmatch(r"\d{10}"))
    return s.where(s.str[-3:] != "000")


def ingest(df: pd.DataFrame, source: str, nodes: list, edges: list) -> None:
    """Add one lineage table to the node and edge lists."""
    idcols = [c for c in df.columns if vintage_of(c)]
    vins = [vintage_of(c) for c in idcols]
    codes = pd.DataFrame({v: clean_code(df[c]) for v, c in zip(vins, idcols)})
    names = pd.DataFrame({v: (df[name_col(df.columns, c)].astype(str).str.strip().str.upper()
                              if name_col(df.columns, c) else "") for v, c in zip(vins, idcols)})
    for v in vins:
        ok = codes[v].notna()
        nodes.append(pd.DataFrame({"node": v + "|" + codes.loc[ok, v], "vintage": v, "code": codes.loc[ok, v],
                                   "name": names.loc[ok, v] if isinstance(names[v], pd.Series) else "",
                                   "source": source}))
    # edges between consecutive non-empty codes along each row
    arr = codes.to_numpy(dtype=object)
    for i in range(arr.shape[0]):
        prev = None
        for j in range(arr.shape[1]):
            c = arr[i, j]
            if vins[j] in CENSUS_COLS:
                continue
            if isinstance(c, str):
                cur = vins[j] + "|" + c
                if prev is not None and prev != cur:
                    edges.append((prev, cur, source))
                prev = cur
    log.info(f"{source}: rows {len(df):,}, vintages {len(vins)} ({vins[0]} -> {vins[-1]})")


nodes, edges = [], []
for f in sorted(glob.glob(str(CW / "village_crosswalk_1998_2013" / "*.dbf"))):
    ingest(pd.DataFrame(iter(dbfread.DBF(f, encoding="latin1"))), "bps_1998_2013", nodes, edges)
for f in sorted(glob.glob(str(CW / "village_crosswalk_2010_2015" / "*.dbf"))):
    ingest(pd.DataFrame(iter(dbfread.DBF(f, encoding="latin1"))), "bps_2010_2015", nodes, edges)
for sh, d in pd.read_excel(CW / "village_crosswalk_2013_2018" / "desa_2013_2018_1.xls", sheet_name=None,
                           dtype=str).items():
    ingest(d, "bps_2013_2018", nodes, edges)
for sh, d in pd.read_excel(CW / "village_crosswalk_2014_2021" / "data_histori_2014_2_hingga_2019_2.xlsx",
                           sheet_name=None, dtype=str).items():
    ingest(d, "bps_histori_2014_2019", nodes, edges)
for f in ["hirarki_desa_2019_2020.dbf", "hirarki_desa_2020.dbf", "hirarki_desa_2021.dbf"]:
    ingest(pd.DataFrame(iter(dbfread.DBF(CW / "village_crosswalk_2014_2021" / f, encoding="latin1"))),
           "bps_hirarki_" + f[13:-4], nodes, edges)

N = pd.concat(nodes, ignore_index=True)
E = pd.DataFrame(edges, columns=["a", "b", "source"]).drop_duplicates(["a", "b"])
# one row per node; keep the most frequent name
Nn = (N.groupby(["node", "vintage", "code"]).agg(name=("name", lambda s: s.mode().iat[0] if len(s.mode()) else ""),
                                                 n_src=("source", "nunique")).reset_index())
log.info(f"nodes {len(Nn):,}, edges {len(E):,}")

# union-find over nodes
idx = {n: i for i, n in enumerate(Nn.node)}
par = np.arange(len(idx))


def find(x: int) -> int:
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


for a, b in zip(E.a.map(idx), E.b.map(idx)):
    ra, rb = find(a), find(b)
    if ra != rb:
        par[max(ra, rb)] = min(ra, rb)
Nn["comp"] = [find(i) for i in range(len(Nn))]
Nn.to_parquet(TMP / "nodes.parquet", index=False)
E.to_parquet(TMP / "edges.parquet", index=False)

# QA
vorder = list(dict.fromkeys(N.vintage))
cs = Nn.groupby("comp").agg(n_nodes=("node", "size"), n_vint=("vintage", "nunique"))
per_v = Nn.groupby(["comp", "vintage"]).size().unstack(fill_value=0)
multi = (per_v > 1).sum(axis=1)  # vintages in which a component holds more than one village
lines = ["# QA Tahap 1a: graf garis keturunan desa BPS", "", f"Dibuat {date.today()}.", "",
         f"Simpul (vintage, kode): {len(Nn):,}. Sisi: {len(E):,}. Komponen: {cs.shape[0]:,}.", "",
         f"Ukuran komponen (jumlah simpul): median {cs.n_nodes.median():.0f}, p99 {cs.n_nodes.quantile(.99):.0f}, "
         f"maks {cs.n_nodes.max():,}.", "",
         f"Komponen yang memuat lebih dari satu desa di sedikitnya satu vintage (pemekaran/penggabungan): "
         f"{int((multi > 0).sum()):,}.", "", "## Desa per vintage", "", "| Vintage | Desa |", "|---|---|"]
lines += [f"| {v} | {int((Nn.vintage == v).sum()):,} |" for v in vorder]
big = cs.sort_values("n_nodes", ascending=False).head(10)
lines += ["", "## Sepuluh komponen terbesar (cek penggabungan berlebihan)", "", "| Komponen | Simpul | Vintage |",
          "|---|---|---|"] + [f"| {i} | {r.n_nodes} | {r.n_vint} |" for i, r in big.iterrows()]
QA.write_text("\n".join(lines))
log.info(f"components {cs.shape[0]:,}; max size {cs.n_nodes.max():,}; QA {QA}")
