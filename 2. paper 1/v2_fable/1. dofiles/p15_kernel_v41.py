"""
p15_kernel_v41.py  (v2_fable; deviation D53, logged in log_deviasi_v3.md before this code)
-----------------
Re-runs the kernel part of p14 (exposure v4.1: STREC/Slab2 regime, ps2ff distance, Zhao 2006 PGA with Vs30,
Worden 2012 MMI, catalogue from 1990, Gardner-Knopoff sequences) and SAVES what randomization inference needs:
the unit x quake PGA matrix for pairs with predicted MMI >= 5, quake times, zones and sequence structure.
Identity check: Gempa recomputed from the saved matrix equals p14_paparan_v41.parquet (<= 1e-12). No outcome is read.
The Slab2 grids are extracted to this session's scratch folder (p12 pointed at an older session's folder).
Input : as p14 (via p12); 4. cleandata/p14_paparan_v41.parquet (check)
Output: 4. cleandata/p15_kernel_v41.npz (KP sparse parts, unit ids, quake times in days, zone and sequence ids),
        2. log/p15_kernel_v41.log (appended by the exec'd p12/p14 code under the same name)
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p15_kernel_v41.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
SCR_NEW = "/private/tmp/claude-501/-Users-billytulungen/d88d0e90-4801-48ea-82d4-2fcefd110620/scratchpad/slab2"
src = (V2 / "1. dofiles/p14_paparan_v41.py").read_text()
head = src[src.index("import logging"):src.index("# ── assignment schemes")]
head = (head.replace('"2. log/p14_paparan_v41.log"', '"2. log/p15_kernel_v41.log"')
        .replace('log = logging.getLogger("p14")', 'log = logging.getLogger("p15")')
        .replace('E[["id", "time", "mag", "depth", "regime", "zone", "seq"]].to_csv(CLEAN / "p14_gempa_rangkaian.csv", '
                 'index=False)', "pass"))
assert '"2. log/p15_kernel_v41.log"' in head and "p14_gempa_rangkaian.csv" not in head
# p12 (exec'd inside p14's code) writes its own log name and scratch path: redirect both
head = head.replace('.replace("p12_paparan_gmpe.log", "p14_paparan_v41.log")',
                    '.replace("p12_paparan_gmpe.log", "p15_kernel_v41.log")'
                    f'.replace("/private/tmp/claude-501/-Users-billytulungen/dcbbca04-14e3-49e9-a913-2bbcf2310897/'
                    f'scratchpad/slab2", "{SCR_NEW}")')
ns: dict = {"__name__": "p15"}
exec(compile(head, "p14_head", "exec"), ns)
log, KP, E, U, G, WAVES, ENUM = ns["log"], ns["KP"], ns["E"], ns["U"], ns["G"], ns["WAVES"], ns["ENUM"]

P14 = pd.read_parquet(V2 / "4. cleandata/p14_paparan_v41.parquet")
ref = P14.pivot(index="uid", columns="wave", values="Gempa").reindex(index=U.uid.to_numpy(), columns=WAVES).to_numpy()
d = float(np.nanmax(np.abs(ref - G)))
log.info(f"identity: max |Gempa(p15) - Gempa(p14)| = {d:.2e}")
assert d < 1e-12

t0 = np.datetime64("1990-01-01")
KPc = KP.tocsr()
np.savez_compressed(V2 / "4. cleandata/p15_kernel_v41.npz",
                    data=KPc.data, indices=KPc.indices, indptr=KPc.indptr, shape=np.array(KPc.shape),
                    uid=U.uid.to_numpy(), t_days=((E.time.to_numpy() - t0) / np.timedelta64(1, "D")).astype(float),
                    zone=E.zone.astype(str).to_numpy(), seq=E.seq.to_numpy(), mag=E.mag.to_numpy(),
                    enum_days=np.array([(np.datetime64(ENUM[w]) - t0) / np.timedelta64(1, "D") for w in WAVES], float),
                    waves=np.array(WAVES))
log.info(f"saved kernel: {KPc.shape[0]:,} units x {KPc.shape[1]:,} quakes, {KPc.nnz:,} pairs")
log.info("# done")
