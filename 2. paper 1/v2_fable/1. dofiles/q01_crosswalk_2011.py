"""
q01_crosswalk_2011.py  (v2_fable; deviation D119 step 1, implementation rules D119a; EXPLORATORY chain, this script
---------------------  is OUTCOME-BLIND: only codes, waves and record indicators are read)

2011-anchored village units for PODES 2011, 2014, 2018, 2021, 2024.

  units = connected components of the bipartite graph  lineage rows -- our PODES records (wave, code), 2011-2024,
          built from the replicated Cassidy-Merdikawati-Velayudhan lineage (cassidy_run/work/podes_05_25.dta), reading
          ONLY id_podes2011 ... id_podes2024. Links through 2005/2008 records are never read, so two 2011 villages are
          pooled only when the lineage ties them in 2011-2024 (a split after 2011 returns to its 2011 parent; 2011
          villages that later merge share one unit).
  Same construction as partition() of a02_cassidy2026.py / a04_crosswalk_cassidy_v3.py (copied, not imported:
  a02 runs on import), with the wave list cut to the five waves and restrict_to_ours = True; the unrestricted variant
  is computed as a check.
  "Our PODES records" = codes with has_podes in crosswalk_cassidy_v3 (hash-checked against CROSSWALK_v3.txt), checked
  equal to podes_desa_gelombang and to the raw-file code sets under the 02a key rule.

Input (read only): v3_kerja/cassidy_run/work/podes_05_25.dta (5 columns), 4. cleandata/crosswalk_cassidy_v3.parquet,
  ../4. cleandata/podes_desa_gelombang.parquet (code, wave), raw PODES 2011-2024 key columns via 00. input/PODES,
  1. dofiles/indonesia/02_podes/podes2011_nagari.py (nagari codes, imported read-only)
Output: 4. cleandata/q01_crosswalk_2011.parquet (wave, code, unit11_id, has_podes, balanced)
        4. cleandata/q01_satuan_2011.parquet (unit11_id, n_2011_villages, codes2011, prov, kab, balanced, ...)
        5. output/tables/q01_*.csv (aggregates only, no village codes); 2. log/q01_crosswalk_2011.log
"""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("q01_crosswalk_2011")
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)

W5 = [2011, 2014, 2018, 2021, 2024]
LINF = K.V2 / "v3_kerja/cassidy_run/work/podes_05_25.dta"
RAW = K.INPUT / "PODES"
OUT_PQ = K.CLEAN / "q01_crosswalk_2011.parquet"
OUT_SAT = K.CLEAN / "q01_satuan_2011.parquet"
PROV2011 = {"11", "12", "13", "14", "15", "16", "17", "18", "19", "21", "31", "32", "33", "34", "35", "36", "51", "52",
            "53", "61", "62", "63", "64", "71", "72", "73", "74", "75", "76", "81", "82", "91", "94"}   # 33 provinces, 2011
assert len(PROV2011) == 33


def z10(s: pd.Series) -> pd.Series:
    """Zero-pad a code column held as str/int/float to 10 digits; blanks -> '' (= a00_util.z10)."""
    s = s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    s = s.where(~s.isin(["", "nan", "None", "NaN", "<NA>"]), "")
    return s.where(s == "", s.str.zfill(10))


# ---------------------------------------------------------------- (A) our PODES records
K.check_crosswalk(log)
CW = pd.read_parquet(K.CROSSWALK, columns=["wave", "code", "unit_id", "has_podes"])
CW["code"] = z10(CW.code)
CW5 = CW[CW.wave.isin(W5)]
PODES = {w: set(CW5.loc[(CW5.wave == w) & CW5.has_podes, "code"]) for w in W5}
log.info("(A) our records = has_podes in crosswalk_cassidy_v3: " + str({w: len(PODES[w]) for w in W5}))
assert all(all(len(c) == 10 and c.isdigit() for c in PODES[w]) for w in W5)

pg = pd.read_parquet(K.CLEAN_OLD / "podes_desa_gelombang.parquet", columns=["code", "wave"])
pg["code"] = z10(pg.code)
PG = {w: set(pg.loc[pg.wave == w, "code"]) for w in W5}
for w in W5:
    assert PG[w] == PODES[w], f"{w}: has_podes set != podes_desa_gelombang codes"
log.info("CHECK (A1): has_podes sets equal the podes_desa_gelombang code sets in all five waves")


