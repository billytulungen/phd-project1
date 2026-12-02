"""
q31_banding_basis2005.py  (v2_fable; deviation D151, logged BEFORE this code; EXPLORATORY)
------------------------
Plain TWFE with the ShakeMap indices [9] PGA_SM and [10] MMI_SM on two unit bases, waves 2011-2024:
  basis 2011 = 2011-anchored units (q01; populations of q17 / q30, D142, D150);
  basis 2005 = 2005-anchored Cassidy-lineage units (crosswalk_cassidy_v3; balanced panel p01 2005-2024).
Model exactly q24: y_it = b * G_it / SD + a_i + l_{g(i)t} + e_it; F1 unit + wave, F3 unit + island x wave, F2 unit +
province x wave; district- and subdistrict-clustered SE (CR1, p and CI from t with G - 1 df).
Exposure: the q06 ShakeMap block (event matching, village area weights from q03, equal weights when a member has no
area, w_gmpe half-life 6, schedule v2) executed from source; built once per 2011 village, then area-weighted to units.
GATE: the same route reproduces G_PGA_SM / G_MMI_SM of q17 for every 2011 unit.
Outcome basis 2005: y = 100 * conf_any_ada of p01 (rule of q01b); GATE: = y of p04 (p-series KRB units) exactly.
Populations (rules of q12b / q17 unchanged): PU040 / PU025 = at least half of the classified member 2011 villages with
hz2_ge040 / hz2_ge025 = 1; SEMUA = units with a location (q02 polygon or q03 point). GATE: rule reproduces q12b unit
flags and the q30 / q17 counts on basis 2011.
Region of a 2005 unit: kab = most frequent 4-digit code of its 2011 members (ties -> smallest), prov = its 2 digits,
island = first digit of prov, kecamatan = q24 rule inside that kab.
Output: 5. output/tables/q31/q31_{twfe,cek,ringkas}.csv (aggregates only); 2. log/q31_banding_basis2005.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q31_banding_basis2005.py"
"""
import sys
import tempfile  # noqa: F401  (used by the executed q06 segment)
import time
from pathlib import Path

import geopandas as gpd  # noqa: F401  (used by the executed q06 segment)
import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
OUT = TAB / "q31"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q31_banding_basis2005")
B11 = [2011, 2014, 2018, 2021, 2024]
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
CEK = []
T_START = time.time()
log.info("# q31 started (D151)")


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "q31_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    log.info(f"NOTE {butir}: {nilai} {ket}")


# ═════ (0) q06 segment (KRB 2011 population, as q23) for the catalogue, weights and ShakeMap event matching ═══════
Q6 = (HERE / "q06_indeks_bertahap_2011.py").read_text()
seg = Q6[Q6.index("# ═════ (1) units, population, outcome"):Q6.index('KP = g["KER"]["P"]')]
ns = dict(globals())
exec(compile(seg, "q06_segment", "exec"), ns)
g, ME, EM, MAP, AT = ns["g"], ns["ME"], ns["EM"], ns["MAP"], ns["AT"]
NQ = len(EM)
smseg = Q6[Q6.index("# ShakeMap-based kernels"):Q6.index("K_MMI_SM.eliminate_zeros(), K_PGA_SM.eliminate_zeros()")]
ns.update(NQ=NQ, qlat=EM.latitude.to_numpy(), qlon=EM.longitude.to_numpy())
exec(compile(smseg, "q06_shakemap", "exec"), ns)
SM, match = ns["SM"], ns["match"]
WG = ME["w_gmpe"](ME["tq"], 6.0)[:, g["cB"]]                          # NQ x 5, as ukur() of q06
log.info(f"q06 segment done: {NQ:,} quakes, {len(match):,} ShakeMap events matched, {time.time() - T_START:.0f} s")

