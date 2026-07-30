"""
_fix_krb_id_crosswalk.py
========================
Fix krb_flag_b2003.csv: peta_desa_2003 pakai ID2003, PODES 2003 pakai ID2002.
Resolusi berlapis:
  Layer 1 — mfd2k3.dbf: crosswalk resmi BPS ID2002 → ID2003 (semua provinsi)
  Layer 2 — village_crosswalk_1998_2013 DBFs (backup, per-provinsi)
  Layer 3 — Name-based exact match dalam kabupaten yang sama
Output: 4. cleandata/krb_flag_b2003.csv (diupdate, coverage lebih tinggi)
"""

import logging
import pandas as pd
import geopandas as gpd
import numpy as np
import unicodedata
import re
from pathlib import Path

ROOT    = Path("/Users/billytulungen/PhD Project/2. paper 1")
ROOT0   = Path("/Users/billytulungen/PhD Project/0. dataset")
LOG_F   = ROOT / "2. log/_fix_krb_id_crosswalk.log"
KRB_IN  = ROOT / "4. cleandata/krb_desa_raw.csv"
KRB_OUT = ROOT / "4. cleandata/krb_flag_b2003.csv"
PODES_CSV = ROOT / "00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.csv"
PETA_GPKG = ROOT / "3. temp/peta_desa_2003.gpkg"
MFD_DBF   = ROOT0 / "PODES Merge Web/names/PODES 2003/mfd2k3.dbf"
DBF_DIR   = ROOT / "00. rawdata/Crosswalks/village_crosswalk_1998_2013"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(message)s",
    handlers=[
        logging.FileHandler(LOG_F, mode="w", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger()

log.info("=" * 70)
log.info("_fix_krb_id_crosswalk.py  START")
log.info("=" * 70)

# ── Helpers ───────────────────────────────────────────────────────────────────
def norm_name(s):
    if pd.isna(s):
        return ""
    s = str(s).upper().strip()
    s = unicodedata.normalize("NFKD", s)
    s = s.encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def make_id10(p, k, kec, d):
    try:
        return f"{int(p):02d}{int(k):02d}{int(kec):03d}{int(d):03d}"
    except (ValueError, TypeError):
        return None

# ── Load PODES 2003 raw IDs (ID2002) ─────────────────────────────────────────
log.info("\n--- Load PODES 2003 raw IDs ---")
podes = pd.read_csv(PODES_CSV, dtype=str)
podes["iddesa_gab"] = podes["iddesa_gab"].str.strip().str.zfill(10)
podes_ids = set(podes["iddesa_gab"])
log.info(f"  PODES 2003 unique IDs (ID2002): {len(podes_ids):,}")

# ── Load KRB raw (ID2003 from peta desa) ─────────────────────────────────────
log.info("\n--- Load KRB raw CSV ---")
krb = pd.read_csv(KRB_IN, dtype=str)
krb["id_parent_2003"] = krb["id_parent_2003"].str.strip().str.zfill(10)
krb["krb_kelas_num"]  = pd.to_numeric(krb["krb_kelas_num"], errors="coerce")
log.info(f"  KRB raw rows: {len(krb):,}")

# id_parent_2003 in KRB = ID2003 (peta desa codes)
krb_ids = set(krb["id_parent_2003"])
already_matched = krb_ids & podes_ids
unmatched_krb   = krb_ids - podes_ids    # ID2003 not in PODES (needs crosswalk)
log.info(f"  KRB already matching PODES ID directly: {len(already_matched):,}")
log.info(f"  KRB unmatched (ID2003 != ID2002):       {len(unmatched_krb):,}")

# ── LAYER 1: mfd2k3.dbf — full national crosswalk ID2002 ↔ ID2003 ────────────
log.info("\n--- Layer 1: mfd2k3.dbf crosswalk ---")
mfd = gpd.read_file(MFD_DBF)

# Build ID2002 and ID2003 strings
mfd["id2002"] = mfd.apply(
    lambda r: make_id10(r["PROP2002"], r["KAB2002"], r["KEC2002"], r["DESA2002"]), axis=1
)
mfd["id2003"] = mfd.apply(
    lambda r: make_id10(r["PROP"], r["KAB"], r["KEC"], r["DESA"]), axis=1
)

# Keep only valid village-level rows
mfd = mfd.dropna(subset=["id2002", "id2003"])
mfd = mfd[
    (mfd["id2002"].str.len() == 10) & (mfd["id2002"].str[7:] != "000") &
    (mfd["id2003"].str.len() == 10) & (mfd["id2003"].str[7:] != "000")
].copy()
mfd = mfd.drop_duplicates(subset=["id2003"])  # one ID2002 per ID2003
log.info(f"  mfd2k3 valid village rows: {len(mfd):,}")
log.info(f"  Code changed (id2002 != id2003): {(mfd['id2002'] != mfd['id2003']).sum():,}")

# Build map: ID2003 → ID2002
id3_to_id2_mfd = dict(zip(mfd["id2003"], mfd["id2002"]))

resolved_l1 = {}
for id3 in unmatched_krb:
    id2 = id3_to_id2_mfd.get(id3)
    if id2 and id2 in podes_ids:
        resolved_l1[id3] = id2

log.info(f"  Resolved via mfd2k3: {len(resolved_l1):,} / {len(unmatched_krb):,}")
still_unmatched = unmatched_krb - set(resolved_l1.keys())

# ── LAYER 2: Province DBFs (backup for any missed by mfd2k3) ─────────────────
log.info("\n--- Layer 2: Province DBF crosswalk (backup) ---")
frames = []
for f in sorted(DBF_DIR.glob("*.dbf")):
    df = gpd.read_file(f)
    if "ID2002" in df.columns and "ID2003" in df.columns:
        sub = df[["ID2002", "ID2003"]].copy()
        sub["ID2002"] = sub["ID2002"].astype(str).str.strip().str.zfill(10)
        sub["ID2003"] = sub["ID2003"].astype(str).str.strip().str.zfill(10)
        frames.append(sub)

if frames:
    dbf_master = pd.concat(frames, ignore_index=True).dropna()
    dbf_master = dbf_master[
        (dbf_master["ID2002"].str.len() == 10) & (dbf_master["ID2002"].str[7:] != "000") &
        (dbf_master["ID2003"].str.len() == 10) & (dbf_master["ID2003"].str[7:] != "000")
    ].drop_duplicates(subset=["ID2003"])
    id3_to_id2_dbf = dict(zip(dbf_master["ID2003"], dbf_master["ID2002"]))

    resolved_l2 = {}
    for id3 in still_unmatched:
        id2 = id3_to_id2_dbf.get(id3)
        if id2 and id2 in podes_ids:
            resolved_l2[id3] = id2
    log.info(f"  Additional resolved via province DBFs: {len(resolved_l2):,}")
    still_unmatched -= set(resolved_l2.keys())
else:
    resolved_l2 = {}

# ── LAYER 3: Name-based exact match within kabupaten ─────────────────────────
log.info("\n--- Layer 3: Name-based exact match within kabupaten ---")

# Build PODES lookup: kab_id4 + nm_desa_norm → iddesa_gab (ID2002)
podes_ext = podes.copy()
podes_ext["kab4"] = podes_ext["iddesa_gab"].str[:4]
podes_ext["nm_norm"] = podes_ext["nm_desa"].apply(norm_name)
# Key: kabupaten code + normalized name
podes_lookup = {}
for _, row in podes_ext[~podes_ext["nm_norm"].eq("")].iterrows():
    key = (row["kab4"], row["nm_norm"])
    # Only add if unique per kabupaten
    if key not in podes_lookup:
        podes_lookup[key] = row["iddesa_gab"]
    else:
        podes_lookup[key] = None  # mark ambiguous

# Build PETA lookup for unmatched IDs: id_parent_2003 → (kab4, nm_desa_norm)
peta = gpd.read_file(PETA_GPKG)[["id_parent_2003", "kab_kode", "nm_desa"]].copy()
peta["kab4"] = peta["kab_kode"].astype(str).str[:4]
peta["nm_norm"] = peta["nm_desa"].apply(norm_name)
peta_unmatched = peta[peta["id_parent_2003"].isin(still_unmatched)].copy()

resolved_l3 = {}
for _, row in peta_unmatched.iterrows():
    id3 = row["id_parent_2003"]
    key = (row["kab4"], row["nm_norm"])
    id2 = podes_lookup.get(key)
    if id2 and id2 in podes_ids:
        resolved_l3[id3] = id2

log.info(f"  Resolved via name-match (within kabupaten): {len(resolved_l3):,}")
still_unmatched -= set(resolved_l3.keys())

# ── LAYER 4: Name-based exact match within province (looser geo scope) ────────
log.info("\n--- Layer 4: Name-based exact match within province ---")

podes_ext["prov2"] = podes_ext["iddesa_gab"].str[:2]
podes_prov_lookup: dict = {}
for _, row in podes_ext[~podes_ext["nm_norm"].eq("")].iterrows():
    key = (row["prov2"], row["nm_norm"])
    if key not in podes_prov_lookup:
        podes_prov_lookup[key] = row["iddesa_gab"]
    else:
        podes_prov_lookup[key] = None  # ambiguous within province — skip

peta["prov2"] = peta["kab_kode"].astype(str).str[:2]
peta_still = peta[peta["id_parent_2003"].isin(still_unmatched)].copy()

resolved_l4: dict = {}
for _, row in peta_still.iterrows():
    id3 = row["id_parent_2003"]
    key = (row["prov2"], row["nm_norm"])
    id2 = podes_prov_lookup.get(key)
    if id2 and id2 in podes_ids:
        resolved_l4[id3] = id2

log.info(f"  Resolved via name-match (within province): {len(resolved_l4):,}")
still_unmatched -= set(resolved_l4.keys())

# ── Build final ID2003 → correct ID (ID2002 or self if already matched) ───────
log.info("\n--- Build complete ID remap ---")
full_remap = {}  # id3 → id2 for the 10,754 unmatched
full_remap.update(resolved_l1)
full_remap.update(resolved_l2)
full_remap.update(resolved_l3)
full_remap.update(resolved_l4)

log.info(f"  Layer 1 (mfd2k3):           {len(resolved_l1):,}")
log.info(f"  Layer 2 (province DBF):     {len(resolved_l2):,}")
log.info(f"  Layer 3 (name match kab):   {len(resolved_l3):,}")
log.info(f"  Layer 4 (name match prov):  {len(resolved_l4):,}")
log.info(f"  Total resolved:             {len(full_remap):,} / {len(unmatched_krb):,}")
log.info(f"  Still unresolved:           {len(still_unmatched):,}")

# ── Apply remap to KRB data ────────────────────────────────────────────────────
log.info("\n--- Apply remap to KRB CSV ---")
krb["podes_id"] = krb["id_parent_2003"].map(
    lambda id3: full_remap.get(id3, id3)  # use remapped ID, else keep original
)

# Deduplicate: if multiple peta rows map to same podes_id, keep highest KRB kelas
krb_sorted = krb.sort_values("krb_kelas_num", ascending=False, na_position="last")
krb_dedup  = krb_sorted.drop_duplicates(subset=["podes_id"], keep="first").copy()
krb_dedup  = krb_dedup.rename(columns={"podes_id": "id_parent_2003_corrected"})

# Final: merge back against PODES universe to ensure 68,816 coverage
podes_base = pd.DataFrame({"id_parent_2003": sorted(podes_ids)})
final = podes_base.merge(
    krb_dedup[["id_parent_2003_corrected", "krb_kelas_num", "prov_kode", "kab_kode"]].rename(
        columns={"id_parent_2003_corrected": "id_parent_2003"}
    ),
    on="id_parent_2003",
    how="left"
)

# Compute krb_medium_high
final["krb_medium_high"] = (final["krb_kelas_num"] >= 3).astype("Int8")
final.loc[final["krb_kelas_num"].isna(), "krb_medium_high"] = pd.NA

log.info(f"\n  Final rows (= PODES 2003 universe): {len(final):,}")
log.info(f"  KRB assigned (krb_kelas_num not null): {final['krb_kelas_num'].notna().sum():,}")
log.info(f"  Still missing KRB:                     {final['krb_kelas_num'].isna().sum():,}")
log.info(f"  KRB medium/high (kelas>=3):            {(final['krb_medium_high']==1).sum():,}")
log.info(f"  KRB low (kelas 1-2):                   {(final['krb_kelas_num']<3).sum():,}")

# Province breakdown of still-missing
if final["krb_kelas_num"].isna().sum() > 0:
    miss = final[final["krb_kelas_num"].isna()].copy()
    miss["prov"] = miss["id_parent_2003"].str[:2]
    log.info("\n  Province breakdown of still-missing KRB (top 10):")
    for prov, cnt in miss.groupby("prov").size().sort_values(ascending=False).head(10).items():
        log.info(f"    Prov {prov}: {cnt}")

# ── Save ──────────────────────────────────────────────────────────────────────
log.info(f"\n--- Save → {KRB_OUT} ---")
final[["id_parent_2003", "krb_kelas_num", "krb_medium_high"]].to_csv(KRB_OUT, index=False)
log.info(f"  Saved: {len(final):,} rows × 3 cols")

log.info("\n" + "=" * 70)
log.info("DONE")
log.info("=" * 70)
