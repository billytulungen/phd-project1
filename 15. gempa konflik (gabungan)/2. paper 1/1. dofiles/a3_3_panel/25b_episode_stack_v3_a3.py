"""
25b_episode_stack_v3_a3.py
--------------------------
Stacked event-study data, design v3 (PAP v3). Rebuilds the episode stacks of 25_episode_window_a3.py with the fixes
required by the PAP review of 8 Oct 2026; 25_ itself is kept unchanged as the exploratory record.

Input:  4. cleandata/panel_poly2005_a3.dta, peta_satuan_a3.gpkg, mmi_event_native_a3.csv, mech_poly2005_a3.dta,
        mech_extra_poly2005_a3.dta, cov2005_poly_a3.dta
Output: 4. cleandata/stack_v3_a3.dta, episode_map_v3_a3.csv, unit_episode_mmi_v3_a3.csv, unit_treat_v3_a3.csv

Design rules (unchanged from 25_ unless marked NEW):
  - Episodes: ShakeMap events with >= 1 panel unit at polygon-mean MMI >= VI; events join an episode if the gap is
    <= 60 days and the VI+ footprint centres are <= 100 km apart (same/next-day events up to 400 km).
    Unit exposure = max MMI over the episode's events. Classes: 0 (< IV), 1 felt (IV-V), 2 (VI), 3 (VII+).
  - Treatment = first VI+ episode starting on or after 2005-07-01 (absorbing). Main sample drops Aceh (prov 11) and
    units shaken VI+ between 2004-04-01 and 2005-06-30 (contaminated 2005 baseline).
  - Window coding per wave (recall window = 12 months before enumeration, 30-day buffer): post if episode start + 30
    days < window start; straddle (dropped) if start is in [window start - 30 days, enumeration start); else pre.
  - Comparison (Cengiz et al. 2019; primary): main-sample units not shaken VI+ from 2005-07-01 until 2 months after
    the enumeration of the k = +2 wave, with class 0 on the episode, inside the pool. Felt units satisfy the same
    cleanliness rule with class 1. pre_shaken units (VI+ 1990 to Mar 2004) stay in and are flagged (NEW flag use);
    never_vi is carried for the never-shaken robustness pool.
  - Pool and FE group: provinces with >= 20 treated or >= 5% of the stack's treated; moved to the island when any
    province has > 30% of its units treated or controls < max(300, 3 x treated).
  - NEW: event time k is the rank of the wave among RETAINED waves (straddle waves dropped), so the last retained
    pre wave is always k = -1; every stack is trimmed to k in [-3, +2] for all units, controls included.
  - NEW: stack id = episode start date as YYYYMMDD (stable when episode rules change elsewhere).
  - NEW: flags kab_touched (district holds >= 1 treated unit of the stack), reshaken_pre_k0 / reshaken_post (treated
    unit shaken VI+ by another episode before the k = 0 enumeration / between it and the end of the clean window),
    months_to_post (episode start to start of the first post recall window) and h_le12 (<= 12 months), im_group
    (island of the stack's treated majority; groups for the Ibragimov-Mueller test).
  - NEW: mechanism, reporting and transfer items and 2005 covariates are merged for the v3 estimations.
  - NEW: dist_t_km = distance from each member unit's centroid to the nearest treated unit of the stack (km), for the
    25 km exclusion ring.
Mode `aceh` (run as `python3 25b_episode_stack_v3_a3.py aceh`): the separate Aceh stack of PAP v3 section 8.2. Sample =
Aceh (province 11) only; baseline 2008 (treatment = first VI+ episode on or after 2008-07-01; the 2005 wave is not
used); pool = Aceh only, without island escalation; pre_shaken = VI+ before 2008-07-01 (includes the 2004-05 events).
Outputs carry the suffix _aceh.
"""
import logging
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from podes_windows import BUF, ENUM, WAVES, WIDX, WIN  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"

