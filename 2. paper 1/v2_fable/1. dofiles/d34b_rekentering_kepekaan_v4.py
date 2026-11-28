"""
d34b_rekentering_kepekaan_v4.py  (v2_fable; deviation D18, logged in log_deviasi_v3.md before the run)
-------------------------------
Sensitivity of the d34 time-recentering inference. Uses the d34 draws only (no new draws).
 (a) conditional RI: draws whose number of switchers is within +-25% of the observed 3,043; mean, SD, p and the
     approximate interval recomputed on that subset.
 (b) randomization balance: for each 2005 covariate, the within-province slope of x on (1[G_b > 0] - mu) in SD of x,
     for every draw (each draw on its own non-dropped units); p = share of draws with |stat| >= |observed|; joint test
     = sum of squared standardized stats. No outcome is used in (b).
Input : 4. cleandata/{d34_tarikan_waktu_v4.npz, d34_mu_v4.parquet, d24_kovariat2005_v3.dta},
        5. output/tables/{d34_tarikan_v4.csv, d34_hasil_v4.csv, d34_keseimbangan_v4.csv}
Output: 5. output/tables/d34b_ri_bersyarat_v4.csv, d34b_keseimbangan_acak_v4.csv; log 2. log/d34b_rekentering_kepekaan_v4.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d34b_rekentering_kepekaan_v4")
TQ = stats.t.ppf(0.975, 16)
Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
G, Dr, uids = Z["G"].astype(int), Z["D"], Z["uids"]
nsw = ((G > 0) & ~Dr).sum(1)
DR = pd.read_csv(K.TAB / "d34_tarikan_v4.csv")
H = pd.read_csv(K.TAB / "d34_hasil_v4.csv")
assert len(DR) == len(G)
MU = pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet")
assert np.array_equal(MU.uid.to_numpy(), uids)
OBS_SW = int(MU.switcher.sum())
sel = (nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW)
log.info(f"observed switchers {OBS_SW}; draws: mean {nsw.mean():.0f}, within +-25%: {int(sel.sum())} of {len(G)}")

rows = []
for r in H.itertuples():
    key = f"{r.horizon}|{r.aturan_overlap}"
    d = DR.loc[sel, key].to_numpy(float)
    d = d[np.isfinite(d)]
    m, sd = d.mean(), d.std(ddof=1)
    rc = r.tau_hat - m
    rows.append(dict(horizon=r.horizon, aturan_overlap=r.aturan_overlap, tau_hat=r.tau_hat, tarikan=len(d),
                     rata_tarikan=m, sd_tarikan=sd, sd_tanpa_syarat=r.sd_tarikan, tau_rc=rc, lo_rc=rc - TQ * sd,
                     hi_rc=rc + TQ * sd, p_ri=float((np.abs(d - m) >= abs(r.tau_hat - m) - 1e-12).mean()),
                     p_ri_tanpa_syarat=r.p_ri))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d34b_ri_bersyarat_v4.csv", index=False)
log.info("(a) conditional RI (draws with switchers within +-25% of observed), pp:\n" + R.round(3).to_string(index=False))
# SD of the statistic against the number of switchers (all draws)
for key in ("l=0|30", "l=1|30", "k=-2|30"):
    q = pd.qcut(nsw, 4, labels=False)
    log.info(f"  {key}: SD of draws by switcher-count quartile " + str(
        {int(k): round(float(DR[key][q == k].std(ddof=1)), 3) for k in range(4)}) +
        f"; quartile cut points {np.quantile(nsw, [0.25, 0.5, 0.75]).round(0).tolist()}")

# (b) randomization balance
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)
BAL = pd.read_csv(K.TAB / "d34_keseimbangan_v4.csv").set_index("kovariat")
mu = MU.mu.to_numpy()
pv = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "t", "prov"])
prov = pv[pv.t == 1].set_index("uid").prov.reindex(uids).to_numpy(int)
pidx = pd.factorize(prov)[0]
P = pidx.max() + 1


def dm(v: np.ndarray, w: np.ndarray) -> np.ndarray:
    """within-province demeaning over units with w"""
    s = np.bincount(pidx[w], weights=v[w], minlength=P)
    c = np.bincount(pidx[w], minlength=P)
    out = np.full(len(v), np.nan)
    out[w] = v[w] - (s / np.maximum(c, 1))[pidx[w]]
    return out


obs_dr = MU.p_dibuang.to_numpy()  # not used; realized drop pattern below
stat_b = {}
out = []
for c in BAL.index:
    x = X[c].to_numpy(float)
    vals = np.empty(len(G))
    for b in range(len(G)):
        w = ~Dr[b] & np.isfinite(x)
        r = ((G[b] > 0) & ~Dr[b]).astype(float) - mu
        xd, rd = dm(x, w), dm(r, w)
        vals[b] = np.nansum(xd * rd) / np.nansum(rd ** 2) / np.nanstd(x[w], ddof=1)
    stat_b[c] = vals
    o = BAL.loc[c, "selisih_sd_terekentering"]
    out.append(dict(kovariat=c, teramati=o, rata_tarikan=vals.mean(), sd_tarikan=vals.std(ddof=1),
                    z=(o - vals.mean()) / vals.std(ddof=1),
                    p_ri=float((np.abs(vals - vals.mean()) >= abs(o - vals.mean()) - 1e-12).mean())))
S = pd.DataFrame(out)
Sb = pd.DataFrame(stat_b)
zb = (Sb - Sb.mean()) / Sb.std(ddof=1)
joint_b = (zb ** 2).sum(1).to_numpy()
joint_o = float((S.z ** 2).sum())
S = pd.concat([S, pd.DataFrame([dict(kovariat="gabungan (jumlah z^2)", teramati=joint_o,
                                     p_ri=float((joint_b >= joint_o - 1e-12).mean()))])], ignore_index=True)
S.to_csv(K.TAB / "d34b_keseimbangan_acak_v4.csv", index=False)
log.info("(b) randomization balance of recentred treatment on 2005 covariates (no outcome):\n"
         + S.round(3).to_string(index=False))
log.info("# done")
