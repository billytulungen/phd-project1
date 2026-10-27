"""
27b_price_shock_wave_a3.py
--------------------------
World price shocks of each unit's 2005 leading commodity, aligned to the PODES recall windows (PAP v3, commodity
positive control). No outcome data are read.

Input:  00. input/pink_sheet/CMO-Historical-Data-Monthly.xlsx (from gis/07h_pink_sheet_download.py),
        4. cleandata/commodity2005_unit_a3.csv (09c_), panel_poly2005_a3.dta
Output: 4. cleandata/price_shock_wave_a3.dta (id_parent_2005, wave_num, year_podes, comm05, comm_group, lnp, s_win,
        s_lead, s_lag), 4. cleandata/price_commodity_wave_a3.csv (commodity x wave series, for the placebo permutations)

Definitions (fixed in PAP v3):
  - lnp_ct  = log of the mean nominal USD world price over the 12 recall-window months [WIN, ENUM) of wave t.
  - s_win   = lnp_ct minus its mean over the seven waves (commodity c); 0 for units whose commodity has no world price
              (comm_group 'unpriced'); missing when the commodity is missing.
  - s_lead  = same for the 12 months after enumeration [ENUM, ENUM + 12) (placebo); s_lag for [WIN - 12, WIN).
  - Series: palm oil 'Palm oil'; rubber 'Rubber, TSR20' (Indonesian grade; RSS3 if TSR20 has gaps); cocoa 'Cocoa';
    coffee 'Coffee, Robusta'; coconut 'Coconut oil'; tobacco 'Tobacco, US import u.v.'; sugar 'Sugar, world';
    maize 'Maize'; rice 'Rice, Thai 5%'; tea 'Tea, avg 3 auctions'.
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from podes_windows import ENUM, WAVES, WIDX, WIN  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
XL = PROJECT_ROOT / "00. input" / "pink_sheet" / "CMO-Historical-Data-Monthly.xlsx"
SERIES = {"palm_oil": ["Palm oil"], "rubber": ["Rubber, TSR20 **", "Rubber, RSS3"], "cocoa": ["Cocoa"],
          "coffee": ["Coffee, Robusta"], "coconut": ["Coconut oil"], "tobacco": ["Tobacco, US import u.v."],
          "sugar": ["Sugar, world"], "maize": ["Maize"], "rice": ["Rice, Thai 5%"], "tea": ["Tea, avg 3 auctions"]}

m = pd.read_excel(XL, "Monthly Prices", header=None)
names = [str(x).strip() for x in m.iloc[4].tolist()]
D = m.iloc[6:].copy()
D.columns = ["month"] + names[1:]
D["date"] = pd.to_datetime(D.month.astype(str).str.replace("M", "-") + "-01")
D = D.set_index("date")


def window_mean(s: pd.Series, a: pd.Timestamp, b: pd.Timestamp) -> float:
    w = s[(s.index >= a) & (s.index < b)]
    assert len(w) == 12 and w.notna().all(), f"{s.name}: incomplete window {a.date()}-{b.date()}"
    return float(w.mean())


rows = []
for c, cands in SERIES.items():
    for col in cands:
        s = pd.to_numeric(D[col], errors="coerce")
        s.name = col
        try:
            vals = {t: (window_mean(s, WIN[t], ENUM[t]), window_mean(s, ENUM[t], ENUM[t] + pd.DateOffset(months=12)),
                        window_mean(s, WIN[t] - pd.DateOffset(months=12), WIN[t])) for t in WAVES}
            break
        except AssertionError as e:
            log.warning(f"{c}: {e}; trying next series")
    else:
        raise SystemExit(f"ERROR: no complete series for {c}")
    for t, (w, ld, lg) in vals.items():
        rows.append({"comm05": c, "series": col, "year_podes": t, "p_win": w, "p_lead": ld, "p_lag": lg})
P = pd.DataFrame(rows)
for v, out in [("p_win", "s_win"), ("p_lead", "s_lead"), ("p_lag", "s_lag")]:
    P["ln_" + v] = np.log(P[v])
    P[out] = P["ln_" + v] - P.groupby("comm05")["ln_" + v].transform("mean")
P.to_csv(CD / "price_commodity_wave_a3.csv", index=False)
log.info("demeaned log window price by commodity x wave:\n"
         + P.pivot(index="comm05", columns="year_podes", values="s_win").round(2).to_string())

U = pd.read_csv(CD / "commodity2005_unit_a3.csv", dtype={"id_parent_2005": str})
pan = pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005", "wave_num", "year_podes"])
pan["id_parent_2005"] = pan.id_parent_2005.astype(str)
X = pan.merge(U[["id_parent_2005", "comm05", "comm_group"]], on="id_parent_2005", how="left", validate="m:1")
X = X.merge(P[["comm05", "year_podes", "ln_p_win", "s_win", "s_lead", "s_lag"]], on=["comm05", "year_podes"], how="left")
for v in ["s_win", "s_lead", "s_lag"]:
    X.loc[X.comm_group == "unpriced", v] = 0.0
X = X.rename(columns={"ln_p_win": "lnp"})
assert len(X) == len(pan)
log.info(f"unit-waves {len(X):,}; s_win observed {X.s_win.notna().mean():.1%}; "
         f"SD of s_win among export-tree unit-waves {X.loc[X.comm_group == 'export_tree', 's_win'].std():.3f}")
X.to_stata(CD / "price_shock_wave_a3.dta", write_index=False, version=118,
           variable_labels={"s_win": "log world price, 2005 commodity, recall window, demeaned (PRIMARY)",
                            "s_lead": "same, 12 months after enumeration (placebo)", "s_lag": "same, 12 months before window",
                            "lnp": "log mean world price over recall window (USD)"})
log.info("saved price_shock_wave_a3.dta and price_commodity_wave_a3.csv")
