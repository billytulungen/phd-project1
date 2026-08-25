"""
zz_fable2b_claim1_subset.py
---------------------------
Follow-up: (a) recompute claim-1 counts on the SAME-NAME subset (the definition
the original 1,071 figure appears to use), (b) claim-4 confounder checks,
(c) check villages re-anchored already AT the 2005 wave (missed by a flip-based
definition). READ-ONLY.
Log: 2. log/zz_fable2b_claim1_subset.log
"""

import os
import logging
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG = ROOT / "2. log/zz_fable2b_claim1_subset.log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s",
                    datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG, mode="w", encoding="utf-8"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger()


def norm(s):
    if not isinstance(s, str):
        return ""
    s = s.upper().strip()
    s = re.sub(r"[^A-Z0-9 ]+", " ", s)
    s = re.sub(r"\b(DESA|KELURAHAN|KEL|DS|NAGARI|KAMPUNG|KP)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def sim(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return -1
    a = " ".join(sorted(a.split()))
    b = " ".join(sorted(b.split()))
    if a == b:
        return 100
    return int(round(100 * SequenceMatcher(None, a, b).ratio()))


def z10(s):
    return (pd.to_numeric(s, errors="coerce").astype("Int64").astype(str)
            .str.zfill(10))


pre = pd.read_stata(ROOT / "3. temp/podes_full_preaggregate.dta",
                    columns=["id_raw_str", "year_podes", "desa", "pop",
                             "type", "prov_id", "n_hh"])
pre = pre[pre.year_podes >= 2005].copy()
pre["id_raw_str"] = z10(pre["id_raw_str"])
pre["year_podes"] = pre["year_podes"].astype(int)

cw = pd.read_csv(ROOT / "3. temp/chain_crosswalk_to_2005.csv",
                 dtype={"wave_id": str, "id_parent_2005": str})
cw["wave_id"] = cw["wave_id"].str.zfill(10)
cw["id_parent_2005"] = cw["id_parent_2005"].str.zfill(10)

df = pre.merge(cw[["wave_id", "id_parent_2005", "year_podes"]].rename(
    columns={"wave_id": "id_raw_str"}),
    on=["id_raw_str", "year_podes"], how="left")
df["parent_eff"] = df["id_parent_2005"].fillna(df["id_raw_str"])

r05 = df[df.year_podes == 2005]
roster05 = set(r05.id_raw_str)
nm05 = r05.drop_duplicates("id_raw_str").set_index("id_raw_str")["desa"].to_dict()

# (c) re-anchored already at the 2005 wave itself
p05 = r05.drop_duplicates("id_raw_str")
at05_foreign = p05[p05.parent_eff != p05.id_raw_str]
log.info(f"(c) villages whose 2005-wave crosswalk row maps them to a DIFFERENT parent: {len(at05_foreign):,}")
n_same = sum(1 for _, r in at05_foreign.iterrows()
             if sim(r.desa, nm05.get(r.parent_eff, "")) >= 85)
log.info(f"    ... of which parent has the SAME name (duplicate row, harmless): {n_same:,}")

later = df[(df.year_podes > 2005) & df.id_raw_str.isin(roster05)]
g = later.groupby("id_raw_str")["parent_eff"].agg(set)
foreign_sets = {i: {p for p in s if p != i} for i, s in g.items()}
reanch = [i for i, s in foreign_sets.items() if s]

# name across waves for each re-anchored id (max sim of 2005 name vs any later name)
lat_names = later[later.id_raw_str.isin(reanch)].groupby("id_raw_str")["desa"].agg(list)
same_name = []
for i in reanch:
    s = max((sim(nm05.get(i, ""), d) for d in lat_names.get(i, [])), default=-1)
    if s >= 85:
        same_name.append(i)
log.info(f"re-anchored (any later wave, broad): {len(reanch):,}")
log.info(f"SAME-NAME subset (their definition): {len(same_name):,}  (claim: 1,071)")

waves = df[df.id_raw_str.isin(same_name)].groupby("id_raw_str")["year_podes"].nunique()
log.info(f"  of subset, in all 7 waves: {(waves==7).sum():,}  (claim: 936)")

bal = pd.read_stata(ROOT / "4. cleandata/podes_panel_p2005_harmonized.dta",
                    columns=["id_parent_2005", "conflict_intergroup"])
bal["id_parent_2005"] = bal["id_parent_2005"].astype(str).str.zfill(10)
bal_ids = set(bal.id_parent_2005.unique())
log.info(f"  of subset, surviving as own balanced unit: {sum(1 for i in same_name if i in bal_ids):,}  (claim: 0)")

fused = [i for i in same_name if any(p in roster05 for p in foreign_sets[i])]
orph = [i for i in same_name if any(p not in roster05 for p in foreign_sets[i])]
log.info(f"  fused: {len(fused):,} (claim 390)   orphaned: {len(orph):,} (claim 688)   overlap: {len(set(fused)&set(orph)):,}")

carry = set()
for i in fused:
    for p in foreign_sets[i]:
        if p in roster05:
            carry.add(p)
carry_bal = carry & bal_ids
log.info(f"  balanced units carrying a fused village (subset def): {len(carry_bal):,}  (claim: 359)")
bal["carry"] = bal.id_parent_2005.isin(carry_bal)
cr = bal.groupby("carry")["conflict_intergroup"].mean() * 100
log.info(f"  conflict rate carriers {cr.get(True):.2f}%  rest {cr.get(False):.2f}%  (claim: 5.61 vs 2.49)")

# merger-alternative stress test on the same-name subset:
mx = df[df.id_raw_str.isin(same_name)].groupby("id_raw_str")["year_podes"].max()
log.info(f"  subset share enumerated through 2024: {(mx==2024).mean()*100:.1f}%")
log.info(f"  subset share in all 7 waves: {(waves==7).mean()*100:.1f}%")

# (b) claim 4 confounders
log.info("")
log.info("CLAIM 4 confounders")
r05u = r05.drop_duplicates("id_raw_str").copy()
cw05 = set(cw[cw.year_podes == 2005].wave_id)
r05u["in_cw"] = r05u.id_raw_str.isin(cw05)
p05m = r05.drop_duplicates("id_raw_str").set_index("id_raw_str")["parent_eff"]
r05u["survived"] = r05u.id_raw_str.map(p05m).isin(bal_ids)
ab = r05u[~r05u.in_cw]
prs = r05u[r05u.in_cw]
log.info(f"  absent n={len(ab):,}  present n={len(prs):,}")
log.info(f"  median pop: absent {ab['pop'].median():.0f}  present {prs['pop'].median():.0f}")
log.info(f"  mean pop:   absent {ab['pop'].mean():.0f}  present {prs['pop'].mean():.0f}")
log.info(f"  pop missing: absent {ab['pop'].isna().mean()*100:.1f}%  present {prs['pop'].isna().mean()*100:.1f}%")
log.info(f"  absent by province (top 8 %): {(ab.prov_id.value_counts(normalize=True).head(8)*100).round(1).to_dict()}")
log.info(f"  type absent: {(ab['type'].value_counts(normalize=True)*100).round(1).to_dict()}")
log.info(f"  type present: {(prs['type'].value_counts(normalize=True)*100).round(1).to_dict()}")

byp = r05u.groupby(["prov_id", "in_cw"])["survived"].mean().unstack().dropna()
wts = ab.groupby("prov_id").size().reindex(byp.index).fillna(0)
if wts.sum() > 0:
    adj = np.average(byp[True], weights=wts)
    log.info(f"  survival of PRESENT villages reweighted to ABSENT province mix: {adj*100:.2f}%")

# do the absent villages even appear in later PODES waves? if not, attrition is real
lat_ids = set(df[df.year_podes > 2005].id_raw_str)
ab_later = ab.id_raw_str.isin(lat_ids)
log.info(f"  crosswalk-absent 2005 villages that appear in ANY later PODES wave: {ab_later.mean()*100:.1f}%")
w_ab = df[df.id_raw_str.isin(set(ab.id_raw_str))].groupby("id_raw_str")["year_podes"].nunique()
log.info(f"  their wave-count distribution: {(w_ab.value_counts(normalize=True).sort_index()*100).round(1).to_dict()}")

log.info("DONE")
