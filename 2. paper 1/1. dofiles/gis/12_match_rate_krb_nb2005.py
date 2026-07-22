#!/usr/bin/env python3
"""
12_match_rate_krb_nb2005.py
----------------------------
Village-ID x peta-desa overlay match rate for the PRIMARY analysis panel
(podes_mmi_native_b2005.dta), overall and restricted to the KRB Medium/High
seismic-hazard sample (in_sample==1). Built 2026-07-22 on author request: "the
concrete match rate when the village identifier is overlaid on the
village-boundary map (peta desa), especially within KRB Medium/High."

Design note: the analysis panel's `id_parent_2003` column is labelled "[legacy
name]" but its stored values are actually native id_parent_2005 codes (per
CLAUDE.md and 2026-07-21 audit); this script uses it as id_parent_2005 to match
against the PRIMARY peta_desa_2005.gpkg (key=id_parent_2005). A secondary
legacy check against peta_desa_2003.gpkg is out of scope here because the
primary nb2005 panel does not carry an independent, genuine id_parent_2003 key
(see report for discussion).

Input:
  - 3. temp/analysis_village_ids_nb2005.csv  (village_code, id_parent_2005, in_sample;
    village-level, deduped from podes_mmi_native_b2005.dta by Stata)
  - 3. temp/peta_desa_2005.gpkg  (layer peta_desa_2005, key id_parent_2005, col `source`)
  - 4. cleandata/krb_flag_native_b2005.csv (id_parent_2005, krb_kelas_num 1-4, in_sample)
Output:
  - 5. output/tables/tab_matchrate_peta2005_nb2005.csv (summary table)
  - stdout/log: full breakdown printed
"""
import logging
from pathlib import Path

import geopandas as gpd
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
ANALYSIS_IDS = ROOT / "3. temp" / "analysis_village_ids_nb2005.csv"
PETA_2005    = ROOT / "3. temp" / "peta_desa_2005.gpkg"
KRB_FLAG     = ROOT / "4. cleandata" / "krb_flag_native_b2005.csv"
OUT_CSV      = ROOT / "5. output" / "tables" / "tab_matchrate_peta2005_nb2005.csv"

KRB_LABELS = {0: "0_no_cover", 1: "1_very_low", 2: "2_low", 3: "3_medium", 4: "4_high"}

# ── load ────────────────────────────────────────────────────────────────────
av = pd.read_csv(ANALYSIS_IDS, dtype={"id_parent_2005": str, "village_code": "Int64"})
av["id_parent_2005"] = av["id_parent_2005"].str.zfill(10)
assert av["id_parent_2005"].str.len().eq(10).all(), "non-10-digit id found in analysis panel export"
assert av["id_parent_2005"].is_unique, "analysis village IDs are not unique -- expected one row per village_code"
log.info(f"[analysis panel] village-level rows={len(av):,}  in_sample==1: {(av.in_sample==1).sum():,}  "
         f"in_sample==0: {(av.in_sample==0).sum():,}  in_sample missing: {av.in_sample.isna().sum():,}")

peta = gpd.read_file(PETA_2005, layer="peta_desa_2005")
peta_ids = peta[["id_parent_2005", "source"]].drop_duplicates("id_parent_2005")
assert peta_ids["id_parent_2005"].is_unique
log.info(f"[peta_desa_2005] polygons={len(peta):,}  unique id_parent_2005={peta_ids['id_parent_2005'].nunique():,}")
log.info("[peta_desa_2005] source layer counts:\n" + peta_ids["source"].value_counts().to_string())

krb = pd.read_csv(KRB_FLAG, dtype={"id_parent_2005": str})
krb["id_parent_2005"] = krb["id_parent_2005"].str.zfill(10)
krb = krb.drop_duplicates("id_parent_2005")[["id_parent_2005", "krb_kelas_num", "krb_kelas"]]
log.info(f"[krb_flag_native_b2005] rows={len(krb):,}")

# ── merge: analysis panel villages -> peta match flag + source layer ────────
m = av.merge(peta_ids, on="id_parent_2005", how="left", indicator=True)
m["matched"] = (m["_merge"] == "both")
m = m.merge(krb, on="id_parent_2005", how="left")
m["krb_kelas_num"] = m["krb_kelas_num"].fillna(0).astype(int)
m["krb_label"] = m["krb_kelas_num"].map(KRB_LABELS)

# ── (1) overall match rate ───────────────────────────────────────────────────
n_total = len(m)
n_match = int(m["matched"].sum())
log.info("")
log.info("==================== (1) OVERALL MATCH RATE ====================")
log.info(f"  analysis-panel villages (all)      = {n_total:,}")
log.info(f"  matched to peta_desa_2005 polygon  = {n_match:,}")
log.info(f"  match rate                         = {n_match/n_total*100:.2f}%")
log.info(f"  UNMATCHED                          = {n_total-n_match:,} ({(n_total-n_match)/n_total*100:.2f}%)")

