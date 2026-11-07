# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01e_sampel_bersilang.py, diubah: path saja (berkas pembanding lama OLD dibaca dari arsip a3, hanya untuk QA)
"""
01e_sampel_bersilang.py
-----------------------
Stage 1e: evidence sheet for a random sample of 30 "crossing" cases between the new crosswalk (01c) and the old one
(crosswalk_trace2005_a3), for manual review. A case = one later-wave village whose new unit and old unit cross.

Evidence per case:
  - focal village: wave, code, name, kecamatan code;
  - OLD assignment: the 2005 parent village (code, 2005 name, same kecamatan code?, name similarity, old evidence
    level `tingkat`, `jenis`);
  - NEW assignment: the 2005 members of the new unit (codes, names, name similarity, how the focal village was
    linked) and the shortest BPS lineage path from the focal node to a 2005 member (vintages along the path);
  - whether the old parent's 2005 code appears anywhere in the BPS lineage rows of the focal code (any vintage, incl.
    pre-2005 tables), i.e. official support for the old link that the restricted graph left out.
Decision rule (fixed before reading the cases): a link is supported if an official BPS/Kemendagri lineage connects
the two villages, or the names agree inside the same kecamatan; contradicted if neither holds.

Input:  4. cleandata/crosswalk_unit.parquet, podes_keys.parquet, 3. temp/cw/nodes.parquet, edges.parquet,
        old crosswalk_trace2005_a3.csv
Output: quality_reports/qa/01e_sampel_bersilang.md (evidence sheet), 3. temp/cw/01e_sampel.csv
"""
import difflib
import random
from collections import deque
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
TMP = PROJECT_ROOT / "3. temp" / "cw"
OLD = Path("/Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/2. paper 1/4. cleandata/crosswalk_trace2005_a3.csv")
OUT = PROJECT_ROOT / "quality_reports" / "qa" / "01e_sampel_bersilang.md"
VMAP = {2008: "PODES2008", 2011: "2011_1", 2014: "PODES2014", 2018: "2018_1", 2021: "2021_1", 2024: "2024_1"}
random.seed(20261027)


def sim(a, b):
    return round(difflib.SequenceMatcher(None, str(a), str(b)).ratio(), 2)


A = pd.read_parquet(CD / "crosswalk_unit.parquet")
A = A[A.in_2005_unit]
K05 = pd.read_parquet(CD / "podes_keys.parquet")
K05 = K05[K05.wave == 2005].set_index("code").name.to_dict()
O = pd.read_csv(OLD, dtype=str)
O["wave"] = O.wave.astype(int)
M = A.merge(O.rename(columns={"id_raw": "code", "unit_id2005": "old_unit"}), on=["wave", "code"])
n_new = M.groupby("old_unit").unit_id.nunique()
n_old = M.groupby("unit_id").old_unit.nunique()
M["cross"] = (M.old_unit.map(n_new) > 1) & (M.unit_id.map(n_old) > 1)
C = M[M.cross & (M.wave > 2005)]
# one case per crossing new unit, so the sample is not dominated by a few large units
pick = C.groupby("unit_id").sample(1, random_state=1).sample(30, random_state=20261027)

new05 = {u: list(zip(g["code"], g["name"])) for u, g in A[A.wave == 2005].groupby("unit_id")}
N = pd.read_parquet(TMP / "nodes.parquet", columns=["node", "vintage", "code"])
E = pd.read_parquet(TMP / "edges.parquet", columns=["a", "b"])
adj = {}
for a, b in zip(E.a, E.b):
    adj.setdefault(a, []).append(b)
    adj.setdefault(b, []).append(a)


def path_to(start: str, targets: set, max_steps: int = 60):
    """Shortest path (list of vintages) from start to any target node in the full BPS graph (all vintages)."""
    if start not in adj:
        return None
    seen, q = {start: None}, deque([start])
    while q:
        x = q.popleft()
        if x in targets:
            out = []
            while x is not None:
                out.append(x.split("|")[0])
                x = seen[x]
            return out[::-1]
        if len(seen) > 200000:
            return None
        for y in adj.get(x, []):
            if y not in seen:
                seen[y] = x
                q.append(y)
    return None


rows = []
for r in pick.itertuples():
    focal = f"{VMAP[r.wave]}|{r.code}"
    old05 = r.old_unit
    old_targets = {f"SE2006|{old05}", f"2005|{old05}", f"2006|{old05}"}
    old_path = path_to(focal, old_targets)
    mem = new05.get(r.unit_id, [])
    new_targets = {f"{v}|{c}" for c, _ in mem for v in ("SE2006", "2005", "2006")}
    new_path = path_to(focal, new_targets)
    rows.append(dict(
        wave=r.wave, code=r.code, name=r.name, kec=r.code[:7], how_new=r.how, old_tingkat=r.tingkat,
        old_jenis=r.jenis, old_parent=old05, old_parent_name=K05.get(old05, "?"),
        old_same_kec=old05[:7] == r.code[:7], old_name_sim=sim(r.name, K05.get(old05, "")),
        old_path_full_graph=" > ".join(old_path) if old_path else "TIDAK ADA",
        new_members=len(mem), new_members_list="; ".join(f"{c} {n}" for c, n in mem[:6]),
        new_best_name_sim=max([sim(r.name, n) for _, n in mem] or [0]),
        new_same_kec=any(c[:7] == r.code[:7] for c, _ in mem),
        new_path=" > ".join(new_path[:3] + ["…"] + new_path[-3:]) if new_path and len(new_path) > 7
        else (" > ".join(new_path) if new_path else "TIDAK ADA"),
        new_path_len=len(new_path) if new_path else None))
S = pd.DataFrame(rows)
S.to_csv(TMP / "01e_sampel.csv", index=False)
lines = ["# Tahap 1e: lembar bukti 30 kasus bersilang (diambil acak)", "",
         "Aturan penilaian ditetapkan sebelum membaca kasus: tautan didukung bila ada rantai resmi BPS/Kemendagri "
         "yang menghubungkan, atau nama cocok di kecamatan yang sama; dibantah bila keduanya tidak ada.", ""]
for i, r in S.iterrows():
    lines += [f"## Kasus {i + 1}: {r.wave} {r.code} {r['name']}", "",
              f"- LAMA: induk 2005 {r.old_parent} {r.old_parent_name}; kecamatan sama {r.old_same_kec}; "
              f"kemiripan nama {r.old_name_sim}; tingkat {r.old_tingkat}, jenis {r.old_jenis}; "
              f"rantai BPS penuh (semua vintage) ke induk lama: {r.old_path_full_graph}",
              f"- BARU: {r.new_members} desa 2005 di satuan ({r.new_members_list}); kemiripan nama terbaik "
              f"{r.new_best_name_sim}; ada anggota sekecamatan {r.new_same_kec}; cara tautan {r.how_new}; "
              f"rantai BPS: {r.new_path}", ""]
OUT.write_text("\n".join(lines))
print(S[["wave", "code", "name", "old_parent_name", "old_same_kec", "old_name_sim", "old_tingkat",
         "new_best_name_sim", "new_same_kec", "how_new"]].to_string())
print("old link has an official path in the full graph:", (S.old_path_full_graph != "TIDAK ADA").sum(), "/ 30")
