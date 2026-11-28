"""
d32_ri_waktu_v3.py  (v2_fable; deviation D17, logged in log_deviasi_v3.md before the run)
------------------
Design-based inference with few earthquakes: randomization of earthquake timing.

Sharp null: no earthquake changes the outcome of any unit at any horizon. Where each earthquake shakes is held fixed
(the set of first-exposed units of every defining earthquake, and the observed pattern of y_fe including censoring);
what is randomized is when: the cohort wave labels (2008-2024) are permuted across the defining earthquakes of the
first-exposure design. For each of 2,000 permutations (seed 20261115) the main statistic is recomputed: dCdH DID_l
with same-province-same-wave comparators, l = 0 and l = 1, all cells and with the overlap rule (>= 30 observed
comparators, re-applied in every draw). Two-sided p = share of draws with |statistic| >= |observed|.
Assumption used: timing is exchangeable across earthquakes; location is not assumed random.

Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta}
Output: 5. output/tables/d32_ri_waktu_v3.csv, 5. output/tables/d32_ri_tarikan_v3.csv; log 2. log/d32_ri_waktu_v3.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d32_ri_waktu_v3.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d31_endogenitas_v3 import dcdh_g  # noqa: E402

log = K.get_log("d32_ri_waktu_v3")
B, SEED, MINC, T = 2000, 20261115, 30, 7

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
Y = L.pivot(index="uid", columns="t", values="y_fe").reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)
U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, G, ep = U1.prov.to_numpy(int), U1.G_fe.to_numpy(int), U1.ep_fe.to_numpy(int)
eps = np.array(sorted(np.unique(ep[G > 0])))
g_of = np.array([np.unique(G[ep == e]) for e in eps])
assert g_of.shape[1] == 1 and (g_of >= 2).all(), "each defining earthquake has one cohort wave, 2008 or later"
g_of = g_of[:, 0]
log.info(f"defining earthquakes {len(eps)}; cohort waves of earthquakes: "
         + str(pd.Series(g_of).map(lambda g: K.WAVES[g - 1]).value_counts().sort_index().to_dict()))
pos = np.searchsorted(eps, np.where(G > 0, ep, eps[0]))
tt = np.arange(1, T + 1)[None, :]


def stat(gvec: np.ndarray) -> dict:
    Gs = np.where(G > 0, gvec[pos], 0)
    D = ((Gs[:, None] > 0) & (tt >= Gs[:, None])).astype(int)
    out = {}
    for minc in (0, MINC):
        o = dcdh_g(Y, D, prov, minc=minc, L_=2, P_=1)
        out[f"l0_m{minc}"] = 100 * o["Effect_1"]
        out[f"l1_m{minc}"] = 100 * o["Effect_2"]
    return out


obs = stat(g_of)
M = pd.read_csv(K.TAB / "d24_utama_v3.csv")
for minc in (0, MINC):
    for h, k in (("l=0", "l0"), ("l=1", "l1")):
        ref = M[(M.desain == "fe") & (M.aturan_overlap == minc) & (M.horizon == h)].b.iloc[0]
        assert abs(obs[f"{k}_m{minc}"] - ref) < 1e-6, (minc, h, obs[f"{k}_m{minc}"], ref)
log.info("check: observed statistics equal d24_utama_v3.csv: " + str({k: round(v, 3) for k, v in obs.items()}))

rng = np.random.default_rng(SEED)
draws = []
for b in range(B):
    draws.append(stat(rng.permutation(g_of)))
    if (b + 1) % 500 == 0:
        log.info(f"  {b + 1}/{B} permutations")
DR = pd.DataFrame(draws)
DR.to_csv(K.TAB / "d32_ri_tarikan_v3.csv", index=False)
rows = []
for k, v in obs.items():
    d = DR[k].to_numpy(float)
    ok = np.isfinite(d)
    rows.append(dict(statistik=k, horizon=k[:2].replace("l", "l="), aturan_overlap=int(k.split("m")[1]), teramati=v,
                     tarikan=int(ok.sum()), rata_tarikan=d[ok].mean(), sd_tarikan=d[ok].std(ddof=1),
                     q025=np.quantile(d[ok], 0.025), q975=np.quantile(d[ok], 0.975),
                     p_dua_sisi=float((np.abs(d[ok]) >= abs(v) - 1e-12).mean()),
                     p_dua_sisi_terpusat=float((np.abs(d[ok] - d[ok].mean()) >= abs(v - d[ok].mean()) - 1e-12).mean())))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d32_ri_waktu_v3.csv", index=False)
log.info(f"randomization of earthquake timing, {B} permutations, seed {SEED} (pp):\n" + R.round(3).to_string(index=False))
log.info("# done")
