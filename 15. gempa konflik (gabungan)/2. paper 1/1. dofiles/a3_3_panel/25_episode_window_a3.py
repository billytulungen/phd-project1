"""25_episode_window_a3.py  (2026-10-07)  -- DESAIN v2 langkah 1: episode, kelas MMI, kode jendela, data bertumpuk.
Rujukan: quality_reports/DESAIN_v2_rencana_pra_analisis_2026-10-06.md (par. 2, 4, 5) dan 2026-10-06_literatur_untuk_desain_v2.md.

(1) Episode: gempa (ShakeMap) yang punya >= 1 unit panel dengan MMI rata-rata poligon >= VI. Dua gempa masuk satu
    episode bila jeda <= 60 hari DAN jarak pusat jejak VI+ <= 100 km (pusat jejak = rata-rata centroid unit VI+).
    Paparan unit pada episode = MMI maksimum unit atas semua gempa dalam episode.
(2) Kelas per unit-episode: 0 (< IV), 1 "terasa" (IV-V), 2 (VI), 3 (VII+).
(3) Perlakuan unit = episode VI+ PERTAMA yang mulai >= 2005-07-01 (sesudah pencacahan PODES 2005), menyerap.
    pre_shaken = VI+ 1990-01-01..2004-03-31; base_contam = VI+ 2004-04-01..2005-06-30 (jendela baseline 2005 +/- buffer);
    never_vi = tidak pernah VI+ 1990-2024.
(4) Kode jendela per gelombang (awal pencacahan: 2005 Mei, 2008 Mei, 2011 Apr, 2014 Apr, 2018 Mei, 2021 Jun, 2024 Mei;
    jendela ingatan = 12 bulan sebelumnya; buffer 30 hari): pasca bila awal episode + 30 hari < awal jendela;
    MISSING (menyilang) bila awal episode di [awal jendela - 30 hari, awal pencacahan); pra selain itu.
    k = indeks gelombang - indeks gelombang pasca pertama.
(5) Data bertumpuk: satu tumpukan per episode dengan >= 60 unit perlakuan dalam sampel utama. Sampel utama membuang
    Aceh (prov 11; tumpukan Aceh terpisah, baseline 2008, belum dibuat) dan unit base_contam.
    Dalam tumpukan e: treated = unit yang episode VI+ pertamanya e; felt = unit never_vi dengan kelas 1 pada e;
    control = unit never_vi dengan kelas 0 pada e di provinsi kolam. Kolam = provinsi yang memuat >= 20 unit treated
    atau >= 5% treated; FE waktu per unit = provinsi x gelombang bila porsi unit provinsi yang treated <= 30%, dan
    pulau x gelombang bila > 30% (provinsi jenuh: Sumbar 2009, DIY 2006, Bengkulu/Jambi 2007, NTB 2018); untuk
    provinsi jenuh kolam diperluas ke seluruh pulau. Unit-gelombang yang menyilang dibuang (missing).
Output: 4. cleandata/episode_map_a3.csv, unit_episode_mmi_a3.csv, unit_treat_a3.csv, stack_a3.dta
"""
import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = ROOT / "4. cleandata"

ENUM = {2005: "2005-05-01", 2008: "2008-05-01", 2011: "2011-04-01", 2014: "2014-04-01",
        2018: "2018-05-01", 2021: "2021-06-01", 2024: "2024-05-01"}
ENUM = {y: pd.Timestamp(v) for y, v in ENUM.items()}
WIN = {y: v - pd.DateOffset(months=12) for y, v in ENUM.items()}
WAVES = sorted(ENUM)
WIDX = {y: i for i, y in enumerate(WAVES)}            # 0..6
BUF = pd.Timedelta(days=30)
T_START = pd.Timestamp("2005-07-01")
PRE_END = pd.Timestamp("2004-03-31")
CONTAM = (pd.Timestamp("2004-04-01"), pd.Timestamp("2005-06-30"))
MIN_TREATED = 60
ISLAND = {**{p: 1 for p in ["11", "12", "13", "14", "15", "16", "17", "18", "19", "21"]},
          **{p: 2 for p in ["31", "32", "33", "34", "35", "36"]}, **{p: 3 for p in ["51", "52", "53"]},
          **{p: 4 for p in ["61", "62", "63", "64", "65"]}, **{p: 5 for p in ["71", "72", "73", "74", "75", "76"]},
          **{p: 6 for p in ["81", "82"]}, **{p: 7 for p in ["91", "92", "93", "94", "95", "96"]}}
