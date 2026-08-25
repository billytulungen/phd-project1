"""
zz_diag_crosswalk_names.py
--------------------------
Name-based validation of the id_parent_2005 crosswalk. Ids alone cannot tell a
correct link from a wrong one, because BPS both renumbers villages and recycles
retired codes. Village NAMES can.

Two questions:

  Q1. 5,954 raw village ids are assigned DIFFERENT 2005 parents in different
      waves (found by zz_diag_crosswalk_deep_p2005.do, section B3). Is that BPS
      recycling one id for two different villages (link is correct) or the chain
      re-pointing the same village (link is wrong)? Compare the village name the
      id carries in each wave.

  Q2. Across all matched links, how similar is the child's name to the name of
      the 2005 parent it is mapped onto? A correct chain should keep the name
      or a recognisable variant of it. Report by anchor_method, since
      fallback_2003 is the weakest link type.

Input:  3. temp/podes_full_preaggregate.dta
        3. temp/chain_crosswalk_to_2005.csv
Output: 5. output/tables/audit_crosswalk_name_flips.csv
        5. output/tables/audit_crosswalk_name_scores.csv
Log:    2. log/zz_diag_crosswalk_names.log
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
LOG_FILE = PROJECT_ROOT / "2. log/zz_diag_crosswalk_names.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger()

ANCHOR_YEAR = 2005
FLIP_SAME_NAME = 85     # >= this similarity: the two waves carry the same village
FLIP_DIFF_NAME = 60     # <  this similarity: plainly a different village


def norm(s: object) -> str:
    """Uppercase, strip common BPS prefixes and punctuation, collapse spaces."""
    if not isinstance(s, str):
        return ""
    s = s.upper().strip()
    s = re.sub(r"[^A-Z0-9 ]+", " ", s)
    s = re.sub(r"\b(DESA|KELURAHAN|KEL|DS|NAGARI|KAMPUNG|KP)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=1_000_000)
def _ratio(a: str, b: str) -> int:
    """token_sort_ratio on the stdlib: sort the words, then SequenceMatcher.

    thefuzz/rapidfuzz are not installed in gis-env and installing packages is
    ask-first on this project, so this reproduces the same statistic with
    difflib. Scores are on the same 0-100 scale and agree closely with
    fuzz.token_sort_ratio for short village names.
    """
    return int(round(100 * SequenceMatcher(None, a, b).ratio()))


def score(a: str, b: str) -> int:
    if not a or not b:
        return -1
    a = " ".join(sorted(a.split()))
    b = " ".join(sorted(b.split()))
    if a == b:
        return 100
    if a > b:
        a, b = b, a          # cache-friendly: one entry per unordered pair
    return _ratio(a, b)


# ── Load ──────────────────────────────────────────────────────────────────────
log.info("Loading pre-aggregate ...")
pre = pd.read_stata(PROJECT_ROOT / "3. temp/podes_full_preaggregate.dta",
                    columns=["id_raw_str", "year_podes", "desa", "kec", "region"])
pre = pre[pre["year_podes"] >= ANCHOR_YEAR].copy()
pre["id_raw_str"] = (pd.to_numeric(pre["id_raw_str"], errors="coerce")
                     .astype("Int64").astype(str).str.zfill(10))
pre["year_podes"] = pre["year_podes"].astype(int)
pre["nm"] = pre["desa"].map(norm)
log.info(f"  pre-aggregate rows (2005+): {len(pre):,}")

log.info("Loading crosswalk ...")
cw = pd.read_csv(PROJECT_ROOT / "3. temp/chain_crosswalk_to_2005.csv",
                 dtype={"wave_id": str, "id_parent_2005": str})
cw["wave_id"] = cw["wave_id"].str.zfill(10)
cw["id_parent_2005"] = cw["id_parent_2005"].str.zfill(10)
cw = cw.rename(columns={"wave_id": "id_raw_str"})
log.info(f"  crosswalk rows: {len(cw):,}")

df = pre.merge(cw[["id_raw_str", "year_podes", "id_parent_2005", "anchor_method"]],
               on=["id_raw_str", "year_podes"], how="left")
df["id_parent_2005"] = df["id_parent_2005"].fillna(df["id_raw_str"])
df["anchor_method"] = df["anchor_method"].fillna("unmatched_self")

# name of each 2005 anchor village
anchor = (df[df["year_podes"] == ANCHOR_YEAR]
          .drop_duplicates("id_raw_str")
          .set_index("id_raw_str")["nm"])
log.info(f"  anchor-year (2005) name map: {len(anchor):,} villages")

# ── Q1: raw ids whose parent flips across waves ───────────────────────────────
log.info("")
log.info("=" * 70)
log.info("Q1. Raw ids assigned to more than one 2005 parent")
log.info("=" * 70)

npar = df.groupby("id_raw_str")["id_parent_2005"].nunique()
flip_ids = npar[npar > 1].index
log.info(f"  raw ids with >1 parent across waves: {len(flip_ids):,}")

flip = df[df["id_raw_str"].isin(flip_ids)][
    ["id_raw_str", "year_podes", "desa", "nm", "kec", "region",
     "id_parent_2005", "anchor_method"]].sort_values(["id_raw_str", "year_podes"])

# within each flipped id, compare the name in the earliest wave to every later wave
recs = []
for rid, g in flip.groupby("id_raw_str"):
    g = g.sort_values("year_podes")
    base = g.iloc[0]
    for _, r in g.iloc[1:].iterrows():
        if r["id_parent_2005"] == base["id_parent_2005"]:
            continue
        recs.append({
            "id_raw_str": rid,
            "year_base": base["year_podes"], "name_base": base["desa"],
            "parent_base": base["id_parent_2005"],
            "year_alt": r["year_podes"], "name_alt": r["desa"],
            "parent_alt": r["id_parent_2005"],
            "method_alt": r["anchor_method"],
            "name_sim": score(base["nm"], r["nm"]),
            "same_kec": int(norm(base["kec"]) == norm(r["kec"])),
        })

fl = pd.DataFrame(recs)
log.info(f"  flip pairs examined: {len(fl):,}")
if len(fl):
    same = (fl["name_sim"] >= FLIP_SAME_NAME).sum()
    diff = (fl["name_sim"] < FLIP_DIFF_NAME).sum()
    mid = len(fl) - same - diff
    log.info(f"  SAME village name (sim >= {FLIP_SAME_NAME}) -> chain re-points "
             f"the same village, SUSPECT : {same:,} ({100*same/len(fl):.1f}%)")
    log.info(f"  DIFFERENT name  (sim <  {FLIP_DIFF_NAME}) -> BPS recycled the id, "
             f"link is correct         : {diff:,} ({100*diff/len(fl):.1f}%)")
    log.info(f"  ambiguous ({FLIP_DIFF_NAME}-{FLIP_SAME_NAME})"
             f"                                                        : {mid:,} "
             f"({100*mid/len(fl):.1f}%)")
    log.info("")
    log.info("  10 worst SUSPECT cases (same name, different parent):")
    for _, r in (fl[fl["name_sim"] >= FLIP_SAME_NAME]
                 .sort_values("name_sim", ascending=False).head(10).iterrows()):
        log.info(f"    {r['id_raw_str']} '{r['name_base']}' "
                 f"{r['year_base']}->{r['parent_base']} | "
                 f"{r['year_alt']}->{r['parent_alt']} ({r['method_alt']}) "
                 f"sim={r['name_sim']} same_kec={r['same_kec']}")
    out = PROJECT_ROOT / "5. output/tables/audit_crosswalk_name_flips.csv"
    fl.to_csv(out, index=False, encoding="utf-8")
    log.info(f"  saved: {out.name}")

# ── Q2: child name vs 2005 parent name, all matched links ─────────────────────
log.info("")
log.info("=" * 70)
log.info("Q2. Child name vs the name of the 2005 parent it maps onto")
log.info("=" * 70)

d = df[df["year_podes"] > ANCHOR_YEAR].copy()
d["parent_nm"] = d["id_parent_2005"].map(anchor)
d = d[d["parent_nm"].notna() & (d["parent_nm"] != "") & (d["nm"] != "")]
log.info(f"  links scored (post-2005 waves with a known parent name): {len(d):,}")

d["sim"] = [score(a, b) for a, b in zip(d["nm"], d["parent_nm"])]

def band(s: int) -> str:
    if s >= 90:
        return "1_exact_or_near (>=90)"
    if s >= 70:
        return "2_variant (70-89)"
    if s >= 50:
        return "3_weak (50-69)"
    return "4_unrelated (<50)"

d["band"] = d["sim"].map(band)

log.info("")
log.info("  overall distribution:")
for k, v in d["band"].value_counts().sort_index().items():
    log.info(f"    {k:26s} {v:8,}  ({100*v/len(d):5.1f}%)")

log.info("")
log.info("  mean similarity and share unrelated (<50), by anchor_method:")
g = d.groupby("anchor_method").agg(
    n=("sim", "size"), mean_sim=("sim", "mean"),
    share_unrelated=("sim", lambda s: (s < 50).mean()))
for m, r in g.iterrows():
    log.info(f"    {m:20s} n={int(r['n']):8,}  mean={r['mean_sim']:5.1f}  "
             f"unrelated={100*r['share_unrelated']:5.1f}%")

log.info("")
log.info("  same, by wave:")
g2 = d.groupby("year_podes").agg(
    n=("sim", "size"), mean_sim=("sim", "mean"),
    share_unrelated=("sim", lambda s: (s < 50).mean()))
for y, r in g2.iterrows():
    log.info(f"    {y}  n={int(r['n']):8,}  mean={r['mean_sim']:5.1f}  "
             f"unrelated={100*r['share_unrelated']:5.1f}%")

log.info("")
log.info("  NOTE: a genuine pemekaran child is EXPECTED to carry a new name, so a")
log.info("  low score is not by itself an error. Split the two cases: links where")
log.info("  the parent has only one child in that wave should look like the")
log.info("  parent; links inside a multi-child parent need not.")
d["n_children"] = d.groupby(["id_parent_2005", "year_podes"])["id_raw_str"].transform("size")
solo = d[d["n_children"] == 1]
multi = d[d["n_children"] > 1]
log.info(f"    SOLE child of its parent  : n={len(solo):,}  "
         f"mean={solo['sim'].mean():.1f}  unrelated={100*(solo['sim']<50).mean():.1f}%")
log.info(f"    one of several children   : n={len(multi):,}  "
         f"mean={multi['sim'].mean():.1f}  unrelated={100*(multi['sim']<50).mean():.1f}%")

out2 = PROJECT_ROOT / "5. output/tables/audit_crosswalk_name_scores.csv"
(d[d["sim"] < 50][["id_raw_str", "year_podes", "desa", "kec", "region",
                   "id_parent_2005", "anchor_method", "sim", "n_children"]]
 .to_csv(out2, index=False, encoding="utf-8"))
log.info(f"  saved unrelated-name links: {out2.name}")
log.info("")
log.info("DONE")