# village-level stocks (every 2011 village with ShakeMap rows)
s = SM[SM.event_id.isin(list(match))].astype({"mmi_mean": float, "pga_mean": float})
VC = pd.Index(sorted(s.code2011.unique()))
vi, qj = VC.get_indexer(s.code2011), s.event_id.map(match).astype(int).to_numpy()
GV = {"MMI_SM": np.asarray(sparse.csr_matrix((np.maximum(0.0, s.mmi_mean.to_numpy() - 5.0), (vi, qj)), shape=(len(VC), NQ)) @ WG),
      "PGA_SM": np.asarray(sparse.csr_matrix((s.pga_mean.to_numpy() / 100.0, (vi, qj)), shape=(len(VC), NQ)) @ WG)}
del s
LOC = set(MAP.code2011) | set(AT.loc[AT.lon.notna() & AT.lat.notna(), "code2011"])
AREA = AT.set_index("code2011").area_km2


def stocks(mem, unit_col, units):
    """Area-weighted unit stocks from village stocks (q06 weights; equal weights when a member has no area)."""
    m = mem[mem[unit_col].isin(units)][[unit_col, "code2011"]].copy()
    m["a"] = AREA.reindex(m.code2011).to_numpy()
    m["w"] = m.a / m.groupby(unit_col).a.transform("sum")
    noa = m.groupby(unit_col).a.transform(lambda a: a.isna().any())
    m.loc[noa, "w"] = 1.0 / m[noa].groupby(unit_col)[unit_col].transform("size")
    assert float(np.abs(m.groupby(unit_col).w.sum() - 1).max()) < 1e-9
    ui = pd.Index(units).get_indexer(m[unit_col])
    r = VC.get_indexer(m.code2011)
    ok = r >= 0                                                       # villages without ShakeMap rows contribute 0
    out = {}
    for k, gv in GV.items():
        A = np.zeros((len(units), 5))
        np.add.at(A, ui[ok], gv[r[ok]] * m.w.to_numpy()[ok, None])
        out[k] = A
    return out


def flags(mem, unit_col, units):
    """q12b unit rule: flagged at c when at least half of the classified member villages have hz2_ge{c} = 1."""
    m = mem[mem[unit_col].isin(units)].merge(HZ, on="code2011", how="left")
    out = {}
    for t in ("040", "025"):
        c_ = m.dropna(subset=[f"hz2_ge{t}"]).groupby(unit_col)[f"hz2_ge{t}"].agg(["size", "sum"])
        f = (c_["sum"] >= c_["size"] / 2).astype(float)
        out[t] = f.reindex(units)
    out["loc"] = m.assign(l=m.code2011.isin(LOC)).groupby(unit_col).l.any().reindex(units).fillna(False)
    return out


def kec_of(codes, kab):
    """q24 rule: kecamatan with most member villages inside the unit's kabupaten, ties -> smallest code."""
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


def mode_kab(codes):
    vc = pd.Series([str(c)[:4] for c in codes]).value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


HZ = pd.read_parquet(CLEAN / "q12b_hazard_pu2010_desa.parquet", columns=["code2011", "hz2_ge040", "hz2_ge025"])

# ═════ (1) basis 2011 ══════════════════════════════════════════════════════════════════════════════════════════
XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet")
M11 = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011", "balanced"])
Q17 = pd.read_parquet(CLEAN / "q17_indeks_semua.parquet", columns=["unit11_id", "wave", "y", "G_PGA_SM", "G_MMI_SM"])
U11 = Q17.unit11_id.drop_duplicates().to_numpy()
st11 = stocks(M11, "unit11_id", U11)
for k in IDX:
    ref = Q17.pivot(index="unit11_id", columns="wave", values=f"G_{k}").reindex(index=U11, columns=B11).to_numpy(float)
    e_ = float(np.abs(st11[k] - ref).max())
    cek(f"C1 village route reproduces q17 G_{k} (all {len(U11):,} units 2011)", f"max |diff| {e_:.1e}", e_ < 1e-9)
