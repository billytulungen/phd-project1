# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01i_dua_versi_induk.py, diubah: path saja (masukan hulu proyek 13, 14, a3 dibaca dari arsip, lihat konstanta ARS; cw_util dari salinan lokal)
"""
01i_dua_versi_induk.py   (was 01h_dua_versi_induk.py until 6 Nov 2026; 01h is now the gap fill)
----------------------
Two crosswalk versions with the same schema, built from the existing stages (no graph is rebuilt). Units are the
01c units after the gap fill of 01h_isi_celah.py and the Kepmendagri-origin / weak-link refinement of
01h2_kemendagri_mutu.py (3. temp/cw/crosswalk_unit_isi2.parquet, column mutu); 01g's 2003 links are carried to the
new unit ids with 3. temp/cw/unit_map_isi2.parquet. Rows filled in 01h carry link = "isi:<sources>"
(or "gabung:<sources>" for the rows of a unit merged into another, "isi_sendiri05" for a PODES 2005 village left as
its own unit).
Papua: BPS (Statistik Potensi Desa Provinsi Papua 2005, Tabel 01 note) states that only 90.73% of the villages of
Papua were enumerated in PODES 2005. Decision of 6 Nov 2026 (Billy): villages of Papua that were not enumerated in
PODES 2005 are not used. Flag keluar_papua05 = 1 for every row with a Papua code (91-97) whose unit holds no PODES
2005 village with data, and for Papua rows without a unit; analysis samples use keluar_papua05 == 0.

  induk2005  parent = BPS 2005/2006 village lineage (the units of 01c, PODES 2005 = podes05_gab.dta).
             PODES 2003 villages are attached as a pre-period wave only when they reach exactly one unit
             (01g n_units == 1, or a single-unit Cassidy fill); a 2003 village whose territory split across several
             2005 units is kept with unit_id missing and link = "2003_ke_banyak_satuan".
  induk2003  parent = PODES 2003 village (enumerated Aug 2002), fixed 2002 borders. Units are the connected
             components of the bipartite graph {PODES 2003 villages} x {01c units}: 01c units fed by the same 2003
             village are merged, and 2003 villages feeding the same 01c unit share a unit (the analogue of Cassidy's
             aggregation to 1999 borders). 01c units reached by no 2003 village stay as units without a 2003 parent.

2003 links: 01g (crosswalk_unit_2000_2003.parquet, wave 2003; unit ids identical to the 5 Nov rebuild of 01c).
Fill: a 2003 village unlinked in 01g takes the 01c unit of the PODES 2005 village on the same row of Cassidy's
chain (reproduced in 14. gempa konflik/3. temp/cassidy_repro), only when all its rows point to one unit.
On villages linked by both, Cassidy and 01g agree on 99.6% (14. gempa konflik/quality_reports/qa/
crosswalk_eval_gab_2026-11-05/06_isi_2000_2003_cassidy.log). Fill rows carry link = "cassidy_2003"; drop them
for a version without the fill.

Input:  3. temp/cw/crosswalk_unit_isi.parquet, unit_map_isi.parquet (01h); 4. cleandata/crosswalk_unit_2000_2003.parquet,
        podes_keys.parquet (12. paper 1 baru);
        2. paper 1/00. input/PODES/PODES 2005/podes05_gab.dta (id only);
        14. gempa konflik/3. temp/cassidy_repro/cassidy_links_ids.dta and work/PODES/PODES 2003, 2005 village files
Output: 4. cleandata/crosswalk_induk2005.parquet/.dta, crosswalk_induk2003.parquet/.dta
        (versi, wave, field_year, code, name, unit_id, link, has_data, unit_has_parent_data, unit_has_05_data,
         keluar_papua05, n_parent_in_unit, n_wave_in_unit), quality_reports/qa/01i_dua_versi_qa.md,
        2. log/01i_dua_versi_induk.log
IDs and names only; no PODES content item is read.
"""
import logging
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01i_dua_versi_qa.md"
PODES = Path("/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES")
ARS = Path("/Users/billytulungen/PhD Project/2. paper 1/00. input/hulu_crosswalk_beku")  # 8 Nov 2026: salinan beku (SHA-256 identik) masukan hulu proyek 13, 14, Cassidy, a3; dulu dibaca dari arsip Drive
CAS = ARS / "14. gempa konflik/3. temp/cassidy_repro"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "01i_dua_versi_induk.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
WAVES = [2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024]
FIELD = {2003: 2002, 2005: 2005, 2008: 2008, 2011: 2011, 2014: 2014, 2018: 2018, 2021: 2021, 2024: 2024}
NIAS14 = {"1201", "1214", "1224", "1225", "1278"}


