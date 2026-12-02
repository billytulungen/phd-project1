"""
q54_oster.py  (v2_fable; deviation D193, logged BEFORE this code)
------------
Input file for the Oster (2019) coefficient-stability test on the v8 main cell (q54_oster.do, psacalc 2.1):
PU040 units of the SP2010 frame (as q48), ShakeMap indices 10 and 9 per SD of the full-panel stock, ln(population 2010),
province, and the pre-panel characteristics of q42 (PODES 2003 and Bazzi F/P), built by executing the q42 moderator
block verbatim (as q48). Writes a temporary long file with a numeric unit index only (no village codes); the do-file
deletes it after use. Gate: within-FE OLS slope equals q40 (index 10, F2 with population controls).
Output: 3. temp/q54_oster_input.dta; 2. log/q54_oster_py.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q54_oster.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
ROOT = V2.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
log = K.get_log("q54_oster_py")
log.info("# q54 input started (D193)")
IDX = {"MMI_SM": "gs10", "PGA_SM": "gs9"}


def cek(nama, nilai, lolos):
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


src = (HERE / "q42_heterogenitas_v8.py").read_text()
s_mods = src[src.index('MODS = {"F_bazzi"'):src.index('OUTC = {"y"')]
s_blk = src[src.index("# ═════ moderators"):src.index("# ═════ SP2010 population")]
ns = dict(np=np, pd=pd, CLEAN=CLEAN, ROOT=ROOT, log=log, cek=cek)
exec(compile(s_mods + s_blk, "q42_heterogenitas_v8.py[moderators]", "exec"), ns)
ZZ, MODS = ns["ZZ"], ns["MODS"]

SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
CW = CW[CW.has_podes & (CW.wave == 2011)].copy()
CW["code"] = CW.code.astype(str).str.zfill(10)
MEM = CW[["code", "unit11_id"]].merge(SP[["code", "pop_2010"]], on="code", how="left")
UP = MEM.groupby("unit11_id").agg(n_desa=("code", "size"), n_cocok=("pop_2010", "count"), pop=("pop_2010", "sum"))
UP["lengkap"] = UP.n_desa == UP.n_cocok
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab"]).set_index("unit11_id")
Q = pd.read_parquet(CLEAN / "q30_pop_pu040_v2.parquet", columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
units = Q.unit11_id.drop_duplicates()
units = units[UP.reindex(units).lengkap.to_numpy(bool)].to_numpy()
Q = Q[Q.unit11_id.isin(units)].join(SAT, on="unit11_id")
for k, v in IDX.items():
    Q[v] = Q[f"G_{k}"] / Q[f"G_{k}"].std(ddof=1)
Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
Q = Q.join(ZZ, on="unit11_id")
Q["uid"] = np.unique(Q.unit11_id, return_inverse=True)[1] + 1
Q["prov"] = Q.prov.astype(int)
Q["kab"] = np.unique(Q.kab.astype(str), return_inverse=True)[1] + 1
cek("C0 balanced PU040 panel", f"{Q.uid.nunique():,} units x {Q.wave.nunique()} waves = {len(Q):,}",
    len(Q) == Q.uid.nunique() * 5 and Q.uid.nunique() == 7240)
n03 = Q.groupby("uid")[[m for m in MODS if m not in ("F_bazzi", "P_bazzi")]].apply(lambda d: d.notna().all(axis=None)).sum()
nfp = Q.groupby("uid")[list(MODS)].apply(lambda d: d.notna().all(axis=None)).sum()
log.info(f"units with all 2003 characteristics: {n03:,}; with 2003 + F and P: {nfp:,}")
out = Q[["uid", "kab", "prov", "wave", "y", "gs10", "gs9", "lnpop"] + list(MODS)]
out.to_stata(V2 / "3. temp/q54_oster_input.dta", write_index=False)
log.info(f"written 3. temp/q54_oster_input.dta ({len(out):,} rows x {out.shape[1]} cols)\n# done (D193)")
