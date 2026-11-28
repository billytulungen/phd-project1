"""
a02_cassidy2026.py  (v2_fable, Stage A2; EXPLORATORY, logged in log_deviasi_v2.md 2026-11-13 04:13 before any run)
----------------------------------------------------------------------------------------------------------------
Scores the village lineage of Cassidy, Merdikawati & Velayudhan (2026) "PODES Merge" (podes_lineage_2005_2025,
Zenodo 10.5281/zenodo.24172713) as a ninth crosswalk (CAS26) on exactly the Stage A definitions of
a01_atrisi_crosswalk.py, then builds CW2+CAS under the pre-registered rule and applies the pre-set decision rule.

Stage A code is NOT imported (a01 runs on import and would overwrite its outputs); score(), code_match(), the
loaders and the name-test recipe below are copied verbatim from a01_atrisi_crosswalk.py and are checked to
reproduce the Stage A numbers for CW2 before anything new is scored.

Input (read-only):
  0. dataset/crosswalk/cassidy_podes_merge_2026/output/output_csv.zip -> podes_lineage_2005_2025.csv
      (unzipped to the session scratch dir; only id_podesYYYY are kept, as
       4. cleandata/A2_cassidy2026_lineage_kode.parquet, so the script re-runs without the CSV)
  0. dataset/crosswalk/cassidy_podes_merge_2026/crosswalks/manual_podes/*.xlsx  (author's manual links)
  4. cleandata/podes_desa_gelombang.parquet (code, wave), podes_keys.parquet (code, wave, name)
  the eight Stage A crosswalks (for the province grouping of the name test only) and Stage A tables
Output (v2_fable only):
  5. output/tables/A2_*.csv ; 4. cleandata/A2_*.parquet (audit files WITH codes, not shareable) ; 2. log/a02_cassidy2026.log
  4. cleandata/CROSSWALK_USULAN_v3.txt only if a new crosswalk is adopted by the pre-set rule

Record basis (argument 1): "mutakhir" (default, PRIMARY since the instruction of 13 Nov 2026: PODES 2005 = podes05_gab.dta,
PODES 2008 = podes08.dta + 32 SILASTIK-52400 villages of kab 9411, d1/d2 codes only) or "tahapA" (the Stage A sets, for
continuity; outputs carry the suffix _basis_tahapA). All ten crosswalks are rescored on the chosen basis.

Outcome-blind: only codes, waves, names and the "has a PODES record" indicator are read. The SILASTIK 2008 d3 file
(sections 12-14, wrong-row in the BPS source) is never opened.
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a00_util import (CLEAN, CLEAN_OLD, HULU, LATER, P, PROV2005, TAB, WAVES, get_log, name_sim, norm_name,
                      sha256, z10)

# basis of the "has a PODES record" sets:
#   mutakhir (PRIMARY, instruction of 13 Nov 2026): PODES 2005 = podes05_gab.dta (69,957), PODES 2008 = podes08.dta
#            (75,378) + the 32 Puncak Jaya villages of SILASTIK order 52400 (d1/d2 only; d3 is wrong-row and is never read)
#   tahapA : the Stage A sets of podes_desa_gelombang.parquet (69,955 / 75,378), for continuity
BASIS = sys.argv[1] if len(sys.argv) > 1 else "mutakhir"
assert BASIS in ("mutakhir", "tahapA")
SUF = "" if BASIS == "mutakhir" else "_basis_tahapA"
log = get_log(f"a02_cassidy2026{SUF}")
log.info(f"BASIS = {BASIS}")
log.info(f"python {sys.version.split()[0]} pandas {pd.__version__}")
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)

CASS = Path("/Users/billytulungen/PhD Project/0. dataset/crosswalk/cassidy_podes_merge_2026")
SCRATCH_CSV = Path("/private/tmp/claude-501/-Users-billytulungen/1558c898-e3b9-4c3d-ac5e-a1c60179c4f5/"
                   "scratchpad/cassidy_csv/podes_lineage_2005_2025.csv")
LIN_PQ = CLEAN / "A2_cassidy2026_lineage_kode.parquet"

GUARD = {"pass": 0.980, "split_off": 0.010, "lumped": 0.030}   # Stage A, fixed
TIE_PP = 0.001                                                   # Stage A tie band (0.10 pp)
PROV_SHARE_MIN = 0.01
ADOPT_PP = 0.002                                                 # CW2+ adoption threshold (0.2 pp), Stage A
SIM_MIN = 0.6                                                    # pre-registered name-similarity threshold

# ---------------------------------------------------------------- PODES records (code, wave only)
pg = pd.read_parquet(CLEAN_OLD / "podes_desa_gelombang.parquet", columns=["code", "wave"])
pg["code"] = z10(pg.code)
PODES = {int(w): set(g.code) for w, g in pg.groupby("wave")}
del pg
pk = pd.read_parquet(CLEAN_OLD / "podes_keys.parquet", columns=["code", "wave", "name"])
pk["code"] = z10(pk.code)
NAME = {w: pk[pk.wave == w].drop_duplicates("code").set_index("code").name for w in WAVES}
KEYS = {w: set(NAME[w].index) for w in WAVES}
BASE_A = sorted(PODES[2005])
assert len(BASE_A) == 69955

if BASIS == "mutakhir":
    from dbfread import DBF
    INP = P / "00. input/PODES"
    # ---- 2005: podes05_gab.dta, codes only
    raw = pd.read_stata(INP / "PODES 2005/podes05_gab.dta", columns=["kode05"], convert_categoricals=False).kode05
    raw = raw.astype(str).str.strip()
    assert len(raw) == 69957 and raw.is_unique
    # two codes are malformed in the source (r101b-r104b concatenated without zero padding of the village number)
    FIX05 = {"53020309": "5302030009", "530203010": "5302030025"}
    assert set(raw[raw.str.len() != 10]) == set(FIX05)
    mw = pd.read_csv(INP / "PODES 2005/silastik_52400/master_wilayah_pendataan_potensi_desa_2005.csv", dtype=str)
    nm05 = mw.set_index("value_desa").nama_desa.str.strip()
    assert (nm05["53020309"], nm05["530203010"], nm05["5302030010"]) == ("PRAI KALALA", "WINU MURU", "KANANGGAR")
    # '53020309' is Prai Kalala = 5302030009 (already so in Stage A). '530203010' is Winu Muru, which cannot be
    # 5302030010 (that is Kananggar, a separate record); PODES 2008 and Cassidy's PODES 2005 file code it 5302030025.
    assert NAME[2008]["5302030025"] == "WINU MURU" and NAME[2008]["5302030010"] == "KANANGGAR"
    assert "5302030025" not in set(raw)
    code05 = raw.replace(FIX05)
    assert code05.is_unique and code05.str.len().eq(10).all()
    new05 = sorted(set(code05) - PODES[2005])
    assert PODES[2005] <= set(code05) and new05 == ["5302030010", "5302030025"]
    log.info(f"PODES 2005 basis: podes05_gab.dta {len(code05):,} records = Stage A base {len(BASE_A):,} + {len(new05)} "
             f"(Kananggar and Winu Muru, kec 5302030; Stage A had dropped both because the source codes collide after padding)")
    PODES[2005] = set(code05)
    NAME[2005] = pd.concat([NAME[2005], pd.Series({"5302030010": "KANANGGAR", "5302030025": "WINU MURU"})])
    # ---- 2008: podes08.dta + 32 SILASTIK villages (kab 9411); only PROP/KAB/KEC/DESA are read
    p8 = pd.read_stata(INP / "PODES 2008/podes08.dta", columns=["prop", "kab", "kec", "desa"], convert_categoricals=False)
    p8 = set(p8.prop.str.strip() + p8["kab"].str.strip() + p8.kec.str.strip() + p8.desa.str.strip())
    assert len(p8) == 75378 and p8 == PODES[2008]
    sil = []
    for part in ("d1", "d2"):
        sil.append({str(r["PROP"]).strip() + str(r["KAB"]).strip() + str(r["KEC"]).strip() + str(r["DESA"]).strip()
                    for r in DBF(INP / f"PODES 2008/silastik_52400/52400_pds2008_{part}.dbf")})
    assert sil[0] == sil[1] and len(sil[0]) == 39 and all(len(c) == 10 for c in sil[0])
    add08 = sil[0] - p8
    assert len(add08) == 32 and len(sil[0] & p8) == 7 and all(c[:4] == "9411" for c in add08)
    PODES[2008] = p8 | add08
    assert len(PODES[2008]) == 75410 and PODES[2008] == KEYS[2008]
    log.info(f"PODES 2008 basis: podes08.dta 75,378 + {len(add08)} SILASTIK-52400 villages (kab 9411; 39 rows, 7 overlap) "
             f"= {len(PODES[2008]):,} = podes_keys 2008")
BASE = sorted(PODES[2005])
assert len(BASE) == (69957 if BASIS == "mutakhir" else 69955)

# ---------------------------------------------------------------- Cassidy lineage: codes only
if not LIN_PQ.exists():
    cols = [f"in_{w}" for w in WAVES] + [f"id_podes{w}" for w in WAVES]
    d = pd.read_csv(SCRATCH_CSV, usecols=cols, dtype=str, keep_default_na=False)
    for w in WAVES:   # README: only rows that hold the record (in_YYYY == 1) have id_podesYYYY
        assert ((d[f"in_{w}"] == "1") == (d[f"id_podes{w}"] != "")).all()
        d[f"id_podes{w}"] = z10(d[f"id_podes{w}"])
    d = d[[f"id_podes{w}" for w in WAVES]]
    d.insert(0, "baris", np.arange(len(d)))
    d.to_parquet(LIN_PQ, index=False, compression="zstd")
    log.info(f"lineage CSV sha256 {sha256(SCRATCH_CSV)} -> {LIN_PQ.name}")
LIN = pd.read_parquet(LIN_PQ)
log.info(f"Cassidy lineage rows {len(LIN):,} (README: 85,931); parquet sha256 {sha256(LIN_PQ)}")
assert len(LIN) == 85931
# Four PODES 2008 records carry kecamatan code 9428032 in Cassidy's raw file and 9426031 in ours (same village numbers
# 008/017/018/019; our file has no 9428032 and his has no 9426031 with these numbers). Mapped so that a code-format
# difference is not read as attrition. Names are blank in our 2008 key file for these four, so this rests on the numbers.
MAP08 = {f"9428032{d}": f"9426031{d}" for d in ("008", "017", "018", "019")}
RAW08 = LIN["id_podes2008"].copy()
c08 = set(RAW08)
assert all(a in c08 and b not in c08 and b in PODES[2008] and a not in PODES[2008] for a, b in MAP08.items())

# ---------------------------------------------------------------- step 1: code match per wave
mrows = []
for tahap in ("kode mentah Cassidy", "sesudah pemetaan 4 kode 2008"):
  if tahap.startswith("sesudah"):
      LIN["id_podes2008"] = RAW08.replace(MAP08)
  for w in WAVES:
    c = LIN[f"id_podes{w}"]
    c = c[c != ""]
    cs = set(c)
    ours = PODES[w]
    r = {"tahap": tahap, "basis": BASIS, "wave": w, "baris_memegang_rekaman": len(c), "rekaman_cassidy": len(cs), "rekaman_kita": len(ours),
         "di_keduanya": len(cs & ours), "hanya_kita": len(ours - cs), "hanya_cassidy": len(cs - ours),
         "share_kita_di_cassidy": len(cs & ours) / len(ours), "share_cassidy_di_kita": len(cs & ours) / len(cs),
         "hanya_cassidy_di_podes_keys": len((cs - ours) & KEYS[w]),
         "hanya_cassidy_per_kab": "; ".join(f"{k}:{v}" for k, v in pd.Series([x[:4] for x in cs - ours]).value_counts().items()),
         "hanya_kita_per_kab": "; ".join(f"{k}:{v}" for k, v in pd.Series([x[:4] for x in ours - cs]).value_counts().items())}
    mrows.append(r)
assert (LIN["id_podes2008"] != RAW08).sum() == 4
MATCH = pd.DataFrame(mrows)
MATCH.to_csv(TAB / f"A2_cocok_kode{SUF}.csv", index=False)
log.info("STEP 1 code match Cassidy id_podesYYYY vs our PODES codes:\n" + MATCH.to_string(index=False))


# ---------------------------------------------------------------- step 2: 2005-anchored partition CAS26
def partition(restrict_to_ours):
    """Connected components of the bipartite graph rows -- (wave, id_podes) records.
    Split rows repeat the parent's records, so parent and children share a component."""
    n = len(LIN)
    ri, ci, recs = [], [], []
    off = n
    for w in WAVES:
        c = LIN[f"id_podes{w}"]
        m = c != ""
        if restrict_to_ours:
            m &= c.isin(PODES[w])
        codes, inv = np.unique(c[m].values, return_inverse=True)
        ri.append(np.flatnonzero(m.values))
        ci.append(off + inv)
        recs.append((w, codes, off))
        off += len(codes)
    ri, ci = np.concatenate(ri), np.concatenate(ci)
    g = coo_matrix((np.ones(len(ri), dtype=np.int8), (ri, ci)), shape=(off, off))
    _, lab = connected_components(g, directed=False)
    X = {}
    for w, codes, o in recs:
        X[w] = pd.Series(["K" + str(k) for k in lab[o:o + len(codes)]], index=codes)
    return X, lab[:n]


