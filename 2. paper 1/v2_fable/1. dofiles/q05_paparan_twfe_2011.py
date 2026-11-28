"""
q05_paparan_twfe_2011.py  (v2_fable; deviations D119, D119g, D119h and D119f, logged BEFORE this code; EXPLORATORY)
------------------------
2011-anchored units (q01), 2011 village map (q02), attributes (q03) and observed ShakeMap values per 2011 village
(q04a) -> unit exposure measures, cumulative indices, Borusyak-Hull expectations, and TWFE, PODES 2011-2024.
  Measures (contribution of quake k to unit i):
    MMI_SM   max(0, MMI_ShakeMap - 5)               area-weighted over member villages (dose per village first)
    PGA_SM   PGA_ShakeMap (g) x 1{MMI_ShakeMap >= 5} idem
    MMI_P    max(0, MMI_PuSGeN - 5)                  at the unit point (p82 chain, Vs30 USGS)
    PGA_P    exp(mean ln PGA of the 3 GMPEs) (g) for pairs with MMI_P > 5
    MMI_A    max(0, MMI_Allen - 5)                   candidate A-Mw of p82
    PROM     Mw / max(epicentral, 10)^2, epicentre <= 100 km;   PROM_H  Mw / R_hyp^2, epicentre <= 100 km
  Index: G = sum_k 2^(-age/6) x contribution (quakes since 2000, age at the enumeration start), N, L; K for P.
  mu: 2,000 S3 draws on the Mw catalogue (seed 20261210). TWFE: spec 1 unit + wave, spec 2 unit + province x wave,
  district-clustered SE; first plain X/SD (stars from the clustered t), then recentred (X - mu)/SD (stars from RI,
  2,000 S3 draws, seed 20261212). Also without the 2021 wave.
Output: 4. cleandata/q05_indeks_2011.parquet (unit x wave, measures, mu; restricted), 5. output/tables/q05_{1_twfe,
        0_ukuran,kor,cek,catatan}.csv (aggregates only); 2. log/q05_paparan_twfe_2011.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q05_paparan_twfe_2011.py"
"""
import os
import sys
import tempfile
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
log = K.get_log("q05_paparan_twfe_2011" + ("_awal" if os.environ.get("Q05_TANPA_SM", "0") == "1" else ""))
import os  # noqa: E402
NMU, NRI, SEED_MU, SEED_RI = 2000, 2000, 20261210, 20261212
TANPA_SM = os.environ.get("Q05_TANPA_SM", "0") == "1"             # D119f: first pass without observed ShakeMap
SUF = "_awal" if TANPA_SM else ""
B11 = [2011, 2014, 2018, 2021, 2024]
CEK, NOTE = [], []
T_START = time.time()


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(TAB / f"q05_cek{SUF}.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=str(nilai), keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")
    pd.DataFrame(NOTE).to_csv(TAB / f"q05_catatan{SUF}.csv", index=False)


# ═════ (1) units, population, outcome ═════════════════════════════════════════════════════════════════════════
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet")
XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet")
PAN = pd.read_parquet(CLEAN / "q01b_panel_2011.parquet")
AT = pd.read_parquet(CLEAN / "q03_atribut_desa_2011.parquet")
MAP = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg")
log.info(f"q01 units {len(SAT):,} (balanced {int(SAT.balanced.sum()):,}); q03 villages {len(AT):,}; q02 polygons {len(MAP):,}")
mem = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
mem = mem.merge(AT[["code2011", "krb_maj"]].assign(krb_mayoritas=lambda d: d.krb_maj.astype("Float64").astype(float))[["code2011", "krb_mayoritas"]], on="code2011", how="left")
cls = mem.dropna(subset=["krb_mayoritas"])
kr = cls.groupby("unit11_id").agg(n_kelas=("krb_mayoritas", "size"), n4=("krb_mayoritas", lambda s: (s == 4).sum()),
                                  n34=("krb_mayoritas", lambda s: (s >= 3).sum()))
