"""
g1_02_paparan_global.py
-----------------------
Panel paparan global: sel PRIO-GRID 0,5 derajat x gempa, untuk semua gempa ComCat M>=5,5 (1989-2024) dengan MMI
maksimum >= 6 yang punya grid MMI. Hanya data paparan; TIDAK ada data konflik yang dibaca (G1, sebelum PAP).

Langkah:
  1. Katalog: semua gempa M>=5,5 ber-ShakeMap 1989-2024 (search/*.geojson): waktu, lokasi, kedalaman, magnitudo,
     MMI maksimum, alert PAGER.
  2. Urutan gempa (declustering) jendela Gardner & Knopoff (1974): dari gempa terbesar ke terkecil, gempa dalam
     jarak L(M) km dan selang waktu [-T(M), +T(M)] hari dari gempa utama yang belum masuk urutan lain menjadi satu
     urutan. L(M) = 10^(0,1238 M + 0,983); T(M) = 10^(0,032 M + 2,7389) bila M >= 6,5, selain itu
     10^(0,5409 M - 0,547). Jendela simetris (pragempa ikut) dicatat sebagai pilihan.
  3. Untuk setiap gempa dengan grid MMI: MMI dibaca ke piksel 2,5' (GHS-POP 2005 dan raster negara Natural Earth
     50m pada grid yang sama; simpul grid MMI terdekat). Per sel 0,5 (gid PRIO-GRID = baris*720 + kolom + 1 dari
     -90/-180): mmi_max, mmi_mean_land (rata-rata piksel daratan), mmi_popw (rata-rata berbobot penduduk),
     pop (penduduk piksel daratan dalam cakupan grid), pop_mmi7 (penduduk pada MMI >= 7), px_land, iso3 (negara
     dengan penduduk terbanyak di sel; bila nol penduduk, piksel terbanyak). Disimpan bila mmi_max >= 4.
  4. Era: sumber produk grid (atlas vs lainnya) dari nama berkas.

Input : 00. input/usgs_comcat_global_m55_1989_2024/{search, mmi_grid_medium, aux_ghspop, aux_naturalearth}
Output: 4. cleandata/global_gempa.parquet (satu baris per gempa)
        4. cleandata/global_paparan_sel_gempa.parquet (sel x gempa, mmi_max >= 4)
        quality_reports/qa/g1_02_paparan_global_qa.md; log 2. log/g1_02_paparan_global.log
"""
import gzip
import json
import logging
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
D = PROJECT_ROOT / "00. input" / "usgs_comcat_global_m55_1989_2024"
POP = D / "aux_ghspop" / "ghspop2005_sum_2p5min.tif"
CTRY = D / "aux_naturalearth" / "ne50_negara_2p5min.tif"
NE_ZIP = D / "aux_naturalearth" / "ne_50m_admin_0_countries.zip"
OUT = PROJECT_ROOT / "4. cleandata"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "g1_02_paparan_global_qa.md"
MMI_KEEP = 4.0
CELL = 0.5
OUTCOME_WORDS = ("ucdp", "ged", "acled", "conflict", "konflik")
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "g1_02_paparan_global.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g1_02")


def md(d: pd.DataFrame) -> str:
    """Plain markdown table (no tabulate dependency)."""
    d = d.reset_index()
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]]
                     + ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])


def catalog() -> pd.DataFrame:
    """All M>=5.5 events with ShakeMap, 1989-2024."""
    rows = []
    for f in sorted((D / "search").glob("*.geojson")):
        for e in json.load(open(f))["features"]:
            p = e["properties"]
            lon, lat, dep = e["geometry"]["coordinates"]
            rows.append(dict(id=e["id"], time=pd.to_datetime(p["time"], unit="ms", utc=True).tz_convert(None),
                             lon=lon, lat=lat, depth_km=dep, mag=p["mag"], mmi_cat=p.get("mmi"),
                             alert=p.get("alert"), place=p.get("place")))
    E = pd.DataFrame(rows).drop_duplicates("id").sort_values("time").reset_index(drop=True)
    assert E.time.dt.year.between(1989, 2024).all()
    return E


