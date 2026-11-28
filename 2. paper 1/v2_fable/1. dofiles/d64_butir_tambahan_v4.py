"""
d64_butir_tambahan_v4.py  (v2_fable; deviation D38, logged in log_deviasi_v3.md before this code)
------------------------
Unit x wave panel of the items that the 23 September version of the paper used and the current panel lacks,
aggregated to CAS26-R units with the strict-mean rule of d01 (a unit's value is the mean over member villages,
missing unless every member village answered):
  conf_warga   mass fight between groups of residents ("antar kelompok warga"): 2008+ type count > 0 (count 0
               inside a "no" gate, as built in 02a); 2005 the most frequent type is 1 (definition differs in 2005);
  gr_pub_hi    gotong royong for public purposes involves most residents (2018 r809a, 2021/2024 r808a = 1);
  gr_help_hi   gotong royong when a resident suffers misfortune involves most residents (r809b / r808b = 1);
  sig_strong05 strong hand-phone signal in the village, PODES 2005 r911 = 1 (unit: share of member villages).
Check: the same aggregation reproduces conf_any of d01_panel_satuan_v3 exactly.
Input : 2. paper 1/4. cleandata/podes_desa_gelombang.parquet, 00. input/PODES/PODES 2005/podes05_gab.dta,
        crosswalk (K.muat_crosswalk_v3), v2_fable/4. cleandata/d01_panel_satuan_v3.parquet
Output: v2_fable/4. cleandata/d64_butir_tambahan_v4.parquet ; log 2. log/d64_butir_tambahan_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d64_butir_tambahan_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d01_sampel_v3 import muat_desa, tambah_rekaman_kosong  # noqa: E402

log = K.get_log("d64_butir_tambahan_v4")
RAW05 = Path("/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES/PODES 2005/podes05_gab.dta")
NEW = ["conf_warga", "gr_pub_hi", "gr_help_hi", "sig_strong05"]

X = K.muat_crosswalk_v3(log)
A = muat_desa()
G = pd.read_parquet(K.CLEAN_OLD / "podes_desa_gelombang.parquet",
                    columns=["code", "wave", "conf_main_type", "conf_n_grp", "gr_public", "gr_help"])
n0 = len(A)
A = A.merge(G, on=["code", "wave"], how="left", validate="1:1")
assert len(A) == n0
gate = A.conf_any
A["conf_warga"] = np.where(A.wave == 2005,
                           np.where(gate == 0, 0.0, np.where(A.conf_main_type == 1, 1.0,
                                                              np.where(A.conf_main_type.notna(), 0.0, np.nan))),
                           np.where(A.conf_n_grp.notna(), (A.conf_n_grp > 0).astype(float), np.nan))
A.loc[gate.isna(), "conf_warga"] = np.nan
A.loc[A.wave < 2005, "conf_warga"] = np.nan
for c, src in (("gr_pub_hi", "gr_public"), ("gr_help_hi", "gr_help")):
    A[c] = np.where(A[src].notna(), (A[src] == 1).astype(float), np.nan)
S = pd.read_stata(RAW05, columns=["id", "r911"], convert_categoricals=False)
S["code"] = pd.to_numeric(S["id"]).astype("int64").astype(str).str.zfill(10)
dup = S.code.duplicated(keep=False)
log.info(f"PODES 2005 rows with duplicated codes dropped (all copies, as in 02a): {int(dup.sum())}")
S = S[~dup]
S["sig_strong05"] = pd.to_numeric(S.r911, errors="coerce").map({1: 1.0, 2: 0.0, 3: 0.0})
log.info(f"PODES 2005 r911: {S.r911.value_counts(dropna=False).to_dict()}")
A = A.merge(S[["code", "sig_strong05"]].assign(wave=2005), on=["code", "wave"], how="left", validate="1:1")
log.info(f"2005 villages with r911 matched: {int(A[A.wave == 2005].sig_strong05.notna().sum()):,} of "
         f"{int((A.wave == 2005).sum()):,}")
A = tambah_rekaman_kosong(A, X, log)
for c in NEW:
    log.info(f"village-level {c}: non-missing by wave {A.groupby('wave')[c].count().to_dict()}")

M = A.merge(X[["wave", "code", "unit_id"]], on=["wave", "code"], how="inner", validate="1:1")
g = M.groupby(["wave", "unit_id"], sort=True)
out = g.size().rename("n_vil").to_frame()
for c in ["conf_any"] + NEW:
    out[c] = g[c].mean().where(g[c].count() == out.n_vil)
out = out.reset_index()
P = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet", columns=["wave", "unit_id", "n_vil", "conf_any"])
chk = out.merge(P, on=["wave", "unit_id"], how="outer", validate="1:1", suffixes=("", "_d01"), indicator=True)
assert (chk._merge == "both").all(), chk._merge.value_counts()
assert (chk.n_vil == chk.n_vil_d01).all()
assert np.allclose(chk.conf_any.fillna(-9), chk.conf_any_d01.fillna(-9))
log.info("check: aggregation reproduces d01 n_vil and conf_any exactly")
for c in NEW:
    log.info(f"unit-level {c}: non-missing by wave {out.groupby('wave')[c].count().to_dict()}; "
             f"mean by wave {out.groupby('wave')[c].mean().round(3).to_dict()}")
dst = K.CLEAN / "d64_butir_tambahan_v4.parquet"
out[["wave", "unit_id", "n_vil"] + NEW].to_parquet(dst, index=False)
log.info(f"wrote {dst} ({len(out):,} unit-waves)")
log.info("# done")