SAT = SAT.merge(kr, on="unit11_id", how="left")
SAT["krb_tinggi"] = np.where(SAT.n_kelas > 0, (SAT.n4 >= SAT.n_kelas / 2).astype(float), np.nan)
SAT["krb_st"] = np.where(SAT.n_kelas > 0, (SAT.n34 >= SAT.n_kelas / 2).astype(float), np.nan)
POP = SAT[(SAT.balanced == 1) & (SAT.krb_tinggi == 1)].sort_values("unit11_id").reset_index(drop=True)
note("populasi", f"{len(POP):,} satuan seimbang KRB tinggi", f"seimbang {int((SAT.balanced == 1).sum()):,}; seimbang KRB 3-4 "
     f"{int(((SAT.balanced == 1) & (SAT.krb_st == 1)).sum()):,}; seimbang tanpa kelas KRB {int(((SAT.balanced == 1) & SAT.krb_tinggi.isna()).sum()):,}")
Y = PAN.pivot(index="unit11_id", columns="wave", values="y").reindex(index=POP.unit11_id, columns=B11).to_numpy()
cek("C1 outcome panel balanced for the population (no missing y)", f"missing {int(np.isnan(Y).sum())}", not np.isnan(Y).any())

# unit polygons and points from the 2011 village map
mp = MAP.merge(mem[["code2011", "unit11_id"]], on="code2011", how="inner")
mp = mp[mp.unit11_id.isin(POP.unit11_id)]
UPOL = mp.dissolve(by="unit11_id", aggfunc={"area_km2": "sum"}).reindex(POP.unit11_id)
nopoly = UPOL.geometry.isna().to_numpy()
pt = mem.merge(AT[["code2011", "lon", "lat"]], on="code2011").groupby("unit11_id")[["lon", "lat"]].mean().reindex(POP.unit11_id)
rp = UPOL.geometry.representative_point()
ulon = np.where(nopoly, pt.lon.to_numpy(), rp.x.to_numpy())
ulat = np.where(nopoly, pt.lat.to_numpy(), rp.y.to_numpy())
note("lokasi", f"{int((~nopoly).sum()):,} satuan berpoligon", f"tanpa poligon {int(nopoly.sum())}: titik q03 (pusat kecamatan) dipakai (D119f)")
cek("C2 every population unit has a point", int(np.isnan(ulon).sum()), not np.isnan(ulon).any())
N = len(POP)

# ═════ (2) p82 chain on the new points ═════════════════════════════════════════════════════════════════════════
P82 = (HERE / "p82_ukuran_pusgen.py").read_text()
REPL = {'SMOKE = os.environ.get("P82_SMOKE", "0") == "1"': "SMOKE = False",
        'log = K.get_log("p82_ukuran_pusgen" + ("_smoke" if SMOKE else ""))': "log = LOGQ",
        'OUT_TAB = Path(os.environ["P82_OUT"]) if SMOKE else K.TAB': "OUT_TAB = SCR",
        'OUT_CLEAN = Path(os.environ["P82_OUT"]) if SMOKE else K.CLEAN': "OUT_CLEAN = SCR",
        "S = U.satuan()": "S = S_INJ",
        "UV = vs30_at(ulon, ulat)": "UV = vs30_at(ulon, ulat); UV_NA = np.isnan(UV); UV = np.where(UV_NA, np.nanmedian(UV), UV)"}
END = "# check against p74 (candidate A)"
assert P82.count(END) == 1 and all(P82.count(a) == 1 for a in REPL), [a for a in REPL if P82.count(a) != 1]
src = P82[:P82.index(END)]
for a, b in REPL.items():
    src = src.replace(a, b)
