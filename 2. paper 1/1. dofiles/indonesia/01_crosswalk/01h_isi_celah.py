# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01h_isi_celah.py, diubah: path saja (masukan hulu proyek 13, 14, a3 dibaca dari arsip, lihat konstanta ARS; cw_util dari salinan lokal)
"""
01h_isi_celah.py
----------------
Fills the gaps of the 01c village lineage units (2005-2024) with links on which the other village crosswalks of
the dissertation agree. Three kinds of gap, all on villages with PODES data, Nias excluded (no PODES 2005 file):

  P  a PODES 2005 village in no unit (its 2005 code is not on the BPS master-file lineage graph);
  N  a village of 2008-2024 in no unit;
  U  a unit with no PODES 2005 village with data (typically: the PODES 2005 record sits under another code).

Candidate sources (each maps a wave-code to its own lineage; a lineage's members in other waves are translated to
01c units or to P villages): P14 (panel_units), P14v2 (lineage_members_v1, geospatial genealogy), C13 (lineage of
13. gempa konflik), A3 (crosswalk_trace2005_a3), S1 (chain_crosswalk_to_2005), CAS (Cassidy 2025 chain reproduced
in 14. gempa konflik, 2005-2014). P items look down (later members -> 01c units); N and U items look up (PODES 2005
members with data -> their unit, or the P village).
A source votes only when it reaches exactly one target. A link is accepted when no two sources vote for different
targets and either at least STRONG_SOURCES sources vote for it, or at least MIN_SOURCES do and the names are close
(rapidfuzz ratio >= MIN_NAME on cw_util.norm_name; target names exclude the item's own nodes).
Rule set on 6 Nov 2026 from the content test below (first run, looser rule): single-source links scored as
plausible as random pairs (37% vs 29%, n = 54), as did 2-3-source links with name ratio < 60 (28%, n = 107);
>= 4 sources 62-64%, 2-3 sources with ratio >= 60 48-60%, against 46% for established BPS links whose code or name
changed 2005->2008. Both weak groups are therefore rejected.

Checks: (i) hold-out: the same rule applied to villages already in a unit with parent data (own unit hidden;
target names exclude the village itself) -> precision; (ii) content test 2005->2008 of the accepted P/U/N links that
pair a PODES 2005 village with a PODES 2008 village (coast, river, topography, distance to kecamatan and kabupaten
capital; Fellegi-Sunter weights as in 14. gempa konflik/quality_reports/qa/crosswalk_eval_gab_2026-11-05/
03_eval_rebuild_cassidy.py), compared with established 1:1 links and random same-kecamatan pairs.

Units are merged by union-find; two components that both hold a PODES 2005 village with data are merged only
through a P link (a 2005 village joining the unit of its successors: lumping, as in 01c). New unit id = smallest
original unit id with parent data in the component, else smallest original id, else "UX" + 2005 code.

Input:  4. cleandata/crosswalk_unit.parquet (01c); 2. paper 1/00. input/PODES/PODES 2005/podes05_gab.dta,
        PODES 2008/podes08.dta (content test only); other crosswalks listed above
Output: 3. temp/cw/crosswalk_unit_isi.parquet (crosswalk_unit columns + isi = sources of the fill, "" if none),
        3. temp/cw/unit_map_isi.parquet (old unit_id -> new unit_id), quality_reports/qa/01h_isi_celah_qa.md,
        2. log/01h_isi_celah.log
"""
import logging
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from rapidfuzz import fuzz

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
PP = PROJECT_ROOT.parent
ARS = Path("/Users/billytulungen/PhD Project/2. paper 1/00. input/hulu_crosswalk_beku")  # 8 Nov 2026: salinan beku (SHA-256 identik) masukan hulu proyek 13, 14, Cassidy, a3; dulu dibaca dari arsip Drive
P14 = ARS / "14. gempa konflik"
CD = PROJECT_ROOT / "4. cleandata"
TMP = PROJECT_ROOT / "3. temp" / "cw"
RAW = PP / "2. paper 1/00. input/PODES"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01h_isi_celah_qa.md"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "01h_isi_celah.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
sys.path.insert(0, str(PROJECT_ROOT / "1. dofiles/indonesia/01_crosswalk"))
from cw_util import norm_name  # noqa: E402

WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
NIAS = ("1201", "1214", "1224", "1225", "1278")
STRONG_SOURCES = 4
MIN_SOURCES = 2
MIN_NAME = 60
HOLDOUT_PER_WAVE = 2000
RNG = np.random.default_rng(20261106)

# ---------------- 01c units and data-bearing villages
cu = pd.read_parquet(CD / "crosswalk_unit.parquet")
keys = pd.read_parquet(CD / "podes_keys.parquet", columns=["wave", "code", "no_data"])
gab = set(pd.read_stata(RAW / "PODES 2005/podes05_gab.dta", columns=["id"], convert_categoricals=False).id)
DATA = {w: set(keys[(keys.wave == w) & (keys.no_data == 0)].code) for w in WAVES}
DATA[2005] &= gab
cu["has_data"] = [c in DATA[w] for w, c in zip(cu.wave, cu.code)]
cu["nn"] = cu.name.map(norm_name)
U = {w: cu[(cu.wave == w) & cu.unit_id.notna()].set_index("code").unit_id for w in WAVES}
NM = {w: cu[cu.wave == w].set_index("code").nn for w in WAVES}
PU = set(cu[(cu.wave == 2005) & cu.has_data & cu.unit_id.notna()].unit_id)
UM = defaultdict(list)
for w in WAVES:
    for c, u in U[w].items():
        UM[u].append((w, c))
log.info(f"01c rows {len(cu):,}; units {cu.unit_id.nunique():,}; with PODES 2005 data {len(PU):,}")


# ---------------- other crosswalks: wave -> Series(code -> lineage)
def ser(df: pd.DataFrame, key: str, unit: str) -> pd.Series:
    """first lineage per code."""
    return df.drop_duplicates(key).set_index(key)[unit].astype(str)


def code10(df: pd.DataFrame) -> pd.Series:
    """10-digit code from Cassidy's work-file id columns."""
    parts = [pd.to_numeric(df[c], errors="coerce").astype("Int64").astype(str).str.zfill(n)
             for c, n in (("prov_id", 2), ("region_id", 2), ("kec_id", 3), ("desa_id", 3))]
    o = parts[0] + parts[1] + parts[2] + parts[3]
    return o.where(~o.str.contains("<NA>"))


X = {}
pu_ = pd.read_parquet(P14 / "4. cleandata/03_crosswalk/panel_units.parquet", columns=["wave", "vid", "lineage_id"])
X["P14"] = {w: ser(pu_[pu_.wave == w], "vid", "lineage_id") for w in WAVES}
lm = pd.read_parquet(P14 / "4. cleandata/04_geospasial/lineage_members_v1.parquet",
                     columns=["wave", "vid", "lineage_id"])
X["P14v2"] = {w: ser(lm[lm.wave == w], "vid", "lineage_id") for w in WAVES}
li = pd.read_parquet(ARS / "13. gempa konflik/4. cleandata/lineage.parquet",
                     columns=["year", "baris_dta", "kode_desa_wave", "lineage_id"]).sort_values("baris_dta")
X["C13"] = {w: ser(li[li.year == w], "kode_desa_wave", "lineage_id") for w in WAVES}
tr = pd.read_csv(ARS / "2. paper 1/4. cleandata/crosswalk_trace2005_a3.csv", dtype=str).dropna(subset=["unit_id2005"])
X["A3"] = {w: ser(tr[tr.wave == str(w)], "id_raw", "unit_id2005") for w in WAVES}
ch = pd.read_csv(ARS / "2. paper 1/4. cleandata/chain_crosswalk_to_2005.csv", dtype=str).dropna(
    subset=["id_parent_2005"])
X["S1"] = {w: ser(ch[ch.year_podes == str(w)], "wave_id", "id_parent_2005") for w in WAVES}
WK = P14 / "3. temp/cassidy_repro/work/PODES"
cl = pd.read_stata(P14 / "3. temp/cassidy_repro/cassidy_links_ids.dta",
                   columns=[f"zz_rec_{w}" for w in (2005, 2008, 2011, 2014)], convert_categoricals=False)