MODE = sys.argv[1] if len(sys.argv) > 1 else "main"
assert MODE in ("main", "aceh"), f"unknown mode {MODE}"
SFX = "" if MODE == "main" else "_aceh"
T_START = pd.Timestamp("2005-07-01") if MODE == "main" else pd.Timestamp("2008-07-01")
PRE_END = pd.Timestamp("2004-03-31") if MODE == "main" else pd.Timestamp("2008-06-30")
CONTAM = (pd.Timestamp("2004-04-01"), pd.Timestamp("2005-06-30"))
MIN_TREATED = 60
MIN_CTRL_ABS, MIN_CTRL_MULT = 300, 3
K_MIN, K_MAX = -3, 2
ISLAND = {**{p: 1 for p in ["11", "12", "13", "14", "15", "16", "17", "18", "19", "21"]},
          **{p: 2 for p in ["31", "32", "33", "34", "35", "36"]}, **{p: 3 for p in ["51", "52", "53"]},
          **{p: 4 for p in ["61", "62", "63", "64", "65"]}, **{p: 5 for p in ["71", "72", "73", "74", "75", "76"]},
          **{p: 6 for p in ["81", "82"]}, **{p: 7 for p in ["91", "92", "93", "94", "95", "96"]}}
ISLAND_NAME = {1: "Sumatra", 2: "Jawa", 3: "Bali-NT", 4: "Kalimantan", 5: "Sulawesi", 6: "Maluku", 7: "Papua"}
NAMES = {"usp000ej1c": "Yogyakarta", "usp000f65w": "Sumatra Barat", "usp000fn2b": "Bengkulu",
         "official20070912111026830_34": "Bengkulu", "usp000gnur": "Gorontalo", "usp000h152": "Tasikmalaya",
         "usp000h237": "Padang", "us2000ggbs": "Lombok", "us1000h3rc": "Palu", "us70005lfd": "Ambon",
         "us7000ir9t": "Cianjur", "us7000j36j": "Maluku"}
PANEL_VARS = ["conflict_gate", "conflict_any", "conflict_warga", "conflict_desa", "conflict_suku", "conflict_vs_security",
              "conflict_vs_govt", "conflict_students", "conflict_other", "crime_theft", "crime_theft_broad",
              "crime_robbery", "crime_assault", "n_anggota", "n05", "never_split"]
MECH_VARS = ["mit_equip", "police", "agri_income"]
EXTRA_VARS = ["dis_quake_rep", "dis_quake_deaths", "disab_physical_n", "office_unfit", "dis_affected_n", "mit_evac",
              "mit_drill", "mit_ews", "rev_central", "rev_province", "rev_foreign", "rev_private", "val_foreign_private",
              "dis_aid_central", "dis_aid_kab", "prog_housing_ext", "prog_padat_karya_ext", "prog_disaster",
              "kades_vacant", "kades_female", "kades_highsch", "rd_main_damage", "sport_field_damaged",
              "liv_construction", "pop_total"]
COV_VARS = ["coastal", "topo_slope", "topo_valley", "forest_in", "forest_edge", "agri05", "ln_pop05", "ln_area"]

# ── panel and units ──────────────────────────────────────────────────────────
pan = pd.read_stata(CD / "panel_poly2005_a3.dta", convert_categoricals=False)
pan["unit"] = pan.id_parent_2005.astype(str).str.zfill(10)
pan["prov2"] = pan.prov2.astype(str).str.zfill(2)
pan["kab4"] = pan.kab4.astype(str).str.zfill(4)
units = pan.drop_duplicates("unit")[["unit", "prov2", "kab4"]].reset_index(drop=True)
units["island"] = units.prov2.map(ISLAND).astype(int)
U = gpd.read_file(CD / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].rename(columns={"unit_id2005": "unit"})
U = U[U.unit.isin(units.unit)].copy()
cen = U.to_crs(3857).geometry.centroid.to_crs(4326)
U["lon"], U["lat"] = cen.x.values, cen.y.values
units = units.merge(U[["unit", "lon", "lat"]], on="unit", how="left")
assert units.lon.notna().all() and len(units) == pan.unit.nunique()
log.info(f"panel units: {len(units):,}")

