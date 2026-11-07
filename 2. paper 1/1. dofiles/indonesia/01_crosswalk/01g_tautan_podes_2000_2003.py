# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01g_tautan_podes_2000_2003.py, diubah: path saja
"""
01g_tautan_podes_2000_2003.py
-----------------------------
Stage 1 extension: link PODES 2000 (enumerated 1999) and PODES 2003 (enumerated August 2002) villages to the stable
units of 01c by following the BPS lineage rows forward from the village's pre-2005 node to the first nodes that
belong to a unit.

Start node of a PODES village, in order:
  1. the same code with a similar name (01c rule) in the vintages of VINT[wave], first hit wins (PODES 2003 codes
     match vintage 2002 for 91.6% of villages with the same name; PODES 2000 codes reach at most 60.8% in any
     vintage, 28 Oct check);
  1b. PODES 2000 only: kabupaten code mapped to the BPS kabupaten (dominance of shared last-six-digit codes with
     similar names, per vintage), then the mapped code with a similar name;
  1c. PODES 2000 only: kecamatan renumbered inside the kabupaten, mapped the same way on the last three digits;
  2. a unique similar name among the VINT[wave] nodes of the same kecamatan code;
  3. PODES 2000 only: code_prev with a similar name in VINT[2000].
From the start node the BPS rows are followed forward (edges of 01a, pre-2005 vintages included) until nodes with a
unit are reached; all units reached are recorded. A pre-2005 village whose territory later split across several
units links to all of them (n_units > 1, flagged); a unit fed by several pre-2005 villages gets them all.

No outcome is linked to exposure here; the unit-level table of the 2000/2003 items is data construction only.

Input:  4. cleandata/podes_keys.parquet (01b), podes_desa_gelombang.parquet (02a), units.parquet (01c);
        3. temp/cw/nodes.parquet, edges.parquet (01a), node_unit.parquet (01c)
Output: 4. cleandata/crosswalk_unit_2000_2003.parquet (wave, code, name, start, how, unit_id, n_units),
        4. cleandata/podes_satuan_2000_2003.parquet (unit_id, wave, items; max over linked villages for binary items,
        missing if any linked village is missing), quality_reports/qa/01g_tautan_2000_2003_qa.md
"""
import ast
import difflib
import logging
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
TMP = PROJECT_ROOT / "3. temp" / "cw"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01g_tautan_2000_2003_qa.md"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "01g_tautan_2000_2003.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
VINT = {2003: ["2002", "2003", "2001", "2004"], 2000: ["2000", "1999", "2001", "2002"]}
MAX_STEPS = 12
ITEMS = ["conf_any", "conf_death_any", "conf_injury_any", "eq_rep_any", "crime_theft", "crime_robbery",
         "crime_assault", "crime_murder", "crime_arson"]


def load_01c_helpers() -> dict:
    """norm, core, similar from 01c (same rule as the crosswalk), without running 01c."""
    src = PROJECT_ROOT / "1. dofiles" / "indonesia" / "01_crosswalk" / "01c_satuan_stabil.py"
    tree = ast.parse(src.read_text())
    keep = [n for n in tree.body
            if (isinstance(n, ast.FunctionDef) and n.name in {"norm", "core", "similar"})
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in {"PREFIX", "NAME_MIN"} for t in n.targets))]
    ns = {"difflib": difflib, "re": re, "pd": pd, "np": np}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(src), "exec"), ns)
    return ns


H = load_01c_helpers()
norm, similar = H["norm"], H["similar"]


