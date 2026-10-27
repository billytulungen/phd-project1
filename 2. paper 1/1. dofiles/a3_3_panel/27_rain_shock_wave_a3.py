"""
27_rain_shock_wave_a3.py
------------------------
Rainfall shocks per unit and PODES wave, aligned to the conflict recall window, for the positive-control test
(PAP v3). No outcome data are read here.

Input:  4. cleandata/chirps_unit_month_a3.parquet, chirps_unit_fallback_a3.csv, panel_poly2005_a3.dta (ids, prov, kab)
Output: 4. cleandata/rain_shock_wave_a3.dta   unit x wave (id_parent_2005, wave_num, year_podes, rain shocks)
        4. cleandata/rain_baseyear_z_a3.dta   unit x base year (1982-2004) x season type: z of the primary season
                                              measure in each base year, used to simulate placebo rainfall for the MDE

Definitions (fixed in PAP v3; the primary measure is z_ws):
  - z_ws      : wet-season rainfall inside the recall window [WIN, ENUM): months Nov(t-1)..Apr(t) that fall in the
                window (Nov-Apr for May/June enumeration; Nov-Mar for the April enumerations of 2011 and 2014),
                as a z-score against the same calendar months in 1982-2004 (23 seasons), unit by unit.
  - z_ws_lag  : the previous wet season Nov(t-2)..Apr(t-1), same climatology rule (secondary).
  - z_ws_lead : the next wet season Nov(t)..Apr(t+1), after enumeration; a placebo that cannot affect reported conflict.
  - z_win12   : all 12 recall-window months (descriptive).
  - drought_ws / wet_ws : z_ws < -1 / z_ws > 1.
  - rain_far  : unit assigned a land cell more than 25 km away in 26_ (small islands).
Notes:
  - Diagnostics logged without outcomes: distribution of z_ws by wave, share of drought cells by wave and island, and
    the share of z_ws variance left after unit + province x wave and unit + district x wave fixed effects.
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from podes_windows import ENUM, WAVES, WIDX, WIN, ym  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
BASE_YEARS = range(1982, 2005)
YM0 = ym(pd.Timestamp("1981-01-01"))

r = pd.read_parquet(CD / "chirps_unit_month_a3.parquet")
r["unit_id2005"] = r.unit_id2005.astype(str)
units = np.sort(r.unit_id2005.unique())
A = (r.pivot(index="unit_id2005", columns="ym", values="prcp").reindex(units)).to_numpy(np.float64)
cols = np.sort(r.ym.unique())
assert cols[0] == YM0 and np.all(np.diff(cols) == 1) and not np.isnan(A).any()
log.info(f"rain matrix: {A.shape[0]:,} units x {A.shape[1]} months")


def col(y: int, m: int) -> int:
    c = (y - 1960) * 12 + m - 1 - YM0
    assert 0 <= c < A.shape[1], f"month {y}-{m:02d} outside data"
    return c


def months_between(y0: int, m0: int, y1: int, m1: int) -> list[tuple[int, int]]:
    out, y, m = [], y0, m0
    while (y, m) <= (y1, m1):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def season_total(months: list[tuple[int, int]], shift: int = 0) -> np.ndarray:
    return A[:, [col(y - shift, m) for y, m in months]].sum(axis=1)


def zscore(months: list[tuple[int, int]], ref_year: int) -> tuple[np.ndarray, np.ndarray]:
    """Total over `months` and its z against the same calendar months shifted to each base year.
    ref_year = calendar year of the last month in `months`; base season b has its last month in year b."""
    tot = season_total(months)
    clim = np.column_stack([season_total(months, shift=ref_year - b) for b in BASE_YEARS])
    mu, sd = clim.mean(axis=1), clim.std(axis=1, ddof=1)
    assert (sd > 0).all()
    return tot, (tot - mu) / sd


win_months = {t: [(d.year, d.month) for d in pd.date_range(WIN[t], ENUM[t] - pd.Timedelta(days=1), freq="MS")]
              for t in WAVES}
rows = []
season_type = {}
for t in WAVES:
    W = set(win_months[t])
    ws = [ym_ for ym_ in months_between(t - 1, 11, t, 4) if ym_ in W]
    season_type[t] = "novmar" if ws[-1] == (t, 3) else "novapr"
    assert len(ws) in (5, 6), f"wave {t}: wet season months {ws}"
    tot, z = zscore(ws, ref_year=t)
    _, zlag = zscore(months_between(t - 2, 11, t - 1, 4), ref_year=t - 1)
    _, zlead = zscore(months_between(t, 11, t + 1, 4), ref_year=t + 1)
    wm = win_months[t]
    _, zwin = zscore(wm, ref_year=wm[-1][0])
    assert (pd.Timestamp(t, 11, 1) >= ENUM[t]), "lead season must start after enumeration"
    rows.append(pd.DataFrame({"id_parent_2005": units, "wave_num": WIDX[t] + 2, "year_podes": t, "rain_ws": tot,
                              "z_ws": z, "z_ws_lag": zlag, "z_ws_lead": zlead, "z_win12": zwin,
                              "n_months_ws": len(ws)}))
    log.info(f"wave {t}: wet season {ws[0][0]}-{ws[0][1]:02d}..{ws[-1][0]}-{ws[-1][1]:02d} ({len(ws)} mo, {season_type[t]}); "
             f"z_ws mean {z.mean():+.2f} sd {z.std():.2f}; share z<-1 {np.mean(z < -1):.1%}, z>1 {np.mean(z > 1):.1%}")
R = pd.concat(rows, ignore_index=True)
R["drought_ws"] = (R.z_ws < -1).astype("int8")
R["wet_ws"] = (R.z_ws > 1).astype("int8")
fb = pd.read_csv(CD / "chirps_unit_fallback_a3.csv", dtype={"unit_id2005": str})
R["rain_far"] = R.id_parent_2005.isin(fb[fb.km_to_land_cell > 25].unit_id2005).astype("int8")
log.info(f"rain_far units: {R[R.rain_far == 1].id_parent_2005.nunique()}")

# ── diagnostics without outcomes ─────────────────────────────────────────────
pan = pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005", "wave_num", "prov2", "kab4"])
pan["id_parent_2005"] = pan.id_parent_2005.astype(str)
D = pan.merge(R[["id_parent_2005", "wave_num", "z_ws"]], on=["id_parent_2005", "wave_num"], how="left", validate="1:1")
assert D.z_ws.notna().all(), "panel unit-waves without rainfall"
D = D[D.wave_num >= 2]
ISL = {"1": "Sumatra", "3": "Jawa", "5": "Bali-NT", "6": "Kalimantan", "7": "Sulawesi", "8": "Maluku", "9": "Papua"}
D["island"] = D.prov2.astype(str).str.zfill(2).str[0].map(ISL)
log.info("share of unit-waves with z_ws < -1, by wave x island:\n"
         + (D.assign(dr=D.z_ws < -1).pivot_table(index="island", columns="wave_num", values="dr", aggfunc="mean")
            .round(3).to_string()))


def resid_share(df: pd.DataFrame, g2: str, iters: int = 200) -> float:
    """Variance share of z_ws left after unit FE + g2 FE (alternating projections)."""
    y = df.z_ws.to_numpy().copy()
    u = pd.factorize(df.id_parent_2005)[0]
    g = pd.factorize(df[g2])[0]
    v0 = y.var()
    for _ in range(iters):
        y -= (np.bincount(u, y) / np.bincount(u))[u]
        y -= (np.bincount(g, y) / np.bincount(g))[g]
    return y.var() / v0


D["prov_wave"] = D.prov2.astype(str) + "_" + D.wave_num.astype(str)
D["kab_wave"] = D.kab4.astype(str) + "_" + D.wave_num.astype(str)
log.info(f"z_ws variance share left after unit + province x wave FE: {resid_share(D, 'prov_wave'):.3f}; "
         f"after unit + district x wave FE: {resid_share(D, 'kab_wave'):.3f}")

R.to_stata(CD / "rain_shock_wave_a3.dta", write_index=False, version=118,
           variable_labels={"z_ws": "wet-season rain in recall window, z vs 1982-2004 (PRIMARY)",
                            "z_ws_lag": "previous wet season Nov(t-2)-Apr(t-1), z", "z_ws_lead": "next wet season after enumeration, z (placebo)",
                            "z_win12": "12-month recall-window rain, z", "rain_ws": "wet-season rain in recall window, mm",
                            "drought_ws": "z_ws < -1", "wet_ws": "z_ws > 1", "rain_far": "nearest land cell > 25 km (small island)"})
log.info(f"saved rain_shock_wave_a3.dta: {len(R):,} unit-waves")

# base-year z of the primary measure, for the placebo-rainfall MDE simulation
B = []
for st, (m_end, ref_t) in {"novapr": (4, 2008), "novmar": (3, 2011)}.items():
    ws = months_between(ref_t - 1, 11, ref_t, m_end)
    clim = np.column_stack([season_total(ws, shift=ref_t - b) for b in BASE_YEARS])
    zb = (clim - clim.mean(axis=1, keepdims=True)) / clim.std(axis=1, ddof=1, keepdims=True)
    for j, b in enumerate(BASE_YEARS):
        B.append(pd.DataFrame({"id_parent_2005": units, "base_year": b, "season_type": st, "z_sim": zb[:, j]}))
B = pd.concat(B, ignore_index=True)
B.to_stata(CD / "rain_baseyear_z_a3.dta", write_index=False, version=118,
           variable_labels={"z_sim": "z of the primary wet-season measure in a 1982-2004 base year",
                            "season_type": "novapr (May/June enumeration) or novmar (April 2011, 2014)"})
log.info(f"saved rain_baseyear_z_a3.dta: {len(B):,} rows; season type by wave: {season_type}")
