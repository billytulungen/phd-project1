#!/usr/bin/env python3
"""
Build chain crosswalk: All PODES waves -> 2003 parent village ID.

Uses BPS Master File Desa (MFD) crosswalk files to trace village codes
through administrative splits (pemekaran) back to their 2003 parent boundary.

Sources:
  1. village_crosswalk_1998_2013/*.dbf  -> ID2003 <-> ID2005 <-> IDPODES(2008) <-> IDPODES11/ID_PODES11(2011) <-> ID2013_1
  2. village_crosswalk_2010_2015/*.dbf  -> ID2011_1 <-> ID2013_1 <-> IDPODES14(2014) <-> ID2015_1
  3. data_histori_2014_2_hingga_2019_2.xlsx -> DESA2014_2 -> DESA2018_1 (->2018)
  4. hirarki_desa_2019_2020.dbf -> hirarki_desa_2020.dbf -> hirarki_desa_2021.dbf  (->2021)
  5. village_crosswalk_2020_2024/mfd_2021*.csv + mfd_2024*.csv -> supplemental 2021->2024 exact match
  6. For 2024 remainder: Papua 2023 recode + code match to DESA2021_1

Output: 3. temp/chain_crosswalk_to_2003.csv
  Columns: wave_id (10-digit str), id_parent_2003 (10-digit str), year_podes (int), match_method (str)
"""

import os
import dbfread
import pandas as pd
from collections import defaultdict

os.chdir("/Users/billytulungen/PhD Project/2. paper 1/")

CROSSWALK_DIR_98_13 = "00. rawdata/Crosswalks/village_crosswalk_1998_2013/"
CROSSWALK_DIR_10_15 = "00. rawdata/Crosswalks/village_crosswalk_2010_2015/"
CROSSWALK_DIR_14_21 = "00. rawdata/Crosswalks/village_crosswalk_2014_2021/"
HISTORI_DIR = "00. rawdata/Crosswalks/village_crosswalk_2014_2021/Histori desa 2014 2021/"
CROSSWALK_DIR_20_24 = "00. rawdata/Crosswalks/village_crosswalk_2020_2024/"

def is_village(code):
    """Check if a 10-digit BPS code is village-level (not prov/kab/kec aggregate)"""
    return (isinstance(code, str) and len(code) == 10
            and not code.endswith('000000') and not code.endswith('000'))


# ================================================================
# STEP 1: Load 1998-2013 crosswalk (all provinces)
# ================================================================
print("=" * 60)
print("STEP 1: Loading village_crosswalk_1998_2013...")

rows_1998_2013 = []
for f in sorted(os.listdir(CROSSWALK_DIR_98_13)):
    if f.endswith('.dbf'):
        db = dbfread.DBF(CROSSWALK_DIR_98_13 + f, encoding='latin1')
        for r in db:
            rows_1998_2013.append(r)

df_98_13 = pd.DataFrame(rows_1998_2013)
n_files = len([f for f in os.listdir(CROSSWALK_DIR_98_13) if f.endswith('.dbf')])
print(f"  Loaded {len(df_98_13)} records from {n_files} province files")

# Filter to village-level
mask = df_98_13['ID2003'].apply(is_village)
df_98_13 = df_98_13[mask].copy()
print(f"  Village-level records: {len(df_98_13)}")

# ---- 2005: ID2003 -> ID2005 ----
xw_2005 = df_98_13[['ID2003', 'ID2005']].copy()
xw_2005 = xw_2005[xw_2005['ID2005'].apply(is_village)]
xw_2005 = xw_2005.rename(columns={'ID2005': 'wave_id', 'ID2003': 'id_parent_2003'})
xw_2005['year_podes'] = 2005
xw_2005 = xw_2005.drop_duplicates(subset='wave_id', keep='first')
print(f"  2005 mappings: {len(xw_2005)}")

# ---- 2008: ID2003 -> IDPODES ----
xw_2008 = df_98_13[['ID2003', 'IDPODES']].copy()
xw_2008 = xw_2008[xw_2008['IDPODES'].apply(is_village)]
xw_2008 = xw_2008.rename(columns={'IDPODES': 'wave_id', 'ID2003': 'id_parent_2003'})
xw_2008['year_podes'] = 2008
xw_2008 = xw_2008.drop_duplicates(subset='wave_id', keep='first')
print(f"  2008 mappings (from 1998-2013): {len(xw_2008)}")

# ---- 2011: ID2003 -> PODES 2011 ID ----
# Column name varies across province files:
#   'IDPODES11' (no underscore): 25 provinces (Java, Kalimantan, Sulawesi, Maluku, Papua, Bali/NTB/NTT)
#   'ID_PODES11' (with underscore): 9 provinces (mostly Sumatera + DKI Jakarta)
# Solution: merge both columns into a single working column.
df_98_13['_podes11'] = None
if 'IDPODES11' in df_98_13.columns:
    df_98_13['_podes11'] = df_98_13['IDPODES11'].apply(
        lambda x: str(x) if x and is_village(str(x)) else None)
