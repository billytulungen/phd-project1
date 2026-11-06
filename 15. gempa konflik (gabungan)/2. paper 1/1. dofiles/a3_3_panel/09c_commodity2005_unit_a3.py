"""
09c_commodity2005_unit_a3.py
----------------------------
Leading commodity of each unit in 2005 (pre-period), mapped to a World Bank Pink Sheet price series, for the commodity
price positive control (PAP v3). No outcome data are read.

Input:  00. input/PODES/PODES 2005/podes05.dta (r404 "komoditi/produk unggulan", free text, asked if the main income
        source is agriculture, mining or manufacturing; r401a + r401b population), 4. cleandata/crosswalk_trace2005_a3.csv,
        panel_poly2005_a3.dta
Output: 4. cleandata/commodity2005_unit_a3.csv (id_parent_2005, comm05, comm_group, n_member, share_member_same)
        4. cleandata/commodity2005_text_map_a3.csv (raw text, count, mapped commodity) for audit

Mapping (upper-case text; first rule that matches): SAWIT|TBS -> palm_oil; KARET -> rubber; KAKAO|COKLAT|COKELAT|CACAO|
COCOA -> cocoa; KOPI -> coffee; KELAPA|KOPRA -> coconut; TEMBAKAU -> tobacco; TEBU|GULA -> sugar; JAGUNG -> maize;
PADI|GABAH|BERAS -> rice; TEH (whole word) -> tea; anything else -> other; empty -> missing.
comm_group: export_tree (palm_oil, rubber, cocoa, coffee, coconut) | other_priced (tobacco, sugar, maize, rice, tea) |
unpriced (other) | missing.
A unit with several member villages takes the commodity of its most populous member village (2005 population).
"""
import logging
import re
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
SRC = PROJECT_ROOT / "00. input" / "PODES" / "PODES 2005" / "podes05.dta"

RULES = [(r"SAWIT|\bTBS\b", "palm_oil"), (r"KARET", "rubber"), (r"KAKAO|COKLAT|COKELAT|CACAO|COCOA", "cocoa"),
         (r"KOPI", "coffee"), (r"KELAPA|KOPRA", "coconut"), (r"TEMBAKAU", "tobacco"), (r"TEBU|\bGULA\b", "sugar"),
         (r"JAGUNG", "maize"), (r"PADI|GABAH|BERAS", "rice"), (r"\bTEH\b", "tea")]
GROUP = {"palm_oil": "export_tree", "rubber": "export_tree", "cocoa": "export_tree", "coffee": "export_tree",
         "coconut": "export_tree", "tobacco": "other_priced", "sugar": "other_priced", "maize": "other_priced",
         "rice": "other_priced", "tea": "other_priced", "other": "unpriced"}


def mapc(s: str):
    s = str(s).strip().upper()
    if s in ("", "NAN"):
        return None
    for pat, c in RULES:
        if re.search(pat, s):
            return c
    return "other"


d = pd.read_stata(SRC, columns=["id", "r404", "r401a", "r401b"], convert_categoricals=False)
d["id"] = d["id"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
d = d.drop_duplicates("id")
d["comm05"] = d.r404.map(mapc)
d["pop"] = pd.to_numeric(d.r401a, errors="coerce").fillna(0) + pd.to_numeric(d.r401b, errors="coerce").fillna(0)
tm = d.assign(txt=d.r404.astype(str).str.strip().str.upper()).groupby(["txt", "comm05"], dropna=False).size()
tm = tm.rename("n").reset_index().sort_values("n", ascending=False)
tm.to_csv(CD / "commodity2005_text_map_a3.csv", index=False)
log.info(f"PODES 2005 villages {len(d):,}; mapped commodities: {d.comm05.value_counts(dropna=False).to_dict()}")

C = pd.read_csv(CD / "crosswalk_trace2005_a3.csv", dtype=str)
C = C[C.wave == "2005"].assign(id=lambda x: x.id_raw.str.zfill(10))
panel = set(pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
C = C[C.unit_id2005.isin(panel)]
m = C.merge(d[["id", "comm05", "pop"]], on="id", how="left")
assert m["pop"].notna().all(), "member village not found in podes05"
m = m.sort_values(["unit_id2005", "pop", "id"], ascending=[True, False, True])
top = m.groupby("unit_id2005").first()[["comm05"]]
top["n_member"] = m.groupby("unit_id2005").size()
same = m.merge(top[["comm05"]].rename(columns={"comm05": "c_top"}), left_on="unit_id2005", right_index=True)
top["share_member_same"] = (same.comm05.fillna("_") == same.c_top.fillna("_")).groupby(same.unit_id2005).mean()
top["comm_group"] = top.comm05.map(GROUP).fillna("missing")
top = top.reindex(sorted(panel)).rename_axis("id_parent_2005").reset_index()
assert len(top) == len(panel)
log.info(f"units {len(top):,}; by group: {top.comm_group.value_counts().to_dict()}")
log.info(f"units by commodity: {top.comm05.value_counts(dropna=False).to_dict()}")
log.info(f"multi-village units whose members disagree: {((top.n_member > 1) & (top.share_member_same < 1)).sum():,}")
op = CD / "commodity2005_unit_a3.csv"
top.to_csv(op, index=False)
log.info(f"saved {op}")
