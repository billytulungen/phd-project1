"""
q50c_pengeluaran_2024.py  (v2_fable; deviation D202, logged BEFORE this code; RESTRICTED output)
------------------------
Per-capita expenditure (lexp) and food share for Susenas March 2024, which s01 left missing because the merged files
it read carry no expenditure aggregate. Source: the KP summary module with village ID obtained from BPS
(PERMINTAAN DATA SUSENAS/SUSENAS 2024  - 2025 ID DESA/SUSENAS 2024/mod430_iddesa.dta), read with the s01 rule
(rclone copy of one file to 3. temp/s01_unduh, read the needed columns, delete at once).
Definitions as s01 for 2025: lexp = log(kapita), food_share = food / expend; village means weighted by the household
weight fwt of the Kor household file, exactly as s01.agg_sums/finish_means.
GATE: rumah_milik 2024 (r1802 = 1 vs 2-5) rebuilt from the same household file equals s01_susenas_desa_tahun (same
villages, |diff| < 1e-9), which checks the weight, the village code and the aggregation.
Output: 4. cleandata/q50c_pengeluaran_2024.parquet (code, year, lexp, n_lexp, food_share, n_food_share; RESTRICTED,
        village codes); 2. log/q50c_pengeluaran_2024.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q50c_pengeluaran_2024.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s01_susenas_bangun as S  # noqa: E402

CLEAN = HERE.parent / "4. cleandata"
log = S.get_log("q50c_pengeluaran_2024")
log.info("# q50c started (D202)")
KP24 = S.S24 / "mod430_iddesa.dta"
RT24 = S.S24 / "ssn202403_kor_rt_iddesa.dta"


def cek(nama, nilai, lolos):
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def vmeans(h, col):
    """s01.agg_sums + finish_means for one household column, keys (year, code)."""
    ok = h[col].notna()
    g = h.assign(sw=h.w.where(ok, 0.0), swy=(h.w * h[col]).where(ok, 0.0), n=ok.astype("int64")) \
         .groupby(["year", "code"])[["sw", "swy", "n"]].sum().reset_index()
    g[col] = np.where(g.n > 0, g.swy / g.sw.where(g.sw > 0), np.nan)
    return g.rename(columns={"n": f"n_{col}"})[["year", "code", col, f"n_{col}"]]


rt, _ = S.read_drive_columns(RT24, ["urut", "id_desa", "r1802", "fwt"], log)
kp, _ = S.read_drive_columns(KP24, ["urut", "id_desa", "food", "expend", "kapita"], log)
cek("C0 one row per household in both files", f"rt {len(rt):,} (dup {int(rt.urut.duplicated().sum())}), "
    f"kp {len(kp):,} (dup {int(kp.urut.duplicated().sum())})", not rt.urut.duplicated().any() and not kp.urut.duplicated().any())
h = rt.merge(kp, on="urut", how="outer", validate="1:1", indicator=True, suffixes=("", "_kp"))
cek("C1 every household in both files", h._merge.value_counts().to_dict(), (h._merge == "both").all())
cek("C2 same village id in both files", int((h.id_desa != h.id_desa_kp).sum()), (h.id_desa == h.id_desa_kp).all())
h["year"], h["code"], h["w"] = 2024, h.id_desa, h.fwt
h["lexp"] = np.log(h.kapita.where(h.kapita > 0))
h["food_share"] = h.food / h.expend.where(h.expend > 0)
h["rumah_milik"] = S.yn(h.r1802, (1,), (2, 3, 4, 5))
log.info(f"households {len(h):,}; kapita missing/non-positive {int(h.lexp.isna().sum())}; food share outside [0,1] "
         f"{int(((h.food_share < 0) | (h.food_share > 1)).sum())}")
cek("C3 food share within [0, 1]", f"[{h.food_share.min():.3f}, {h.food_share.max():.3f}]", h.food_share.dropna().between(0, 1).all())

S01 = pd.read_parquet(S.OUT_DESA, columns=["year", "code", "rumah_milik", "lexp", "food_share"])
S24_ = S01[S01.year == 2024]
rm = vmeans(h, "rumah_milik")
rm["code"] = rm.code.astype(S24_.code.dtype)
m = S24_.merge(rm, on=["year", "code"], how="outer", suffixes=("_s01", "_q50c"), indicator=True)
d_ = (m.rumah_milik_s01 - m.rumah_milik_q50c).abs()
cek("C4 rebuilt rumah_milik 2024 = s01", f"villages s01 {len(S24_):,}, rebuilt {len(rm):,}, unmatched {int((m._merge != 'both').sum())}, "
    f"max |diff| {d_.max():.2e}", (m._merge == "both").all() and (d_.fillna(0) < 1e-9).all())
cek("C5 s01 has no 2024 expenditure (nothing is overwritten)", int(S24_[["lexp", "food_share"]].notna().sum().sum()),
    S24_[["lexp", "food_share"]].isna().all().all())
out = vmeans(h, "lexp").merge(vmeans(h, "food_share"), on=["year", "code"], validate="1:1")
out["code"] = out.code.astype(S24_.code.dtype)
out.to_parquet(CLEAN / "q50c_pengeluaran_2024.parquet", index=False)
w = h.w.where(h.lexp.notna())
log.info(f"villages {len(out):,}; weighted mean lexp {np.average(h.lexp.dropna(), weights=w.dropna()):.4f}; "
         f"weighted mean food share {np.average(h.food_share.dropna(), weights=h.w[h.food_share.notna()]):.4f}")
log.info("# done (D202)")
