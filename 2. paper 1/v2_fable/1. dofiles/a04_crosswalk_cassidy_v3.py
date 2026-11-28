"""
a04_crosswalk_cassidy_v3.py  (v2_fable, towards PAP v3; decision of 13 Nov 2026 in quality_reports/keputusan_v3.md)
----------------------------------------------------------------------------------------------------------------
Final village crosswalk for PAP v3. The crosswalk FOLLOWS Cassidy, Merdikawati & Velayudhan (2026), "PODES Merge":
their do-files were re-run on our own raw PODES files in v3_kerja/cassidy_run (see A4_crosswalk_cassidy_v3.md for
every change to their code). This script
  1. reads the replicated lineage (cassidy_run/work/podes_05_25.dta: one row per village lineage),
  2. compares it with the published lineage (podes_lineage_2005_2025; codes kept in A2_cassidy2026_lineage_kode.parquet),
  3. builds 2005-anchored units = connected components of lineage rows that share a PODES record
     (split rows repeat the parent's records; merging them prevents double counting), exactly as CAS26 in a02,
  4. checks partition equality with A2_crosswalk_cas26.parquet,
  5. rescored attrition (Stage A definitions, latest record basis) and the name-test guard, with CW2 and CAS26,
  6. writes 4. cleandata/crosswalk_cassidy_v3.parquet (+ .dta) and CROSSWALK_v3.txt.

The Stage A / A2 code is not imported (a02 runs on import and would overwrite its outputs). Its record loaders,
partition(), loaders of the eight Stage A crosswalks, score() and the name-test recipe are EXECUTED FROM THE SOURCE
TEXT of a02_cassidy2026.py (lines up to the CW2 name-test check), with the logger renamed and every .to_csv removed,
so that the definitions are identical by construction; the CW2 and CAS26 numbers of A2 are then reproduced as a check.

Input (read-only): cassidy_run/work/podes_05_25.dta, podes2005.dta, podes2008.dta, p1_reclink_2005/2008.dta;
  4. cleandata/A2_*.parquet; 5. output/tables/A2_*.csv (read only); the manual crosswalks of the package.
Output: 4. cleandata/crosswalk_cassidy_v3.parquet/.dta, CROSSWALK_v3.txt; v3_kerja/tabel/A4_*.csv; 2. log/a04_*.log
Outcome-blind: only codes, names, waves and record indicators are read.
"""
import hashlib
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SRC = (HERE / "a02_cassidy2026.py").read_text().split("\n")
i0 = next(k for k, s in enumerate(SRC) if s.startswith("import sys"))
i1 = next(k for k, s in enumerate(SRC) if s.startswith("# ---------------------------------------------------------------- step 4a"))
seg = []
for s in SRC[i0:i1]:
    if ".to_csv(" in s:
        s = re.sub(r"^(\s*)\S.*$", r"\1pass", s)
    s = s.replace('get_log(f"a02_cassidy2026{SUF}")', 'get_log("a04_crosswalk_cassidy_v3")')
    s = s.replace("Path(__file__)", "HERE_")
    seg.append(s)
sys.argv = [sys.argv[0]]          # BASIS = mutakhir
HERE_ = HERE / "a02_cassidy2026.py"
exec(compile("\n".join(seg), "a02_cassidy2026.py[segment]", "exec"), globals())
# names now defined by the segment: log, PODES, NAME, KEYS, BASE, BASE_A, LIN (published lineage, 2008 codes mapped),
# MAP08, partition, X_CAS, X_CW2, score, name_eval, T8, KEEP8, r_cw2, r_cas, CLEAN, TAB, WAVES, LATER, sha256, z10 ...

RUN = V2 = HERE.parent / "v3_kerja/cassidy_run"
OUT = HERE.parent / "v3_kerja/tabel"
OUT.mkdir(parents=True, exist_ok=True)
log.info("=" * 100)
log.info("A4: replicated Cassidy-Merdikawati-Velayudhan lineage on our raw PODES files")

