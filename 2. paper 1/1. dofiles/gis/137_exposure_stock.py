"""
137_exposure_stock.py
---------------------
Stok paparan gempa per desa x gelombang PODES (masukan promotor, 2026-09-27):
ukuran kontinu gaya "market access" dengan dimensi waktu, menangkap margin
intensif dan akumulasi beberapa gempa.

  Rumus promotor : G^R_it = sum_k exp(-theta * a_kt) * M_k / d_ik^2
  Versi MMI      : G^M_it = sum_k exp(-theta * a_kt) * max(0, MMI_ik - 4)

a_kt = umur gempa k (tahun) pada pencacahan Mei tahun t, 0 < a <= m.
d_ik = jarak hiposentral (km) dari centroid desa ke gempa.
Waktu paruh h = 3, 6, 9 tahun (theta = ln 2 / h); jendela m = 10 tahun dan
seluruh katalog sejak 1990 (m = 99).

Input:  00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv (katalog USGS)
        3. temp/mmi_event_native_b2005.csv (MMI ShakeMap per gempa per desa)
        3. temp/village_centroids_p2005.csv (id_parent_2005, lon, lat)
Output: 3. temp/exposure_stock_p2005.csv
        (id_parent_2005, year_podes, gR_h{3,6,9}_m{10,99}, gM_h{3,6,9}_m{10,99})

Notes:
  - Katalog dibatasi M >= 5 (kira-kira batas kelengkapan katalog USGS untuk
    Indonesia sepanjang periode); magnitudo apa adanya (mb/Mw campuran).
  - Jarak hiposentral mencegah pembagian dengan nol saat desa tepat di atas
    episentrum; M/d^2 bukan ukuran energi karena magnitudo logaritmik.
  - Gelombang 2027 ikut dihitung agar uji lead untuk gelombang 2024 mungkin;
    katalog berhenti 2024-12-31 sehingga nilainya tidak lengkap (dibuang di Stata).
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CATALOG = PROJECT_ROOT / "00. rawdata" / "Earthquake" / "usgs_earthquakes_indonesia.csv"
MMI_EVENTS = PROJECT_ROOT / "3. temp" / "mmi_event_native_b2005.csv"
CENTROIDS = PROJECT_ROOT / "3. temp" / "village_centroids_p2005.csv"
OUT = PROJECT_ROOT / "3. temp" / "exposure_stock_p2005.csv"

WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024, 2027]
HALF_LIVES = [3, 6, 9]
WINDOWS = [10, 99]
MIN_MAG = 5.0
MMI_FLOOR = 4.0
EARTH_R = 6371.0
MAX_MISSING_CENTROID = 0.05


def enum_date(year: int) -> pd.Timestamp:
    """Tanggal pencacahan PODES: 1 Mei tahun gelombang."""
    return pd.Timestamp(year=year, month=5, day=1)


def haversine_km(lat1: float, lon1: float, lat2: np.ndarray, lon2: np.ndarray) -> np.ndarray:
    """Jarak lingkaran besar (km) dari satu titik ke banyak titik."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * EARTH_R * np.arcsin(np.sqrt(a))


def weights(age: np.ndarray, h: float, m: float) -> np.ndarray:
    """Bobot diskonto exp(-theta a) untuk 0 < a <= m, nol di luar jendela."""
    theta = np.log(2) / h
    w = np.exp(-theta * age)
    return np.where((age > 0) & (age <= m), w, 0.0)