if 'ID_PODES11' in df_98_13.columns:
    null_mask = df_98_13['_podes11'].isna()
    df_98_13.loc[null_mask, '_podes11'] = df_98_13.loc[null_mask, 'ID_PODES11'].apply(
        lambda x: str(x) if x and is_village(str(x)) else None)

xw_2011_a = df_98_13[df_98_13['_podes11'].notna()][['ID2003', '_podes11']].copy()
xw_2011_a = xw_2011_a.rename(columns={'_podes11': 'wave_id', 'ID2003': 'id_parent_2003'})
xw_2011_a['year_podes'] = 2011
xw_2011_a = xw_2011_a.drop_duplicates(subset='wave_id', keep='first')
print(f"  2011 mappings (IDPODES11 + ID_PODES11 combined): {len(xw_2011_a)}")

# ---- Build ID2013_1 -> ID2003 reverse map (needed for all later chains) ----
map_2013_to_2003 = {}
for _, row in df_98_13.iterrows():
    id03 = str(row['ID2003'])
    id13 = str(row.get('ID2013_1', ''))
    if is_village(id03) and is_village(id13):
        if id13 not in map_2013_to_2003:
            map_2013_to_2003[id13] = id03

print(f"  ID2013->ID2003 reverse map: {len(map_2013_to_2003)} entries")


# ================================================================
# STEP 2: Load 2010-2015 crosswalk -> supplement 2008/2011, build 2014
# ================================================================
print("\n" + "=" * 60)
print("STEP 2: Loading village_crosswalk_2010_2015...")

rows_10_15 = []
for f in sorted(os.listdir(CROSSWALK_DIR_10_15)):
    if f.endswith('.dbf'):
        db = dbfread.DBF(CROSSWALK_DIR_10_15 + f, encoding='latin1')
        for r in db:
            rows_10_15.append(r)

df_10_15 = pd.DataFrame(rows_10_15)
print(f"  Loaded {len(df_10_15)} records")

# Filter village-level
mask_10_15 = df_10_15['ID2013_1'].apply(is_village)
df_10_15v = df_10_15[mask_10_15].copy()
print(f"  Village-level records: {len(df_10_15v)}")

# ---- Supplement 2011: ID2011_1 -> ID2013_1 -> ID2003 ----
xw_2011_b_rows = []
for _, row in df_10_15v.iterrows():
    id11 = str(row.get('ID2011_1', ''))
    id13 = str(row.get('ID2013_1', ''))
    if is_village(id11) and is_village(id13):
        # Chain: 2011 -> 2013 -> 2003
        id03 = map_2013_to_2003.get(id13, id13)  # fallback: assume same as 2013
        xw_2011_b_rows.append({'wave_id': id11, 'id_parent_2003': id03, 'year_podes': 2011})

xw_2011_b = pd.DataFrame(xw_2011_b_rows).drop_duplicates(subset='wave_id', keep='first')
print(f"  2011 supplement (from 2010-2015 via 2013->2003): {len(xw_2011_b)}")

# Combine 2011: original + supplement (prioritize original)
xw_2011_ids = set(xw_2011_a['wave_id'])
xw_2011_new = xw_2011_b[~xw_2011_b['wave_id'].isin(xw_2011_ids)]
xw_2011 = pd.concat([xw_2011_a, xw_2011_new], ignore_index=True)
print(f"  2011 COMBINED: {len(xw_2011)} (was {len(xw_2011_a)}, +{len(xw_2011_new)} new)")

# ---- Supplement 2008: some IDPODES missing in 1998-2013, but 2010-2015 has ID2010_1 ----
# 2010-2015 file has IDPODES14 but not IDPODES08. However, we can check if 2008 code
# matches 2011 code (many do); already captured. Skip 2008 supplement for now.

# ---- Build 2014: IDPODES14 -> ID2013_1 -> ID2003 ----
map_p14_to_2013 = {}
for _, row in df_10_15v.iterrows():
    p14 = str(row.get('IDPODES14', ''))
    id13 = str(row.get('ID2013_1', ''))
    if is_village(p14) and is_village(id13):
        map_p14_to_2013[p14] = id13

xw_2014_rows = []
for p14, id13 in map_p14_to_2013.items():
    id03 = map_2013_to_2003.get(id13, id13)
    xw_2014_rows.append({'wave_id': p14, 'id_parent_2003': id03, 'year_podes': 2014})

xw_2014 = pd.DataFrame(xw_2014_rows).drop_duplicates(subset='wave_id', keep='first')
print(f"  2014 mappings (PODES14->2013->2003): {len(xw_2014)}")

# Build map for later: PODES14 code -> 2003
map_p14_to_2003 = dict(zip(xw_2014['wave_id'], xw_2014['id_parent_2003']))


# ================================================================
# STEP 3: Load 2014-2021 histori -> chain to 2003
# ================================================================
print("\n" + "=" * 60)
print("STEP 3: Loading data_histori_2014_2_hingga_2019_2.xlsx...")

df_histori = pd.read_excel(HISTORI_DIR + "data_histori_2014_2_hingga_2019_2.xlsx",
                           dtype=str)
print(f"  Loaded {len(df_histori)} records")