def zf(s, n):
    return s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(n)


def raw_codes(w: int) -> tuple[set, int]:
    """Codes of the raw village files under the 02a key rule; codes duplicated within a file are dropped (all copies)."""
    pats = {2011: ["PODES 2011/podes11.dta"], 2014: ["PODES 2014/podes14.dta"], 2018: ["PODES 2018/podes18.dta"],
            2021: ["PODES 2021/podes21_desa_*.dta"], 2024: ["PODES 2024/podes2024_desa_*.dta"]}[w]
    keys = ["iddesa"] if w == 2011 else ["r101", "r102", "r103", "r104"]
    out, ndup = set(), 0
    for pat in pats:
        files = sorted(glob.glob(str(RAW / pat)))
        assert files, pat
        for f in files:
            with pd.io.stata.StataReader(f) as r:
                low = {c.lower(): c for c in r.variable_labels()}
            d = pd.read_stata(f, columns=[low[k] for k in keys], convert_categoricals=False)
            d.columns = [c.lower() for c in d.columns]
            code = zf(d.iddesa, 10) if w == 2011 else zf(d.r101, 2) + zf(d.r102, 2) + zf(d.r103, 3) + zf(d.r104, 3)
            dup = code.duplicated(keep=False)
            ndup += int(dup.sum())
            out |= set(code[~dup])
    if w == 2011:   # West Sumatra nagari: separate nagari form (02a build_nagari11)
        sys.path.insert(0, str(K.P / "1. dofiles/indonesia/02_podes"))
        import podes2011_nagari as n11
        ng = set(n11.nagari().index.get_level_values("code").astype(str))
        assert not (ng & out), "nagari codes already in podes11.dta"
        log.info(f"raw 2011: podes11.dta {len(out):,} codes + {len(ng)} West Sumatra nagari codes")
        out |= ng
    return out, ndup


rawtab = []
for w in W5:
    rc, nd = raw_codes(w)
    rawtab.append({"wave": w, "has_podes": len(PODES[w]), "raw_codes": len(rc), "raw_dup_rows_dropped": nd,
                   "in_both": len(rc & PODES[w]), "only_has_podes": len(PODES[w] - rc), "only_raw": len(rc - PODES[w])})
RAWT = pd.DataFrame(rawtab)
log.info("CHECK (A2): has_podes vs raw-file code sets (02a key rule):\n" + RAWT.to_string(index=False))
RAWT.to_csv(K.TAB / "q01_cek_rekaman_mentah.csv", index=False)

# ---------------------------------------------------------------- (B) lineage, five columns only
idc = [f"id_podes{w}" for w in W5]
log.info(f"reading {LINF.name} columns {idc} (sha256 {K.sha256(LINF)})")
LIN = pd.read_stata(LINF, columns=idc, convert_categoricals=False)
for c in idc:
    LIN[c] = z10(LIN[c].map(lambda v: "" if pd.isna(v) else str(int(v))))
log.info(f"lineage rows {len(LIN):,}; rows holding >= 1 record 2011-2024: {int((LIN[idc] != '').any(axis=1).sum()):,}; "
         f"holding all five: {int((LIN[idc] != '').all(axis=1).sum()):,}")
for w in W5:
    held = set(LIN[f"id_podes{w}"]) - {""}
    log.info(f"  {w}: rows holding {int((LIN[f'id_podes{w}'] != '').sum()):,}; distinct records {len(held):,}; "
             f"ours held {len(held & PODES[w]):,}; ours not held {len(PODES[w] - held)}; held not ours {len(held - PODES[w])}")


def partition(restrict_to_ours: bool):
    """Connected components of the bipartite graph rows -- (wave, id_podes) records, waves 2011-2024 only.
    Copied from a02_cassidy2026.partition (wave list cut to W5). Our records held by no row are appended as
    isolated record nodes, so they become their own component."""
    n = len(LIN)
    ri, ci, recs = [], [], []
    off = n
    for w in W5:
        c = LIN[f"id_podes{w}"]
        m = c != ""
        if restrict_to_ours:
            m &= c.isin(PODES[w])
        codes, inv = np.unique(c[m].values, return_inverse=True)
        ri.append(np.flatnonzero(m.values))
        ci.append(off + inv)
        extra = np.array(sorted(PODES[w] - set(codes)), dtype=object)
        recs.append((w, np.concatenate([codes.astype(object), extra]), off))
        off += len(codes) + len(extra)
    ri, ci = np.concatenate(ri), np.concatenate(ci)
    g = coo_matrix((np.ones(len(ri), dtype=np.int8), (ri, ci)), shape=(off, off))
    _, lab = connected_components(g, directed=False)
    X = {w: pd.Series(lab[o:o + len(codes)], index=codes) for w, codes, o in recs}
    return X


