"""
q01b_panel_luaran_2011.py  (v2_fable; deviation D119 step 2, implementation rules D119a (F)-(G); EXPLORATORY)
-------------------------
Unit x wave outcome panel on the 2011-anchored units of q01, waves 2011, 2014, 2018, 2021, 2024.

Outcome rule = p01_panel_seimbang_2005_2024.py / p04_data_ide3_krb.py, unchanged:
  village rows from d01_sampel_v3.muat_desa() (podes_desa_gelombang inner-joined with podes_desa_tambahan), merged
  left onto every record of ours in the unit;
  conf_any_ada (strict)  = 1 if any member = 1; 0 only if every member answered and all are 0; missing otherwise;
  conf_any_ada_lg        = 1 if any member = 1; 0 if at least one member answered and all answers are 0;
  y = 100 * conf_any_ada, y_lg = 100 * conf_any_ada_lg. Missing stays missing.
The panel is rectangular (unit x 5 waves); a wave in which the unit holds no record has n_vil = 0, y missing,
ada_rekaman = 0.

GATE: on units whose member set (records 2011-2024) is identical in the 2005-anchored partition (crosswalk_cassidy_v3)
and in q01, y must equal p04_ide3_krb_B11.dta y exactly (max |diff| = 0, same missing pattern); also checked against
conf_any_ada of p01 for every identical balanced unit.

Input (read only): 4. cleandata/q01_crosswalk_2011.parquet, q01_satuan_2011.parquet, crosswalk_cassidy_v3.parquet,
  p04_ide3_krb_B11.dta, d10_panel_paparan_v3_vi.dta (uid -> unit_id), p01_panel_seimbang_2005_2024.parquet;
  ../4. cleandata/podes_desa_gelombang.parquet, podes_desa_tambahan.parquet (through d01_sampel_v3.muat_desa)
Output: 4. cleandata/q01b_panel_2011.parquet; 5. output/tables/q01b_*.csv (aggregates); 2. log/q01b_panel_luaran_2011.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402
import d01_sampel_v3 as D1  # noqa: E402  (main guarded by __name__)

log = K.get_log("q01b_panel_luaran_2011")
pd.set_option("display.width", 250)
W5 = [2011, 2014, 2018, 2021, 2024]
CWF, SATF = K.CLEAN / "q01_crosswalk_2011.parquet", K.CLEAN / "q01_satuan_2011.parquet"
OUT = K.CLEAN / "q01b_panel_2011.parquet"
for p in (CWF, SATF):
    log.info(f"input {p.name} sha256 {K.sha256(p)}")

C = pd.read_parquet(CWF)
S = pd.read_parquet(SATF, columns=["unit11_id", "balanced"])
assert C.has_podes.all() and not C.duplicated(["wave", "code"]).any()

# ---------------------------------------------------------------- village outcomes (p01 rule)
A = D1.muat_desa()
A["code"] = A.code.astype(str).str.zfill(10)
A = A[A.wave.isin(W5)]
assert not A.duplicated(["wave", "code"]).any()
M = C.merge(A[["wave", "code", "conf_any"]], on=["wave", "code"], how="left", validate="1:1", indicator=True)
log.info("records without a village outcome row, by wave: "
         + str(M[M._merge == "left_only"].groupby("wave").size().reindex(W5, fill_value=0).to_dict())
         + "; village rows not in q01 (not our record): "
         + str(len(A.merge(C[["wave", "code"]], on=["wave", "code"], how="left", indicator=True).query("_merge == 'left_only'"))))
bad = M.conf_any.notna() & ~M.conf_any.isin([0, 1])
assert not bad.any(), "conf_any not binary"
log.info("village conf_any missing by wave: " + str(M[M.conf_any.isna()].groupby("wave").size().reindex(W5, fill_value=0).to_dict()))

g = M.groupby(["unit11_id", "wave"])
nn = g.size()
one = g.conf_any.max()                       # NaN when no member answered
cnt = g.conf_any.count()
strict = one.where((one == 1) | (cnt == nn))
lenient = one.where(cnt > 0)
U = pd.DataFrame({"n_vil": nn, "n_jawab": cnt, "conf_any_ada": strict, "conf_any_ada_lg": lenient}).reset_index()

P = pd.MultiIndex.from_product([S.unit11_id, W5], names=["unit11_id", "wave"]).to_frame(index=False)
P = P.merge(U, on=["unit11_id", "wave"], how="left", validate="1:1").merge(S, on="unit11_id", how="left", validate="m:1")
P["ada_rekaman"] = P.n_vil.notna().astype("int8")
P["n_vil"] = P.n_vil.fillna(0).astype(int)       # structural zero: the unit holds no record in that wave
P["n_jawab"] = P.n_jawab.fillna(0).astype(int)
P["y"] = 100 * P.conf_any_ada
P["y_lg"] = 100 * P.conf_any_ada_lg
P["y_kosong"] = P.y.isna().astype("int8")
P["y_kosong_tanpa_rekaman"] = ((P.ada_rekaman == 0)).astype("int8")
P["y_kosong_anggota_tak_menjawab"] = ((P.ada_rekaman == 1) & P.y.isna()).astype("int8")
assert (P.y.isna() == ((P.y_kosong_tanpa_rekaman == 1) | (P.y_kosong_anggota_tak_menjawab == 1))).all()
# consistency checks of the p01 rule
one_v = P.n_vil == 1
vv = M.groupby(["unit11_id", "wave"]).conf_any.first()
chk = P[one_v].set_index(["unit11_id", "wave"])
assert ((chk.conf_any_ada == vv.reindex(chk.index)) | (chk.conf_any_ada.isna() & vv.reindex(chk.index).isna())).all()
assert (P.loc[P.n_jawab == P.n_vil, "conf_any_ada"].dropna() == P.loc[P.n_jawab == P.n_vil, "conf_any_ada_lg"].dropna()).all()

desc = []
for w in W5:
    d = P[P.wave == w]
    b = d[d.balanced]
    desc.append({"wave": w, "satuan_dengan_rekaman": int(d.ada_rekaman.sum()), "y_terisi": int(d.y.notna().sum()),
                 "y_kosong_anggota_tak_menjawab": int(d.y_kosong_anggota_tak_menjawab.sum()),
                 "satuan_seimbang": len(b), "seimbang_y_terisi": int(b.y.notna().sum()),
                 "seimbang_y_kosong": int(b.y.isna().sum()), "seimbang_rerata_y": float(b.y.mean()),
                 "seimbang_rerata_y_lg": float(b.y_lg.mean())})
DESC = pd.DataFrame(desc)
log.info("outcome by wave (y = 100 x any member reports a mass fight, strict):\n" + DESC.round(4).to_string(index=False))
DESC.to_csv(K.TAB / "q01b_luaran_per_gelombang.csv", index=False)
bal_full = P[P.balanced].groupby("unit11_id").y.apply(lambda s: s.notna().all())
log.info(f"balanced units with y non-missing in all five waves: {int(bal_full.sum()):,} of {len(bal_full):,}")

# ---------------------------------------------------------------- GATE: identity with p04 B11 and p01
K.check_crosswalk(log)
O = pd.read_parquet(K.CROSSWALK, columns=["wave", "code", "unit_id", "has_podes"])
O["code"] = O.code.astype(str).str.zfill(10)
O = O[O.has_podes & O.wave.isin(W5)]
key = lambda D: D.wave.astype(str) + D.code
sig_old = O.assign(k=key(O)).groupby("unit_id").k.apply(lambda s: "|".join(sorted(s)))
sig_new = C.assign(k=key(C)).groupby("unit11_id").k.apply(lambda s: "|".join(sorted(s)))
MAP = pd.DataFrame({"unit_id": sig_old.index, "sig": sig_old.values}).merge(
    pd.DataFrame({"unit11_id": sig_new.index, "sig": sig_new.values}), on="sig", how="inner", validate="1:1")
log.info(f"units with an identical member set (records 2011-2024) in both partitions: {len(MAP):,} "
         f"(old units {len(sig_old):,}, new units {len(sig_new):,})")

B11 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "y", "n_vil"])
ID = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
assert ID.unit_id.is_unique
B11 = B11.merge(ID, on="uid", how="left", validate="m:1")
assert B11.unit_id.notna().all()
nb = B11.unit_id.nunique()
B11 = B11.merge(MAP[["unit_id", "unit11_id"]], on="unit_id", how="left", validate="m:1")
cmp_u = B11[B11.unit11_id.notna()]
T = cmp_u.merge(P[["unit11_id", "wave", "y", "n_vil"]], on=["unit11_id", "wave"], how="left", suffixes=("_p04", "_new"),
                validate="1:1")
both = T.y_p04.notna() & T.y_new.notna()
maxdiff = float((T.y_p04[both] - T.y_new[both]).abs().max()) if both.any() else float("nan")
same_miss = bool((T.y_p04.isna() == T.y_new.isna()).all())
same_nvil = bool((T.n_vil_p04 == T.n_vil_new).all())
r1 = {"pembanding": "p04_ide3_krb_B11.dta y", "satuan_pembanding": nb, "satuan_dibandingkan_anggota_identik": int(cmp_u.unit_id.nunique()),
      "satuan_tidak_dibandingkan_anggota_berbeda": int(nb - cmp_u.unit_id.nunique()), "baris_dibandingkan": len(T),
      "baris_keduanya_terisi": int(both.sum()), "maks_abs_selisih": maxdiff, "pola_kosong_sama": same_miss,
      "n_vil_sama": same_nvil}
log.info("GATE p04 B11: " + str(r1))
assert maxdiff == 0 and same_miss and same_nvil, "q01b y differs from p04 B11 on identical units"

P01 = pd.read_parquet(K.CLEAN / "p01_panel_seimbang_2005_2024.parquet", columns=["unit_id", "wave", "n_vil", "conf_any_ada"])
P01 = P01[P01.wave.isin(W5)]
n01 = P01.unit_id.nunique()
P01 = P01.merge(MAP[["unit_id", "unit11_id"]], on="unit_id", how="inner", validate="m:1")
T2 = P01.merge(P[["unit11_id", "wave", "conf_any_ada", "n_vil"]], on=["unit11_id", "wave"], suffixes=("_p01", "_new"),
               how="left", validate="1:1")
b2 = T2.conf_any_ada_p01.notna() & T2.conf_any_ada_new.notna()
r2 = {"pembanding": "p01 conf_any_ada (semua satuan seimbang 2005-2024)", "satuan_pembanding": n01,
      "satuan_dibandingkan_anggota_identik": int(T2.unit_id.nunique()),
      "satuan_tidak_dibandingkan_anggota_berbeda": int(n01 - T2.unit_id.nunique()), "baris_dibandingkan": len(T2),
      "baris_keduanya_terisi": int(b2.sum()),
      "maks_abs_selisih": float(100 * (T2.conf_any_ada_p01[b2] - T2.conf_any_ada_new[b2]).abs().max()),
      "pola_kosong_sama": bool((T2.conf_any_ada_p01.isna() == T2.conf_any_ada_new.isna()).all()),
      "n_vil_sama": bool((T2.n_vil_p01 == T2.n_vil_new).all())}
log.info("CHECK p01: " + str(r2))
assert r2["maks_abs_selisih"] == 0 and r2["pola_kosong_sama"] and r2["n_vil_sama"]
pd.DataFrame([r1, r2]).to_csv(K.TAB / "q01b_cek_identitas.csv", index=False)

# ---------------------------------------------------------------- write
P = P[["unit11_id", "wave", "balanced", "ada_rekaman", "n_vil", "n_jawab", "y", "y_lg", "y_kosong",
       "y_kosong_tanpa_rekaman", "y_kosong_anggota_tak_menjawab"]].sort_values(["unit11_id", "wave"]).reset_index(drop=True)
P.to_parquet(OUT, index=False, compression="zstd")
log.info(f"written {OUT.name}: {len(P):,} rows = {P.unit11_id.nunique():,} units x {len(W5)} waves; sha256 {K.sha256(OUT)}")
for f in sorted(K.TAB.glob("q01b_*.csv")):
    log.info(f"table {f.name} sha256 {K.sha256(f)}")
log.info("# done")
