"""
fill_id_parent_manual.py
========================
Fill ID_PARENT_2003_MANUAL column in manual_review_all_waves.xlsx using a
5-tier matching strategy (AUTO_HIGH → AUTO_MEDIUM → Fuzzy KAB → Fuzzy PROV →
KAB prefix fallback → NEEDS_MANUAL).

Saves result back to the same Excel file (all_unmatched + wave_XXXX sheets +
overwritten check_summary + auto_suggestions_HIGH).
Protected sheets are copied unchanged.

Usage:
    python3 fill_id_parent_manual.py
"""

import sys
import re
import warnings
import numpy as np
import pandas as pd
import geopandas as gpd
import openpyxl
from openpyxl import load_workbook
from openpyxl.utils.dataframe import dataframe_to_rows
from io import BytesIO
from copy import copy

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE = "/Users/billytulungen/PhD Project/2. paper 1"
EXCEL_PATH  = f"{BASE}/5. output/tables/manual_review_all_waves.xlsx"
GPKG_PATH   = f"{BASE}/3. temp/peta_desa_2003.gpkg"
GPKG_LAYER  = "peta_desa_2003"

# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
WAVE_SHEETS      = ["wave_2005","wave_2008","wave_2011","wave_2014",
                    "wave_2018","wave_2021","wave_2024"]
PROTECTED_SHEETS = ["kec_context_2003","ringkasan_provinsi","ringkasan_kab",
                    "ringkasan_kec","desa_nama_ganda"]
MODIFIABLE_SHEETS= ["all_unmatched"] + WAVE_SHEETS + ["auto_suggestions_HIGH","check_summary"]

# Village-type prefixes to strip before fuzzy matching
PREFIX_PATTERN = re.compile(
    r"^(DESA|KELURAHAN|KEL|KAMPUNG|NAGARI|GAMPONG|DUSUN)\s+", re.IGNORECASE
)

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def clean_name(s):
    """Uppercase, strip whitespace, remove leading village-type prefix."""
    if pd.isna(s):
        return ""
    s = str(s).strip().upper()
    s = PREFIX_PATTERN.sub("", s).strip()
    return s

def zero_pad_id(val, width=10):
    """Convert a numeric or string ID to zero-padded string of given width."""
    if pd.isna(val):
        return ""
    try:
        return str(int(float(val))).zfill(width)
    except (ValueError, OverflowError):
        return str(val).strip().zfill(width)

def to_int_str(val, width):
    """Zero-pad integer-like code."""
    if pd.isna(val):
        return ""
    try:
        return str(int(float(val))).zfill(width)
    except Exception:
        return str(val).strip().zfill(width)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 0 – Load data
# ─────────────────────────────────────────────────────────────────────────────
print("=" * 60)
print("STEP 0 – Loading data …")
print("=" * 60)

df = pd.read_excel(EXCEL_PATH, sheet_name="all_unmatched", dtype=str)
print(f"  all_unmatched loaded: {len(df):,} rows × {len(df.columns)} columns")

# Normalise key code columns to zero-padded strings
df["PROV_KODE"]      = df["PROV_KODE"].apply(lambda x: to_int_str(x, 2))
df["KAB_KODE"]       = df["KAB_KODE"].apply(lambda x: to_int_str(x, 4))
df["KEC_KODE_7DIG"]  = df["KEC_KODE_7DIG"].apply(lambda x: to_int_str(x, 7))
df["ID_WAVE"]        = df["ID_WAVE"].apply(lambda x: zero_pad_id(x, 10))
df["AUTO_PARENT_2003"] = df["AUTO_PARENT_2003"].apply(lambda x: zero_pad_id(x, 10))

# Ensure mutable columns exist and are string
for col in ["ID_PARENT_2003_MANUAL", "STATUS", "AUTO_CONF", "AUTO_METHOD"]:
    if col not in df.columns:
        df[col] = ""
    df[col] = df[col].fillna("").astype(str)

# Load reference peta 2003
peta = gpd.read_file(GPKG_PATH, layer=GPKG_LAYER, ignore_geometry=True)
print(f"  peta_desa_2003 loaded: {len(peta):,} rows")

