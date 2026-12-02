"""
q31_paparan_desa_sm.py  (v2_fable; deviation D151, logged BEFORE this code)
----------------------
ShakeMap exposure stocks per 2011 VILLAGE for all seven PODES waves (2005, 2008, 2011, 2014, 2018, 2021, 2024), so that
units of any base year (q32) can be given exposure as an area-weighted mean of their 2011 member villages.
  [9]  PGA_SM: pga_mean / 100 (g);  [10] MMI_SM: max(0, mmi_mean - 5); weights 2^(-age/6), quakes since 2000, evaluated
  at the enumeration starts (p73_umum.EN); new shocks N for the five 2011-2024 waves (q06 w_new).
Event matching (ShakeMap event -> Mw catalogue EM) and weights are those of q06: the p82 chain is executed with three
injected points only (EM, ME are point-independent), then the q06 "ShakeMap-based kernels" matching block is copied.
GATE C1: village stocks aggregated with the q06 area weights reproduce G_PGA_SM / G_MMI_SM of q17_indeks_semua exactly.
Output: 4. cleandata/q31_paparan_desa_sm.parquet (code2011, wave, G_*, N_*, area_km2); 2. log/q31_paparan_desa_sm.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q31_paparan_desa_sm.py"
"""
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
log = K.get_log("q31_paparan_desa_sm")
log.info("# q31 started (D151)")
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


AT = pd.read_parquet(CLEAN / "q03_atribut_desa_2011.parquet", columns=["code2011", "area_km2", "lon", "lat"])
pts = AT.dropna(subset=["lon", "lat"]).head(3)
# ═════ p82 chain (as q06) on three points: EM, ME, matching helpers ═══════════════════════════════════════════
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
assert P82.count(END) == 1 and all(P82.count(a) == 1 for a in REPL)
src = P82[:P82.index(END)]
for a, b in REPL.items():
    src = src.replace(a, b)
import q00_mw_scordilis as MWS  # noqa: E402
src = MWS.patch(src)
TD = tempfile.TemporaryDirectory()
S_INJ = dict(uid=np.arange(len(pts)), lat_r=np.radians(pts.lat.to_numpy()), lon_r=np.radians(pts.lon.to_numpy()))
g = {"__name__": "p82_exec", "__file__": str(HERE / "p82_ukuran_pusgen.py"), "LOGQ": log, "SCR": Path(TD.name), "S_INJ": S_INJ}
log.info("executing p82 source (top to its mu segment) on 3 points, for EM / ME only")
exec(compile(src, "p82_ukuran_pusgen_segment", "exec"), g)
EM, ME = g["EM"], g["ME"]["P"]
NQ = len(EM)
qlat, qlon = EM.latitude.to_numpy(), EM.longitude.to_numpy()
tq = ME["tq"]
log.info(f"Mw catalogue EM: {NQ:,} quakes")

# ═════ q06 ShakeMap matching block (copied) ═══════════════════════════════════════════════════════════════════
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
log.info(f"ShakeMap events with village rows {SM.event_id.nunique():,}; matched {len(match):,}")

# ═════ village stocks ═════════════════════════════════════════════════════════════════════════════════════════
Wg = ME["w_gmpe"](tq, 6.0)                      # NQ x 7 (p73 WAVES)
Wn = ME["w_new"](tq)                            # NQ x 5 (2011-2024)
cB = list(U.cB)
assert Wg.shape == (NQ, len(U.WAVES)) and Wn.shape == (NQ, len(cB))
s = SM[SM.event_id.isin(list(match))].astype({"mmi_mean": float, "pga_mean": float}).copy()
s["q"] = s.event_id.map(match).astype(int)
s["x_PGA_SM"] = s.pga_mean / 100.0
s["x_MMI_SM"] = np.maximum(0.0, s.mmi_mean - 5.0)
codes = np.unique(AT.code2011.astype(str))
cix = pd.Series(np.arange(len(codes)), index=codes)
s = s[s.code2011.astype(str).isin(cix.index)]
vi = cix[s.code2011.astype(str)].to_numpy()
rows = []
OUTP = {}
for k in ("PGA_SM", "MMI_SM"):
    x = s[f"x_{k}"].to_numpy(float)
    Gv = np.column_stack([np.bincount(vi, x * Wg[s.q.to_numpy(), j], minlength=len(codes)) for j in range(len(U.WAVES))])
    Nv = np.column_stack([np.bincount(vi, x * Wg[s.q.to_numpy(), cB[j]] * Wn[s.q.to_numpy(), j], minlength=len(codes))
                          for j in range(len(cB))])
    OUTP[k] = (Gv, Nv)
L = []
for j, w in enumerate(U.WAVES):
    d = pd.DataFrame({"code2011": codes, "wave": w})
    for k, (Gv, Nv) in OUTP.items():
        d[f"G_{k}"] = Gv[:, j]
        d[f"N_{k}"] = Nv[:, cB.index(j)] if j in cB else np.nan
    L.append(d)
VG = pd.concat(L, ignore_index=True).merge(AT[["code2011", "area_km2"]].astype({"code2011": str}), on="code2011", how="left")

# ═════ GATE C1: aggregate to 2011 units with q06 area weights = q17 ═══════════════════════════════════════════
XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
mem = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
mem["code2011"] = mem.code2011.astype(str)
Q17 = pd.read_parquet(CLEAN / "q17_indeks_semua.parquet", columns=["unit11_id", "wave", "G_PGA_SM", "G_MMI_SM", "N_PGA_SM", "N_MMI_SM"])
mp = mem[mem.unit11_id.isin(Q17.unit11_id.unique())].merge(AT[["code2011", "area_km2"]].astype({"code2011": str}), on="code2011", how="left")
mp["w"] = mp.area_km2 / mp.groupby("unit11_id").area_km2.transform("sum")
noa = mp.groupby("unit11_id").area_km2.transform(lambda a: a.isna().any())
mp.loc[noa, "w"] = 1.0 / mp[noa].groupby("unit11_id").unit11_id.transform("size")
agg = mp.merge(VG[VG.wave.isin(U.B11)].drop(columns="area_km2"), on="code2011", how="left")
for c in ["G_PGA_SM", "G_MMI_SM", "N_PGA_SM", "N_MMI_SM"]:
    agg[c] = agg[c].fillna(0.0) * agg.w
UA = agg.groupby(["unit11_id", "wave"])[["G_PGA_SM", "G_MMI_SM", "N_PGA_SM", "N_MMI_SM"]].sum().reset_index()
cmp = Q17.merge(UA, on=["unit11_id", "wave"], how="left", suffixes=("_q17", "_q31"))
for c in ["G_PGA_SM", "G_MMI_SM", "N_PGA_SM", "N_MMI_SM"]:
    dmax = float(np.nanmax(np.abs(cmp[f"{c}_q17"] - cmp[f"{c}_q31"].fillna(0.0))))
    cek(f"C1 {c}: village stocks aggregated = q17", f"max |diff| {dmax:.2e} over {len(cmp):,} unit-waves", dmax < 1e-9)
VG.to_parquet(CLEAN / "q31_paparan_desa_sm.parquet", index=False, compression="zstd")
log.info(f"written q31_paparan_desa_sm.parquet: {VG.code2011.nunique():,} villages x {len(U.WAVES)} waves; "
         f"mean G_PGA_SM by wave {VG.groupby('wave').G_PGA_SM.mean().round(4).to_dict()}")
pd.DataFrame(CEK).to_csv(TAB / "q31_cek.csv", index=False)
log.info(f"checks: {len(CEK)} passed\n# done (D151)")
