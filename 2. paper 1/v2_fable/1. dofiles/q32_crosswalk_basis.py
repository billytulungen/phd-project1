"""
q32_crosswalk_basis.py  (v2_fable; deviation D151, logged BEFORE this code; OUTCOME-BLIND: codes, waves, hazard, exposure)
----------------------
Village units for four base years, each with its 2011 member villages (for exposure, PU 2010 population, district):
  2005: crosswalk_cassidy_v3 unit_id (2005-anchored), waves 2005-2024;
  2011: q01_crosswalk_2011 unit11_id, waves 2011-2024;
  2014 / 2018: connected components of the Cassidy lineage restricted to waves >= base (partition() copied from
        q01_crosswalk_2011.py with the wave list cut); 2011 member villages = id_podes2011 on the component's lineage rows
        (read only for mapping, never for linking).
Exposure per unit-wave = q06 area-weighted mean of the q31 village stocks over the 2011 member villages (equal weights if
any member lacks an area). Approximation for base 2014/2018: post-2011 split villages inherit their 2011 parent's ShakeMap.
PU 2010 v2 population = q12b majority rule (>= half of classified 2011 members with class lower bound >= threshold).
Prov / kab / kec = mode of the 2011 member codes (2011 boundaries).
Checks: base 2011 exposure = q17; base 2011 PU flags = q12b_hazard_pu2010_satuan; bases 2014/2018 every record in one unit.
Output: 4. cleandata/q32_crosswalk_basis.parquet, q32_satuan_basis.parquet, q32_paparan_basis.parquet; 5. output/tables/q32_*.csv
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q32_crosswalk_basis.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
log = K.get_log("q32_crosswalk_basis")
log.info("# q32 started (D151)")
CEK = []
ALLW = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
LO = {1: 0.00, 2: 0.05, 3: 0.10, 4: 0.15, 5: 0.20, 6: 0.25, 7: 0.30, 8: 0.40, 9: 0.50, 10: 0.60}   # q12b LEG lower bounds


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def z10(s: pd.Series) -> pd.Series:
    s = s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    s = s.where(~s.isin(["", "nan", "None", "NaN", "<NA>"]), "")
    return s.where(s == "", s.str.zfill(10))


CW = pd.read_parquet(K.CROSSWALK, columns=["wave", "code", "unit_id", "has_podes"])
CW["code"] = z10(CW.code)
PODES = {w: set(CW.loc[(CW.wave == w) & CW.has_podes, "code"]) for w in ALLW}
log.info("records per wave (has_podes): " + str({w: len(PODES[w]) for w in ALLW}))
LINF = K.V2 / "v3_kerja/cassidy_run/work/podes_05_25.dta"
LC = [f"id_podes{w}" for w in [2011, 2014, 2018, 2021, 2024]]
LIN = pd.read_stata(LINF, columns=LC, convert_categoricals=False)
for c in LC:
    LIN[c] = z10(LIN[c].map(lambda v: "" if pd.isna(v) else str(int(v))))


def partition(W):
    """q01 partition() with wave list W, restrict_to_ours = True; also returns row components."""
    n = len(LIN)
    ri, ci, recs = [], [], []
    off = n
    for w in W:
        c = LIN[f"id_podes{w}"]
        m = (c != "") & c.isin(PODES[w])
        codes, inv = np.unique(c[m].values, return_inverse=True)
        ri.append(np.flatnonzero(m.values))
        ci.append(off + inv)
        extra = np.array(sorted(PODES[w] - set(codes)), dtype=object)
        recs.append((w, np.concatenate([codes.astype(object), extra]), off))
        off += len(codes) + len(extra)
    ri, ci = np.concatenate(ri), np.concatenate(ci)
    g = coo_matrix((np.ones(len(ri), dtype=np.int8), (ri, ci)), shape=(off, off))
    _, lab = connected_components(g, directed=False)
    M = pd.concat([pd.DataFrame({"wave": w, "code": codes.astype(str), "comp": lab[o:o + len(codes)]}) for w, codes, o in recs],
                  ignore_index=True)
    return M, lab[:n]


XW = []        # basis, wave, code, unit_id
MEM = []       # basis, unit_id, code2011 (2011 member villages)
# base 2005
c05 = CW[CW.has_podes].copy()
XW.append(c05.assign(basis=2005)[["basis", "wave", "code", "unit_id"]])
MEM.append(c05[c05.wave == 2011].assign(basis=2005)[["basis", "unit_id", "code"]].rename(columns={"code": "code2011"}))
# base 2011
q01 = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
q01 = q01[q01.has_podes.astype(bool)].rename(columns={"unit11_id": "unit_id"})
q01["code"] = z10(q01.code)
XW.append(q01.assign(basis=2011)[["basis", "wave", "code", "unit_id"]])
MEM.append(q01[q01.wave == 2011].assign(basis=2011)[["basis", "unit_id", "code"]].rename(columns={"code": "code2011"}))
# bases 2014, 2018
for b in (2014, 2018):
    W = [w for w in ALLW if w >= b]
    M, rowlab = partition(W)
    M = M[[c in PODES[w] for w, c in zip(M.wave, M.code)]]
    cek(f"C2a base {b}: every record in exactly one unit", f"dup {int(M.duplicated(['wave', 'code']).sum())}",
        not M.duplicated(["wave", "code"]).any())
    for w in W:
        cek(f"C2b base {b} wave {w}: records = has_podes", f"{int((M.wave == w).sum()):,} vs {len(PODES[w]):,}",
            int((M.wave == w).sum()) == len(PODES[w]))
    first = M[M.wave == b].groupby("comp").code.min()
    firstany = M.assign(k=M.wave.astype(str) + M.code).groupby("comp").k.min()
    order = pd.DataFrame({"comp": firstany.index, "kb": first.reindex(firstany.index).values, "kany": firstany.values})
    order = order.assign(hasb=order.kb.notna()).sort_values(["hasb", "kb", "kany"], ascending=[False, True, True]).reset_index(drop=True)
    order["unit_id"] = [f"B{str(b)[2:]}_" + str(i + 1).zfill(6) for i in range(len(order))]
    M = M.merge(order[["comp", "unit_id"]], on="comp", how="left", validate="m:1")
    XW.append(M.assign(basis=b)[["basis", "wave", "code", "unit_id"]])
    # 2011 members via lineage rows of the component
    r11 = LIN["id_podes2011"]
    ok = (r11 != "") & r11.isin(PODES[2011])
    rm = pd.DataFrame({"comp": rowlab[ok.values], "code2011": r11[ok].values}).drop_duplicates()
    rm = rm.merge(order[["comp", "unit_id"]], on="comp", how="inner")
    MEM.append(rm.assign(basis=b)[["basis", "unit_id", "code2011"]])
    sz = M.groupby("unit_id").size()
    log.info(f"base {b}: units {M.unit_id.nunique():,}; largest unit {int(sz.max())} records; "
             f"units with >= 1 2011 member {rm.unit_id.nunique():,}")
XW = pd.concat(XW, ignore_index=True)
MEM = pd.concat(MEM, ignore_index=True).drop_duplicates()
MEM["code2011"] = MEM.code2011.astype(str)

# ═════ unit attributes ════════════════════════════════════════════════════════════════════════════════════════
AT = pd.read_parquet(CLEAN / "q03_atribut_desa_2011.parquet", columns=["code2011", "area_km2", "lon"]).astype({"code2011": str})
HZ = pd.read_parquet(CLEAN / "q12b_hazard_pu2010_desa.parquet", columns=["code2011", "hz2_kelas"]).astype({"code2011": str})
mm = MEM.merge(AT, on="code2011", how="left").merge(HZ, on="code2011", how="left")
mm["lo"] = mm.hz2_kelas.map(LO)
g = mm.groupby(["basis", "unit_id"])
SATB = pd.DataFrame({"n_m2011": g.size(), "located": g.apply(lambda d: bool((d.area_km2.notna() | d.lon.notna()).any()))})
cl = mm.dropna(subset=["lo"]).groupby(["basis", "unit_id"])
nk = cl.size()
for t, nm in ((0.40, "pu040"), (0.25, "pu025")):
    SATB[nm] = ((cl.lo.apply(lambda s, t=t: (s >= t - 1e-9).sum()) >= nk / 2).reindex(SATB.index).fillna(False))
mode = lambda s: s.value_counts().index[0]  # noqa: E731
for nm, ln in (("prov", 2), ("kab", 4), ("kec", 7)):
    SATB[nm] = g.code2011.agg(lambda s, ln=ln: mode(s.str[:ln]))
obs = XW.groupby(["basis", "unit_id"]).wave.apply(set)
SATB["balanced"] = [obs.get((b, u), set()) >= {w for w in ALLW if w >= b} for b, u in SATB.index]
SATB = SATB.reset_index()

# exposure
VG = pd.read_parquet(CLEAN / "q31_paparan_desa_sm.parquet", columns=["code2011", "wave", "G_PGA_SM", "G_MMI_SM"])
w_ = mm[["basis", "unit_id", "code2011", "area_km2"]].copy()
w_["w"] = w_.area_km2 / w_.groupby(["basis", "unit_id"]).area_km2.transform("sum")
noa = w_.groupby(["basis", "unit_id"]).area_km2.transform(lambda a: a.isna().any())
w_.loc[noa, "w"] = 1.0 / w_[noa].groupby(["basis", "unit_id"]).unit_id.transform("size")
E = w_.merge(VG, on="code2011", how="left")
for c in ("G_PGA_SM", "G_MMI_SM"):
    E[c] = E[c].fillna(0.0) * E.w
PAP = E.groupby(["basis", "unit_id", "wave"])[["G_PGA_SM", "G_MMI_SM"]].sum().reset_index()

# ═════ checks ════════════════════════════════════════════════════════════════════════════════════════════════
Q17 = pd.read_parquet(CLEAN / "q17_indeks_semua.parquet", columns=["unit11_id", "wave", "G_PGA_SM", "G_MMI_SM"])
c = Q17.merge(PAP[PAP.basis == 2011].rename(columns={"unit_id": "unit11_id"}), on=["unit11_id", "wave"], suffixes=("", "_b"))
cek("C2 base 2011 exposure = q17", f"rows {len(c):,}/{len(Q17):,}; max |diff| {float(np.abs(c.G_PGA_SM - c.G_PGA_SM_b).max()):.1e}",
    len(c) == len(Q17) and np.abs(c.G_PGA_SM - c.G_PGA_SM_b).max() < 1e-9 and np.abs(c.G_MMI_SM - c.G_MMI_SM_b).max() < 1e-9)
H = pd.read_parquet(CLEAN / "q12b_hazard_pu2010_satuan.parquet", columns=["unit11_id", "hz2_ge040", "hz2_ge025"])
s11 = SATB[SATB.basis == 2011].merge(H, left_on="unit_id", right_on="unit11_id", how="inner")
for nm, hc in (("pu040", "hz2_ge040"), ("pu025", "hz2_ge025")):
    dif = int((s11[nm].astype(float) != s11[hc].fillna(0).astype(float)).sum())
    cek(f"C3 base 2011 {nm} = q12b {hc}", f"differences {dif} of {len(s11):,}", dif == 0)
q17u = set(Q17.unit11_id)
s11b = SATB[(SATB.basis == 2011) & SATB.unit_id.isin(q17u)]
cek("C3b base 2011 PU v2 counts on q17 units = D142", f"pu040 {int(s11b.pu040.sum()):,}; pu025 {int(s11b.pu025.sum()):,}",
    int(s11b.pu040.sum()) == 7545 and int(s11b.pu025.sum()) == 31125)

SUM = SATB.groupby("basis").agg(satuan=("unit_id", "size"), seimbang=("balanced", "sum"),
                                seimbang_berlokasi=("located", lambda s: int((s & SATB.loc[s.index, "balanced"]).sum())),
                                pu040=("pu040", lambda s: int((s & SATB.loc[s.index, "balanced"] & SATB.loc[s.index, "located"]).sum())),
                                pu025=("pu025", lambda s: int((s & SATB.loc[s.index, "balanced"] & SATB.loc[s.index, "located"]).sum())),
                                kecamatan=("kec", "nunique"), kabupaten=("kab", "nunique"))
log.info("units by base (pu = balanced & located):\n" + SUM.to_string())
SUM.to_csv(TAB / "q32_ringkasan_basis.csv")
XW.to_parquet(CLEAN / "q32_crosswalk_basis.parquet", index=False, compression="zstd")
SATB.to_parquet(CLEAN / "q32_satuan_basis.parquet", index=False, compression="zstd")
PAP.to_parquet(CLEAN / "q32_paparan_basis.parquet", index=False, compression="zstd")
pd.DataFrame(CEK).to_csv(TAB / "q32_cek.csv", index=False)
log.info(f"checks: {len(CEK)} passed\n# done (D151)")