X_CAS, rowlab = partition(False)
X_CASb, _ = partition(True)
log.info(f"STEP 2 CAS26: rows {len(LIN):,}; components over rows that hold a record in >= 1 of the 7 waves: "
         f"{len(set(pd.concat(X_CAS.values()).values)):,}; variant restricted to our records: "
         f"{len(set(pd.concat(X_CASb.values()).values)):,}")


# ---------------------------------------------------------------- loaders (verbatim from a01)
def ser(df, key, unit):
    d = df.dropna(subset=[unit]).copy()
    d[key] = z10(d[key])
    d = d[d[key] != ""].drop_duplicates(key)
    return pd.Series(d[unit].astype(str).values, index=d[key].values)


def load_cw2():
    c = pd.read_parquet(CLEAN_OLD / "crosswalk_unit_induk2005.parquet", columns=["wave", "code", "unit_id"])
    return {int(w): ser(g, "code", "unit_id") for w, g in c.groupby("wave")}


def load_ind03():
    c = pd.read_parquet(CLEAN_OLD / "crosswalk_induk2003.parquet",
                        columns=["versi", "wave", "code", "unit_id", "keluar_papua05"])
    c = c[c.versi == "induk2003"]
    c["unit_id"] = c.unit_id.where(~c.keluar_papua05)
    c = c[c.wave >= 2005]
    return {int(w): ser(g, "code", "unit_id") for w, g in c.groupby("wave")}


