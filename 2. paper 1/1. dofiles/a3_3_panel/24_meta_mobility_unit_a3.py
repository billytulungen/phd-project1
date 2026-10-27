"""24_meta_mobility_unit_a3.py  (2026-10-07)
District mobility during the COVID-19 restrictions, for the 2021-wave test of 78_poly_a3_covid_mobility.do.

Meta Data for Good "Movement Range" (BILLY drive, satelit/lainnya/meta_movement_range): daily values per GADM level-2
district, March 2020 to May 2022:
  all_day_bing_tiles_visited_relative_change  movement relative to the February 2020 baseline (same day of week)
  all_day_ratio_single_tile_users             share of users who stayed within one ~600 m tile all day
Window: 1 June 2020 to 31 May 2021, the recall year of the PODES 2021 conflict item (enumeration around June 2021).
Per district: mean of each series over the window (mob_change, stay_put).
District matching (the GADM 4.1 file on the BILLY drive has corrupt geometries, "database disk image is
malformed", so no spatial join): each a3 unit takes the BPS district (first 4 digits) of its member villages in
PODES 2021 (modal district if they span several); BPS district names come from the PODES 2021 village-id
file; Meta districts (GADM ids "IDN.<province>.<district>_1") get their province name from the GADM 4.1 level-2
attribute table, which is still readable (sqlite3 .recover, saved as gadm_adm2_attr.csv next to this script's
output). Names are matched within province after normalisation (lower case, "Kabupaten " dropped, "Kota "
kept, spaces and punctuation removed); unmatched districts are listed in the log.
Input : meta_movement_range/*.zip, 3. temp/gadm_adm2_attr.csv, 00. input/PODES/PODES 2021/podes2021_iddesa_gab.csv,
        4. cleandata/crosswalk_trace2005_a3.csv
Output: 4. cleandata/mobility_unit_a3.csv (unit_id2005, gid_2, mob_change, stay_put, n_days)
"""
import io
import logging
import zipfile
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
SAT = Path("/Volumes/BILLY/PhD-Archive/0. dataset/satelit/lainnya")
assert SAT.exists(), "BILLY drive not mounted"
START, END = "2020-06-01", "2021-05-31"

parts = []
for z in sorted((SAT / "meta_movement_range").glob("*.zip")):
    with zipfile.ZipFile(z) as zf:
        name = next(n for n in zf.namelist() if n.startswith("movement-range") and n.endswith(".txt"))
        it = pd.read_csv(zf.open(name), sep="\t", chunksize=1_000_000,
                         usecols=["ds", "country", "polygon_id", "polygon_name",
                                  "all_day_bing_tiles_visited_relative_change", "all_day_ratio_single_tile_users"])
        for ch in it:
            ch = ch[(ch.country == "IDN") & (ch.ds >= START) & (ch.ds <= END)]
            if len(ch):
                parts.append(ch)
    log.info(f"read {z.name}")
M = pd.concat(parts, ignore_index=True).drop_duplicates(["ds", "polygon_id"])
log.info(f"IDN district-days in window: {len(M):,}; districts {M.polygon_id.nunique()}; days {M.ds.nunique()}")
D = M.groupby("polygon_id").agg(mob_change=("all_day_bing_tiles_visited_relative_change", "mean"),
                                stay_put=("all_day_ratio_single_tile_users", "mean"), n_days=("ds", "nunique"),
                                name=("polygon_name", "first")).reset_index()
log.info("district means:\n" + D[["mob_change", "stay_put", "n_days"]].describe().round(3).to_string())

def norm(x):
    x = str(x).lower()
    for pre in ("kabupaten ", "kab. ", "kab "):
        if x.startswith(pre):
            x = x[len(pre):]
    return "".join(ch for ch in x if ch.isalnum())


def strip_kota(k):
    return k[4:] if k.startswith("kota") else k


# Meta ids follow GADM 3.6: province numbers as in GADM 4.1 except 15 = Kalimantan Timur (incl. today's Kalimantan
# Utara); GADM 4.1 numbers Kalimantan Timur 34 and Kalimantan Utara 35
A = pd.read_csv(PROJECT_ROOT / "3. temp" / "gadm_adm2_attr.csv", header=None, names=["GID_2", "NAME_1", "NAME_2", "TYPE_2"])
A["p"] = A.GID_2.str.split(".").str[1]
pnames = A.groupby("p").NAME_1.first().to_dict()
pnames["15"] = "Kalimantan Timur"
D["p"] = D.polygon_id.str.split(".").str[1]
D["prov_name"] = D.p.map(pnames)
D["kname"] = D.name.map(norm)
# BPS district names of the PODES 2021 codes (the same codes as the crosswalk rows of wave 2021); the 2025
# BPS-Kemendagri relation file lacks BPS codes for most urban kelurahan
KW = pd.read_csv(PROJECT_ROOT / "00. input" / "PODES" / "PODES 2021" / "podes2021_iddesa_gab.csv", dtype=str)
KW["kab_bps"] = KW.iddesa_gab.str.zfill(10).str[:4]
KB = KW.groupby("kab_bps").agg(nama=("nm_kab", "first"), prov=("nm_prov", "first")).reset_index()
KB["kname"] = KB.nama.map(norm)
# province from the BPS code (the 2025 names of the new Papua provinces are mixed up or missing in the file),
# in GADM 3.6 terms (Kalimantan Utara inside Kalimantan Timur; the new Papua provinces inside Papua / Papua Barat)
BPSPROV = {"11": "Aceh", "12": "Sumatera Utara", "13": "Sumatera Barat", "14": "Riau", "15": "Jambi", "16": "Sumatera Selatan",
           "17": "Bengkulu", "18": "Lampung", "19": "Bangka Belitung", "21": "Kepulauan Riau", "31": "Jakarta Raya",
           "32": "Jawa Barat", "33": "Jawa Tengah", "34": "Yogyakarta", "35": "Jawa Timur", "36": "Banten", "51": "Bali",
           "52": "Nusa Tenggara Barat", "53": "Nusa Tenggara Timur", "61": "Kalimantan Barat", "62": "Kalimantan Tengah",
           "63": "Kalimantan Selatan", "64": "Kalimantan Timur", "65": "Kalimantan Timur", "71": "Sulawesi Utara",
           "72": "Sulawesi Tengah", "73": "Sulawesi Selatan", "74": "Sulawesi Tenggara", "75": "Gorontalo",
           "76": "Sulawesi Barat", "81": "Maluku", "82": "Maluku Utara", "91": "Papua Barat", "92": "Papua Barat",
           "94": "Papua", "95": "Papua", "96": "Papua", "97": "Papua"}
