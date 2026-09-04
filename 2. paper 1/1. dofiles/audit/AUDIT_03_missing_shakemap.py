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

# ── 4b. seleksi ke dalam sampel penaksiran ───────────────────────────────────
# Gempa yang PUNYA ShakeMap rata-rata lebih besar daripada yang tidak. Kalau USGS
# memproduksi ShakeMap sebagian berdasarkan laporan dirasakan/kerusakan, prediksi
# untuk gempa yang hilang cenderung terlalu tinggi, yang konservatif untuk paper.
# Diperiksa dengan menaksir ulang hanya pada era 2013+ ketika cakupan hampir penuh.
say("\n  SELEKSI KE DALAM SAMPEL PENAKSIRAN")
fit_mag = np.array([cat[e][2] for e in emax if e in cat])
say(f"    AUDIT fit_mean_mag = {fit_mag.mean():.3f}")
say(f"    AUDIT fit_below_M5 = {(fit_mag < 5.0).sum()}")

fit_year = np.array([int(cat[e][4][:4]) for e in emax if e in cat])
late = fit_year >= 2013
Xl, Yl = X[late], Y[late]
beta_l, *_ = np.linalg.lstsq(Xl, Yl, rcond=None)
resid_l = Yl - Xl @ beta_l
sd_l = float(resid_l.std(ddof=3))
say(f"    AUDIT refit2013_n = {int(late.sum())}")
say(f"    AUDIT refit2013_b0 = {beta_l[0]:+.4f}   (penuh: {beta[0]:+.4f})")
say(f"    AUDIT refit2013_b1 = {beta_l[1]:+.4f}   (penuh: {beta[1]:+.4f})")
say(f"    AUDIT refit2013_b2 = {beta_l[2]:+.4f}   (penuh: {beta[2]:+.4f})")
say(f"    AUDIT refit2013_sd = {sd_l:.4f}   (penuh: {sd:.4f})")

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
# ── 6. peluang terlampaui, bukan sekadar prediksi titik ──────────────────────
# Prediksi titik di bawah VI TIDAK berarti tidak ada gempa yang benar-benar
# melampaui VI: sisaannya punya sebaran. Kita hitung harapan jumlah gempa yang
# MMI desa tertingginya benar-benar mencapai VI, memakai sebaran sisaan empiris
# (bukan normal, karena sisaannya menceng dan berekor tebal).
say("\n  PELUANG TERLAMPAUI (sisaan empiris, bukan prediksi titik)")
res = np.sort(resid)
def p_exceed(pred, thr=6.0):
    """P(pred + e >= thr) dengan e dari sebaran sisaan empiris"""
    return float((res >= (thr - pred)).mean())

for r in out:
    r["p_exceed"] = round(p_exceed(r["mmi_pred"]), 5)

exp_events = sum(r["p_exceed"] for r in out)
say(f"    AUDIT skew_resid            = {float(((resid/sd)**3).mean()):.3f}")
say(f"    AUDIT kurtosis_resid        = {float(((resid/sd)**4).mean()):.3f}")
say(f"    AUDIT q95_resid_empirical   = {float(np.quantile(res,0.95)):.4f}   (normal: {1.645*sd:.4f})")
say(f"    AUDIT q99_resid_empirical   = {float(np.quantile(res,0.99)):.4f}   (normal: {2.326*sd:.4f})")
say(f"    AUDIT expected_events_ge6   = {exp_events:.2f}   dari {len(out)} gempa hilang")
say(f"    AUDIT events_with_p_over_01 = {sum(1 for r in out if r['p_exceed'] > 0.01)}")

# ── 7. desa yang bisa terpengaruh, ditimbang peluang ─────────────────────────
say("\n  DESA YANG BISA TERPENGARUH")
if insample:
    keep = np.array([v in insample for v in vid])
    slat, slon = vlat[keep], vlon[keep]
    sid_arr = [v for v, k in zip(vid, keep) if k]
    say(f"    memakai {len(sid_arr):,} desa in-sample")
else:
    slat, slon = vlat, vlon
    sid_arr = list(vid)

def ids_within(lat, lon, rad):
    dlat = np.radians(slat - lat); dlon = np.radians(slon - lon)
    a = np.sin(dlat/2)**2 + math.cos(math.radians(lat)) * np.cos(np.radians(slat)) * np.sin(dlon/2)**2
    d = R * 2 * np.arcsin(np.sqrt(a))
    return [sid_arr[i] for i in np.nonzero(d <= rad)[0]]