# ---------------------------------------------------------------- 1. replicated lineage (codes only)
idc = [f"id_podes{w}" for w in WAVES]
R = pd.read_stata(RUN / "work/podes_05_25.dta", columns=idc, convert_categoricals=False)
log.info(f"replicated podes_05_25.dta: {len(R):,} rows (published: {len(LIN):,}); sha256 {sha256(RUN / 'work/podes_05_25.dta')}")
for w in WAVES:
    R[f"id_podes{w}"] = z10(R[f"id_podes{w}"].map(lambda v: "" if pd.isna(v) else str(int(v))))
RAWR08 = R["id_podes2008"].copy()
R["id_podes2008"] = RAWR08.replace(MAP08)     # 4 records: name-file code -> code in our raw file (see adapter)
assert (R["id_podes2008"] != RAWR08).sum() >= 4
R.insert(0, "baris", np.arange(len(R)))
PUB = LIN.copy()


def wave_stats(D, nm):
    rows = []
    allw = (D[idc] != "").all(axis=1)
    for w in WAVES:
        c = D[f"id_podes{w}"]
        held = c != ""
        other = (D[[x for x in idc if x != f"id_podes{w}"]] != "").any(axis=1)
        linked = set(c[held & other])
        recs = set(c[held])
        rows.append({"lineage": nm, "wave": w, "rows_holding": int(held.sum()), "records": len(recs),
                     "records_ours": len(PODES[w]), "ours_held": len(recs & PODES[w]),
                     "ours_not_held": len(PODES[w] - recs), "held_not_ours": len(recs - PODES[w]),
                     "linked_records": len(linked), "share_linked": len(linked) / max(len(recs), 1)})
    return pd.DataFrame(rows), int(len(D)), int(allw.sum())


sp, np_, ap = wave_stats(PUB, "terbitan")
sr, nr, ar = wave_stats(R, "replikasi")
log.info(f"rows: published {np_:,}, replicated {nr:,}; rows holding all 7 of our waves: published {ap:,}, replicated {ar:,}")
ST = pd.concat([sp, sr], ignore_index=True)
ST.to_csv(OUT / "A4_lineage_per_gelombang.csv", index=False)
log.info("per-wave lineage statistics (7 waves; 'linked' = row also holds a record of another of the 7 waves):\n" + ST.to_string(index=False))

# ---------------------------------------------------------------- 2. record-to-row agreement
# (a) identical rows: the 7-tuple of record codes of a row, as a multiset
sig = lambda D: D[idc].agg("|".join, axis=1)
sP, sR = sig(PUB).value_counts(), sig(R).value_counts()
common = sP.index.intersection(sR.index)
n_same = int(np.minimum(sP[common], sR[common]).sum())
log.info(f"(a) rows with an identical 7-wave record tuple: {n_same:,} of {len(PUB):,} published and {len(R):,} replicated")
# (b) record-to-record links: pairs (record of wave w, record of wave v) that share a row, for all wave pairs
prow = []
for a_i, wa in enumerate(WAVES):
    for wb in WAVES[a_i + 1:]:
        def pairs(D):
            m = (D[f"id_podes{wa}"] != "") & (D[f"id_podes{wb}"] != "")
            return set(zip(D.loc[m, f"id_podes{wa}"], D.loc[m, f"id_podes{wb}"]))
        p, r = pairs(PUB), pairs(R)
        ours = lambda S: {x for x in S if x[0] in PODES[wa] and x[1] in PODES[wb]}
        po, ro = ours(p), ours(r)
        prow.append({"wave_a": wa, "wave_b": wb, "pairs_published": len(p), "pairs_replicated": len(r),
                     "both": len(p & r), "only_published": len(p - r), "only_replicated": len(r - p),
                     "only_published_among_our_records": len(po - ro), "only_replicated_among_our_records": len(ro - po),
                     "agreement_our_records": len(po & ro) / max(len(po | ro), 1)})