def load_b12():
    c = pd.read_parquet(CLEAN_OLD / "crosswalk_unit.parquet", columns=["wave", "code", "unit_id"])
    return {int(w): ser(g, "code", "unit_id") for w, g in c.groupby("wave")}


def load_p14():
    c = pd.read_parquet(HULU / "14. gempa konflik/4. cleandata/03_crosswalk/panel_units.parquet",
                        columns=["wave", "vid", "lineage_id"])
    return {int(w): ser(g, "vid", "lineage_id") for w, g in c.groupby("wave")}


def load_c13():
    c = pd.read_parquet(HULU / "13. gempa konflik/4. cleandata/lineage.parquet",
                        columns=["year", "baris_dta", "kode_desa_wave", "lineage_id"]).sort_values("baris_dta")
    return {int(w): ser(g, "kode_desa_wave", "lineage_id") for w, g in c.groupby("year")}


def load_a3():
    c = pd.read_csv(HULU / "2. paper 1/4. cleandata/crosswalk_trace2005_a3.csv", dtype=str,
                    usecols=["wave", "id_raw", "unit_id2005"])
    c["wave"] = c.wave.astype(int)
    return {int(w): ser(g, "id_raw", "unit_id2005") for w, g in c.groupby("wave")}


def load_s1():
    c = pd.read_csv(HULU / "2. paper 1/4. cleandata/chain_crosswalk_to_2005.csv", dtype=str,
                    usecols=["wave_id", "id_parent_2005", "year_podes"])
    c["year_podes"] = c.year_podes.astype(int)
    return {int(w): ser(g, "wave_id", "id_parent_2005") for w, g in c.groupby("year_podes")}


def load_cas():
    cas = HULU / "14. gempa konflik/3. temp/cassidy_repro"
    cw = [2005, 2008, 2011, 2014]
    cl = pd.read_stata(cas / "cassidy_links_ids.dta", columns=[f"zz_rec_{w}" for w in cw],
                       convert_categoricals=False)
    crow = {}
    for w in cw:
        d = pd.read_stata(cas / f"work/PODES/PODES {w}/podes{w}_village.dta",
                          columns=["prov_id", "region_id", "kec_id", "desa_id", f"zz_rec_{w}"],
                          convert_categoricals=False)
        parts = [pd.to_numeric(d[c], errors="coerce").astype("Int64").astype(str).str.zfill(n)
                 for c, n in (("prov_id", 2), ("region_id", 2), ("kec_id", 3), ("desa_id", 3))]
        code = parts[0] + parts[1] + parts[2] + parts[3]
        code = code.where(~code.str.contains("<NA>"))
        rc = pd.Series(code.values, index=d[f"zz_rec_{w}"].values).dropna()
        rc = rc[~rc.index.duplicated()]
        t = cl[[f"zz_rec_{w}"]].dropna().reset_index()
        t["code"] = t[f"zz_rec_{w}"].map(rc)
        crow[w] = t.dropna(subset=["code"])[["index", "code"]]
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for w in cw:
        for _, g in crow[w].groupby("code")["index"]:
            for r in g.iloc[1:]:
                a, b = find(g.iat[0]), find(r)
                if a != b:
                    par[a] = b
    out = {}
    for w in cw:
        s = pd.Series(crow[w]["index"].map(lambda i: "C" + str(find(i))).values, index=crow[w].code.values)
        out[w] = s.groupby(level=0).first()
    return out


LOADERS = {"CW2": load_cw2, "IND03": load_ind03, "B12": load_b12, "P14": load_p14, "C13": load_c13,
           "A3": load_a3, "S1": load_s1, "CAS": load_cas}


# ---------------------------------------------------------------- scoring (verbatim from a01)
def score(name, X):
    u05 = X[2005].reindex(BASE)
    assigned = u05.notna()
    r = {"crosswalk": name, "n_base": len(BASE), "n_base_tanpa_satuan": int((~assigned).sum()),
         "share_base_tanpa_satuan": float((~assigned).mean())}
    obs = pd.DataFrame({"unit": u05.values}, index=pd.Index(BASE, name="code"))
    base_units = set(u05.dropna().values)
    for t in LATER:
        if t not in X:
            obs[f"obs_{t}"] = np.nan
            r[f"A_{t}"] = np.nan
            r[f"n_atrisi_{t}"] = np.nan
            r[f"C_{t}"] = np.nan
            continue
        xt = X[t]
        has_t = set(xt[xt.index.isin(PODES[t])].values)
        o = u05.isin(has_t).values
        obs[f"obs_{t}"] = o
        r[f"A_{t}"] = float(1 - o.mean())
        r[f"n_atrisi_{t}"] = int((~o).sum())
        ut = xt.reindex(sorted(PODES[t]))
        r[f"C_{t}"] = float(ut.isin(base_units).mean())
    avail = [t for t in LATER if t in X]
    r["gelombang_tersedia"] = "+".join(str(t) for t in avail)
    oc = obs[[f"obs_{t}" for t in avail]].astype(bool)
    if len(avail) == len(LATER):
        R = float(oc.all(axis=1).mean())
        r["R"] = R
        r["atrisi_kumulatif"] = 1 - R
        ug = oc.groupby(u05.values).all().all(axis=1)
        r["R_tertimbang_satuan"] = float(ug.mean())
        r["atrisi_kumulatif_basis_tahapA"] = float(1 - oc.all(axis=1).reindex(BASE_A).mean())
    else:
        r["R"] = r["atrisi_kumulatif"] = r["R_tertimbang_satuan"] = r["atrisi_kumulatif_basis_tahapA"] = np.nan
    r["R_parsial_gelombang_tersedia"] = float(oc.all(axis=1).mean())
    sz = u05.value_counts()
    r["n_satuan_base"] = int(len(sz))
    r["base_per_satuan"] = float(assigned.sum() / len(sz))
    r["share_base_sendiri"] = float((u05.map(sz) == 1)[assigned].mean())
    r["share_base_berbagi_satuan"] = 1 - r["share_base_sendiri"]
    r["maks_base_per_satuan"] = int(sz.max())
    r["n_satuan_ge2_base"] = int((sz >= 2).sum())
    r["n_base_di_satuan_ge2"] = int(sz[sz >= 2].sum())
    return r, obs


KEEP8, ROWS8 = {}, {}
X_CW2 = None
STAGE_A = pd.read_csv(TAB / "A_atrisi_crosswalk.csv")
for k, f in LOADERS.items():
    X = f()
    KEEP8[k] = {w: X[w] for w in (2005, 2014, 2024) if w in X}
    ROWS8[k], o = score(k, X)
    if k == "CW2":
        X_CW2, OBS_CW2 = X, o
    if BASIS == "mutakhir":
        log.info(f"{k}: new base villages (Kananggar, Winu Muru) with a unit: {int(X[2005].reindex(new05).notna().sum())} of 2; "
                 f"SILASTIK-2008 codes with a unit: {int(pd.Index(sorted(add08)).isin(X[2008].index).sum())} of 32")
    del X
