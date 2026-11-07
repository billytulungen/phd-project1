# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01c_satuan_stabil.py, diubah: path saja (berkas pembanding lama OLD dibaca dari arsip a3, hanya untuk QA)
"""
01c_satuan_stabil.py
--------------------
Stage 1c: stable village units for 2005-2024 and the assignment of every PODES village (2005-2024) to a unit.

Graph: the BPS lineage graph of 01a restricted to vintages from 2005 on (pre-2005 renumbering chains are left out so
they cannot merge 2005 villages), extended to 2024 with
  (i)  BPS MFD snapshots 2022_1, 2023_1, 2024_1: same code in consecutive snapshots and similar name -> edge;
  (ii) BPS-Kemendagri code relations (periods 2019_1, 2020_1, 2023_1, 2024_1, 2025_1): BPS node <-> Kemendagri node,
       so a village renumbered by BPS but stable in Kemendagri stays linked.
Units = connected components of this graph. A PODES village is assigned by its code in the wave's vintage (01b),
falling back to the neighbouring vintages with the same code and a matching name.

Input:  3. temp/cw/nodes.parquet, edges.parquet (01a); 4. cleandata/podes_keys.parquet (01b);
        00. input/billy/Crosswalks/village_crosswalk_2020_2024/mfd_{2022,2023,2024}_*.csv;
        00. input/billy/Kode Relasi BPS Kemendagri/Kode Relasi Desa BPS Kemendagri 2019 - 2025.dta
Output: 4. cleandata/crosswalk_unit.parquet (wave, code, unit, how), 4. cleandata/units.parquet (unit, n05, members),
        3. temp/cw/node_unit.parquet (node, vintage, code, unit, unit_id; for 01g),
        quality_reports/qa/01c_satuan_qa.md
"""
import difflib
import glob
import logging
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
TMP = PROJECT_ROOT / "3. temp" / "cw"
CD = PROJECT_ROOT / "4. cleandata"
BIL = PROJECT_ROOT / "00. input"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01c_satuan_qa.md"
OLD = Path("/Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/2. paper 1/4. cleandata/crosswalk_trace2005_a3.csv")
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "01c_satuan_stabil.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
WAVE_VINTAGE = {2005: ["2005", "2006", "2006_2"], 2008: ["PODES2008", "2008_2", "2008_1"],
                2011: ["2011_1", "PODES2011", "2010_2", "2011_2"], 2014: ["PODES2014", "2014_1", "2014_2"],
                2018: ["2018_1", "2018_2", "2017_2"], 2021: ["2021_1", "2020_2"], 2024: ["2024_1", "2023_1"]}
NAME_MIN = 0.85


def norm(s: pd.Series) -> pd.Series:
    s = s.fillna("").astype(str).str.upper().str.replace(r"[^A-Z0-9 ]", " ", regex=True)
    return s.str.replace(r"\s+", " ", regex=True).str.strip()


PREFIX = r"^(NAGARI|DESA|KAMPUNG|KAMPONG|GAMPONG|KELURAHAN|PEKON|DUSUN|UPT|UPT [IVX]+|KALURAHAN|TIUH)\s+"


def core(x: str) -> str:
    """Village name without administrative prefixes and spaces."""
    import re
    return re.sub(PREFIX, "", x or "").replace(" ", "")


def similar(a: str, b: str) -> bool:
    """Same village name, allowing prefixes, spacing and small spelling differences."""
    if not a or not b:
        return False
    if a == b:
        return True
    ca, cb = core(a), core(b)
    return bool(ca and cb and (ca == cb or difflib.SequenceMatcher(None, ca, cb).ratio() >= NAME_MIN))