def code10(df: pd.DataFrame) -> pd.Series:
    """10-digit village code from Cassidy's work-file id columns."""
    parts = [pd.to_numeric(df[c], errors="coerce").astype("Int64").astype(str).str.zfill(n)
             for c, n in (("prov_id", 2), ("region_id", 2), ("kec_id", 3), ("desa_id", 3))]
    o = parts[0] + parts[1] + parts[2] + parts[3]
    return o.where(~o.str.contains("<NA>"))


# ---------------- inputs
TMP = PROJECT_ROOT / "3. temp" / "cw"
cu = pd.read_parquet(TMP / "crosswalk_unit_isi2.parquet", columns=["wave", "code", "name", "unit_id", "how", "isi", "mutu"])
umap = pd.read_parquet(TMP / "unit_map_isi2.parquet").set_index("unit_id_01c").unit_id
cu["how"] = np.where(cu.isi.str.startswith("gabung:"), cu.isi,
                     np.where(cu.isi.str.len().gt(0) & (cu.isi != "satuan_sendiri_2005"), "isi:" + cu.isi, cu.how))
cu = cu.drop(columns="isi")
keys = pd.read_parquet(CD / "podes_keys.parquet", columns=["wave", "code", "name", "no_data"])
x03 = pd.read_parquet(CD / "crosswalk_unit_2000_2003.parquet", columns=["wave", "code", "name", "unit_id", "how"])
x03 = x03[x03.wave == 2003].copy()
x03["unit_id"] = x03.unit_id.map(lambda u: umap.get(u, u) if isinstance(u, str) else u)
gab = set(pd.read_stata(PODES / "PODES 2005" / "podes05_gab.dta", columns=["id"], convert_categoricals=False).id)
assert set(cu.wave) == set(WAVES) - {2003}, "crosswalk_unit waves changed"
log.info(f"crosswalk_unit rows {len(cu):,}; 2003 link rows {len(x03):,} ({x03.code.nunique():,} villages)")

# data-bearing villages per wave: every PODES key except the Nias name-list rows of 2005 (no_data = 1);
# 2005 must also be in podes05_gab
data = {w: set(keys[(keys.wave == w) & (keys.no_data == 0)].code) for w in WAVES}
data[2005] &= gab
for w in WAVES:
    log.info(f"data villages {w}: {len(data[w]):,}")

# ---------------- 2003 -> 01c unit sets (01g), plus Cassidy fill
s03 = x03.dropna(subset=["unit_id"]).groupby("code").unit_id.agg(lambda s: frozenset(s))
names03 = keys[keys.wave == 2003].drop_duplicates("code").set_index("code").name
unl = sorted(set(names03.index) - set(s03.index))
cl = pd.read_stata(CAS / "cassidy_links_ids.dta", columns=["zz_rec_2002", "zz_rec_2005"],
                   convert_categoricals=False).dropna()
r03 = pd.read_stata(CAS / "work/PODES/PODES 2003/podes2003_village.dta",
                    columns=["prov_id", "region_id", "kec_id", "desa_id", "zz_rec_2002"], convert_categoricals=False)
r05 = pd.read_stata(CAS / "work/PODES/PODES 2005/podes2005_village.dta",
                    columns=["prov_id", "region_id", "kec_id", "desa_id", "zz_rec_2005"], convert_categoricals=False)