r_cw2 = ROWS8["CW2"]
if BASIS == "tahapA":   # the copied score() must reproduce every Stage A number of all eight crosswalks
    for k, a in STAGE_A.set_index("crosswalk").iterrows():
        for c in [f"n_atrisi_{t}" for t in LATER] + [f"C_{t}" for t in LATER] + ["atrisi_kumulatif", "base_per_satuan",
                                                                                 "share_base_sendiri", "n_satuan_base"]:
            assert (pd.isna(a[c]) and pd.isna(ROWS8[k][c])) or abs(ROWS8[k][c] - a[c]) < 1e-12, (k, c)
    log.info("CHECK: copied score() reproduces Stage A exactly for all eight crosswalks (n_atrisi, C_t, 1-R, resolution)")

r_cas, OBS_CAS = score("CAS26", X_CAS)
r_casb, _ = score("CAS26_hanya_rekaman_kita", X_CASb)
for r in (r_cw2, r_cas, r_casb):
    log.info(f"{r['crosswalk']}: A_t " + " ".join(f"{t}={r[f'A_{t}']:.4%}" for t in LATER) + f" | 1-R={r['atrisi_kumulatif']:.4%}"
             f" | unassigned base {r['n_base_tanpa_satuan']} | units {r['n_satuan_base']:,} base/unit {r['base_per_satuan']:.4f}"
             f" alone {r['share_base_sendiri']:.4%} max {r['maks_base_per_satuan']} | units>=2 base {r['n_satuan_ge2_base']:,}"
             f" holding {r['n_base_di_satuan_ge2']:,} | C_t " + " ".join(f"{t}={r[f'C_{t}']:.4%}" for t in LATER))
for nm, X in (("CW2", X_CW2), ("CAS26", X_CAS)):
    sz = X[2005].reindex(BASE).value_counts()
    log.info(f"{nm} base villages per unit, distribution: "
             + ", ".join(f"{a}:{b}" for a, b in pd.cut(sz, [0, 1, 2, 3, 5, 10, 20, 50, 1000]).value_counts().sort_index().items()))


# ---------------------------------------------------------------- name-test proxy (recipe verbatim from a01)
FR = {}
for w in (2005, 2014, 2024):
    f = pk[pk.wave == w].drop_duplicates("code")[["code", "name"]].copy()
    f["prov"] = f.code.str[:2]
    f["name_norm"] = f.name.map(norm_name)
    FR[w] = f.reset_index(drop=True)


def prov_groups(end, KEEP):
    p05 = FR[2005].set_index("code").prov
    pe = FR[end].set_index("code").prov
    pmap = defaultdict(set)
    for k, v in KEEP.items():
        if end not in v:
            continue
        u5 = pd.DataFrame({"u": v[2005]}).assign(p=lambda d: d.index.map(p05)).dropna().drop_duplicates("u")
        u4 = pd.DataFrame({"u": v[end]}).assign(q=lambda d: d.index.map(pe)).dropna()
        sh = u4.merge(u5, on="u").groupby("p").q.value_counts(normalize=True)
        for (p, q), s in sh.items():
            if s >= PROV_SHARE_MIN:
                pmap[p].add(q)
    for p in FR[2005].prov.unique():
        if not pmap[p]:
            pmap[p].add(p)
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for p, qs in pmap.items():
        for q in qs:
            a, b = find(("a", p)), find(("b", q))
            if a != b:
                par[a] = b
    g05 = FR[2005].prov.map(lambda p: find(("a", p)))
    ge = FR[end].prov.map(lambda q: find(("b", q)) if ("b", q) in par else None)
    return g05, ge


def test_frame(end, KEEP):
    F05, FE = FR[2005].copy(), FR[end].copy()
    F05["grp"], FE["grp"] = prov_groups(end, KEEP)
    F05["n05"] = F05.groupby(["grp", "name_norm"]).code.transform("size")
    FE["n_e"] = FE.groupby(["grp", "name_norm"]).code.transform("size")
    a = F05[(F05.n05 == 1) & F05.name_norm.str.len().gt(2)]
    b = FE[FE.n_e == 1][["grp", "name_norm", "code"]].rename(columns={"code": "twin"})
    return a.merge(b, on=["grp", "name_norm"])


def name_eval(T, k, v, end, kerangka):
    t = T.assign(ua=T.code.map(v[2005]), ub=T.twin.map(v[end]))
    t["res"] = "no_unit_2005"
    t.loc[t.ua.notna() & t.ub.isna(), "res"] = "twin_no_unit"
    t.loc[t.ua.notna() & t.ub.notna() & (t.ua != t.ub), "res"] = "split_off"
    t.loc[t.ua.notna() & (t.ua == t.ub), "res"] = "pass"
    nT = t[t.res == "pass"].groupby("ua").code.size()
    t["lumped"] = (t.res == "pass") & (t.ua.map(nT) > 1)
    vc = t.res.value_counts(normalize=True)
    return {"crosswalk": k, "uji": f"2005->{end}", "kerangka": kerangka, "n": len(t),
            "pass": float(vc.get("pass", 0)), "split_off": float(vc.get("split_off", 0)),
            "twin_no_unit": float(vc.get("twin_no_unit", 0)), "no_unit_2005": float(vc.get("no_unit_2005", 0)),
            "lumped": float(t.lumped.mean())}, t


T8 = {e: test_frame(e, KEEP8) for e in (2024, 2014)}
NTA = pd.read_csv(TAB / "A_uji_nama_proxy.csv")
chk, _ = name_eval(T8[2024], "CW2", X_CW2, 2024, "8 crosswalk Tahap A")
a = NTA[(NTA.crosswalk == "CW2") & (NTA.uji == "2005->2024")].iloc[0]
assert chk["n"] == int(a.n) and all(abs(chk[c] - a[c]) < 1e-12 for c in ("pass", "split_off", "lumped"))
log.info(f"CHECK: copied name-test proxy reproduces Stage A for CW2 exactly (n={chk['n']:,}, "
         f"pass {chk['pass']:.4%}, split_off {chk['split_off']:.4%}, lumped {chk['lumped']:.4%})")


# ---------------------------------------------------------------- step 4a: CW2's attrited villages, by cause
S8 = KEYS[2008] - PODES[2008]          # SILASTIK-2008-only codes (in podes_keys, not in podes_desa_gelombang)
log.info(f"SILASTIK-2008-only codes: {len(S8)}; of these held by Cassidy as a 2008 record: {len(S8 & set(X_CAS[2008].index))}")
oc2 = OBS_CW2[[f"obs_{t}" for t in LATER]].astype(bool)
occ = OBS_CAS[[f"obs_{t}" for t in LATER]].astype(bool)
ATT = OBS_CW2[~oc2.all(axis=1)].copy()
assert BASIS != "tahapA" or len(ATT) == 347
log.info(f"CW2 attrited base villages on this basis: {len(ATT)} (of which without a CW2 unit: {int(ATT.unit.isna().sum())})")
# base villages CW2 leaves without a unit get a provisional own unit so that the fill rule can attach successors
ATT["unit_isi"] = ATT.unit.where(ATT.unit.notna(), "UB" + ATT.index.to_series())
ATT["miss"] = [[t for t in LATER if not oc2.at[c, f"obs_{t}"]] for c in ATT.index]
u_sil = set(X_CW2[2008][X_CW2[2008].index.isin(S8)].values)
kab = ATT.index.str[:4]
prov = ATT.index.str[:2]


def top_kab(p):
    return pd.Series(kab[prov == p]).value_counts().index[0]


KAB_ME, KAB_BURU = top_kab("16"), top_kab("81")
log.info(f"cause kab codes (2005): Mamasa 7323; Muara Enim = modal kab of prov 16 among the 347 -> {KAB_ME}; "
         f"Buru = modal kab of prov 81 -> {KAB_BURU}")