TD = tempfile.TemporaryDirectory()
S_INJ = dict(uid=POP.unit11_id.to_numpy(), lat_r=np.radians(ulat), lon_r=np.radians(ulon))
g = {"__name__": "p82_exec", "__file__": str(HERE / "p82_ukuran_pusgen.py"), "LOGQ": log, "SCR": Path(TD.name), "S_INJ": S_INJ}
log.info("executing p82 source (top to its mu segment) on the 2011 unit points; p82 outputs redirected")
exec(compile(src, "p82_ukuran_pusgen_segment", "exec"), g)
note("Vs30", f"titik tanpa Vs30 USGS: {int(g['UV_NA'].sum())}", "diisi median (dicatat)")
EM, ME = g["EM"], g["ME"]["P"]
NQ = len(EM)
KP = g["KER"]["P"]
KPGA = sparse.csr_matrix((np.exp(g["PLG"].mean(1)), (g["PI"], g["PJ"])), shape=(N, NQ))
KA = g["KER"]["AMw"]

# D119j: PGA Zhao 2006 alone (Asc / SInter / SSlab by the p82 gset), contribution PGA x 1{Worden(PGA) >= 5}
from openquake.hazardlib.gsim.zhao_2006 import ZhaoEtAl2006Asc, ZhaoEtAl2006SInter, ZhaoEtAl2006SSlab  # noqa: E402
CMZ = {}
for reg, gz in {0: ZhaoEtAl2006Asc(), 1: ZhaoEtAl2006SInter(), 2: ZhaoEtAl2006SSlab()}.items():
    CMZ[reg] = g["simple_cmaker"]([gz], ["PGA"])
    CMZ[reg].maximum_distance = g["magdepdist"](((1.0, g["MAXD"]), (10.0, g["MAXD"])))
SCU = g["uniq_sites"](ulon, ulat, g["UV"])
zi_, zj_, zv_ = [], [], []
t0z = time.time()
for j in range(NQ):
    r = g["RP"].loc[EM.id.iloc[j]]
    reg = int(r.gset)
    sc, inv, nu = SCU
    ctxs = list(CMZ[reg].genctxs([g["rupture"](r)], sc, -1))
    if not ctxs or len(ctxs[0]) == 0:
        continue
    lp = CMZ[reg].get_mean_stds(ctxs)[0, 0, 0, :]
    pos = np.full(nu, -1)
    pos[ctxs[0].sids.astype(int)] = np.arange(len(ctxs[0].sids))
    pp = pos[inv]
    m_ = np.flatnonzero(pp >= 0)
    lz = lp[pp[m_]]
    ok = g["worden"](lz) >= 5.0
    if ok.any():
        zi_.append(m_[ok]), zj_.append(np.full(int(ok.sum()), j)), zv_.append(np.exp(lz[ok]))
    if (j + 1) % 2000 == 0:
        log.info(f"  Zhao kernel {j + 1:,}/{NQ:,}, {time.time() - t0z:.0f} s")
KZ = sparse.csr_matrix((np.concatenate(zv_), (np.concatenate(zi_), np.concatenate(zj_))), shape=(N, NQ))
note("kernel PGA Zhao", f"{KZ.nnz:,} pasangan dengan MMI Worden(PGA Zhao) >= V", f"{time.time() - t0z:.0f} s")
cek("C3 PGA_P kernel has the same pairs as the P kernel", f"{KPGA.nnz:,} vs {KP.nnz:,}", KPGA.nnz == KP.nnz)

# promotor kernels (Mw catalogue, epicentre <= 100 km)
qlat, qlon, mw, dep = EM.latitude.to_numpy(), EM.longitude.to_numpy(), EM.mag.to_numpy(), EM.depth.to_numpy()
pi_, pj_, pv1, pv2 = [], [], [], []
for i in range(N):
    d = g["hav_km"](ulat[i], ulon[i], qlat, qlon)
    j = np.flatnonzero(d <= 100.0)
    if len(j):
        pi_.append(np.full(len(j), i)), pj_.append(j)
        pv1.append(mw[j] / np.maximum(d[j], 10.0) ** 2), pv2.append(mw[j] / (d[j] ** 2 + dep[j] ** 2))