# ── restricted BPS graph ─────────────────────────────────────────────────────
N = pd.read_parquet(TMP / "nodes.parquet", columns=["node", "vintage", "code", "name"])
E = pd.read_parquet(TMP / "edges.parquet", columns=["a", "b"])
vin = list(dict.fromkeys(N.vintage))
# from 2005 on; adding 2004 merged 2004->2005 renumbering chains into coarser units (01d, 27 Oct) and is not
# needed once PODES 2005 codes from 2002/2003 are bridged forward (below)
keep_v = set(vin[vin.index("2005"):]) - {"2001_1", "2001_2"}
# census-specific numbering columns (SE2006, RD2010, SP2010, PPLS2011) are not consistent with the semester chains:
# in kecamatan 1604041 the SE2006 codes follow the PODES 2005 numbering while 2005/2006/PODES2008 follow another,
# so rows joined different lineages through them (01e, 27 Oct); they are left out of the graph
keep_v -= {"SE2006", "RD2010", "SP2010", "PPLS2011"}
N = N[N.vintage.isin(keep_v)].copy()
N["name"] = norm(N.name)
ok = set(N.node)
E = E[E.a.isin(ok) & E.b.isin(ok)]
# one-code province spikes: a row that steps into another province for one vintage and comes straight back
# (2010_2|9402220004 -> PODES2011|1102031002 -> 2011_1|9402220004 in bps_1998_2013 joined Tanah Merah, Papua, with
# Tanah Merah, Aceh; 03a QA, 27 Oct) carries a mistyped code, not a move. Both edges are dropped and the row's
# neighbours are joined directly
E = pd.read_parquet(TMP / "edges.parquet", columns=["a", "b", "source"]).merge(E[["a", "b"]].drop_duplicates())
pv = lambda s: s.str.split("|").str[1].str[:2]
E["pa"], E["pb"] = pv(E.a), pv(E.b)
xin = E[E.pa != E.pb][["b", "a", "pa", "source"]].rename(columns={"b": "x", "a": "nb", "pa": "p"})
xout = E[E.pa != E.pb][["a", "b", "pb", "source"]].rename(columns={"a": "x", "b": "nb", "pb": "p"})
spk = xin.merge(xout, on=["x", "p", "source"], suffixes=("_in", "_out"))
drop = set(zip(spk.nb_in, spk.x)) | set(zip(spk.x, spk.nb_out))
log.info(f"province spikes dropped: {len(spk):,} ({spk[['nb_in', 'x', 'nb_out']].values.tolist()})")
E = pd.concat([E[[(a, b) not in drop for a, b in zip(E.a, E.b)]][["a", "b"]],
               spk.rename(columns={"nb_in": "a", "nb_out": "b"})[["a", "b"]]], ignore_index=True).drop_duplicates()
log.info(f"restricted graph: vintages {len(keep_v)}, nodes {len(N):,}, edges {len(E):,}")

# ── (i) MFD snapshots 2022_1-2024_1 ──────────────────────────────────────────
snap = {}
for y in (2021, 2022, 2023, 2024):
    f = glob.glob(str(BIL / "Crosswalks" / "village_crosswalk_2020_2024" / f"mfd_{y}_*.csv"))[0]
    d = pd.read_csv(f, dtype=str)
    d.columns = [c.lower() for c in d.columns]
    d = d[d.iddesa.str.fullmatch(r"\d{10}") & (d.iddesa.str[-3:] != "000")]
    snap[f"{y}_1"] = pd.DataFrame({"code": d.iddesa, "name": norm(d.nmdesa),
                                   "trip": norm(d.nmkab) + "|" + norm(d.nmkec) + "|" + norm(d.nmdesa)}
                                  ).drop_duplicates("code")
new_nodes, new_edges = [], []
for pv, v in (("2021_1", "2022_1"), ("2022_1", "2023_1"), ("2023_1", "2024_1")):
    p_, s = snap[pv], snap[v]
    if v != "2021_1":
        new_nodes.append(s[["code", "name"]].assign(vintage=v, node=v + "|" + s.code))
    m = p_.merge(s, on="code", suffixes=("_p", "_n"))
    m = m[[similar(a, b) for a, b in zip(m.name_p, m.name_n)]]
    e = pd.DataFrame({"a": pv + "|" + m.code, "b": v + "|" + m.code})
    # codes that changed (e.g. the 2022 Papua province split): unique identical kabupaten|kecamatan|desa names
    lp, ln = p_[~p_.code.isin(m.code)], s[~s.code.isin(m.code)]
    lp, ln = lp[~lp.trip.duplicated(keep=False)], ln[~ln.trip.duplicated(keep=False)]
    t3 = lp.merge(ln, on="trip", suffixes=("_p", "_n"))
    e3 = pd.DataFrame({"a": pv + "|" + t3.code_p, "b": v + "|" + t3.code_n})
    new_edges += [e, e3]
    log.info(f"{pv} -> {v}: same code and similar name {len(m):,}; renumbered, identical names {len(t3):,}; "
             f"snapshot {len(s):,}")