KB["prov_name"] = KB.kab_bps.str[:2].map(BPSPROV)
# districts created after GADM 3.6 take the value of the district they were split from
PARENT = {"pangandaran": "ciamis", "malaka": "belu", "toba": "tobasamosir", "pesisirbarat": "lampungbarat",
          "musirawasutara": "musirawas", "mahakamulu": "kutaibarat", "kotasungaipenuh": "kerinci",
          "kotagunungsitoli": "nias", "kotasubulussalam": "acehsingkil", "pakpakbharat": "dairi",
          "kotaprabumulih": "muaraenim", "kotabanjar": "ciamis", "kotabatu": "malang", "penukalabablematangilir": "muaraenim",
          "mahakamhulu": "kutaibarat",
          # districts split after GADM 3.6
          "banggailaut": "banggaikepulauan", "morowaliutara": "morowali", "kolakatimur": "kolaka",
          "konawekepulauan": "konawe", "munabarat": "muna", "butontengah": "buton", "butonselatan": "buton",
          "mamujutengah": "mamuju", "pulautaliabu": "kepulauansula", "manokwariselatan": "manokwari",
          "pegununganarfak": "manokwari"}
# names that differ between BPS and GADM 3.6 (truncated or renamed); tried before the exact match
ALIAS = {"tanjungjabungtimur": "tanjungjabungt", "tanjungjabungbarat": "tanjungjabungb", "mempawah": "pontianak",
         "pasangkayu": "mamujuutara", "kepulauantanimbar": "malukutenggarabarat"}
import difflib
match, how = {}, {}
for r in KB.itertuples():
    cand = D[D.prov_name == r.prov_name]
    names = dict(zip(cand.kname, cand.polygon_id))
    k = ALIAS.get(r.kname, r.kname)
    if k != r.kname and k in names:
        match[r.kab_bps], how[r.kab_bps] = names[k], "alias " + k
        continue
    if k in names:
        match[r.kab_bps], how[r.kab_bps] = names[k], "exact"
        continue
    k2 = strip_kota(k)
    if k2 in names and not KB[(KB.prov_name == r.prov_name) & (KB.kname == k2)].shape[0]:
        match[r.kab_bps], how[r.kab_bps] = names[k2], "kota dropped"
        continue
    if k in PARENT and PARENT[k] in names:
        match[r.kab_bps], how[r.kab_bps] = names[PARENT[k]], "parent " + PARENT[k]
        continue
    close = difflib.get_close_matches(k2, list(names), n=1, cutoff=0.8)
    if close:
        match[r.kab_bps], how[r.kab_bps] = names[close[0]], "close " + close[0]
KB["polygon_id"] = KB.kab_bps.map(match)
KB["how"] = KB.kab_bps.map(how)
M2 = KB.merge(D[["polygon_id", "mob_change", "stay_put", "n_days", "name"]], on="polygon_id", how="left")
log.info(f"BPS districts: {len(KB)}; matched: {M2.polygon_id.notna().sum()} " + str(KB.how.str.split().str[0].value_counts().to_dict()))
log.info("non-exact matches: " + "; ".join(f"{r.nama} -> {r.name} ({r.how})" for r in M2[M2.how.notna() & (M2.how != 'exact')].itertuples()))
log.info("unmatched BPS districts: " + "; ".join(f"{r.prov}/{r.nama}" for r in M2[M2.polygon_id.isna()].itertuples()))
panel = pd.read_stata(PROJECT_ROOT / "4. cleandata" / "panel_poly2005_a3.dta", columns=["id_parent_2005"])
C = pd.read_csv(PROJECT_ROOT / "4. cleandata" / "crosswalk_trace2005_a3.csv", dtype=str)
C = C[(C.wave == "2021") & C.unit_id2005.isin(set(panel.id_parent_2005))]
C["kab_bps"] = C.id_raw.str.zfill(10).str[:4]
UK = C.groupby(["unit_id2005", "kab_bps"]).size().reset_index(name="n").sort_values("n").drop_duplicates("unit_id2005", keep="last")
R = UK.merge(M2[["kab_bps", "polygon_id", "mob_change", "stay_put", "n_days"]], on="kab_bps", how="left")
log.info(f"units: {len(R):,}; without mobility data: {R.mob_change.isna().sum():,} ({R.mob_change.isna().mean():.3%})")
out = PROJECT_ROOT / "4. cleandata" / "mobility_unit_a3.csv"
R[["unit_id2005", "kab_bps", "polygon_id", "mob_change", "stay_put", "n_days"]].to_csv(out, index=False)
log.info(f"saved {out} ({len(R):,} rows)")
