"""
k01_konflik_bangun.py  (v2_fable; deviation D86b, logged in log_deviasi_v3.md before this code)
---------------------
DATA BUILD ONLY (gate G1). Builds conflict outcome panels from two newspaper-based event sources, each SOURCE
SEPARATELY (never pooled into one outcome):
  ACLED Indonesia 2015-01 .. 2025-09 (country == Indonesia)
  SNPK / NVMS (World Bank) 1997-01 .. 2014-12
NO EXPOSURE FILE IS OPENED. Nothing is merged, correlated, plotted or regressed against earthquake exposure.
Only outcome distributions without exposure are reported (CLAUDE.md section 2, G1).

Units: CAS26-R lineage units (unit_id) of d01_panel_satuan_v3 (70,126 units).

ACLED
  families (fields event_type, sub_event_type, inter1, inter2; notes NOT used):
    a_komunal    sub_event_type == "Mob violence" OR inter1/inter2 == "Identity militia"
    a2_kerusuhan event_type == "Riots" (Mob violence + Violent demonstration)
    b_kekerasan  event_type in {Battles, Violence against civilians, Explosions/Remote violence, Riots}
    c_protes     event_type == "Protests" (separate, non-violent family; includes Protest with intervention and
                 Excessive force against protesters, as ACLED classifies them)
  unit assignment: geo_precision 1 only, point in unit polygon (c11_units_peta_CAS26.gpkg); when polygons overlap,
    the smallest polygon wins; assert each event maps to <= 1 unit.
  precision 2-3: kecamatan (precision 1-2) and kabupaten (precision 1-3) files by point in HDX 2020 polygons.
  coverage: ACLED Indonesia coverage starts 1/2015 (official list, acled_cakupan_negara_2026-11-08.csv); the
    download ends 2025-10-07, so months 2015-01 .. 2025-09; units without a polygon are outside coverage (missing).

SNPK
  official categories (meta_tp_kek1_new, jenis_kek; names from SNPK_LUT_Table.xlsx), families:
    a_identitas  88884 Konflik Identitas
    a_komunal    88881 Sumber Daya + 88884 Identitas + 88885 Main Hakim Sendiri (definition of m01, 13 Nov)
    b_konflik    jenis_kek == 1 (all violent conflict)
    b_semua      all incidents (conflict, crime, domestic violence, violence during law enforcement)
    one count per official category; demonstrasi_kekerasan = form (ben_kek1/2) == 3 (SNPK holds no peaceful protest)
    impact: kil_total, inj_total, build_dmg_total summed for a_identitas, a_komunal, b_konflik
  location codes: BPS 2011 for all years (NVMS FAQ); fallback vintages 2014, 2008 via the Cassidy crosswalk.
  units: desa1 name matched exactly (normalised) to PODES village names inside the incident's kecamatan
    (tier 1) or, failing that, inside its kabupaten (tier 2), unique unit only; kecamatan and kabupaten panels
    use every incident with a valid code.
  coverage: NVMS_coverage.xlsx (province x year; Jabodetabek at kabupaten level before 2014), period ends 2014-12.

Outside coverage = missing (NaN), never zero. Column `cakupan` = 1 inside coverage.

Input : 00. input/acled/acled_indonesia_2015-01-01_2025-10-07_downloaded_2026-10-07.csv;
        00. input/acled_global/acled_cakupan_negara_2026-11-08.csv (coverage start only);
        00. input/snpk/IDN_*_SNPK_v01-ID_M/data/*.zip; 00. input/hdx_cod_ab/gdb (adm2, adm3);
        4. cleandata/{d01_panel_satuan_v3 (unit_id), c11_units_peta_CAS26.gpkg, crosswalk_cassidy_v3,
        c11_hdx_desa_satuan_CAS26 (unit -> HDX codes), p01_panel_seimbang_2005_2024 (unit_id),
        d21b_krb_satuan_v3.dta (unit_id, krb_high)}; ../4. cleandata/podes_keys.parquet (village names)
Output: 4. cleandata/k01_{acled,snpk}_satuan_{bulan,tahun}.parquet, k01_acled_{kecamatan,kabupaten}_{bulan,tahun},
        k01_snpk_{kecamatan,kabupaten}_{bulan,tahun}, k01_{acled,snpk}_kejadian_tautan.parquet,
        k01_satuan_wilayah.parquet; 5. output/tables/k01_*.csv; quality_reports/k01_konflik_qa.md;
        2. log/k01_konflik_bangun.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/k01_konflik_bangun.py"   (no randomness)
"""
from __future__ import annotations

import glob
import hashlib
import io
import logging
import re
import sys
import time
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import shapely

# ── paths ──────────────────────────────────────────────────────────────────────────────────────────────────────
V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
P1 = V2.parent
INP = P1 / "00. input"
CLEAN = V2 / "4. cleandata"
TAB = V2 / "5. output/tables"
QR = V2 / "quality_reports"
LOGF = V2 / "2. log/k01_konflik_bangun.log"
ACLED_CSV = INP / "acled/acled_indonesia_2015-01-01_2025-10-07_downloaded_2026-10-07.csv"
ACLED_CAK = INP / "acled_global/acled_cakupan_negara_2026-11-08.csv"
SNPK_ZIP = sorted(glob.glob(str(INP / "snpk/IDN_*_SNPK_v01-ID_M/data/*.zip")))
SNPK_COV_XLSX = INP / "snpk/IDN_2014_SNPK_v01-ID_M/dok/NVMS_coverage.xlsx"
HDX_GDB = INP / "hdx_cod_ab/gdb/idn_admin_boundaries.gdb"
UNITS_GPKG = CLEAN / "c11_units_peta_CAS26.gpkg"
CW = CLEAN / "crosswalk_cassidy_v3.parquet"
NAMES = P1 / "4. cleandata/podes_keys.parquet"
TAB.mkdir(parents=True, exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOGF, mode="w"), logging.StreamHandler(sys.stdout)], force=True)
log = logging.getLogger("k01")
log.info(f"# k01_konflik_bangun started {time.strftime('%Y-%m-%d %H:%M:%S')}  python {sys.version.split()[0]}  "
         f"pandas {pd.__version__}  numpy {np.__version__}  geopandas {gpd.__version__}  shapely {shapely.__version__}")
log.info("G1 data build: no exposure file is opened; outcomes are not paired with exposure.")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


for p in [ACLED_CSV, ACLED_CAK, CW, NAMES, UNITS_GPKG, CLEAN / "d01_panel_satuan_v3.parquet",
          CLEAN / "c11_hdx_desa_satuan_CAS26.parquet", CLEAN / "p01_panel_seimbang_2005_2024.parquet",
          CLEAN / "d21b_krb_satuan_v3.dta", SNPK_COV_XLSX] + [Path(z) for z in SNPK_ZIP]:
    log.info(f"input sha256 {sha(p)[:16]}  {p.relative_to(P1)}")

QA: list[str] = []      # markdown lines of the QA report


def md_table(df: pd.DataFrame, index: bool = True) -> str:
    d = df.reset_index() if index else df.copy()
    for c in d.columns:                                   # years without thousands separator
        if "tahun" in str(c) or str(c) == "prov":
            d[c] = d[c].astype(str)
    cols = [str(c) for c in d.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in d.itertuples(index=False):
        out.append("| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) else
                                      (f"{v:,.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else f"{v:,}"
                                       if isinstance(v, (int, np.integer)) else str(v)) for v in r) + " |")
    return "\n".join(out)


# ── unit universe and geography ───────────────────────────────────────────────────────────────────────────────
U = np.sort(pd.read_parquet(CLEAN / "d01_panel_satuan_v3.parquet", columns=["unit_id"]).unit_id.unique())
NU = len(U)
UIDX = pd.Series(np.arange(NU), index=U)
log.info(f"unit universe (d01_panel_satuan_v3): {NU:,}")