PR = pd.DataFrame(prow)
PR.to_csv(OUT / "A4_kesesuaian_pasangan_rekaman.csv", index=False)
log.info("(b) record pairs sharing a lineage row, published vs replicated:\n" + PR.to_string(index=False))
adj = PR[[b == WAVES[WAVES.index(a) + 1] for a, b in zip(PR.wave_a, PR.wave_b)]]
log.info("adjacent waves only:\n" + adj.to_string(index=False))
# records of ours that are in one lineage and not the other, by 2005/wave kabupaten (codes stay in the log only)
for w in WAVES:
    a = set(PUB[f"id_podes{w}"]) - {""}
    b = set(R[f"id_podes{w}"]) - {""}
    d1, d2 = (a - b), (b - a)
    if d1 or d2:
        log.info(f"wave {w}: records only in published {len(d1)} (by kab: {pd.Series([x[:4] for x in d1]).value_counts().head(6).to_dict()}); "
                 f"only in replicated {len(d2)} (by kab: {pd.Series([x[:4] for x in d2]).value_counts().head(6).to_dict()})")

# ---------------------------------------------------------------- 3. units from the replicated lineage
LIN_PUB = LIN
LIN = R                     # partition() reads the global LIN
X_V3, rowlab_v3 = partition(False)
LIN = LIN_PUB
r_v3, OBS_V3 = score("CAS26-R (replikasi, final v3)", X_V3)


def same_partition(XA, XB, restrict):
    """Equality of two partitions over the records both cover (optionally only our PODES records)."""
    fa, fb = [], []
    for w in WAVES:
        idx = XA[w].index.intersection(XB[w].index)
        if restrict:
            idx = idx[idx.isin(PODES[w])]
        fa.append(XA[w].reindex(idx).values)
        fb.append(XB[w].reindex(idx).values)
    fa, fb = np.concatenate(fa), np.concatenate(fb)
    t = pd.DataFrame({"a": fa, "b": fb}).drop_duplicates()
    ok = t.a.is_unique and t.b.is_unique
    na = t.groupby("a").b.nunique()
    nb = t.groupby("b").a.nunique()
    return ok, len(fa), int((na > 1).sum()), int((nb > 1).sum())


A2 = pd.read_parquet(CLEAN / "A2_crosswalk_cas26.parquet")
X_A2 = {w: g.set_index("code").unit_id for w, g in A2.groupby("wave")}
for w in WAVES:   # the stored CAS26 must be the partition rebuilt here from the published lineage
    assert X_A2[w].sort_index().equals(X_CAS[w].sort_index()) or same_partition(X_A2, X_CAS, False)[0]
eq_all = same_partition(X_V3, X_CAS, False)
eq_our = same_partition(X_V3, X_CAS, True)
log.info(f"partition equality replicated vs CAS26 (published), records in both: equal={eq_all[0]} over {eq_all[1]:,} records; "
         f"V3 units split across CAS26 units {eq_all[2]}, CAS26 units split across V3 units {eq_all[3]}")
log.info(f"same, restricted to our PODES records: equal={eq_our[0]} over {eq_our[1]:,} records; splits {eq_our[2]} / {eq_our[3]}")
cov = []
for w in WAVES:
    cov.append({"wave": w, "records_ours": len(PODES[w]), "in_V3": int(pd.Index(sorted(PODES[w])).isin(X_V3[w].index).sum()),
                "in_CAS26": int(pd.Index(sorted(PODES[w])).isin(X_CAS[w].index).sum()),
                "in_V3_not_CAS26": len((PODES[w] & set(X_V3[w].index)) - set(X_CAS[w].index)),
                "in_CAS26_not_V3": len((PODES[w] & set(X_CAS[w].index)) - set(X_V3[w].index))})
COV = pd.DataFrame(cov)
COV.to_csv(OUT / "A4_cakupan_rekaman.csv", index=False)
log.info("coverage of our PODES records:\n" + COV.to_string(index=False))

# ---------------------------------------------------------------- 4. attrition and name test
nt = []
for end in (2024, 2014):
    for k, v in (("CW2", X_CW2), ("CAS26", X_CAS), ("CAS26-R", X_V3)):
        nt.append(name_eval(T8[end], k, v, end, "8 crosswalk Tahap A (kerangka identik)")[0])