crow = {}
for w in (2005, 2008, 2011, 2014):
    d = pd.read_stata(WK / f"PODES {w}/podes{w}_village.dta",
                      columns=["prov_id", "region_id", "kec_id", "desa_id", f"zz_rec_{w}"], convert_categoricals=False)
    rc = pd.Series(code10(d).values, index=d[f"zz_rec_{w}"].values).dropna()
    rc = rc[~rc.index.duplicated()]
    t = cl[[f"zz_rec_{w}"]].dropna().reset_index()
    t["code"] = t[f"zz_rec_{w}"].map(rc)
    crow[w] = t.dropna(subset=["code"])[["index", "code"]]
par = {}


def find(x):
    """union-find root."""
    par.setdefault(x, x)
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


for w in crow:
    for _, g in crow[w].groupby("code")["index"]:
        for r in g.iloc[1:]:
            a, b = find(g.iat[0]), find(r)
            if a != b:
                par[a] = b
X["CAS"] = {w: (pd.Series(crow[w]["index"].map(lambda i: "C" + str(find(i))).values, index=crow[w].code.values)
                .groupby(level=0).first() if w in crow else pd.Series(dtype=str)) for w in WAVES}
MEM = {}
for k, v in X.items():
    m = defaultdict(list)
    for w in WAVES:
        for c, l in v[w].items():
            m[l].append((w, c))
    MEM[k] = m
    log.info(f"source {k}: " + ", ".join(f"{w} {len(v[w]):,}" for w in WAVES))


def tgt05(c5: str) -> str:
    """target of a PODES 2005 data village: its unit, or the P item itself."""
    u = U[2005].get(c5)
    return u if u is not None else "P:" + c5


def src_targets(nodes, k: str, mode: str, hide=frozenset()) -> set:
    """targets reached from nodes through source k. up: PODES 2005 data members; down: later members' units."""
    out = set()
    for (w, c) in nodes:
        lin = X[k][w].get(c)
        if lin is None:
            continue
        for (w2, c2) in MEM[k][lin]:
            if (w2, c2) in hide or (w2, c2) == (w, c):
                continue
            if mode == "up" and w2 == 2005 and c2 in DATA[2005]:
                out.add(tgt05(c2))
            elif mode == "down" and w2 > 2005 and U[w2].get(c2) is not None:
                out.add(U[w2][c2])
    return out


def target_names(t: str, hide) -> list:
    """normalised names of a target (P village or unit members), without the item's own nodes."""
    if t.startswith("P:"):
        return [NM[2005].get(t[2:], "")]
    return [NM[w].get(c, "") for (w, c) in UM.get(t, []) if (w, c) not in hide]


def decide(nodes, mode: str, hide=frozenset()):
    """vote of the sources; returns target or None, number of votes, best name ratio, voting sources."""
    hide = frozenset(hide) | frozenset(nodes)
    votes = {}
    for k in X:
        s = src_targets(nodes, k, mode, hide)
        if len(s) == 1:
            votes[k] = next(iter(s))
    if not votes:
        return None, 0, 0.0, ""
    cnt = Counter(votes.values())
    if len(cnt) > 1:
        return None, max(cnt.values()), 0.0, "konflik"
    t, n = cnt.most_common(1)[0]
    own = [NM[w].get(c, "") for (w, c) in nodes]
    ns = max((fuzz.ratio(a, b) for a in own for b in target_names(t, hide) if a and b), default=0.0)
    return t, n, ns, "+".join(sorted(votes))


def accept(t, n, ns) -> bool:
    return t is not None and (n >= STRONG_SOURCES or (n >= MIN_SOURCES and ns >= MIN_NAME))


# ---------------- hold-out precision on villages already in a unit with parent data
H = []
for w in WAVES:
    linked = U[w][U[w].isin(PU)]
    if w == 2005:
        linked = linked[linked.index.isin(DATA[2005])]
    for c in RNG.choice(linked.index.values, size=HOLDOUT_PER_WAVE, replace=False):
        true = linked[c]
        # hide the village's own unit membership: its unit's other members stay (they are the evidence)
        t, n, ns, srcs = decide([(w, c)], "down" if w == 2005 else "up")
        H.append(dict(wave=w, code=c, true=true, t=t, n=n, ns=ns, acc=accept(t, n, ns)))