silm = (prov == "94") & ATT.miss.map(lambda m: m == [2008]).values & ATT.unit.isin(u_sil).values
cause = np.select(
    [silm, prov == "94", kab == "7323", prov == "73", kab == KAB_ME, prov == "16", kab == KAB_BURU, prov == "81",
     prov == "12"],
    ["Papua: rekaman 2008 hanya di SILASTIK", "Papua lainnya", "Mamasa (7323 -> 7603)", "Sulawesi Selatan lainnya",
     "Muara Enim", "Sumatera Selatan lainnya", "Buru", "Maluku lainnya", "Sumatera Utara"], "provinsi lain")
ATT["sebab"] = cause
ATT["cas_unit"] = OBS_CAS.unit.reindex(ATT.index)
ATT["cas_amati_semua_gel_hilang"] = [bool(occ.loc[c, [f"obs_{t}" for t in m]].all()) for c, m in zip(ATT.index, ATT.miss)]
ATT["cas_amati_sebagian_gel_hilang"] = [bool(occ.loc[c, [f"obs_{t}" for t in m]].any()) for c, m in zip(ATT.index, ATT.miss)]
ATT["cas_amati_enam_gelombang"] = occ.all(axis=1).reindex(ATT.index).values


# ---------------------------------------------------------------- step 4b: CW2+CAS under the pre-registered rule
def kab_lineage(X, t):
    """2005 district -> wave-t districts receiving >= 1% of the wave-t records linked to that district's base villages."""
    b = pd.DataFrame({"u": X[2005].reindex(BASE).values, "k5": [c[:4] for c in BASE]}).dropna()
    xt = X[t][X[t].index.isin(PODES[t])]
    e = pd.DataFrame({"u": xt.values, "kt": xt.index.str[:4]})
    sh = e.merge(b.drop_duplicates(), on="u").groupby("k5").kt.value_counts(normalize=True)
    out = defaultdict(set)
    for (k5, kt), s in sh.items():
        if s >= PROV_SHARE_MIN:
            out[k5].add(kt)
    return out


DL = {}
for t in LATER:
    a_, b_ = kab_lineage(X_CW2, t), kab_lineage(X_CAS, t)
    DL[t] = {k: a_.get(k, set()) | b_.get(k, set()) | {k} for k in set(a_) | set(b_) | {c[:4] for c in BASE}}
CAS_MEM = {}
for t in LATER:
    xt = X_CAS[t][X_CAS[t].index.isin(PODES[t])]
    CAS_MEM[t] = pd.Series(xt.index, index=xt.values).groupby(level=0).agg(list)
base_per_u = X_CW2[2005].reindex(BASE).value_counts()
cand = []
for v, row in ATT.iterrows():
    k = row.cas_unit
    if pd.isna(k):
        continue
    for t in row.miss:
        for c in CAS_MEM[t].get(k, []):
            u_c = X_CW2[t].get(c, np.nan)
            cand.append({"code05": v, "wave": t, "target": c, "sebab": row.sebab,
                         "sim": name_sim(NAME[2005].get(v), NAME[t].get(c)),
                         "kab_ok": c[:4] in DL[t][v[:4]], "cw2_unit_v": row.unit_isi, "cw2_unit_target": u_c,
                         "n_base_di_unit_target": int(base_per_u.get(u_c, 0)) if pd.notna(u_c) else 0})
CAND = pd.DataFrame(cand)
CAND["terima"] = (CAND.sim >= SIM_MIN) & CAND.kab_ok
log.info(f"STEP 4 candidates (attrited village x missing wave x CAS26 record in that wave): {len(CAND):,}; "
         f"sim >= {SIM_MIN}: {int((CAND.sim >= SIM_MIN).sum()):,}; district-lineage ok: {int(CAND.kab_ok.sum()):,}; "
         f"accepted: {int(CAND.terima.sum()):,} for {CAND[CAND.terima].code05.nunique()} villages")
log.info("accepted candidates by status of the target in CW2: "
         + str(CAND[CAND.terima].assign(s=lambda d: np.where(d.cw2_unit_target.isna(), "target tanpa satuan CW2",
               np.where(d.n_base_di_unit_target == 0, "satuan CW2 lain tanpa desa basis", "satuan CW2 lain ber-desa basis")))
               .s.value_counts().to_dict()))

par = {}


def find(x):
    par.setdefault(x, x)
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


assign = defaultdict(dict)
for r in CAND[CAND.terima].itertuples():
    if pd.isna(r.cw2_unit_target):
        assign[r.wave][r.target] = r.cw2_unit_v
    else:
        a_, b_ = find(r.cw2_unit_v), find(r.cw2_unit_target)
        if a_ != b_:
            par[b_] = a_
for v in ATT.index[ATT.unit.isna() & ATT.index.isin(CAND[CAND.terima].code05)]:
    assign[2005][v] = ATT.at[v, "unit_isi"]
X_PLUS = {}
for w in WAVES:
    s = X_CW2[w].copy()
    if assign[w]:
        add = pd.Series(assign[w])
        assert not add.index.isin(s.index).any()
        s = pd.concat([s, add])
    X_PLUS[w] = s.map(lambda u: find(u) if u in par else u)
r_plus, OBS_PLUS = score("CW2+CAS", X_PLUS)
ocp = OBS_PLUS[[f"obs_{t}" for t in LATER]].astype(bool)
ATT["plus_dipulihkan"] = ocp.all(axis=1).reindex(ATT.index).values
ATT["plus_ada_isian"] = ATT.index.isin(CAND[CAND.terima].code05)
log.info(f"CW2+CAS: 1-R {r_plus['atrisi_kumulatif']:.4%} (CW2 {r_cw2['atrisi_kumulatif']:.4%}); villages recovered "
         f"{int(ATT.plus_dipulihkan.sum())}; base/unit {r_plus['base_per_satuan']:.4f}; alone {r_plus['share_base_sendiri']:.4%}")
# no previously retained base village may be lost by the merge
assert ocp.all(axis=1)[oc2.all(axis=1)].all()

REC = (ATT.groupby("sebab").agg(n_cw2_atrisi=("unit", "size"),
                                 cas26_amati_semua_gelombang_yang_hilang=("cas_amati_semua_gel_hilang", "sum"),
                                 cas26_amati_sebagian=("cas_amati_sebagian_gel_hilang", "sum"),
                                 cas26_amati_keenam_gelombang=("cas_amati_enam_gelombang", "sum"),
                                 lolos_aturan_nama_kabupaten_ada_isian=("plus_ada_isian", "sum"),
                                 dipulihkan_cw2_plus_cas=("plus_dipulihkan", "sum")).reset_index())
tot = REC.drop(columns="sebab").sum().to_dict()
REC = pd.concat([REC, pd.DataFrame([{"sebab": "JUMLAH", **tot}])], ignore_index=True)
REC.to_csv(TAB / f"A2_pemulihan_347{SUF}.csv", index=False)
log.info("recovery of CW2's 347 attrited base villages by cause:\n" + REC.to_string(index=False))
# the reverse: base villages CW2 retains that CAS26 loses
rev = OBS_CAS[oc2.all(axis=1) & ~occ.all(axis=1)]
log.info(f"reverse: base villages retained by CW2 but attrited in CAS26: {len(rev)}; of which unassigned in CAS26 "
         f"{int(rev.unit.isna().sum())}; by 2005 province: {rev.index.str[:2].map(PROV2005).value_counts().head(10).to_dict()}")
