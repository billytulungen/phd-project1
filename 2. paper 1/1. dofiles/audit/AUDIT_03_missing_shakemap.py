#!/usr/bin/env python3
"""
AUDIT_03_missing_shakemap.py

Pertanyaan: 1.951 gempa M>=5,0 dalam katalog USGS tidak punya ShakeMap, jadi
tidak pernah masuk ke pengukuran paparan. Kalau sebagian di antaranya sebenarnya
menghasilkan guncangan MMI>=VI di desa berpenduduk, perlakuan salah ukur dan
sebagian desa "tidak terpapar" sebenarnya terpapar.

Cara menjawabnya tanpa mengunduh raster tambahan: pakai 1.786 gempa yang PUNYA
ShakeMap untuk menaksir hubungan empiris antara magnitudo, jarak episentral, dan
MMI desa tertinggi, lalu terapkan hubungan itu pada gempa yang hilang. Kalau
batas atas prediksinya di bawah VI, gempa yang hilang tidak bisa menciptakan
perlakuan dan salah ukurnya terbatas pada desain.

Keluaran: 5. output/tables/audit_missing_shakemap.csv
          2. log/AUDIT_03_missing_shakemap.log
"""
import csv, math, os, sys
from pathlib import Path
import numpy as np

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG  = open(ROOT / "2. log/AUDIT_03_missing_shakemap.log", "w")

def say(msg=""):
    print(msg); LOG.write(msg + "\n"); LOG.flush()

say("=" * 78)
say("AUDIT 03 - DAYA RUSAK GEMPA TANPA SHAKEMAP")
say("=" * 78)

