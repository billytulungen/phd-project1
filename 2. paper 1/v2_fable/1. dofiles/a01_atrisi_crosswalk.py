"""
a01_atrisi_crosswalk.py  (v2_fable, Stage A)
--------------------------------------------
Panel-attrition tournament of every existing village crosswalk on one common definition,
and selection of the crosswalk with the lowest cumulative attrition subject to a pre-set
quality guard (name test pass >= 98.0%, split_off <= 1.0%, lumped <= 3.0%).

Input (read-only, outside v2_fable):
  4. cleandata/podes_desa_gelombang.parquet         (code, wave only)  -> "has PODES record"
  4. cleandata/podes_keys.parquet                   (code, wave, name)  -> names for the name-test proxy
  crosswalks CW2, IND03, B12 (4. cleandata/), P14, C13, A3, S1, CAS (00. input/hulu_crosswalk_beku/)
  quality_reports/qa/crosswalk_penerimaan_arsip/12_cw2_acceptance.csv  (archived name test, 6 crosswalks)
Output (v2_fable only):
  5. output/tables/A_atrisi_crosswalk.csv, A_atrisi_per_provinsi.csv, A_cocok_kode.csv,
                   A_uji_nama_proxy.csv, A_sisa_atrisi_pemenang.csv
  4. cleandata/A_atrisi_desa_dengan_kode.parquet   (audit file with village codes; not shareable)
  4. cleandata/CROSSWALK_TERPILIH.txt
  2. log/a01_atrisi_crosswalk.log

Pre-specified definitions (fixed before any number was computed; see quality_reports/A_atrisi_crosswalk.md):
  base   = villages with a PODES 2005 record (common to every crosswalk; Papua villages not enumerated in
           2005 are therefore outside the base by construction)
  A_t    = share of base villages whose unit holds NO village with a PODES record in wave t
           (unassigned base villages count as attrited)
  R      = share of base villages whose unit holds a PODES record in ALL six later waves; 1 - R = PRIMARY
  C_t    = share of wave-t PODES villages mapped to a unit that holds >= 1 base village
  resolution = base villages per unit, share of base villages alone in their unit, number of units
Outcome-blind: only code, wave and name columns are read. No PODES content item is loaded.
"""
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a00_util import (CLEAN, CLEAN_OLD, HULU, LATER, NIAS_KAB2005, P, PROV2005, QA_ARSIP, TAB, WAVES,
                      get_log, norm_name, sha256, z10)

log = get_log("a01_atrisi_crosswalk")
log.info(f"python {sys.version.split()[0]} pandas {pd.__version__}")
GUARD = {"pass": 0.980, "split_off": 0.010, "lumped": 0.030}   # from the task; fixed
TIE_PP = 0.001                                                   # 0.10 pp tie band
PROV_SHARE_MIN = 0.01                                            # as in 12_cw2_acceptance.py
INDEPENDENT = ["P14", "C13", "A3", "S1", "CAS"]                  # crosswalks not built from CW2's own chain

# ---------------------------------------------------------------- PODES records (code, wave only)
pg = pd.read_parquet(CLEAN_OLD / "podes_desa_gelombang.parquet", columns=["code", "wave"])
pg["code"] = z10(pg.code)
assert pg.code.str.len().eq(10).all()
PODES = {int(w): set(g.code) for w, g in pg.groupby("wave")}
for w in WAVES:
    log.info(f"PODES {w}: {len(PODES[w]):,} village records")
BASE = sorted(PODES[2005])
log.info(f"base population = PODES 2005 records: {len(BASE):,}")
del pg


# ---------------------------------------------------------------- loaders: wave -> Series(code -> unit)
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
    log.info(f"IND03 versi values: {c.versi.unique().tolist()}; rows {len(c):,}; waves {sorted(c.wave.unique())}")
    c = c[c.versi == "induk2003"]
    n_kp = int(c.keluar_papua05.sum())
    c["unit_id"] = c.unit_id.where(~c.keluar_papua05)   # same treatment as 01j gives CW2
    log.info(f"IND03: keluar_papua05 rows set to no unit: {n_kp:,} (mirrors 01j treatment of CW2)")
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
    dup = int(c.duplicated(["year", "kode_desa_wave"]).sum())
    log.info(f"C13: duplicate (year, code) rows dropped after sorting baris_dta: {dup}")
    return {int(w): ser(g, "kode_desa_wave", "lineage_id") for w, g in c.groupby("year")}