# radius tempat batas atas 95% menyentuh VI
risky = [r for r in out if r["mmi_p95"] >= 6.0]
q95 = float(np.quantile(res, 0.95))
village_hits = {}          # desa -> tanggal gempa paling awal yang bisa memaparkannya
tot_pairs = 0
exp_pairs = 0.0
for r in risky:
    dep = cat[r["event_id"]][3] if r["event_id"] in cat else 10.0
    lnr_at6 = (6.0 - beta[0] - beta[1]*r["mag"] - q95) / beta[2]
    rhyp = math.exp(lnr_at6)
    repi = math.sqrt(max(rhyp**2 - max(dep, 5.0)**2, 0.0))
    r["radius_ge6_km"] = round(repi, 1)
    if repi <= 0:
        r["n_villages_in_radius"] = 0; continue
    lat, lon = cat[r["event_id"]][0], cat[r["event_id"]][1]
    hits = ids_within(lat, lon, repi)
    r["n_villages_in_radius"] = len(hits)
    tot_pairs += len(hits)
    exp_pairs += len(hits) * r["p_exceed"]
    for v in hits:
        if v not in village_hits or r["date"] < village_hits[v]:
            village_hits[v] = r["date"]

say(f"    AUDIT risky_events          = {len(risky)}")
say(f"    AUDIT risky_village_events  = {tot_pairs}")
say(f"    AUDIT expected_village_events = {exp_pairs:.1f}   (ditimbang peluang terlampaui)")

# ── 8. saring dengan paparan BERJENDELA, bukan lag kalender ──────────────────
# Ini koreksi terhadap versi pertama audit ini, yang keliru memakai
# max(L_D_mmi6). Perlakuan desain adalah g_wave dari firstexp_windowed.
gw = {}
pe = ROOT / "3. temp/evertreated_p2005.csv"
if pe.exists():
    with open(pe) as f:
        for r in csv.DictReader(f):
            gw[r["id_parent_2005"]] = int(r["gw"])
say(f"\n    desa dengan g_wave terbaca : {len(gw):,}")

never   = {v: d for v, d in village_hits.items() if gw.get(v, 0) == 0}
always  = {v for v in village_hits if gw.get(v, 0) == 2}
ident   = {v for v in village_hits if gw.get(v, 0) >= 3}
say("    AUDIT flag_total            = %d" % len(village_hits))
say("    AUDIT flag_never_exposed    = %d" % len(never))
say("    AUDIT flag_always_treated   = %d" % len(always))
say("    AUDIT flag_identified_cohort= %d" % len(ident))
say("    AUDIT flag_share_of_sample  = %.4f persen" % (len(never)/43351*100))

# gelombang yang tersirat: pencacahan PODES pertama setelah gempa yang hilang
ENUM = [(2, "2005-05-01"), (3, "2008-05-01"), (4, "2011-05-01"), (5, "2014-05-01"),
        (6, "2018-05-01"), (7, "2021-05-01"), (8, "2024-05-01")]
def implied_wave(datestr):
    for w, e in ENUM:
        if datestr < e:
            return w
    return 99

mis = ROOT / "3. temp/audit_possible_missed_villages.csv"
with open(mis, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id_parent_2005", "missed_date", "implied_gwave"])
    for v, d in sorted(never.items()):
        w.writerow([v, d, implied_wave(d)])
say(f"    ditulis: {mis}  ({len(never)} desa belum pernah terpapar)")
import collections
cw = collections.Counter(implied_wave(d) for d in never.values())
say("    Sebaran gelombang tersirat: " + ", ".join(f"g{k}={v}" for k, v in sorted(cw.items())))

for r in out:
    r.setdefault("radius_ge6_km", "")
    r.setdefault("n_villages_in_radius", "")
with open(dst, "w", newline="") as f:
    fn = ["event_id", "date", "mag", "depth_km", "dist_km", "mmi_pred", "mmi_p95",
          "mmi_p99", "p_exceed", "radius_ge6_km", "n_villages_in_radius", "place"]
    w = csv.DictWriter(f, fieldnames=fn, extrasaction="ignore", restval="")
    w.writeheader(); w.writerows(out)

say(f"\n  ditulis: {dst}")
say("=" * 78)
LOG.close()