# Filter village-level
df_histori = df_histori[df_histori['DESA2014_2'].apply(is_village)].copy()
print(f"  Village-level records: {len(df_histori)}")

# Load hirarki_desa chain files
print("  Loading hirarki_desa files...")
df_19_20 = pd.DataFrame(list(dbfread.DBF(CROSSWALK_DIR_14_21 + "hirarki_desa_2019_2020.dbf", encoding='latin1')))
df_20 = pd.DataFrame(list(dbfread.DBF(CROSSWALK_DIR_14_21 + "hirarki_desa_2020.dbf", encoding='latin1')))
df_21 = pd.DataFrame(list(dbfread.DBF(CROSSWALK_DIR_14_21 + "hirarki_desa_2021.dbf", encoding='latin1')))
print(f"  hirarki 2019->2020: {len(df_19_20)}")
print(f"  hirarki 2020: {len(df_20)}")
print(f"  hirarki 2021: {len(df_21)}")

# ---- Build all intermediate maps ----

# DESA2018_1 -> DESA2014_2 (from histori)
map_2018_to_2014 = {}
for _, row in df_histori.iterrows():
    d14 = str(row.get('DESA2014_2', ''))
    d18 = str(row.get('DESA2018_1', ''))
    if is_village(d18) and is_village(d14):
        map_2018_to_2014[d18] = d14

# DESA2018_2 -> DESA2018_1 (from histori)
map_18_2_to_18_1 = {}
for _, row in df_histori.iterrows():
    d18_1 = str(row.get('DESA2018_1', ''))
    d18_2 = str(row.get('DESA2018_2', ''))
    if is_village(d18_1) and is_village(d18_2):
        map_18_2_to_18_1[d18_2] = d18_1

# DESA2019_2 -> DESA2018_2 (from histori, reverse)
map_19_2_to_18_2 = {}
for _, row in df_histori.iterrows():
    d18_2 = str(row.get('DESA2018_2', ''))
    d19_2 = str(row.get('DESA2019_2', ''))
    if is_village(d18_2) and is_village(d19_2):
        map_19_2_to_18_2[d19_2] = d18_2

# DESA2020_1 -> DESA2019_2 (from hirarki_desa_2019_2020)
map_20_1_to_19_2 = {}
for _, row in df_19_20.iterrows():
    d19_2 = str(row['DESA2019_2'])
    d20_1 = str(row['DESA2020_1'])
    if is_village(d19_2) and is_village(d20_1):
        map_20_1_to_19_2[d20_1] = d19_2

# DESA2020_2 -> DESA2020_1 (from hirarki_desa_2020)
map_20_2_to_20_1 = {}
for _, row in df_20.iterrows():
    d20_1 = str(row['DESA2020_1'])
    d20_2 = str(row['DESA2020_2'])
    if is_village(d20_1) and is_village(d20_2):
        map_20_2_to_20_1[d20_2] = d20_1

# DESA2021_1 -> DESA2020_2 (from hirarki_desa_2021)
map_21_1_to_20_2 = {}
for _, row in df_21.iterrows():
    d20_2 = str(row['DESA2020_2'])
    d21_1 = str(row['DESA2021_1'])
    if is_village(d20_2) and is_village(d21_1):
        map_21_1_to_20_2[d21_1] = d20_2

print(f"  Intermediate maps built:")
print(f"    2018->2014: {len(map_2018_to_2014)}")
print(f"    18_2->18_1: {len(map_18_2_to_18_1)}")
print(f"    19_2->18_2: {len(map_19_2_to_18_2)}")
print(f"    20_1->19_2: {len(map_20_1_to_19_2)}")
print(f"    20_2->20_1: {len(map_20_2_to_20_1)}")
print(f"    21_1->20_2: {len(map_21_1_to_20_2)}")

# ---- Build 2018 -> 2003 ----
xw_2018_rows = []
for d18, d14 in map_2018_to_2014.items():
    # DESA2014_2 ~ IDPODES14 (same year, semester 2 = end of year = PODES enumeration)
    id03 = map_p14_to_2003.get(d14)
    if not id03:
        # Try direct: d14 as 2003 code
        id03 = d14 if d14 in map_2013_to_2003 else None
    if id03:
        xw_2018_rows.append({'wave_id': d18, 'id_parent_2003': id03, 'year_podes': 2018})

xw_2018 = pd.DataFrame(xw_2018_rows).drop_duplicates(subset='wave_id', keep='first')
print(f"\n  2018 mappings (2018->2014->2013->2003): {len(xw_2018)}")

# ---- Build 2021 -> 2003 ----
def chain_2021_to_2003(d21_1):
    """Full chain: DESA2021_1 -> 2020_2 -> 2020_1 -> 2019_2 -> 2018_2 -> 2018_1 -> 2014_2 -> 2003"""
    d20_2 = map_21_1_to_20_2.get(d21_1)
    if not d20_2: return None
    d20_1 = map_20_2_to_20_1.get(d20_2)
    if not d20_1: return None
    d19_2 = map_20_1_to_19_2.get(d20_1)
    if not d19_2: return None
    d18_2 = map_19_2_to_18_2.get(d19_2)
    if not d18_2: return None
    d18_1 = map_18_2_to_18_1.get(d18_2)
    if not d18_1: return None
    d14 = map_2018_to_2014.get(d18_1)
    if not d14: return None
    return map_p14_to_2003.get(d14)