fl11 = flags(M11, "unit11_id", SAT.unit11_id[SAT.balanced == 1].to_numpy())
Q12B = pd.read_parquet(CLEAN / "q12b_hazard_pu2010_satuan.parquet", columns=["unit11_id", "hz2_ge040", "hz2_ge025"]).set_index("unit11_id")
for t in ("040", "025"):
    a, b = fl11[t], Q12B[f"hz2_ge{t}"].reindex(fl11[t].index)
    cek(f"C2 unit rule reproduces q12b hz2_ge{t} (balanced units 2011)", f"disagree {int(((a != b) & ~(a.isna() & b.isna())).sum())}",
        bool(((a == b) | (a.isna() & b.isna())).all()))
cek("C3 SEMUA 2011 = units with a location", f"{int(fl11['loc'].sum()):,} vs q17 {len(U11):,}",
    set(fl11["loc"][fl11["loc"]].index) == set(U11))
Y11 = Q17.pivot(index="unit11_id", columns="wave", values="y").reindex(index=U11, columns=B11).to_numpy(float)
S11 = SAT.set_index("unit11_id").reindex(U11)
S11["kec"] = [kec_of(c, k) for c, k in zip(S11.codes2011, S11.kab)]
POP11 = {"PU040": fl11["040"].reindex(U11).eq(1).to_numpy(), "PU025": fl11["025"].reindex(U11).eq(1).to_numpy(),
         "SEMUA": np.ones(len(U11), bool)}
for p_, n_ in (("PU040", 7545), ("PU025", 31125)):
    cek(f"C4 {p_} basis 2011 count = D142", f"{int(POP11[p_].sum()):,}", int(POP11[p_].sum()) == n_)
B11F = dict(units=U11, Y=Y11, G=st11, prov=S11.prov.astype(str).to_numpy(), kab=S11.kab.astype(str).to_numpy(),
            kec=S11.kec.astype(str).to_numpy(), pop=POP11, members=dict(zip(U11, (frozenset(c) for c in S11.codes2011))))

# ═════ (2) basis 2005 ══════════════════════════════════════════════════════════════════════════════════════════
CW = pd.read_parquet(K.CROSSWALK, columns=["wave", "code", "unit_id", "has_podes"])
M05 = CW[(CW.wave == 2011) & CW.has_podes][["code", "unit_id"]].rename(columns={"code": "code2011"})
P01 = pd.read_parquet(CLEAN / "p01_panel_seimbang_2005_2024.parquet", columns=["wave", "unit_id", "conf_any_ada"])
P01 = P01[P01.wave.isin(B11)]
yw = P01.pivot(index="unit_id", columns="wave", values="conf_any_ada").reindex(columns=B11) * 100.0
n0 = len(yw)
yw = yw.dropna()
note("satuan 2005", f"{n0:,} satuan p01; {n0 - len(yw):,} dibuang karena y kosong di salah satu gelombang 2011-2024", "")
# gate on the outcome: p04 (p-series KRB units)
P04 = pd.read_stata(CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "y"])
ID = pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
P04 = P04.merge(ID, on="uid", how="left")
p4 = P04.pivot(index="unit_id", columns="wave", values="y").reindex(columns=B11)
cm = p4.index.intersection(pd.Index(P01.unit_id.unique()))
d_ = (P01.pivot(index="unit_id", columns="wave", values="conf_any_ada").reindex(index=cm, columns=B11) * 100.0 - p4.reindex(cm))
cek("C5 y basis 2005 (100 * conf_any_ada p01) = y p04", f"{len(cm):,} of {len(p4):,} p04 units; max |diff| {float(np.nanmax(np.abs(d_.to_numpy()))):.1e}; "
    f"missing pattern differs {int((d_.isna().to_numpy() != p4.reindex(cm).isna().to_numpy()).sum())}",
    len(cm) == len(p4) and float(np.nanmax(np.abs(d_.to_numpy()))) == 0.0)