def load_a3():
    c = pd.read_csv(HULU / "2. paper 1/4. cleandata/crosswalk_trace2005_a3.csv", dtype=str,
                    usecols=["wave", "id_raw", "unit_id2005"])
    short = int((c.id_raw.str.len() < 10).sum())
    log.info(f"A3: id_raw shorter than 10 digits, zero-padded: {short}")
    c["wave"] = c.wave.astype(int)
    return {int(w): ser(g, "id_raw", "unit_id2005") for w, g in c.groupby("wave")}


def load_s1():
    c = pd.read_csv(HULU / "2. paper 1/4. cleandata/chain_crosswalk_to_2005.csv", dtype=str,
                    usecols=["wave_id", "id_parent_2005", "year_podes"])
    c["year_podes"] = c.year_podes.astype(int)
    return {int(w): ser(g, "wave_id", "id_parent_2005") for w, g in c.groupby("year_podes")}


def load_cas():
    """Cassidy (2025) chain reproduced in project 14: rows of cassidy_links_ids.dta are lineages; zz_rec_w
    indexes the row of the wave-w work file, whose prov/region/kec/desa ids give the 10-digit code.
    Rows sharing a code in any wave are joined (union-find), as in 01h_isi_celah.py / 01k_sumber.py."""
    cas = HULU / "14. gempa konflik/3. temp/cassidy_repro"
    cw = [2005, 2008, 2011, 2014]
    cl = pd.read_stata(cas / "cassidy_links_ids.dta", columns=[f"zz_rec_{w}" for w in cw],
                       convert_categoricals=False)
    log.info(f"CAS: link rows {len(cl):,}")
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
        log.info(f"CAS {w}: work-file rows {len(d):,}, link rows with a code {len(crow[w]):,}, "
                 f"distinct codes {crow[w].code.nunique():,}")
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
LABEL = {"CW2": "CW2 (dipakai naskah beku; induk 2005, isi celah + mutu Kemendagri)",
         "IND03": "CW2 versi induk 2003 (01i)", "B12": "B12 (proyek 12 sebelum isi celah)",
         "P14": "P14 (proyek 14 panel_units)", "C13": "C13 (proyek 13 lineage)",
         "A3": "A3 (rantai lama Paper 1)", "S1": "S1 (rantai SILASTIK ke 2005)",
         "CAS": "Cassidy repro (hanya 2005-2014)"}


# ---------------------------------------------------------------- scoring
def score(name, X):
    """Pre-specified metrics for crosswalk X (dict wave -> Series code->unit)."""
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
        # unit-weighted retention: base units (>= 1 base village) with a record in every later wave
        ug = oc.groupby(u05.values).all().all(axis=1)
        r["R_tertimbang_satuan"] = float(ug.mean())
    else:
        r["R"] = np.nan
        r["atrisi_kumulatif"] = np.nan
        r["R_tertimbang_satuan"] = np.nan
    r["R_parsial_gelombang_tersedia"] = float(oc.all(axis=1).mean())
    sz = u05.value_counts()
    r["n_satuan_base"] = int(len(sz))
    r["base_per_satuan"] = float(assigned.sum() / len(sz))
    r["share_base_sendiri"] = float((u05.map(sz) == 1)[assigned].mean())
    r["share_base_berbagi_satuan"] = 1 - r["share_base_sendiri"]
    r["maks_base_per_satuan"] = int(sz.max())
    return r, obs


def code_match(name, X):
    rows = []
    for t in WAVES:
        if t not in X:
            continue
        xt = X[t]
        pidx = pd.Index(sorted(PODES[t]))
        rows.append({"crosswalk": name, "wave": t, "n_kode_crosswalk": len(xt), "n_kode_podes": len(pidx),
                     "share_kode_crosswalk_di_podes": float(xt.index.isin(pidx).mean()),
                     "share_kode_podes_di_crosswalk": float(pidx.isin(xt.index).mean()),
                     "panjang_kode_10": float((pd.Series(xt.index).str.len() == 10).mean())})
    return rows