H = pd.DataFrame(H)
H["ok"] = H.t == H.true
ha = H[H.acc]
log.info(f"hold-out: {len(H):,} villages; accepted {len(ha):,} ({len(ha) / len(H):.4f}); precision "
         f"{ha.ok.mean():.4f}; by wave " + ", ".join(f"{w} {g.ok.mean():.4f}" for w, g in ha.groupby("wave")))
hl = ha[ha.ns < MIN_NAME]
log.info(f"hold-out accepted with name ratio < MIN_NAME: {len(hl):,}, precision {hl.ok.mean() if len(hl) else float('nan'):.4f}")

# ---------------- gap items
cud = cu[cu.has_data & ~cu.code.str[:4].isin(NIAS)]
items = []
for c in cud[(cud.wave == 2005) & cud.unit_id.isna()].code:
    items.append(("P:" + c, [(2005, c)], "down"))
for w, c in zip(*[cud[(cud.wave > 2005) & cud.unit_id.isna()][k] for k in ("wave", "code")]):
    items.append((f"N:{w}:{c}", [(w, c)], "up"))
for u in cud[cud.unit_id.notna() & ~cud.unit_id.isin(PU)].unit_id.unique():
    items.append(("U:" + u, UM[u], "up"))
G = []
for key, nodes, mode in items:
    t, n, ns, srcs = decide(nodes, mode)
    G.append(dict(key=key, kind=key[0], t=t, n=n, ns=ns, srcs=srcs, acc=accept(t, n, ns),
                  papua=nodes[0][1][:2] >= "91"))
G = pd.DataFrame(G)
log.info("gap items:\n" + G.groupby(["papua", "kind"]).agg(n=("key", "size"), voted=("t", lambda s: s.notna().sum()),
                                                          accepted=("acc", "sum")).to_string())
log.info(f"conflicting votes (not accepted): {(G.srcs == 'konflik').sum():,}")

# ---------------- union-find over units, P and N items
par = {}
hp = {}
for u in cu.unit_id.dropna().unique():
    find("U:" + u)
    hp["U:" + u] = u in PU
for key in G.key:
    find(key)
    hp.setdefault(key, key.startswith("P:"))
for kind in ("P", "U", "N"):
    for r in G[G.acc & (G.kind == kind)].itertuples():
        a = find(r.key)
        b = find(r.t if r.t.startswith("P:") else "U:" + r.t)
        if a == b:
            continue
        if hp[a] and hp[b] and kind != "P":
            continue
        par[a] = b
        hp[b] = hp[a] or hp[b]
comp = defaultdict(list)
for x in list(par):
    comp[find(x)].append(x)
newid = {}
for root, xs in comp.items():
    us = sorted(x[2:] for x in xs if x.startswith("U:"))
    usp = [u for u in us if u in PU]
    if usp:
        nid = usp[0]
    elif us:
        nid = us[0]
    else:
        ps = sorted(x[2:] for x in xs if x.startswith("P:"))
        nid = "UX" + (ps[0] if ps else min(xs).split(":")[-1])
    for x in xs:
        newid[x] = nid
umap = pd.DataFrame({"unit_id_01c": [x[2:] for x in newid if x.startswith("U:")]})
umap["unit_id"] = umap.unit_id_01c.map(lambda u: newid["U:" + u])
src_of = dict(zip(G[G.acc].key, G[G.acc].srcs))

# ---------------- write amended crosswalk_unit
out = cu.drop(columns=["has_data", "nn"]).copy()
out["isi"] = ""
m = out.unit_id.notna()
out.loc[m, "unit_id"] = out.loc[m, "unit_id"].map(lambda u: newid["U:" + u])
GK = set(G.key)
for i in np.flatnonzero(cu.unit_id.isna().values):
    w, c = cu.wave.iat[i], cu.code.iat[i]
    key = ("P:" + c) if w == 2005 else f"N:{w}:{c}"
    if key in GK:
        # an unaccepted P item stays its own unit (a 2005 village with data); an unaccepted N item stays unlinked
        if key in src_of or key.startswith("P:"):
            out.iat[i, out.columns.get_loc("unit_id")] = newid[key]
            out.iat[i, out.columns.get_loc("isi")] = src_of.get(key, "satuan_sendiri_2005")