# ── (ii) BPS-Kemendagri relations ────────────────────────────────────────────
K = pd.read_stata(BIL / "Kode Relasi BPS Kemendagri" / "Kode Relasi Desa BPS Kemendagri 2019 - 2025.dta",
                  columns=["kode_bps", "kode_dagri", "periode_merge", "level"])
K = K[(K.level == "desa") & K.kode_bps.str.fullmatch(r"\d{10}")].copy()
K["bps_v"] = K.periode_merge.str.split(".").str[0]
K["kd"] = K.kode_dagri.astype(str).str.replace(".", "", regex=False).str.strip()
K = K[K.kd.str.fullmatch(r"\d{10}")]                      # blank / "0" placeholders linked hundreds of villages
one = (K.groupby(["periode_merge", "kd"]).kode_bps.transform("nunique") == 1) & \
      (K.groupby(["periode_merge", "kode_bps"]).kd.transform("nunique") == 1)
log.info(f"Kemendagri relations dropped as not one-to-one within a period: {int((~one).sum()):,}")
K = K[one]
K["dagri"] = "DAGRI|" + K.kd
known = ok | set(pd.concat(new_nodes).node)
K["bnode"] = K.bps_v + "|" + K.kode_bps
K = K[K.bnode.isin(known) | K.bps_v.isin(["2025_1"])]
new_nodes.append(pd.DataFrame({"node": K.dagri.unique(), "vintage": "DAGRI", "code": "", "name": ""}))
new_nodes.append(K[K.bps_v == "2025_1"].drop_duplicates("bnode").rename(columns={"bnode": "node"})
                 .assign(vintage="2025_1", code=lambda x: x.kode_bps, name="")[["node", "vintage", "code", "name"]])
new_edges.append(K[["bnode", "dagri"]].rename(columns={"bnode": "a", "dagri": "b"}))
log.info(f"Kemendagri links: {len(K):,} (periods {sorted(K.bps_v.unique())})")

NN = pd.concat([N] + new_nodes, ignore_index=True).drop_duplicates("node")
EE = pd.concat([E] + new_edges, ignore_index=True).drop_duplicates()
idx = {n: i for i, n in enumerate(NN.node)}
par = np.arange(len(idx))


def find(x: int) -> int:
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


ea, eb = EE.a.map(idx), EE.b.map(idx)
bad = ea.isna() | eb.isna()
log.info(f"edges with an unknown node dropped: {int(bad.sum()):,}")
for a, b in zip(ea[~bad].astype(int), eb[~bad].astype(int)):
    ra, rb = find(a), find(b)
    if ra != rb:
        par[max(ra, rb)] = min(ra, rb)
NN["unit"] = [find(i) for i in range(len(NN))]
node_unit = dict(zip(NN.node, NN.unit))
node_name = dict(zip(NN.node, NN.name))
# Units are anchored on the BPS 2005/2006 village lineages, not on PODES 2005 records: podes05.dta lacks whole or
# partial kabupaten (Kalbar 6105-6108, Kalteng 6202-6203, Sultra 7408, Kalsel 6304; Nias was not enumerated), and
# anchoring on PODES 2005 dropped their descendants (86% of Papua Barat villages in 2018; 02b QA, 27 Oct). PODES
# 2005 is one outcome wave; a unit may have no 2005 record (has_podes05 = False).
BASE_V = ["2005", "2006", "2006_2"]
base_units = set(NN.loc[NN.vintage.isin(BASE_V), "unit"])
nbps05 = NN[NN.vintage == "2006"].groupby("unit").code.nunique()