C = pd.read_parquet(CW, columns=["wave", "code", "unit_id"])
C["code"] = C.code.astype(str)
C["kec"], C["kab"], C["prov"] = C.code.str[:7], C.code.str[:4], C.code.str[:2]

# B11 unit set (balanced 2005-2024 units with krb_high == 1; same rule as p04); used for overlap counts only
B11 = pd.DataFrame({"unit_id": pd.read_parquet(CLEAN / "p01_panel_seimbang_2005_2024.parquet",
                                               columns=["unit_id"]).unit_id.unique()})
KRB = pd.read_stata(CLEAN / "d21b_krb_satuan_v3.dta", columns=["unit_id", "krb_high"])
B11 = set(B11.merge(KRB, on="unit_id", how="left").query("krb_high == 1").unit_id)
log.info(f"B11 units (balanced, krb_high = 1): {len(B11):,}")

# ── SNPK coverage rule (NVMS_coverage.xlsx; cross-checked with first incident month per province below) ─────────
SNPK_START = {61: 1997}
SNPK_START.update({p: 1998 for p in (11, 53, 62, 72, 81, 82, 91, 94)})
SNPK_START.update({p: 2005 for p in (12, 18, 31, 35, 52, 71, 73)})
SNPK_START.update({p: 2012 for p in (64, 65)})
JABODETABEK_KAB = {3201, 3216, 3271, 3275, 3276, 3603, 3671, 3674}   # Bogor, Bekasi, Kota Bogor, Kota Bekasi, Depok,
#                                                                       Tangerang, Kota Tangerang, Tangerang Selatan
SNPK_END = 2014


def snpk_start(kab: int) -> int:
    """First covered year of a 2011-code kabupaten (Jan of that year); 2014 for the provinces added in 2014."""
    prov = kab // 100
    if prov in (32, 36):
        return 2005 if kab in JABODETABEK_KAB else 2014
    return SNPK_START.get(prov, 2014)


# unit -> 2011-vintage codes (fallback 2014, 2008, 2005, 2018)
geo = None
for w in (2011, 2014, 2008, 2005, 2018):
    g = C[(C.wave == w) & C.unit_id.isin(U)]
    g = g[~g.unit_id.isin(geo.unit_id)] if geo is not None else g
    g = g.assign(vintage=w)
    geo = g if geo is None else pd.concat([geo, g])
log.info("unit geography vintage: " + str(geo.drop_duplicates("unit_id").vintage.value_counts().to_dict()))
geo["kabi"] = geo.kab.astype(int)
geo["start"] = geo.kabi.map(snpk_start)
W = geo.groupby("unit_id").agg(snpk_awal=("start", "max"), n_kab=("kab", "nunique"), n_kec=("kec", "nunique"),
                               geo_vintage=("vintage", "first"))
W["kab_modal"] = geo.groupby("unit_id").kab.agg(lambda s: s.value_counts().index[0])
W["kec_modal"] = geo.groupby("unit_id").kec.agg(lambda s: s.value_counts().index[0])
W["prov_modal"] = W.kab_modal.str[:2]
W = W.reindex(U)
log.info(f"units without any code: {int(W.snpk_awal.isna().sum())}; units spanning > 1 kabupaten: "
         f"{int((W.n_kab > 1).sum())}; > 1 kecamatan: {int((W.n_kec > 1).sum())}")

# HDX 2020 codes of each unit (area-modal), for ACLED kecamatan/kabupaten linking
H = pd.read_parquet(CLEAN / "c11_hdx_desa_satuan_CAS26.parquet",
                    columns=["unit_id", "adm3_pcode", "adm2_pcode", "area_km2"])
H = H[H.unit_id.isin(U)]
H3 = H.groupby(["unit_id", "adm3_pcode", "adm2_pcode"]).area_km2.sum().reset_index().sort_values(
    ["unit_id", "area_km2"], ascending=[True, False]).drop_duplicates("unit_id").set_index("unit_id")
W["adm3_hdx"] = H3.adm3_pcode.reindex(U)
W["adm2_hdx"] = H3.adm2_pcode.reindex(U)

# unit polygons
UP = gpd.read_file(UNITS_GPKG)[["unit_id", "area_km2", "geometry"]]
UP["geometry"] = shapely.force_2d(UP.geometry.values)
UP = UP[UP.unit_id.isin(U)].reset_index(drop=True)
W["acled_poligon"] = pd.Series(True, index=UP.unit_id).reindex(U).fillna(False).astype(bool)
log.info(f"units with a polygon: {int(W.acled_poligon.sum()):,} of {NU:,}")


