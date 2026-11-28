"""
d17_input_pretrends_v3.py  (v2_fable, deviation D6, exploratory)
-------------------------
Builds the inputs of Roth's `pretrends` (d17_pretrends_v3.R): event-study coefficients and covariance for
  L1, L3  : PAP v3 main event study, b and jackknife V read from the frozen d02_honestdid_bV_v3.csv (not recomputed);
  AB7_C1  : absorbing exposure, MMI >= VII, dCdH within province (d13 grid);
  AB7_C5  : absorbing exposure, MMI >= VII, dCdH within province x outcome at F-1 (strongest D5 cell).
For the dCdH cells: t = -3, -2 are Placebo_2, Placebo_1 (backward differences = ordinary event-study coefficients
relative to t = -1); t = 0, 1 are Effect_1, Effect_2. Covariance: leave-one-earthquake-out jackknife,
(E-1)/E sum (theta_-e - mean)(theta_-e - mean)', over earthquakes that contribute to at least one coefficient.
Output: 5. output/tables/d17_input_pretrends_v3.csv (long: set, t, b, then V row)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
import d13_kisi_spesifikasi_v3 as G13  # noqa: E402

log = K.get_log("d17_input_pretrends_v3")
rows = []

F = pd.read_csv(K.TAB / "d02_honestdid_bV_v3.csv")
tmap = {"lead_m4": -4, "lead_m3": -3, "lead_m2": -2, "tau": 0}
for h, d in F.groupby("himpunan"):
    d = d.sort_values("urut")
    k = len(d)
    V = d[[f"V_{j}" for j in range(1, k + 1)]].to_numpy(float)
    for i, r in enumerate(d.itertuples()):
        rows.append(dict(set=h, t=tmap[r.koef], b=r.b, E=int(r.n_episode), **{f"V{j + 1}": V[i, j] for j in range(k)}))

Y, D, ep_def = G13.build("AB", 7.0)
yc = np.where(np.isnan(Y), -1, (Y > 0).astype(int))
cell_c5 = np.stack([pd.factorize(pd.Series(list(zip(G13.prov, yc[:, t]))))[0] for t in range(Y.shape[1])], 1)
order = [("Placebo_2", -3), ("Placebo_1", -2), ("Effect_1", 0), ("Effect_2", 1)]
for name, cell in (("AB7_C1", G13.prov), ("AB7_C5", cell_c5)):
    full, reps, E_star, cnt = G13.jackknife(Y, D, cell, ep_def)
    b = np.array([full[k] for k, _ in order])
    R = np.array([[reps[e][k] for k, _ in order] for e in reps])
    contrib = (np.abs(R - b) > 1e-8).any(1)
    Rc = R[contrib]
    dev = Rc - Rc.mean(0)
    V = (len(Rc) - 1) / len(Rc) * dev.T @ dev
    log.info(f"{name}: b (pp) {np.round(100 * b, 3).tolist()}; jackknife SE (pp) "
             f"{np.round(100 * np.sqrt(np.diag(V)), 3).tolist()}; earthquakes contributing {int(contrib.sum())}; "
             f"eigenvalues of V {np.round(np.linalg.eigvalsh(V), 10).tolist()}")
    for i, (k, t) in enumerate(order):
        rows.append(dict(set=name, t=t, b=b[i], E=int(contrib.sum()), **{f"V{j + 1}": V[i, j] for j in range(4)}))

OUT = pd.DataFrame(rows)
OUT.to_csv(K.TAB / "d17_input_pretrends_v3.csv", index=False)
log.info("\n" + OUT.to_string(index=False))
log.info("# done")