# ── assign PODES villages ────────────────────────────────────────────────────
Kp = pd.read_parquet(CD / "podes_keys.parquet")
out = []
# PODES 2005 numbers villages differently from the BPS 2005/SE2006 columns in some kecamatan (manual check of 30
# crossing cases, 01e, 27 Oct): for 2005 the village is matched first by name inside its kecamatan (unique similar
# name among the SE2006/2005/2006 nodes of that kecamatan), the code only breaks ties or serves as fallback
V05 = NN[NN.vintage.isin(WAVE_VINTAGE[2005])][["vintage", "code", "name", "unit"]].copy()
V05 = V05[V05.code.str.len() == 10]
V05["kec"] = V05.code.str[:7]
k05 = {k: g for k, g in V05.groupby("kec")}
code_only = {}
for w, vs in WAVE_VINTAGE.items():
    s = Kp[Kp.wave == w]
    for r in s.itertuples():
        u, how, cand = None, "unmatched", None
        if w == 2005 and r.name:
            g = k05.get(r.code[:7])
            if g is not None:
                c = g[g.name.map(lambda x: similar(r.name, x))]
                if c.unit.nunique() > 1:          # several namesakes: prefer the one with the same code
                    c = c[c.code == r.code]
                if c.unit.nunique() == 1:
                    out.append((w, r.code, r.name, c.unit.iat[0], "name_kec05"))
                    continue
        for j, v in enumerate(vs):
            nd = f"{v}|{r.code}"
            if nd not in node_unit:
                continue
            if similar(r.name, node_name.get(nd, "")) or not node_name.get(nd, ""):
                u, how = node_unit[nd], ("main" if j == 0 else f"alt:{v}")
                break
            cand = cand or node_unit[nd]  # same code, different name: possibly a renumbered village
        if u is None and cand is not None:
            code_only[(w, r.code)] = cand
        out.append((w, r.code, r.name, u, how))
A = pd.DataFrame(out, columns=["wave", "code", "name", "unit", "how"])

# fallback for unmatched villages: renumbering inside the kecamatan (same kecamatan code, similar name) or a moved
# kecamatan (same kabupaten, identical name); accepted only when the candidate is unique
VN = NN[NN.vintage.isin(set(sum(WAVE_VINTAGE.values(), [])))][["vintage", "code", "name", "unit"]].copy()
VN = VN[VN.code.str.len() == 10]
VN["kec"], VN["kab"] = VN.code.str[:7], VN.code.str[:4]
byv = {v: g for v, g in VN.groupby("vintage")}
by_kec = {k: g for k, g in VN.groupby(["vintage", "kec"])}
by_kab_name = {k: g for k, g in VN.groupby(["vintage", "kab", "name"])}
fix = 0
for i in A.index[A.how == "unmatched"]:
    w, code, name = A.at[i, "wave"], A.at[i, "code"], A.at[i, "name"]
    if not name:
        continue
    for v in WAVE_VINTAGE[w]:
        g = by_kec.get((v, code[:7]))
        c = g[g.name.map(lambda x: similar(name, x))] if g is not None else VN.iloc[0:0]
        how = "name_kec"
        if c.unit.nunique() != 1:
            c = by_kab_name.get((v, code[:4], name), VN.iloc[0:0])
            how = "name_kab"
        if c.unit.nunique() == 1:
            A.at[i, "unit"], A.at[i, "how"] = c.unit.iat[0], f"{how}:{v}"
            fix += 1
            break
# PODES 2005 still uses 2002/2003 codes for the provinces split in 2003-2004 (West Papua 94 -> 91, West Sulawesi
# 73 -> 76): look the code up in vintage 2003 or 2002 (same name required) and follow the BPS rows forward, one
# step at a time, until a node of the restricted graph is reached; accepted only if a single unit is reached
Nall = pd.read_parquet(TMP / "nodes.parquet", columns=["node", "vintage", "code", "name"])
Nall = Nall[Nall.vintage.isin(["2002", "2003"])]
Nall["name"] = norm(Nall.name)
Eall = pd.read_parquet(TMP / "edges.parquet", columns=["a", "b"])
fwd = Eall[Eall.a.str[:4].isin(["2002", "2003", "2004"])].groupby("a").b.apply(list).to_dict()
ckey = {(v, c): (n, nm) for n, v, c, nm in zip(Nall.node, Nall.vintage, Nall.code, Nall.name)}
via = 0
for i in A.index[(A.how == "unmatched") & (A.wave == 2005)]:
    code, name = A.at[i, "code"], A.at[i, "name"]
    for v in ("2003", "2002"):
        hit = ckey.get((v, code))
        if hit is None or not similar(name, hit[1]):
            continue
        frontier, units, steps = [hit[0]], set(), 0
        while frontier and not units and steps < 4:
            nxt = []
            for nd in frontier:
                for b in fwd.get(nd, []):
                    if b in node_unit:
                        units.add(node_unit[b])
                    else:
                        nxt.append(b)
            frontier, steps = nxt, steps + 1
        if len(units) == 1:
            A.at[i, "unit"], A.at[i, "how"] = units.pop(), f"via:{v}"
            via += 1
            break
