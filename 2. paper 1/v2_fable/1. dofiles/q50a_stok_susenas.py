"""
q50a_stok_susenas.py  (v2_fable; deviation D186, logged BEFORE this code; exposure only, no outcome)
--------------------
ShakeMap exposure stocks of the v8 paper ([9] PGA_SM, [10] MMI_SM; half-life 6 years; quakes since 2000) evaluated at
the Susenas March reference dates, for 2011 units. Reference dates as PAP v5 / q20: 1 March of each year; for
2012-2014 the stock is the mean over 1 March, 1 June, 1 September and 1 December.
The q31 chain (p82 EM catalogue, ShakeMap event matching, q06 area weights) is executed verbatim up to its village-stock
block; weights use the same w_gmpe function with the Susenas dates instead of the PODES enumeration dates.
GATE: with the PODES dates, unit stocks reproduce G_PGA_SM / G_MMI_SM of q17_indeks_semua exactly (as q31 gate C1).
Output: 4. cleandata/q50a_stok_susenas.parquet (unit11_id, year, G_PGA_SM, G_MMI_SM); 2. log/q50a_stok_susenas.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q50a_stok_susenas.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN = V2 / "4. cleandata"
log = K.get_log("q50a_stok_susenas")
log.info("# q50a started (D186)")

# ── q31 front (matching) executed verbatim, with its own log and gate/output left out ──────────────────────────
src = (HERE / "q31_paparan_desa_sm.py").read_text()
a, b = src.index('log = K.get_log("q31_paparan_desa_sm")'), src.index("# ═════ village stocks")
front = src[:a] + "log = LOGQ\n" + src[src.index("\n", a) + 1:b]
front = front.replace('log.info("# q31 started (D151)")', 'log.info("q31 front running inside q50a")')
g = {"__name__": "q31_front", "__file__": str(HERE / "q31_paparan_desa_sm.py"), "LOGQ": log}
exec(compile(front, "q31_front", "exec"), g)
ME, SM, match, AT = g["ME"], g["SM"], g["match"], g["AT"]
tq = ME["tq"]
log.info(f"matched ShakeMap events: {len(match):,}")

s = SM[SM.event_id.isin(list(match))].astype({"mmi_mean": float, "pga_mean": float}).copy()
s["q"] = s.event_id.map(match).astype(int)
s["x_PGA_SM"] = s.pga_mean / 100.0
s["x_MMI_SM"] = np.maximum(0.0, s.mmi_mean - 5.0)
codes = np.unique(AT.code2011.astype(str))
cix = pd.Series(np.arange(len(codes)), index=codes)
s = s[s.code2011.astype(str).isin(cix.index)]
vi = cix[s.code2011.astype(str)].to_numpy()
qi = s.q.to_numpy()

XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
mem = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
mem["code2011"] = mem.code2011.astype(str)
Q17 = pd.read_parquet(CLEAN / "q17_indeks_semua.parquet", columns=["unit11_id", "wave", "G_PGA_SM", "G_MMI_SM"])
mp = mem[mem.unit11_id.isin(Q17.unit11_id.unique())].merge(AT[["code2011", "area_km2"]].astype({"code2011": str}), on="code2011", how="left")
mp["w"] = mp.area_km2 / mp.groupby("unit11_id").area_km2.transform("sum")
noa = mp.groupby("unit11_id").area_km2.transform(lambda x: x.isna().any())
mp.loc[noa, "w"] = 1.0 / mp[noa].groupby("unit11_id").unit11_id.transform("size")
mp["vi"] = cix.reindex(mp.code2011).to_numpy()


def unit_stocks(W: np.ndarray) -> dict:
    """W: quake x date weights -> {index: unit x date array} with q06 area weights (missing village = 0)."""
    out = {}
    for k in ("PGA_SM", "MMI_SM"):
        x = s[f"x_{k}"].to_numpy(float)
        Gv = np.column_stack([np.bincount(vi, x * W[qi, j], minlength=len(codes)) for j in range(W.shape[1])])
        gv = np.where(mp.vi.notna().to_numpy()[:, None], Gv[np.nan_to_num(mp.vi.to_numpy(), nan=0).astype(int)], 0.0)
        df = pd.DataFrame(gv * mp.w.to_numpy()[:, None])
        df["unit11_id"] = mp.unit11_id.to_numpy()
        out[k] = df.groupby("unit11_id").sum()
    return out


# ── GATE: PODES dates reproduce q17 ─────────────────────────────────────────────────────────────────────────────
GP = unit_stocks(ME["w_gmpe"](tq, 6.0))
for k in ("PGA_SM", "MMI_SM"):
    L = GP[k].copy()
    L.columns = U.WAVES
    L = L[U.B11].stack().rename(f"G_{k}_q50a").reset_index().rename(columns={"level_1": "wave"})
    cmp = Q17.merge(L, on=["unit11_id", "wave"], how="left")
    dmax = float(np.nanmax(np.abs(cmp[f"G_{k}"] - cmp[f"G_{k}_q50a"].fillna(0.0))))
    log.info(f"CHECK G0 {k}: PODES-date stocks = q17, max |diff| {dmax:.2e} over {len(cmp):,} unit-waves")
    assert dmax < 1e-9, "gate q17"

# ── Susenas reference dates ─────────────────────────────────────────────────────────────────────────────────────
YEARS = list(range(2012, 2026))
REFD = {y: ([f"{y}-03-01", f"{y}-06-01", f"{y}-09-01", f"{y}-12-01"] if y <= 2014 else [f"{y}-03-01"]) for y in YEARS}
ALLD = np.array([float((pd.Timestamp(d) - U.T0).days) for y in YEARS for d in REFD[y]])
AV = np.zeros((len(ALLD), len(YEARS)))
k_ = 0
for j, y in enumerate(YEARS):
    AV[k_:k_ + len(REFD[y]), j] = 1.0 / len(REFD[y])
    k_ += len(REFD[y])
GS = unit_stocks(ME["w_gmpe"](tq, 6.0, en=ALLD))
OUT = None
for k in ("PGA_SM", "MMI_SM"):
    Y = pd.DataFrame(GS[k].to_numpy() @ AV, index=GS[k].index, columns=YEARS).stack().rename(f"G_{k}").reset_index()
    Y.columns = ["unit11_id", "year", f"G_{k}"]
    OUT = Y if OUT is None else OUT.merge(Y, on=["unit11_id", "year"], validate="1:1")
assert OUT.notna().all().all()
OUT.to_parquet(CLEAN / "q50a_stok_susenas.parquet", index=False, compression="zstd")
log.info(f"written q50a_stok_susenas.parquet: {OUT.unit11_id.nunique():,} units x {len(YEARS)} years; "
         f"mean G_MMI_SM by year {OUT.groupby('year').G_MMI_SM.mean().round(3).to_dict()}")
log.info("# done (D186)")