def main() -> None:
    log.info(f"Python: {sys.version.split()[0]}")
    cen = pd.read_csv(CENTROIDS, dtype={"id_parent_2005": str})
    assert cen["id_parent_2005"].is_unique, "centroid ganda"
    assert cen[["lon", "lat"]].notna().all().all(), "centroid kosong"
    log.info(f"centroid desa: {len(cen):,}")
    lat = cen["lat"].to_numpy()
    lon = cen["lon"].to_numpy()

    # ── rumus promotor: katalog USGS ────────────────────────────────────────
    cat = pd.read_csv(CATALOG, usecols=["time", "latitude", "longitude", "depth", "mag", "type"])
    cat = cat[(cat["type"] == "earthquake") & (cat["mag"] >= MIN_MAG)].copy()
    cat["date"] = pd.to_datetime(cat["time"].str[:10])
    cat["depth"] = cat["depth"].fillna(cat["depth"].median()).clip(lower=0)
    assert len(cat) > 0, "katalog kosong"
    log.info(f"gempa M>={MIN_MAG}: {len(cat):,} ({cat['date'].min().date()} s.d. {cat['date'].max().date()})")

    out = {}
    for h in HALF_LIVES:
        for m in WINDOWS:
            out[f"gR_h{h}_m{m}"] = np.zeros((len(cen), len(WAVES)))
    ages = np.array([[(enum_date(w) - d).days / 365.25 for w in WAVES] for d in cat["date"]])
    ev_arr = cat[["latitude", "longitude", "depth", "mag"]].to_numpy()
    chunk = 400
    for s in range(0, len(cat), chunk):
        e = ev_arr[s:s + chunk]
        # matriks kontribusi desa x gempa: M_k / d_ik^2 (jarak hiposentral)
        p1, p2 = np.radians(lat)[:, None], np.radians(e[:, 0])[None, :]
        dl = np.radians(e[:, 1])[None, :] - np.radians(lon)[:, None]
        a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
        d_epi = 2 * EARTH_R * np.arcsin(np.sqrt(a))
        contrib = e[:, 3][None, :] / (d_epi ** 2 + e[:, 2][None, :] ** 2)
        for h in HALF_LIVES:
            for m in WINDOWS:
                out[f"gR_h{h}_m{m}"] += contrib @ weights(ages[s:s + chunk], h, m)
        log.info(f"  {min(s + chunk, len(cat)):,}/{len(cat):,} gempa katalog diproses")

    # ── versi MMI: ShakeMap per gempa per desa ──────────────────────────────
    ev = pd.read_csv(MMI_EVENTS, dtype={"id_parent_2005": str}, parse_dates=["event_date"])
    assert len(ev) > 0, "berkas MMI kosong"
    ev = ev[ev["mmi_mean_event"] > MMI_FLOOR].copy()
    ev["excess"] = ev["mmi_mean_event"] - MMI_FLOOR
    log.info(f"pasangan desa-gempa MMI > IV: {len(ev):,}; desa {ev['id_parent_2005'].nunique():,}")
    idx = pd.Series(np.arange(len(cen)), index=cen["id_parent_2005"])
    miss = ~ev["id_parent_2005"].isin(idx.index)
    log.info(f"pasangan tanpa centroid: {miss.sum():,} ({miss.mean():.2%})")
    assert miss.mean() < MAX_MISSING_CENTROID, "terlalu banyak desa MMI tanpa centroid"
    ev = ev[~miss]
    rows = idx[ev["id_parent_2005"]].to_numpy()
    for j, w in enumerate(WAVES):
        age = ((enum_date(w) - ev["event_date"]).dt.days / 365.25).to_numpy()
        for h in HALF_LIVES:
            for m in WINDOWS:
                key = f"gM_h{h}_m{m}"
                if key not in out:
                    out[key] = np.zeros((len(cen), len(WAVES)))
                out[key][:, j] = np.bincount(rows, weights=ev["excess"].to_numpy() * weights(age, h, m),
                                             minlength=len(cen))

    # ── panjang: desa x gelombang ───────────────────────────────────────────
    frames = []
    for j, w in enumerate(WAVES):
        f = pd.DataFrame({"id_parent_2005": cen["id_parent_2005"], "year_podes": w})
        for k, arr in out.items():
            f[k] = arr[:, j]
        frames.append(f)
    res = pd.concat(frames, ignore_index=True)
    res.to_csv(OUT, index=False)
    assert OUT.exists(), "output tidak terbentuk"
    log.info(f"Saved: {OUT} ({len(res):,} baris x {len(res.columns)} kolom)")
    for k in ["gR_h6_m10", "gM_h6_m10"]:
        s = res.loc[res["year_podes"] <= 2024, k]
        log.info(f"  {k}: mean {s.mean():.4g}  sd {s.std():.4g}  share>0 {(s > 0).mean():.3f}  p99 {s.quantile(.99):.4g}")
    log.info(f"  korelasi gR_h6_m10 vs gM_h6_m10: {res[['gR_h6_m10', 'gM_h6_m10']].corr().iloc[0, 1]:.3f}")


if __name__ == "__main__":
    main()