X = partition(True)
XU = partition(False)
n_iso = sum(len(PODES[w] - (set(LIN[f"id_podes{w}"]) - {""})) for w in W5)
log.info(f"(B) our records held by no lineage row (own unit): {n_iso}")


def membership(X):
    return pd.concat([pd.DataFrame({"wave": w, "code": s.index.astype(str), "comp": s.values}) for w, s in X.items()],
                     ignore_index=True)


M = membership(X)
MU = membership(XU)
MU = MU[[c in PODES[w] for w, c in zip(MU.wave, MU.code)]]
t = M.merge(MU, on=["wave", "code"], suffixes=("", "_u"), how="outer", indicator=True)
assert (t._merge == "both").all()
pairs = t[["comp", "comp_u"]].drop_duplicates()
same_unres = bool(pairs.comp.is_unique and pairs.comp_u.is_unique)
log.info(f"CHECK (B1): restricted vs unrestricted partition identical on our records: {same_unres}")
assert same_unres

# ---------------------------------------------------------------- (C) ids, (D) asserts and balance
M = M[[c in PODES[w] for w, c in zip(M.wave, M.code)]].copy()
assert not M.duplicated(["wave", "code"]).any(), "a record is in more than one unit"
for w in W5:
    assert set(M.loc[M.wave == w, "code"]) == PODES[w], f"{w}: records lost or added"
log.info("CHECK (D1): every record of ours 2011-2024 is in exactly one unit; record counts per wave equal (A)")
first11 = M[M.wave == 2011].groupby("comp").code.min()
firstany = M.assign(k=M.wave.astype(str) + M.code).groupby("comp").k.min()
order = pd.DataFrame({"comp": firstany.index, "k11": first11.reindex(firstany.index).values, "kany": firstany.values})
order["has11"] = order.k11.notna()
order = order.sort_values(["has11", "k11", "kany"], ascending=[False, True, True]).reset_index(drop=True)
order["unit11_id"] = ["S" + str(i + 1).zfill(6) for i in range(len(order))]
M = M.merge(order[["comp", "unit11_id"]], on="comp", how="left", validate="m:1")
assert M.unit11_id.notna().all()
obs = M.groupby(["unit11_id", "wave"]).size().unstack(fill_value=0).reindex(columns=W5, fill_value=0)
bal = obs.index[(obs > 0).all(axis=1)]
M["has_podes"] = True
M["balanced"] = M.unit11_id.isin(bal)
CWN = M[["wave", "code", "unit11_id", "has_podes", "balanced"]].sort_values(["wave", "code"]).reset_index(drop=True)

# ---------------------------------------------------------------- counts
n_units, n_bal = len(obs), len(bal)
n11 = obs[2011]
cnt = {"satuan": n_units, "satuan_seimbang": n_bal, "satuan_dengan_desa_2011": int((n11 > 0).sum()),
       "satuan_tanpa_desa_2011": int((n11 == 0).sum()), "satuan_lebih_dari_1_desa_2011": int((n11 > 1).sum()),
       "satuan_seimbang_lebih_dari_1_desa_2011": int((n11.reindex(bal) > 1).sum()),
       "maks_desa_2011_per_satuan": int(n11.max()), "rekaman_terisolasi_tanpa_baris_lineage": n_iso,
       "partisi_terbatas_sama_dengan_tak_terbatas": same_unres}
log.info("COUNTS:\n" + "\n".join(f"  {k}: {v:,}" if isinstance(v, (int, np.integer)) and not isinstance(v, bool)
                                  else f"  {k}: {v}" for k, v in cnt.items()))
pd.Series(cnt).rename("nilai").rename_axis("ukuran").reset_index().to_csv(K.TAB / "q01_hitungan.csv", index=False)