merged_u = {r.key[2:]: r.srcs for r in G[G.acc & (G.kind == "U")].itertuples()}
mu = cu.unit_id.isin(set(merged_u))
out.loc[mu, "isi"] = "gabung:" + cu.loc[mu, "unit_id"].map(merged_u)
out.loc[out.isi == "satuan_sendiri_2005", "how"] = "isi_sendiri05"
out.loc[out.isi.str.len().gt(0) & (out.isi != "satuan_sendiri_2005") & cu.unit_id.isna(), "how"] = "isi"
assert not out.duplicated(["wave", "code"]).any()
out.to_parquet(TMP / "crosswalk_unit_isi.parquet", index=False)
umap.to_parquet(TMP / "unit_map_isi.parquet", index=False)
log.info(f"written {TMP / 'crosswalk_unit_isi.parquet'}: rows {len(out):,}; units {out.unit_id.nunique():,} "
         f"(01c {cu.unit_id.nunique():,}); units changed id {int((umap.unit_id != umap.unit_id_01c).sum()):,}")

# ---------------- coverage before / after
outd = out.assign(has_data=cu.has_data.values)
PU2 = set(outd[(outd.wave == 2005) & outd.has_data & outd.unit_id.notna()].unit_id)
cov = []
for w in WAVES:
    for lab, q0, pset in (("01c", cu, PU), ("isi", outd, PU2)):
        q = q0[(q0.wave == w) & q0.has_data]
        for grp, mm in (("semua", pd.Series(True, index=q.index)), ("tanpa Nias", ~q.code.str[:4].isin(NIAS)),
                        ("tanpa Nias & Papua", ~q.code.str[:4].isin(NIAS) & (q.code.str[:2] < "91"))):
            qq = q[mm]
            cov.append(dict(wave=w, versi=lab, kelompok=grp, n=len(qq), in_unit=qq.unit_id.notna().mean(),
                            parent05=qq.unit_id.isin(pset).mean()))
C = pd.DataFrame(cov)
log.info("\n" + C.pivot_table(index=["kelompok", "wave"], columns="versi", values="parent05").round(4).to_string())

# ---------------- content test 2005 -> 2008 of accepted links
def num(s):
    return pd.to_numeric(s, errors="coerce")


g5 = pd.read_stata(RAW / "PODES 2005/podes05_gab.dta", convert_categoricals=False,
                   columns=["id", "r304a", "r304b", "r506a", "r902ak21", "r902ak22", "r902bk21", "r902bk22"])
c5 = pd.DataFrame({"code": g5.id, "coast": num(g5.r304a), "river": num(g5.r506a), "topo": num(g5.r304b),
                   "dkec": num(g5.r902ak21) + num(g5.r902ak22).fillna(0) / 10,
                   "dkab": num(g5.r902bk21) + num(g5.r902bk22).fillna(0) / 10})
c5.loc[num(g5.r902ak21) >= 99, "dkec"] = np.nan
c5.loc[num(g5.r902bk21).isin([98, 99]), "dkab"] = np.nan
c5 = c5.drop_duplicates("code").set_index("code")
p8 = pd.read_stata(RAW / "PODES 2008/podes08.dta", convert_categoricals=False,
                   columns=["prop", "kab", "kec", "desa", "r304a", "r304c", "r506a", "r9021_2", "r9022_2"])
c8 = pd.DataFrame({"code": p8.prop + p8.kab + p8.kec + p8.desa, "coast": num(p8.r304a), "river": num(p8.r506a),
                   "topo": num(p8.r304c), "dkec": num(p8.r9021_2), "dkab": num(p8.r9022_2)}).drop_duplicates("code")
c8.loc[c8.dkec >= 999, "dkec"] = np.nan
c8.loc[c8.dkab >= 999, "dkab"] = np.nan
c8 = c8.set_index("code")
FIELDS = ["coast", "river", "topo", "dkec", "dkab"]