all_2021_ids = set(df_21['DESA2021_1'].astype(str))
all_2021_ids = [x for x in all_2021_ids if is_village(x)]

xw_2021_rows = []
for d21 in all_2021_ids:
    id03 = chain_2021_to_2003(d21)
    if id03:
        xw_2021_rows.append({'wave_id': d21, 'id_parent_2003': id03, 'year_podes': 2021})

xw_2021 = pd.DataFrame(xw_2021_rows).drop_duplicates(subset='wave_id', keep='first')
print(f"  2021 mappings (full chain 2021->...->2003): {len(xw_2021)} out of {len(all_2021_ids)}")

# ---- Fallback 2021: Tier 2 supplement, try 2021 -> 2018 directly ----
# When the full 7-step chain fails (a link breaks midway), many villages are
# in fact stable from 2018 to 2021 (same code) but are missed by the chain
# because the hirarki files are incomplete.
# Approach: treat DESA2021_1 = DESA2018_1 (stable), then chain 2018 -> 2014 -> 2003.
# Valid because most 2018-2021 village splits are already in the hirarki files;
# the remaining chain failures are most likely stable villages.
print(f"\n  Fallback 2021: trying the assumption DESA2021_1 = DESA2018_1 (stable) ...")
xw_2021_resolved_ids = set(xw_2021['wave_id'])
fallback_2021_rows = []
for d21 in all_2021_ids:
    if d21 not in xw_2021_resolved_ids:
        # Tier 2 supplement: assume 2021 code = 2018_1 code, then chain 2018 -> 2014 -> 2003
        d14 = map_2018_to_2014.get(d21)
        if d14:
            id03 = map_p14_to_2003.get(d14)
            if id03:
                fallback_2021_rows.append({
                    'wave_id': d21, 'id_parent_2003': id03, 'year_podes': 2021
                })

xw_2021_fb = pd.DataFrame(fallback_2021_rows).drop_duplicates(subset='wave_id', keep='first')
print(f"  Fallback 2021 (via 2018 direct): +{len(xw_2021_fb)} villages recovered")
xw_2021 = pd.concat([xw_2021, xw_2021_fb], ignore_index=True)
xw_2021 = xw_2021.drop_duplicates(subset='wave_id', keep='first')
print(f"  2021 FINAL: {len(xw_2021)} mappings (of {len(all_2021_ids)} total)")

# Build 2021 lookup for 2024 matching
map_2021_to_2003 = dict(zip(xw_2021['wave_id'], xw_2021['id_parent_2003']))


# ================================================================
# STEP 4: Build 2024 -> 2003 (via 2021 + Papua recode)
# ================================================================
print("\n" + "=" * 60)
print("STEP 4: Building 2024 crosswalk...")

def papua_recode_2024(code):
    """Recode 2024 Papua new province codes back to pre-2023 codes"""
    prefix = code[:4]
    suffix = code[4:]
    remap = {
        '9202': '9107', '9203': '9106', '9201': '9108', '9205': '9109',
        '9204': '9110', '9271': '9171',
        '9501': '9401', '9502': '9413', '9503': '9414', '9504': '9415',
        '9604': '9404', '9608': '9411', '9605': '9410', '9601': '9412',
        '9607': '9433', '9602': '9434', '9606': '9435', '9603': '9436',
        '9702': '9402', '9708': '9417', '9707': '9416', '9704': '9418',
        '9705': '9431', '9706': '9432', '9703': '9430', '9701': '9429',
    }
    return remap.get(prefix, prefix) + suffix

df_2024 = pd.read_csv("00. rawdata/PODES/PODES 2024/podes2024_iddesa_gab.csv", dtype=str)
df_2024['wave_id'] = df_2024['iddesa_gab'].str.zfill(10)
df_2024 = df_2024[df_2024['wave_id'].apply(is_village)]
print(f"  Loaded 2024 iddesa_gab: {len(df_2024)} village records")

xw_2024_rows = []
for _, row in df_2024.iterrows():
    d24 = str(row['wave_id'])
    d24_recoded = papua_recode_2024(d24)
    # Match to 2021 code (most villages keep same code 2021->2024)
    id03 = map_2021_to_2003.get(d24_recoded)
    if id03:
        xw_2024_rows.append({'wave_id': d24, 'id_parent_2003': id03, 'year_podes': 2024})

xw_2024 = pd.DataFrame(xw_2024_rows).drop_duplicates(subset='wave_id', keep='first')
print(f"  2024 mappings (2024->2021->...->2003): {len(xw_2024)}")

# ---- Step 4b: Supplement via MFD 2020-2024 snapshots ----
# The village_crosswalk_2020_2024 folder contains MFD snapshot CSVs (not crosswalks).
# Strategy: load mfd_2021 as an additional source for map_2021_to_2003 coverage.
# Any 2021 iddesa in mfd_2021 that already has a 2003 parent in map_2021_to_2003
# -> no new information. Only useful if mfd_2021 has iddesa values NOT covered by
# the hirarki_desa_2021.dbf chain (e.g., aggregates not in hirarki).
# MFD CSVs also enable a hop-through-snapshots approach for 2024 stragglers.
import glob