catt = OBS_CAS[~occ.all(axis=1)]
log.info(f"CAS26 attrited base villages: {len(catt)}; by 2005 province: "
         f"{catt.index.str[:2].map(PROV2005).value_counts().head(12).to_dict()}; also attrited in CW2: {int(catt.index.isin(ATT.index).sum())}")
cm = [[t for t in LATER if not occ.at[c, f"obs_{t}"]] for c in catt.index]
log.info("CAS26 attrition pattern: " + str(pd.Series(["permanen sejak %d" % m[0] if m == LATER[LATER.index(m[0]):] else
                                                       ("satu gelombang" if len(m) == 1 else "beberapa gelombang, tidak permanen")
                                                       for m in cm]).value_counts().to_dict())
         + f"; unassigned {int(catt.unit.isna().sum())}")
cwm = ATT.miss.map(lambda m: "permanen sejak %d" % m[0] if m == LATER[LATER.index(m[0]):] else
                   ("satu gelombang" if len(m) == 1 else "beberapa gelombang, tidak permanen"))
log.info("CW2 attrition pattern on this basis: " + str(cwm.value_counts().to_dict()))

# ---------------------------------------------------------------- step 3: name test for CAS26 and CW2+CAS
nt = []
TEST = {}
for end in (2024, 2014):
    for k, v in (("CW2", X_CW2), ("CAS26", X_CAS), ("CAS26_hanya_rekaman_kita", X_CASb), ("CW2+CAS", X_PLUS)):
        r, t = name_eval(T8[end], k, v, end, "8 crosswalk Tahap A (kerangka identik)")
        nt.append(r)
        TEST[(k, end)] = t
KEEP9 = dict(KEEP8)
KEEP9["CAS26"] = {w: X_CAS[w] for w in (2005, 2014, 2024)}
T9 = test_frame(2024, KEEP9)
for k, v in (("CW2", X_CW2), ("CAS26", X_CAS), ("CW2+CAS", X_PLUS)):
    nt.append(name_eval(T9, k, v, 2024, "9 crosswalk (CAS26 ikut pengelompokan provinsi)")[0])
NT = pd.DataFrame(nt)
NT.to_csv(TAB / f"A2_uji_nama_proxy{SUF}.csv", index=False)
log.info("STEP 3 name-test proxy:\n" + NT.round(5).to_string(index=False))
# where do the two crosswalks fail the test?
tc, tk = TEST[("CW2", 2024)], TEST[("CAS26", 2024)]
log.info("name test 2005->2024, CW2 result x CAS26 result:\n" + pd.crosstab(tc.res, tk.res).to_string())
log.info("CAS26 non-pass by 2005 province: " + str(tk[tk.res != "pass"].prov.map(PROV2005).value_counts().head(8).to_dict()))

# ---------------------------------------------------------------- extended Stage A table
g = NT[(NT.uji == "2005->2024") & NT.kerangka.str.startswith("8")].set_index("crosswalk")
new = []
for r, k, lab in ((r_cas, "CAS26", "Cassidy, Merdikawati & Velayudhan (2026) podes_lineage_2005_2025, partisi berjangkar 2005"),
                  (r_plus, "CW2+CAS", "CW2 + isian tautan CAS26 (aturan pra-registrasi: nama >= 0,6, kabupaten segaris)")):
    r = dict(r)
    r.update({"label": lab, "guard_sumber": "proksi podes_keys (dihitung di a02)", "nt_pass": g.at[k, "pass"],
              "nt_split_off": g.at[k, "split_off"], "nt_lumped": g.at[k, "lumped"]})
    r["lolos_guard"] = bool(r["nt_pass"] >= GUARD["pass"] and r["nt_split_off"] <= GUARD["split_off"]
                            and r["nt_lumped"] <= GUARD["lumped"])
    new.append(r)
EXT8 = pd.DataFrame(list(ROWS8.values())).merge(
    STAGE_A[["crosswalk", "label", "terpilih", "lolos_guard", "guard_sumber", "nt_pass", "nt_split_off", "nt_lumped"]],
    on="crosswalk", how="left")
EXT = pd.concat([EXT8, pd.DataFrame(new)], ignore_index=True)
EXT["terpilih_tahap_A"] = EXT.pop("terpilih").fillna(False).astype(bool)
EXT.insert(1, "basis", BASIS)
EXT["peringkat_tanpa_guard"] = EXT.atrisi_kumulatif.rank(method="min")
EXT.to_csv(TAB / f"A2_atrisi_crosswalk{SUF}.csv", index=False)
show = ["crosswalk", "lolos_guard", "nt_pass", "nt_split_off", "nt_lumped"] + [f"A_{t}" for t in LATER] + \
       ["atrisi_kumulatif", "atrisi_kumulatif_basis_tahapA", "n_base_tanpa_satuan", "n_satuan_base", "base_per_satuan", "share_base_sendiri",
        "maks_base_per_satuan", "C_2024"]
log.info("EXTENDED TABLE:\n" + EXT[show].round(5).to_string(index=False))

# per province for CAS26 and CW2
prow = []
for nm, obs in (("CW2", OBS_CW2), ("CAS26", OBS_CAS), ("CW2+CAS", OBS_PLUS)):
    o = obs.copy()
    o["prov"] = o.index.str[:2]
    for p, gg in o.groupby("prov"):
        ok = gg[[f"obs_{t}" for t in LATER]].astype(bool).all(axis=1)
        prow.append({"crosswalk": nm, "prov": p, "nama_prov": PROV2005.get(p, "?"), "n_base": len(gg),
                     "n_atrisi": int((~ok).sum()), "atrisi_kumulatif": float(1 - ok.mean())})
PROVT = pd.DataFrame(prow)
PROVT.to_csv(TAB / f"A2_atrisi_per_provinsi{SUF}.csv", index=False)
log.info("attrited base villages by 2005 province:\n"
         + PROVT.pivot(index="nama_prov", columns="crosswalk", values="n_atrisi").query("CW2 > 0 or CAS26 > 0").to_string())

# ---------------------------------------------------------------- step 4c: agreement of the two partitions
B = pd.DataFrame({"u": X_CW2[2005].reindex(BASE).values, "k": X_CAS[2005].reindex(BASE).values}, index=BASE)
both = B.dropna()
n_u, n_k = B.u.value_counts(), B.k.value_counts()
n_uk = both.groupby(["u", "k"]).size()
bb = both.join(n_uk.rename("n_uk"), on=["u", "k"])
bb["n_u"], bb["n_k"] = bb.u.map(n_u), bb.k.map(n_k)
bb["basis"] = np.select([(bb.n_uk == bb.n_u) & (bb.n_uk == bb.n_k), (bb.n_uk == bb.n_k) & (bb.n_u > bb.n_uk),
                         (bb.n_uk == bb.n_u) & (bb.n_k > bb.n_uk)],
                        ["sama", "CW2 lebih kasar (satuan CAS26 himpunan bagian)",
                         "CAS26 lebih kasar (satuan CW2 himpunan bagian)"], "bersilang")
# full membership over all PODES records of the seven waves
recs = []
for w in WAVES:
    idx = sorted(PODES[w])
    recs.append(pd.DataFrame({"wave": w, "code": idx, "u": X_CW2[w].reindex(idx).values, "k": X_CAS[w].reindex(idx).values}))
