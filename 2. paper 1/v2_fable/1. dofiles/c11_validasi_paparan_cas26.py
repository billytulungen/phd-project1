"""
c11_validasi_paparan_cas26.py  (v2_fable, exploratory CAS26 robustness; log_deviasi_v2.md 13 Nov 04:36)
-----------------------------
Validation of the CAS26 exposure rebuild against the CW2 exposure of G1 (04b). Exposure only; no outcome is read.
  1. Polygon coverage of CAS26 units in scope.
  2. For CAS26 units whose full member set (all PODES records, 2005-2024) equals that of one CW2 unit, the unit x
     event MMI must equal the CW2 value: max |difference|, rows present on one side only.
  3. For the remaining units: distribution of the difference between the CAS26 unit and its CW2 parent(s).
Input:  A2_crosswalk_cas26, crosswalk_unit_induk2005, c11_units_titik_CAS26, units_titik, c11_mmi_satuan_gempa_CAS26,
        mmi_satuan_gempa, c11_satuan_episode_CAS26, satuan_episode
Output: v2_fable/5. output/tables/c11_validasi_paparan_CAS26.csv; log v2_fable/2. log/c11_validasi_paparan_cas26.log
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import c11_konfig_cas26 as K  # noqa: E402

log = K.get_log("c11_validasi_paparan_cas26")
K.check_crosswalk(log)
X = K.muat_crosswalk_cas26(log)
C = pd.read_parquet(K.CROSSWALK_CW2, columns=["wave", "code", "unit_id", "in_2005_unit", "keluar_papua05"])
C = C[C.in_2005_unit & C.unit_id.notna() & ~C.keluar_papua05]
key = lambda d: d.assign(k=d.wave.astype(str) + ":" + d.code).sort_values("k").groupby("unit_id").k.agg("|".join)
kx, kc = key(X), key(C)
same = pd.DataFrame({"unit_id": kx.index, "k": kx.values}).merge(
    pd.DataFrame({"unit_cw2": kc.index, "k": kc.values}), on="k")[["unit_id", "unit_cw2"]]
log.info(f"CAS26 units in scope {len(kx):,}; CW2 units {len(kc):,}; identical full member set {len(same):,} "
         f"({len(same) / len(kx):.2%} of CAS26 units)")
T = pd.read_parquet(K.UNITS_TITIK)
T0 = pd.read_parquet(K.CLEAN_OLD / "units_titik.parquet")
poly = T.geo_src.isin(["hdx", "bps2014"])
log.info(f"CAS26 units by location source: {T.geo_src.value_counts().to_dict()}; polygon coverage {poly.mean():.4%}; "
         f"of units with PODES 2005 data {poly[T.has_podes05].mean():.4%}  (CW2: "
         f"{T0.geo_src.isin(['hdx', 'bps2014']).mean():.4%})")
g = same.merge(T[["unit_id", "geo_src", "area_km2"]], on="unit_id").merge(
    T0[["unit_id", "geo_src", "area_km2"]].rename(columns={"unit_id": "unit_cw2"}), on="unit_cw2", suffixes=("", "_cw2"))
log.info(f"identical units: same location source {int((g.geo_src == g.geo_src_cw2).sum()):,} of {len(g):,}; "
         f"max |area difference| km2 among same-source polygons "
         f"{(g.area_km2 - g.area_km2_cw2)[g.geo_src == g.geo_src_cw2].abs().max():.6f}; source cross-tab "
         f"{pd.crosstab(g.geo_src, g.geo_src_cw2).to_dict()}")
A = pd.read_parquet(K.MMI_SATUAN_GEMPA, columns=["event_id", "unit_id", "mmi_mean", "method"])
A0 = pd.read_parquet(K.CLEAN_OLD / "mmi_satuan_gempa.parquet", columns=["event_id", "unit_id", "mmi_mean", "method"])
m = A.merge(same, on="unit_id").merge(A0.rename(columns={"unit_id": "unit_cw2"}), on=["event_id", "unit_cw2"],
                                      how="outer", suffixes=("", "_cw2"), indicator=True)
m = m[m.unit_cw2.isin(same.unit_cw2)]
both = m[m._merge == "both"]
d = (both.mmi_mean - both.mmi_mean_cw2).abs()
rows = [dict(uji="unit x event, identical member set", n=len(both), maks_abs=float(d.max()), p999=float(d.quantile(.999)),
             n_beda_gt_0_001=int((d > 1e-3).sum()), hanya_cas26=int((m._merge == "left_only").sum()),
             hanya_cw2=int((m._merge == "right_only").sum()))]
log.info(f"unit x event MMI, identical member set: rows on both sides {len(both):,}; max |diff| {d.max():.6f}; "
         f"|diff| > 0.001: {int((d > 1e-3).sum()):,}; only CAS26 {rows[0]['hanya_cas26']:,}; only CW2 {rows[0]['hanya_cw2']:,}")
gs = both.assign(d=d).merge(g[["unit_id", "geo_src", "geo_src_cw2"]], on="unit_id")
ss = gs.geo_src == gs.geo_src_cw2
log.info(f"  same location source: rows {int(ss.sum()):,}, max |diff| {gs.d[ss].max():.6f}; different source: rows "
         f"{int((~ss).sum()):,}, max |diff| {gs.d[~ss].max() if (~ss).any() else float('nan'):.4f}")
rows.append(dict(uji="... same location source", n=int(ss.sum()), maks_abs=float(gs.d[ss].max()),
                 n_beda_gt_0_001=int((gs.d[ss] > 1e-3).sum())))
# unit x episode
SE = pd.read_parquet(K.SATUAN_EPISODE, columns=["unit_id", "ep", "mmi"])
SE0 = pd.read_parquet(K.CLEAN_OLD / "satuan_episode.parquet", columns=["unit_id", "ep", "mmi"]).rename(columns={"unit_id": "unit_cw2"})
e = SE.merge(same, on="unit_id").merge(SE0, on=["unit_cw2", "ep"], suffixes=("", "_cw2"))
de = (e.mmi - e.mmi_cw2).abs()
flip = (pd.cut(e.mmi, [-1, 4, 6, 7, 13], right=False).astype(str) != pd.cut(e.mmi_cw2, [-1, 4, 6, 7, 13], right=False).astype(str))
log.info(f"unit x episode MMI, identical member set: rows {len(e):,}; max |diff| {de.max():.6f}; band changes {int(flip.sum()):,}")
rows.append(dict(uji="unit x episode, identical member set", n=len(e), maks_abs=float(de.max()),
                 n_beda_gt_0_001=int((de > 1e-3).sum()), n_pindah_pita=int(flip.sum())))
# units that differ: CAS26 unit vs CW2 parent(s) of its 2005 members
L = X[X.wave == 2005][["code", "unit_id"]].merge(C[C.wave == 2005][["code", "unit_id"]].rename(columns={"unit_id": "unit_cw2"}), on="code")
L = L[~L.unit_id.isin(same.unit_id)][["unit_id", "unit_cw2"]].drop_duplicates()
o = SE.merge(L, on="unit_id").merge(SE0, on=["unit_cw2", "ep"], suffixes=("", "_cw2"))
do = o.mmi - o.mmi_cw2
flip_o = (pd.cut(o.mmi, [-1, 4, 6, 7, 13], right=False).astype(str) != pd.cut(o.mmi_cw2, [-1, 4, 6, 7, 13], right=False).astype(str))
log.info(f"units with a different member set ({L.unit_id.nunique():,} CAS26 units): unit x episode rows vs CW2 parent {len(o):,}; "
         f"|diff| median {do.abs().median():.4f}, p95 {do.abs().quantile(.95):.4f}, max {do.abs().max():.4f}; band differs "
         f"{int(flip_o.sum()):,} ({flip_o.mean():.2%})")
rows.append(dict(uji="unit x episode, different member set vs CW2 parent", n=len(o), maks_abs=float(do.abs().max()),
                 p95=float(do.abs().quantile(.95)), n_pindah_pita=int(flip_o.sum())))
pd.DataFrame(rows).to_csv(K.TAB / "c11_validasi_paparan_CAS26.csv", index=False)
log.info("Output: c11_validasi_paparan_CAS26.csv")