try:
    mfd21_files = glob.glob(CROSSWALK_DIR_20_24 + "mfd_2021*.csv")
    mfd24_files = glob.glob(CROSSWALK_DIR_20_24 + "mfd_2024*.csv")
    if mfd21_files and mfd24_files:
        df_mfd21 = pd.read_csv(mfd21_files[0], dtype=str)
        df_mfd24 = pd.read_csv(mfd24_files[0], dtype=str)

        # Normalize: make sure there is an 'iddesa' column and filter to village-level (kddesa != '000')
        for df in [df_mfd21, df_mfd24]:
            if 'iddesa' not in df.columns:
                # Some CSVs have kdprov+kdkab+kdkec+kddesa instead
                df['iddesa'] = (df['kdprov'].str.zfill(2) + df['kdkab'].str.zfill(2)
                               + df['kdkec'].str.zfill(3) + df['kddesa'].str.zfill(3))
        mfd21_village = df_mfd21[~df_mfd21.get('kddesa', df_mfd21.get('KDDESA','000')).isin(['000',''])]['iddesa'].str.zfill(10)
        mfd24_village = df_mfd24[~df_mfd24.get('kddesa', df_mfd24.get('KDDESA','000')).isin(['000',''])]['iddesa'].str.zfill(10)

        mfd21_set = set(mfd21_village)
        mfd24_set = set(mfd24_village)
        print(f"\n  MFD 2021 snapshot: {len(mfd21_set)} village-level iddesa")
        print(f"  MFD 2024 snapshot: {len(mfd24_set)} village-level iddesa")

        # Supplement map_2021_to_2003: mfd_2021 villages not yet in map
        mfd21_gap = mfd21_set - set(map_2021_to_2003.keys())
        print(f"  mfd_2021 villages not yet in map_2021_to_2003: {len(mfd21_gap)}")
        # (These likely need fuzzy matching in Stata; no additional info available here)

        # Supplement xw_2024: 2024 villages still unmatched after Step 4
        resolved_2024 = set(xw_2024['wave_id'])
        xw_2024_supp_rows = []
        for d24 in mfd24_set:
            if d24 in resolved_2024:
                continue
            d24_rec = papua_recode_2024(d24)
            id03 = map_2021_to_2003.get(d24_rec)
            if id03:
                xw_2024_supp_rows.append({'wave_id': d24, 'id_parent_2003': id03, 'year_podes': 2024})
        xw_2024_supp = pd.DataFrame(xw_2024_supp_rows).drop_duplicates(subset='wave_id', keep='first')
        print(f"  MFD 2024 supplement: +{len(xw_2024_supp)} additional 2024 mappings")
        xw_2024 = pd.concat([xw_2024, xw_2024_supp], ignore_index=True).drop_duplicates(subset='wave_id', keep='first')
        print(f"  2024 FINAL (after MFD supplement): {len(xw_2024)} mappings")
    else:
        print("  MFD 2020-2024 CSVs not found, skipping supplement")
except Exception as e:
    print(f"  MFD supplement failed ({e}), skipping")


# ================================================================
# STEP 5: Build 2003 self-mapping + combine all
# ================================================================
print("\n" + "=" * 60)
print("STEP 5: Combining all crosswalks...")

df_2003_csv = pd.read_csv("00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.csv", dtype=str)
df_2003_csv['wave_id'] = df_2003_csv['iddesa_gab'].str.zfill(10)
xw_2003 = df_2003_csv[df_2003_csv['wave_id'].apply(is_village)][['wave_id']].copy()
xw_2003['id_parent_2003'] = xw_2003['wave_id']
xw_2003['year_podes'] = 2003

all_xw = pd.concat([xw_2003, xw_2005, xw_2008, xw_2011, xw_2014, xw_2018, xw_2021, xw_2024],
                    ignore_index=True)
all_xw['match_method'] = 'chain_bps'
all_xw = all_xw.drop_duplicates(subset=['wave_id', 'year_podes'], keep='first')

# ================================================================
# STEP 5b: Direct-match fallback, Tier 1 supplement
# For stable villages (wave ID = 2003 ID) not covered by any BPS chain.
# This is the last safety net in Python before fuzzy matching (Tier 3-5)
# runs in Stata Stage 1.
#
# Logic: if a village in wave X has the same ID as a village in the 2003
# universe, it is stable (no split, no merge, no code change).
# Map directly: wave_id -> id_parent = wave_id.
# ================================================================
print("\n" + "=" * 60)
print("STEP 5b: Direct-match fallback (Tier 1 supplement, stable villages)...")

df_2003_ids_set = set(xw_2003['wave_id'])  # universe 2003

