"""23_conflict_validation_a3.py  (2026-10-07)
Independent conflict data for validating the PODES fight outcome (77_conflict_validation.do).

(1) ACLED 2015-2024 (0. dataset/non-gis/ACLED /ACLED Data_2026-01-14.csv): every event with geo_precision 1-2 is
    placed in the a3 2005-unit polygon that contains its point (polygons do not overlap, so no event is counted twice;
    the older 08_acled_event_join.py of the nb2005 chain assigned 63 of 928 events to more than one village).
    Unit-year panel for all panel units, 2015-2024:
      acled_riot    any Riots event (mob violence, violent demonstration)
      acled_mob     any Riots / Mob violence event
      acled_viol    any Riots, Battles or Violence against civilians event
    and the matching counts (n_*). geo_precision 3 (province level) is dropped.
(2) SNPK 2005-2014 (00. rawdata/SNPK, World Bank / Habibie Center, coded from local newspapers): incidents with a
    kecamatan code. Kecamatan codes are mapped to the 2005 kecamatan of the a3 units through the crosswalk rows of
    the wave whose codes match best (2008 and 2011 raw ids, first 7 digits); codes that map to several 2005
    kecamatan go to the one holding most member villages. Kecamatan-year panel for the provinces covered in every
    year 2005-2014:
      snpk_conf     any incident of type Konflik (jenis_kek = 1; not crime, domestic or law-enforcement violence)
      snpk_ident    any identity conflict (meta type 88884: ethnic, religious, inter-village/geographic)
      snpk_conf_kil any Konflik incident with at least one death
    and the matching counts.
Input : ACLED and SNPK raw files, 4. cleandata/peta_satuan_a3.gpkg, crosswalk_trace2005_a3.csv, panel_poly2005_a3.dta
Output: 4. cleandata/acled_unit_year_a3.csv, 4. cleandata/snpk_kec_year_a3.csv
"""
import glob
import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
ACLED = Path("/Users/billytulungen/PhD Project/0. dataset/non-gis/ACLED /ACLED Data_2026-01-14.csv")
SNPK = PROJECT_ROOT / "00. rawdata" / "SNPK"

panel = pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005"])
units = sorted(set(panel.id_parent_2005))
log.info(f"panel units: {len(units):,}")

# ── (1) ACLED ────────────────────────────────────────────────────────────────
a = pd.read_csv(ACLED, low_memory=False)
log.info(f"ACLED events: {len(a):,}, years {a.year.min()}-{a.year.max()}")
a = a[a.geo_precision.isin([1, 2])].copy()
log.info(f"geo_precision 1-2: {len(a):,}")
U = gpd.read_file(CD / "peta_satuan_a3.gpkg")
U = U[U.unit_id2005.isin(units)][["unit_id2005", "geometry"]]
assert U.crs.to_epsg() == 4326
pts = gpd.GeoDataFrame(a, geometry=gpd.points_from_xy(a.longitude, a.latitude), crs=4326)
j = gpd.sjoin(pts, U, how="inner", predicate="within")
assert not j.index.duplicated().any(), "an event fell into two units"
log.info(f"events inside panel units: {len(j):,} of {len(a):,}")
j["riot"] = (j.event_type == "Riots").astype(int)
j["mob"] = ((j.event_type == "Riots") & (j.sub_event_type == "Mob violence")).astype(int)
j["viol"] = j.event_type.isin(["Riots", "Battles", "Violence against civilians"]).astype(int)
log.info("events by type inside units: " + str(j[["riot", "mob", "viol"]].sum().to_dict()))
cnt = j.groupby(["unit_id2005", "year"])[["riot", "mob", "viol"]].sum().rename(columns=lambda c: "n_" + c)
grid = pd.MultiIndex.from_product([units, range(2015, 2025)], names=["unit_id2005", "year"])
A = cnt.reindex(grid, fill_value=0).reset_index()
for c in ("riot", "mob", "viol"):
    A[f"acled_{c}"] = (A[f"n_{c}"] > 0).astype(int)