log.info(f"2005 villages assigned through 2002/2003 codes: {via:,}")
# PODES 2005 kabupaten codes that BPS had already renumbered (Papua 94xx -> Papua Barat 91xx, Sulsel 73xx -> Sulbar
# 76xx, kabupaten splits): map each PODES 2005 kabupaten to the BPS 2006 kabupaten holding most of its exact village
# names (at least 10 names and 3 times the runner-up), then match the unmatched villages by similar name inside
# the mapped kabupaten; accepted only when the candidate unit is unique
V6 = NN[(NN.vintage == "2006") & (NN.code.str.len() == 10)][["code", "name", "unit"]].copy()
V6["kab"] = V6.code.str[:4]
k5 = A[A.wave == 2005].assign(kab=lambda d: d.code.str[:4])
hits = k5.merge(V6[["name", "kab"]].drop_duplicates(), on="name", suffixes=("", "_6"))
cnt = hits.groupby(["kab", "kab_6"]).size().rename("n").reset_index().sort_values(["kab", "n"], ascending=[True, False])
kabmap = {}
for k, g in cnt.groupby("kab"):
    n1, n2 = g.n.iat[0], (g.n.iat[1] if len(g) > 1 else 0)
    if n1 >= 10 and n1 >= 3 * n2:            # common names spread across Indonesia, so a dominance rule, not a share
        kabmap[k] = g.kab_6.iat[0]
by6 = {k: g for k, g in V6.groupby("kab")}
kmfix = 0
for i in A.index[(A.how == "unmatched") & (A.wave == 2005)]:
    code, name = A.at[i, "code"], A.at[i, "name"]
    k6 = kabmap.get(code[:4])
    if not name or k6 is None or k6 == code[:4]:
        continue
    g = by6[k6]
    c = g[g.name.map(lambda x: similar(name, x))]
    if c.unit.nunique() == 1:
        A.at[i, "unit"], A.at[i, "how"] = c.unit.iat[0], f"kabmap:{k6}"
        kmfix += 1
log.info(f"2005 villages assigned through the PODES 2005 -> BPS 2006 kabupaten map: {kmfix:,} "
         f"(renumbered kabupaten mapped: {sum(1 for k, v in kabmap.items() if k != v)})")
left = 0
for i in A.index[A.how == "unmatched"]:
    c = code_only.get((A.at[i, "wave"], A.at[i, "code"]))
    if c is not None:
        A.at[i, "unit"], A.at[i, "how"] = c, "code_only"
        left += 1
log.info(f"same code but different name, no better candidate, kept as code_only: {left:,}")
log.info(f"name fallback assigned {fix:,} of {int((A.how == 'unmatched').sum()) + fix:,} unmatched villages")
log.info("assignment after fallback:\n" + A.assign(h=A.how.str.split(":").str[0]).groupby("wave").h
         .value_counts(normalize=True).round(4).unstack(fill_value=0).to_string())

# Kemendagri parent notes (Kepmendagri 050-145/2022, parsed in 01f): a village split off after 2005 whose unit has
# no 2005 member joins the unit of its named parent; villages already in another 2005 unit are left and counted
IND = PROJECT_ROOT / "3. temp" / "wref" / "induk_kemendagri_2022.parquet"
if IND.exists():
    P_ = pd.read_parquet(IND)
    yr = P_.note.str.extract(r"(?:/|[Tt]ahun\s+|[Tt]h\.?\s*)((?:19|20)\d{2})")[0].astype(float)
    P_ = P_[(yr >= 2006) | yr.isna()].dropna(subset=["child_bps", "parent_bps"])
    has05 = set(A[A.wave == 2005].unit.dropna()) | base_units
    relabel, conflict = {}, 0
    for c, pa in zip(P_.child_bps, P_.parent_bps):
        uc, up = node_unit.get(f"2024_1|{c}"), node_unit.get(f"2024_1|{pa}")
        if uc is None or up is None or uc == up:
            continue
        if uc not in has05 and up in has05:
            relabel[uc] = up
        elif uc in has05:
            conflict += 1
    A["unit"] = A.unit.map(lambda u: relabel.get(u, u))
    log.info(f"Kemendagri parent notes: orphan units joined to their parent's unit {len(relabel):,}; "
             f"child already in another 2005 unit (left) {conflict:,}")

