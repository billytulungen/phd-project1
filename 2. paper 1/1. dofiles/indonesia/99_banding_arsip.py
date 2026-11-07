"""
99_banding_arsip.py
-------------------
Skrip baru (bukan pindahan). Membandingkan keluaran rantai Indonesia di folder ini dengan berkas padanannya di arsip
proyek 12 (hanya baca). Untuk tiap berkas: jumlah baris dan kolom, keunikan kunci, kesamaan isi sesudah diurutkan
menurut kunci (pandas `equals` per kolom, NaN = NaN), jumlah baris yang berbeda per kolom, selisih maksimum kolom
numerik, dan SHA-256 atas data terurut (CSV kanonik). Geometri gpkg dibandingkan sebagai WKB.

Keluaran hanya agregat (tanpa kode desa): quality_reports/qa/g1_indonesia_banding.csv dan ringkasan di layar.
Pemakaian: python3 -I 99_banding_arsip.py [nama_berkas ...]   (tanpa argumen = semua yang ada di daftar)
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NEW = Path("/Users/billytulungen/PhD Project/2. paper 1")
ARS = Path("/Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru")
OUT = NEW / "quality_reports" / "qa" / "g1_indonesia_banding.csv"

# (berkas relatif terhadap akar proyek, kunci)
DAFTAR = [
    ("3. temp/cw/nodes.parquet", ["node"]),
    ("3. temp/cw/edges.parquet", ["a", "b", "source"]),
    ("4. cleandata/podes_keys.parquet", ["wave", "code"]),
    ("3. temp/cw/wave_vintage_match.csv", None),
    ("3. temp/wref/induk_kemendagri_2022.parquet", None),
    ("4. cleandata/crosswalk_unit.parquet", ["wave", "code"]),
    ("4. cleandata/units.parquet", ["unit"]),
    ("3. temp/cw/node_unit.parquet", ["node"]),
    ("4. cleandata/podes_desa_gelombang.parquet", ["wave", "code"]),
    ("3. temp/cw/crosswalk_unit_isi.parquet", ["wave", "code"]),
    ("3. temp/cw/unit_map_isi.parquet", ["unit_id_01c"]),
    ("3. temp/cw/isi_celah_items.parquet", ["key"]),
    ("3. temp/cw/crosswalk_unit_isi2.parquet", ["wave", "code"]),
    ("3. temp/cw/unit_map_isi2.parquet", ["unit_id_01c"]),
    ("3. temp/cw/kemendagri_asal_2024.parquet", None),
    ("4. cleandata/crosswalk_unit_2000_2003.parquet", None),
    ("4. cleandata/podes_satuan_2000_2003.parquet", None),
    ("4. cleandata/crosswalk_induk2005.parquet", None),
    ("4. cleandata/crosswalk_induk2003.parquet", None),
    ("4. cleandata/crosswalk_induk2005.dta", None),
    ("4. cleandata/crosswalk_induk2003.dta", None),
    ("4. cleandata/crosswalk_unit_induk2005.parquet", ["wave", "code"]),
    ("4. cleandata/units_induk2005.parquet", ["unit_id"]),
    ("4. cleandata/podes_satuan_2000_2003_induk2005.parquet", None),
    ("4. cleandata/podes_desa_tambahan.parquet", ["wave", "code"]),
    ("4. cleandata/podes_satuan_gelombang.parquet", ["wave", "unit_id"]),
    ("4. cleandata/hdx_desa_satuan.parquet", None),
    ("4. cleandata/units_peta.gpkg", ["unit_id"]),
    ("4. cleandata/units_titik.parquet", ["unit_id"]),
    ("4. cleandata/mmi_satuan_gempa.parquet", ["event_id", "unit_id"]),
    ("4. cleandata/mmi_gempa_ringkas.parquet", ["event_id"]),
    ("4. cleandata/episode.parquet", None),
    ("4. cleandata/satuan_episode.parquet", None),
    ("4. cleandata/jadwal_pencacahan.csv", None),
    ("4. cleandata/satuan_gelombang_paparan.parquet", None),
]


def baca(p: Path) -> pd.DataFrame:
    if p.suffix == ".parquet":
        return pd.read_parquet(p)
    if p.suffix == ".csv":
        return pd.read_csv(p, dtype=str, keep_default_na=False)
    if p.suffix == ".dta":
        return pd.read_stata(p, convert_categoricals=False)
    if p.suffix == ".gpkg":
        import geopandas as gpd
        g = gpd.read_file(p)
        d = pd.DataFrame(g.drop(columns="geometry"))
        d["geometry_wkb"] = g.geometry.to_wkb(hex=True)
        return d
    raise ValueError(p)


def urut(d: pd.DataFrame, key) -> pd.DataFrame:
    cols = key if key else list(d.columns)
    try:
        return d.sort_values(cols, kind="mergesort", na_position="last").reset_index(drop=True)
    except TypeError:
        return d.astype(str).sort_values(cols, kind="mergesort").reset_index(drop=True)


def sha(d: pd.DataFrame) -> str:
    return hashlib.sha256(d.to_csv(index=False, float_format="%.10g").encode()).hexdigest()[:16]


def banding(rel: str, key) -> dict:
    a, b = NEW / rel, ARS / rel
    r = dict(berkas=rel, ada_baru=a.exists(), ada_arsip=b.exists())
    if not (a.exists() and b.exists()):
        return r
    A, B = baca(a), baca(b)
    r.update(baris_baru=len(A), baris_arsip=len(B), kolom_sama=list(A.columns) == list(B.columns))
    if key:
        r["kunci_unik_baru"] = not A.duplicated(key).any()
        r["kunci_unik_arsip"] = not B.duplicated(key).any()
    cols = [c for c in A.columns if c in B.columns]
    r["kolom_hanya_baru"] = ";".join(c for c in A.columns if c not in B.columns)
    r["kolom_hanya_arsip"] = ";".join(c for c in B.columns if c not in A.columns)
    A, B = urut(A[cols], key), urut(B[cols], key)
    r["sha_baru"], r["sha_arsip"] = sha(A), sha(B)
    if len(A) != len(B):
        if key:
            m = A[key].merge(B[key], how="outer", indicator=True)
            r["kunci_hanya_baru"] = int((m._merge == "left_only").sum())
            r["kunci_hanya_arsip"] = int((m._merge == "right_only").sum())
        r["identik"] = False
        return r
    beda, maxd = {}, 0.0
    for c in cols:
        x, y = A[c], B[c]
        if x.equals(y):
            continue
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            xv, yv = x.astype("float64").values, y.astype("float64").values
            ne = ~((xv == yv) | (np.isnan(xv) & np.isnan(yv)))
            if ne.any():
                beda[c] = int(ne.sum())
                with np.errstate(invalid="ignore"):
                    dd = np.nanmax(np.abs(xv - yv)[ne]) if np.isfinite(np.abs(xv - yv)[ne]).any() else np.nan
                maxd = max(maxd, float(dd)) if np.isfinite(dd) else maxd
        else:
            xs, ys = x.astype(str).values, y.astype(str).values
            ne = xs != ys
            if ne.any():
                beda[c] = int(ne.sum())
    r["identik"] = not beda
    r["kolom_beda"] = ";".join(f"{k}:{v}" for k, v in beda.items())
    r["selisih_maks_num"] = maxd
    return r


def main() -> None:
    pilih = set(sys.argv[1:])
    rows = []
    for rel, key in DAFTAR:
        if pilih and Path(rel).name not in pilih:
            continue
        r = banding(rel, key)
        rows.append(r)
        print({k: v for k, v in r.items() if k not in ("sha_baru", "sha_arsip")}, flush=True)
    R = pd.DataFrame(rows)
    if OUT.exists() and pilih:
        old = pd.read_csv(OUT)
        R = pd.concat([old[~old.berkas.isin(R.berkas)], R], ignore_index=True)
        R["_o"] = R.berkas.map({rel: i for i, (rel, _) in enumerate(DAFTAR)})
        R = R.sort_values("_o").drop(columns="_o")
    R.to_csv(OUT, index=False)
    print(f"ditulis {OUT}")


if __name__ == "__main__":
    main()