# Normalise peta codes
peta["prov_kode"]      = peta["prov_kode"].apply(lambda x: to_int_str(x, 2))
peta["kab_kode"]       = peta["kab_kode"].apply(lambda x: to_int_str(x, 4))
peta["kec_kode"]       = peta["kec_kode"].apply(lambda x: to_int_str(x, 7))
peta["id_parent_2003"] = peta["id_parent_2003"].apply(lambda x: zero_pad_id(x, 10))

# Pre-compute cleaned desa name for peta reference
peta["nm_desa_clean"] = peta["nm_desa"].apply(clean_name)

# ─────────────────────────────────────────────────────────────────────────────
# Build lookup structures for fast matching
# ─────────────────────────────────────────────────────────────────────────────
# kab_kode → list of (nm_desa_clean, id_parent_2003)
peta_by_kab  = peta.groupby("kab_kode")[["nm_desa_clean","id_parent_2003"]].apply(
    lambda g: list(zip(g["nm_desa_clean"], g["id_parent_2003"]))
).to_dict()
# prov_kode → list of (nm_desa_clean, id_parent_2003)
peta_by_prov = peta.groupby("prov_kode")[["nm_desa_clean","id_parent_2003"]].apply(
    lambda g: list(zip(g["nm_desa_clean"], g["id_parent_2003"]))
).to_dict()
# kab_kode → list of (nm_desa_clean[:3], id_parent_2003) for prefix fallback
peta_prefix_by_kab = {}
for kab, rows in peta_by_kab.items():
    peta_prefix_by_kab[kab] = [(nm[:3], pid) for nm, pid in rows if len(nm) >= 3]

print("  Lookup structures built.")

# ─────────────────────────────────────────────────────────────────────────────
# Import rapidfuzz
# ─────────────────────────────────────────────────────────────────────────────
try:
    from rapidfuzz import fuzz, process as rfprocess
    USE_RAPIDFUZZ = True
    print("  Using rapidfuzz for fuzzy matching.")
except ImportError:
    import difflib
    USE_RAPIDFUZZ = False
    print("  rapidfuzz not found — falling back to difflib.")

def fuzzy_best(query, candidates):
    """
    Return (best_match_string, score_0_100) against a list of candidate strings.
    Uses rapidfuzz WRatio if available, else difflib SequenceMatcher.
    Candidates is list of strings.
    """
    if not candidates or not query:
        return None, 0
    if USE_RAPIDFUZZ:
        result = rfprocess.extractOne(query, candidates, scorer=fuzz.WRatio)
        if result is None:
            return None, 0
        best_str, score, _ = result
        return best_str, score
    else:
        best_str = max(candidates, key=lambda c: difflib.SequenceMatcher(None, query, c).ratio())
        score = difflib.SequenceMatcher(None, query, best_str).ratio() * 100
        return best_str, score

# ─────────────────────────────────────────────────────────────────────────────
# TIER COUNTERS
# ─────────────────────────────────────────────────────────────────────────────
tier_counts = {
    "AUTO_HIGH":       0,
    "AUTO_MEDIUM":     0,
    "FUZZY_HIGH":      0,
    "FUZZY_MEDIUM":    0,
    "FUZZY_LOW":       0,
    "FUZZY_PROV_HIGH": 0,
    "FUZZY_PROV_LOW":  0,
    "KAB_PREFIX":      0,
    "NEEDS_MANUAL":    0,
}

# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 – TIER 1: Copy from AUTO for HIGH and MEDIUM
# ─────────────────────────────────────────────────────────────────────────────
print("\nSTEP 1 – Tier 1: Copy AUTO for HIGH / MEDIUM …")
mask_high   = df["AUTO_CONF"] == "HIGH"
mask_medium = df["AUTO_CONF"] == "MEDIUM"
mask_has_auto = df["AUTO_PARENT_2003"].str.len() > 0

t1_high   = mask_high   & mask_has_auto
t1_medium = mask_medium & mask_has_auto

df.loc[t1_high,   "ID_PARENT_2003_MANUAL"] = df.loc[t1_high,   "AUTO_PARENT_2003"]
df.loc[t1_high,   "STATUS"]                = "AUTO_HIGH"

df.loc[t1_medium, "ID_PARENT_2003_MANUAL"] = df.loc[t1_medium, "AUTO_PARENT_2003"]
df.loc[t1_medium, "STATUS"]                = "AUTO_MEDIUM"

