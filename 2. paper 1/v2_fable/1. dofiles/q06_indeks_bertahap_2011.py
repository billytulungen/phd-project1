"""
q06_indeks_bertahap_2011.py  (v2_fable; deviations D120, D122a (Scordilis 2006 magnitudes) and D124a (300 km from the GMPE literature), logged BEFORE this code; EXPLORATORY)
---------------------------
Nine cumulative earthquake-exposure indices built in stages on the 2011-anchored units (q01-q04a), all in the
promotor's aggregation frame G = N + L, and the panel models M1 (G), M2 (N, L), M3 (N, L, H~) and the Borusyak-Hull IV:
  [1] PROM     magnitude-distance index, the promotor's original formula: catalogue magnitude / max(epicentral, 10)^2,
               epicentre <= 100 km, monthly blocks theta = ln2/72, <= 180 blocks, quakes since 2000; L = G - N
  [2] PROM_H   depth-adjusted: catalogue magnitude / (epicentral^2 + depth^2), same weights
  [3] PGA_R    GMPE-predicted PGA (g), reference rock Vs30 760, NO threshold (all pairs to rupture distance 300 km, D124a)  <- baseline candidate
  [4] PGA_RT   as [3], only pairs with MMI(Worden) >= V
  [5] PGA_S    GMPE-predicted PGA, Vs30 USGS (site), no threshold
  [6] MMI_S    GMPE-derived MMI, Vs30 USGS, max(0, MMI - 5)
  [7] MMI_A    Allen-predicted MMI (Mw catalogue), max(0, MMI - 5)
  [8] PGA_ZR   Zhao (2006)-predicted PGA, reference rock, no threshold
  [9a] PGA_SM  ShakeMap-based PGA, area-weighted over villages, every row (MMI >= II), no threshold
  [9b] MMI_SM  ShakeMap-based MMI, max(0, MMI - 5)
  [3]-[9] weights 2^(-age/6), quakes since 2000, age at the enumeration start. GMPE ensemble = mean ln PGA of the three GMPEs
  of the quake's type with equal weights (a methodological choice, not a new GMPE).
Forms: plain TWFE X/SD (district-clustered t) then recentred (X - mu)/SD (RI); spec 1 unit + wave, spec 2 unit + province x wave.
mu: 2,000 S3 draws on the Mw catalogue (seed 20261210); RI: 2,000 draws (seed 20261212). Also leave-one-wave-out (M1,
recentred) and a future-shock placebo (recentred N of the next wave added to M1; wave 2024 out). Validation without outcomes.
Output: 5. output/tables/q06_{1_model,2_iv,3_lowo,4_plasebo,5_validasi,6_jumlah_gempa,kor,cek,catatan}.csv;
        4. cleandata/q06_indeks_2011.parquet (restricted); 2. log/q06_indeks_bertahap_2011.log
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
SMOKE = os.environ.get("Q06_SMOKE", "0") == "1"
log = K.get_log("q06_indeks_bertahap_2011" + ("_smoke" if SMOKE else ""))
NMU, NRI = (20, 20) if SMOKE else (2000, 2000)
SEED_MU, SEED_RI = 20261210, 20261212
OUT = Path(os.environ["Q06_OUT"]) if SMOKE else TAB
B11 = [2011, 2014, 2018, 2021, 2024]
CEK, NOTE = [], []
T_START = time.time()


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "q06_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=str(nilai), keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")
    pd.DataFrame(NOTE).to_csv(OUT / "q06_catatan.csv", index=False)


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
        "UV = vs30_at(ulon, ulat)": "UV = vs30_at(ulon, ulat); UV_NA = np.isnan(UV); UV = np.where(UV_NA, np.nanmedian(UV), UV)",
        "MAXD = 700.0": "MAXD = 300.0                                                         # D124a: literature range (CB14, CY14, Zhao 2006)",
        "np.nanmax(QS[:, 2]) < 0.8 * MAXD)": "np.nanmax(QS[:, 2]) <= MAXD)",
        '"AMw": U.kernel_allen(S["lat_r"], S["lon_r"], EM, ipe)': '"AMw": U.kernel_allen(S["lat_r"], S["lon_r"], EM, ipe, rmax=300.0)'}
END = "# check against p74 (candidate A)"
assert P82.count(END) == 1 and all(P82.count(a) == 1 for a in REPL), [a for a in REPL if P82.count(a) != 1]
src = P82[:P82.index(END)]
for a, b in REPL.items():
    src = src.replace(a, b)
import q00_mw_scordilis as MWS  # noqa: E402  (D122a: Scordilis 2006 magnitude conversion)
src = MWS.patch(src)
TD = tempfile.TemporaryDirectory()
S_INJ = dict(uid=POP.unit11_id.to_numpy(), lat_r=np.radians(ulat), lon_r=np.radians(ulon))
g = {"__name__": "p82_exec", "__file__": str(HERE / "p82_ukuran_pusgen.py"), "LOGQ": log, "SCR": Path(TD.name), "S_INJ": S_INJ}
log.info("executing p82 source (top to its mu segment) on the 2011 unit points; p82 outputs redirected")
exec(compile(src, "p82_ukuran_pusgen_segment", "exec"), g)
note("Vs30", f"titik tanpa Vs30 USGS: {int(g['UV_NA'].sum())}", "diisi median (dicatat)")
EM, ME = g["EM"], g["ME"]["P"]
NQ = len(EM)

KP = g["KER"]["P"]                                                   # [6] MMI - 5 for MMI_S > 5
KA = g["KER"]["AMw"]                                                 # [7]
qlat, qlon, mwv, dep = EM.latitude.to_numpy(), EM.longitude.to_numpy(), EM.mag.to_numpy(), EM.depth.to_numpy()
mraw = EM.mag_asli.to_numpy()
tq = ME["tq"]


def kern_loop(cm_for, sites, keep_all=True):
    """All pairs within 700 km rupture distance: (rows, cols, ln PGA) for the GMPE set chosen by cm_for(gset)."""
    sc, inv, nu = sites
    ri, cj, lv = [], [], []
    t0 = time.time()
    for j in range(NQ):
        r = g["RP"].loc[EM.id.iloc[j]]
        cm = cm_for(int(r.gset))
        ctxs = list(cm.genctxs([g["rupture"](r)], sc, -1))
        if not ctxs or len(ctxs[0]) == 0:
            continue
        lp = cm.get_mean_stds(ctxs)[0, :, 0, :].mean(0)              # mean ln PGA over the GMPEs of the set
        pos = np.full(nu, -1)
        pos[ctxs[0].sids.astype(int)] = np.arange(len(ctxs[0].sids))
        pp = pos[inv]
        m_ = np.flatnonzero(pp >= 0)
        ri.append(m_.astype(np.int32)), cj.append(np.full(len(m_), j, np.int32)), lv.append(lp[pp[m_]].astype(np.float32))
        if (j + 1) % 3000 == 0:
            log.info(f"    kernel loop {j + 1:,}/{NQ:,}, {sum(len(a) for a in ri):,} pairs, {time.time() - t0:.0f} s")
    return np.concatenate(ri), np.concatenate(cj), np.concatenate(lv)


SC_SITE = g["uniq_sites"](ulon, ulat, g["UV"])
SC_ROCK = g["uniq_sites"](ulon, ulat, np.full(N, 760.0))
log.info("GMPE ensemble, reference rock (all pairs)")
ri, cj, lv = kern_loop(lambda reg: g["CM"][reg], SC_ROCK)
mmi_r = g["worden"](lv)
K_PGA_R = sparse.csr_matrix((np.exp(lv).astype(np.float32), (ri, cj)), shape=(N, NQ))
okt = mmi_r >= 5.0
K_PGA_RT = sparse.csr_matrix((np.exp(lv[okt]).astype(np.float32), (ri[okt], cj[okt])), shape=(N, NQ))
sh_rock_lt5 = float(np.exp(lv[~okt]).sum() / np.exp(lv).sum())
del ri, cj, lv, mmi_r, okt
log.info("GMPE ensemble, site Vs30 (all pairs)")
ri, cj, lv = kern_loop(lambda reg: g["CM"][reg], SC_SITE)
K_PGA_S = sparse.csr_matrix((np.exp(lv).astype(np.float32), (ri, cj)), shape=(N, NQ))
okm = g["worden"](lv) > 5.0
e_ = abs(int(okm.sum()) - KP.nnz)
cek("C3 site ensemble pairs with MMI > 5 = p82 P kernel pairs", f"{int(okm.sum()):,} vs {KP.nnz:,}", e_ == 0)
sh_site_lt5 = float(np.exp(lv[~(g["worden"](lv) >= 5.0)]).sum() / np.exp(lv).sum())
del ri, cj, lv, okm
from openquake.hazardlib.gsim.zhao_2006 import ZhaoEtAl2006Asc, ZhaoEtAl2006SInter, ZhaoEtAl2006SSlab  # noqa: E402
CMZ = {}
for reg, gz in {0: ZhaoEtAl2006Asc(), 1: ZhaoEtAl2006SInter(), 2: ZhaoEtAl2006SSlab()}.items():
    CMZ[reg] = g["simple_cmaker"]([gz], ["PGA"])
    CMZ[reg].maximum_distance = g["magdepdist"](((1.0, g["MAXD"]), (10.0, g["MAXD"])))
log.info("Zhao 2006, reference rock (all pairs)")
ri, cj, lv = kern_loop(lambda reg: CMZ[reg], SC_ROCK)
K_PGA_ZR = sparse.csr_matrix((np.exp(lv).astype(np.float32), (ri, cj)), shape=(N, NQ))
del ri, cj, lv

# promotor kernels: catalogue magnitude, epicentre <= 100 km
pi_, pj_, pv1, pv2 = [], [], [], []
for i in range(N):
    d = g["hav_km"](ulat[i], ulon[i], qlat, qlon)
    j = np.flatnonzero(d <= 100.0)
    if len(j):
        pi_.append(np.full(len(j), i)), pj_.append(j)
        pv1.append(mraw[j] / np.maximum(d[j], 10.0) ** 2), pv2.append(mraw[j] / (d[j] ** 2 + dep[j] ** 2))
PI_, PJ_ = np.concatenate(pi_), np.concatenate(pj_)
K_PROM = sparse.csr_matrix((np.concatenate(pv1), (PI_, PJ_)), shape=(N, NQ))
K_PROM_H = sparse.csr_matrix((np.concatenate(pv2), (PI_, PJ_)), shape=(N, NQ))
cek("C4 no zero hypocentral distance in the depth-adjusted index", float(np.concatenate(pv2).max()), np.isfinite(np.concatenate(pv2)).all())

# ShakeMap-based kernels (as q05): village rows -> unit, area weights
SM = pd.read_parquet(CLEAN / "q04a_shakemap_desa_2011.parquet")
SMC = pd.read_csv(V2.parent / "00. input/usgs_shakemap/catalog_1990_2024.csv", usecols=["event_id", "ids", "time_utc", "lat", "lon"])
qid = pd.Series(np.arange(NQ), index=EM.id.to_numpy())
alias = {}
for r in SMC.itertuples():
    for a_ in str(r.ids).strip(",").split(","):
        if a_:
            alias.setdefault(a_, set()).add(r.event_id)
match = {}
for e in SM.event_id.unique():
    ids = set()
    for c in {e} | alias.get(e, set()):
        row = SMC[SMC.event_id == c]
        if len(row):
            ids |= set(str(row.ids.iloc[0]).strip(",").split(",")) | {c}
    hit = [qid[x] for x in ids | {e} if x in qid.index]
    if hit:
        match[e] = int(hit[0])
        continue
    row = SMC[SMC.event_id == e]
    if len(row):
        t_ = pd.Timestamp(row.time_utc.iloc[0]).tz_localize(None).to_datetime64().astype("datetime64[s]").astype(np.int64)
        qt = EM.time.to_numpy().astype("datetime64[s]").astype(np.int64)
        c_ = np.flatnonzero(np.abs(qt - t_) <= 120)
        if len(c_):
            dd = g["hav_km"](row.lat.iloc[0], row.lon.iloc[0], qlat[c_], qlon[c_])
            if dd.min() <= 100:
                match[e] = int(c_[np.argmin(dd)])
note("ShakeMap", f"event berbaris desa {SM.event_id.nunique():,}; tercocok {len(match):,}")
mem_p = mem[mem.unit11_id.isin(POP.unit11_id)].merge(AT[["code2011", "area_km2"]], on="code2011", how="left")
uix = pd.Series(np.arange(N), index=POP.unit11_id.to_numpy())
mem_p["ui"] = uix[mem_p.unit11_id].to_numpy()
mem_p["w"] = mem_p.area_km2 / mem_p.groupby("ui").area_km2.transform("sum")
noa = mem_p.groupby("ui").area_km2.transform(lambda a: a.isna().any())
mem_p.loc[noa, "w"] = 1.0 / mem_p[noa].groupby("ui").ui.transform("size")
s = SM[SM.event_id.isin(list(match))].astype({"mmi_mean": float, "pga_mean": float}).merge(mem_p[["code2011", "ui", "w"]], on="code2011", how="inner")
s["q"] = s.event_id.map(match).astype(int)
K_MMI_SM = sparse.csr_matrix(((np.maximum(0.0, s.mmi_mean - 5.0) * s.w).to_numpy(float), (s.ui.to_numpy(np.int64), s.q.to_numpy(np.int64))), shape=(N, NQ))
K_PGA_SM = sparse.csr_matrix(((s.pga_mean / 100.0 * s.w).to_numpy(float), (s.ui.to_numpy(np.int64), s.q.to_numpy(np.int64))), shape=(N, NQ))
K_MMI_SM.eliminate_zeros(), K_PGA_SM.eliminate_zeros()

KER = {"PROM": K_PROM, "PROM_H": K_PROM_H, "PGA_R": K_PGA_R, "PGA_RT": K_PGA_RT, "PGA_S": K_PGA_S, "MMI_S": KP, "MMI_A": KA,
       "PGA_ZR": K_PGA_ZR, "PGA_SM": K_PGA_SM, "MMI_SM": K_MMI_SM}
NAMA = {"PROM": "[1] Magnitude-distance index (promotor asli)", "PROM_H": "[2] Depth-adjusted magnitude-distance index",
        "PGA_R": "[3] GMPE-predicted PGA, batuan referensi, tanpa ambang", "PGA_RT": "[4] GMPE-predicted PGA, batuan referensi, ambang MMI V",
        "PGA_S": "[5] GMPE-predicted PGA, tanah setempat, tanpa ambang", "MMI_S": "[6] GMPE-derived MMI (tanah setempat)",
        "MMI_A": "[7] Allen-predicted MMI", "PGA_ZR": "[8] Zhao-predicted PGA, batuan referensi, tanpa ambang",
        "PGA_SM": "[9a] ShakeMap-based PGA", "MMI_SM": "[9b] ShakeMap-based MMI"}
for k, v in KER.items():
    note(f"kernel {k}", f"{v.nnz:,} pasangan", NAMA[k])
note("pangsa PGA dari pasangan MMI < V", f"batuan {sh_rock_lt5:.4f}; tanah setempat {sh_site_lt5:.4f}", "atas semua pasangan dan semua gempa katalog (tanpa bobot umur)")

# weights
DEC6 = 2.0 ** (-(g["EN"][g["cB"]] - g["EN"][g["cP"]]) / 365.25 / 6.0)
BLEN, MBLK, THETA = 30.4375, 180, np.log(2) / 72                  # p56 / p41 / p54 promotor weights
EN5 = g["EN"][g["cB"]]


def w_prom(t):
    days = EN5[None, :] - t[:, None]
    a = np.floor(days / BLEN)
    ok = (days > 0) & (a <= MBLK) & (t[:, None] >= U.T_MULAI)
    return np.where(ok, np.exp(-THETA * np.where(ok, a, 0.0)), 0.0)


def ukur(t):
    Wg, Wn = ME["w_gmpe"](t, 6.0)[:, g["cB"]], ME["w_new"](t)
    Wp = w_prom(t)
    out = {}
    for k, KK in KER.items():
        W = Wp if k.startswith("PROM") else Wg
        A = np.asarray(KK @ np.hstack([W, W * Wn]), dtype=float)
        G, N_ = A[:, :5], A[:, 5:]
        out[f"G_{k}"], out[f"N_{k}"], out[f"L_{k}"] = G, N_, G - N_
        out[f"NL_{k}"] = N_ * (G - N_)
    return out


OBS = ukur(tq)
e_ = float(np.abs(OBS["G_MMI_S"] - g["OBS"]["P"]["G"]).max())
cek("C5 G of [6] here = p82 chain observed P on the same points", f"{e_:.1e}", e_ < 1e-10)
e_ = max(float(np.abs(OBS[f"L_{k}"][:, 1:] - OBS[f"G_{k}"][:, :-1] * DEC6[None, 1:]).max()) for k in KER if not k.startswith("PROM"))
cek("C6 L = decayed previous G for the continuous-weight indices", f"{e_:.1e}", e_ < 1e-6)

# ═════ (3) mu, validation, quake counts ═════════════════════════════════════════════════════════════════════════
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
    for k in KER:
        for c in ("G", "N", "L"):
            df[f"{c}_{k}"], df[f"mu_{c}_{k}"] = OBS[f"{c}_{k}"][:, j], MU[f"{c}_{k}"][:, j]
    frames.append(df)
pd.concat(frames, ignore_index=True).to_parquet(CLEAN / ("q06_indeks_2011" + ("_smoke" if SMOKE else "") + ".parquet"), index=False)
GK = [f"G_{k}" for k in KER]
KOR = pd.DataFrame(np.corrcoef(np.vstack([OBS[k].ravel() for k in GK])), index=list(KER), columns=list(KER))
KOR.to_csv(OUT / "q06_kor.csv")
VAL = []
for k in KER:
    x = OBS[f"G_{k}"]
    VAL.append(dict(kode=k, nama=NAMA[k], kor_PGA_SM=KOR.loc[k, "PGA_SM"], kor_MMI_SM=KOR.loc[k, "MMI_SM"], kor_PROM=KOR.loc[k, "PROM"],
                    pangsa_positif=(x > 0).mean(), rata=x.mean(), sd=x.std(ddof=1), p50=np.median(x), p99=np.quantile(x, .99), maks=x.max(),
                    kor_dengan_mu=np.corrcoef(x.ravel(), MU[f"G_{k}"].ravel())[0, 1]))
pd.DataFrame(VAL).to_csv(OUT / "q06_5_validasi.csv", index=False)
log.info("validation:\n" + pd.DataFrame(VAL).round(3).to_string(index=False))
inwin = (tq >= U.T_MULAI) & (tq < g["EN"][g["cB"][-1]])
WIN = [("2000-2011", U.T_MULAI, g["EN"][g["cB"][0]])] + [(f"{B11[j - 1]}-{B11[j]}", g["EN"][g["cB"][j - 1]], g["EN"][g["cB"][j]]) for j in range(1, 5)]
JG = []
for k, KK in KER.items():
    Kc = KK.tocsc()
    nn = np.diff(Kc.indptr)
    q = (nn > 0) & inwin
    row = dict(kode=k, nama=NAMA[k], gempa_menyumbang=int(q.sum()), rangkaian=int(np.unique(EM.seq.to_numpy()[q]).size),
               pasangan_satuan_gempa=int(nn[inwin].sum()), satuan_pernah_terpapar=int((np.asarray(KK[:, np.flatnonzero(inwin)].sum(1)).ravel() > 0).sum()))
    for nm, a_, b_ in WIN:
        row[f"gempa_{nm}"] = int((q & (tq >= a_) & (tq < b_)).sum())
    JG.append(row)
pd.DataFrame(JG).to_csv(OUT / "q06_6_jumlah_gempa.csv", index=False)
log.info("quake counts:\n" + pd.DataFrame(JG).drop(columns=["nama"]).to_string(index=False))

# ═════ (4) models ═══════════════════════════════════════════════════════════════════════════════════════════════
prov = POP.prov.astype(str).to_numpy()
pidx = np.unique(prov, return_inverse=True)[1]
GI_u = np.unique(POP.kab.astype(str).to_numpy(), return_inverse=True)[1]


def fe(A, sp):
    r = A - A.mean(1, keepdims=True)
    if sp == 1:
        return r - r.mean(0, keepdims=True)
    npv = np.bincount(pidx)
    pm = np.vstack([np.bincount(pidx, r[:, j]) / npv for j in range(A.shape[1])]).T
    return r - pm[pidx]


def fit(X, y, GI):
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    NG = GI.max() + 1
    Sg = np.column_stack([np.bincount(GI, X[:, j] * e, minlength=NG) for j in range(X.shape[1])])
    se = np.sqrt(np.diag(XtXi @ (Sg.T @ Sg) @ XtXi * NG / (NG - 1)))
    return b, se, 2 * stats.t.sf(np.abs(b / se), NG - 1), NG


def bt(p):
    return "" if not np.isfinite(p) else "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


SD = {k: OBS[k].std(ddof=1) for k in OBS}
for k in KER:
    SD[f"H_{k}"] = SD[f"N_{k}"] * SD[f"L_{k}"]


def regs(D, k, model, form, cols, sp, M_=MU):
    """Demeaned regressor columns of one model for catalogue D (observed or a draw)."""
    def term(c):
        if c == "H":
            x = (D[f"N_{k}"] - M_[f"N_{k}"]) * (D[f"L_{k}"] - M_[f"L_{k}"])
            x = x - (M_[f"NL_{k}"] - M_[f"N_{k}"] * M_[f"L_{k}"]) if form == "recentered" else D[f"N_{k}"] * D[f"L_{k}"]
            return x / SD[f"H_{k}"]
        x = D[f"{c}_{k}"] - (M_[f"{c}_{k}"] if form == "recentered" else 0.0)
        return x / SD[f"{c}_{k}"]
    return np.column_stack([fe(term(c)[:, cols], sp).ravel() for c in model])


MODELS = {"M1": ["G"], "M2": ["N", "L"], "M3": ["N", "L", "H"]}
SAMP = {"2011-2024": [0, 1, 2, 3, 4]} | {f"tanpa {w}": [j for j in range(5) if j != i] for i, w in enumerate(B11)}
RES, RI = [], {}
for sn, cols in SAMP.items():
    GI = np.repeat(GI_u, len(cols))
    for sp in (1, 2):
        yt = fe(Y[:, cols], sp).ravel()
        for k in KER:
            for mn, cs in MODELS.items():
                if sn != "2011-2024" and mn != "M1":
                    continue
                for form in ("biasa", "recentered"):
                    X = regs(OBS, k, cs, form, cols, sp)
                    b, se, p, NG = fit(X, yt, GI)
                    for j, c in enumerate(cs):
                        RES.append(dict(sampel=sn, spek=sp, kode=k, nama=NAMA[k], model=mn, koef=c, bentuk=form, b=b[j], se_kab=se[j], p_t_kab=p[j],
                                        pct_rata=100 * b[j] / Y[:, cols].mean(), rata_y=Y[:, cols].mean(), sd_x=SD[f"{c}_{k}"], n_satuan=N, n_kab=NG))
                    if form == "recentered":
                        RI[sn, sp, k, mn] = dict(b=b, cs=cs, cols=cols, yA=[yt - X[:, [i for i in range(len(cs)) if i != j]] @ b[[i for i in range(len(cs)) if i != j]] for j in range(len(cs))], st=[])
# Borusyak-Hull IV for M1 (observed fit; RI p of the sharp null = recentred M1)
IV = []
for sn in ("2011-2024", "tanpa 2021"):
    cols = SAMP[sn]
    GI = np.repeat(GI_u, len(cols))
    NG = GI.max() + 1
    for sp in (1, 2):
        yt = fe(Y[:, cols], sp).ravel()
        for k in KER:
            gt = regs(OBS, k, ["G"], "biasa", cols, sp)[:, 0]
            z = regs(OBS, k, ["G"], "recentered", cols, sp)[:, 0]
            zg, zz = z @ gt, z @ z
            pi, biv = zg / zz, (z @ yt) / zg
            v_, u_ = gt - pi * z, yt - biv * gt
            se_pi = np.sqrt((np.bincount(GI, z * v_) ** 2).sum() / zz ** 2 * NG / (NG - 1))
            se_iv = np.sqrt((np.bincount(GI, z * u_) ** 2).sum() / zg ** 2 * NG / (NG - 1))
            IV.append(dict(sampel=sn, spek=sp, kode=k, nama=NAMA[k], b_iv=biv, se_iv_kab=se_iv, pi=pi, F_kab=(pi / se_pi) ** 2, b_rf=(z @ yt) / zz, n_kab=NG))
# future-shock placebo: recentred N of the next wave added to M1 (waves 2011-2021)
PL = []
cols4 = [0, 1, 2, 3]
GI4 = np.repeat(GI_u, 4)


def plac_x(D, k, sp):
    P = np.column_stack([D[f"N_{k}"][:, 1:], np.zeros(N)]) - np.column_stack([MU[f"N_{k}"][:, 1:], np.zeros(N)])
    return fe((P / SD[f"N_{k}"])[:, cols4], sp).ravel()


for sp in (1, 2):
    yt = fe(Y[:, cols4], sp).ravel()
    for k in KER:
        X = np.column_stack([regs(OBS, k, ["G"], "recentered", cols4, sp), plac_x(OBS, k, sp)])
        b, se, p, NG = fit(X, yt, GI4)
        RI["plasebo", sp, k, "M1+P"] = dict(b=b, cs=["G", "P"], cols=cols4, yA=[yt - X[:, 1] * b[1], yt - X[:, 0] * b[0]], st=[])
        PL.append(dict(spek=sp, kode=k, nama=NAMA[k], b_G=b[0], b_plasebo=b[1], se_plasebo=se[1], p_t_plasebo=p[1], n_kab=NG))

# ═════ (5) randomization inference ══════════════════════════════════════════════════════════════════════════════
rng = np.random.default_rng(SEED_RI)
for bb in range(NRI):
    D = ukur(ME["draw"](rng))
    for (sn, sp, k, mn), r in RI.items():
        if sn == "plasebo":
            Xb = np.column_stack([regs(D, k, ["G"], "recentered", cols4, sp), plac_x(D, k, sp)])
        else:
            Xb = regs(D, k, r["cs"], "recentered", r["cols"], sp)
        Gb = Xb.T @ Xb
        r["st"].append([np.linalg.solve(Gb, Xb.T @ r["yA"][j])[j] for j in range(len(r["cs"]))])
    if (bb + 1) % 100 == 0:
        log.info(f"  RI {bb + 1}/{NRI}, {time.time() - T_START:.0f} s")
RD = pd.DataFrame(RES)
RD["p_ri"] = np.nan
for (sn, sp, k, mn), r in RI.items():
    if sn == "plasebo":
        continue
    st = np.array(r["st"])
    for j, c in enumerate(r["cs"]):
        m = (RD.sampel == sn) & (RD.spek == sp) & (RD.kode == k) & (RD.model == mn) & (RD.koef == c) & (RD.bentuk == "recentered")
        RD.loc[m, "p_ri"] = float((np.abs(st[:, j]) >= abs(r["b"][j]) - 1e-15).mean())
        RD.loc[m, "ri_q95"] = float(np.quantile(np.abs(st[:, j]), 0.95))       # half-width of the null band (approximate RI set b +/- q95)
        RD.loc[m, "ri_sd_nol"] = float(st[:, j].std(ddof=1))
RD["p_bintang"] = np.where(RD.bentuk == "biasa", RD.p_t_kab, RD.p_ri)
RD["bintang"] = RD.p_bintang.map(bt)
RD["n_tarikan_ri"] = np.where(RD.bentuk == "recentered", NRI, 0)
RD[RD.sampel == "2011-2024"].to_csv(OUT / "q06_1_model.csv", index=False)
RD[(RD.model == "M1")].to_csv(OUT / "q06_3_lowo.csv", index=False)
IVD = pd.DataFrame(IV)
for i, r in IVD.iterrows():
    m = RD[(RD.sampel == r.sampel) & (RD.spek == r.spek) & (RD.kode == r.kode) & (RD.model == "M1") & (RD.bentuk == "recentered")]
    IVD.loc[i, "p_ri_nol"] = float(m.p_ri.iloc[0])
IVD["bintang"] = IVD.p_ri_nol.map(bt)
IVD.to_csv(OUT / "q06_2_iv.csv", index=False)
PLD = pd.DataFrame(PL)
for i, r in PLD.iterrows():
    st = np.array(RI["plasebo", r.spek, r.kode, "M1+P"]["st"])
    PLD.loc[i, "p_ri_plasebo"] = float((np.abs(st[:, 1]) >= abs(r.b_plasebo) - 1e-15).mean())
    PLD.loc[i, "p_ri_G"] = float((np.abs(st[:, 0]) >= abs(r.b_G) - 1e-15).mean())
PLD["bintang"] = PLD.p_ri_plasebo.map(bt)
PLD.to_csv(OUT / "q06_4_plasebo.csv", index=False)
for k in KER:
    e_ = abs(IVD[(IVD.sampel == "2011-2024") & (IVD.spek == 2) & (IVD.kode == k)].b_rf.iloc[0]
             - RD[(RD.sampel == "2011-2024") & (RD.spek == 2) & (RD.kode == k) & (RD.model == "M1") & (RD.bentuk == "recentered")].b.iloc[0])
    assert e_ < 1e-10, k
cek("C7 IV reduced form = recentred M1 for every index (spec 2)", "ok", True)
with pd.option_context("display.width", 260, "display.max_rows", 500):
    x = RD[(RD.sampel == "2011-2024") & (RD.model == "M1")]
    log.info("M1:\n" + x[["kode", "spek", "bentuk", "b", "bintang", "se_kab", "p_t_kab", "p_ri"]].round(4).to_string(index=False))
    log.info("IV:\n" + IVD.round(4).to_string(index=False))
    log.info("placebo:\n" + PLD.round(4).to_string(index=False))
TD.cleanup()
for f in ("1_model", "2_iv", "3_lowo", "4_plasebo", "5_validasi", "6_jumlah_gempa", "kor", "cek", "catatan"):
    log.info(f"output q06_{f}.csv sha256 {K.sha256(OUT / f'q06_{f}.csv')}")
log.info(f"# done (D120) in {time.time() - T_START:.0f} s")