PI_, PJ_ = np.concatenate(pi_), np.concatenate(pj_)
KPR = sparse.csr_matrix((np.concatenate(pv1), (PI_, PJ_)), shape=(N, NQ))
KPRH = sparse.csr_matrix((np.concatenate(pv2), (PI_, PJ_)), shape=(N, NQ))

# ═════ (3) observed ShakeMap: village rows -> unit kernels on catalogue quakes ═══════════════════════════════
SM = (pd.DataFrame(columns=["event_id", "code2011", "mmi_mean", "pga_mean"]) if TANPA_SM
      else pd.read_parquet(CLEAN / "q04a_shakemap_desa_2011.parquet"))
SMC = pd.read_csv(V2.parent / "00. input/usgs_shakemap/catalog_1990_2024.csv", usecols=["event_id", "ids", "time_utc", "lat", "lon"])
qid = pd.Series(np.arange(NQ), index=EM.id.to_numpy())
ev = pd.DataFrame({"event_id": SM.event_id.unique()})
alias = {}
for r in SMC.itertuples():
    for a_ in str(r.ids).strip(",").split(","):
        if a_:
            alias.setdefault(a_, set()).add(r.event_id)
match = {}
for e in ev.event_id:
    cands = {e} | alias.get(e, set())
    ids = set()
    for c in cands:
        row = SMC[SMC.event_id == c]
        if len(row):
            ids |= set(str(row.ids.iloc[0]).strip(",").split(",")) | {c}
    hit = [qid[x] for x in ids | cands if x in qid.index]
    if hit:
        match[e] = int(hit[0])
# fallback: time <= 120 s and distance <= 100 km
qt = EM.time.to_numpy().astype("datetime64[s]").astype(np.int64)
for e in ev.event_id:
    if e in match:
        continue
    row = SMC[SMC.event_id == e]
    if not len(row):
        continue
    t_ = pd.Timestamp(row.time_utc.iloc[0]).tz_localize(None).to_datetime64().astype("datetime64[s]").astype(np.int64)
    c = np.flatnonzero(np.abs(qt - t_) <= 120)
    if len(c):
        dd = g["hav_km"](row.lat.iloc[0], row.lon.iloc[0], qlat[c], qlon[c])
        if dd.min() <= 100:
            match[e] = int(c[np.argmin(dd)])
note("ShakeMap", f"event dengan baris desa {len(ev):,}; tercocok ke katalog Mw {len(match):,}", f"tidak tercocok {len(ev) - len(match):,} (dikeluarkan)")
mem_p = mem[mem.unit11_id.isin(POP.unit11_id)].merge(AT[["code2011", "area_km2"]], on="code2011", how="left")
uix = pd.Series(np.arange(N), index=POP.unit11_id.to_numpy())
mem_p["ui"] = uix[mem_p.unit11_id].to_numpy()
mem_p["w"] = mem_p.area_km2 / mem_p.groupby("ui").area_km2.transform("sum")
noa = mem_p.groupby("ui").area_km2.transform(lambda a: a.isna().any())
mem_p.loc[noa, "w"] = 1.0 / mem_p[noa].groupby("ui").ui.transform("size")   # D119f: equal weights when a member has no area
cek("C4 area weights of every population unit sum to 1", f"{float(np.abs(mem_p.groupby('ui').w.sum() - 1).max()):.1e}",
    float(np.abs(mem_p.groupby("ui").w.sum() - 1).max()) < 1e-9 and mem_p.w.notna().all())
s = SM[SM.event_id.isin(list(match))].astype({"mmi_mean": float, "pga_mean": float}).merge(mem_p[["code2011", "ui", "w"]], on="code2011", how="inner")
s["q"] = s.event_id.map(match).astype(int)
s["dm"] = np.maximum(0.0, s.mmi_mean - 5.0) * s.w
s["dp"] = np.where(s.mmi_mean >= 5.0, s.pga_mean / 100.0, 0.0) * s.w      # %g -> g
KSM = sparse.csr_matrix((s.dm.to_numpy(dtype=float), (s.ui.to_numpy(dtype=np.int64), s.q.to_numpy(dtype=np.int64))), shape=(N, NQ))
KSP = sparse.csr_matrix((s.dp.to_numpy(dtype=float), (s.ui.to_numpy(dtype=np.int64), s.q.to_numpy(dtype=np.int64))), shape=(N, NQ))
KSM.eliminate_zeros(), KSP.eliminate_zeros()