tier_counts["AUTO_HIGH"]   = int(t1_high.sum())
tier_counts["AUTO_MEDIUM"] = int(t1_medium.sum())
print(f"  AUTO_HIGH   filled: {tier_counts['AUTO_HIGH']:,}")
print(f"  AUTO_MEDIUM filled: {tier_counts['AUTO_MEDIUM']:,}")

# Remaining rows that need fuzzy resolution
remaining_mask = df["ID_PARENT_2003_MANUAL"].str.len() == 0

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 – TIER 2: Fuzzy match within same KAB
# ─────────────────────────────────────────────────────────────────────────────
print(f"\nSTEP 2 – Tier 2: Fuzzy match within KAB ({remaining_mask.sum():,} rows remaining) …")

remaining_idx = df.index[remaining_mask].tolist()
batch_size = 1000
processed = 0

for i in remaining_idx:
    row   = df.loc[i]
    kab   = row["KAB_KODE"]
    qname = clean_name(row["NM_DESA"])

    candidates = peta_by_kab.get(kab, [])
    if not candidates or not qname:
        processed += 1
        continue

    cand_names = [nm for nm, _ in candidates]
    cand_ids   = {nm: pid for nm, pid in candidates}

    best_nm, score = fuzzy_best(qname, cand_names)

    # Count how many candidates share this best score (check uniqueness)
    if USE_RAPIDFUZZ:
        all_results = rfprocess.extract(qname, cand_names, scorer=fuzz.WRatio, limit=None)
        top_score   = all_results[0][1] if all_results else 0
        top_matches = [r for r in all_results if abs(r[1] - top_score) < 0.01]
    else:
        scores      = [(nm, difflib.SequenceMatcher(None, qname, nm).ratio() * 100)
                       for nm in cand_names]
        top_score   = max(s for _, s in scores)
        top_matches = [(nm, s) for nm, s in scores if abs(s - top_score) < 0.01]

    n_top = len(top_matches)
    score = top_score

    if score >= 90 and n_top == 1:
        df.loc[i, "ID_PARENT_2003_MANUAL"] = cand_ids[best_nm]
        df.loc[i, "STATUS"]     = "FUZZY_HIGH"
        df.loc[i, "AUTO_CONF"]  = "HIGH"
        df.loc[i, "AUTO_METHOD"] = "FUZZY_KAB_90"
        tier_counts["FUZZY_HIGH"] += 1
    elif 80 <= score < 90 and n_top == 1:
        df.loc[i, "ID_PARENT_2003_MANUAL"] = cand_ids[best_nm]
        df.loc[i, "STATUS"]     = "FUZZY_MEDIUM"
        df.loc[i, "AUTO_CONF"]  = "MEDIUM"
        df.loc[i, "AUTO_METHOD"] = "FUZZY_KAB_80"
        tier_counts["FUZZY_MEDIUM"] += 1
    elif 70 <= score < 80 and n_top == 1:
        df.loc[i, "ID_PARENT_2003_MANUAL"] = cand_ids[best_nm]
        df.loc[i, "STATUS"]     = "FUZZY_LOW"
        df.loc[i, "AUTO_CONF"]  = "LOW"
        df.loc[i, "AUTO_METHOD"] = "FUZZY_KAB_70"
        tier_counts["FUZZY_LOW"] += 1

    processed += 1
    if processed % batch_size == 0:
        print(f"  … {processed:,} / {len(remaining_idx):,} processed")

print(f"  Tier 2 complete.")
print(f"  FUZZY_HIGH   filled: {tier_counts['FUZZY_HIGH']:,}")
print(f"  FUZZY_MEDIUM filled: {tier_counts['FUZZY_MEDIUM']:,}")
print(f"  FUZZY_LOW    filled: {tier_counts['FUZZY_LOW']:,}")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 – TIER 3: Fuzzy match within same PROV (still-NONE after Tier 2)
# ─────────────────────────────────────────────────────────────────────────────
still_none = df["ID_PARENT_2003_MANUAL"].str.len() == 0
print(f"\nSTEP 3 – Tier 3: Fuzzy match within PROV ({still_none.sum():,} rows remaining) …")

remaining_idx3 = df.index[still_none].tolist()
processed3 = 0