RECS = pd.concat(recs, ignore_index=True)
log.info(f"records in 7 waves: {len(RECS):,}; without CW2 unit {int(RECS.u.isna().sum()):,}; without CAS26 unit {int(RECS.k.isna().sum()):,}")
N_u, N_k = RECS.u.value_counts(), RECS.k.value_counts()
N_uk = RECS.dropna().groupby(["u", "k"]).size()
bb = bb.join(N_uk.rename("N_uk"), on=["u", "k"])
bb["N_u"], bb["N_k"] = bb.u.map(N_u), bb.k.map(N_k)
bb["penuh"] = np.select([(bb.N_uk == bb.N_u) & (bb.N_uk == bb.N_k), (bb.N_uk == bb.N_k) & (bb.N_u > bb.N_uk),
                         (bb.N_uk == bb.N_u) & (bb.N_k > bb.N_uk)],
                        ["sama", "satuan CW2 memuat rekaman tambahan", "satuan CAS26 memuat rekaman tambahan"],
                        "keduanya memuat rekaman yang tidak dimuat yang lain")
AG = pd.crosstab(bb.basis, bb.penuh, margins=True, margins_name="JUMLAH")
AG.to_csv(TAB / f"A2_kesesuaian_cw2_cas26{SUF}.csv")
log.info(f"AGREEMENT over {len(bb):,} base villages assigned by both (base not assigned by CAS26: {int(B.k.isna().sum())}):\n"
         + AG.to_string())
log.info(f"share same base co-membership {np.mean(bb.basis == 'sama'):.4%}; share identical full membership "
         f"{np.mean(bb.penuh == 'sama'):.4%}")
# attrition status among agreement classes; extra-record waves
bb["cw2_atrisi"] = ~oc2.all(axis=1).reindex(bb.index).values
bb["cas_atrisi"] = ~occ.all(axis=1).reindex(bb.index).values
log.info("agreement class (full membership) x attrited in CW2 / CAS26:\n"
         + bb.groupby("penuh")[["cw2_atrisi", "cas_atrisi"]].sum().to_string())
# units, not villages: CW2 multi-base units that CAS26 breaks up, and the reverse
cw2_multi = both[both.u.map(n_u) >= 2].groupby("u").k.nunique()
cas_multi = both[both.k.map(n_k) >= 2].groupby("k").u.nunique()
log.info(f"CW2 units with >= 2 base villages: {len(cw2_multi):,}; of which CAS26 puts the base members in >= 2 units: "
         f"{int((cw2_multi >= 2).sum()):,} (holding {int(n_u[cw2_multi[cw2_multi >= 2].index].sum()):,} base villages); "
         f"CAS26 units with >= 2 base villages: {len(cas_multi):,}; of which CW2 puts the members in >= 2 units: "
         f"{int((cas_multi >= 2).sum()):,} (holding {int(n_k[cas_multi[cas_multi >= 2].index].sum()):,} base villages)")
big = n_k.head(5)
log.info(f"largest CAS26 units (base villages): {big.values.tolist()}; largest CW2: {n_u.head(5).values.tolist()}")
# later-wave records: orphan in one, tied to a base unit in the other
bu_c, bu_k = set(B.u.dropna()), set(B.k.dropna())
orow = []
for w in LATER:
    d = RECS[RECS.wave == w]
    inb_c, inb_k = d.u.isin(bu_c), d.k.isin(bu_k)
    orow.append({"wave": w, "n_rekaman": len(d), "berbasis_di_keduanya": int((inb_c & inb_k).sum()),
                 "yatim_di_CW2_berbasis_di_CAS26": int((~inb_c & inb_k).sum()),
                 "  di_antaranya_tanpa_satuan_CW2": int((d.u.isna() & inb_k).sum()),
                 "berbasis_di_CW2_yatim_di_CAS26": int((inb_c & ~inb_k).sum()),
                 "yatim_di_keduanya": int((~inb_c & ~inb_k).sum())})
ORPH = pd.DataFrame(orow)
ORPH.to_csv(TAB / f"A2_rekaman_yatim{SUF}.csv", index=False)
log.info("later-wave records tied to a base lineage (C_t), CW2 vs CAS26:\n" + ORPH.to_string(index=False))
# orphan-in-CW2 records by province of the wave (2024)
d = RECS[(RECS.wave == 2024) & ~RECS.u.isin(bu_c) & RECS.k.isin(bu_k)]
log.info("2024 records orphan in CW2 but in a CAS26 base lineage, by 2024 province code: "
         + str(d.code.str[:2].value_counts().head(12).to_dict()))
# are those CAS26 parents the villages CW2 attrits, or retained ones (missed splits)?
par_att = set(B.k[B.index.isin(ATT.index)].dropna())
log.info(f"  of these {len(d):,}: CAS26 unit holds a CW2-attrited base village {int(d.k.isin(par_att).sum()):,}; "
         f"CW2 has no unit for the record {int(d.u.isna().sum()):,}")

# ---------------------------------------------------------------- step 5: author's manual links versus CW2
MAN = [("2005_2008", "id2005", 2005, "id2008_1", 2008), ("2008_2011", "id2008_1", 2008, "id2011_1", 2011),
       ("2011_2014", "id2011_1", 2011, "id2014", 2014), ("2014_2018", "id2014", 2014, "id2018", 2018),
       ("2021_2024", "id2021_1", 2021, "id2024_1", 2024)]
mrow, maud = [], []
for tag, ca, wa, cb, wb in MAN:
    m = pd.read_excel(CASS / f"crosswalks/manual_podes/manual_village_crosswalk_podes_{tag}.xlsx", dtype=str)
    n_all = len(m)
    m = m.dropna(subset=[ca, cb])
    m["a"], m["b"] = z10(m[ca]), z10(m[cb])
    m = m.drop_duplicates(["a", "b"])
    m["a_ada"], m["b_ada"] = m.a.isin(PODES[wa]), m.b.isin(PODES[wb])
    q = m[m.a_ada & m.b_ada].copy()
    q["ua"], q["ub"] = q.a.map(X_CW2[wa]), q.b.map(X_CW2[wb])
    q["ka"], q["kb"] = q.a.map(X_CAS[wa]), q.b.map(X_CAS[wb])
    q["cas_sama"] = q.ka.notna() & (q.ka == q.kb)
    q["cw2"] = np.select([q.ua.notna() & (q.ua == q.ub), q.ua.isna() & q.ub.isna(), q.ua.isna(), q.ub.isna()],
                         ["satuan sama", "keduanya tanpa satuan", "sisi awal tanpa satuan", "sisi akhir tanpa satuan"],
                         "satuan berbeda")
    q["sim"] = [name_sim(NAME[wa].get(x), NAME[wb].get(y)) for x, y in zip(q.a, q.b)]
    q["a_berbasis"], q["b_berbasis"] = q.ua.isin(bu_c), q.ub.isin(bu_c)
    q["kode_berubah"] = q.a != q.b
    q["pasangan"] = tag
    maud.append(q[["pasangan", "a", "b", "cw2", "cas_sama", "sim", "a_berbasis", "b_berbasis", "kode_berubah"]])
    mrow.append({"pasangan": tag, "baris_xlsx": n_all, "tautan_unik": len(m), "kedua_kode_ada_di_PODES_kita": len(q),
                 "CAS26_satuan_sama": int(q.cas_sama.sum()),
                 **{f"CW2_{k}": int(v) for k, v in q.cw2.value_counts().items()}})