U05 = yw.index.to_numpy()
mm = M05[M05.unit_id.isin(U05)]
hasm = set(mm.unit_id)
nom = [u for u in U05 if u not in hasm]
note("satuan 2005 tanpa anggota 2011", f"{len(nom):,}", "dibuang (tidak bisa diberi paparan)")
U05 = np.array([u for u in U05 if u in hasm])
cd05 = mm.groupby("unit_id").code2011.apply(list).reindex(U05)
fl05 = flags(M05, "unit_id", U05)
keep = fl05["loc"].to_numpy(bool)
note("satuan 2005 tanpa lokasi", f"{int((~keep).sum()):,}", "dibuang (aturan q17)")
U05, cd05 = U05[keep], cd05[keep]
st05 = stocks(M05, "unit_id", U05)
kab05 = np.array([mode_kab(c) for c in cd05])
kec05 = np.array([kec_of(c, k) for c, k in zip(cd05, kab05)], dtype=object)
assert all(k is not None for k in kec05)
POP05 = {"PU040": fl05["040"].reindex(U05).eq(1).to_numpy(), "PU025": fl05["025"].reindex(U05).eq(1).to_numpy(),
         "SEMUA": np.ones(len(U05), bool)}
B05F = dict(units=U05, Y=yw.reindex(U05).to_numpy(float), G=st05, prov=np.array([k[:2] for k in kab05]), kab=kab05,
            kec=kec05.astype(str), pop=POP05, members=dict(zip(U05, (frozenset(c) for c in cd05))))
log.info(f"basis 2005: {len(U05):,} units (SEMUA); PU040 {int(POP05['PU040'].sum()):,}; PU025 {int(POP05['PU025'].sum()):,}")


# ═════ (3) TWFE (q24) ══════════════════════════════════════════════════════════════════════════════════════════
def gw(A, gi):
    n_ = np.bincount(gi)
    return np.vstack([np.bincount(gi, A[:, j], minlength=len(n_)) / n_ for j in range(A.shape[1])]).T[gi]


def fe(A, gi):
    r = A - A.mean(1, keepdims=True)
    return r - r.mean(0, keepdims=True) if gi is None else r - gw(r, gi)


def cr1(x_, e, gi):
    G_ = gi.max() + 1
    sc = np.bincount(gi, x_ * e, minlength=G_)
    return float(np.sqrt((sc @ sc) / (x_ @ x_) ** 2 * G_ / (G_ - 1)))