for i in remaining_idx3:
    row   = df.loc[i]
    prov  = row["PROV_KODE"]
    qname = clean_name(row["NM_DESA"])

    candidates = peta_by_prov.get(prov, [])
    if not candidates or not qname:
        processed3 += 1
        continue

    cand_names = [nm for nm, _ in candidates]
    cand_ids   = {nm: pid for nm, pid in candidates}

    if USE_RAPIDFUZZ:
        all_results = rfprocess.extract(qname, cand_names, scorer=fuzz.WRatio, limit=None)
        top_score   = all_results[0][1] if all_results else 0
        top_matches = [r for r in all_results if abs(r[1] - top_score) < 0.01]
        best_nm     = all_results[0][0] if all_results else None
    else:
        scores      = [(nm, difflib.SequenceMatcher(None, qname, nm).ratio() * 100)
                       for nm in cand_names]
        top_score   = max(s for _, s in scores)
        top_matches = [(nm, s) for nm, s in scores if abs(s - top_score) < 0.01]
        best_nm     = max(scores, key=lambda x: x[1])[0]

    n_top = len(top_matches)
    score = top_score

    if score >= 85 and n_top == 1:
        df.loc[i, "ID_PARENT_2003_MANUAL"] = cand_ids[best_nm]
        df.loc[i, "STATUS"]     = "FUZZY_PROV_HIGH"
        df.loc[i, "AUTO_CONF"]  = "MEDIUM"
        df.loc[i, "AUTO_METHOD"] = "FUZZY_PROV_85"
        tier_counts["FUZZY_PROV_HIGH"] += 1
    elif 75 <= score < 85 and n_top == 1:
        df.loc[i, "ID_PARENT_2003_MANUAL"] = cand_ids[best_nm]
        df.loc[i, "STATUS"]     = "FUZZY_PROV_LOW"
        df.loc[i, "AUTO_CONF"]  = "LOW"
        df.loc[i, "AUTO_METHOD"] = "FUZZY_PROV_75"
        tier_counts["FUZZY_PROV_LOW"] += 1

    processed3 += 1
    if processed3 % 500 == 0:
        print(f"  … {processed3:,} / {len(remaining_idx3):,} processed")

print(f"  Tier 3 complete.")
print(f"  FUZZY_PROV_HIGH filled: {tier_counts['FUZZY_PROV_HIGH']:,}")
print(f"  FUZZY_PROV_LOW  filled: {tier_counts['FUZZY_PROV_LOW']:,}")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 – TIER 4: KAB single-child first-3-chars prefix fallback
# ─────────────────────────────────────────────────────────────────────────────
still_none4 = df["ID_PARENT_2003_MANUAL"].str.len() == 0
print(f"\nSTEP 4 – Tier 4: KAB prefix fallback ({still_none4.sum():,} rows remaining) …")

remaining_idx4 = df.index[still_none4].tolist()
for i in remaining_idx4:
    row   = df.loc[i]
    kab   = row["KAB_KODE"]
    qname = clean_name(row["NM_DESA"])
    if not qname or len(qname) < 3:
        continue

    q_prefix  = qname[:3]
    prefix_list = peta_prefix_by_kab.get(kab, [])
    matches   = [(nm_prefix, pid) for nm_prefix, pid in prefix_list if nm_prefix == q_prefix]

    if len(matches) == 1:
        df.loc[i, "ID_PARENT_2003_MANUAL"] = matches[0][1]
        df.loc[i, "STATUS"]     = "KAB_PREFIX"
        df.loc[i, "AUTO_CONF"]  = "LOW"
        df.loc[i, "AUTO_METHOD"] = "KAB_PREFIX_3CHAR"
        tier_counts["KAB_PREFIX"] += 1