m03 = pd.Series(code10(r03).values, index=r03.zz_rec_2002.values)
m05 = pd.Series(code10(r05).values, index=r05.zz_rec_2005.values)
u05 = cu[(cu.wave == 2005) & cu.code.isin(gab)].dropna(subset=["unit_id"]).drop_duplicates("code").set_index("code").unit_id
t = pd.DataFrame({"c03": cl.zz_rec_2002.map(m03).values, "c05": cl.zz_rec_2005.map(m05).values}).dropna()
t["u"] = t.c05.map(u05)
cas = t.dropna(subset=["u"]).groupby("c03").u.agg(lambda s: frozenset(s))
both = [c for c in cas.index if c in s03.index and len(cas[c]) == 1]
agree = sum(next(iter(cas[c])) in s03[c] for c in both)
log.info(f"Cassidy vs 01g on 2003 villages linked by both (Cassidy single unit): {agree:,}/{len(both):,} "
         f"= {agree / len(both):.4f}")
fill = cas.reindex(unl).dropna()
fill = fill[fill.map(len) == 1]
log.info(f"2003 villages unlinked in 01g: {len(unl):,}; filled from Cassidy (single unit): {len(fill):,}")
link03 = pd.concat([s03, fill])
how03 = pd.Series("01g", index=s03.index)
how03 = pd.concat([how03, pd.Series("cassidy_2003", index=fill.index)])
# still unlinked: same code in PODES 2005 (with data and a unit) and a close name (rapidfuzz ratio >= 85)
sys.path.insert(0, str(PROJECT_ROOT / "1. dofiles/indonesia/01_crosswalk"))
from cw_util import norm_name  # noqa: E402
from rapidfuzz import fuzz  # noqa: E402
n05 = cu[(cu.wave == 2005) & cu.code.isin(data[2005]) & cu.unit_id.notna()].drop_duplicates("code").set_index("code")
rest = [c for c in unl if c not in fill.index and c in n05.index
        and fuzz.ratio(norm_name(names03.get(c)), norm_name(n05.name[c])) >= 85]
kn = pd.Series({c: frozenset([n05.unit_id[c]]) for c in rest}, dtype=object)
log.info(f"2003 villages still unlinked after the Cassidy fill: {len(unl) - len(fill):,}; linked by same code and "
         f"name in PODES 2005: {len(kn):,}")
link03 = pd.concat([link03, kn])
how03 = pd.concat([how03, pd.Series("kode_nama_2005", index=kn.index, dtype=object)])

# ---------------- version induk2005
rows5 = cu.assign(link=cu.how.where(cu.unit_id.notna(), "unmatched")).drop(columns="how")
r3 = names03.rename("name").reset_index().rename(columns={"index": "code"}).assign(wave=2003)
r3["units"] = r3.code.map(link03)
r3["unit_id"] = r3.units.map(lambda s: next(iter(s)) if isinstance(s, frozenset) and len(s) == 1 else None)
r3["link"] = r3.code.map(how03)
r3.loc[r3.units.map(lambda s: isinstance(s, frozenset) and len(s) > 1), "link"] = "2003_ke_banyak_satuan"
r3["link"] = r3.link.fillna("unmatched")
V5 = pd.concat([r3[["wave", "code", "name", "unit_id", "link"]], rows5], ignore_index=True)
V5["versi"] = "induk2005"
PARENT = {"induk2005": 2005, "induk2003": 2003}

# ---------------- version induk2003: components of 2003 villages x 01c units
par = {}


def find(x):
    """union-find root."""
    par.setdefault(x, x)
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        par[ra] = rb


for u in cu.unit_id.dropna().unique():
    find("U" + u)
for c in names03.index:
    find("D" + c)
for c, us in link03.items():
    for u in us:
        union("D" + c, "U" + u)
roots = sorted({find(k) for k in list(par)})
rid = {r: f"T{i:07d}" for i, r in enumerate(roots)}
comp_of_unit = {u: rid[find("U" + u)] for u in cu.unit_id.dropna().unique()}
r3b = r3[["wave", "code", "name", "link"]].copy()
r3b["unit_id"] = r3b.code.map(lambda c: rid[find("D" + c)])
r3b.loc[r3b.link == "2003_ke_banyak_satuan", "link"] = "01g"   # several 2005 units merged under one 2003 parent
rows3 = rows5.assign(unit_id=rows5.unit_id.map(comp_of_unit))
V3 = pd.concat([r3b[["wave", "code", "name", "unit_id", "link"]], rows3], ignore_index=True)
V3["versi"] = "induk2003"
log.info(f"induk2003 units: {len(roots):,} (from {len(comp_of_unit):,} 01c units and {len(names03):,} 2003 villages)")