for yr in [2005, 2008, 2011, 2014, 2018, 2021, 2024]:
    csv_path = f"00. rawdata/PODES/PODES {yr}/podes{yr}_iddesa_gab.csv"
    df_yr = pd.read_csv(csv_path, dtype=str)
    id_col = [c for c in df_yr.columns if 'iddesa' in c.lower()][0]
    df_yr['wave_id'] = df_yr[id_col].str.zfill(10)
    df_yr = df_yr[df_yr['wave_id'].apply(is_village)]

    # IDs already in the crosswalk for this wave
    cw_yr_ids = set(all_xw[all_xw['year_podes'] == yr]['wave_id'])

    # Stable gap: wave_id = 2003 ID, but not yet in this wave's crosswalk
    stable_gap = df_yr[
        df_yr['wave_id'].isin(df_2003_ids_set) &
        ~df_yr['wave_id'].isin(cw_yr_ids)
    ][['wave_id']].copy()
    stable_gap['id_parent_2003'] = stable_gap['wave_id']
    stable_gap['year_podes']     = yr
    stable_gap['match_method']   = 'direct_stable'

    all_xw = pd.concat([all_xw, stable_gap], ignore_index=True)
    print(f"  {yr}: +{len(stable_gap):,} stable villages added (same ID as 2003)")

all_xw = all_xw.drop_duplicates(subset=['wave_id', 'year_podes'], keep='first')

# ================================================================
# STEP 5c: Orphaned-parent name-based recovery
# ----------------------------------------------------------------
# NOTE (2026-03): analysed and NOT run.
# The 11,340 orphaned parents break down as:
#   87.1% -> subdistrict absent in 2003 (genuinely new kecamatan, irreparable)
#   12.6% -> subdistrict exists in 2003 but village name differs (new split village, not a rename)
#    0.2% -> 26 subdistrict-unique cases (gain = 0 parents to n_waves=8 after testing)
# Name matching does not help because split villages carry new names.
# The real fix is Tipe B aggregation in Stata Stage 2 (collapse to 2003 borders),
# as in Cassidy (2024). Handled in clean_podes_0024.do.
# ================================================================

print(f"\nFinal crosswalk by wave (after Step 5b):")
summary = all_xw.groupby('year_podes').size()
print(summary.to_string())
print(f"\nTotal rows: {len(all_xw)}")

# Save
outpath = "3. temp/chain_crosswalk_to_2003.csv"
# Many parents in the crosswalk have an id_parent_2003 that does not exist
# in the PODES 2003 CSV ("orphaned parents"). This happens because the BPS
# MFD chain assigns a 2003 code to villages that actually split after 2003,
# or because the subdistrict code changed and the chain broke.
#
# Approach: for each orphaned parent, take its wave_id in the earliest wave
# -> find the most similar nm_desa in the same district in PODES 2003
# -> if score >= 0.92, update id_parent_2003.
#
# This is a Python version of Tier 5 (name-within-kabupaten), reaching
# villages that already have a non-null id_parent_2003 but are orphaned.
# ================================================================
print("\n" + "=" * 60)
print("STEP 5c: Orphaned-parent name-based recovery...")
print("=" * 60)

from thefuzz import fuzz as _fuzz

# --- Load PODES 2003 names (reference) ---
df03_ref = pd.read_csv(
    "00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.csv", dtype=str)
df03_ref['wave_id'] = df03_ref['iddesa_gab'].str.zfill(10)
df03_ref = df03_ref[df03_ref['wave_id'].apply(is_village)].copy()
df03_ref['nm_desa_u'] = df03_ref['nm_desa'].str.upper().str.strip()
df03_ref['nm_kec_u']  = df03_ref['nm_kec'].str.upper().str.strip()
df03_ref['kab']       = df03_ref['wave_id'].str[:4]

podes2003_ids = set(df03_ref['wave_id'])

# Build lookup: kab_code -> list of (wave_id, nm_desa_u, nm_kec_u)
kab_to_2003 = {}
for _, r in df03_ref.iterrows():
    kab_to_2003.setdefault(r['kab'], []).append(
        (r['wave_id'], r['nm_desa_u'], r['nm_kec_u']))

# --- Identify orphaned parents ---
all_orphaned = set(all_xw['id_parent_2003']) - podes2003_ids
print(f"Orphaned parents before Step 5c: {len(all_orphaned):,}")

# For each orphaned parent: earliest wave occurrence -> (wave_id, year)
orphan_rows = all_xw[all_xw['id_parent_2003'].isin(all_orphaned)].copy()
orphan_rows['year_podes_int'] = orphan_rows['year_podes'].astype(int)
orphan_earliest = (
    orphan_rows.sort_values('year_podes_int')
    .groupby('id_parent_2003')[['wave_id','year_podes_int']]
    .first()
    .reset_index()
)

# --- Build name cache for all non-2003 waves ---
name_cache = {}   # (yr, wave_id) -> (nm_desa_u, nm_kec_u, kab)
for yr in [2005, 2008, 2011, 2014, 2018, 2021, 2024]:
    path = f"00. rawdata/PODES/PODES {yr}/podes{yr}_iddesa_gab.csv"
    df_yr = pd.read_csv(path, dtype=str)
    df_yr['wave_id'] = df_yr['iddesa_gab'].str.zfill(10)
    df_yr = df_yr[df_yr['wave_id'].apply(is_village)]
    for _, r in df_yr.iterrows():
        name_cache[(yr, r['wave_id'])] = (
            str(r.get('nm_desa', '')).upper().strip(),
            str(r.get('nm_kec',  '')).upper().strip(),
            r['wave_id'][:4]
        )