def gardner_knopoff(E: pd.DataFrame) -> pd.Series:
    """Sequence id per event (Gardner & Knopoff 1974 windows, symmetric in time)."""
    m = E.mag.to_numpy()
    L = 10 ** (0.1238 * m + 0.983)
    T = np.where(m >= 6.5, 10 ** (0.032 * m + 2.7389), 10 ** (0.5409 * m - 0.547))
    t = (E.time - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy() / 86400
    lat, lon = np.radians(E.lat.to_numpy()), np.radians(E.lon.to_numpy())
    seq = np.full(len(E), -1)
    for i in np.argsort(-m, kind="stable"):
        if seq[i] >= 0:
            continue
        dlat, dlon = lat - lat[i], lon - lon[i]
        a = np.sin(dlat / 2) ** 2 + np.cos(lat[i]) * np.cos(lat) * np.sin(dlon / 2) ** 2
        dist = 2 * 6371 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
        inwin = (dist <= L[i]) & (np.abs(t - t[i]) <= T[i]) & (seq < 0)
        seq[inwin] = i
    return pd.Series(seq, index=E.index)


def load_grid(path: Path):
    """MMI grid as (xs, ys, values[y, x]); covjson or grid.xml (gzipped)."""
    raw = gzip.decompress(path.read_bytes())
    if path.name.endswith("covjson.gz"):
        d = json.loads(raw)
        ax = d["domain"]["axes"]
        r = d["ranges"]["MMI"]
        v = np.array([np.nan if q is None else q for q in r["values"]], dtype=float).reshape(r["shape"])
        if r["axisNames"] == ["x", "y"]:
            v = v.T
        xs = np.linspace(ax["x"]["start"], ax["x"]["stop"], ax["x"]["num"])
        ys = np.linspace(ax["y"]["start"], ax["y"]["stop"], ax["y"]["num"])
        return xs, ys, v
    root = ET.fromstring(raw.decode("latin-1"))
    ns = {"s": root.tag.split("}")[0].strip("{")} if root.tag.startswith("{") else {}
    pre = "s:" if ns else ""
    spec = root.find(f"{pre}grid_specification", ns).attrib
    fields = {int(f.attrib["index"]): f.attrib["name"] for f in root.findall(f"{pre}grid_field", ns)}
    imm = [k for k, n in fields.items() if n.upper() == "MMI"][0] - 1
    data = np.array(root.find(f"{pre}grid_data", ns).text.split(), dtype=float).reshape(-1, len(fields))
    nlon, nlat = int(spec["nlon"]), int(spec["nlat"])
    v = data[:, imm].reshape(nlat, nlon)
    xs = np.linspace(float(spec["lon_min"]), float(spec["lon_max"]), nlon)
    ys = np.linspace(float(spec["lat_max"]), float(spec["lat_min"]), nlat)
    return xs, ys, v


def main() -> None:
    E = catalog()
    E["seq"] = gardner_knopoff(E)
    main_id = E.id.to_numpy()[E.seq.to_numpy()]
    E["seq_id"] = main_id
    E["is_main"] = E.id == E.seq_id
    log.info(f"catalog: {len(E):,} events M>=5.5 with ShakeMap; sequences {E.seq_id.nunique():,}; "
             f"events with catalog MMI>=6 {int((E.mmi_cat >= 6).sum()):,}, >=7 {int((E.mmi_cat >= 7).sum()):,}")

    files = {}
    for f in sorted((D / "mmi_grid_medium").glob("*.gz")):
        files.setdefault(f.name.split("__")[0], f)
    with rasterio.open(POP) as r:
        pop = r.read(1).astype("float64")
        gt = r.transform.to_gdal()
    pop[pop < 0] = 0
    with rasterio.open(CTRY) as r:
        cty = r.read(1).astype("int64")
    assert cty.shape == pop.shape, "population and country rasters differ"
    NY, NX = pop.shape
    RES = gt[1]
    ne = gpd.read_file(f"zip://{NE_ZIP}")[["NE_ID", "ADM0_A3"]]
    id2iso = dict(zip(ne.NE_ID.astype("int64"), ne.ADM0_A3))
    log.info(f"population raster {pop.shape}, resolution {RES * 60:.2f}'; total {pop.sum() / 1e9:.2f} bn")

    recs, ev_rows = [], []
    for k, (eid, f) in enumerate(files.items()):
        xs, ys, v = load_grid(f)
        dx = (xs[-1] - xs[0]) / (len(xs) - 1)
        dy = (ys[-1] - ys[0]) / (len(ys) - 1)
        xmin, xmax = min(xs[0], xs[-1]), max(xs[0], xs[-1])
        ymin, ymax = min(ys[0], ys[-1]), max(ys[0], ys[-1])
        c0, c1 = int(np.floor((xmin - gt[0]) / RES)), int(np.ceil((xmax - gt[0]) / RES))
        r0, r1 = max(int(np.floor((gt[3] - ymax) / RES)), 0), min(int(np.ceil((gt[3] - ymin) / RES)), NY)
        cols = np.arange(c0, c1)
        rws = np.arange(r0, r1)
        lonc = gt[0] + (cols + 0.5) * RES
        latc = gt[3] - (rws + 0.5) * RES
        ix = np.rint((lonc - xs[0]) / dx).astype(int)
        iy = np.rint((latc - ys[0]) / dy).astype(int)
        okx, oky = (ix >= 0) & (ix < len(xs)), (iy >= 0) & (iy < len(ys))
        cols, ix, lonc = cols[okx] % NX, ix[okx], lonc[okx]
        rws, iy, latc = rws[oky], iy[oky], latc[oky]
        M = np.nan_to_num(v[np.ix_(iy, ix)], nan=0.0)
        P = pop[np.ix_(rws, cols)]
        C = cty[np.ix_(rws, cols)]
        lon_w = ((lonc + 180) % 360) - 180
        G = (np.floor((latc[:, None] + 90) / CELL).astype(int) * 720
             + np.floor((lon_w[None, :] + 180) / CELL).astype(int) + 1)
        land = C > 0
        src = f.name.split("__")[1]
        ev_rows.append(dict(id=eid, grid_file=f.name, grid_source=src, grid_maxmmi=float(M.max()),
                            pop_mmi7_event=float(P[(M >= 7) & land].sum()), land_px_mmi6=int(((M >= 6) & land).sum())))
        sel = land & (M > 0)
        if not sel.any():
            continue
        df = pd.DataFrame(dict(gid=G[sel], m=M[sel], p=P[sel], c=C[sel]))
        df["mp"] = df.m * df.p
        df["p7"] = np.where(df.m >= 7, df.p, 0.0)
        g = df.groupby("gid").agg(mmi_max=("m", "max"), mmi_mean_land=("m", "mean"), pop=("p", "sum"),
                                  mp=("mp", "sum"), pop_mmi7=("p7", "sum"), px_land=("m", "size"))
        g = g[g.mmi_max >= MMI_KEEP]
        if g.empty:
            continue
        g["mmi_popw"] = np.where(g["pop"] > 0, g.mp / g["pop"].where(g["pop"] > 0, 1), np.nan)
        cp = df.groupby(["gid", "c"]).agg(p=("p", "sum"), n=("m", "size")).reset_index()
        cp = cp.sort_values(["gid", "p", "n"], ascending=[True, False, False]).drop_duplicates("gid")
        g = g.join(cp.set_index("gid").c.map(id2iso).rename("iso3"))
        g = g.drop(columns="mp").reset_index()
        g.insert(0, "id", eid)
        recs.append(g)
        if (k + 1) % 250 == 0:
            log.info(f"  {k + 1:,}/{len(files):,} grids")

    X = pd.concat(recs, ignore_index=True)
    EV = pd.DataFrame(ev_rows)
    E = E.merge(EV, on="id", how="left")
    E["has_grid"] = E.grid_file.notna()
    E["era"] = np.where(E.grid_source.eq("atlas"), "atlas", np.where(E.has_grid, "realtime", None))
    X = X.merge(E[["id", "time", "mag", "seq_id", "is_main", "era"]], on="id", how="left")
    X["band"] = pd.cut(X.mmi_max, [0, 6, 7, 99], right=False, labels=["IV-V", "VI", "VII+"])
    assert not any(w in c.lower() for c in list(X.columns) + list(E.columns) for w in OUTCOME_WORDS)
    assert X.duplicated(["id", "gid"]).sum() == 0

    OUT.mkdir(exist_ok=True)
    E.to_parquet(OUT / "global_gempa.parquet", index=False)
    X.to_parquet(OUT / "global_paparan_sel_gempa.parquet", index=False)
    log.info(f"Output: global_gempa.parquet {len(E):,} rows; global_paparan_sel_gempa.parquet {len(X):,} rows")

    g7 = E[E.grid_maxmmi >= 7]
    tab_band = X.groupby("band", observed=True).agg(cells=("gid", "size"), events=("id", "nunique"),
                                                    orang_gempa_juta=("pop", lambda s: s.sum() / 1e6)).round(1)
    tab_era = E[E.has_grid].groupby([E.time.dt.year.ge(2013).map({True: "2013-2024", False: "1989-2012"}), "era"]
                                   ).size().unstack(fill_value=0)
    lines = [
        "# QA g1_02_paparan_global", "",
        "Hanya paparan; tidak ada data konflik dibaca. Sumber: ComCat/ShakeMap (grid resolusi menengah), GHS-POP "
        "2005 dan Natural Earth 50m pada 2,5'. Sel PRIO-GRID 0,5 derajat.", "",
        f"- Gempa M>=5,5 ber-ShakeMap 1989-2024: {len(E):,}; urutan Gardner-Knopoff: {E.seq_id.nunique():,}.",
        f"- Gempa MMI katalog >= 6: {int((E.mmi_cat >= 6).sum()):,}; dengan grid terunduh: {int(E.has_grid.sum()):,}.",
        f"- Gempa dengan MMI grid >= 7: {len(g7):,} ({g7.seq_id.nunique():,} urutan).",
        f"- Baris sel x gempa (mmi_max >= 4, daratan): {len(X):,}; sel unik: {X.gid.nunique():,}.",
        f"- Sel x gempa tanpa iso3: {int(X.iso3.isna().sum()):,}; mmi_popw kosong (sel tanpa penduduk): "
        f"{int(X.mmi_popw.isna().sum()):,}.", "",
        "## Sel x gempa per pita (mmi_max)", "", md(tab_band), "",
        "## Era grid (gempa dengan grid)", "", md(tab_era), "",
        "Catatan: orang_gempa_juta menjumlahkan penduduk sel per gempa (orang yang terguncang beberapa kali terhitung berulang). Era dari sumber produk ShakeMap pilihan; Atlas 4.0 juga memproses ulang gempa sesudah 2013, jadi era menurut waktu (sebelum/sesudah 2013) dan menurut sumber dicatat terpisah. MMI grid maksimum (2,5') rata-rata 0,12 di bawah MMI katalog (persentil 90: 0,46).\n\nCatatan: mmi_max adalah maksimum piksel 2,5' di sel; mmi_mean_land dan mmi_popw tersedia supaya ringkasan "
        "sel dipilih di PAP. Pita memakai mmi_max sebagai bawaan sementara.", ""]
    QA.parent.mkdir(exist_ok=True)
    QA.write_text("\n".join(lines))
    log.info("\n".join(lines))


if __name__ == "__main__":
    main()