pw = []
for w in W5:
    s = CWN[CWN.wave == w]
    pw.append({"wave": w, "rekaman": len(s), "satuan_memegang": s.unit11_id.nunique(),
               "rekaman_di_satuan_seimbang": int(s.balanced.sum()), "rekaman_di_satuan_tidak_seimbang": int((~s.balanced).sum()),
               "atrisi_pangsa": float((~s.balanced).mean()),
               "satuan_seimbang_memegang": s[s.balanced].unit11_id.nunique()})
PW = pd.DataFrame(pw)
log.info("records per wave and attrition (records in non-balanced units):\n" + PW.to_string(index=False))
PW.to_csv(K.TAB / "q01_per_gelombang.csv", index=False)

dist = (n11.clip(upper=6).value_counts().sort_index().rename("satuan").rename_axis("desa_2011_per_satuan (6 = >=6)")
        .to_frame())
dist["satuan_seimbang"] = n11.reindex(bal).clip(upper=6).value_counts().reindex(dist.index, fill_value=0)
log.info("2011 villages per unit:\n" + dist.to_string())
dist.reset_index().to_csv(K.TAB / "q01_desa2011_per_satuan.csv", index=False)

# waves held by non-balanced units (pattern, aggregate)
pat = (obs > 0).astype(int).astype(str).agg("".join, axis=1)
PAT = pat[~pat.index.isin(bal)].value_counts().rename("satuan").rename_axis("pola_2011_2014_2018_2021_2024").reset_index()
log.info("wave patterns of non-balanced units (1 = record held):\n" + PAT.to_string(index=False))
PAT.to_csv(K.TAB / "q01_pola_tidak_seimbang.csv", index=False)

# ---------------------------------------------------------------- old (2005-anchored) vs new partition on 2011-2024 records
O = CW5[CW5.has_podes][["wave", "code", "unit_id"]].merge(CWN[["wave", "code", "unit11_id"]], on=["wave", "code"],
                                                          how="outer", validate="1:1", indicator=True)
assert (O._merge == "both").all()
nn_old = O.groupby("unit_id").unit11_id.nunique()
nn_new = O.groupby("unit11_id").unit_id.nunique()
sig_old = O.assign(k=O.wave.astype(str) + O.code).groupby("unit_id").k.apply(lambda s: "|".join(sorted(s)))
sig_new = O.assign(k=O.wave.astype(str) + O.code).groupby("unit11_id").k.apply(lambda s: "|".join(sorted(s)))
ident = set(sig_old.values) & set(sig_new.values)
bal_old = set(CW[CW.has_podes].groupby(["unit_id", "wave"]).size().unstack(fill_value=0).pipe(lambda d: d.index[(d > 0).all(axis=1)]))
cmp = {"satuan_lama_dengan_rekaman_2011_2024": int(len(nn_old)), "satuan_baru": int(len(nn_new)),
       "satuan_lama_terpecah_ke_>1_satuan_baru": int((nn_old > 1).sum()),
       "satuan_baru_memuat_>1_satuan_lama": int((nn_new > 1).sum()),
       "satuan_dengan_anggota_identik": len(ident),
       "satuan_seimbang_lama_7_gelombang": len(bal_old),
       "satuan_seimbang_lama_dengan_anggota_identik": int(sum(sig_old.get(u) in ident for u in bal_old)),
       "satuan_seimbang_baru_dengan_anggota_identik": int(sum(sig_new.get(u) in ident for u in bal))}
log.info("old (2005-anchored, restricted to 2011-2024 records) vs new partition:\n" + "\n".join(f"  {k}: {v:,}" for k, v in cmp.items()))
pd.Series(cmp).rename("nilai").rename_axis("ukuran").reset_index().to_csv(K.TAB / "q01_banding_partisi_lama.csv", index=False)

# ---------------------------------------------------------------- (E) unit table: 2011 codes, province, kabupaten
def modus(codes: list[str], n: int) -> str:
    v = pd.Series([c[:n] for c in codes]).value_counts()
    return sorted(v.index[v == v.max()])[0]


c11 = CWN[CWN.wave == 2011].groupby("unit11_id").code.apply(lambda s: sorted(s))
S = pd.DataFrame({"unit11_id": obs.index})
S["codes2011"] = S.unit11_id.map(c11)
S["n_2011_villages"] = S.codes2011.map(lambda v: len(v) if isinstance(v, list) else 0)
S["codes2011"] = S.codes2011.map(lambda v: v if isinstance(v, list) else [])
early = CWN.sort_values(["wave", "code"]).groupby("unit11_id").first()
src_codes = []
for u, cs in zip(S.unit11_id, S.codes2011):
    src_codes.append(cs if cs else CWN[(CWN.unit11_id == u) & (CWN.wave == early.at[u, "wave"])].code.tolist())