# ═════ (4) indices and mu ═══════════════════════════════════════════════════════════════════════════════════════
KER = {"MMI_SM": KSM, "PGA_SM": KSP, "MMI_P": KP, "PGA_P": KPGA, "PGA_Z": KZ, "MMI_A": KA, "PROM": KPR, "PROM_H": KPRH}
if TANPA_SM:
    KER = {k: v for k, v in KER.items() if not k.endswith("_SM")}
NAMA = {"MMI_SM": "MMI ShakeMap (teramati)", "PGA_SM": "PGA ShakeMap (teramati)", "MMI_P": "MMI ramalan PuSGeN", "PGA_P": "PGA ramalan PuSGeN",
        "PGA_Z": "PGA ramalan Zhao (2006)", "MMI_A": "MMI ramalan Allen", "PROM": "Promotor tanpa kedalaman", "PROM_H": "Promotor dengan kedalaman", "K_P": "Frekuensi rangkaian (PuSGeN)"}
for k, v in KER.items():
    note(f"kernel {k}", f"{v.nnz:,} pasangan satuan x gempa", NAMA[k])
# D119g: number of quakes behind every measure (population units; quakes since 2000 up to the 2024 enumeration start)
EN_, cB_ = g["EN"], g["cB"]
tq = ME["tq"]
inwin = (tq >= U.T_MULAI) & (tq < EN_[cB_[-1]])
WIN = [("2000-2011", U.T_MULAI, EN_[cB_[0]])] + [(f"{B11[j - 1]}-{B11[j]}", EN_[cB_[j - 1]], EN_[cB_[j]]) for j in range(1, len(B11))]
seqv = EM.seq.to_numpy()
JG = []
for k, KK in KER.items():
    Kc = KK.tocsc()
    nn = np.diff(Kc.indptr)
    mx = np.asarray(abs(Kc).max(axis=0).todense()).ravel()
    q = (nn > 0) & inwin
    row = dict(ukuran=NAMA[k], kode=k, gempa_menyumbang=int(q.sum()), rangkaian=int(np.unique(seqv[q]).size),
               pasangan_satuan_gempa=int(nn[inwin].sum()), satuan_pernah_terpapar=int((np.asarray(KK[:, np.flatnonzero(inwin)].sum(1)).ravel() > 0).sum()))
    for nm, a_, b_ in WIN:
        row[f"gempa_{nm}"] = int((q & (tq >= a_) & (tq < b_)).sum())
    row["gempa_mmi_ge_VI"] = int((q & (mx >= 1.0)).sum()) if k.startswith("MMI") else np.nan
    if k.endswith("_SM"):
        row["event_shakemap_tersedia"], row["event_shakemap_tercocok"] = len(ev), len(match)
    JG.append(row)
JG = pd.DataFrame(JG)
JG.to_csv(TAB / f"q05_2_jumlah_gempa{SUF}.csv", index=False)
log.info("quakes behind every measure:\n" + JG.to_string(index=False))
gnl = g["gnl"]
coo = KP.tocoo()
kern = ME["Kern"](coo.row.astype(np.int64), coo.col.astype(np.int64), coo.data, N)
nf = dict(np=np, N=N, NW5=len(B11), cB=g["cB"], kern=kern, GST=np.flatnonzero(np.r_[True, np.diff(kern.gid) > 0]))
P74 = (HERE / "p74_indeks_lebar.py").read_text()
exec(compile(P74[P74.index("def frek(Wg"):P74.index("def ukur(t")], "p74_frek", "exec"), nf)
frek = nf["frek"]