def star(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


R, RING = [], []
for basis, F in (("2011", B11F), ("2005", B05F)):
    for pop in ("PU040", "PU025", "SEMUA"):
        sel = F["pop"][pop]
        Y, prov, kab_s, kec_s = F["Y"][sel], F["prov"][sel], F["kab"][sel], F["kec"][sel]
        gidx = {1: None, 2: np.unique(prov, return_inverse=True)[1], 3: np.unique([PULAU[p_[0]] for p_ in prov], return_inverse=True)[1]}
        kab = np.repeat(np.unique(kab_s, return_inverse=True)[1], len(B11))
        kec = np.repeat(np.unique(kec_s, return_inverse=True)[1], len(B11))
        NG, NK = kab.max() + 1, kec.max() + 1
        nest = pd.DataFrame(dict(kec=kec_s, kab=kab_s)).groupby("kec").kab.nunique().max() == 1
        cek(f"C6 {basis} {pop} kecamatan nested in kabupaten", f"{NK:,} kec, {NG} kab", nest)
        for k, nm in IDX.items():
            G = F["G"][k][sel]
            SD = G.std(ddof=1)
            for sp, lab in SPECS.items():
                y_, x_ = fe(Y, gidx[sp]).ravel(), fe(G / SD, gidx[sp]).ravel()
                b = float(x_ @ y_ / (x_ @ x_))
                e = y_ - b * x_
                se, sek = cr1(x_, e, kab), cr1(x_, e, kec)
                p, pk = float(2 * stats.t.sf(abs(b / se), NG - 1)), float(2 * stats.t.sf(abs(b / sek), NK - 1))
                tc, tk = stats.t.ppf(0.975, NG - 1), stats.t.ppf(0.975, NK - 1)
                R.append(dict(basis=basis, populasi=pop, n_satuan=int(sel.sum()), n_kab=NG, n_kec=NK, rata_y=Y.mean(), indeks=k,
                              nama_indeks=nm, sd_g=SD, rata_g=G.mean(), pangsa_g_pos=float((G > 0).mean()), spek=sp, efek_tetap=lab,
                              b=b, se_kab=se, p_t_kab=p, ci_bawah=b - tc * se, ci_atas=b + tc * se, bintang=star(p),
                              se_kec=sek, p_t_kec=pk, ci_bawah_kec=b - tk * sek, ci_atas_kec=b + tk * sek, bintang_kec=star(pk),
                              pct_rata=100 * b / Y.mean()))
D = pd.DataFrame(R)

# gate: basis 2011 = q30 (b, district SE) and = q24 (subdistrict SE, SEMUA)
Q30 = pd.read_csv(TAB / "q30/q30_twfe.csv")
mm_ = D[D.basis == "2011"].merge(Q30, on=["populasi", "indeks", "spek"], suffixes=("", "_q30"))
cek("C7 basis 2011 = q30 (b, se_kab, n)", f"{len(mm_)} cells; max |db| {np.abs(mm_.b - mm_.b_q30).max():.1e}; max |dse| {np.abs(mm_.se_kab - mm_.se_kab_q30).max():.1e}",
    len(mm_) == 18 and np.abs(mm_.b - mm_.b_q30).max() < 1e-9 and np.abs(mm_.se_kab - mm_.se_kab_q30).max() < 1e-9
    and (mm_.n_satuan == mm_.n_satuan_q30).all())
Q24 = pd.read_csv(TAB / "q24/q24_twfe.csv")
m24 = D[(D.basis == "2011") & (D.populasi == "SEMUA")].merge(Q24[Q24.populasi == "SEMUA"], on=["populasi", "indeks", "spek"], suffixes=("", "_q24"))
cek("C8 basis 2011 SEMUA subdistrict SE = q24", f"{len(m24)} cells; max |dse_kec| {np.abs(m24.se_kec - m24.se_kec_q24).max():.1e}",
    len(m24) == 6 and np.abs(m24.se_kec - m24.se_kec_q24).max() < 1e-9)

# descriptive: units with identical 2011 member sets in both partitions
for pop in ("PU040", "PU025", "SEMUA"):
    s11 = {B11F["members"][u] for u in B11F["units"][B11F["pop"][pop]]}
    s05 = {B05F["members"][u] for u in B05F["units"][B05F["pop"][pop]]}
    RING.append(dict(populasi=pop, n_2011=len(s11), n_2005=len(s05), identik=len(s11 & s05),
                     desa2011_basis2011=sum(len(x) for x in s11), desa2011_basis2005=sum(len(x) for x in s05),
                     satuan_2005_multi_desa=sum(len(x) > 1 for x in s05), satuan_2011_multi_desa=sum(len(x) > 1 for x in s11)))
RG = pd.DataFrame(RING)
D.to_csv(OUT / "q31_twfe.csv", index=False)
RG.to_csv(OUT / "q31_ringkas.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 100):
    log.info("units:\n" + RG.to_string(index=False))
    log.info("results:\n" + D[["basis", "populasi", "n_satuan", "indeks", "efek_tetap", "b", "se_kab", "bintang", "se_kec", "bintang_kec",
                                "ci_bawah", "ci_atas", "pct_rata", "rata_y"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)}/{len(CEK)} passed")
for f in ("twfe", "cek", "ringkas"):
    log.info(f"output q31_{f}.csv sha256 {K.sha256(OUT / f'q31_{f}.csv')}")
log.info(f"# done (D151), {time.time() - T_START:.0f} s")