# ---------------------------------------------------------------- run the tournament
rows, match_rows, OBS, KEEP = [], [], {}, {}
for name, loader in LOADERS.items():
    t0 = time.time()
    X = loader()
    log.info(f"{name}: waves {sorted(X)}; codes per wave " + ", ".join(f"{w}:{len(s):,}" for w, s in X.items()))
    match_rows += code_match(name, X)
    r, obs = score(name, X)
    rows.append(r)
    OBS[name] = obs
    KEEP[name] = {w: X[w] for w in (2005, 2014, 2024) if w in X}   # for the name-test proxy only
    del X
    log.info(f"{name}: A_t " + " ".join(f"{t}={r[f'A_{t}']:.4f}" if pd.notna(r[f"A_{t}"]) else f"{t}=NA"
                                       for t in LATER)
             + f" | 1-R={r['atrisi_kumulatif']:.4f}" if pd.notna(r["atrisi_kumulatif"]) else f"{name}: 1-R=NA")
    log.info(f"{name}: unassigned base {r['n_base_tanpa_satuan']:,}; units {r['n_satuan_base']:,}; "
             f"base/unit {r['base_per_satuan']:.3f}; alone {r['share_base_sendiri']:.4f}; {time.time() - t0:.0f} s")

MATCH = pd.DataFrame(match_rows)
MATCH.to_csv(TAB / "A_cocok_kode.csv", index=False)
log.info("code match (share of crosswalk codes found in PODES / share of PODES codes found in crosswalk):\n"
         + MATCH.to_string(index=False))
RES = pd.DataFrame(rows)

# ---------------------------------------------------------------- name-test proxy (same recipe as 12_cw2_acceptance)
# frames: podes_keys names (IDs and names only). The archived test used project 14's MFD frame_2005/2024, which is
# not on disk; this proxy is scored for every crosswalk so that its agreement with the archive can be checked.
pk = pd.read_parquet(CLEAN_OLD / "podes_keys.parquet", columns=["code", "wave", "name"])
pk["code"] = z10(pk.code)
FR = {}
for w in (2005, 2014, 2024):
    f = pk[pk.wave == w].drop_duplicates("code")[["code", "name"]].copy()
    f["prov"] = f.code.str[:2]
    f["name_norm"] = f.name.map(norm_name)
    FR[w] = f.reset_index(drop=True)
    log.info(f"name-test frame {w}: {len(f):,} villages")
del pk


def prov_groups(end):
    """Union over crosswalks of end-wave provinces receiving >= 1% of a 2005 province's linked villages."""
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
    log.info(f"province map 2005 -> {end} (union): "
             + "; ".join(f"{p}->{sorted(q)}" for p, q in sorted(pmap.items()) if q != {p}))
    return g05, ge


def name_test(end):
    F05, FE = FR[2005].copy(), FR[end].copy()
    F05["grp"], FE["grp"] = prov_groups(end)
    F05["n05"] = F05.groupby(["grp", "name_norm"]).code.transform("size")
    FE["n_e"] = FE.groupby(["grp", "name_norm"]).code.transform("size")
    a = F05[(F05.n05 == 1) & F05.name_norm.str.len().gt(2)]
    b = FE[FE.n_e == 1][["grp", "name_norm", "code"]].rename(columns={"code": "twin"})
    T = a.merge(b, on=["grp", "name_norm"])
    log.info(f"name-test proxy 2005->{end}: {len(T):,} test villages (code changed: {int((T.code != T.twin).sum()):,})")
    out = []
    for k, v in KEEP.items():
        if end not in v:
            continue
        t = T.assign(ua=T.code.map(v[2005]), ub=T.twin.map(v[end]))
        t["res"] = "no_unit_2005"
        t.loc[t.ua.notna() & t.ub.isna(), "res"] = "twin_no_unit"
        t.loc[t.ua.notna() & t.ub.notna() & (t.ua != t.ub), "res"] = "split_off"
        t.loc[t.ua.notna() & (t.ua == t.ub), "res"] = "pass"
        nT = t[t.res == "pass"].groupby("ua").code.size()
        t["lumped"] = (t.res == "pass") & (t.ua.map(nT) > 1)
        vc = t.res.value_counts(normalize=True)
        out.append({"crosswalk": k, "uji": f"2005->{end}", "n": len(t),
                    "pass": float(vc.get("pass", 0)), "split_off": float(vc.get("split_off", 0)),
                    "twin_no_unit": float(vc.get("twin_no_unit", 0)), "no_unit_2005": float(vc.get("no_unit_2005", 0)),
                    "lumped": float(t.lumped.mean())})
    return pd.DataFrame(out)