S["sumber_wilayah"] = np.where(S.n_2011_villages > 0, "kode 2011", "kode gelombang paling awal " +
                               S.unit11_id.map(early.wave).astype(str))
S["prov"] = [modus(cs, 2) for cs in src_codes]
S["kab"] = [modus(cs, 4) for cs in src_codes]
S["n_prov11"] = [len({c[:2] for c in cs}) for cs in S.codes2011]
S["n_kab11"] = [len({c[:4] for c in cs}) for cs in S.codes2011]
S["balanced"] = S.unit11_id.isin(bal)
for w in W5:
    S[f"n_rek_{w}"] = S.unit11_id.map(obs[w]).astype(int)
assert S.loc[S.n_2011_villages > 0, "prov"].isin(PROV2011).all(), "a 2011-anchored unit has a province code outside the 2011 list"
log.info(f"(E) province: units with 2011 villages in > 1 province {int((S.n_prov11 > 1).sum())}, in > 1 kabupaten "
         f"{int((S.n_kab11 > 1).sum())} (balanced: {int((S.balanced & (S.n_kab11 > 1)).sum())}); units without a 2011 record "
         f"{int((S.n_2011_villages == 0).sum())} (region from earliest wave: {S[S.n_2011_villages == 0].sumber_wilayah.value_counts().to_dict()})")
log.info(f"balanced units: provinces {S[S.balanced].prov.nunique()}, kabupaten {S[S.balanced].kab.nunique()}; "
         f"all units: provinces {S.prov.nunique()}, kabupaten {S.kab.nunique()}")
PV = S.groupby("prov").agg(satuan=("unit11_id", "size"), satuan_seimbang=("balanced", "sum"),
                           desa_2011=("n_2011_villages", "sum")).reset_index()
PV.to_csv(K.TAB / "q01_per_provinsi.csv", index=False)

# D109: the nine province-0 units of the old chain. With 2011 codes no province is missing; check they carry 94.
d10 = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id", "prov", "adm1"]).drop_duplicates("unit_id")
all0 = set(d10.loc[d10.prov == 0, "unit_id"])
a0 = O[O.unit_id.isin(all0) & (O.wave == 2011)]
pa = S[S.unit11_id.isin(set(a0.unit11_id))]
log.info(f"province 0 (adm1 HDX empty) in the whole d10 universe: {len(all0)} old units; their 2011 records {len(a0)} sit in "
         f"{len(pa)} new units with 2011 province codes {pa.prov.value_counts().to_dict()} (none is missing)")
# D109 proper concerns the estimation sample (p04/p76 units, uid in p04_ide3_krb_B11; only uid is read here)
uid_s = set(pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid"]).uid.astype(int))
old0 = set(d10.loc[(d10.prov == 0) & d10.uid.astype(int).isin(uid_s), "unit_id"])
o0 = O[O.unit_id.isin(old0) & (O.wave == 2011)]
p0 = S[S.unit11_id.isin(set(o0.unit11_id))]
log.info(f"D109 check (estimation sample): old province-0 units {len(old0)}; their 2011 records {len(o0)} sit in "
         f"{len(p0)} new units with province codes {p0.prov.value_counts().to_dict()}")
assert len(old0) == 9 and (o0.code.str[:2] == "94").all() and set(p0.prov) == {"94"}

# ---------------------------------------------------------------- write
CWN.to_parquet(OUT_PQ, index=False, compression="zstd")
S = S[["unit11_id", "n_2011_villages", "codes2011", "prov", "kab", "balanced", "n_prov11", "n_kab11", "sumber_wilayah"]
      + [f"n_rek_{w}" for w in W5]]
S.to_parquet(OUT_SAT, index=False, compression="zstd")
for p in (OUT_PQ, OUT_SAT):
    log.info(f"written {p.name} sha256 {K.sha256(p)}")
for f in sorted(K.TAB.glob("q01_*.csv")):
    if not f.name.startswith("q01b"):
        log.info(f"table {f.name} sha256 {K.sha256(f)}")
log.info("# done")
