"""
q44_ekspor.py  (v2_fable; deviation D168, logged BEFORE this code)
-------------
Export the v8 estimation panel (D165) for the nonlinear models in Stata (q44_nonlinear.do):
units of the 2011 basis in PU040 / PU025 (q30 v2) whose every 2011 member village is in SP2010 (as q40), waves 2011-2024.
Variables: pu (1 = PU040, 2 = PU025), unit (integer index, no BPS code), wave, y100 (0/100), y01 (0/1), gs9 / gs10 =
G / SD (SD over the sp2010 sample of the population, as q40), lnpop (ln SP2010 population of the unit), prov, kab, kec
(integer group indices; kecamatan by the q24 rule), provwave (integer). No village codes or names are written.
Output: 4. cleandata/q44_panel_v8.dta (restricted); 2. log/q44_ekspor.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q44_ekspor.py"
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
CLEAN = V2 / "4. cleandata"
log = K.get_log("q44_ekspor")
log.info("# q44_ekspor started (D168)")
B11 = [2011, 2014, 2018, 2021, 2024]
POPS = {1: "q30_pop_pu040_v2.parquet", 2: "q30_pop_pu025_v2.parquet"}


def kec_of(codes, kab):
    """q24 rule (as q40)."""
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
C11 = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
C11 = C11[C11.has_podes & (C11.wave == 2011)].copy()
C11["code"] = C11.code.astype(str).str.zfill(10)
MEM = C11[["code", "unit11_id"]].merge(SP[["code", "pop_2010"]], on="code", how="left")
UP = MEM.groupby("unit11_id").agg(n_desa=("code", "size"), n_cocok=("pop_2010", "count"), pop=("pop_2010", "sum"))
UP["lengkap"] = UP.n_desa == UP.n_cocok
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011"]).set_index("unit11_id")
OUT = []
for pu, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y", "G_PGA_SM", "G_MMI_SM"])
    units = Q.unit11_id.drop_duplicates()
    units = units[UP.reindex(units).lengkap.to_numpy(bool)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)].copy()
    assert Q.groupby("unit11_id").wave.nunique().eq(len(B11)).all() and Q.y.notna().all()
    S = SAT.reindex(units).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    assert S.kec.notna().all()
    Q = Q.join(S[["prov", "kab", "kec"]], on="unit11_id").join(UP["pop"], on="unit11_id")
    for k, nm in (("PGA_SM", "gs9"), ("MMI_SM", "gs10")):
        Q[nm] = Q[f"G_{k}"] / Q[f"G_{k}"].std(ddof=1)
    Q["pu"] = pu
    OUT.append(Q)
    log.info(f"pu {pu}: {len(units):,} units, {len(Q):,} unit-waves; y mean {Q.y.mean():.4f}; "
             f"SD G9 {Q.G_PGA_SM.std(ddof=1):.6f}, G10 {Q.G_MMI_SM.std(ddof=1):.6f}")
D = pd.concat(OUT, ignore_index=True)
D["y100"] = D.y.astype(float)
D["y01"] = (D.y / 100).astype("int8")
D["lnpop"] = np.log(D["pop"].astype(float))
for c in ("unit11_id", "prov", "kab", "kec"):
    D[c + "_i"] = pd.factorize(D[c].astype(str))[0].astype("int32") + 1
D["provwave"] = pd.factorize(D.prov.astype(str) + "_" + D.wave.astype(str))[0].astype("int32") + 1
E = D.rename(columns={"unit11_id_i": "unit", "prov_i": "prov_id", "kab_i": "kab_id", "kec_i": "kec_id"})[
    ["pu", "unit", "wave", "y100", "y01", "gs9", "gs10", "lnpop", "prov_id", "kab_id", "kec_id", "provwave"]]
E["wave"] = E.wave.astype("int16")
E.to_stata(CLEAN / "q44_panel_v8.dta", write_index=False, version=118)
log.info(f"written q44_panel_v8.dta: {len(E):,} rows; sha256 {K.sha256(CLEAN / 'q44_panel_v8.dta')}\n# done (D168)")
