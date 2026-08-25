"""
zz_fable2b_crosswalk_claims.py
------------------------------
Adversarial re-verification of claims 1-4 of the 2026-07-31 match-rate audit.
Written from scratch; does NOT reuse the logic of zz_diag_crosswalk_flips.py.
READ-ONLY on all data.

Input : 3. temp/podes_full_preaggregate.dta
        3. temp/chain_crosswalk_to_2005.csv
        4. cleandata/podes_panel_p2005_unbalanced.dta
        4. cleandata/podes_panel_p2005_harmonized.dta
        4. cleandata/podes_mmi_p2005_b2005.dta
        4. cleandata/krb_flag_native_b2005.csv
        3. temp/mmi_annual_raster_native_b2005.csv
Output: log only (2. log/zz_fable2b_crosswalk_claims.log)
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
LOG = ROOT / "2. log/zz_fable2b_crosswalk_claims.log"

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s",
                    datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG, mode="w", encoding="utf-8"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger()

rng = np.random.default_rng(20260731)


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


log.info("loading preaggregate ...")
pre = pd.read_stata(ROOT / "3. temp/podes_full_preaggregate.dta",
                    columns=["id_raw_str", "year_podes", "desa", "kec",
                             "pop", "type", "prov_id", "conflict_intergroup"])
pre = pre[pre.year_podes >= 2005].copy()
pre["id_raw_str"] = z10(pre["id_raw_str"])
pre["year_podes"] = pre["year_podes"].astype(int)
log.info(f"  raw village-wave rows 2005-2024: {len(pre):,}")

cw = pd.read_csv(ROOT / "3. temp/chain_crosswalk_to_2005.csv",
                 dtype={"wave_id": str, "id_parent_2005": str})
cw["wave_id"] = cw["wave_id"].str.zfill(10)
cw["id_parent_2005"] = cw["id_parent_2005"].str.zfill(10)
log.info(f"  crosswalk rows: {len(cw):,}")
dup = cw.duplicated(["wave_id", "year_podes"]).sum()
log.info(f"  crosswalk duplicate (wave_id, year) keys: {dup:,}")

df = pre.merge(cw[["wave_id", "id_parent_2005", "year_podes"]].rename(
    columns={"wave_id": "id_raw_str"}),
    on=["id_raw_str", "year_podes"], how="left", indicator=True)

# ── CLAIM 2a: crosswalk match rate ───────────────────────────────────────────
n_all = len(df)
n_m = (df["_merge"] == "both").sum()
log.info("")
log.info("CLAIM 2a  crosswalk match rate")
log.info(f"  raw rows {n_all:,}  matched {n_m:,}  rate {100*n_m/n_all:.2f}%  (claim: 544,873/557,115 = 97.80%)")
per_wave = df.groupby("year_podes")["_merge"].apply(lambda s: (s == "both").mean() * 100)
log.info(f"  per wave: {per_wave.round(2).to_dict()}")

# effective parent = crosswalk parent, else self (as 12a does)
df["parent_eff"] = df["id_parent_2005"].fillna(df["id_raw_str"])
df["cw_matched"] = (df["_merge"] == "both").astype(int)
df = df.drop(columns=["_merge"])

# ── CLAIM 1: the re-anchoring defect ─────────────────────────────────────────
log.info("")
log.info("CLAIM 1  re-anchoring away from own 2005 identity")

r05 = df[df.year_podes == 2005]
roster05 = set(r05.id_raw_str)
log.info(f"  distinct raw ids in PODES 2005: {len(roster05):,}  (rows {len(r05):,})")
nm05 = r05.drop_duplicates("id_raw_str").set_index("id_raw_str")["desa"].to_dict()

later = df[df.year_podes > 2005]
lat = later[later.id_raw_str.isin(roster05)]
# per id: set of later-wave parents
g = lat.groupby("id_raw_str")["parent_eff"].agg(lambda s: set(s))
any_foreign = g.apply(lambda s: any(p != n for p, n in zip(s, [None]))).index  # placeholder
foreign_sets = {i: {p for p in s if p != i} for i, s in g.items()}
reanch_any = [i for i, s in foreign_sets.items() if len(s) > 0]
reanch_all = [i for i, s in g.items() if i not in s]  # own id NEVER its own parent later
log.info(f"  2005-roster ids appearing in a later wave: {len(g):,}")
log.info(f"  ... with >=1 later wave anchored to a DIFFERENT parent: {len(reanch_any):,}  (claim: 1,071)")
log.info(f"  ... with ALL later waves anchored elsewhere: {len(reanch_all):,}")

# waves per id (including 2005)
waves = df[df.id_raw_str.isin(reanch_any)].groupby("id_raw_str")["year_podes"].nunique()
n7 = (waves == 7).sum()
log.info(f"  of the re-anchored (any), observed in all 7 waves under own id: {n7:,}  (claim: 936)")

# survival as own unit in balanced panel
bal = pd.read_stata(ROOT / "4. cleandata/podes_panel_p2005_harmonized.dta",
                    columns=["id_parent_2005", "year_podes", "conflict_intergroup"])
bal["id_parent_2005"] = bal["id_parent_2005"].astype(str).str.zfill(10)
bal_ids = set(bal.id_parent_2005.unique())
n_surv = sum(1 for i in reanch_any if i in bal_ids)
log.info(f"  balanced-panel villages: {len(bal_ids):,}")
log.info(f"  re-anchored ids surviving as their OWN balanced unit: {n_surv:,}  (claim: 0)")

# fused vs orphaned (by village; a village may have several foreign parents)
fused_v, orph_v, both_v = [], [], []
for i in reanch_any:
    ps = foreign_sets[i]
    has_f = any(p in roster05 for p in ps)
    has_o = any(p not in roster05 for p in ps)
    if has_f:
        fused_v.append(i)
    if has_o:
        orph_v.append(i)
    if has_f and has_o:
        both_v.append(i)
log.info(f"  fused into an existing 2005 village: {len(fused_v):,}  (claim: 390)")
log.info(f"  orphaned onto a non-2005 parent   : {len(orph_v):,}  (claim: 688)")
log.info(f"  villages in BOTH categories       : {len(both_v):,}  (390+688=1078 vs 1071 -> overlap?)")

# name-identity test: same village across waves? and vs parent
recs = []
for i in reanch_any:
    own05 = nm05.get(i, "")
    rows = lat[lat.id_raw_str == i]
    frow = rows[rows.parent_eff != i]
    s_self = max((sim(own05, d) for d in frow.desa), default=-1)
    fps = [p for p in foreign_sets[i] if p in roster05]
    s_par = max((sim(own05, nm05.get(p, "")) for p in fps), default=-1)
    recs.append((i, s_self, s_par, len(fps) > 0))
rc = pd.DataFrame(recs, columns=["id", "sim_self_across_waves", "sim_vs_parent", "has_2005_parent"])
log.info("  identity check on the re-anchored villages:")
log.info(f"    same name across waves (sim>=85): {(rc.sim_self_across_waves>=85).mean()*100:.1f}%")
log.info(f"    different name across waves (sim<60): {(rc.sim_self_across_waves<60).mean()*100:.1f}%")
sub = rc[rc.has_2005_parent]
log.info(f"    among fused: parent is a DIFFERENT village (sim<85): {(sub.sim_vs_parent<85).mean()*100:.1f}%")
log.info(f"    among fused: parent name matches own (sim>=85, harmless relabel): {(sub.sim_vs_parent>=85).mean()*100:.1f}%")

# MERGER alternative: if the village had merged, its id would stop appearing.
n7_share = (waves == 7).mean() * 100
log.info(f"  share of re-anchored ids present in ALL 7 waves: {n7_share:.1f}%")
mx = df[df.id_raw_str.isin(reanch_any)].groupby("id_raw_str")["year_podes"].max()
log.info(f"  share still enumerated in 2024: {(mx==2024).mean()*100:.1f}%")

# random sample of 15, names across waves
samp = rng.choice(np.array(sorted(reanch_any)), size=min(15, len(reanch_any)), replace=False)
log.info("  RANDOM SAMPLE (id | wave:name... | parent(s) + parent 2005 name):")
for i in samp:
    rows = df[df.id_raw_str == i].sort_values("year_podes")
    seq = " | ".join(f"{int(y)}:{d}" for y, d in zip(rows.year_podes, rows.desa))
    pstr = "; ".join(f"{p}({nm05.get(p,'NO-2005-ROW')})" for p in sorted(foreign_sets[i]))
    log.info(f"    {i}: {seq}")
    log.info(f"       -> foreign parent(s): {pstr}")

# 359 balanced units with a fused foreign village + conflict differential
fused_diff = set()
for i in fused_v:
    own05 = nm05.get(i, "")
    for p in foreign_sets[i]:
        if p in roster05 and sim(own05, nm05.get(p, "")) < 85:
            fused_diff.add(p)
carry = fused_diff & bal_ids
log.info(f"  balanced units that carry a fused DIFFERENT-name village: {len(carry):,}  (claim: 359)")
bal["carry"] = bal.id_parent_2005.isin(carry)
cr = bal.groupby("carry")["conflict_intergroup"].mean() * 100
log.info(f"  conflict_intergroup rate: carriers {cr.get(True, float('nan')):.2f}%  rest {cr.get(False, float('nan')):.2f}%  (claim: 5.61 vs 2.49)")

# ── CLAIM 2b + 3: retention and balance rate ─────────────────────────────────
log.info("")
log.info("CLAIM 2b/3  retention and balance rate")
unb = pd.read_stata(ROOT / "4. cleandata/podes_panel_p2005_unbalanced.dta",
                    columns=["id_parent_2005", "year_podes", "n_waves"])
unb["id_parent_2005"] = unb["id_parent_2005"].astype(str).str.zfill(10)
n_unb, n_bal = len(unb), len(bal)
log.info(f"  unbalanced rows {n_unb:,}  balanced rows {n_bal:,}  retention {100*n_bal/n_unb:.2f}%  (claim: 435,981/496,613 = 87.79%)")
vparents = unb.id_parent_2005.nunique()
log.info(f"  unbalanced distinct parents: {vparents:,}  (claim: 80,933)")
w = unb.groupby("id_parent_2005")["year_podes"].nunique()
log.info(f"  wave-count distribution: {(w.value_counts(normalize=True).sort_index()*100).round(2).to_dict()}")
at2005 = set(unb[unb.year_podes == 2005].id_parent_2005)
log.info(f"  parents present at the 2005 anchor: {len(at2005):,}  (claim: 68,566)")
n7p = (w == 7).sum()
log.info(f"  parents in all 7 waves: {n7p:,}  (claim: 62,744)  = {100*n7p/len(at2005):.2f}% of anchor  (claim: 91.51%)")
all7 = set(w[w == 7].index)
log.info(f"  all-7 parents NOT present at anchor: {len(all7 - at2005):,}  (claim: 0)")
log.info(f"  balanced villages: {len(bal_ids):,} = {100*len(bal_ids)/len(at2005):.2f}% of anchor  (claim: 62,283 = 90.84%)")
log.info(f"  all-7 parents dropped by quality rule: {len(all7 - bal_ids):,}  (claim: 461)")
phantom = bal_ids - roster05
log.info(f"  balanced villages NOT a raw PODES-2005 id: {len(phantom):,}  (claim: 0)")

# ── CLAIM 2c: geometry, in_sample, exposure record ───────────────────────────
log.info("")
log.info("CLAIM 2c  geometry + exposure record coverage")
pm = pd.read_stata(ROOT / "4. cleandata/podes_mmi_p2005_b2005.dta",
                   columns=["id_parent_2005", "field_year", "in_sample",
                            "has_geometry", "L1_has_mmi_record", "L1_D_mmi6"])
pm["id_parent_2005"] = pm["id_parent_2005"].astype(str).str.zfill(10)
log.info(f"  analysis panel rows: {len(pm):,}")

krb = pd.read_csv(ROOT / "4. cleandata/krb_flag_native_b2005.csv",
                  dtype={"id_parent_2005": str})
krb_ids = set(z10(krb["id_parent_2005"]).unique())
log.info(f"  polygon roster (KRB csv): {len(krb_ids):,}")
pm["has_poly_ind"] = pm.id_parent_2005.isin(krb_ids)
vil = pm.drop_duplicates("id_parent_2005")
n_nopoly = (~vil.has_poly_ind).sum()
log.info(f"  villages w/o polygon: {n_nopoly:,} / {len(vil):,} ({100*n_nopoly/len(vil):.2f}%)  (claim: 371 / 62,283 = 0.60%)")
n_poly_vw = pm.has_poly_ind.sum()
log.info(f"  village-waves with polygon: {n_poly_vw:,} / {len(pm):,} = {100*n_poly_vw/len(pm):.2f}%  (claim: 433,384/435,981 = 99.40%)")
log.info(f"  agreement with stored has_geometry flag: {(pm.has_poly_ind.astype(int)==pm.has_geometry).mean()*100:.3f}%")
ins = pm.in_sample
log.info(f"  in_sample: 1={int((ins==1).sum()):,} 0={int((ins==0).sum()):,} missing={int(ins.isna().sum()):,}  (claim: 299,201 / 134,057 / 2,723)")
bad = ((pm.has_geometry == 0) & (pm.in_sample == 1)).sum()
log.info(f"  rows has_geometry==0 & in_sample==1: {bad}  (claim: 0)")

ann = pd.read_csv(ROOT / "3. temp/mmi_annual_raster_native_b2005.csv",
                  dtype={"id_parent_2005": str})
ann["id_parent_2005"] = z10(ann["id_parent_2005"])
ann = ann.drop_duplicates(["id_parent_2005", "year"])
log.info(f"  MMI annual records: {len(ann):,}")
pm["year_l1"] = pm.field_year - 1
rec = set(zip(ann.id_parent_2005, ann.year))
pm["l1_rec_ind"] = [ (i, y) in rec for i, y in zip(pm.id_parent_2005, pm.year_l1) ]
n_rec = pm.l1_rec_ind.sum()
log.info(f"  L1 real record: {n_rec:,} / {len(pm):,} = {100*n_rec/len(pm):.2f}%  (claim: 222,106/435,981 = 50.94%)")
n_rec_ins = pm[pm.in_sample == 1].l1_rec_ind.sum()
n_ins = int((pm.in_sample == 1).sum())
log.info(f"  ... in_sample: {n_rec_ins:,} / {n_ins:,} = {100*n_rec_ins/n_ins:.2f}%  (claim: 167,402/299,201 = 55.95%)")
log.info(f"  agreement with stored L1_has_mmi_record: {(pm.l1_rec_ind.astype(int)==pm.L1_has_mmi_record).mean()*100:.3f}%")
n_treat = int(((pm.L1_D_mmi6 == 1) & (pm.in_sample == 1)).sum())
log.info(f"  treated village-waves (L1_D_mmi6==1 & in_sample==1): {n_treat:,}  (claim: 1,824)")

# ── CLAIM 4: selective attrition + confounders ───────────────────────────────
log.info("")
log.info("CLAIM 4  selective attrition of raw 2005 villages")
r05u = r05.drop_duplicates("id_raw_str").copy()
cw05 = set(cw[cw.year_podes == 2005].wave_id)
r05u["in_cw"] = r05u.id_raw_str.isin(cw05)
# survival: village's 2005 parent reaches the balanced panel
p05 = df[df.year_podes == 2005].drop_duplicates("id_raw_str").set_index("id_raw_str")["parent_eff"]
r05u["parent05"] = r05u.id_raw_str.map(p05)
r05u["survived"] = r05u.parent05.isin(bal_ids)
tab = r05u.groupby("in_cw")["survived"].agg(["sum", "count", "mean"])
for k, row in tab.iterrows():
    log.info(f"  in_crosswalk={k}: survived {int(row['sum']):,} / {int(row['count']):,} = {row['mean']*100:.2f}%")
log.info("  (claim: present 61,751/65,747=93.92%; absent 532/2,819=18.87%)")

# confounders
ab = r05u[~r05u.in_cw]
prs = r05u[r05u.in_cw]
log.info("  confounder check on the crosswalk-ABSENT 2005 villages:")
log.info(f"    median pop: absent {ab.pop.median():.0f}  present {prs.pop.median():.0f}")
log.info(f"    mean pop  : absent {ab.pop.mean():.0f}  present {prs.pop.mean():.0f}")
log.info(f"    pop missing: absent {ab.pop.isna().mean()*100:.1f}%  present {prs.pop.isna().mean()*100:.1f}%")
top = (ab.prov_id.value_counts(normalize=True).head(8) * 100).round(1)
log.info(f"    absent by province (top 8, %): {top.to_dict()}")
topp = (prs.prov_id.value_counts(normalize=True).head(5) * 100).round(1)
log.info(f"    present by province (top 5, %): {topp.to_dict()}")
if "type" in r05u.columns:
    log.info(f"    type distribution absent: {(ab['type'].value_counts(normalize=True)*100).round(1).to_dict()}")
    log.info(f"    type distribution present: {(prs['type'].value_counts(normalize=True)*100).round(1).to_dict()}")
# within-province survival gap: is the gap explained by province composition?
mrg = r05u.dropna(subset=["prov_id"])
by_prov = mrg.groupby(["prov_id", "in_cw"])["survived"].mean().unstack()
by_prov = by_prov.dropna()
wts = mrg[~mrg.in_cw].groupby("prov_id").size().reindex(by_prov.index).fillna(0)
adj_present = np.average(by_prov[True], weights=wts)
log.info(f"    survival of PRESENT villages reweighted to the ABSENT province mix: {adj_present*100:.2f}%")
log.info("    (if this is far below 93.92%, province composition explains part of the gap)")

log.info("")
log.info("DONE")
