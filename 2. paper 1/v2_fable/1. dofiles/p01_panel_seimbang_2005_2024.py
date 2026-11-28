"""
p01_panel_seimbang_2005_2024.py  (v2_fable; permintaan Billy 16 Nov 2026)
-------------------------------------------------------------------------
Balanced unit panel 2005-2024 on the Cassidy crosswalk (CAS26-R, crosswalk_cassidy_v3), WITHOUT Nias.

Rule (fixed before any outcome is read): a unit is kept when it holds a PODES record of ours in every one of the
seven waves 2005, 2008, 2011, 2014, 2018, 2021, 2024 (has_podes in crosswalk_cassidy_v3). Nias drops out by this
rule: PODES 2005 Nias (656 villages, separate BPS enumeration) is not in our files, so no Nias unit has a 2005
record of ours; this is asserted, not assumed. The 214 base villages counted as attrition (213 units + 1 village
without a unit) drop out by the same rule.

This is NOT the PAP v3 sample (d01 keeps Nias from 2008 and unbalanced units); it is a separate descriptive file.
Outcome columns are copied from d01_panel_satuan_v3 unchanged; missing stays missing (no fill).

Input (read only): 4. cleandata/crosswalk_cassidy_v3.parquet (hash-checked against CROSSWALK_v3.txt),
                   4. cleandata/d01_panel_satuan_v3.parquet
Output: 4. cleandata/p01_panel_seimbang_2005_2024.{parquet,dta}  (unit x wave, outcomes)
        4. cleandata/p01_kunci_desa_seimbang_2005_2024.{parquet,dta} (wave, code, unit_id: village key)
        4. cleandata/P01_PANEL_SEIMBANG.txt (sha256 of the outputs); 2. log/p01_panel_seimbang_2005_2024.log
"""
import hashlib
import logging
import sys
from pathlib import Path

import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CLEAN = V2 / "4. cleandata"
LOGF = V2 / "2. log/p01_panel_seimbang_2005_2024.log"
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
NIAS_KAB = {"1201", "1214", "1224", "1225", "1278"}   # Nias, Nias Selatan, Nias Utara, Nias Barat, Gunungsitoli
N_BASE_2005 = 69_957                                  # podes05_gab records (A4 report)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOGF, mode="w"), logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p01")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


log.info(f"# p01 started; python {sys.version.split()[0]} pandas {pd.__version__}")

# ── crosswalk, hash-checked ──────────────────────────────────────────────────────────────────────────────────
cw_txt = (CLEAN / "CROSSWALK_v3.txt").read_text().splitlines()[0]
cw_path = Path(cw_txt.split("  sha256=")[0].strip())
cw_sha = cw_txt.split("sha256=")[1].split()[0]
assert sha(cw_path) == cw_sha, "crosswalk_cassidy_v3.parquet hash differs from CROSSWALK_v3.txt"
log.info(f"crosswalk {cw_path.name} sha256 OK {cw_sha[:12]}")
X = pd.read_parquet(cw_path, columns=["wave", "code", "unit_id", "has_podes"])
X = X[X.has_podes.astype(bool)].copy()
X["code"] = X.code.astype(str).str.zfill(10)
log.info(f"crosswalk records with PODES: {len(X):,}; by wave {X.groupby('wave').size().to_dict()}")

# ── balanced rule ────────────────────────────────────────────────────────────────────────────────────────────
obs = (X.groupby(["unit_id", "wave"]).size().unstack(fill_value=0).reindex(columns=WAVES, fill_value=0) > 0)
keep = obs.index[obs.all(axis=1)]
log.info(f"units in crosswalk {len(obs):,}; with a 2005 record {int(obs[2005].sum()):,}; "
         f"observed in all 7 waves {len(keep):,}")

base = X[X.wave == 2005]
n_base_kept = int(base.unit_id.isin(keep).sum())
log.info(f"2005 base villages {N_BASE_2005:,}: in balanced units {n_base_kept:,}; attrition "
         f"{N_BASE_2005 - n_base_kept:,} ({(N_BASE_2005 - n_base_kept) / N_BASE_2005:.4%})")
assert N_BASE_2005 - n_base_kept == 214, "attrition differs from the A4 figure (214)"

K = X[X.unit_id.isin(keep)].reset_index(drop=True)
nias = K.code.str[:4].isin(NIAS_KAB)
assert not nias.any(), f"{int(nias.sum())} Nias village records in the balanced panel"
nias_all = X.code.str[:4].isin(NIAS_KAB)
log.info(f"Nias village records in the crosswalk (all waves) {int(nias_all.sum()):,}; in balanced panel 0 (asserted)")
log.info("balanced village key, villages per wave: " + str(K.groupby("wave").size().to_dict()))

# ── unit x wave outcomes from d01 ───────────────────────────────────────────────────────────────────────────
D = pd.read_parquet(CLEAN / "d01_panel_satuan_v3.parquet")
log.info(f"d01_panel_satuan_v3: {len(D):,} rows, {D.unit_id.nunique():,} units, {D.shape[1]} columns")
miss_units = set(keep) - set(D.unit_id)
log.info(f"balanced units absent from d01 (outside PAP v3 scope, e.g. DKI/Papua rules): {len(miss_units):,}")
B = D[D.unit_id.isin(keep)].copy()
cnt = B.groupby("unit_id").wave.nunique()
assert (cnt == len(WAVES)).all(), "a kept unit lacks a wave row in d01"
assert not B.duplicated(["unit_id", "wave"]).any()
# n_vil in d01 must equal member count from the crosswalk
nv = K.groupby(["unit_id", "wave"]).size().rename("n_cw")
chk = B.set_index(["unit_id", "wave"]).n_vil.to_frame().join(nv)
log.info(f"n_vil vs crosswalk member count: equal in {int((chk.n_vil == chk.n_cw).sum()):,} of {len(chk):,} "
         f"unit-waves")