A.to_csv(CD / "acled_unit_year_a3.csv", index=False)
log.info(f"saved acled_unit_year_a3.csv ({len(A):,} rows); means "
         + str(A[["acled_riot", "acled_mob", "acled_viol"]].mean().round(5).to_dict()))

# ── (2) SNPK ─────────────────────────────────────────────────────────────────
fs = sorted(f for f in glob.glob(str(SNPK / "DATA SNPK 20*_JRI*.dta")) if 2005 <= int(Path(f).name[10:14]) <= 2014)
S = pd.concat([pd.read_stata(f, columns=["tahun", "kodebpsprop", "kodebpskec1", "jenis_kek", "meta_tp_kek1_new", "kil_total"],
                             convert_categoricals=False) for f in fs], ignore_index=True)
S["kec"] = S.kodebpskec1.astype(str).str.replace(r"\.0$", "", regex=True).str.strip()
S["prov"] = S.kodebpsprop.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(2)
S["year"] = pd.to_numeric(S.tahun, errors="coerce").astype(int)
log.info(f"SNPK incidents 2005-2014: {len(S):,}; with a 7-digit kecamatan code: {(S.kec.str.len() == 7).mean():.3f}")
provs_by_year = S.groupby("year").prov.apply(set)
always = sorted(set.intersection(*provs_by_year.tolist()))
log.info(f"provinces covered every year 2005-2014: {always}")
S = S[(S.kec.str.len() == 7) & S.prov.isin(always)].copy()
# kecamatan code -> 2005 kecamatan of the a3 units
C = pd.read_csv(CD / "crosswalk_trace2005_a3.csv", dtype=str)
C = C[C.unit_id2005.isin(units)]
best, best_share = None, -1
for w in ("2008", "2011", "2005"):
    cw = C[C.wave == w].assign(kraw=lambda d: d.id_raw.str.zfill(10).str[:7], k05=lambda d: d.unit_id2005.str[:7])
    share = S.kec.isin(set(cw.kraw)).mean()
    log.info(f"SNPK kecamatan codes found among wave-{w} raw codes: {share:.3f}")
    if share > best_share:
        best, best_share = cw, share
mp = best.groupby(["kraw", "k05"]).size().reset_index(name="n").sort_values("n").drop_duplicates("kraw", keep="last")
S = S.merge(mp[["kraw", "k05"]], left_on="kec", right_on="kraw", how="left")
log.info(f"incidents mapped to a 2005 kecamatan: {S.k05.notna().mean():.3f}")
S = S[S.k05.notna()]
jk = pd.to_numeric(S.jenis_kek, errors="coerce")
meta = pd.to_numeric(S.meta_tp_kek1_new, errors="coerce")
kil = pd.to_numeric(S.kil_total, errors="coerce").fillna(0)
S["conf"] = (jk == 1).astype(int)
S["ident"] = (meta == 88884).astype(int)
S["conf_kil"] = ((jk == 1) & (kil > 0)).astype(int)
K = S.groupby(["k05", "year"])[["conf", "ident", "conf_kil"]].sum().rename(columns=lambda c: "n_" + c)
kecs = sorted({u[:7] for u in units if u[:2] in always})
grid = pd.MultiIndex.from_product([kecs, range(2005, 2015)], names=["kec2005", "year"])
K.index.names = ["kec2005", "year"]
K = K.reindex(grid, fill_value=0).reset_index()
for c in ("conf", "ident", "conf_kil"):
    K[f"snpk_{c}"] = (K[f"n_{c}"] > 0).astype(int)
K["prov"] = K.kec2005.str[:2]
K.to_csv(CD / "snpk_kec_year_a3.csv", index=False)
log.info(f"saved snpk_kec_year_a3.csv ({len(K):,} rows, {len(kecs):,} kecamatan); means "
         + str(K[["snpk_conf", "snpk_ident", "snpk_conf_kil"]].mean().round(4).to_dict()))