NT = pd.concat([name_test(2024), name_test(2014)], ignore_index=True)
ARS = pd.read_csv(QA_ARSIP / "12_cw2_acceptance.csv")
ARS = ARS.set_index("crosswalk")[["nt_all_pass", "nt_all_split_off", "nt_all_lumped", "nt_all_n"]]
NT = NT.merge(ARS.rename(columns={"nt_all_pass": "arsip_pass", "nt_all_split_off": "arsip_split_off",
                                   "nt_all_lumped": "arsip_lumped", "nt_all_n": "arsip_n"}),
              left_on="crosswalk", right_index=True, how="left")
for c in ("pass", "split_off", "lumped"):
    NT[f"selisih_{c}_pp"] = (NT[c] - NT[f"arsip_{c}"]) * 100
NT.to_csv(TAB / "A_uji_nama_proxy.csv", index=False)
log.info("name-test proxy vs archive:\n" + NT.round(4).to_string(index=False))

# ---------------------------------------------------------------- guard and selection
g24 = NT[NT.uji == "2005->2024"].set_index("crosswalk")
RES["guard_sumber"] = np.where(RES.crosswalk.isin(ARS.index), "arsip 12_cw2_acceptance (46.669 desa)",
                               np.where(RES.crosswalk.isin(g24.index), "proksi podes_keys (dihitung di sini)",
                                        "tidak dapat dinilai (tanpa gelombang 2024)"))
for c, a in (("nt_pass", "nt_all_pass"), ("nt_split_off", "nt_all_split_off"), ("nt_lumped", "nt_all_lumped")):
    RES[c] = RES.crosswalk.map(ARS[a])
    miss = RES[c].isna() & RES.crosswalk.isin(g24.index)
    RES.loc[miss, c] = RES.loc[miss, "crosswalk"].map(g24[c.replace("nt_", "")])
RES["lolos_guard"] = ((RES.nt_pass >= GUARD["pass"]) & (RES.nt_split_off <= GUARD["split_off"])
                      & (RES.nt_lumped <= GUARD["lumped"])).fillna(False)
RES["R_terhitung"] = RES.atrisi_kumulatif.notna()
RES["peringkat_tanpa_guard"] = RES.atrisi_kumulatif.rank(method="min")
elig = RES[RES.lolos_guard & RES.R_terhitung].sort_values(["atrisi_kumulatif", "nt_lumped"])
flag = ""
if len(elig):
    best = elig.iloc[0]
    tie = elig[elig.atrisi_kumulatif <= best.atrisi_kumulatif + TIE_PP].sort_values("nt_lumped")
    winner = tie.iloc[0].crosswalk
    log.info(f"guard passed by: {elig.crosswalk.tolist()}; tie band: {tie.crosswalk.tolist()}; winner {winner}")
else:
    best = RES[RES.R_terhitung].sort_values("atrisi_kumulatif").iloc[0]
    winner = best.crosswalk
    flag = "TIDAK ADA CROSSWALK YANG LOLOS GUARD; pemenang dipilih hanya dari atrisi terendah"
    log.warning(flag)
RES["terpilih"] = RES.crosswalk == winner
RES["label"] = RES.crosswalk.map(LABEL)
col = (["crosswalk", "label", "terpilih", "lolos_guard", "guard_sumber", "nt_pass", "nt_split_off", "nt_lumped",
        "n_base", "n_base_tanpa_satuan", "share_base_tanpa_satuan"]
       + [f"A_{t}" for t in LATER] + [f"n_atrisi_{t}" for t in LATER] + ["R", "atrisi_kumulatif",
       "R_tertimbang_satuan", "R_parsial_gelombang_tersedia", "gelombang_tersedia", "peringkat_tanpa_guard"]
       + [f"C_{t}" for t in LATER] + ["n_satuan_base", "base_per_satuan", "share_base_sendiri",
       "share_base_berbagi_satuan", "maks_base_per_satuan"])