print(f"  KAB_PREFIX filled: {tier_counts['KAB_PREFIX']:,}")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 – TIER 5: Mark remaining as NEEDS_MANUAL
# ─────────────────────────────────────────────────────────────────────────────
still_none5 = df["ID_PARENT_2003_MANUAL"].str.len() == 0
df.loc[still_none5, "STATUS"]               = "NEEDS_MANUAL"
df.loc[still_none5, "ID_PARENT_2003_MANUAL"] = ""
tier_counts["NEEDS_MANUAL"] = int(still_none5.sum())
print(f"\nSTEP 5 – Tier 5: NEEDS_MANUAL remaining: {tier_counts['NEEDS_MANUAL']:,}")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 6 – Build per-wave breakdown
# ─────────────────────────────────────────────────────────────────────────────
print("\nSTEP 6 – Building per-wave breakdown …")
status_cats = ["AUTO_HIGH","AUTO_MEDIUM","FUZZY_HIGH","FUZZY_MEDIUM","FUZZY_LOW",
               "FUZZY_PROV_HIGH","FUZZY_PROV_LOW","KAB_PREFIX","NEEDS_MANUAL"]

wave_summary_rows = []
for wave in [2005,2008,2011,2014,2018,2021,2024]:
    sub = df[df["WAVE"] == str(wave)]
    row = {"WAVE": wave, "N_TOTAL": len(sub)}
    for s in status_cats:
        row[s] = int((sub["STATUS"] == s).sum())
    row["N_FILLED"] = int((sub["ID_PARENT_2003_MANUAL"].str.len() > 0).sum())
    row["N_EMPTY"]  = int((sub["ID_PARENT_2003_MANUAL"].str.len() == 0).sum())
    wave_summary_rows.append(row)

# Total row
total_row = {"WAVE": "TOTAL", "N_TOTAL": len(df)}
for s in status_cats:
    total_row[s] = int((df["STATUS"] == s).sum())
total_row["N_FILLED"] = int((df["ID_PARENT_2003_MANUAL"].str.len() > 0).sum())
total_row["N_EMPTY"]  = int((df["ID_PARENT_2003_MANUAL"].str.len() == 0).sum())
wave_summary_rows.append(total_row)

wave_summary_df = pd.DataFrame(wave_summary_rows)

# ─────────────────────────────────────────────────────────────────────────────
# Build updated check_summary (replace existing format)
# ─────────────────────────────────────────────────────────────────────────────
cs_rows = []
for wave in [2005,2008,2011,2014,2018,2021,2024]:
    sub = df[df["WAVE"] == str(wave)]
    n_total   = len(sub)
    n_high    = int((sub["AUTO_CONF"] == "HIGH").sum())
    n_medium  = int((sub["AUTO_CONF"] == "MEDIUM").sum())
    n_low     = int((sub["AUTO_CONF"] == "LOW").sum())
    n_none    = int(((sub["AUTO_CONF"] != "HIGH") & (sub["AUTO_CONF"] != "MEDIUM")
                     & (sub["AUTO_CONF"] != "LOW")).sum())
    pct = round((n_high + n_medium) / n_total * 100, 2) if n_total > 0 else 0.0
    cs_rows.append({"WAVE": wave, "N_TOTAL": n_total,
                    "N_HIGH": n_high, "N_MEDIUM": n_medium,
                    "N_LOW": n_low, "N_NONE": n_none, "PCT_HIGH_MEDIUM": pct})

# total
n_total  = len(df)
n_high   = int((df["AUTO_CONF"] == "HIGH").sum())
n_medium = int((df["AUTO_CONF"] == "MEDIUM").sum())
n_low    = int((df["AUTO_CONF"] == "LOW").sum())
n_none   = int(((df["AUTO_CONF"] != "HIGH") & (df["AUTO_CONF"] != "MEDIUM")
                & (df["AUTO_CONF"] != "LOW")).sum())
pct_total = round((n_high + n_medium) / n_total * 100, 2) if n_total > 0 else 0.0
cs_rows.append({"WAVE": "TOTAL", "N_TOTAL": n_total,
                "N_HIGH": n_high, "N_MEDIUM": n_medium,
                "N_LOW": n_low, "N_NONE": n_none, "PCT_HIGH_MEDIUM": pct_total})
check_summary_df = pd.DataFrame(cs_rows)

# ─────────────────────────────────────────────────────────────────────────────
# Build auto_suggestions_HIGH (rows where AUTO_CONF == HIGH or MEDIUM)
# ─────────────────────────────────────────────────────────────────────────────
auto_sug_df = df[df["AUTO_CONF"].isin(["HIGH","MEDIUM"])].copy()
print(f"  auto_suggestions_HIGH will have {len(auto_sug_df):,} rows")