# ---------------- common columns and QA
def finish(V: pd.DataFrame) -> pd.DataFrame:
    """add has_data, parent flags, unit sizes."""
    pw = PARENT[V.versi.iat[0]]
    V["field_year"] = V.wave.map(FIELD)
    V["has_data"] = [c in data[w] for w, c in zip(V.wave, V.code)]
    pu = set(V[(V.wave == pw) & V.has_data & V.unit_id.notna()].unit_id)
    V["unit_has_parent_data"] = V.unit_id.isin(pu)
    npar = V[(V.wave == pw) & V.unit_id.notna()].groupby("unit_id").code.nunique()
    V["n_parent_in_unit"] = V.unit_id.map(npar).fillna(0).astype(int)
    u05 = set(V[(V.wave == 2005) & V.has_data & V.unit_id.notna()].unit_id)
    V["unit_has_05_data"] = V.unit_id.isin(u05)
    V["keluar_papua05"] = (V.code.str[:2] >= "91") & ~V.unit_has_05_data
    V["n_wave_in_unit"] = V.groupby(["wave", "unit_id"]).code.transform("nunique").fillna(0).astype(int)
    V["mutu"] = V.mutu.fillna("") if "mutu" in V else ""
    return V[["versi", "wave", "field_year", "code", "name", "unit_id", "link", "mutu", "has_data",
              "unit_has_parent_data", "unit_has_05_data", "keluar_papua05", "n_parent_in_unit", "n_wave_in_unit"]]


out = {}
qa = [f"# QA 01i: dua versi crosswalk (induk 2003 dan induk 2005)", "", f"Dibuat {date.today()}. "
      f"Skrip `1. code/01_crosswalk/01i_dua_versi_induk.py`; satuan sesudah isi celah 01h "
      f"(`quality_reports/qa/01h_isi_celah_qa.md`).", "",
      "Semua angka di bawah tanpa baris keluar_papua05 = 1 (desa Papua yang satuannya tidak punya desa PODES 2005 "
      "berdata; BPS: hanya 90,73% desa Papua dicacah PODES 2005).", "",
      f"Tautan 2003: 01g, ditambah isian rantai Cassidy untuk {len(fill):,} desa yang tak tertaut di 01g "
      f"(kesepakatan Cassidy–01g pada desa yang ditautkan keduanya {agree / len(both):.1%}, n = {len(both):,}).", ""]