RES = RES[col]
RES.to_csv(TAB / "A_atrisi_crosswalk.csv", index=False)
pd.set_option("display.width", 250)
log.info("RESULTS:\n" + RES.drop(columns=["label", "guard_sumber"]).round(4).to_string(index=False))

# ---------------------------------------------------------------- per province (2005 province of the base village)
prov_rows = []
for name, obs in OBS.items():
    o = obs.copy()
    o["prov"] = o.index.str[:2]
    avail = [t for t in LATER if o[f"obs_{t}"].notna().any()]
    for p, g in o.groupby("prov"):
        row = {"crosswalk": name, "prov": p, "nama_prov": PROV2005.get(p, "?"), "n_base": len(g),
               "share_tanpa_satuan": float(g.unit.isna().mean())}
        for t in LATER:
            row[f"A_{t}"] = float(1 - g[f"obs_{t}"].astype(float).mean()) if t in avail else np.nan
        row["R"] = float(g[[f"obs_{t}" for t in LATER]].astype(bool).all(axis=1).mean()) if len(avail) == 6 else np.nan
        row["atrisi_kumulatif"] = 1 - row["R"] if len(avail) == 6 else np.nan
        prov_rows.append(row)
PROV = pd.DataFrame(prov_rows)
PROV.to_csv(TAB / "A_atrisi_per_provinsi.csv", index=False)
log.info(f"per-province table: {len(PROV)} rows, {PROV.prov.nunique()} provinces (2005 codes)")

# ---------------------------------------------------------------- residual attrition of the winner (aggregates)
W = OBS[winner].copy()
oc = W[[f"obs_{t}" for t in LATER]].astype(bool)
W["atrisi_any"] = ~oc.all(axis=1)
W["prov"] = W.index.str[:2]
W["kab"] = W.index.str[:4]
W["nias"] = W.kab.isin(NIAS_KAB2005)
miss = [[t for t in LATER if not oc.at[c, f"obs_{t}"]] for c in W.index]
W["gelombang_hilang"] = ["+".join(map(str, m)) for m in miss]


def pattern(m):
    if not m:
        return "tidak atrisi"
    if m == [2011]:
        return "hanya 2011"
    if m == LATER[LATER.index(m[0]):]:
        return f"permanen sejak {m[0]}"
    if len(m) == 1:
        return "satu gelombang (bukan 2011)"
    return "beberapa gelombang, tidak permanen"


W["pola"] = [pattern(m) for m in miss]
# does the base village's own code still exist in the missing wave (a link was possible)?
W["kode_sendiri_ada_di_gelombang_hilang"] = [any(c in PODES[t] for t in m) if m else False for c, m in zip(W.index, miss)]
# rescue by independent crosswalks: for each attrited (village, wave), how many independent crosswalks observe it
resc = {}
for k in INDEPENDENT:
    ok = OBS[k]
    for t in LATER:
        if ok[f"obs_{t}"].notna().any():
            resc[(k, t)] = ok[f"obs_{t}"].astype(bool)
W["n_cw_independen_menyelamatkan_semua_gelombang"] = 0
for c in W.index[W.atrisi_any]:
    m = miss[W.index.get_loc(c)]
    n = 0
    for k in INDEPENDENT:
        if all((k, t) in resc and resc[(k, t)].at[c] for t in m):
            n += 1
    W.at[c, "n_cw_independen_menyelamatkan_semua_gelombang"] = n
A = W[W.atrisi_any]
log.info(f"{winner}: base villages attrited in >= 1 wave: {len(A):,} ({len(A) / len(W):.4%})")
sisa = []
sisa.append(pd.DataFrame({"dimensi": "pola", "kategori": A.pola.value_counts().index,
                          "n": A.pola.value_counts().values}))
sisa.append(pd.DataFrame({"dimensi": "provinsi", "kategori": A.prov.map(PROV2005).value_counts().index,
                          "n": A.prov.map(PROV2005).value_counts().values}))