ISLAND_NAME = {1: "Sumatra", 2: "Jawa", 3: "Bali-NT", 4: "Kalimantan", 5: "Sulawesi", 6: "Maluku", 7: "Papua"}

# ── panel dan unit ───────────────────────────────────────────────────────────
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
assert units.lon.notna().all()
log.info(f"unit panel: {len(units):,}")

# ── (1) episode ──────────────────────────────────────────────────────────────
m = pd.read_csv(CD / "mmi_event_native_a3.csv", dtype={"unit_id2005": str}).rename(columns={"unit_id2005": "unit"})
m = m[m.unit.isin(units.unit)].copy()
m["event_date"] = pd.to_datetime(m.event_date)
vi = m[m.mmi_mean_event >= 6].merge(units[["unit", "lon", "lat"]], on="unit")
ev = vi.groupby("event_id").agg(date=("event_date", "first"), n6=("unit", "nunique"),
                               lon=("lon", "mean"), lat=("lat", "mean")).reset_index().sort_values("date")
log.info(f"ShakeMap events with >= 1 unit VI+: {len(ev):,}")


def hav(lon1, lat1, lon2, lat2):
    p = np.pi / 180
    a = (np.sin((lat2 - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2)
    return 2 * 6371 * np.arcsin(np.sqrt(a))


eps = []   # dicts: id, start, end, lon, lat, events
for r in ev.itertuples(index=False):
    placed = False
    for e in eps:
        gap = (r.date - e["end"]).days
        dist = hav(r.lon, r.lat, e["lon"], e["lat"])
        # <= 60 hari dan <= 100 km; gempa pada hari yang sama/berurutan (rangkaian mainshock-aftershock) digabung sampai 400 km
        if gap <= 60 and (dist <= 100 or (gap <= 2 and dist <= 400)):
            e["events"].append(r.event_id); e["end"] = max(e["end"], r.date)
            k = len(e["events"]); e["lon"] = (e["lon"] * (k - 1) + r.lon) / k; e["lat"] = (e["lat"] * (k - 1) + r.lat) / k
            placed = True; break
    if not placed:
        eps.append({"id": len(eps) + 1, "start": r.date, "end": r.date, "lon": r.lon, "lat": r.lat, "events": [r.event_id]})
ep_of = {e_id: e["id"] for e in eps for e_id in e["events"]}
EP = pd.DataFrame([{"ep": e["id"], "start": e["start"], "end": e["end"], "lon": round(e["lon"], 3), "lat": round(e["lat"], 3),
                    "n_events": len(e["events"]), "events": ";".join(e["events"])} for e in eps])
log.info(f"episodes (60 days & 100 km): {len(EP):,}")

# unit x episode: MMI maksimum (semua gempa episode, termasuk yang < VI untuk unit itu)
m["ep"] = m.event_id.map(ep_of)
ue = m.dropna(subset=["ep"]).groupby(["unit", "ep"]).mmi_mean_event.max().reset_index().rename(columns={"mmi_mean_event": "mmi"})
ue["ep"] = ue.ep.astype(int)
ue["cls"] = np.select([ue.mmi >= 7, ue.mmi >= 6, ue.mmi >= 4], [3, 2, 1], 0)
ue = ue.merge(EP[["ep", "start"]], on="ep")
ue.to_csv(CD / "unit_episode_mmi_a3.csv", index=False)

# ── (3) perlakuan unit ───────────────────────────────────────────────────────
v = ue[ue.cls >= 2]
tr = units.copy()
tr["never_vi"] = (~tr.unit.isin(v.unit)).astype(int)
tr["pre_shaken"] = tr.unit.isin(v[v.start <= PRE_END].unit).astype(int)
tr["base_contam"] = tr.unit.isin(v[(v.start >= CONTAM[0]) & (v.start <= CONTAM[1])].unit).astype(int)
post = v[v.start >= T_START].sort_values(["unit", "start"])
first = post.groupby("unit").first().reset_index()[["unit", "ep", "start", "mmi", "cls"]]
first = first.rename(columns={"ep": "treat_ep", "start": "treat_date", "mmi": "mmi_first", "cls": "cls_first"})
first["n_ep_post"] = post.groupby("unit").ep.nunique().reindex(first.unit).values
tr = tr.merge(first, on="unit", how="left")
tr["treated"] = tr.treat_ep.notna().astype(int)
tr["main_sample"] = ((tr.prov2 != "11") & (tr.base_contam == 0)).astype(int)
log.info(f"treated (first VI+ episode >= {T_START.date()}): {tr.treated.sum():,}; pre_shaken {tr.pre_shaken.sum():,}; "
         f"base_contam {tr.base_contam.sum():,}; never_vi {tr.never_vi.sum():,}; main_sample {tr.main_sample.sum():,}")


# ── (4) kode jendela ─────────────────────────────────────────────────────────
def window_code(d):
    """d = tanggal awal episode -> (gelombang pasca pertama, dict gelombang -> 'post'/'pre'/'straddle')."""
    code, first_post = {}, None
    for y in WAVES:
        if d + BUF < WIN[y]:
            code[y] = "post"; first_post = first_post or y
        elif (WIN[y] - BUF) <= d < ENUM[y]:
            code[y] = "straddle"
        else:
            code[y] = "pre"
    return first_post, code


# ── peta desain dan tumpukan ─────────────────────────────────────────────────
# Pembanding bersih (Cengiz dkk. 2019): tidak terguncang VI+ sejak awal baseline sampai akhir pencacahan gelombang k = +2
# (atau gelombang terakhir yang ada), dan kelas 0 pada episode ini. Bila pembanding < max(300, 3 x treated) atau ada
# provinsi jenuh (> 30% unit treated), kolam dan FE waktu naik ke tingkat pulau.
NAMES = {"usp000ej1c": "Yogyakarta", "usp000f65w": "Sumatra Barat", "usp000fn2b": "Bengkulu", "official20070912111026830_34": "Bengkulu",
         "usp000gnur": "Gorontalo", "usp000h152": "Tasikmalaya", "usp000h237": "Padang", "us2000ggbs": "Lombok", "us1000h3rc": "Palu",
         "us70005lfd": "Ambon", "us7000ir9t": "Cianjur", "us7000j36j": "Maluku"}
MIN_CTRL_ABS, MIN_CTRL_MULT = 300, 3
ptot = units.groupby("prov2").size()
prov_of = tr.set_index("unit").prov2
rows, stacks = [], []
treated_by_ep = tr[(tr.treated == 1) & (tr.main_sample == 1)].groupby("treat_ep").size()
for e in EP.itertuples(index=False):
    nT = int(treated_by_ep.get(e.ep, 0))
    if nT < MIN_TREATED:
        continue
    T = tr[(tr.treat_ep == e.ep) & (tr.main_sample == 1)]
    first_post, code = window_code(e.start)
    straddle = [y for y, c in code.items() if c == "straddle"]
    pre_waves = [y for y, c in code.items() if c == "pre"]
    post_waves = [y for y, c in code.items() if c == "post"]
    k2 = post_waves[min(2, len(post_waves) - 1)]
    clean_until = ENUM[k2] + pd.DateOffset(months=2)
    contaminated = set(v[(v.start >= T_START) & (v.start <= clean_until)].unit)
    clean = set(tr[(tr.main_sample == 1) & (tr.treated == 0)].unit) | set(tr[(tr.main_sample == 1) & (tr.treated == 1)].unit)
    clean = {u for u in clean if u not in contaminated}
    cnt = T.groupby("prov2").size()
    share = (cnt / ptot.reindex(cnt.index)).fillna(0)
    saturated = set(share[share > 0.30].index)
    pool_prov = set(cnt[(cnt >= 20) | (cnt / nT >= 0.05)].index)
    ue_e = ue[ue.ep == e.ep].set_index("unit")
    cls_e = ue_e.cls

    def build(pool):
        pu = tr[(tr.unit.isin(clean)) & (tr.prov2.isin(pool))].unit
        c = cls_e.reindex(pu).fillna(0)
        return list(pu[c.values == 1]), list(pu[c.values == 0])

    felt, ctrl = build(pool_prov)
    fe_level = "prov"
    if saturated or len(ctrl) < max(MIN_CTRL_ABS, MIN_CTRL_MULT * nT):
        isl = {ISLAND[p] for p in pool_prov}
        pool_prov = {p for p, i in ISLAND.items() if i in isl and p in ptot.index and p != "11"}
        felt, ctrl = build(pool_prov)
        fe_level = "island"
    name = NAMES.get(e.events.split(";")[0], "ep" + str(e.ep))
    label = f"{name} {e.start.strftime('%Y-%m')}"
    rows.append({"ep": e.ep, "label": label, "start": e.start.date(), "end": e.end.date(), "n_events": e.n_events,
                 "main_event": e.events.split(";")[0], "n_treated": nT, "n_vii": int((T.cls_first == 3).sum()),
                 "n_felt": len(felt), "n_control": len(ctrl),
                 "prov_treated": ";".join(f"{p}:{n}({share[p]:.0%})" for p, n in cnt.sort_values(ascending=False).head(4).items()),
                 "pool_prov": ";".join(sorted(pool_prov)), "saturated_prov": ";".join(sorted(saturated)), "fe_level": fe_level,
                 "first_post": first_post, "k2_wave": k2, "clean_until": clean_until.date(),
                 "months_to_post": round((WIN[first_post] - e.start).days / 30.44, 1) if first_post else None,
                 "straddle": ";".join(map(str, straddle)), "n_pre_waves": len(pre_waves)})
    log.info(f"ep {e.ep} {label}: treated {nT} (VII+ {int((T.cls_first == 3).sum())}), felt {len(felt)}, control {len(ctrl)}, "
             f"pool {sorted(pool_prov)}, FE {fe_level}, first post {first_post}, clean until {clean_until.date()}, straddle {straddle}")
    members = pd.concat([pd.DataFrame({"unit": T.unit, "cls": T.cls_first.astype(int)}),
                         pd.DataFrame({"unit": felt, "cls": 1}), pd.DataFrame({"unit": ctrl, "cls": 0})], ignore_index=True)
    members["stack"] = e.ep
    members["mmi_e"] = members.unit.map(ue_e.mmi) if len(ue_e) else np.nan
    stacks.append((members, first_post, code, fe_level))

MAP = pd.DataFrame(rows)
MAP.to_csv(CD / "episode_map_a3.csv", index=False)
print(MAP.to_string(index=False))

# bangun panel bertumpuk
out = []
pcols = ["unit", "wave_num", "year_podes", "conflict_gate", "conflict_desa", "conflict_warga", "conflict_suku",
         "conflict_students", "conflict_vs_security", "conflict_vs_govt", "crime_theft", "crime_assault", "n_anggota", "n05", "never_split"]
P = pan[pcols].copy()
for members, first_post, code, fe_level in stacks:
    s = members.merge(P, on="unit", how="inner").merge(tr[["unit", "prov2", "kab4", "island", "pre_shaken"]], on="unit")
    s["wcode"] = s.year_podes.map(code)
    s = s[s.wcode != "straddle"].copy()                      # unit-gelombang menyilang: missing untuk semua kelas
    s["k"] = np.where(s.cls >= 1, s.year_podes.map(WIDX) - WIDX[first_post], np.nan)   # felt juga punya k (waktu episode)
    s["post"] = ((s.cls >= 2) & (s.k >= 0)).astype(int)
    s["post_felt"] = ((s.cls == 1) & (s.k >= 0)).astype(int)
    s["pool_g"] = s.island.astype(int) if fe_level == "island" else s.prov2.astype(int)
    out.append(s)
S = pd.concat(out, ignore_index=True)
S["treated"] = (S.cls >= 2).astype(int)
S["kab4"] = S.kab4.astype(str)
S["prov2"] = S.prov2.astype(str)
for c in ["stack", "cls", "post", "post_felt", "treated", "pre_shaken", "island", "pool_g"]:
    S[c] = S[c].astype("int32")
S = S.drop(columns=[c for c in S.columns if c.startswith("c_")] + ["wcode"])
log.info(f"stack rows: {len(S):,}; stacks: {S['stack'].nunique()}; units by class (2005 rows): "
         + str(S[S.year_podes == 2005].groupby("cls")["unit"].nunique().to_dict()))
S.to_stata(CD / "stack_a3.dta", write_index=False, version=118,
           variable_labels={"cls": "0 control (<IV) 1 felt (IV-V) 2 VI 3 VII+ (episode of the stack)",
                            "k": "waves since first clean post wave (treated and felt); missing for controls",
                            "pool_g": "FE group: prov2, or island where a province is >30% treated",
                            "mmi_e": "unit max polygon-mean MMI in the stack episode"})
tr.to_csv(CD / "unit_treat_a3.csv", index=False)
log.info("written: episode_map_a3.csv, unit_episode_mmi_a3.csv, unit_treat_a3.csv, stack_a3.dta")