for V in (V5, V3):
    V = finish(V)
    v = V.versi.iat[0]
    pw = PARENT[v]
    out[v] = V
    VF = V
    kp = VF[VF.keluar_papua05 & VF.has_data].groupby("wave").size()
    log.info(f"{v}: keluar_papua05 data villages by wave {kp.to_dict()}")
    V = VF[~VF.keluar_papua05]
    units = V.unit_id.dropna().unique()
    pu = set(V[V.unit_has_parent_data].unit_id)
    par_v = V[(V.wave == pw) & V.has_data]
    waves_after = [w for w in WAVES if w > pw]
    full = set.intersection(*[set(V[(V.wave == w) & V.has_data & V.unit_id.notna()].unit_id) for w in waves_after])
    log.info(f"{v}: rows {len(V):,}; units {len(units):,}; with parent data {len(pu):,}")
    qa += [f"## Versi {v}", "", "Desa berdata yang dikeluarkan (keluar_papua05): "
           + ", ".join(f"{w} {n:,}" for w, n in kp.items()) + ".", "", f"Satuan: {len(units):,}; yang punya desa induk {pw} berdata: {len(pu):,}. "
           f"Desa induk {pw} berdata: {len(par_v):,}; masuk satuan: {par_v.unit_id.notna().mean():.2%} "
           f"(desa induk tanpa tautan menjadi satuan sendiri di versi induk2003); punya penerus berdata di "
           f"gelombang berikutnya ({waves_after[0]}): "
           f"{par_v.unit_id.isin(set(V[(V.wave == waves_after[0]) & V.has_data].unit_id.dropna())).mean():.2%}; "
           f"satuannya punya desa berdata di setiap gelombang sesudah {pw} sampai 2024: "
           f"{par_v.unit_id.isin(full).mean():.2%}. Desa induk berbagi satuan dengan desa induk lain: "
           f"{(par_v.n_parent_in_unit > 1).mean():.2%}.", "",
           "| Gelombang | Tahun lapangan | Desa berdata | Masuk satuan | Satuannya punya induk berdata | Tautan Cassidy |",
           "|---|---|---|---|---|---|"]
    for w in WAVES:
        s = V[(V.wave == w) & V.has_data]
        qa.append(f"| {w} | {FIELD[w]} | {len(s):,} | {s.unit_id.notna().mean():.2%} | "
                  f"{s.unit_has_parent_data.mean():.2%} | {(s.link == 'cassidy_2003').sum():,} |")
        log.info(f"  {v} {w}: data {len(s):,}; in unit {s.unit_id.notna().mean():.4f}; "
                 f"parent data {s.unit_has_parent_data.mean():.4f}")
    if v == "induk2005":
        s = V[V.wave == 2003]
        qa += ["", f"Desa 2003 yang tidak bisa ditempel karena menyebar ke lebih dari satu satuan 2005: "
               f"{(s.link == '2003_ke_banyak_satuan').sum():,}; tak tertaut: {(s.link == 'unmatched').sum():,}."]
    # Cassidy-style district merge rate: 2014 / 2024 villages whose unit has data in every wave from the parent on
    for end in (2014, 2024):
        ws = [w for w in WAVES if pw <= w <= end]
        ok = set.intersection(*[set(V[(V.wave == w) & V.has_data & V.unit_id.notna()].unit_id) for w in ws])
        e = V[(V.wave == end) & V.has_data].assign(m=lambda d: d.unit_id.isin(ok), k=lambda d: d.code.str[:4])
        for lab, q in (("semua kabupaten", e), ("tanpa Nias", e[~e.k.isin(NIAS14)])):
            g = q.groupby("k").m.mean()
            qa.append(f"- Merge rate gaya Cassidy, desa {end} berdata di semua gelombang {pw}–{end} ({lab}): "
                      f"rata-rata kabupaten {g.mean():.2%}, median {g.median():.2%}, kabupaten < 50% "
                      f"{(g < 0.5).mean():.2%}, tertimbang desa {q.m.mean():.2%}.")
            log.info(f"  {v} merge rate {pw}-{end} {lab}: mean {g.mean():.4f} median {g.median():.4f}")
    qa.append("")
    V = VF
    V.to_parquet(CD / f"crosswalk_{v}.parquet", index=False)
    S = V.copy()
    for c in ("has_data", "unit_has_parent_data", "unit_has_05_data", "keluar_papua05"):
        S[c] = S[c].astype("int8")
    S["unit_id"] = S.unit_id.fillna("")
    S["name"] = S.name.fillna("").astype(str).str.slice(0, 120)
    S.to_stata(CD / f"crosswalk_{v}.dta", write_index=False, version=118,
               variable_labels={"versi": "versi crosswalk", "wave": "gelombang PODES", "field_year": "tahun lapangan",
                                "code": "kode desa 10 digit gelombang itu", "unit_id": "satuan panel",
                                "link": "sumber tautan",
                                "mutu": "mutu tautan 2008-2024 (kuat/sedang/lemah), 01h2", "has_data": "desa punya rekaman PODES gelombang itu",
                                "unit_has_parent_data": "satuan punya desa induk berdata",
                                "unit_has_05_data": "satuan punya desa PODES 2005 berdata",
                                "keluar_papua05": "Papua, satuan tanpa desa PODES 2005 (tak dipakai)",
                                "n_parent_in_unit": "jumlah desa induk dalam satuan",
                                "n_wave_in_unit": "jumlah desa gelombang itu dalam satuan"})
    assert (CD / f"crosswalk_{v}.parquet").exists() and (CD / f"crosswalk_{v}.dta").exists()
QA.write_text("\n".join(qa))
log.info(f"QA: {QA}")
