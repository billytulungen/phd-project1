"""
zz_diag_crosswalk_flips.py
--------------------------
Follow-up on Q1 of zz_diag_crosswalk_names.py: 5,954 raw village ids are mapped
to more than one id_parent_2005 across waves, and 74.7% of those flip pairs carry
the SAME village name, so it is the same village being re-pointed.

The consequence depends on what the alternative parent is:

  (i)  the alternative parent id does NOT exist in PODES 2005  -> the village's
       later waves are parked on a parent that has no anchor row. That parent can
       never reach 7 waves, so those waves are simply lost, and the village's own
       2005-anchored unit is left short of waves too.
  (ii) the alternative parent id DOES exist in 2005 as a DIFFERENT village -> two
       distinct villages are fused into one panel unit. This is the damaging case:
       the outcome is a max over two unrelated villages.
  (iii) the alternative parent exists and is the same village (name matches) ->
       harmless duplicate labelling.

Also reports whether either unit survives into the balanced panel.

Input:  3. temp/podes_full_preaggregate.dta, 3. temp/chain_crosswalk_to_2005.csv
        4. cleandata/podes_panel_p2005_harmonized.dta
Output: 5. output/tables/audit_crosswalk_flip_consequences.csv
Log:    2. log/zz_diag_crosswalk_flips.log
"""

import os
import logging
import re
import sys
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG_FILE = PROJECT_ROOT / "2. log/zz_diag_crosswalk_flips.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger()

SAME_NAME = 85