def agree(a, b) -> pd.DataFrame:
    """field-wise agreement of 2005 codes a with 2008 codes b."""
    A = c5.reindex(a).reset_index(drop=True)
    B = c8.reindex(b).reset_index(drop=True)
    o = pd.DataFrame(index=A.index)
    for f in ("coast", "river", "topo"):
        o[f] = np.where(A[f].isna() | B[f].isna(), np.nan, (A[f] == B[f]).astype(float))
    for f in ("dkec", "dkab"):
        x, y = np.log1p(A[f]), np.log1p(B[f])
        o[f] = np.where(x.isna() | y.isna(), np.nan, ((x - y).abs() <= np.log(1.5)).astype(float))
    return o


n05 = cu[(cu.wave == 2005) & cu.unit_id.notna()].unit_id.value_counts()
n08 = cu[(cu.wave == 2008) & cu.unit_id.notna()].unit_id.value_counts()
same = cu[(cu.wave == 2005) & cu.has_data & cu.code.isin(c8.index)].set_index("code")
same = same[same.unit_id.notna() & (same.unit_id == U[2008].reindex(same.index))]
same = same[same.unit_id.map(n05).eq(1) & same.unit_id.map(n08).eq(1)]
nm08 = NM[2008].reindex(same.index)
cal = same.index[(same.nn == nm08).values].values
mm = agree(cal, cal).mean()
kec8 = pd.Series(c8.index.str[:7], index=c8.index)
grp = kec8.groupby(kec8).groups
samp = RNG.choice(cal, size=min(20000, len(cal)), replace=False)


def other(c):
    g = grp.get(c[:7])
    if g is None or len(g) < 2:
        return None
    while True:
        x = g[RNG.integers(len(g))]
        if x != c:
            return x


oth = [other(c) for c in samp]
keep = np.array([o is not None for o in oth])
uu = agree(samp[keep], [o for o in oth if o is not None]).mean()
WA, WD = np.log2(mm / uu), np.log2((1 - mm) / (1 - uu))


def score(a, b):
    ag = agree(a, b)
    return (ag[FIELDS].mul(WA).where(ag == 1, 0) + ag[FIELDS].rsub(1).mul(WD).where(ag == 0, 0)).sum(axis=1).values


s_true = score(samp[keep], samp[keep])
s_rand = score(samp[keep], [o for o in oth if o is not None])
# accepted links pairing a 2005 data village with a 2008 village: best-scoring pair per item
pairs = []
for r in G[G.acc].itertuples():
    if r.kind == "P":
        v5 = [r.key[2:]]
        v8 = [c for (w, c) in UM.get(r.t, []) if w == 2008]
    else:
        nodes = [(2008, r.key.split(":")[2])] if (r.kind == "N" and r.key.startswith("N:2008")) else \
            ([x for x in UM.get(r.key[2:], []) if x[0] == 2008] if r.kind == "U" else [])
        v8 = [c for (_, c) in nodes]
        v5 = [r.t[2:]] if r.t.startswith("P:") else [c for (w, c) in UM.get(r.t, []) if w == 2005 and c in DATA[2005]]
    pr = [(a, b) for a in v5 for b in v8 if a in c5.index and b in c8.index]
    if pr:
        pairs.append((r.key, r.kind, pr))
best = []
for key, kind, pr in pairs:
    s = score([a for a, _ in pr], [b for _, b in pr])
    best.append(dict(key=key, kind=kind, s=np.nanmax(s), npair=len(pr)))
B = pd.DataFrame(best).merge(G[["key", "n", "ns"]], on="key")
# fairer benchmark: established BPS-lineage pairs in which the 2008 village has another code or name than its
# 2005 parent (splits, renumbering), one 2005 parent with data per unit; best pair per 2008 village
e5 = cu[(cu.wave == 2005) & cu.has_data & cu.unit_id.notna() & cu.code.isin(c5.index)]
e5 = e5[e5.unit_id.map(n05).eq(1)].set_index("unit_id")
e8 = cu[(cu.wave == 2008) & cu.unit_id.isin(set(e5.index)) & cu.code.isin(c8.index)]
e8 = e8.assign(p5=e8.unit_id.map(e5.code), n5=e8.unit_id.map(e5.nn))
e8 = e8[(e8.code != e8.p5) | (e8.nn != e8.n5)]
e8 = e8.sample(min(5000, len(e8)), random_state=1)
s_est = score(e8.p5.values, e8.code.values)
log.info(f"benchmark established changed pairs 2005->2008: n {len(e8):,}, score > 0 {np.mean(s_est > 0):.4f}")
for lab, q in (("n>=4", B[B.n >= 4]), ("n 2-3", B[B.n.between(2, 3)]), ("n 1", B[B.n == 1]),
               ("name>=85", B[B.ns >= 85]), ("name<60", B[B.ns < 60])):
    log.info(f"content of fills {lab}: n {len(q):,}, score > 0 {(q.s > 0).mean():.4f}")