def ukur(t):
    Wg, Wn = ME["w_gmpe"](t, 6.0), ME["w_new"](t)
    out = {}
    for k, KK in KER.items():
        d = gnl(KK, Wg, Wn)
        out.update({f"{c}_{k}": d[c] for c in ("G", "N", "L")})
    out["G_K_P"] = frek(Wg)
    return out


OBS = ukur(ME["tq"])
e_ = float(np.abs(OBS["G_MMI_P"] - g["OBS"]["P"]["G"]).max())
cek("C5 G of MMI_P here = p82 chain observed P on the same points", f"{e_:.1e}", e_ < 1e-12)
e_ = max(float(np.abs(OBS[f"G_{k}"] - OBS[f"N_{k}"] - OBS[f"L_{k}"]).max()) for k in KER)
cek("C6 G = N + L for every measure", f"{e_:.1e}", e_ < 1e-10)
MU = {k: np.zeros_like(v) for k, v in OBS.items()}
rng = np.random.default_rng(SEED_MU)
for b in range(NMU):
    D = ukur(ME["draw"](rng))
    for k in MU:
        MU[k] += D[k]
    if (b + 1) % 250 == 0:
        log.info(f"  mu {b + 1}/{NMU}, {time.time() - T_START:.0f} s")
for k in MU:
    MU[k] /= NMU
frames = []
for j, w in enumerate(B11):
    df = pd.DataFrame({"unit11_id": POP.unit11_id, "wave": w, "y": Y[:, j]})
    for k in OBS:
        df[k], df["mu_" + k] = OBS[k][:, j], MU[k][:, j]
    frames.append(df)
IDX = pd.concat(frames, ignore_index=True)
IDX.to_parquet(CLEAN / f"q05_indeks_2011{SUF}.parquet", index=False)

DS = []
for k in [f"G_{m}" for m in KER] + ["G_K_P"]:
    x = OBS[k]
    DS.append(dict(ukuran=k, nama=NAMA[k[2:]], pangsa_positif=(x > 0).mean(), rata=x.mean(), sd=x.std(ddof=1), maks=x.max(),
                   **{f"rata_{w}": x[:, j].mean() for j, w in enumerate(B11)}, kor_dengan_mu=np.corrcoef(x.ravel(), MU[k].ravel())[0, 1]))
pd.DataFrame(DS).to_csv(TAB / f"q05_0_ukuran{SUF}.csv", index=False)
GK = [f"G_{m}" for m in KER] + ["G_K_P"]
pd.DataFrame(np.corrcoef(np.vstack([OBS[k].ravel() for k in GK])), index=GK, columns=GK).to_csv(TAB / f"q05_kor{SUF}.csv")
log.info("measures:\n" + pd.DataFrame(DS).round(4).to_string(index=False))

# ═════ (5) TWFE ═════════════════════════════════════════════════════════════════════════════════════════════════
prov = POP.prov.astype(str).to_numpy()
kab = POP.kab.astype(str).to_numpy()
pidx = np.unique(prov, return_inverse=True)[1]
GI_u = np.unique(kab, return_inverse=True)[1]


def fe(A, sp):
    """Exact two-way projections of a balanced unit x wave array (units nested in provinces)."""
    r = A - A.mean(1, keepdims=True)
    if sp == "1":
        return r - r.mean(0, keepdims=True)
    npv = np.bincount(pidx)
    pm = np.vstack([np.bincount(pidx, r[:, j]) / npv for j in range(A.shape[1])]).T    # prov x wave mean of unit-demeaned
    return r - pm[pidx]


def fit(Xs, y, GI):
    X = np.column_stack(Xs)
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    NG = GI.max() + 1
    Sg = np.column_stack([np.bincount(GI, X[:, j] * e, minlength=NG) for j in range(X.shape[1])])
    V = XtXi @ (Sg.T @ Sg) @ XtXi * NG / (NG - 1)
    se = np.sqrt(np.diag(V))
    return b, se, 2 * stats.t.sf(np.abs(b / se), NG - 1), NG