# ── 1. katalog gempa ──────────────────────────────────────────────────────────
cat = {}
with open(ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv") as f:
    for r in csv.DictReader(f):
        try:
            cat[r["id"]] = (float(r["latitude"]), float(r["longitude"]),
                            float(r["mag"]), float(r["depth"] or 0), r["time"][:10])
        except (ValueError, KeyError):
            pass
say(f"  katalog USGS            : {len(cat):,} gempa")

# ── 2. centroid desa ──────────────────────────────────────────────────────────
vid, vlat, vlon = [], [], []
with open(ROOT / "3. temp/village_centroids_p2005.csv") as f:
    for r in csv.DictReader(f):
        try:
            vlat.append(float(r["lat"])); vlon.append(float(r["lon"])); vid.append(r["id_parent_2005"])
        except ValueError:
            pass
vlat = np.array(vlat); vlon = np.array(vlon)
say(f"  centroid desa           : {len(vlat):,}")

# desa in-sample (KRB Medium/High) -- yang menentukan apakah salah ukur relevan
insample = set()
p = ROOT / "3. temp/insample_ids_p2005.csv"
if p.exists():
    with open(p) as f:
        insample = {r.strip() for r in f if r.strip()}
say(f"  desa in-sample terdaftar: {len(insample):,}" if insample
    else "  desa in-sample          : daftar belum ada, pakai seluruh desa (konservatif)")

# ── 3. MMI desa tertinggi per gempa (hanya gempa dgn ShakeMap) ────────────────
say("\n  membaca MMI tingkat gempa (2,5 juta baris) ...")
emax = {}
with open(ROOT / "3. temp/mmi_event_native_b2005.csv") as f:
    rd = csv.reader(f); next(rd)
    for row in rd:
        eid = row[1]
        try:
            m = float(row[3])
        except ValueError:
            continue
        if m > emax.get(eid, -1):
            emax[eid] = m
say(f"  gempa dengan ShakeMap   : {len(emax):,}")

# ── 4. jarak episentral ke desa terdekat, untuk gempa yang punya ShakeMap ─────
R = 6371.0
def min_dist_km(lat, lon):
    dlat = np.radians(vlat - lat)
    dlon = np.radians(vlon - lon)
    a = np.sin(dlat/2)**2 + math.cos(math.radians(lat)) * np.cos(np.radians(vlat)) * np.sin(dlon/2)**2
    return float(R * 2 * np.arcsin(np.sqrt(a)).min())

fit_M, fit_lnR, fit_MMI = [], [], []
skipped = 0
for eid, mmi in emax.items():
    if eid not in cat:
        skipped += 1; continue
    lat, lon, mag, dep, _ = cat[eid]
    d = min_dist_km(lat, lon)
    fit_M.append(mag); fit_lnR.append(math.log(math.sqrt(d**2 + max(dep, 5.0)**2)))
    fit_MMI.append(mmi)
say(f"  gempa terpakai untuk fit: {len(fit_M):,}   (tanpa padanan katalog: {skipped:,})")

M   = np.array(fit_M); lnR = np.array(fit_lnR); Y = np.array(fit_MMI)
X   = np.column_stack([np.ones_like(M), M, lnR])
beta, *_ = np.linalg.lstsq(X, Y, rcond=None)
resid = Y - X @ beta
sd    = float(resid.std(ddof=3))
say("\n  Persamaan prediksi intensitas empiris (MMI desa TERTINGGI per gempa):")
say(f"    MMI_max = {beta[0]:+.4f} {beta[1]:+.4f}*M {beta[2]:+.4f}*ln(Rhyp)")
say(f"    n = {len(M):,}   sisaan s.d. = {sd:.3f}   R2 = {1 - resid.var()/Y.var():.3f}")

# ── 5. terapkan pada gempa tanpa ShakeMap ─────────────────────────────────────
miss = []
with open(ROOT / "00. rawdata/Earthquake/missing_shakemap_mag5plus.csv") as f:
    for r in csv.DictReader(f):
        try:
            miss.append((r["id"], float(r["latitude"]), float(r["longitude"]),
                         float(r["mag"]), r["time"][:10], r["place"]))
        except ValueError:
            pass
say(f"\n  gempa tanpa ShakeMap    : {len(miss):,}")

out = []
for eid, lat, lon, mag, when, place in miss:
    dep = cat[eid][3] if eid in cat else 10.0
    d   = min_dist_km(lat, lon)
    lnr = math.log(math.sqrt(d**2 + max(dep, 5.0)**2))
    pred = beta[0] + beta[1]*mag + beta[2]*lnr
    out.append(dict(event_id=eid, date=when, mag=mag, depth_km=round(dep, 1),
                    dist_km=round(d, 1), mmi_pred=round(pred, 2),
                    mmi_p95=round(pred + 1.645*sd, 2), mmi_p99=round(pred + 2.326*sd, 2),
                    place=place))

out.sort(key=lambda r: -r["mmi_p95"])
dst = ROOT / "5. output/tables/audit_missing_shakemap.csv"
with open(dst, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

n95 = sum(1 for r in out if r["mmi_p95"] >= 6.0)
n99 = sum(1 for r in out if r["mmi_p99"] >= 6.0)
npt = sum(1 for r in out if r["mmi_pred"] >= 6.0)
say("\n  HASIL")
say(f"    AUDIT missing_total        = {len(out)}")
say(f"    AUDIT missing_pred_ge6     = {npt}   (prediksi titik >= MMI VI)")
say(f"    AUDIT missing_p95_ge6      = {n95}   (batas atas 95% >= MMI VI)")
say(f"    AUDIT missing_p99_ge6      = {n99}   (batas atas 99% >= MMI VI)")
say(f"    AUDIT missing_max_pred     = {max(r['mmi_pred'] for r in out):.2f}")
say(f"    AUDIT missing_max_p95      = {max(r['mmi_p95'] for r in out):.2f}")
say("\n  Sepuluh gempa hilang dengan batas atas tertinggi:")
say(f"    {'tanggal':<12}{'M':>5}{'dalam':>7}{'jarak':>8}{'duga':>7}{'p95':>7}  tempat")
for r in out[:10]:
    say(f"    {r['date']:<12}{r['mag']:>5.1f}{r['depth_km']:>7.0f}{r['dist_km']:>8.1f}"
        f"{r['mmi_pred']:>7.2f}{r['mmi_p95']:>7.2f}  {r['place'][:44]}")
# ── 6. batas atas salah klasifikasi ───────────────────────────────────────────
# Untuk setiap gempa hilang, cari radius tempat batas atas 95% MMI masih >= VI,
# lalu hitung berapa desa in-sample yang jatuh di dalam radius itu. Jumlahnya
# adalah batas atas desa-gelombang yang mungkin salah dikode "tidak terpapar".
say("\n  BATAS ATAS SALAH KLASIFIKASI")
if insample:
    keep = np.array([v in insample for v in vid])
    slat, slon = vlat[keep], vlon[keep]
    say(f"    memakai {keep.sum():,} desa in-sample")
else:
    slat, slon = vlat, vlon
    say(f"    daftar in-sample tidak ada, memakai {len(slat):,} desa (batas lebih longgar)")

def count_within(lat, lon, rad):
    dlat = np.radians(slat - lat); dlon = np.radians(slon - lon)
    a = np.sin(dlat/2)**2 + math.cos(math.radians(lat)) * np.cos(np.radians(slat)) * np.sin(dlon/2)**2
    return int((R * 2 * np.arcsin(np.sqrt(a)) <= rad).sum())

risky = [r for r in out if r["mmi_p95"] >= 6.0]
tot_vill = 0
for r in risky:
    dep = cat[r["event_id"]][3] if r["event_id"] in cat else 10.0
    # batas atas 95%: MMI = b0 + b1*M + b2*ln(Rhyp) + 1.645*sd = 6  ->  Rhyp
    lnr_at6 = (6.0 - beta[0] - beta[1]*r["mag"] - 1.645*sd) / beta[2]
    rhyp = math.exp(lnr_at6)
    repi = math.sqrt(max(rhyp**2 - max(dep, 5.0)**2, 0.0))
    lat, lon = cat[r["event_id"]][0], cat[r["event_id"]][1]
    n = count_within(lat, lon, repi) if repi > 0 else 0
    r["radius_ge6_km"] = round(repi, 1); r["n_villages_in_radius"] = n
    tot_vill += n

say(f"    AUDIT risky_events          = {len(risky)}")
say(f"    AUDIT risky_village_events  = {tot_vill}   (jumlah desa x gempa, batas atas)")
say(f"    AUDIT risky_share_of_treated= {tot_vill/3892*100:.2f} persen dari 3.892 desa terpapar")
say(f"    AUDIT risky_share_of_sample = {tot_vill/43351*100:.3f} persen dari 43.351 desa in-sample")
nz = [r for r in risky if r["n_villages_in_radius"] > 0]
say(f"    AUDIT risky_events_hitting  = {len(nz)}   (gempa yang radiusnya memuat desa in-sample)")
if nz:
    nz.sort(key=lambda r: -r["n_villages_in_radius"])
    say("\n    Gempa hilang dengan paparan potensial terbesar:")
    say(f"      {'tanggal':<12}{'M':>5}{'radius':>8}{'desa':>7}  tempat")
    for r in nz[:10]:
        say(f"      {r['date']:<12}{r['mag']:>5.1f}{r['radius_ge6_km']:>8.1f}"
            f"{r['n_villages_in_radius']:>7d}  {r['place'][:44]}")

with open(dst, "w", newline="") as f:
    fn = list(out[0].keys())
    for k in ("radius_ge6_km", "n_villages_in_radius"):
        if k not in fn: fn.append(k)
    w = csv.DictWriter(f, fieldnames=fn, restval=""); w.writeheader(); w.writerows(out)

# ── 7. berapa dari desa berisiko itu SUDAH terpapar gempa lain ───────────────
# Kalau desa yang mungkin salah kode ternyata sudah dikodekan terpapar oleh gempa
# lain yang punya ShakeMap (lazim: gempa yang hilang umumnya susulan dari rangkaian
# yang gempa utamanya terekam), salah ukurnya nol untuk desa itu.
ever = {}
pe = ROOT / "3. temp/evertreated_p2005.csv"
if pe.exists():
    with open(pe) as f:
        for r in csv.DictReader(f):
            ever[r["id_parent_2005"]] = r["ever6"] == "1"
say(f"\n  desa dengan bendera pernah-terpapar: {len(ever):,}")

sidx = [i for i, v in enumerate(vid) if (not insample) or v in insample]
sid_arr = [vid[i] for i in sidx]

def ids_within(lat, lon, rad):
    dlat = np.radians(slat - lat); dlon = np.radians(slon - lon)
    a = np.sin(dlat/2)**2 + math.cos(math.radians(lat)) * np.cos(np.radians(slat)) * np.sin(dlon/2)**2
    d = R * 2 * np.arcsin(np.sqrt(a))
    return {sid_arr[i] for i in np.nonzero(d <= rad)[0]}

newly = set()
for r in risky:
    if r["n_villages_in_radius"] == 0: continue
    lat, lon = cat[r["event_id"]][0], cat[r["event_id"]][1]
    for v in ids_within(lat, lon, r["radius_ge6_km"]):
        if not ever.get(v, False):
            newly.add(v)

say("  HASIL INKREMENTAL")
say(f"    AUDIT newly_misclassified_villages = {len(newly)}")
say(f"    AUDIT newly_share_of_sample        = {len(newly)/43351*100:.3f} persen dari 43.351 desa in-sample")
say(f"    AUDIT newly_share_of_treated       = {len(newly)/3892*100:.2f} persen dari 3.892 desa terpapar")

# daftar desa yang mungkin salah kode, untuk uji ketahanan di Stata
mis = ROOT / "3. temp/audit_possible_missed_villages.csv"
with open(mis, "w") as f:
    f.write("id_parent_2005\n")
    for v in sorted(newly): f.write(v + "\n")
say(f"  ditulis: {mis}  ({len(newly)} desa)")

say(f"\n  ditulis: {dst}")
say("=" * 78)
LOG.close()