MANT = pd.DataFrame(mrow).fillna(0)
MANT.to_csv(TAB / f"A2_tautan_manual_vs_cw2{SUF}.csv", index=False)
MAUD = pd.concat(maud, ignore_index=True)
MAUD.to_parquet(CLEAN / f"A2_tautan_manual_dengan_kode{SUF}.parquet", index=False, compression="zstd")
log.info("STEP 5 author's manual links scored against CW2:\n" + MANT.to_string(index=False))
miss = MAUD[(MAUD.cw2 != "satuan sama") & MAUD.cas_sama].copy()
miss["jenis"] = np.select(
    [(miss.cw2 == "satuan berbeda") & miss.a_berbasis & miss.b_berbasis,
     (miss.cw2 == "satuan berbeda") & miss.a_berbasis & ~miss.b_berbasis,
     (miss.cw2 == "satuan berbeda"),
     miss.cw2 == "sisi akhir tanpa satuan"],
    ["CW2: penerus dipasang ke satuan berbasis LAIN", "CW2: penerus jadi satuan yatim (tanpa desa basis)",
     "CW2: satuan berbeda, sisi awal bukan garis basis", "CW2: penerus tanpa satuan"], "CW2: sisi awal/keduanya tanpa satuan")
miss["nama"] = np.where(miss.sim >= SIM_MIN, "nama mirip >= 0,6", "nama berbeda (< 0,6 atau kosong)")
FIX1 = pd.crosstab([miss.pasangan, miss.jenis], miss.nama, margins=True, margins_name="JUMLAH")
FIX1.to_csv(TAB / f"A2_tautan_manual_terlewat_cw2{SUF}.csv")
log.info(f"manual links honoured by CAS26 but not by CW2: {len(miss):,}\n" + FIX1.to_string())
log.info("same, by type only:\n" + pd.crosstab(miss.jenis, miss.nama, margins=True).to_string())
log.info(f"manual links NOT honoured by CAS26 itself (both codes in our PODES): {int((~MAUD.cas_sama).sum())}; "
         f"of which CW2 has them in the same unit: {int(((~MAUD.cas_sama) & (MAUD.cw2 == 'satuan sama')).sum())}")

# ---------------------------------------------------------------- decision by the pre-set rules
gp = NT[(NT.uji == "2005->2024") & NT.kerangka.str.startswith("8")].set_index("crosswalk")
gain = r_cw2["atrisi_kumulatif"] - r_plus["atrisi_kumulatif"]
worse = {c: bool(gp.at["CW2+CAS", c] < gp.at["CW2", c] - 1e-12) if c == "pass" else bool(gp.at["CW2+CAS", c] > gp.at["CW2", c] + 1e-12)
         for c in ("pass", "split_off", "lumped")}
adopt_plus = (gain >= ADOPT_PP) and not any(worse.values())
log.info(f"DECISION a) CW2+CAS: gain in 1-R {gain * 100:.4f} pp (threshold 0.2 pp); guard metric worse than CW2 (proxy vs proxy): "
         f"{worse}; adopt = {adopt_plus}")
e = EXT.set_index("crosswalk")
elig = e[e.lolos_guard.astype(bool) & e.atrisi_kumulatif.notna() & (e.index != "CW2+CAS")].sort_values("atrisi_kumulatif")
best = elig.iloc[0]
tie = elig[elig.atrisi_kumulatif <= best.atrisi_kumulatif + TIE_PP].sort_values("nt_lumped")
winner9 = tie.index[0]
log.info(f"DECISION b) Stage A selection rule over 9 crosswalks: guard passed by {elig.index.tolist()}; "
         f"tie band {tie.index.tolist()}; winner {winner9}")
# like-for-like guard (both on the proxy) for transparency
log.info(f"guard like-for-like on the proxy: CW2 {gp.at['CW2', 'pass']:.4%}/{gp.at['CW2', 'split_off']:.4%}/{gp.at['CW2', 'lumped']:.4%}; "
         f"CAS26 {gp.at['CAS26', 'pass']:.4%}/{gp.at['CAS26', 'split_off']:.4%}/{gp.at['CAS26', 'lumped']:.4%}")

# ---------------------------------------------------------------- audit files (with codes; not shareable)
cw = pd.concat([pd.DataFrame({"wave": w, "code": s.index, "unit_id": s.values}) for w, s in X_CAS.items()], ignore_index=True)
cw["has_podes"] = [c in PODES[w] for w, c in zip(cw.wave, cw.code)]
cw["in_2005_unit"] = cw.unit_id.isin(bu_k)
cw.to_parquet(CLEAN / f"A2_crosswalk_cas26{SUF}.parquet", index=False, compression="zstd")
cwp = pd.concat([pd.DataFrame({"wave": w, "code": s.index, "unit_id": s.values}) for w, s in X_PLUS.items()], ignore_index=True)
cwp.to_parquet(CLEAN / f"A2_crosswalk_cw2_plus_cas{SUF}.parquet", index=False, compression="zstd")
aud = pd.DataFrame(index=pd.Index(BASE, name="code"))
for nm, obs in (("CW2", OBS_CW2), ("CAS26", OBS_CAS), ("CW2+CAS", OBS_PLUS)):
    aud[f"{nm}_unit"] = obs.unit
    for t in LATER:
        aud[f"{nm}_obs_{t}"] = obs[f"obs_{t}"].astype(float)
aud = aud.join(bb[["basis", "penuh"]].rename(columns={"basis": "sesuai_basis", "penuh": "sesuai_penuh"}))
aud = aud.join(ATT[["sebab", "cas_amati_semua_gel_hilang", "plus_dipulihkan"]])
aud.reset_index().to_parquet(CLEAN / f"A2_cassidy2026_dengan_kode{SUF}.parquet", index=False, compression="zstd")
CAND.to_parquet(CLEAN / f"A2_isi_tautan_dengan_kode{SUF}.parquet", index=False, compression="zstd")
log.info(f"audit files written: A2_crosswalk_cas26.parquet sha256 {sha256(CLEAN / f'A2_crosswalk_cas26{SUF}.parquet')}; "
         f"A2_crosswalk_cw2_plus_cas.parquet sha256 {sha256(CLEAN / f'A2_crosswalk_cw2_plus_cas{SUF}.parquet')}")

if BASIS == "mutakhir" and (adopt_plus or winner9 != "CW2"):
    which = "CW2+CAS" if adopt_plus else winner9
    pth = CLEAN / (f"A2_crosswalk_cw2_plus_cas{SUF}.parquet" if adopt_plus else f"A2_crosswalk_cas26{SUF}.parquet")
    rr = r_plus if adopt_plus else r_cas
    with open(CLEAN / "CROSSWALK_USULAN_v3.txt", "w") as f:
        f.write(f"{pth}  sha256={sha256(pth)}  crosswalk={which}  atrisi_kumulatif={rr['atrisi_kumulatif']:.6f}  "
                f"status=USULAN untuk versi berikutnya (eksploratif; tidak menggantikan CW2 di estimand utama PAP v2)\n")
    log.info(f"proposed crosswalk written: {which} -> {pth}")
elif BASIS == "mutakhir":
    log.info("no new crosswalk adopted: CW2 stays; CROSSWALK_USULAN_v3.txt not written")
else:
    log.info("continuity run on the Stage A basis: the decision is taken on the updated basis; nothing written to CROSSWALK_USULAN_v3.txt")
log.info("# done")
