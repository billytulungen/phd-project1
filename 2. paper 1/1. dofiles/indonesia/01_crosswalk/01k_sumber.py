# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01k_sumber.py, diubah: path saja
"""
01k_sumber.py
-------------
Loader of the six other village crosswalks used as votes in 01h_isi_celah.py (same code as there), for the audit
evidence of 01k. Returns X[source][wave] = Series(code -> lineage) and MEM[source][lineage] = [(wave, code), ...].
"""
from collections import defaultdict
from pathlib import Path

import pandas as pd


def _ser(df: pd.DataFrame, key: str, unit: str) -> pd.Series:
    return df.drop_duplicates(key).set_index(key)[unit].astype(str)


def _code10(df: pd.DataFrame) -> pd.Series:
    parts = [pd.to_numeric(df[c], errors="coerce").astype("Int64").astype(str).str.zfill(n)
             for c, n in (("prov_id", 2), ("region_id", 2), ("kec_id", 3), ("desa_id", 3))]
    o = parts[0] + parts[1] + parts[2] + parts[3]
    return o.where(~o.str.contains("<NA>"))


def load_sources(P14: Path, PP: Path, WAVES: list):
    X = {}
    pu = pd.read_parquet(P14 / "4. cleandata/03_crosswalk/panel_units.parquet", columns=["wave", "vid", "lineage_id"])
    X["P14"] = {w: _ser(pu[pu.wave == w], "vid", "lineage_id") for w in WAVES}
    lm = pd.read_parquet(P14 / "4. cleandata/04_geospasial/lineage_members_v1.parquet",
                         columns=["wave", "vid", "lineage_id"])
    X["P14v2"] = {w: _ser(lm[lm.wave == w], "vid", "lineage_id") for w in WAVES}
    li = pd.read_parquet(PP / "13. gempa konflik/4. cleandata/lineage.parquet",
                         columns=["year", "baris_dta", "kode_desa_wave", "lineage_id"]).sort_values("baris_dta")
    X["C13"] = {w: _ser(li[li.year == w], "kode_desa_wave", "lineage_id") for w in WAVES}
    tr = pd.read_csv(PP / "2. paper 1/4. cleandata/crosswalk_trace2005_a3.csv", dtype=str).dropna(subset=["unit_id2005"])
    X["A3"] = {w: _ser(tr[tr.wave == str(w)], "id_raw", "unit_id2005") for w in WAVES}
    ch = pd.read_csv(PP / "2. paper 1/4. cleandata/chain_crosswalk_to_2005.csv", dtype=str).dropna(
        subset=["id_parent_2005"])
    X["S1"] = {w: _ser(ch[ch.year_podes == str(w)], "wave_id", "id_parent_2005") for w in WAVES}
    WK = P14 / "3. temp/cassidy_repro/work/PODES"
    cl = pd.read_stata(P14 / "3. temp/cassidy_repro/cassidy_links_ids.dta",
                       columns=[f"zz_rec_{w}" for w in (2005, 2008, 2011, 2014)], convert_categoricals=False)
    crow = {}
    for w in (2005, 2008, 2011, 2014):
        d = pd.read_stata(WK / f"PODES {w}/podes{w}_village.dta",
                          columns=["prov_id", "region_id", "kec_id", "desa_id", f"zz_rec_{w}"],
                          convert_categoricals=False)
        rc = pd.Series(_code10(d).values, index=d[f"zz_rec_{w}"].values).dropna()
        rc = rc[~rc.index.duplicated()]
        t = cl[[f"zz_rec_{w}"]].dropna().reset_index()
        t["code"] = t[f"zz_rec_{w}"].map(rc)
        crow[w] = t.dropna(subset=["code"])[["index", "code"]]
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for w in crow:
        for _, g in crow[w].groupby("code")["index"]:
            for r in g.iloc[1:]:
                a, b = find(g.iat[0]), find(r)
                if a != b:
                    par[a] = b
    X["CAS"] = {w: (pd.Series(crow[w]["index"].map(lambda i: "C" + str(find(i))).values, index=crow[w].code.values)
                    .groupby(level=0).first() if w in crow else pd.Series(dtype=str)) for w in WAVES}
    MEM = {}
    for k, v in X.items():
        m = defaultdict(list)
        for w in WAVES:
            for c, lin in v[w].items():
                m[lin].append((w, c))
        MEM[k] = m
    return X, MEM
