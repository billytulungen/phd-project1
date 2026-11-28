"""
p70_banding.py  (v2_fable; deviation D101)
--------------
Old enumeration schedule against schedule v2, for every number of the D98 (p66) and D99 (p68) tables: rows are aligned
by position (same code, same row order; shapes are asserted), numeric columns give max |v2 - old|, text columns the
number of changed cells. A second table lists every coefficient of the TWFE table side by side.
Input : 5. output/tables/{p66_*,p68_twfe_f_s,p68_reghdfe}.csv and their p70_ counterparts
Output: 5. output/tables/p70_banding.csv, p70_banding_twfe.csv; 2. log/p70_banding.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p70_banding")
PAIRS = [(f"p66_{x}.csv", f"p70_{x}.csv") for x in ("c1_deskripsi", "c1_korelasi", "c1_rangkaian", "c1_mde", "c1_daya", "c2_mc",
                                                    "c2_jenis", "c2_mw", "c3_skema", "c3_poisson", "c4_awal", "c5_titik")]
PAIRS += [("p68_twfe_f_s.csv", "p70_twfe_f_s.csv"), ("p68_reghdfe.csv", "p70_reghdfe.csv")]
ROWS = []
for old, new in PAIRS:
    A, B = pd.read_csv(K.TAB / old), pd.read_csv(K.TAB / new)
    assert A.shape == B.shape and list(A.columns) == list(B.columns), (old, A.shape, B.shape)
    for c in A.columns:
        a, b = pd.to_numeric(A[c], errors="coerce").astype(float), pd.to_numeric(B[c], errors="coerce").astype(float)   # booleans as 0/1
        num = a.notna() & b.notna()
        txt = ~num & ~(A[c].isna() & B[c].isna())
        d = (b[num] - a[num]).abs()
        ROWS.append(dict(berkas_lama=old, berkas_v2=new, kolom=c, n_sel_angka=int(num.sum()),
                         maks_selisih_abs=float(d.max()) if num.any() else np.nan,
                         maks_selisih_relatif=float((d / a[num].abs().replace(0, np.nan)).max()) if num.any() else np.nan,
                         n_sel_teks=int(txt.sum()), n_sel_teks_berubah=int((A[c][txt].astype(str) != B[c][txt].astype(str)).sum())))
R = pd.DataFrame(ROWS)
R.to_csv(K.TAB / "p70_banding.csv", index=False)
S = R.groupby("berkas_lama", sort=False).agg(maks_selisih_abs=("maks_selisih_abs", "max"), n_sel_teks_berubah=("n_sel_teks_berubah", "sum"))
S["kolom_selisih_terbesar"] = [R[R.berkas_lama == f].sort_values("maks_selisih_abs", ascending=False).kolom.iloc[0] for f in S.index]
with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 400, "display.max_colwidth", 60):
    log.info("old schedule vs schedule v2, per file (max |diff| over all numeric cells):\n" + S.to_string())
    log.info("per column, where anything changed:\n" + R[(R.maks_selisih_abs > 0) | (R.n_sel_teks_berubah > 0)].to_string(index=False))
A, B = pd.read_csv(K.TAB / "p68_twfe_f_s.csv"), pd.read_csv(K.TAB / "p70_twfe_f_s.csv")
key = ["model", "spek", "koef", "satuan"]
assert (A[key] == B[key]).all().all()
T = A[key].copy()
for c in ("b", "pct_rata", "se_kab", "p_ri", "lo_ri", "hi_ri"):
    T[f"{c}_lama"], T[f"{c}_v2"] = A[c], B[c]
T["selisih_b"], T["selisih_p_ri"] = B.b - A.b, B.p_ri - A.p_ri
T.to_csv(K.TAB / "p70_banding_twfe.csv", index=False)
with pd.option_context("display.width", 300, "display.max_columns", 30, "display.max_rows", 400):
    log.info("TWFE coefficients, old vs v2:\n" + T[key + ["b_lama", "b_v2", "selisih_b", "p_ri_lama", "p_ri_v2", "lo_ri_v2", "hi_ri_v2"]].round(4).to_string(index=False))
log.info(f"max |diff b| {T.selisih_b.abs().max():.4f} pp; max |diff RI p| {T.selisih_p_ri.abs().max():.4f}; max |diff RI set end| "
         f"{max((B.lo_ri - A.lo_ri).abs().max(), (B.hi_ri - A.hi_ri).abs().max()):.4f}")
for f in ("p70_banding.csv", "p70_banding_twfe.csv"):
    log.info(f"output {f}  sha256 {K.sha256(K.TAB / f)}")
log.info("# done")