# the Stage A test frame takes its 2005 names from podes_keys, which also lists villages without a PODES 2005
# record in our files (Nias); the same test on the villages of our 2005 base only:
bset = set(BASE)
for end in (2024, 2014):
    Tb = T8[end][T8[end].code.isin(bset)]
    log.info(f"name-test frame 2005->{end}: {len(T8[end]):,} villages, of which {len(Tb):,} in our 2005 base; "
             f"outside the base by 2005 kabupaten: {T8[end][~T8[end].code.isin(bset)].code.str[:4].value_counts().to_dict()}")
    for k, v in (("CW2", X_CW2), ("CAS26", X_CAS), ("CAS26-R", X_V3)):
        nt.append(name_eval(Tb, k, v, end, "hanya desa basis 2005 kita")[0])
NT = pd.DataFrame(nt)
NT.to_csv(OUT / "A4_uji_nama_proxy.csv", index=False)
log.info("name-test proxy:\n" + NT.round(5).to_string(index=False))
NT_A2 = pd.read_csv(TAB / "A2_uji_nama_proxy.csv")
EXT_A2 = pd.read_csv(TAB / "A2_atrisi_crosswalk.csv").set_index("crosswalk")
for k, r in (("CW2", r_cw2), ("CAS26", r_cas)):   # reproduce A2 exactly
    for c in [f"n_atrisi_{t}" for t in LATER] + ["atrisi_kumulatif", "n_satuan_base", "maks_base_per_satuan"]:
        assert abs(r[c] - EXT_A2.at[k, c]) < 1e-12, (k, c)
    a = NT_A2[(NT_A2.crosswalk == k) & (NT_A2.uji == "2005->2024") & NT_A2.kerangka.str.startswith("8")].iloc[0]
    b = NT[(NT.crosswalk == k) & (NT.uji == "2005->2024") & NT.kerangka.str.startswith("8")].iloc[0]
    assert all(abs(a[c] - b[c]) < 1e-12 for c in ("pass", "split_off", "lumped"))
log.info("CHECK: CW2 and CAS26 attrition and name-test numbers of A2 reproduced exactly")
g = NT[(NT.uji == "2005->2024") & NT.kerangka.str.startswith("8")].set_index("crosswalk")
rows = []
for k, r in (("CW2", r_cw2), ("CAS26", r_cas), ("CAS26-R", r_v3)):
    d = {"crosswalk": k, "n_base": r["n_base"], "n_base_tanpa_satuan": r["n_base_tanpa_satuan"]}
    d.update({f"n_atrisi_{t}": r[f"n_atrisi_{t}"] for t in LATER})
    d.update({"atrisi_kumulatif": r["atrisi_kumulatif"], "n_atrisi_kumulatif": int(round(r["atrisi_kumulatif"] * r["n_base"])),
              "n_satuan_base": r["n_satuan_base"], "base_per_satuan": r["base_per_satuan"],
              "share_base_sendiri": r["share_base_sendiri"], "maks_base_per_satuan": r["maks_base_per_satuan"],
              "C_2024": r["C_2024"], "nt_pass": g.at[k, "pass"], "nt_split_off": g.at[k, "split_off"], "nt_lumped": g.at[k, "lumped"]})
    d["lolos_guard"] = bool(d["nt_pass"] >= GUARD["pass"] and d["nt_split_off"] <= GUARD["split_off"] and d["nt_lumped"] <= GUARD["lumped"])
    rows.append(d)
TABLE = pd.DataFrame(rows)
TABLE.to_csv(OUT / "A4_atrisi_crosswalk.csv", index=False)
log.info("ATTRITION TABLE (Stage A definitions, latest record basis):\n" + TABLE.round(5).T.to_string())