sisa.append(pd.DataFrame({"dimensi": "nias", "kategori": A.nias.map({True: "Nias (1204/1214)", False: "bukan Nias"}).value_counts().index,
                          "n": A.nias.map({True: "Nias (1204/1214)", False: "bukan Nias"}).value_counts().values}))
sisa.append(pd.DataFrame({"dimensi": "kode_sendiri_masih_ada", "kategori": A.kode_sendiri_ada_di_gelombang_hilang.map({True: "ya", False: "tidak"}).value_counts().index,
                          "n": A.kode_sendiri_ada_di_gelombang_hilang.map({True: "ya", False: "tidak"}).value_counts().values}))
vc = A.n_cw_independen_menyelamatkan_semua_gelombang.value_counts().sort_index()
sisa.append(pd.DataFrame({"dimensi": "n_crosswalk_independen_yang_mengamati_desa_di_semua_gelombang_hilang",
                          "kategori": vc.index.astype(str), "n": vc.values}))
sisa.append(pd.DataFrame({"dimensi": "tanpa_satuan", "kategori": ["unit kosong"], "n": [int(A.unit.isna().sum())]}))
SISA = pd.concat(sisa, ignore_index=True)
SISA["share_dari_atrisi"] = SISA.n / len(A)
SISA["crosswalk"] = winner
SISA.to_csv(TAB / "A_sisa_atrisi_pemenang.csv", index=False)
log.info("residual attrition of the winner:\n" + SISA.to_string(index=False))
# cross-tab pattern x province for the main causes (aggregate counts only)
ct = pd.crosstab(A.prov.map(PROV2005), A.pola)
log.info("winner attrition, province x pattern:\n" + ct.to_string())
ct.to_csv(TAB / "A_sisa_atrisi_pemenang_prov_x_pola.csv")

# ---------------------------------------------------------------- audit file with codes (not shareable)
aud = pd.DataFrame(index=pd.Index(BASE, name="code"))
aud["prov"] = aud.index.str[:2]
for name, obs in OBS.items():
    aud[f"{name}_unit"] = obs.unit
    for t in LATER:
        aud[f"{name}_obs_{t}"] = obs[f"obs_{t}"].astype(float)   # 1/0, NaN = wave not covered
aud = aud.join(W[["pola", "gelombang_hilang", "n_cw_independen_menyelamatkan_semua_gelombang"]]
               .rename(columns={"pola": f"{winner}_pola", "gelombang_hilang": f"{winner}_gelombang_hilang",
                                "n_cw_independen_menyelamatkan_semua_gelombang": f"{winner}_n_cw_independen"}))
aud.reset_index().to_parquet(CLEAN / "A_atrisi_desa_dengan_kode.parquet", index=False, compression="zstd")
log.info(f"audit file: {CLEAN / 'A_atrisi_desa_dengan_kode.parquet'} ({len(aud):,} rows x {aud.shape[1]} cols)")

# ---------------------------------------------------------------- chosen crosswalk
PATHS = {"CW2": CLEAN_OLD / "crosswalk_unit_induk2005.parquet", "IND03": CLEAN_OLD / "crosswalk_induk2003.parquet",
         "B12": CLEAN_OLD / "crosswalk_unit.parquet",
         "P14": HULU / "14. gempa konflik/4. cleandata/03_crosswalk/panel_units.parquet",
         "C13": HULU / "13. gempa konflik/4. cleandata/lineage.parquet",
         "A3": HULU / "2. paper 1/4. cleandata/crosswalk_trace2005_a3.csv",
         "S1": HULU / "2. paper 1/4. cleandata/chain_crosswalk_to_2005.csv",
         "CAS": HULU / "14. gempa konflik/3. temp/cassidy_repro/cassidy_links_ids.dta"}
wp = PATHS[winner]
h = sha256(wp)
with open(CLEAN / "CROSSWALK_TERPILIH.txt", "w") as f:
    f.write(f"{wp}  sha256={h}  crosswalk={winner}  atrisi_kumulatif={RES.set_index('crosswalk').at[winner, 'atrisi_kumulatif']:.6f}"
            + (f"  PERINGATAN: {flag}" if flag else "") + "\n")
log.info(f"chosen: {winner} -> {wp} sha256 {h}" + (f" | {flag}" if flag else ""))
log.info("# done")
