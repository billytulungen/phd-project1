"""
z_audit_02b_cek_simulasi.py  (v2_fable, independent estimator audit, 13 Nov 2026)
----------------------------
Sanity check of the coverage simulation in z_audit_02_ri.py: with the same procedure (placebo distribution centred on
its mean, 95% quantile of absolute deviations), coverage must approach 0.95 as the number of placebo cells per
episode grows. iid normal contrasts (the most favourable case), 7 episodes, scales as in CAS26 or all equal.
No data are read.

Output: 5. output/tables/z_audit_02b_cek_simulasi.csv; log 2. log/z_audit_02b_cek_simulasi.log
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import z_audit_00_inti as Z  # noqa: E402

log = Z.get_log("z_audit_02b_cek_simulasi")
rng = np.random.default_rng(20261113)
SCALES = {"CAS26": np.array([3.6, 6.8, 1.0, 3.6, 8.2, 1.6, 3.7]), "sama": np.ones(7) * 4.0}
NREP, NDRAW = 4000, 4000
rows = []
for nm, s in SCALES.items():
    for m in (4, 5, 10, 30, 100):
        cov = 0
        wid = 0.0
        for _ in range(NREP):
            act = rng.normal(0, s)
            ref = rng.normal(0, s[:, None], (7, m))
            pick = rng.integers(0, m, (NDRAW, 7))
            dist = ref[np.arange(7)[None, :], pick].mean(axis=1)
            mu = dist.mean()
            q = np.quantile(np.abs(dist - mu), 0.95)
            cov += abs(act.mean() - mu) <= q
            wid += 2 * q
        rows.append(dict(skala=nm, sel_plasebo_per_episode=m, cakupan=cov / NREP, lebar_pp=wid / NREP,
                         lebar_benar_pp=2 * 1.959964 * np.sqrt((s ** 2).sum()) / 7))
R = pd.DataFrame(rows)
R.to_csv(Z.TAB / "z_audit_02b_cek_simulasi.csv", index=False)
log.info("coverage of the placebo-distribution interval by number of placebo cells per episode (nominal 0.95; MC se ~0.004):\n"
         + R.round(4).to_string(index=False))