qa_ct = (f"Uji isi 2005→2008: pasangan benar (sama kode, sama nama, 1:1) skor > 0: {np.mean(s_true > 0):.1%}; "
         f"pasangan acak sekecamatan: {np.mean(s_rand > 0):.1%}. Tautan isian yang memasangkan desa 2005 berdata "
         f"dengan desa 2008: {len(B):,}; skor terbaik > 0: {(B.s > 0).mean():.1%} "
         + "(" + ", ".join(f"{k} {(g.s > 0).mean():.1%}, n = {len(g):,}" for k, g in B.groupby('kind')) + "); "
         f"bila hanya satu pasangan: {(B[B.npair == 1].s > 0).mean():.1%} (n = {(B.npair == 1).sum():,}). Pembanding yang "
         f"lebih adil, tautan BPS mapan yang kode atau namanya berubah 2005→2008 (pecahan, penomoran ulang): "
         f"{np.mean(s_est > 0):.1%} (n = {len(e8):,}). Isian dengan ≥ 4 sumber: {(B[B.n >= 4].s > 0).mean():.1%} "
         f"(n = {(B.n >= 4).sum():,}); 2–3 sumber: {(B[B.n.between(2, 3)].s > 0).mean():.1%}; nama mirip ≥ 85: "
         f"{(B[B.ns >= 85].s > 0).mean():.1%}; nama < 60: {(B[B.ns < 60].s > 0).mean():.1%}.")
log.info(qa_ct)

# ---------------- QA
acc = G[G.acc]
L = [f"# QA 01h: isi celah crosswalk dengan crosswalk lain", "", f"Dibuat {date.today()}. Skrip "
     f"`1. code/01_crosswalk/01h_isi_celah.py`. Aturan terima: tidak ada sumber yang menunjuk sasaran lain, dan "
     f"≥ {STRONG_SOURCES} sumber setuju, atau ≥ {MIN_SOURCES} sumber dengan kemiripan nama ≥ {MIN_NAME}.", "",
     f"Uji tahan (hold-out) pada {len(H):,} desa yang sudah bersatuan: diterima {len(ha) / len(H):.1%}, ketepatan "
     f"{ha.ok.mean():.2%}.", "", qa_ct, "",
     "| Jenis celah | Papua | Jumlah | Ada suara | Diterima |", "|---|---|---|---|---|"]
for (pv, k), g in G.groupby(["papua", "kind"]):
    L.append(f"| {dict(P='desa 2005 tanpa satuan', N='desa 2008–2024 tanpa satuan', U='satuan tanpa induk 2005')[k]} "
             f"| {'ya' if pv else 'tidak'} | {len(g):,} | {g.t.notna().sum():,} | {g.acc.sum():,} |")
L += ["", "Sumber suara yang paling sering pada tautan diterima: "
      + "; ".join(f"{s} {n:,}" for s, n in acc.srcs.value_counts().head(8).items()) + ".", "",
      "| Kelompok | Gelombang | Desa berdata | Punya induk 2005, 01c | Punya induk 2005, sesudah isi |",
      "|---|---|---|---|---|"]
pv = C.pivot_table(index=["kelompok", "wave"], columns="versi", values="parent05")
nn_ = C[C.versi == "isi"].set_index(["kelompok", "wave"]).n
for (k, w), r in pv.iterrows():
    L.append(f"| {k} | {w} | {nn_[(k, w)]:,} | {r['01c']:.2%} | {r['isi']:.2%} |")
QA.write_text("\n".join(L) + "\n")
G.to_parquet(TMP / "isi_celah_items.parquet", index=False)
B.to_parquet(TMP / "isi_celah_uji_isi_0508.parquet", index=False)
log.info(f"QA: {QA}")