# ── (2) match rate restricted to in_sample==1 (KRB Medium/High) ─────────────
insamp = m[m["in_sample"] == 1]
n_is = len(insamp)
n_is_match = int(insamp["matched"].sum())
log.info("")
log.info("==================== (2) IN-SAMPLE (KRB MEDIUM/HIGH) MATCH RATE ====================")
log.info(f"  in_sample==1 villages              = {n_is:,}")
log.info(f"  matched to peta_desa_2005 polygon  = {n_is_match:,}")
log.info(f"  MATCH RATE (KRB Medium/High)       = {n_is_match/n_is*100:.2f}%")
log.info(f"  UNMATCHED (attrition-risk cases)   = {n_is-n_is_match:,} ({(n_is-n_is_match)/n_is*100:.2f}%)")

# also report for in_sample==0 and in_sample missing, for contrast
for flag, label in [(0, "in_sample==0 (outside KRB Med/High)"), (None, "in_sample missing (no KRB record)")]:
    sub = m[m["in_sample"].isna()] if flag is None else m[m["in_sample"] == flag]
    if len(sub):
        log.info(f"  [contrast] {label}: n={len(sub):,}  matched={int(sub['matched'].sum()):,}  "
                 f"rate={sub['matched'].mean()*100:.2f}%")

# ── (3) breakdown of MATCHED polygons by source fill layer ──────────────────
log.info("")
log.info("==================== (3) MATCHED-POLYGON SOURCE-LAYER BREAKDOWN ====================")
log.info("  -- overall (all matched analysis villages) --")
src_overall = m.loc[m["matched"], "source"].value_counts()
for s, n in src_overall.items():
    log.info(f"    {s:22}: {n:,}  ({n/n_match*100:.1f}% of matched)")

log.info("  -- within in_sample==1 (KRB Medium/High) matched villages --")
src_is = insamp.loc[insamp["matched"], "source"].value_counts()
for s, n in src_is.items():
    log.info(f"    {s:22}: {n:,}  ({n/n_is_match*100:.1f}% of KRB-Med/High matched)")

# ── (4) split by KRB level (Medium vs High) ──────────────────────────────────
log.info("")
log.info("==================== (4) MATCH RATE BY KRB LEVEL ====================")
level_rows = []
for lvl in sorted(m["krb_kelas_num"].unique()):
    sub = m[m["krb_kelas_num"] == lvl]
    label = KRB_LABELS.get(lvl, str(lvl))
    n = len(sub)
    nm = int(sub["matched"].sum())
    log.info(f"  krb_kelas_num={lvl} ({label:12}): n={n:,}  matched={nm:,}  rate={nm/n*100:.2f}%"
             if n else f"  krb_kelas_num={lvl}: n=0")
    level_rows.append({"krb_kelas_num": lvl, "krb_label": label, "n": n, "n_matched": nm,
                        "match_rate_pct": round(nm/n*100, 2) if n else None})
# Medium+High combined (should equal in_sample==1 exactly)
mh = m[m["krb_kelas_num"].isin([3, 4])]
n_mh = len(mh); nm_mh = int(mh["matched"].sum())
log.info(f"  Medium+High combined (3+4)        : n={n_mh:,}  matched={nm_mh:,}  rate={nm_mh/n_mh*100:.2f}%")
assert n_mh == n_is, f"Medium+High count ({n_mh}) != in_sample==1 count ({n_is}) -- investigate in_sample construction"

# ── (5) list unmatched in_sample==1 villages (attrition-risk cases) ─────────
unmatched_is = insamp.loc[~insamp["matched"], ["village_code", "id_parent_2005", "krb_kelas_num", "krb_label"]]
log.info("")
log.info(f"==================== (5) UNMATCHED IN-SAMPLE (KRB Med/High) VILLAGES: n={len(unmatched_is):,} ====================")
if len(unmatched_is):
    log.info("  krb-level breakdown of the unmatched:\n" + unmatched_is["krb_label"].value_counts().to_string())

# ── save summary table ───────────────────────────────────────────────────────
summary = pd.DataFrame(level_rows)
summary.loc[len(summary)] = {"krb_kelas_num": "3+4", "krb_label": "medium_high_combined",
                              "n": n_mh, "n_matched": nm_mh,
                              "match_rate_pct": round(nm_mh/n_mh*100, 2)}
summary.loc[len(summary)] = {"krb_kelas_num": "ALL", "krb_label": "overall",
                              "n": n_total, "n_matched": n_match,
                              "match_rate_pct": round(n_match/n_total*100, 2)}
summary.to_csv(OUT_CSV, index=False)
log.info(f"\nSaved summary: {OUT_CSV}")
assert OUT_CSV.exists()
log.info("DONE.")