def bt(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


MODELS = {f"M1 {m}": [f"G_{m}"] for m in KER} | {f"M2 {m}": [f"N_{m}", f"L_{m}"] for m in KER} | {"M1 K_P": ["G_K_P"]}
SD = {k: OBS[k].std(ddof=1) for k in OBS}
SAMPLES = {"2011-2024": [0, 1, 2, 3, 4], "tanpa gelombang 2021": [0, 1, 2, 4]}
RES, RI = [], {}
for sn, cols in SAMPLES.items():
    GI = np.repeat(GI_u, len(cols))
    for sp in ("1", "2"):
        yt = fe(Y[:, cols], sp).ravel()
        for mn, ks in MODELS.items():
            for form in ("biasa", "recentered"):
                Xs = [fe(((OBS[k] - (MU[k] if form == "recentered" else 0.0)) / SD[k])[:, cols], sp).ravel() for k in ks]
                b, se, p, NG = fit(Xs, yt, GI)
                for j, k in enumerate(ks):
                    RES.append(dict(sampel=sn, spek=sp, model=mn, ukuran=NAMA[mn.split(" ", 1)[1]], koef=k[0], bentuk=form, b=b[j], se_kab=se[j],
                                    p_t_kab=p[j], pct_rata=100 * b[j] / Y[:, cols].mean(), rata_y=Y[:, cols].mean(), sd_x=SD[k], n_satuan=N, n_kab=NG))
                if form == "recentered":
                    yA = [yt - sum(Xs[i] * b[i] for i in range(len(ks)) if i != j) for j in range(len(ks))]
                    RI[sn, sp, mn] = dict(b=b, yA=yA, ks=ks, cols=cols, st=[])
RD = pd.DataFrame(RES)
rng = np.random.default_rng(SEED_RI)
for bb in range(NRI):
    D = ukur(ME["draw"](rng))
    for (sn, sp, mn), r in RI.items():
        Xb = np.column_stack([fe(((D[k] - MU[k]) / SD[k])[:, r["cols"]], sp).ravel() for k in r["ks"]])
        Gb = Xb.T @ Xb
        r["st"].append([np.linalg.solve(Gb, Xb.T @ r["yA"][j])[j] for j in range(len(r["ks"]))])
    if (bb + 1) % 250 == 0:
        log.info(f"  RI {bb + 1}/{NRI}, {time.time() - T_START:.0f} s")
RD["p_ri"] = np.nan
for (sn, sp, mn), r in RI.items():
    st = np.array(r["st"])
    for j, k in enumerate(r["ks"]):
        m = (RD.sampel == sn) & (RD.spek == sp) & (RD.model == mn) & (RD.koef == k[0]) & (RD.bentuk == "recentered")
        RD.loc[m, "p_ri"] = float((np.abs(st[:, j]) >= abs(r["b"][j]) - 1e-15).mean())
RD["p_bintang"] = np.where(RD.bentuk == "biasa", RD.p_t_kab, RD.p_ri)
RD["bintang"] = RD.p_bintang.map(bt)
RD["n_tarikan_ri"] = np.where(RD.bentuk == "recentered", NRI, 0)
RD.to_csv(TAB / f"q05_1_twfe{SUF}.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 400):
    log.info("q05_1_twfe.csv:\n" + RD[["sampel", "spek", "model", "koef", "bentuk", "b", "bintang", "se_kab", "p_t_kab", "p_ri", "pct_rata"]].round(4).to_string(index=False))
TD.cleanup()
for f in ("1_twfe", "0_ukuran", "2_jumlah_gempa", "kor", "cek", "catatan"):
    log.info(f"output q05_{f}.csv sha256 {K.sha256(TAB / f'q05_{f}{SUF}.csv')}")
log.info(f"output q05_indeks_2011.parquet sha256 {K.sha256(CLEAN / f'q05_indeks_2011{SUF}.parquet')}")
log.info(f"# done (D119h) in {time.time() - T_START:.0f} s")