# Tipe A kab recode: new province code -> pre-split kab code (for search)
_tipa = {
    '6501':'6407','6502':'6409','6503':'6410','6504':'6411','6571':'6471',
    '9201':'9108','9202':'9107','9203':'9106','9204':'9110','9205':'9109','9271':'9171',
    '9501':'9401','9502':'9413','9503':'9414','9504':'9415',
    '9601':'9412','9602':'9434','9603':'9436','9604':'9404','9605':'9410',
    '9606':'9435','9607':'9433','9608':'9411',
    '9701':'9429','9702':'9402','9703':'9430','9704':'9418','9705':'9431',
    '9706':'9432','9707':'9416','9708':'9417',
}

# --- Run name matching ---
orphan_remap   = {}   # orphaned_id -> corrected_2003_id
orphan_scores  = {}   # for diagnostics
n_no_cache     = 0
n_no_kab       = 0

for _, row in orphan_earliest.iterrows():
    orphan_id = row['id_parent_2003']
    yr        = int(row['year_podes_int'])
    wid       = row['wave_id']

    key = (yr, wid)
    if key not in name_cache:
        n_no_cache += 1
        continue
    nm_desa, nm_kec, raw_kab = name_cache[key]
    if not nm_desa:
        continue

    # Apply Tipe A recode before searching
    search_kab = _tipa.get(raw_kab, raw_kab)

    if search_kab not in kab_to_2003:
        n_no_kab += 1
        continue

    # Best match within kabupaten
    best_score = 0
    best_id    = None
    for (v_id, v_nm, v_kec) in kab_to_2003[search_kab]:
        if not v_nm:
            continue
        score_desa = _fuzz.token_sort_ratio(nm_desa, v_nm) / 100.0
        # Bonus: kecamatan name similarity
        if nm_kec and v_kec:
            score_kec = _fuzz.token_sort_ratio(nm_kec, v_kec) / 100.0
            # Weighted: 70% desa name, 30% kecamatan name
            score = 0.70 * score_desa + 0.30 * score_kec
        else:
            score = score_desa
        if score > best_score:
            best_score = score
            best_id    = v_id

    if best_score >= 0.92 and best_id:
        orphan_remap[orphan_id]  = best_id
        orphan_scores[orphan_id] = best_score

n_recovered_5c = len(orphan_remap)
print(f"Orphaned parents re-matched (score >= 0.92): {n_recovered_5c:,} "
      f"({n_recovered_5c/len(all_orphaned)*100:.1f}%)")
print(f"  No name cache: {n_no_cache:,}  |  No kab in 2003: {n_no_kab:,}")

# --- Apply remap to crosswalk ---
if orphan_remap:
    all_xw['id_parent_2003'] = all_xw['id_parent_2003'].map(
        lambda x: orphan_remap.get(x, x))
    # Mark method
    remapped_set = set(orphan_remap.values())
    mask_5c = (all_xw['id_parent_2003'].isin(remapped_set) &
               (all_xw['match_method'] != 'direct_stable'))
    all_xw.loc[mask_5c, 'match_method'] = 'name_recovery_5c'
    all_xw = all_xw.drop_duplicates(subset=['wave_id','year_podes'], keep='first')

# ================================================================
# STEP 5d: Fix residual orphaned parents via ID-based matching
# ----------------------------------------------------------------
# Step 5c uses name matching but fails for waves with empty nm_desa
# (notably PODES 2005). This step recovers additional cases using
# two ID-only strategies:
#
#   5d-i:  wave_id IS a valid 2003 ID but chain_bps assigned a wrong
#          (orphaned) parent. Override: wave_id -> wave_id (direct).
#          Cause: .dbf assigned a pre-pemekaran ID2003 for a village
#          whose actual 2003 code matched the 2005 code (stable village).
#
#   5d-ii: prov+kec+desa suffix of wave_id uniquely identifies ONE
#          village in the 2003 universe (different kab prefix).
#          Cause: kab code changed between 2003 and 2005 (pemekaran kab)
#          but kec+desa codes were preserved within the new kab.
#          Accepts only unique matches to avoid false positives.
#
# Target: primarily PODES 2005 (~10k orphaned chain_bps entries due to
# discrepancy between .dbf's historical ID2003 and podes2003_iddesa_gab.csv).
# Also applied to 2008 as a safety net.
# ================================================================
print("\n" + "=" * 60)
print("STEP 5d: Fixing residual orphaned parents (ID-based, no names)...")

# valid_2003_set = df_2003_ids_set from Step 5b (universe of 2003 village IDs)
valid_2003_set = df_2003_ids_set

# Build prov+kec+desa -> unique 2003 ID lookup
# Key = prov([:2]) + kec+desa([4:]), 8 chars
# Only keep entries with exactly ONE match in the 2003 universe.
_suffix_uniq = {}   # key -> id_parent_2003 (only if unique)
_suffix_seen = set()
for _id03 in valid_2003_set:
    _key = _id03[:2] + _id03[4:]
    if _key in _suffix_seen:
        _suffix_uniq.pop(_key, None)   # ambiguous, remove
    else:
        _suffix_uniq[_key] = _id03
        _suffix_seen.add(_key)

