"""
d37_att_agregat_v4.py  (v2_fable; deviation D21, logged in log_deviasi_v3.md 09:49 before this code)
---------------------
Overall ATT of the A1 main specification (dCdH-P FE, KRB 3-4, MMI >= VI, province cells): switcher-weighted
average of the l = 0 and l = 1 effects, ATT = (N_0 * DID_0 + N_1 * DID_1) / (N_0 + N_1), overlap 30 (main) and all
cells. Inference: CV3 leave-one-earthquake-out t(16); time recentering on the d34 draws (same npz; conditional RI on
draws with switchers within +-25% of observed = main, unconditional beside).
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d34_tarikan_waktu_v4.npz, d34_mu_v4.parquet}
Output: 5. output/tables/d37_att_agregat_v4.csv ; log 2. log/d37_att_agregat_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d37_att_agregat_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d31_endogenitas_v3 import dcdh_g  # noqa: E402

log = K.get_log("d37_att_agregat_v4")
T, MINC, ESTAR, TOL, SEED = 7, 30, 17, 1e-8, 20261115
TQ = stats.t.ppf(0.975, ESTAR - 1)

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, ep = U1.prov.to_numpy(int), U1.ep_fe.to_numpy(int)
Yraw, Y0, D0 = wide("y"), wide("y_fe"), wide("d_fe").astype(int)
ti = np.arange(T)[None, :]


def att(r: dict) -> float:
    n0, n1 = r["N_Effect_1"], r["N_Effect_2"]
    return 100 * (n0 * r["Effect_1"] + n1 * r["Effect_2"]) / (n0 + n1)


rows = []
Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = (nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW)
draws = {0: [], MINC: []}
for b in range(len(Gb)):
    Y = np.where((ti < Cb[b][:, None]) & ~Db[b][:, None], Yraw, np.nan)
    D = ((Gb[b][:, None] > 0) & (ti >= Gb[b][:, None])).astype(int)
    for minc in (0, MINC):
        draws[minc].append(att(dcdh_g(Y, D, prov, minc=minc, L_=2, P_=1)))
    if (b + 1) % 250 == 0:
        log.info(f"  {b + 1}/{len(Gb)} draws")

for minc in (MINC, 0):
    full = dcdh_g(Y0, D0, prov, minc=minc, L_=2, P_=1)
    a = att(full)
    eps = sorted(int(e) for e in np.unique(ep[(D0.max(1) > 0) & (D0[:, 0] == 0)]) if e > 0)
    reps = []
    for e in eps:
        Yk = Y0.copy()
        Yk[ep == e] = np.nan
        reps.append(att(dcdh_g(Yk, D0, prov, minc=minc, L_=2, P_=1)))
    v = np.array(reps)
    v = v[np.isfinite(v)]
    c = v[np.abs(v - a) > TOL]
    E = len(c)
    se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum()))
    base = (full["N_Effect_1"] * full["Ybase_Effect_1"] + full["N_Effect_2"] * full["Ybase_Effect_2"]) / (
        full["N_Effect_1"] + full["N_Effect_2"])
    r = dict(kolom="overlap >= 30" if minc else "semua sel", ATT=a, l0=100 * full["Effect_1"],
             l1=100 * full["Effect_2"], N_l0=int(full["N_Effect_1"]), N_l1=int(full["N_Effect_2"]),
             dasar_T=100 * base, se_cv3=se, lo_cv3=a - TQ * se, hi_cv3=a + TQ * se,
             p_cv3=float(2 * stats.t.sf(abs(a / se), ESTAR - 1)), loo_min=c.min(), loo_max=c.max(),
             gempa_loo_min=eps[int(np.argmin(np.where(np.isfinite(reps), reps, np.inf)))],
             gempa_loo_max=eps[int(np.argmax(np.where(np.isfinite(reps), reps, -np.inf)))],
             tanda_stabil=bool(np.all(np.sign(c) == np.sign(a))))
    for nm, s in (("bersyarat", sel), ("tanpa_syarat", np.ones(len(Gb), bool))):
        d = np.array(draws[minc])[s]
        d = d[np.isfinite(d)]
        m, sd = d.mean(), d.std(ddof=1)
        rc = a - m
        r.update({f"rc_{nm}": rc, f"lo_rc_{nm}": rc - TQ * sd, f"hi_rc_{nm}": rc + TQ * sd,
                  f"p_ri_{nm}": float((np.abs(d - m) >= abs(a - m) - 1e-12).mean()), f"tarikan_{nm}": len(d)})
    rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d37_att_agregat_v4.csv", index=False)
log.info("ATT = switcher-weighted mean of l = 0, 1 (pp):\n" + R.round(3).T.to_string())
log.info("# done")
