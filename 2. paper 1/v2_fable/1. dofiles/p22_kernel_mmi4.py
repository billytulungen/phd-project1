"""
p22_kernel_mmi4.py  (v2_fable; deviation D61, logged in log_deviasi_v3.md before this code)
------------------
Unit x quake pairs with predicted intensity MMI_hat >= 4 (v4.1 ground motion: STREC/Slab2 regime, ps2ff distance,
Zhao 2006 PGA with Vs30, Worden 2012 MMI; ComCat M >= 5 since 1990) for the 17,505 balanced high-hazard units,
storing MMI_hat and the promotor term M_k / max(d_ik, 10 km)^2 (epicentral great-circle distance), plus quake times,
zones and Gardner-Knopoff sequences, for the new-shock dose design (p23). No outcome is read.
Check: the pairs with MMI_hat >= 5 reproduce the p15 kernel (same pairs, same PGA).
Input : as p14 (code re-executed up to its kernel); 4. cleandata/p15_kernel_v41.npz (check)
Output: 4. cleandata/p22_kernel_mmi4.npz; 2. log/p22_kernel_mmi4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p22_kernel_mmi4.py"
"""
from pathlib import Path

import numpy as np
from scipy import sparse

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
SCR_OLD = "/private/tmp/claude-501/-Users-billytulungen/dcbbca04-14e3-49e9-a913-2bbcf2310897/scratchpad/slab2"
SCR_NEW = "/private/tmp/claude-501/-Users-billytulungen/d88d0e90-4801-48ea-82d4-2fcefd110620/scratchpad/slab2"
src = (V2 / "1. dofiles/p14_paparan_v41.py").read_text()
head = src[src.index("import logging"):src.index("# ── kernel (as p12)")]
old_chain = '.replace("p12_paparan_gmpe.log", "p14_paparan_v41.log")'
assert head.count(old_chain) == 1
head = (head.replace(old_chain, f'.replace("p12_paparan_gmpe.log", "p22_kernel_mmi4.log").replace({SCR_OLD!r}, {SCR_NEW!r})')
        .replace('"2. log/p14_paparan_v41.log"', '"2. log/p22_kernel_mmi4.log"')
        .replace('log = logging.getLogger("p14")', 'log = logging.getLogger("p22")')
        .replace('E[["id", "time", "mag", "depth", "regime", "zone", "seq"]].to_csv(CLEAN / "p14_gempa_rangkaian.csv", '
                 'index=False)', "pass"))
ns: dict = {"__name__": "p22"}
exec(compile(head, "p14_head", "exec"), ns)
log, E, U, ground = ns["log"], ns["E"], ns["U"], ns["ground"]
ri, rj, rm, rp = [], [], [], []
for j0 in range(0, len(E), 300):
    j = np.arange(j0, min(j0 + 300, len(E)))
    ii, jj = np.meshgrid(np.arange(len(U)), j, indexing="ij")
    ii, jj = ii.ravel(), jj.ravel()
    pga, mmi = ground(ii, jj)
    k = mmi >= 4.0
    ri.append(ii[k]), rj.append(jj[k]), rm.append(mmi[k]), rp.append(pga[k])
ri, rj, rm, rp = map(np.concatenate, (ri, rj, rm, rp))
qlat, qlon = np.radians(E.latitude.to_numpy()), np.radians(E.longitude.to_numpy())
ulat, ulon = np.radians(U.lat.to_numpy()), np.radians(U.lon.to_numpy())
h = (np.sin((qlat[rj] - ulat[ri]) / 2) ** 2
     + np.cos(ulat[ri]) * np.cos(qlat[rj]) * np.sin((qlon[rj] - ulon[ri]) / 2) ** 2)
dist = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
term = E.mag.to_numpy()[rj] / np.maximum(dist, 10.0) ** 2
log.info(f"pairs MMI_hat >= 4: {len(ri):,}; >= 5: {int((rm >= 5).sum()):,}; >= 6: {int((rm >= 6).sum()):,}")
P15 = np.load(V2 / "4. cleandata/p15_kernel_v41.npz", allow_pickle=True)
assert np.array_equal(P15["uid"], U.uid.to_numpy())
K15 = sparse.csr_matrix((P15["data"], P15["indices"], P15["indptr"]), shape=tuple(P15["shape"]))
K5 = sparse.csr_matrix((rp[rm >= 5], (ri[rm >= 5], rj[rm >= 5])), shape=K15.shape)
d = abs(K5 - K15).max()
log.info(f"check: pairs MMI_hat >= 5 vs p15 kernel, max |PGA difference| {d:.2e}, nnz {K5.nnz:,} vs {K15.nnz:,}")
assert d < 1e-12 and K5.nnz == K15.nnz
t0 = np.datetime64("1990-01-01")
np.savez_compressed(V2 / "4. cleandata/p22_kernel_mmi4.npz", ri=ri, rj=rj, mmi=rm, pga=rp, term=term, dist=dist,
                    uid=U.uid.to_numpy(), nq=len(E),
                    t_days=((E.time.to_numpy() - t0) / np.timedelta64(1, "D")).astype(float),
                    zone=E.zone.astype(str).to_numpy(), seq=E.seq.to_numpy(), mag=E.mag.to_numpy())
log.info("# done")
