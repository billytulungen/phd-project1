"""
d13_dcdh.py  (v2_fable, deviation D4)
-----------
Hand implementation of the de Chaisemartin-D'Haultfoeuille DID_l estimator (did_multiplegt_dyn) for a binary
treatment, switchers in only, no controls, optional trends_nonparam(cell), unit weights. Used by
d13_kisi_spesifikasi_v3.py so that the specification grid and its leave-one-earthquake-out jackknife run in seconds.
Validated against did_multiplegt_dyn output in d11_hasil_v3.csv (see validate()).

For switcher i with first switch F_i (first period with D != D_i1, D_i1 = 0):
  Effect_l  = mean_i [ (Y_{F-1+l} - Y_{F-1}) - mean_{c in C_il} (Y_{F-1+l} - Y_{F-1}) ]
  Placebo_l = mean_i [ (Y_{F-1-l} - Y_{F-1}) - mean_{c in C_il} (Y_{F-1-l} - Y_{F-1}) ]
C_il = units with the same baseline treatment (0), same cell, not yet switched at F-1+l, outcome observed at the
periods used. Averages are over switchers with both outcomes observed and at least one control.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def dcdh(Y: np.ndarray, D: np.ndarray, cell: np.ndarray, L: int = 3, P: int = 2,
         placebo_controls: str = "effect") -> dict:
    """Y, D: (n_units, T) arrays (Y may hold NaN); cell: (n_units,) or (n_units, T) codes (a time-varying cell is
    read at F-1 for switchers and controls alike). Returns dict of estimates and N."""
    n, T = Y.shape
    D1 = D[:, 0]
    chg = (D != D1[:, None])
    F = np.where(chg.any(1), chg.argmax(1), T + 99)          # 0-based first switch period; T+99 = never
    sw = (D1 == 0) & (F < T) & (F >= 1)
    base0 = D1 == 0
    out = {}
    cell2 = cell if cell.ndim == 2 else np.repeat(cell[:, None], T, axis=1)   # time-varying cells allowed
    for kind, rng in (("Effect", range(1, L + 1)), ("Placebo", range(1, P + 1))):
        for l in rng:
            num = 0.0; den = 0
            for f in np.unique(F[sw]):
                a = f - 1                                       # reference period F-1
                b = f - 1 + l if kind == "Effect" else f - 1 - l
                lim = f - 1 + l                                 # controls not yet switched at F-1+l
                if b < 0 or b >= T or lim >= T:
                    continue
                if kind == "Placebo" and placebo_controls == "effect" and f - 1 + l >= T:
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy)
                if kind == "Placebo":                           # placebo sample = units also observed at F-1+l
                    ok &= np.isfinite(Y[:, lim])
                s_i = sw & (F == f) & ok
                c_i = base0 & (F > lim) & ok
                ca = cell2[:, a]                                # cell measured at the reference period F-1
                for c in np.unique(ca[s_i]):
                    s = s_i & (ca == c)
                    if not s.any():
                        continue
                    cc = c_i & (ca == c)
                    if not cc.any():
                        continue
                    num += s.sum() * (dy[s].mean() - dy[cc].mean())
                    den += int(s.sum())
            out[f"{kind}_{l}"] = num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
    return out


def panel_arrays(L: pd.DataFrame, ycol: str, dcol: str, cellcol: str | None):
    """long panel (uid, t, ...) -> arrays ordered by uid, t = 1..T"""
    Y = L.pivot(index="uid", columns="t", values=ycol).sort_index()
    D = L.pivot(index="uid", columns="t", values=dcol).reindex(Y.index)
    cell = (L.groupby("uid")[cellcol].first().reindex(Y.index).to_numpy() if cellcol
            else np.zeros(len(Y), int))
    return Y.to_numpy(float), D.to_numpy(int), cell, Y.index.to_numpy()