def main() -> None:
    N = pd.read_parquet(TMP / "nodes.parquet", columns=["node", "vintage", "code", "name"])
    pre = sorted({v for vs in VINT.values() for v in vs})
    Np = N[N.vintage.isin(pre) & N.code.str.len().eq(10)].copy()
    Np["nm"] = norm(Np.name)
    name_of = dict(zip(Np.node, Np.nm))
    by_kec = {k: g for k, g in Np.assign(kec=Np.code.str[:7]).groupby(["vintage", "kec"])}
    E = pd.read_parquet(TMP / "edges.parquet", columns=["a", "b"])
    fwd = defaultdict(list)
    for a, b in zip(E.a, E.b):
        fwd[a].append(b)
    NU = pd.read_parquet(TMP / "node_unit.parquet", columns=["node", "unit_id"]).dropna()
    U = set(pd.read_parquet(CD / "units.parquet").unit_id)
    unit_of = dict(zip(NU.node, NU.unit_id))
    log.info(f"pre-2005 nodes {len(Np):,}; edges {len(E):,}; nodes with a unit {len(unit_of):,}")

    def forward(start: str) -> set:
        """Units reached first along the BPS rows from a start node."""
        if start in unit_of:
            return {unit_of[start]}
        seen, frontier, units = {start}, [start], set()
        for _ in range(MAX_STEPS):
            nxt = []
            for nd in frontier:
                for b in fwd.get(nd, []):
                    if b in seen:
                        continue
                    seen.add(b)
                    if b in unit_of:
                        units.add(unit_of[b])
                    else:
                        nxt.append(b)
            if not nxt:
                break
            frontier = nxt
        return units & U

    K = pd.read_parquet(CD / "podes_keys.parquet")
    # PODES 2000 renumbered kabupaten while keeping the kecamatan+village digits (West Java after the 2000 Banten
    # split: 3207xxxxxx in PODES is 3205xxxxxx in the BPS rows; 28 Oct check). Map each PODES 2000 kabupaten to the
    # BPS kabupaten with most villages sharing the last six digits and a similar name (>= 10 and >= 3x the
    # runner-up, the dominance rule of 01c)
    k0 = K[K.wave == 2000].assign(nm=lambda d: norm(d.name), suf=lambda d: d.code.str[4:], kab=lambda d: d.code.str[:4])

    def dominant(cnt: pd.DataFrame, key: str, tgt: str) -> dict:
        """key -> tgt where the top target has >= 10 pairs and >= 3x the runner-up (01c dominance rule)."""
        out = {}
        for kb, g in cnt.sort_values([key, "n"], ascending=[True, False]).groupby(key):
            n1, n2 = g.n.iat[0], (g.n.iat[1] if len(g) > 1 else 0)
            if n1 >= 10 and n1 >= 3 * n2 and g[tgt].iat[0] != kb:
                out[kb] = g[tgt].iat[0]
        return out

    # counted per vintage (28 Oct, second pass): pooled over vintages, a kabupaten renumbered twice (Irian Jaya
    # 82xx -> 93xx in 1999-2001 -> 94xx in 2002) tied between its targets and failed the dominance rule
    kabmap = {}                       # PODES 2000 kab -> (BPS kab, vintage)
    for v in VINT[2000]:
        nv = Np[Np.vintage == v].assign(suf=lambda d: d.code.str[4:], kab_n=lambda d: d.code.str[:4])
        pr = k0.merge(nv[["suf", "kab_n", "nm"]].drop_duplicates(), on="suf", suffixes=("", "_n"))
        pr = pr[[similar(x, y) for x, y in zip(pr.nm, pr.nm_n)]]
        cnt = pr.groupby(["kab", "kab_n"]).size().rename("n").reset_index()
        for kb, kn in dominant(cnt, "kab", "kab_n").items():
            kabmap.setdefault(kb, (kn, v))
    log.info(f"PODES 2000 kabupaten renumbered to BPS codes: {len(kabmap)} "
             f"{ {k: v[0] for k, v in list(kabmap.items())[:14]} }")
    # kecamatan renumbered inside a kabupaten (North Sumatra 1203: 1203120022 in PODES is 1203090022 in the BPS rows):
    # PODES kecamatan (after the kabupaten map) -> BPS kecamatan of the same kabupaten with most villages sharing the
    # last three digits and a similar name, same dominance rule, per vintage
    k0["kec_m"] = [kabmap[c[:4]][0] + c[4:7] if c[:4] in kabmap else c[:7] for c in k0.code]
    k0["d3"] = k0.code.str[7:]
    kecmap = {}
    for v in VINT[2000]:
        nv = Np[Np.vintage == v].assign(d3=lambda d: d.code.str[7:], kec_n=lambda d: d.code.str[:7])
        pr = k0.merge(nv[["d3", "kec_n", "nm"]].drop_duplicates(), on="d3", suffixes=("", "_n"))
        pr = pr[(pr.kec_m.str[:4] == pr.kec_n.str[:4])]
        pr = pr[[similar(x, y) for x, y in zip(pr.nm, pr.nm_n)]]
        cnt = pr.groupby(["kec_m", "kec_n"]).size().rename("n").reset_index()
        for kc, kn in dominant(cnt, "kec_m", "kec_n").items():
            kecmap.setdefault(kc, (kn, v))
    log.info(f"PODES 2000 kecamatan renumbered inside the kabupaten: {len(kecmap)}")
    rows = []
    for w in (2003, 2000):
        k = K[K.wave == w]
        for r in k.itertuples(index=False):
            nm = norm(pd.Series([r.name])).iat[0]
            start, how = None, "unmatched"
            for v in VINT[w]:
                nd = f"{v}|{r.code}"
                if nd in name_of and similar(nm, name_of[nd]):
                    start, how = nd, f"code:{v}"
                    break
            if start is None and w == 2000 and r.code[:4] in kabmap:
                kn, v0 = kabmap[r.code[:4]]
                c2 = kn + r.code[4:]
                for v in [v0] + [x for x in VINT[w] if x != v0]:
                    nd = f"{v}|{c2}"
                    if nd in name_of and similar(nm, name_of[nd]):
                        start, how = nd, f"kabmap:{v}"
                        break
            if start is None and w == 2000:
                km = kabmap[r.code[:4]][0] + r.code[4:7] if r.code[:4] in kabmap else r.code[:7]
                if km in kecmap:
                    kn, v0 = kecmap[km]
                    c3 = kn + r.code[7:]
                    for v in [v0] + [x for x in VINT[w] if x != v0]:
                        nd = f"{v}|{c3}"
                        if nd in name_of and similar(nm, name_of[nd]):
                            start, how = nd, f"kecmap:{v}"
                            break
            if start is None:
                for v in VINT[w]:
                    g = by_kec.get((v, r.code[:7]))
                    if g is None:
                        continue
                    c = g[g.nm.map(lambda x: similar(nm, x))]
                    if c.node.nunique() == 1:
                        start, how = c.node.iat[0], f"name_kec:{v}"
                        break
            if start is None and w == 2000 and isinstance(r.code_prev, str):
                for v in VINT[w]:
                    nd = f"{v}|{r.code_prev}"
                    if nd in name_of and similar(nm, name_of[nd]):
                        start, how = nd, f"code_prev:{v}"
                        break
            us = forward(start) if start else set()
            if start and not us:
                how += "|no_unit"
            for u in (us or {None}):
                rows.append((w, r.code, r.name, start, how, u, len(us)))
    X = pd.DataFrame(rows, columns=["wave", "code", "name", "start", "how", "unit_id", "n_units"])
    X.to_parquet(CD / "crosswalk_unit_2000_2003.parquet", index=False)
    v = X.drop_duplicates(["wave", "code"])
    summ = v.assign(h=v.how.str.split(":").str[0], linked=v.n_units > 0).groupby("wave").agg(
        villages=("code", "size"), linked=("linked", "mean"), multi_unit=("n_units", lambda s: (s > 1).mean()),
        code=("h", lambda s: (s == "code").mean()), name_kec=("h", lambda s: (s == "name_kec").mean()),
        code_prev=("h", lambda s: (s == "code_prev").mean()), kabmap=("h", lambda s: (s == "kabmap").mean()), kecmap=("h", lambda s: (s == "kecmap").mean())).round(4)
    cov = X.dropna(subset=["unit_id"]).groupby("wave").unit_id.nunique()
    log.info("linkage:\n" + summ.to_string() + f"\nunits reached: {cov.to_dict()} of {len(U):,}")

    # unit-level items: max over the linked villages, missing if any linked village is missing
    P = pd.read_parquet(CD / "podes_desa_gelombang.parquet").reset_index()
    P = P[P.wave.isin([2000, 2003])][["wave", "code"] + [c for c in ITEMS if c in P.columns]]
    M = X.dropna(subset=["unit_id"]).merge(P, on=["wave", "code"], how="left")
    items = [c for c in ITEMS if c in P.columns]
    agg = M.groupby(["unit_id", "wave"])[items].agg(lambda s: s.max() if s.notna().all() else np.nan)
    agg["n_vil"] = M.groupby(["unit_id", "wave"]).size()
    agg["shared"] = M.groupby(["unit_id", "wave"]).n_units.max().gt(1).astype(int)
    agg = agg.reset_index()
    agg.to_parquet(CD / "podes_satuan_2000_2003.parquet", index=False)
    log.info(f"Output: podes_satuan_2000_2003.parquet {len(agg):,} unit-waves")
    md = lambda d: "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]] +
                             ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])
    un = v[v.n_units == 0]
    q = [f"# QA 01g: tautan PODES 2000 dan 2003 ke satuan ({date.today()})", "",
         "Tidak ada luaran yang dikaitkan dengan paparan di sini.", "", md(summ.reset_index()), "",
         f"- Satuan yang tercapai: {cov.to_dict()} dari {len(U):,}.",
         f"- Desa tak tertaut menurut provinsi (10 teratas): "
         f"{ {w: un[un.wave == w].code.str[:2].value_counts().head(10).to_dict() for w in (2000, 2003)} }.",
         f"- Gate konflik per satuan×gelombang terisi: "
         f"{agg.groupby('wave').conf_any.apply(lambda s: round(s.notna().mean(), 4)).to_dict()}.", ""]
    QA.write_text("\n".join(q))
    log.info(f"QA: {QA}")


if __name__ == "__main__":
    main()