B = B.sort_values(["unit_id", "wave"]).reset_index(drop=True)
log.info(f"balanced panel: {len(B):,} unit-waves = {B.unit_id.nunique():,} units x {len(WAVES)} waves")

# ── conflict items, ANY-member rule (Billy, 16 Nov 2026) ───────────────────────────────────────────────────
# A unit has conflict when at least one member village reports it. Strict (suffix _ada): 1 if any member = 1;
# 0 only if every member answered and all are 0; missing otherwise (an unanswered member could be 1).
# Lenient (suffix _ada_lg): 1 if any member = 1; 0 if at least one member answered and all answers are 0.
sys.path.insert(0, str(V2 / "1. dofiles"))
import d01_sampel_v3 as D1  # noqa: E402  (main is guarded by __name__)

CONF_ITEMS = ["conf_any", "conf_death_any", "conf_injury_any", "conf_gov_any",
              "conf_cause_prop", "conf_cause_power", "conf_cause_policy", "cause_prop_policy"]
A = D1.muat_desa()
A["code"] = A.code.astype(str).str.zfill(10)
assert not A.duplicated(["wave", "code"]).any()
M = K.merge(A[["wave", "code"] + CONF_ITEMS], on=["wave", "code"], how="left", validate="1:1")
log.info(f"village key rows {len(K):,}; without a village outcome row (all items missing): "
         f"{int(M[CONF_ITEMS].isna().all(axis=1).sum()):,}")
for c in CONF_ITEMS:
    bad = M[c].notna() & ~M[c].isin([0, 1])
    assert not bad.any(), f"{c} not binary"
g = M.groupby(["unit_id", "wave"])
nn = g.size()
ada = []
for c in CONF_ITEMS:
    one = g[c].max()                      # NaN when no member answered
    cnt = g[c].count()
    strict = one.where((one == 1) | (cnt == nn))
    lenient = one.where(cnt > 0)
    ada.append(strict.rename(c + "_ada"))
    ada.append(lenient.rename(c + "_ada_lg"))
ADA = pd.concat(ada, axis=1).reset_index()
B = B.merge(ADA, on=["unit_id", "wave"], how="left", validate="1:1")
for c in CONF_ITEMS:
    log.info(f"{c}_ada: missing by wave " + str(B[B[c + '_ada'].isna()].groupby('wave').size()
             .reindex(WAVES, fill_value=0).to_dict()) + "; mean by wave "
             + str(B.groupby('wave')[c + '_ada'].mean().round(4).to_dict()))
# consistency: single-village units must equal the strict share; where all members answered, _ada == (share > 0)
one_v = B.n_vil == 1
assert ((B.loc[one_v, "conf_any_ada"] == B.loc[one_v, "conf_any"]) |
        (B.loc[one_v, "conf_any_ada"].isna() & B.loc[one_v, "conf_any"].isna())).all()
full = B.conf_any.notna()
assert (B.loc[full, "conf_any_ada"] == (B.loc[full, "conf_any"] > 0).astype(float)).all()
chg = B.conf_any.isna() & B.conf_any_ada.notna()
log.info(f"unit-waves where the strict share is missing but _ada is known (a member reported conflict): "
         f"{int(chg.sum()):,}; units with conf_any_ada non-missing in all 7 waves: "
         f"{int(B.groupby('unit_id').conf_any_ada.apply(lambda s: s.notna().all()).sum()):,}")

# missing is not zero: report it, never fill
core = ["conf_any", "conf_death_any", "conf_injury_any", "crime_theft", "pop"]
for c in core:
    if c in B:
        log.info(f"missing {c} by wave: " + str(B[B[c].isna()].groupby("wave").size().reindex(WAVES, fill_value=0).to_dict()))
log.info(f"units with conf_any non-missing in all 7 waves: "
         f"{int(B.groupby('unit_id').conf_any.apply(lambda s: s.notna().all()).sum()):,}")

# ── write ───────────────────────────────────────────────────────────────────────────────────────────────────
out = {
    "p01_panel_seimbang_2005_2024": B,
    "p01_kunci_desa_seimbang_2005_2024": K[["wave", "code", "unit_id"]].sort_values(["wave", "code"]),
}
lines = []
for nm, df in out.items():
    pq, dta = CLEAN / f"{nm}.parquet", CLEAN / f"{nm}.dta"
    df.to_parquet(pq, index=False)
    df.to_stata(dta, write_index=False, version=118)
    for p in (pq, dta):
        lines.append(f"{p}  sha256={sha(p)}  rows={len(df)}")
        log.info(f"written {p.name} rows {len(df):,} sha256 {lines[-1].split('sha256=')[1][:12]}")
(CLEAN / "P01_PANEL_SEIMBANG.txt").write_text(
    "\n".join(lines) + f"\ncrosswalk={cw_path.name} sha256={cw_sha}\n"
    "rule=unit holds a PODES record of ours in all 7 waves 2005-2024; Nias absent (no PODES 2005 Nias)\n")
log.info("# done")