def norm(s: object) -> str:
    if not isinstance(s, str):
        return ""
    s = s.upper().strip()
    s = re.sub(r"[^A-Z0-9 ]+", " ", s)
    s = re.sub(r"\b(DESA|KELURAHAN|KEL|DS|NAGARI|KAMPUNG|KP)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=500_000)
def _ratio(a: str, b: str) -> int:
    return int(round(100 * SequenceMatcher(None, a, b).ratio()))


def score(a: str, b: str) -> int:
    if not a or not b:
        return -1
    a, b = " ".join(sorted(a.split())), " ".join(sorted(b.split()))
    if a == b:
        return 100
    if a > b:
        a, b = b, a
    return _ratio(a, b)


pre = pd.read_stata(PROJECT_ROOT / "3. temp/podes_full_preaggregate.dta",
                    columns=["id_raw_str", "year_podes", "desa", "kec"])
pre = pre[pre["year_podes"] >= 2005].copy()
pre["id_raw_str"] = (pd.to_numeric(pre["id_raw_str"], errors="coerce")
                     .astype("Int64").astype(str).str.zfill(10))
pre["year_podes"] = pre["year_podes"].astype(int)
pre["nm"] = pre["desa"].map(norm)

cw = pd.read_csv(PROJECT_ROOT / "3. temp/chain_crosswalk_to_2005.csv",
                 dtype={"wave_id": str, "id_parent_2005": str})
cw["wave_id"] = cw["wave_id"].str.zfill(10)
cw["id_parent_2005"] = cw["id_parent_2005"].str.zfill(10)
cw = cw.rename(columns={"wave_id": "id_raw_str"})

df = pre.merge(cw[["id_raw_str", "year_podes", "id_parent_2005", "anchor_method"]],
               on=["id_raw_str", "year_podes"], how="left")
df["id_parent_2005"] = df["id_parent_2005"].fillna(df["id_raw_str"])

anchor2005 = (df[df["year_podes"] == 2005].drop_duplicates("id_raw_str")
              .set_index("id_raw_str")[["nm", "desa"]])
log.info(f"PODES 2005 villages: {len(anchor2005):,}")

bal = pd.read_stata(PROJECT_ROOT / "4. cleandata/podes_panel_p2005_harmonized.dta",
                    columns=["id_parent_2005", "year_podes"])
bal_ids = set(bal["id_parent_2005"].astype(str).str.zfill(10).unique())
log.info(f"balanced-panel villages: {len(bal_ids):,}")

npar = df.groupby("id_raw_str")["id_parent_2005"].nunique()
flip_ids = set(npar[npar > 1].index)
log.info(f"raw ids with >1 parent: {len(flip_ids):,}")

recs = []
for rid, g in df[df["id_raw_str"].isin(flip_ids)].groupby("id_raw_str"):
    g = g.sort_values("year_podes")
    base = g.iloc[0]
    for _, r in g.iloc[1:].iterrows():
        p_alt = r["id_parent_2005"]
        if p_alt == base["id_parent_2005"]:
            continue
        same_village = score(base["nm"], r["nm"]) >= SAME_NAME
        alt_exists = p_alt in anchor2005.index
        alt_nm = anchor2005.loc[p_alt, "nm"] if alt_exists else ""
        alt_is_other = bool(alt_exists and score(base["nm"], alt_nm) < SAME_NAME)
        recs.append({
            "id_raw_str": rid, "name": base["desa"],
            "year_base": base["year_podes"], "parent_base": base["id_parent_2005"],
            "year_alt": r["year_podes"], "parent_alt": p_alt,
            "same_village_across_waves": int(same_village),
            "alt_parent_exists_2005": int(alt_exists),
            "alt_parent_is_different_village": int(alt_is_other),
            "alt_parent_name_2005": anchor2005.loc[p_alt, "desa"] if alt_exists else "",
            "base_in_balanced": int(base["id_parent_2005"] in bal_ids),
            "alt_in_balanced": int(p_alt in bal_ids),
        })

fl = pd.DataFrame(recs)
log.info(f"flip pairs: {len(fl):,}")

sus = fl[fl["same_village_across_waves"] == 1]
log.info("")
log.info("=" * 70)
log.info(f"SAME village re-pointed to a different parent: {len(sus):,} pairs")
log.info("=" * 70)

n_noexist = (sus["alt_parent_exists_2005"] == 0).sum()
n_other = (sus["alt_parent_is_different_village"] == 1).sum()
n_samev = len(sus) - n_noexist - n_other
log.info(f"  (i)   alt parent has NO 2005 anchor row  -> waves orphaned : "
         f"{n_noexist:,} ({100*n_noexist/len(sus):.1f}%)")
log.info(f"  (ii)  alt parent IS a different 2005 village -> FUSED     : "
         f"{n_other:,} ({100*n_other/len(sus):.1f}%)")
log.info(f"  (iii) alt parent is the same village (relabel) -> harmless: "
         f"{n_samev:,} ({100*n_samev/len(sus):.1f}%)")

log.info("")
log.info("  did the affected units reach the balanced panel?")
log.info(f"    base parent in balanced panel : "
         f"{sus['base_in_balanced'].mean()*100:.1f}%")
log.info(f"    alt  parent in balanced panel : "
         f"{sus['alt_in_balanced'].mean()*100:.1f}%")

fuse = sus[sus["alt_parent_is_different_village"] == 1]
if len(fuse):
    log.info("")
    log.info(f"  FUSED cases reaching the balanced panel: "
             f"{fuse['alt_in_balanced'].sum():,} of {len(fuse):,}")
    log.info("  examples (child name | 2005 name of the parent it is folded into):")
    for _, r in fuse[fuse["alt_in_balanced"] == 1].head(12).iterrows():
        log.info(f"    {r['id_raw_str']} '{r['name']}' -> parent {r['parent_alt']} "
                 f"'{r['alt_parent_name_2005']}'  (wave {r['year_alt']})")

log.info("")
log.info("  distinct villages affected by each case:")
log.info(f"    orphaned : {sus[sus['alt_parent_exists_2005']==0]['id_raw_str'].nunique():,}")
log.info(f"    fused    : {fuse['id_raw_str'].nunique():,}")

out = PROJECT_ROOT / "5. output/tables/audit_crosswalk_flip_consequences.csv"
fl.to_csv(out, index=False, encoding="utf-8")
log.info(f"  saved: {out.name}")
log.info("DONE")