# ── episodes (same algorithm as 25_) ─────────────────────────────────────────
m = pd.read_csv(CD / "mmi_event_native_a3.csv", dtype={"unit_id2005": str}).rename(columns={"unit_id2005": "unit"})
m = m[m.unit.isin(units.unit)].copy()
m["event_date"] = pd.to_datetime(m.event_date)
vi = m[m.mmi_mean_event >= 6].merge(units[["unit", "lon", "lat"]], on="unit")
ev = vi.groupby("event_id").agg(date=("event_date", "first"), lon=("lon", "mean"), lat=("lat", "mean")).reset_index()
ev = ev.sort_values(["date", "event_id"]).reset_index(drop=True)
log.info(f"ShakeMap events with >= 1 unit VI+: {len(ev):,}")


def hav(lon1, lat1, lon2, lat2):
    p = np.pi / 180
    a = np.sin((lat2 - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(a))


eps = []
for r in ev.itertuples(index=False):
    for e in eps:
        gap = (r.date - e["end"]).days
        dist = hav(r.lon, r.lat, e["lon"], e["lat"])
        if gap <= 60 and (dist <= 100 or (gap <= 2 and dist <= 400)):
            e["events"].append(r.event_id)
            e["end"] = max(e["end"], r.date)
            k = len(e["events"])
            e["lon"] = (e["lon"] * (k - 1) + r.lon) / k
            e["lat"] = (e["lat"] * (k - 1) + r.lat) / k
            break
    else:
        eps.append({"start": r.date, "end": r.date, "lon": r.lon, "lat": r.lat, "events": [r.event_id]})
seen = {}
for e in eps:                                    # stable id: start date YYYYMMDD (+ suffix if two start the same day)
    base = int(e["start"].strftime("%Y%m%d"))
    seen[base] = seen.get(base, 0) + 1
    e["id"] = base * 10 + seen[base]
ep_of = {eid: e["id"] for e in eps for eid in e["events"]}
EP = pd.DataFrame([{"ep": e["id"], "start": e["start"], "end": e["end"], "lon": round(e["lon"], 3),
                    "lat": round(e["lat"], 3), "n_events": len(e["events"]), "events": ";".join(e["events"])} for e in eps])
assert EP.ep.is_unique
log.info(f"episodes: {len(EP):,}")

m["ep"] = m.event_id.map(ep_of)
ue = m.dropna(subset=["ep"]).groupby(["unit", "ep"]).mmi_mean_event.max().reset_index()
ue = ue.rename(columns={"mmi_mean_event": "mmi"})
ue["ep"] = ue.ep.astype(np.int64)
ue["cls"] = np.select([ue.mmi >= 7, ue.mmi >= 6, ue.mmi >= 4], [3, 2, 1], 0)
ue = ue.merge(EP[["ep", "start", "end"]], on="ep")
ue.to_csv(CD / f"unit_episode_mmi_v3{SFX}_a3.csv", index=False)

# ── treatment status ─────────────────────────────────────────────────────────
v = ue[ue.cls >= 2]
tr = units.copy()
tr["never_vi"] = (~tr.unit.isin(v.unit)).astype(int)
tr["pre_shaken"] = tr.unit.isin(v[v.start <= PRE_END].unit).astype(int)
tr["base_contam"] = tr.unit.isin(v[(v.start >= CONTAM[0]) & (v.start <= CONTAM[1])].unit).astype(int)
post_v = v[v.start >= T_START].sort_values(["unit", "start"])
first = post_v.groupby("unit").first().reset_index()[["unit", "ep", "start", "mmi", "cls"]]
first = first.rename(columns={"ep": "treat_ep", "start": "treat_date", "mmi": "mmi_first", "cls": "cls_first"})
tr = tr.merge(first, on="unit", how="left")
tr["treated"] = tr.treat_ep.notna().astype(int)
if MODE == "main":
    tr["main_sample"] = ((tr.prov2 != "11") & (tr.base_contam == 0)).astype(int)
else:
    tr["main_sample"] = (tr.prov2 == "11").astype(int)
log.info(f"treated after {T_START.date()}: {tr.treated.sum():,}; of which main sample {((tr.treated == 1) & (tr.main_sample == 1)).sum():,}; "
         f"pre_shaken {tr.pre_shaken.sum():,}; base_contam {tr.base_contam.sum():,}; never_vi {tr.never_vi.sum():,}")


def window_code(d):
    code, first_post = {}, None
    for y in WAVES:
        if d + BUF < WIN[y]:
            code[y] = "post"
            first_post = first_post or y
        elif (WIN[y] - BUF) <= d < ENUM[y]:
            code[y] = "straddle"
        else:
            code[y] = "pre"
    return first_post, code


def event_time(code):
    """k for each retained wave: rank among retained pre waves counted back from -1, post waves from 0."""
    pre = [y for y in WAVES if code[y] == "pre"]
    post = [y for y in WAVES if code[y] == "post"]
    if MODE == "aceh":
        pre = [y for y in pre if y >= 2008]           # baseline 2008: the 2005 wave is not used
    k = {y: -(len(pre) - i) for i, y in enumerate(pre)}
    k.update({y: i for i, y in enumerate(post)})
    return {y: kk for y, kk in k.items() if K_MIN <= kk <= K_MAX}


# ── stacks ───────────────────────────────────────────────────────────────────
ptot = units.groupby("prov2").size()
rows, stacks = [], []
treated_by_ep = tr[(tr.treated == 1) & (tr.main_sample == 1)].groupby("treat_ep").size()
for e in EP.itertuples(index=False):
    nT = int(treated_by_ep.get(e.ep, 0))
    if nT < MIN_TREATED:
        continue
    T = tr[(tr.treat_ep == e.ep) & (tr.main_sample == 1)]
    first_post, code = window_code(e.start)
    assert first_post is not None, f"episode {e.ep} has no post wave"
    kmap = event_time(code)
    assert -1 in kmap.values() and 0 in kmap.values(), f"episode {e.ep}: no k=-1 or k=0 wave ({kmap})"
    post_waves = [y for y in WAVES if code[y] == "post"]
    k2 = post_waves[min(2, len(post_waves) - 1)]
    clean_until = ENUM[k2] + pd.DateOffset(months=2)
    contaminated = set(v[(v.start >= T_START) & (v.start <= clean_until)].unit)
    clean = {u for u in tr[tr.main_sample == 1].unit if u not in contaminated}
    cnt = T.groupby("prov2").size()
    share = (cnt / ptot.reindex(cnt.index)).fillna(0)
    saturated = set(share[share > 0.30].index)
    pool_prov = set(cnt[(cnt >= 20) | (cnt / nT >= 0.05)].index)
    cls_e = ue[ue.ep == e.ep].set_index("unit").cls
    mmi_e = ue[ue.ep == e.ep].set_index("unit").mmi

    def build(pool):
        pu = tr[(tr.unit.isin(clean)) & (tr.prov2.isin(pool))].unit
        c = cls_e.reindex(pu).fillna(0)
        return list(pu[c.values == 1]), list(pu[c.values == 0])

    if MODE == "aceh":
        pool_prov = {"11"}
    felt, ctrl = build(pool_prov)
    fe_level = "prov"
    if MODE == "main" and (saturated or len(ctrl) < max(MIN_CTRL_ABS, MIN_CTRL_MULT * nT)):
        isl = {ISLAND[p] for p in pool_prov}
        pool_prov = {p for p, i in ISLAND.items() if i in isl and p in ptot.index and p != "11"}
        felt, ctrl = build(pool_prov)
        fe_level = "island"
    # re-shaken treated units: another VI+ episode after this one, before / after the k = 0 enumeration
    other = v[(v.unit.isin(T.unit)) & (v.ep != e.ep) & (v.start > e.end)]
    resh_pre = set(other[other.start < ENUM[first_post]].unit)
    resh_post = set(other[(other.start >= ENUM[first_post]) & (other.start <= clean_until)].unit)
    touched = set(T.kab4)
    isl_major = int(T.island.mode().iloc[0])
    name = next((NAMES[x] for x in e.events.split(";") if x in NAMES), "ep" + str(e.ep))
    label = f"{name} {e.start.strftime('%Y-%m')}"
    mtp = round((WIN[first_post] - e.start).days / 30.44, 1)
    rows.append({"stack": e.ep, "label": label, "start": e.start.date(), "end": e.end.date(), "n_events": e.n_events,
                 "main_event": e.events.split(";")[0], "n_treated": nT, "n_vii": int((T.cls_first == 3).sum()),
                 "n_felt": len(felt), "n_control": len(ctrl), "n_ctrl_never_vi": int(tr.set_index("unit").never_vi.reindex(ctrl).sum()),
                 "n_ctrl_pre_shaken": int(tr.set_index("unit").pre_shaken.reindex(ctrl).sum()),
                 "n_reshaken_pre_k0": len(resh_pre), "n_reshaken_post": len(resh_post), "n_kab_touched": len(touched),
                 "prov_treated": ";".join(f"{p}:{n}({share[p]:.0%})" for p, n in cnt.sort_values(ascending=False).head(4).items()),
                 "pool_prov": ";".join(sorted(pool_prov)), "saturated_prov": ";".join(sorted(saturated)), "fe_level": fe_level,
                 "im_group": ISLAND_NAME[isl_major], "first_post": first_post, "k2_wave": k2, "clean_until": clean_until.date(),
                 "months_to_post": mtp, "straddle": ";".join(str(y) for y in WAVES if code[y] == "straddle"),
                 "kmap": ";".join(f"{y}:{k}" for y, k in sorted(kmap.items())),
                 "n_pre_waves": sum(1 for k in kmap.values() if k < 0)})
    log.info(f"{e.ep} {label}: treated {nT} (VII+ {int((T.cls_first == 3).sum())}), felt {len(felt)}, control {len(ctrl)}, "
             f"FE {fe_level}, first post {first_post}, k {kmap}, re-shaken pre-k0 {len(resh_pre)}, months to post {mtp}")
    mem = pd.concat([pd.DataFrame({"unit": T.unit, "cls": T.cls_first.astype(int)}),
                     pd.DataFrame({"unit": felt, "cls": 1}), pd.DataFrame({"unit": ctrl, "cls": 0})], ignore_index=True)
    assert mem.unit.is_unique, f"stack {e.ep}: unit in two classes"
    mem["stack"] = e.ep
    mem["mmi_e"] = mem.unit.map(mmi_e)
    mem["reshaken_pre_k0"] = mem.unit.isin(resh_pre).astype(int)
    mem["reshaken_post"] = mem.unit.isin(resh_post).astype(int)
    mem["kab_touched"] = mem.unit.map(tr.set_index("unit").kab4).isin(touched).astype(int)
    xy = tr.set_index("unit").loc[mem.unit, ["lon", "lat"]].to_numpy()
    xy = np.column_stack([xy[:, 0] * 111.32 * np.cos(np.radians(xy[:, 1].mean())), xy[:, 1] * 110.57])
    tree = cKDTree(xy[(mem.cls >= 2).to_numpy()])
    mem["dist_t_km"] = tree.query(xy)[0]
    stacks.append((mem, kmap, fe_level, mtp, ISLAND_NAME[isl_major]))

MAP = pd.DataFrame(rows)
assert MAP["stack"].is_unique
MAP.to_csv(CD / f"episode_map_v3{SFX}_a3.csv", index=False)

# ── stacked panel ────────────────────────────────────────────────────────────
mech = pd.read_stata(CD / "mech_poly2005_a3.dta", columns=["id_parent_2005", "wave_num"] + MECH_VARS)
extra = pd.read_stata(CD / "mech_extra_poly2005_a3.dta", columns=["id_parent_2005", "wave_num"] + EXTRA_VARS)
cov = pd.read_stata(CD / "cov2005_poly_a3.dta", columns=["id_parent_2005"] + COV_VARS)
P = pan[["unit", "wave_num", "year_podes"] + PANEL_VARS].copy()
for d_ in (mech, extra):
    d_["unit"] = d_.id_parent_2005.astype(str).str.zfill(10)
    d_.drop(columns="id_parent_2005", inplace=True)
    n0 = len(P)
    P = P.merge(d_, on=["unit", "wave_num"], how="left", validate="1:1")
    assert len(P) == n0
cov["unit"] = cov.id_parent_2005.astype(str).str.zfill(10)
P = P.merge(cov.drop(columns="id_parent_2005"), on="unit", how="left", validate="m:1")
log.info(f"covariate coverage (unit-waves): {P[COV_VARS].notna().mean().round(3).to_dict()}")

out = []
for mem, kmap, fe_level, mtp, img in stacks:
    s = mem.merge(P, on="unit", how="inner").merge(tr[["unit", "prov2", "kab4", "island", "pre_shaken", "never_vi"]], on="unit")
    s = s[s.year_podes.isin(kmap)].copy()             # drops straddle waves and waves outside k in [-3, +2]
    s["k"] = s.year_podes.map(kmap).astype(int)
    s["months_to_post"] = mtp
    s["im_group"] = img
    s["pool_g"] = s.island.astype(int) if fe_level == "island" else s.prov2.astype(int)
    out.append(s)
S = pd.concat(out, ignore_index=True)
S["treated"] = (S.cls >= 2).astype(int)
S["felt"] = (S.cls == 1).astype(int)
S["post"] = ((S.treated == 1) & (S.k >= 0)).astype(int)
S["post_felt"] = ((S.felt == 1) & (S.k >= 0)).astype(int)
S["h_le12"] = (S.months_to_post <= 12).astype(int)

# checks: one row per stack-unit-wave; every treated and felt unit observed at k = -1 with the outcome
assert not S.duplicated(["stack", "unit", "year_podes"]).any()
km1 = S[(S.cls >= 1) & (S.k == -1) & S.conflict_gate.notna()].groupby("stack").unit.nunique()
need = S[S.cls >= 1].groupby("stack").unit.nunique()
assert (km1.reindex(need.index).fillna(0) == need).all(), "treated/felt unit without a k = -1 observation"
assert S["stack"].nunique() == len(MAP)
for c in ["stack", "cls", "post", "post_felt", "treated", "felt", "pre_shaken", "never_vi", "island", "pool_g", "k",
          "reshaken_pre_k0", "reshaken_post", "kab_touched", "h_le12"]:
    S[c] = S[c].astype(np.int64 if c == "stack" else np.int32)
S["kab4"] = S.kab4.astype(str)
S["prov2"] = S.prov2.astype(str)
cls_n = S.drop_duplicates(["stack", "unit"]).pivot_table(index="stack", columns="cls", values="unit", aggfunc="count")
log.info("units by class per stack:\n" + cls_n.fillna(0).astype(int).to_string())
log.info(f"reconciliation: treated after T_START {tr.treated.sum():,} -> main sample "
         f"{((tr.treated == 1) & (tr.main_sample == 1)).sum():,} -> in stacks with >= {MIN_TREATED} treated "
         f"{S[S.treated == 1].unit.nunique():,} ({S['stack'].nunique()} stacks)")
S.to_stata(CD / f"stack_v3{SFX}_a3.dta", write_index=False, version=118,
           variable_labels={"cls": "0 control (<IV) 1 felt (IV-V) 2 VI 3 VII+ (stack episode)",
                            "k": "event time: rank of retained wave relative to first post wave (all units)",
                            "pool_g": "FE group: prov2, or island where pool escalated",
                            "stack": "stack id = episode start YYYYMMDD x 10 + n", "mmi_e": "unit max MMI in stack episode",
                            "kab_touched": "district holds >= 1 treated unit of the stack",
                            "reshaken_pre_k0": "treated unit shaken VI+ again before k=0 enumeration",
                            "reshaken_post": "treated unit shaken VI+ again after k=0 enumeration, within clean window",
                            "months_to_post": "months from episode start to first post recall window",
                            "h_le12": "first post window opens <= 12 months after the episode",
                            "im_group": "island of stack's treated majority (IM groups)",
                            "dist_t_km": "distance to nearest treated unit of the stack, km"})
tr.to_csv(CD / f"unit_treat_v3{SFX}_a3.csv", index=False)
print(MAP.drop(columns=["main_event", "prov_treated", "pool_prov"]).to_string(index=False))
log.info(f"saved stack_v3{SFX}_a3.dta: {len(S):,} rows, {S['stack'].nunique()} stacks; episode_map_v3{SFX}_a3.csv; "
         f"unit_treat_v3{SFX}_a3.csv")