# ---------------------------------------------------------------- 5. source of each link (2005 and 2008 records)
def keymap(w):
    yy = str(w)[2:]
    d = pd.read_stata(RUN / f"work/podes{w}.dta", columns=[f"id_podes{w}", f"id{w}" if w == 2005 else f"id{w}_1",
                                                         f"nm{w}" if w == 2005 else f"nm{w}_1"], convert_categoricals=False)
    d.columns = ["rec", "idk", "nmk"]
    f = pd.read_stata(RUN / f"work/p1_reclink_{w}.dta", convert_categoricals=False)
    f = f.rename(columns={f"id{yy}_key": "idk", f"Unm{yy}_key": "nmk"})
    m = f.merge(d, on=["idk", "nmk"], how="left")
    rec = z10(m.rec.dropna().map(lambda v: str(int(v))))
    return set(rec.replace(MAP08) if w == 2008 else rec), len(f)


FUZZY = {}
for w in (2005, 2008):
    FUZZY[w], nf = keymap(w)
    log.info(f"reclink2 links accepted on a non-identical name, {w}: {nf} master rows -> {len(FUZZY[w])} distinct PODES {w} records")
MAN = pd.read_parquet(CLEAN / "A2_tautan_manual_dengan_kode.parquet")
MANUAL = {w: set() for w in WAVES}
for pas, g in MAN.groupby("pasangan"):
    ys = [int(y) for y in re.findall(r"(20\d\d)", pas)]
    if len(ys) == 2:
        if ys[0] in MANUAL: MANUAL[ys[0]] |= set(g.a)
        if ys[1] in MANUAL: MANUAL[ys[1]] |= set(g.b)
log.info("records named in the authors' manual PODES crosswalks, by wave: " + str({w: len(v) for w, v in MANUAL.items()}))

# ---------------------------------------------------------------- 6. final file
bu = set(X_V3[2005].reindex(BASE).dropna().values)
cw = pd.concat([pd.DataFrame({"wave": w, "code": s.index, "unit_id": s.values}) for w, s in X_V3.items()], ignore_index=True)
cw["has_podes"] = [c in PODES[w] for w, c in zip(cw.wave, cw.code)]
cw["in_2005_unit"] = cw.unit_id.isin(bu)
src = []
for w, c in zip(cw.wave, cw.code):
    if c in FUZZY.get(w, ()):
        src.append("reclink2 (nama tidak identik)")
    elif c in MANUAL[w]:
        src.append("crosswalk manual Cassidy")
    else:
        src.append("crosswalk resmi BPS (kode dan nama)")
cw["sumber_tautan"] = src
cw = cw.sort_values(["wave", "code"]).reset_index(drop=True)
assert not cw.duplicated(["wave", "code"]).any()
log.info("final file, records by wave and link source (our PODES records only):\n"
         + pd.crosstab(cw[cw.has_podes].wave, cw[cw.has_podes].sumber_tautan).to_string())
log.info("final file by wave:\n" + cw.groupby("wave").agg(n=("code", "size"), has_podes=("has_podes", "sum"),
                                                          units=("unit_id", "nunique"), in_2005_unit=("in_2005_unit", "sum")).to_string())
pq = CLEAN / "crosswalk_cassidy_v3.parquet"
cw.to_parquet(pq, index=False, compression="zstd")
cw.to_stata(CLEAN / "crosswalk_cassidy_v3.dta", write_index=False, version=118)
h = sha256(pq)
with open(CLEAN / "CROSSWALK_v3.txt", "w") as f:
    f.write(f"{pq}  sha256={h}  crosswalk=CAS26-R (pipeline Cassidy, Merdikawati & Velayudhan 2026 dijalankan ulang pada PODES mentah kita; "
            f"satuan berjangkar 2005 = komponen terhubung baris lineage yang berbagi rekaman)  atrisi_kumulatif={r_v3['atrisi_kumulatif']:.6f}  "
            f"partisi_sama_dengan_A2_crosswalk_cas26_pada_rekaman_kita={eq_our[0]}  status=FINAL untuk PAP v3\n"
            f"{CLEAN / 'crosswalk_cassidy_v3.dta'}  sha256={sha256(CLEAN / 'crosswalk_cassidy_v3.dta')}\n")
log.info(f"written: {pq} sha256 {h}")
log.info("# done")