# units: BPS 2005/2006 lineages (plus any unit holding a PODES 2005 village); n05 = PODES 2005 villages (may be 0),
# nbps05 = distinct BPS 2006-vintage codes in the unit
u05 = A[A.wave == 2005].dropna(subset=["unit"]).groupby("unit").size().rename("n05")
U = pd.DataFrame(index=pd.Index(sorted(base_units | set(u05.index)), name="unit"))
U["n05"] = u05.reindex(U.index).fillna(0).astype(int)
U["nbps05"] = nbps05.reindex(U.index).fillna(0).astype(int)
U = U.reset_index()
U["unit_id"] = U.unit.map(lambda x: f"U{int(x):07d}")
U["has_podes05"] = U.n05 > 0
log.info(f"units: {len(U):,} (with a PODES 2005 village {int(U.has_podes05.sum()):,})")
A["unit_id"] = A.unit.map(dict(zip(U.unit, U.unit_id)))
A["in_2005_unit"] = A.unit_id.notna()          # in a 2005-lineage unit
A["has_podes05"] = A.unit.map(dict(zip(U.unit, U.has_podes05))).fillna(False).astype(bool)
A.to_parquet(CD / "crosswalk_unit.parquet", index=False)
# node -> unit of the restricted graph (before the Kemendagri relabel of orphan units, which never touches units
# holding a 2005/2006 node); used by 01g to carry PODES 2000/2003 villages forward to their units
NN[["node", "vintage", "code", "unit"]].assign(unit_id=lambda d: d.unit.map(dict(zip(U.unit, U.unit_id)))) \
    .to_parquet(TMP / "node_unit.parquet", index=False)
U.to_parquet(CD / "units.parquet", index=False)

# ── QA and comparison with the old crosswalk ─────────────────────────────────
cov = A.groupby("wave").agg(n=("code", "size"), matched=("unit", lambda x: x.notna().mean()),
                            in05=("in_2005_unit", "mean"))
size = U.nbps05.value_counts().sort_index()
lines = ["# QA Tahap 1c: satuan stabil 2005–2024", "", f"Dibuat {date.today()}.", "",
         f"Satuan = garis keturunan desa BPS 2005/2006: {len(U):,}; yang punya desa PODES 2005: "
         f"{int(U.has_podes05.sum()):,}. Kode BPS 2006 per satuan: 0 = {int(size.get(0, 0)):,}; 1 = "
         f"{int(size.get(1, 0)):,}; 2–5 = {int(size[(size.index >= 2) & (size.index <= 5)].sum()):,}; >5 = "
         f"{int(size[size.index > 5].sum()):,} (maks {int(U.nbps05.max())}).", "",
         "| Gelombang | Desa | Tertaut ke graf | Masuk satuan 2005 |", "|---|---|---|---|"]
lines += [f"| {w} | {int(r.n):,} | {r.matched:.2%} | {r.in05:.2%} |" for w, r in cov.iterrows()]
if OLD.exists():
    O = pd.read_csv(OLD, dtype=str)
    O["wave"] = O.wave.astype(int)
    m = A.merge(O[["wave", "id_raw", "unit_id2005"]], left_on=["wave", "code"], right_on=["wave", "id_raw"])
    m = m.dropna(subset=["unit_id", "unit_id2005"])
    maj = m.groupby("unit_id2005").unit_id.agg(lambda x: x.mode().iat[0])
    m["agree"] = m.unit_id == m.unit_id2005.map(maj)
    inv = m.groupby("unit_id").unit_id2005.nunique()
    lines += ["", "## Pembanding crosswalk lama (crosswalk_trace2005_a3)", "",
              f"Baris yang ada di keduanya: {len(m):,}. Desa yang masuk satuan baru yang sama dengan mayoritas "
              f"satuan lamanya: {m.agree.mean():.2%}.",
              f"Satuan baru yang menggabungkan lebih dari satu satuan lama: {int((inv > 1).sum()):,} dari "
              f"{len(inv):,}.", "", "| Gelombang | Setuju |", "|---|---|"]
    lines += [f"| {w} | {g.agree.mean():.2%} |" for w, g in m.groupby("wave")]
QA.write_text("\n".join(lines))
log.info(f"QA: {QA}")