for yr in [2005, 2008]:
    yr_int = int(yr)
    mask_yr   = all_xw['year_podes'].astype(int) == yr_int
    mask_orph = ~all_xw['id_parent_2003'].isin(valid_2003_set)
    mask_both = mask_yr & mask_orph

    n_orph = int(mask_both.sum())
    if n_orph == 0:
        print(f"  {yr}: no orphaned entries remaining, skip")
        continue

    # ---- 5d-i: wave_id itself is a valid 2003 ID ----
    mask_5di = mask_both & all_xw['wave_id'].isin(valid_2003_set)
    all_xw.loc[mask_5di, 'id_parent_2003'] = all_xw.loc[mask_5di, 'wave_id']
    all_xw.loc[mask_5di, 'match_method']   = 'direct_override_5d'
    n_5di = int(mask_5di.sum())

    # ---- 5d-ii: prov+suffix unique match ----
    mask_rem = mask_both & ~mask_5di
    if mask_rem.sum() > 0:
        suffix_series = all_xw.loc[mask_rem, 'wave_id'].apply(
            lambda x: x[:2] + x[4:])
        new_parents = suffix_series.map(_suffix_uniq)   # NaN if ambiguous/absent
        has_match   = new_parents.notna()
        upd_idx     = all_xw.loc[mask_rem].index[has_match.values]
        all_xw.loc[upd_idx, 'id_parent_2003'] = new_parents[has_match].values
        all_xw.loc[upd_idx, 'match_method']   = 'suffix_remap_5d'
        n_5dii = int(has_match.sum())
    else:
        n_5dii = 0

    print(f"  {yr}: {n_orph:,} orphaned -> fixed {n_5di:,} direct_override "
          f"+ {n_5dii:,} suffix_remap  (remaining orphaned: {n_orph-n_5di-n_5dii:,})")

all_xw = all_xw.drop_duplicates(subset=['wave_id', 'year_podes'], keep='first')

# Post-Step 5d: count parents now in valid 2003 set per wave
print(f"\nAfter Step 5d, orphaned parents remaining per wave:")
for yr in [2005, 2008, 2011, 2014, 2018, 2021, 2024]:
    yr_int = int(yr)
    sub = all_xw[all_xw['year_podes'].astype(int) == yr_int]
    n_orph = (~sub['id_parent_2003'].isin(valid_2003_set)).sum()
    print(f"  {yr}: {n_orph:,} orphaned of {len(sub):,} total entries")

# --- Post-Step 5c stats ---
parent_nw_5c = all_xw.groupby('id_parent_2003')['year_podes'].nunique()
n8_5c  = (parent_nw_5c == 8).sum()
n1_5c  = (parent_nw_5c == 1).sum()
print(f"\nAfter Step 5c:")
print(f"  Parents n_waves==8: {n8_5c:,}  (target: ~65,000 = 95%)")
print(f"  Parents n_waves==1: {n1_5c:,}")

print(f"\nFinal crosswalk by wave (after Step 5c):")
summary = all_xw.groupby('year_podes').size()
print(summary.to_string())
print(f"\nTotal rows: {len(all_xw)}")

outpath = "3. temp/chain_crosswalk_to_2003.csv"
all_xw.to_csv(outpath, index=False)
print(f"\nSaved to: {outpath}")

# --- Diagnostics for paper ---
pn = all_xw.groupby('id_parent_2003')['year_podes'].nunique()
print(f"\n=== BALANCED PANEL DIAGNOSTICS ===")
print(f"Parents n_waves==8: {(pn==8).sum():,} ({(pn==8).sum()/68816*100:.1f}% of 2003 base)")
print(f"Parents n_waves==1: {(pn==1).sum():,}")
print(f"Per-kab merge rate is computed separately in the diagnostic script.")


# ================================================================
# STEP 6: Comparison with exact-match baseline
# ================================================================
print("\n" + "=" * 60)
print("COMPARISON: Chain crosswalk vs exact-match baseline")
print("=" * 60)

df_2003_ids = set(xw_2003['wave_id'])
for yr in [2005, 2008, 2011, 2014, 2018, 2021, 2024]:
    csv_path = f"00. rawdata/PODES/PODES {yr}/podes{yr}_iddesa_gab.csv"
    df_yr = pd.read_csv(csv_path, dtype=str)
    df_yr['wave_id'] = df_yr['iddesa_gab'].str.zfill(10)
    df_yr = df_yr[df_yr['wave_id'].apply(is_village)]

    total = len(df_yr)
    exact = sum(1 for x in df_yr['wave_id'] if x in df_2003_ids)
    chain = len(all_xw[all_xw['year_podes'] == yr])
    gap = total - chain

    print(f"  {yr}: total={total:,}  exact={exact:,}  chain={chain:,}  "
          f"gain=+{chain-exact:,}  remaining_gap={gap:,} ({gap/total*100:.1f}%)")

print("\nDone.")