# ─────────────────────────────────────────────────────────────────────────────
# Build per-wave DataFrames from updated main df
# ─────────────────────────────────────────────────────────────────────────────
wave_dfs = {}
for ws in WAVE_SHEETS:
    yr = ws.replace("wave_", "")
    wave_dfs[ws] = df[df["WAVE"] == yr].copy()
    print(f"  {ws}: {len(wave_dfs[ws]):,} rows")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 7 – Write back to Excel (openpyxl, preserve protected sheets)
# ─────────────────────────────────────────────────────────────────────────────
print("\nSTEP 7 – Writing output to Excel …")
print(f"  Loading workbook (this may take a moment) …")

wb = load_workbook(EXCEL_PATH)

def overwrite_sheet(wb, sheet_name, new_df):
    """
    Delete existing sheet, create fresh sheet with header + data rows.
    Preserves column order of new_df.
    """
    if sheet_name in wb.sheetnames:
        idx = wb.sheetnames.index(sheet_name)
        del wb[sheet_name]
        ws = wb.create_sheet(sheet_name, idx)
    else:
        ws = wb.create_sheet(sheet_name)

    # Write header
    ws.append(new_df.columns.tolist())

    # Write data rows
    for row_vals in new_df.itertuples(index=False, name=None):
        clean_row = []
        for v in row_vals:
            if pd.isna(v) if not isinstance(v, str) else False:
                clean_row.append(None)
            elif v == "" or v is None:
                clean_row.append(None)
            else:
                clean_row.append(v)
        ws.append(clean_row)

print("  Overwriting all_unmatched …")
overwrite_sheet(wb, "all_unmatched", df)

for ws_name, wdf in wave_dfs.items():
    print(f"  Overwriting {ws_name} …")
    overwrite_sheet(wb, ws_name, wdf)

print("  Overwriting check_summary …")
overwrite_sheet(wb, "check_summary", check_summary_df)

print("  Overwriting auto_suggestions_HIGH …")
overwrite_sheet(wb, "auto_suggestions_HIGH", auto_sug_df)

print(f"  Saving workbook to {EXCEL_PATH} …")
wb.save(EXCEL_PATH)
wb.close()
print("  Saved.")

# ─────────────────────────────────────────────────────────────────────────────
# FINAL REPORT
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("FINAL REPORT")
print("=" * 60)

print("\n--- Per-tier resolution counts ---")
for tier, cnt in tier_counts.items():
    print(f"  {tier:<18} : {cnt:>6,}")

print("\n--- Per-wave final breakdown ---")
header = f"{'WAVE':>6} | {'TOTAL':>6} | {'A_HIGH':>7} | {'A_MED':>6} | {'FZ_H':>5} | {'FZ_M':>5} | {'FZ_L':>5} | {'FP_H':>5} | {'FP_L':>5} | {'KABPFX':>7} | {'MANUAL':>7} | {'FILLED':>7} | {'EMPTY':>6}"
print(header)
print("-" * len(header))
for r in wave_summary_rows:
    print(
        f"  {str(r['WAVE']):>4} | {r['N_TOTAL']:>6,} | "
        f"{r['AUTO_HIGH']:>7,} | {r['AUTO_MEDIUM']:>6,} | "
        f"{r['FUZZY_HIGH']:>5,} | {r['FUZZY_MEDIUM']:>5,} | {r['FUZZY_LOW']:>5,} | "
        f"{r['FUZZY_PROV_HIGH']:>5,} | {r['FUZZY_PROV_LOW']:>5,} | "
        f"{r['KAB_PREFIX']:>7,} | {r['NEEDS_MANUAL']:>7,} | "
        f"{r['N_FILLED']:>7,} | {r['N_EMPTY']:>6,}"
    )

total_filled = int((df["ID_PARENT_2003_MANUAL"].str.len() > 0).sum())
total_empty  = int((df["ID_PARENT_2003_MANUAL"].str.len() == 0).sum())
print(f"\n--- Overall ---")
print(f"  Total rows           : {len(df):,}")
print(f"  ID filled            : {total_filled:,}  ({total_filled/len(df)*100:.1f}%)")
print(f"  ID empty (MANUAL)    : {total_empty:,}  ({total_empty/len(df)*100:.1f}%)")

print("\nDone. Output saved to:")
print(f"  {EXCEL_PATH}")
