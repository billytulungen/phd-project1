"""
d21b_krb_satuan_v3.py  (v2_fable; deviation D8b)
---------------------
Unit-level earthquake hazard class (KRB PVMBG) for restricting the D8 population to medium/high hazard zones.
Village classes come from `krb_majority` (1-4; 0 = no data -> missing) and are mapped to CAS26-R units exactly as in
d01_sampel_v3.atribut_satuan (2011 village codes first, then other vintages). A unit is in the KRB sample when at
least half of its member villages with a class are in class >= 3 (medium or high). The d01 indicator krb_high
(class 4 majority) is reproduced as a check on the matching.
Output: 4. cleandata/d21b_krb_satuan_v3.dta (uid, unit_id, krb_kelas_maks, krb_sedang_tinggi, krb_high);
        log 2. log/d21b_krb_satuan_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d21b_krb_satuan_v3")
X = K.muat_crosswalk_v3(log)
krb = pd.read_stata(K.KRB_DTA, convert_categoricals=False, columns=["cc_4", "krb_majority"])
krb = krb[krb.cc_4.str.len() == 10].copy()
log.info(f"KRB villages: {len(krb):,}; class counts {krb.krb_majority.value_counts().sort_index().to_dict()}")
krb["kelas"] = krb.krb_majority.where(krb.krb_majority > 0)          # 0 = no data -> missing, not zero
krb["st"] = (krb.kelas >= 3).astype(float).where(krb.kelas.notna())
krb["high"] = (krb.kelas == 4).astype(float).where(krb.kelas.notna())
m, left = [], krb.copy()
for w in (2011, 2014, 2008, 2018, 2021, 2024, 2005):
    xw = X[X.wave == w][["code", "unit_id"]].drop_duplicates("code")
    hit = left.merge(xw, left_on="cc_4", right_on="code", how="inner")
    m.append(hit[["unit_id", "kelas", "st", "high"]].assign(wave_match=w))
    left = left[~left.cc_4.isin(hit.cc_4)]
m = pd.concat(m, ignore_index=True)
log.info(f"matched {len(m):,} of {len(krb):,} villages ({len(m) / len(krb):.1%})")
u = m.dropna(subset=["kelas"]).groupby("unit_id").agg(st=("st", "mean"), high=("high", "mean"),
                                                     kelas_maks=("kelas", "max"), n=("kelas", "size"))
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3.dta", columns=["uid", "unit_id", "t", "G_fe", "G_ab"])
U = L[L.t == 1][["uid", "unit_id", "G_fe", "G_ab"]].copy()
U["krb_sedang_tinggi"] = U.unit_id.map((u.st >= 0.5).astype(float))
U["krb_high"] = U.unit_id.map((u.high >= 0.5).astype(float))
U["krb_kelas_maks"] = U.unit_id.map(u.kelas_maks)
# check: krb_high reproduces d01
A = pd.read_parquet(K.CLEAN / "d01_satuan_atribut_v3.parquet", columns=["unit_id", "krb_high"]).set_index("unit_id")
a = A.krb_high.reindex(U.unit_id).to_numpy()
b = U.krb_high.to_numpy()
same = np.where(np.isnan(a) & np.isnan(b), True, a == b)
assert same.all(), f"krb_high does not reproduce d01 for {(~same).sum()} units"
log.info("check: krb_high reproduces d01_satuan_atribut_v3 for every d10 unit")
log.info(f"d10 units {len(U):,}; KRB class missing {U.krb_sedang_tinggi.isna().sum():,}; "
         f"medium/high {int((U.krb_sedang_tinggi == 1).sum()):,}; low {int((U.krb_sedang_tinggi == 0).sum()):,}")
for d in ("fe", "ab"):
    t = U[U[f"G_{d}"] > 0].groupby(f"G_{d}").krb_sedang_tinggi.agg(
        n="size", di_krb=lambda s: int((s == 1).sum()), rendah=lambda s: int((s == 0).sum()),
        kosong=lambda s: int(s.isna().sum()))
    log.info(f"{d} treated cohorts (G on 1..7) by KRB:\n{t.to_string()}")
U[["uid", "unit_id", "krb_kelas_maks", "krb_sedang_tinggi", "krb_high"]].to_stata(
    K.CLEAN / "d21b_krb_satuan_v3.dta", write_index=False, version=118)
log.info("# done")