# ── generic panel writers ─────────────────────────────────────────────────────────────────────────────────────
def write_monthly(path: Path, keyname: str, keys: np.ndarray, ev_key: np.ndarray, ev_ym: np.ndarray,
                  vals: pd.DataFrame, cover_first_ym: np.ndarray, ym0: int, ym1: int) -> None:
    """Rectangular key x month panel, written year by year. ym = 12*year + month-1.
    ev_key: index into keys (-1 = not assigned); vals: float columns per event; cover_first_ym: first covered ym per
    key (NaN = never). Cells outside coverage are NaN with cakupan = 0."""
    nk, cols = len(keys), list(vals.columns)
    V = vals.to_numpy(np.float64)
    ok = (ev_key >= 0) & (ev_ym >= ym0) & (ev_ym <= ym1)
    writer = None
    for y in range(ym0 // 12, ym1 // 12 + 1):
        m_lo, m_hi = max(ym0, 12 * y), min(ym1, 12 * y + 11)
        nm = m_hi - m_lo + 1
        A = np.zeros((nk * nm, len(cols)), np.float64)
        s = ok & (ev_ym >= m_lo) & (ev_ym <= m_hi)
        np.add.at(A, ev_key[s] * nm + (ev_ym[s] - m_lo), V[s])
        ymgrid = np.tile(np.arange(m_lo, m_hi + 1), nk)
        cov = np.repeat(cover_first_ym, nm) <= ymgrid          # NaN compares False
        uncovered_events = A[~cov].sum()
        if uncovered_events > 0:
            raise AssertionError(f"{path.name}: events assigned to uncovered cells in {y}")
        A[~cov] = np.nan
        df = pd.DataFrame(A.astype(np.float32), columns=cols)
        df.insert(0, "cakupan", cov.astype(np.int8))
        df.insert(0, "bulan", (ymgrid % 12 + 1).astype(np.int8))
        df.insert(0, "tahun", (ymgrid // 12).astype(np.int16))
        df.insert(0, keyname, np.repeat(keys, nm))
        t = pa.Table.from_pandas(df, preserve_index=False)
        if writer is None:
            writer = pq.ParquetWriter(path, t.schema, compression="zstd")
        writer.write_table(t)
    writer.close()
    log.info(f"wrote {path.name}: {nk:,} keys x {ym1 - ym0 + 1} months")


def yearly(keyname: str, keys: np.ndarray, ev_key: np.ndarray, ev_ym: np.ndarray, vals: pd.DataFrame,
           cover_first_ym: np.ndarray, ym0: int, ym1: int) -> pd.DataFrame:
    y0, y1 = ym0 // 12, ym1 // 12
    ny, nk = y1 - y0 + 1, len(keys)
    V = vals.to_numpy(np.float64)
    ok = (ev_key >= 0) & (ev_ym >= ym0) & (ev_ym <= ym1)
    A = np.zeros((nk * ny, V.shape[1]))
    np.add.at(A, ev_key[ok] * ny + (ev_ym[ok] // 12 - y0), V[ok])
    yrs = np.tile(np.arange(y0, y1 + 1), nk)
    first_m = np.maximum(12 * yrs, ym0)
    last_m = np.minimum(12 * yrs + 11, ym1)
    cov = np.repeat(cover_first_ym, ny) <= first_m            # coverage always starts in January
    assert A[~cov].sum() == 0
    A[~cov] = np.nan
    df = pd.DataFrame(A.astype(np.float32), columns=list(vals.columns))
    df.insert(0, "n_bulan", np.where(cov, last_m - first_m + 1, 0).astype(np.int8))
    df.insert(0, "cakupan", cov.astype(np.int8))
    df.insert(0, "tahun", yrs.astype(np.int16))
    df.insert(0, keyname, np.repeat(keys, ny))
    return df


def dist_by_year(df: pd.DataFrame, fams: list[str]) -> pd.DataFrame:
    """Outcome distribution by year inside coverage: events, share of key-years with >= 1, mean, max."""
    d = df[df.cakupan == 1]
    rows = []
    for y, g in d.groupby("tahun"):
        r = {"tahun": int(y), "n_kunci": len(g)}
        for f in fams:
            r[f"{f}_jumlah"] = int(g[f].sum())
            r[f"{f}_pangsa>=1"] = round(float((g[f] > 0).mean()), 5)
            r[f"{f}_maks"] = int(g[f].max())
        rows.append(r)
    return pd.DataFrame(rows).set_index("tahun")


# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# ACLED
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
log.info("── ACLED")
A = pd.read_csv(ACLED_CSV, low_memory=False)
n_read = len(A)
assert A.event_id_cnty.is_unique
cak = pd.read_csv(ACLED_CAK)
acled_start = cak.loc[cak.country == "Indonesia", "coverage_start"].iloc[0]
log.info(f"ACLED rows read {n_read:,}; official Indonesia coverage start (ACLED list) = {acled_start}")
cnt_country = A.country.value_counts()
A = A[A.country == "Indonesia"].copy()
A["date"] = pd.to_datetime(A.event_date)
A["ym"] = A.date.dt.year * 12 + A.date.dt.month - 1
AYM0, AYM1 = 2015 * 12 + 0, 2025 * 12 + 8                    # 2015-01 .. 2025-09
n_okt = int((A.ym > AYM1).sum())
assert (A.ym >= AYM0).all()
A = A[A.ym <= AYM1].copy()
log.info(f"kept Indonesia {len(A) + n_okt:,}; dropped other ({len(cnt_country) - 1} labels): "
         f"{int(cnt_country.drop('Indonesia').sum())}; Oct 2025 (partial month) dropped: {n_okt}")
actor_types = sorted(set(A.inter1.dropna()) | set(A.inter2.dropna()))
log.info(f"actor types present (inter1/inter2, current ACLED text scheme): {actor_types}")
idmil = (A.inter1 == "Identity militia") | (A.inter2 == "Identity militia")
A["a_komunal"] = ((A.sub_event_type == "Mob violence") | idmil).astype(int)
A["a2_kerusuhan"] = (A.event_type == "Riots").astype(int)
A["b_kekerasan"] = A.event_type.isin(["Battles", "Violence against civilians", "Explosions/Remote violence",
                                      "Riots"]).astype(int)
A["c_protes"] = (A.event_type == "Protests").astype(int)
A["tewas_a_komunal"] = A.fatalities * A.a_komunal
A["tewas_b_kekerasan"] = A.fatalities * A.b_kekerasan
AF = ["a_komunal", "a2_kerusuhan", "b_kekerasan", "c_protes"]
AV = AF + ["tewas_a_komunal", "tewas_b_kekerasan"]
amap = (A.groupby(["disorder_type", "event_type", "sub_event_type"])[AF].max()
        .assign(n=A.groupby(["disorder_type", "event_type", "sub_event_type"]).size()).reset_index())
amap.to_csv(TAB / "k01_acled_pemetaan.csv", index=False)
log.info(f"Identity militia events: {int(idmil.sum())}")

# point in unit polygon, all precisions (unit used only for precision 1)
pts = gpd.GeoDataFrame(A[["event_id_cnty"]].reset_index(drop=True),
                       geometry=gpd.points_from_xy(A.longitude, A.latitude), crs="EPSG:4326")
UP = UP.to_crs("EPSG:4326") if UP.crs is not None else UP.set_crs("EPSG:4326")
J = gpd.sjoin(pts, UP, how="left", predicate="intersects")
n_multi = int(J.dropna(subset=["unit_id"]).groupby("event_id_cnty").size().gt(1).sum())
J = J.sort_values(["event_id_cnty", "area_km2"]).drop_duplicates("event_id_cnty")
assert J.event_id_cnty.is_unique
A = A.merge(J[["event_id_cnty", "unit_id"]].rename(columns={"unit_id": "unit_pip"}), on="event_id_cnty",
            how="left", validate="1:1")
A["unit_id"] = np.where(A.geo_precision == 1, A.unit_pip, np.nan)
log.info(f"events in > 1 overlapping unit polygon (resolved to smallest): {n_multi}")
# DOUBLE-COUNT ASSERTION: each event_id maps to at most one unit
dc = A.dropna(subset=["unit_id"]).groupby("event_id_cnty").unit_id.nunique()
assert (dc <= 1).all() and A.event_id_cnty.is_unique
log.info(f"double-count assertion passed: {len(dc):,} assigned events, max units per event = {int(dc.max())}")

# HDX adm3 / adm2 point in polygon (kecamatan / kabupaten files)
for lev in ("admin3", "admin2"):
    code = "adm3_pcode" if lev == "admin3" else "adm2_pcode"
    P = gpd.read_file(HDX_GDB, layer=f"idn_{lev}", columns=[code])[[code, "geometry"]].to_crs("EPSG:4326")
    P["geometry"] = shapely.force_2d(P.geometry.values)
    JJ = gpd.sjoin(pts, P, how="left", predicate="intersects").drop_duplicates("event_id_cnty")
    A = A.merge(JJ[["event_id_cnty", code]], on="event_id_cnty", how="left", validate="1:1")
    if lev == "admin3":
        KEC3 = np.sort(P[code].unique())
    else:
        KAB2 = np.sort(P[code].unique())
A["adm3_pcode"] = np.where(A.geo_precision <= 2, A.adm3_pcode, None)

# counts table
prec = pd.crosstab(A.geo_precision, A.ym // 12, margins=True)
prec_share = A.geo_precision.value_counts(normalize=True).sort_index()
tprec = A.time_precision.value_counts().sort_index()
acc = pd.DataFrame({
    "dibaca": [n_read], "Indonesia": [len(A) + n_okt], "dalam periode 2015-01..2025-09": [len(A)],
    "presisi 1": [int((A.geo_precision == 1).sum())],
    "presisi 1 tertaut satuan": [int(A.unit_id.notna().sum())],
    "presisi 1 tak tertaut (di luar poligon)": [int(((A.geo_precision == 1) & A.unit_id.isna()).sum())],
    "presisi 1-2 tertaut kecamatan HDX": [int(A.adm3_pcode.notna().sum())],
    "presisi 1-3 tertaut kabupaten HDX": [int(A.adm2_pcode.notna().sum())]}).T.rename(columns={0: "n"})
log.info("ACLED accounting:\n" + acc.to_string())
unass = A[(A.geo_precision == 1) & A.unit_id.isna()]
log.info(f"precision-1 events outside every unit polygon: {len(unass)}; of which in an HDX kecamatan: "
         f"{int(unass.adm3_pcode.notna().sum())}")

# unit panels
akey = UIDX.reindex(A.unit_id).fillna(-1).to_numpy(int)
acov = np.where(W.acled_poligon.to_numpy(), AYM0, np.nan)
write_monthly(CLEAN / "k01_acled_satuan_bulan.parquet", "unit_id", U, akey, A.ym.to_numpy(), A[AV].astype(float),
              acov, AYM0, AYM1)
AT = yearly("unit_id", U, akey, A.ym.to_numpy(), A[AV].astype(float), acov, AYM0, AYM1)
AT.to_parquet(CLEAN / "k01_acled_satuan_tahun.parquet", index=False)
assert int(AT[AF].sum().sum()) == int(A.loc[akey >= 0, AF].sum().sum())
# kecamatan (precision 1-2) and kabupaten (precision 1-3) panels
k3 = pd.Series(np.arange(len(KEC3)), index=KEC3).reindex(A.adm3_pcode).fillna(-1).to_numpy(int)
write_monthly(CLEAN / "k01_acled_kecamatan_bulan.parquet", "adm3_pcode", KEC3, k3, A.ym.to_numpy(),
              A[AV].astype(float), np.full(len(KEC3), AYM0, float), AYM0, AYM1)
yearly("adm3_pcode", KEC3, k3, A.ym.to_numpy(), A[AV].astype(float), np.full(len(KEC3), AYM0, float), AYM0,
       AYM1).to_parquet(CLEAN / "k01_acled_kecamatan_tahun.parquet", index=False)
k2 = pd.Series(np.arange(len(KAB2)), index=KAB2).reindex(A.adm2_pcode).fillna(-1).to_numpy(int)
AVk = A[AV].astype(float)
for f in AF:
    AVk[f + "_p12"] = A[f] * (A.geo_precision <= 2)
write_monthly(CLEAN / "k01_acled_kabupaten_bulan.parquet", "adm2_pcode", KAB2, k2, A.ym.to_numpy(), AVk,
              np.full(len(KAB2), AYM0, float), AYM0, AYM1)
yearly("adm2_pcode", KAB2, k2, A.ym.to_numpy(), AVk, np.full(len(KAB2), AYM0, float), AYM0,
       AYM1).to_parquet(CLEAN / "k01_acled_kabupaten_tahun.parquet", index=False)
A["tahun"], A["bulan"] = A.date.dt.year, A.date.dt.month
A[["event_id_cnty", "tahun", "bulan", "geo_precision", "time_precision", "event_type", "sub_event_type", "inter1",
   "inter2", "fatalities", "admin1"] + AF + ["unit_id", "unit_pip", "adm3_pcode", "adm2_pcode"]].to_parquet(
    CLEAN / "k01_acled_kejadian_tautan.parquet", index=False)

adist = dist_by_year(AT, AF)
adist.to_csv(TAB / "k01_acled_sebaran_tahun.csv")
aprov = pd.crosstab(A.admin1, A.tahun)
aprov.to_csv(TAB / "k01_acled_provinsi_tahun.csv")
asrc = pd.crosstab(A.tahun, A.source_scale.fillna("(kosong)"))
mob_int = A[A.sub_event_type == "Mob violence"].interaction.value_counts().head(8)

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# SNPK
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
log.info("── SNPK")
COLS = ["idkejadian", "tahun", "bulan", "tanggal_kejadian", "kodebpsprop", "kodebpskab", "kodebpskec1", "desa1",
        "jenis_kek", "meta_tp_kek1_new", "tp_kek1_new", "ben_kek1", "ben_kek2", "kil_total", "inj_total",
        "build_dmg_total"]
parts, nread = [], {}
for z in SNPK_ZIP:
    zf = zipfile.ZipFile(z)
    nm = zf.namelist()[0]
    d = pd.read_stata(io.BytesIO(zf.read(nm)), convert_categoricals=False, columns=COLS)
    nread[nm] = len(d)
    parts.append(d)
S = pd.concat(parts, ignore_index=True)
del parts
log.info(f"SNPK incidents read: {len(S):,} from {len(SNPK_ZIP)} files")
assert S.idkejadian.is_unique
dt = pd.to_datetime(S.tanggal_kejadian, format="%d/%m/%Y")
assert ((dt.dt.year == S.tahun) & (dt.dt.month == S.bulan)).all()
S["tahun"], S["bulan"] = S.tahun.astype(int), S.bulan.astype(int)
S["ym"] = S.tahun * 12 + S.bulan - 1
SYM0, SYM1 = 1997 * 12, SNPK_END * 12 + 11
S["prov"], S["kabi"] = S.kodebpsprop.astype(int), S.kodebpskab.astype(int)
S["kec"] = np.where(S.kodebpskec1 > 0, S.kodebpskec1.astype(int).astype(str).str.zfill(7), None)
for c in ("kil_total", "inj_total", "build_dmg_total"):
    assert (S[c] >= 0).all()

META = {88881: "Konflik Sumber Daya", 88882: "Konflik Tata Kelola Pemerintah", 88883: "Konflik Pemilihan dan Jabatan",
        88884: "Konflik Identitas", 88885: "Konflik Main Hakim Sendiri", 88889: "Konflik Separatisme",
        88880: "Konflik Lainnya", 88886: "Kekerasan dalam Penegakan Hukum", 88887: "Kriminalitas", 88888: "KDRT"}
META_COL = {88881: "k_sumber_daya", 88882: "k_tata_kelola", 88883: "k_pemilihan_jabatan", 88884: "k_identitas",
            88885: "k_main_hakim_sendiri", 88889: "k_separatisme", 88880: "k_konflik_lainnya",
            88886: "penegakan_hukum", 88887: "kriminalitas", 88888: "kdrt"}
JENIS = {1: "Konflik", 2: "Kriminalitas", 3: "KDRT", 4: "Kekerasan dalam Penegakan Hukum"}
assert set(S.meta_tp_kek1_new.unique()) <= set(META)
smap = pd.crosstab([S.meta_tp_kek1_new.map(lambda x: f"{x} {META[x]}")], S.jenis_kek.map(lambda x: f"{x} {JENIS[x]}"))
S["a_identitas"] = (S.meta_tp_kek1_new == 88884).astype(int)
S["a_komunal"] = S.meta_tp_kek1_new.isin([88881, 88884, 88885]).astype(int)
S["b_konflik"] = (S.jenis_kek == 1).astype(int)
S["b_semua"] = 1
for k, c in META_COL.items():
    if c != "k_identitas":
        S[c] = (S.meta_tp_kek1_new == k).astype(int)
S["demonstrasi_kekerasan"] = ((S.ben_kek1 == 3) | (S.ben_kek2 == 3)).astype(int)
SF = ["a_identitas", "a_komunal", "b_konflik", "b_semua"]
SK = [c for c in META_COL.values() if c != "k_identitas"] + ["demonstrasi_kekerasan"]
SI = []
for f in ["a_identitas", "a_komunal", "b_konflik"]:
    for c, lab in (("kil_total", "tewas"), ("inj_total", "cedera"), ("build_dmg_total", "bangunan_rusak")):
        S[f"{lab}_{f}"] = S[c] * S[f]
        SI.append(f"{lab}_{f}")
SV = SF + SK + SI

# coverage of each incident (by its own province/kabupaten code)
S["kab_ok"] = S.kabi.between(1100, 9499)
S["awal"] = np.where(S.kab_ok, S.kabi.map(lambda k: snpk_start(k) if 1100 <= k <= 9499 else 9999),
                     S.prov.map(lambda p: SNPK_START.get(p, 2014) if p not in (32, 36) else 9999))
S["cakupan"] = (S.tahun >= S.awal).astype(int)
first_month = S.groupby("prov").ym.min()
cov_check = pd.DataFrame({"bulan_pertama_data": first_month.map(lambda m: f"{m // 12}-{m % 12 + 1:02d}"),
                          "tahun_awal_resmi": first_month.index.map(lambda p: SNPK_START.get(p, 2014)),
                          "kejadian_sebelum_cakupan": S[S.cakupan == 0].groupby("prov").size().reindex(
                              first_month.index).fillna(0).astype(int)})
log.info("SNPK coverage check (official start vs first month in data):\n" + cov_check.to_string())

# link codes to 2011 vintage (fallback 2014, 2008 via units)
cw11 = C[C.wave == 2011]
KEC11, KAB11 = set(cw11.kec), set(cw11.kab)
u2kec11 = cw11.groupby("unit_id").kec.agg(set)
u2kab11 = cw11.groupby("unit_id").kab.agg(set)


def translate(code: str, level: str) -> tuple[str | None, str]:
    base, u2 = (KEC11, u2kec11) if level == "kec" else (KAB11, u2kab11)
    if code in base:
        return code, "2011"
    for w in (2014, 2008):
        cw = C[C.wave == w]
        units = set(cw.loc[cw[level] == code, "unit_id"])
        if units:
            tgt = set().union(*[u2.get(u, set()) for u in units])
            return (next(iter(tgt)), str(w)) if len(tgt) == 1 else (None, f"{w} ambigu")
    return None, "tak ada"


kec_tr = {k: translate(k, "kec") for k in S.kec.dropna().unique()}
kab_tr = {k: translate(k, "kab") for k in S.kabi.astype(str).unique()}
S["kec2011"] = S.kec.map(lambda k: kec_tr[k][0] if isinstance(k, str) else None)
S["kec_vintage"] = S.kec.map(lambda k: kec_tr[k][1] if isinstance(k, str) else "kode 0")
S["kab2011"] = S.kabi.astype(str).map(lambda k: kab_tr[k][0])
S["kab_vintage"] = S.kabi.astype(str).map(lambda k: kab_tr[k][1])


# village names -> units (exact normalised name inside kecamatan, then inside kabupaten; unique unit only)
def norm(s) -> str:
    s = str(s).upper()
    s = re.sub(r"\b(DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMP|KP|NAGARI|GAMPONG|DUSUN|JORONG)\b\.?", " ", s)
    return re.sub(r"[^A-Z0-9]", "", s)


NMS = pd.read_parquet(NAMES, columns=["code", "name", "wave"])
NMS = NMS[NMS.wave.isin([2008, 2011, 2014])]
NMS["code"] = NMS.code.astype(str)
NMS = NMS.merge(C[["wave", "code", "unit_id", "kec", "kab"]], on=["wave", "code"], how="inner", validate="1:1")
NMS["nm"] = NMS.name.map(norm)
DK, DB = {}, {}
for w in (2011, 2014, 2008):
    g = NMS[NMS.wave == w]
    DK[w] = g.groupby(["kec", "nm"]).unit_id.agg(lambda x: frozenset(x)).to_dict()
    DB[w] = g.groupby(["kab", "nm"]).unit_id.agg(lambda x: frozenset(x)).to_dict()
S["nm"] = S.desa1.fillna("").map(norm)


def link_unit(kec, kab, nm):
    if not nm:
        return None, "tanpa nama desa"
    for tier, key, D in ((1, kec, DK), (2, kab, DB)):
        if not isinstance(key, str):
            continue
        for w in (2011, 2014, 2008):
            us = D[w].get((key, nm))
            if us:
                return (next(iter(us)), f"{tier}: {w}") if len(us) == 1 else (None, f"ambigu ({tier})")
    return None, "nama tak cocok"


res = [link_unit(k, str(b), n) for k, b, n in zip(S.kec, S.kabi, S.nm)]
S["unit_id"] = [r[0] for r in res]
S["tautan_desa"] = [r[1] for r in res]
S["tier"] = S.tautan_desa.str[0].where(S.tautan_desa.str[0].isin(["1", "2"]))
n_outside_universe = int((S.unit_id.notna() & ~S.unit_id.isin(U)).sum())
S.loc[S.unit_id.notna() & ~S.unit_id.isin(U), "tautan_desa"] = "satuan di luar semesta d01"
S.loc[~S.unit_id.isin(U), "unit_id"] = None
# event must lie in a unit-month that is covered (unit coverage uses all member kabupaten)
u_aw = W.snpk_awal.reindex(S.unit_id.fillna("__")).to_numpy()
bad = S.unit_id.notna().to_numpy() & ~(S.tahun.to_numpy() >= np.nan_to_num(u_aw, nan=9999))
S.loc[bad, "tautan_desa"] = "satuan belum dicakup tahun itu"
S.loc[bad, "unit_id"] = None
S.loc[S.cakupan == 0, "unit_id"] = None
dc = S.dropna(subset=["unit_id"]).groupby("idkejadian").unit_id.nunique()
assert (dc <= 1).all() and S.idkejadian.is_unique
log.info(f"SNPK double-count assertion passed: {len(dc):,} incidents linked to units, max units per incident 1")

# accounting
sacc = pd.DataFrame({
    "dibaca": [len(S)], "dalam cakupan resmi": [int(S.cakupan.sum())],
    "di luar cakupan (dibuang dari panel)": [int((S.cakupan == 0).sum())],
    "dalam cakupan, kode kecamatan ada": [int((S.cakupan.eq(1) & S.kec.notna()).sum())],
    "dalam cakupan, tertaut kecamatan 2011": [int((S.cakupan.eq(1) & S.kec2011.notna()).sum())],
    "dalam cakupan, tertaut kabupaten 2011": [int((S.cakupan.eq(1) & S.kab2011.notna()).sum())],
    "dalam cakupan, ada nama desa": [int((S.cakupan.eq(1) & S.nm.ne("")).sum())],
    "dalam cakupan, tertaut satuan (tier 1)": [int((S.unit_id.notna() & S.tier.eq("1")).sum())],
    "dalam cakupan, tertaut satuan (tier 2)": [int((S.unit_id.notna() & S.tier.eq("2")).sum())],
    "dalam cakupan, tertaut satuan (total)": [int(S.unit_id.notna().sum())]}).T.rename(columns={0: "n"})
log.info("SNPK accounting:\n" + sacc.to_string())
sc = S[S.cakupan == 1]
link_year = pd.DataFrame({
    "kejadian": sc.groupby("tahun").size(),
    "kode_kec_ada": sc.kec.notna().groupby(sc.tahun).mean().round(3),
    "tertaut_kec2011": sc.kec2011.notna().groupby(sc.tahun).mean().round(3),
    "tertaut_kab2011": sc.kab2011.notna().groupby(sc.tahun).mean().round(3),
    "nama_desa_ada": sc.nm.ne("").groupby(sc.tahun).mean().round(3),
    "tertaut_satuan": sc.unit_id.notna().groupby(sc.tahun).mean().round(3),
    "tertaut_satuan_dari_bernama": (sc.unit_id.notna().groupby(sc.tahun).sum()
                                    / sc.nm.ne("").groupby(sc.tahun).sum()).round(3)})
link_year.to_csv(TAB / "k01_snpk_tautan_tahun.csv")
link_fam = pd.DataFrame({f: [int(sc[f].sum()), round(float(sc.loc[sc[f] == 1, "kec2011"].notna().mean()), 3),
                             round(float(sc.loc[sc[f] == 1, "unit_id"].notna().mean()), 3)] for f in SF},
                        index=["kejadian dalam cakupan", "pangsa tertaut kecamatan", "pangsa tertaut satuan"]).T
tautan_desa = S[S.cakupan == 1].tautan_desa.value_counts()
vint = pd.concat({"kecamatan": S[S.cakupan == 1].kec_vintage.value_counts(),
                  "kabupaten": S[S.cakupan == 1].kab_vintage.value_counts()}, axis=1).fillna(0).astype(int)

# unit panels
skey = UIDX.reindex(S.unit_id).fillna(-1).to_numpy(int)
scov = np.where(W.snpk_awal.notna(), W.snpk_awal.fillna(9999).to_numpy() * 12, np.nan)
write_monthly(CLEAN / "k01_snpk_satuan_bulan.parquet", "unit_id", U, skey, S.ym.to_numpy(), S[SV].astype(float),
              scov, SYM0, SYM1)
ST = yearly("unit_id", U, skey, S.ym.to_numpy(), S[SV].astype(float), scov, SYM0, SYM1)
ST = ST.merge(pd.DataFrame({"unit_id": U, "seimbang_98": (W.snpk_awal <= 1998).to_numpy().astype(np.int8),
                            "seimbang_05": (W.snpk_awal <= 2005).to_numpy().astype(np.int8)}), on="unit_id")
ST.to_parquet(CLEAN / "k01_snpk_satuan_tahun.parquet", index=False)
assert int(ST[SF].sum().sum()) == int(S.loc[skey >= 0, SF].sum().sum())

# kecamatan and kabupaten panels (2011 codes)
KECS = np.sort(np.array(list(KEC11)))
KABS = np.sort(np.array(list(KAB11)))
kcov = np.array([snpk_start(int(k[:4])) * 12 for k in KECS], float)
bcov = np.array([snpk_start(int(k)) * 12 for k in KABS], float)
kk = pd.Series(np.arange(len(KECS)), index=KECS).reindex(S.kec2011.where(S.cakupan == 1)).fillna(-1).to_numpy(int)
kb = pd.Series(np.arange(len(KABS)), index=KABS).reindex(S.kab2011.where(S.cakupan == 1)).fillna(-1).to_numpy(int)
# incidents whose 2011 code falls in a kabupaten not covered that year (code mismatch): drop and count
for name, key, cov in (("kecamatan", kk, kcov), ("kabupaten", kb, bcov)):
    m = key >= 0
    bad = np.zeros(len(S), bool)
    bad[m] = S.ym.to_numpy()[m] < cov[key[m]]
    log.info(f"{name}: incidents in covered province but 2011 code in uncovered kabupaten-year: {int(bad.sum())}")
    key[bad] = -1
write_monthly(CLEAN / "k01_snpk_kecamatan_bulan.parquet", "kec2011", KECS, kk, S.ym.to_numpy(), S[SV].astype(float),
              kcov, SYM0, SYM1)
SKT = yearly("kec2011", KECS, kk, S.ym.to_numpy(), S[SV].astype(float), kcov, SYM0, SYM1)
SKT.to_parquet(CLEAN / "k01_snpk_kecamatan_tahun.parquet", index=False)
write_monthly(CLEAN / "k01_snpk_kabupaten_bulan.parquet", "kab2011", KABS, kb, S.ym.to_numpy(), S[SV].astype(float),
              bcov, SYM0, SYM1)
yearly("kab2011", KABS, kb, S.ym.to_numpy(), S[SV].astype(float), bcov, SYM0, SYM1).to_parquet(
    CLEAN / "k01_snpk_kabupaten_tahun.parquet", index=False)
S[["idkejadian", "tahun", "bulan", "prov", "kabi", "kec", "kec2011", "kab2011", "kec_vintage", "kab_vintage",
   "unit_id", "tautan_desa", "cakupan", "jenis_kek", "meta_tp_kek1_new"] + SF + SK
  + ["kil_total", "inj_total", "build_dmg_total"]].rename(columns={"kabi": "kab"}).to_parquet(
    CLEAN / "k01_snpk_kejadian_tautan.parquet", index=False)

sdist = dist_by_year(ST, SF)
sdist.to_csv(TAB / "k01_snpk_sebaran_tahun_satuan.csv")
skdist = dist_by_year(SKT, SF)
skdist.to_csv(TAB / "k01_snpk_sebaran_tahun_kecamatan.csv")
sprov = pd.crosstab(S.prov, S.tahun)
sprov_cov = pd.DataFrame({y: [("*" if y >= SNPK_START.get(p, 2014) else "") + f"{sprov.loc[p, y]:,}"
                              for p in sprov.index] for y in sprov.columns}, index=sprov.index)
for p in (32, 36):
    sprov_cov.loc[p] = [("J" if 2005 <= y < 2014 else "*" if y == 2014 else "") + f"{sprov.loc[p, y]:,}"
                        for y in sprov.columns]
sprov.to_csv(TAB / "k01_snpk_provinsi_tahun.csv")

# unit geography / coverage lookup
WL = W.reset_index().rename(columns={"index": "unit_id"})
WL["b11"] = WL.unit_id.isin(B11).astype(np.int8)
WL[["unit_id", "prov_modal", "kab_modal", "kec_modal", "n_kab", "n_kec", "geo_vintage", "snpk_awal", "adm3_hdx",
    "adm2_hdx", "acled_poligon", "b11"]].rename(columns={"prov_modal": "prov2011", "kab_modal": "kab2011",
                                                         "kec_modal": "kec2011"}).to_parquet(
    CLEAN / "k01_satuan_wilayah.parquet", index=False)

# overlap with B11 (counts of units only)
b = WL[WL.b11 == 1]
ov = pd.DataFrame({"satuan B11": [len(b)],
                   "ACLED: punya poligon (dicakup 2015-01..2025-09)": [int(b.acled_poligon.sum())],
                   "SNPK: dicakup sejak 1997 (Kalbar)": [int((b.snpk_awal <= 1997).sum())],
                   "SNPK: dicakup sejak 1998 (seimbang 1998-2014)": [int((b.snpk_awal <= 1998).sum())],
                   "SNPK: dicakup sejak 2005 (seimbang 2005-2014)": [int((b.snpk_awal <= 2005).sum())],
                   "SNPK: dicakup sejak 2012": [int((b.snpk_awal <= 2012).sum())],
                   "SNPK: dicakup 2014 saja atau lebih": [int((b.snpk_awal <= 2014).sum())],
                   "SNPK: tanpa kode wilayah": [int(b.snpk_awal.isna().sum())]}).T.rename(columns={0: "n"})
allu = pd.DataFrame({"semua satuan": [NU], "ACLED poligon": [int(WL.acled_poligon.sum())],
                     "SNPK sejak 1998": [int((WL.snpk_awal <= 1998).sum())],
                     "SNPK sejak 2005": [int((WL.snpk_awal <= 2005).sum())],
                     "SNPK sejak 2012": [int((WL.snpk_awal <= 2012).sum())],
                     "SNPK 2014": [int((WL.snpk_awal <= 2014).sum())]}).T.rename(columns={0: "n"})
log.info("B11 overlap:\n" + ov.to_string())

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# QA report
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
HOLDOUT = "\n".join([
    "## 0. Status holdout (diperiksa 21 Nov 2026 dari log deviasi, PAP, dan skrip; bukan dari ingatan)",
    "",
    "Kedua sumber SUDAH pernah dipasangkan dengan guncangan gempa, dan hasilnya sudah dilihat. Yang belum pernah "
    "adalah pemasangan dengan indeks paparan kumulatif (indeks promotor dan saudaranya, D56–D85) dan dengan panel "
    "satuan ACLED bulanan/tahunan yang dibangun di sini. Rinciannya:",
    "",
    "1. Proyek induk `2. paper 1` (8 Nov, `quality_reports/log_deviasi.md`, E27–E30, `g5_07_acled_indonesia.py`): "
    "ACLED Indonesia ditempatkan ke satuan desa (presisi 1–2) dan dipasangkan dengan episode gempa MMI ≥ VII vs "
    "IV–V, jendela ±24 bulan, 5 episode. Hasil terlihat: semua kejadian +0,15 pp [−0,98; 1,29], kekerasan "
    "kolektif +0,19, protes +0,26, pra-tren gagal (−1,22, p 0,001). Per episode: Lombok +2,98 pp, Palu −1,48 pp "
    "(dikutip di referee simulasi 8 Nov). E31–E34: ACLED global dipasangkan dengan desain grid global (termasuk "
    "sel Indonesia).",
    "2. Proyek induk (9 Nov, E61, `g5_17_validasi.py`): SNPK 2007–2014 (kecamatan × gelombang) dan ACLED "
    "(satuan × gelombang 2018–2024) dibandingkan dengan laporan perkelahian massal PODES. Tanpa paparan.",
    "3. v2_fable (13 Nov, `PAP_bulanan_v1.md`, `m01_panel_bulanan.py`, `m02_estimasi_bulanan.py`): SNPK (konflik "
    "jenis_kek 1; komunal 88881/88884/88885; 18 provinsi, gempa 2007–2012) dan ACLED (Political violence, "
    "gempa 2017–2023) pada kecamatan × bulan relatif, T = MMI kecamatan ≥ VI vs IV–V. Hasil per sumber terlihat "
    "(sesudah koreksi): SNPK +0,96 pp [−1,54; 3,46], 9 gempa; ACLED +0,48 pp [−0,33; 1,28], 8 gempa; sebelum "
    "koreksi gabungan +0,64 dan per sumber +0,71/+0,55. Tercatat juga di PAP_v4.md baris 21–22.",
    "4. v2_fable (15 Nov, PAP v4 §5, `d35_snpk_pelaporan_v4.py`): SNPK dipasangkan ke satuan CAS26-R dan "
    "gelombang PODES pada desain A1 (guncangan ≥ VI). Run pertama yang salah memperlihatkan τ_S +4,16 "
    "[−6,76; 15,07]; run koreksi gagal gerbang (4 gempa efektif), hanya hitungan dilaporkan.",
    "5. v2_fable (16 Nov, D32(g), `d49_validasi_snpk_v4.py`, Tabel A20 naskah v4): validasi butir PODES "
    "terhadap SNPK di kecamatan yang sama; tanpa paparan.",
    "6. `PAP_v5_draf_paparan_berulang.md` (17 Nov) mengusulkan ACLED sebagai holdout untuk paparan kumulatif; "
    "grep seluruh `v2_fable/1. dofiles` menemukan ACLED/SNPK hanya di m00, m01, m02, d35, d49, d50 — tidak di "
    "skrip indeks (p-series). Catatan memori menyebut juga penautan ACLED di proyek arsip lama (skrip "
    "`08_acled_event_join.py`, naskah wd lama); tidak diperiksa ulang di sini.",
    "",
    "Bacaan untuk PAP: tidak ada sumber yang segar terhadap 'guncangan gempa' secara umum. Keduanya segar hanya "
    "terhadap indeks paparan kumulatif dan terhadap spesifikasi satuan × waktu yang belum pernah dijalankan. "
    "Karena indeks berkorelasi 0,72 (dalam desa) dengan akumulasi ShakeMap (D84), hasil butir 1, 3, dan 4 "
    "informatif tentang arah yang mungkin dan wajib diungkap di PAP. Bagian SNPK yang benar-benar belum pernah "
    "disentuh adalah 1997 s.d. Maret 2004 (butir 3 memakai gempa 2007–2012 dengan jendela ±24 bulan, jadi bulan "
    "sejak 2005; butir 4 memakai jendela ingatan gelombang 2005–2014, yang untuk gelombang 2005 mulai April 2004): "
    "untuk bulan-bulan itu tidak ada pemasangan dengan paparan yang tercatat.",
])
amap_md = amap.copy()
amap_md.columns = ["disorder_type", "event_type", "sub_event_type", "a_komunal", "a2_kerusuhan", "b_kekerasan",
                   "c_protes", "n"]
QA += [f"# k01 QA: panel konflik ACLED dan SNPK per sumber (G1, tanpa paparan)",
       "",
       f"Dibangun {time.strftime('%Y-%m-%d %H:%M')} oleh `1. dofiles/k01_konflik_bangun.py` (log "
       "`2. log/k01_konflik_bangun.log`; deviasi D86b). Tidak ada berkas paparan yang dibuka, dan tidak ada luaran "
       "yang dipasangkan, dikorelasikan, digambar, atau diregresikan terhadap paparan. Isi laporan ini hanya sebaran "
       "luaran tanpa paparan (gerbang G1). ACLED dan SNPK tidak pernah digabung.",
       "",
       HOLDOUT,
       "",
       "## 1. ACLED",
       "",
       f"Cakupan resmi ACLED untuk Indonesia mulai {acled_start} (daftar cakupan negara ACLED, salinan lokal "
       "`acled_cakupan_negara_2026-11-08.csv`). Berkas unduhan berakhir 7 Oktober 2025, sehingga panel memakai "
       "2015-01 s.d. 2025-09; kejadian 1–7 Oktober 2025 dibuang. Tahun 2025 di panel tahunan hanya sembilan bulan "
       "(`n_bulan` = 9). Dokumentasi lokal tidak mencatat perubahan cakupan lain; jumlah kejadian per tahun dan "
       "skala sumber (di bawah) menunjukkan liputan yang naik tajam sejak 2018, yang harus dianggap perubahan "
       "pencatatan, bukan perubahan konflik.",
       "",
       f"Skema aktor di berkas ini adalah skema teks ACLED yang baru (bukan kode angka lama; kode lama 4 = "
       f"identity militia). Jenis aktor yang ada di inter1/inter2: {', '.join(actor_types)}. "
       f"**Identity militia tidak muncul sama sekali** ({int(idmil.sum())} kejadian), sehingga keluarga komunal "
       "praktis = sub_event_type Mob violence.",
       "",
       "### 1.1 Pemetaan keluarga (event_type × sub_event_type; notes tidak dipakai)",
       "",
       md_table(amap_md, index=False),
       "",
       "Keluarga: `a_komunal` = Mob violence atau Identity militia; `a2_kerusuhan` = semua Riots (Mob violence + "
       "Violent demonstration); `b_kekerasan` = Battles + Violence against civilians + Explosions/Remote violence + "
       "Riots; `c_protes` = Protests (termasuk Protest with intervention dan Excessive force against protesters). "
       "Strategic developments tidak masuk keluarga mana pun. `tewas_*` = jumlah fatalities ACLED per keluarga.",
       "",
       f"Interaksi pada Mob violence (8 terbanyak): " + "; ".join(f"{k} {v}" for k, v in mob_int.items()) + ".",
       "",
       "### 1.2 Kejadian dibaca, disimpan, ditautkan",
       "",
       f"Label country selain Indonesia yang dibuang: "
       + ", ".join(f"{k} {v}" for k, v in cnt_country.drop("Indonesia").items()) + ".",
       "",
       md_table(acc),
       "",
       f"Presisi lokasi (geo_precision) dalam periode: "
       + "; ".join(f"{int(k)} = {v:.1%}" for k, v in prec_share.items())
       + f". Presisi waktu (time_precision): " + "; ".join(f"{int(k)} = {v:,}" for k, v in tprec.items())
       + " (2 = minggu, 3 = bulan; bulan diambil dari event_date).",
       "",
       "Presisi 1 ditempatkan ke tepat satu satuan lewat titik-dalam-poligon (poligon terkecil bila tumpang "
       f"tindih; {n_multi} kejadian jatuh di > 1 poligon). Presisi 2 hanya ke kecamatan HDX 2020 "
       "(`k01_acled_kecamatan_*`, presisi 1–2), presisi 3 hanya ke kabupaten HDX 2020 (`k01_acled_kabupaten_*`, "
       "presisi 1–3; kolom `*_p12` = hanya presisi 1–2).",
       "",
       f"**Uji hitung ganda:** lulus. Setiap event_id_cnty unik dan tertaut ke paling banyak satu satuan "
       f"({int(A.unit_id.notna().sum()):,} kejadian tertaut satuan; maksimum satuan per "
       "kejadian = 1). Jumlah per keluarga di panel tahunan sama persis dengan jumlah kejadian tertaut.",
       "",
       "Kejadian per presisi dan tahun:",
       "",
       md_table(prec.rename(columns={"All": "total"})),
       "",
       "Skala sumber per tahun (dari kolom source_scale):",
       "",
       md_table(asrc),
       "",
       "### 1.3 Kejadian per provinsi (admin1) × tahun",
       "",
       md_table(aprov),
       "",
       "### 1.4 Sebaran luaran satuan × tahun (dalam cakupan; tanpa paparan)",
       "",
       f"Semesta {NU:,} satuan; {int(W.acled_poligon.sum()):,} punya poligon dan dicakup, "
       f"{NU - int(W.acled_poligon.sum())} tanpa poligon diberi kosong (cakupan = 0).",
       "",
       md_table(adist),
       "",
       "## 2. SNPK (NVMS)",
       "",
       "Kode lokasi: menurut FAQ NVMS, semua kejadian diberi kode BPS 2011 apa pun tahun kejadiannya (provinsi dan "
       "kabupaten mengikuti batas 2008; kecamatan dan desa tidak disesuaikan dengan pemekaran). Data mengonfirmasi: "
       "kode kecamatan cocok 99,5–100% dengan vintage 2011 untuk setiap tahun 1997–2014, sedangkan vintage 2005 "
       "hanya 82–95%. Karena itu vintage 2011 dipakai untuk semua tahun, bukan vintage terdekat tahun kejadian; "
       "kode yang tidak ada di 2011 (misalnya Kalimantan Utara 65xx, dipakai sejak 2012) diterjemahkan lewat "
       "vintage 2014 lalu 2008 bila satuannya menunjuk ke satu kode 2011.",
       "",
       "SNPK tidak memuat kode desa, hanya nama desa (desa1–3). Penautan ke satuan memakai desa1: nama yang "
       "dinormalkan (huruf besar, tanpa awalan desa/kelurahan/kampung/gampong/nagari, tanpa spasi dan tanda baca) "
       "harus cocok persis dengan nama desa PODES di kecamatan kejadian (tier 1; vintage 2011, lalu 2014, 2008) "
       "atau, bila tidak ada, di kabupatennya (tier 2), dan harus menunjuk ke satu satuan saja. Nama yang menunjuk "
       "ke > 1 satuan tidak ditautkan. Akibatnya panel satuan SNPK hanya memuat kejadian yang desanya disebut "
       "media dan namanya cocok; nol di panel satuan berarti tidak ada kejadian TERTAUT, bukan tidak ada kejadian. "
       "Panel kecamatan dan kabupaten memuat semua kejadian berkode.",
       "",
       "### 2.1 Kategori resmi (meta_tp_kek1_new × jenis_kek) dan keluarga",
       "",
       md_table(smap),
       "",
       "Keluarga: `a_identitas` = 88884 Konflik Identitas; `a_komunal` = 88881 Konflik Sumber Daya + 88884 Konflik "
       "Identitas + 88885 Konflik Main Hakim Sendiri (definisi m01, 13 Nov); `b_konflik` = jenis_kek 1 (semua "
       "konflik kekerasan, 88880–88885, 88889); `b_semua` = semua kejadian (konflik, kriminalitas, KDRT, "
       "kekerasan dalam penegakan hukum). Satu kolom per kategori resmi: `k_sumber_daya` (88881), `k_tata_kelola` "
       "(88882), `k_pemilihan_jabatan` (88883), `k_main_hakim_sendiri` (88885), `k_separatisme` (88889), "
       "`k_konflik_lainnya` (88880), `penegakan_hukum` (88886), `kriminalitas` (88887), `kdrt` (88888); 88884 = "
       "`a_identitas`. SNPK tidak mencatat protes damai, jadi keluarga (c) tidak ada; `demonstrasi_kekerasan` "
       "(bentuk kekerasan 3, demonstrasi yang disertai kekerasan) dicatat terpisah dan TIDAK setara dengan "
       "`c_protes` ACLED. Dampak: `tewas_*` (kil_total), `cedera_*` (inj_total), `bangunan_rusak_*` "
       "(build_dmg_total) untuk a_identitas, a_komunal, b_konflik.",
       "",
       "### 2.2 Cakupan provinsi × tahun",
       "",
       "Aturan cakupan (NVMS_coverage.xlsx): Kalimantan Barat sejak 1997; Aceh, Maluku, Maluku Utara, Papua, Papua "
       "Barat, Kalimantan Tengah, NTT, Sulawesi Tengah sejak 1998; Sumatera Utara, Lampung, NTB, Jawa Timur, "
       "Sulawesi Selatan, Sulawesi Utara, DKI Jakarta dan kabupaten/kota Jabodetabek di Jawa Barat (3201, 3216, "
       "3271, 3275, 3276) dan Banten (3603, 3671, 3674) sejak 2005; Kalimantan Timur dan Kalimantan Utara sejak "
       "2012; 16 provinsi lain (dan sisa Jawa Barat dan Banten) hanya 2014. Semua berakhir Desember 2014 (tabel "
       "resmi menyebut Jan–Mar 2015, tetapi berkas data berhenti di 2014). Bulan pertama data per provinsi cocok "
       "dengan tabel resmi kecuali beberapa kejadian lepas sebelum cakupan (kolom terakhir), yang dibuang dari "
       "panel:",
       "",
       md_table(cov_check),
       "",
       "Kejadian per provinsi (kode 2011) × tahun; * = dicakup, J = hanya kabupaten Jabodetabek dicakup:",
       "",
       md_table(sprov_cov),
       "",
       "Himpunan cakupan seimbang: `seimbang_98` = satuan yang dicakup seluruh 1998–2014 (9 provinsi); "
       "`seimbang_05` = dicakup seluruh 2005–2014 (9 + 6 provinsi + Jabodetabek). Satuan yang anggotanya tersebar "
       "di > 1 kabupaten dianggap dicakup sejak tahun terakhir di antara kabupaten anggotanya.",
       "",
       "### 2.3 Kejadian dibaca, disimpan, ditautkan",
       "",
       md_table(sacc),
       "",
       "Vintage kode yang dipakai (kejadian dalam cakupan):",
       "",
       md_table(vint),
       "",
       "Hasil penautan nama desa (kejadian dalam cakupan):",
       "",
       md_table(tautan_desa.rename("n").to_frame()),
       "",
       "Laju tautan per tahun (kejadian dalam cakupan):",
       "",
       md_table(link_year),
       "",
       "Laju tautan per keluarga:",
       "",
       md_table(link_fam),
       "",
       f"**Uji hitung ganda:** lulus. idkejadian unik ({len(S):,}); setiap kejadian tertaut ke paling banyak satu "
       "satuan, satu kecamatan, dan satu kabupaten. Jumlah per keluarga di panel tahunan satuan sama persis dengan "
       "jumlah kejadian tertaut.",
       "",
       "### 2.4 Sebaran luaran × tahun (dalam cakupan; tanpa paparan)",
       "",
       "Satuan (hanya kejadian bernama desa yang tertaut):",
       "",
       md_table(sdist),
       "",
       "Kecamatan 2011 (semua kejadian berkode kecamatan):",
       "",
       md_table(skdist),
       "",
       "## 3. Irisan dengan sampel B11 (jumlah satuan saja)",
       "",
       "B11 = satuan panel seimbang 2005–2024 dengan krb_high = 1 (aturan p04; 17.505 satuan; D83 memakai 17.333 "
       "di antaranya yang kovariatnya lengkap). Hanya jumlah satuan dalam cakupan; tidak ada luaran yang dilihat "
       "pada sampel ini.",
       "",
       md_table(ov),
       "",
       "Semua satuan:",
       "",
       md_table(allu),
       "",
       "## 4. Berkas",
       "",
       "Di `4. cleandata/`: `k01_acled_satuan_bulan`, `k01_acled_satuan_tahun`, `k01_acled_kecamatan_{bulan,tahun}` "
       "(adm3_pcode HDX 2020, presisi 1–2), `k01_acled_kabupaten_{bulan,tahun}` (adm2_pcode HDX 2020, presisi 1–3 "
       "plus kolom `_p12`), `k01_acled_kejadian_tautan`; `k01_snpk_satuan_bulan`, `k01_snpk_satuan_tahun` "
       "(dengan `seimbang_98`, `seimbang_05`), `k01_snpk_kecamatan_{bulan,tahun}` (kec2011), "
       "`k01_snpk_kabupaten_{bulan,tahun}` (kab2011), `k01_snpk_kejadian_tautan`; `k01_satuan_wilayah` (kode "
       "wilayah 2011 dan HDX tiap satuan, tahun awal cakupan SNPK, punya poligon, anggota B11). Semua panel "
       "berbentuk persegi: sel di luar cakupan bernilai kosong dengan `cakupan` = 0; di dalam cakupan, nol adalah "
       "nol. Tabel pendukung di `5. output/tables/k01_*.csv`.",
       ""]
(QR / "k01_konflik_qa.md").write_text("\n".join(QA))
log.info("wrote quality_reports/k01_konflik_qa.md")
log.info(f"# k01_konflik_bangun finished {time.strftime('%Y-%m-%d %H:%M:%S')}")
