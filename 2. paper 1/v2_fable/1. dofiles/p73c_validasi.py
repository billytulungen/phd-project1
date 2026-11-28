"""
p73c_validasi.py  (v2_fable; deviations D104 and D104a, logged BEFORE this code; NO conflict data)
----------------
Step 1 of plans/2026-11-23_perbaikan_katalog_indeks.md, parts 1a (report), 1c and 1d.
 1a  New events of the widened catalogue (outside the old box lat -12..7, lon 94..142; M >= 5 since 2000) that reach
     MMI >= V on any of the 17,505 sample units: by Allen (predicted MMI > 5, the kernel rule of p62) and by ShakeMap
     (c11 unit x event file, mmi_mean >= 5).
 1c  Candidates at observation points: (A) Allen Rhyp; (B) Allen with M capped at 7.9 (inside 300 km B differs from A
     only for M > 7.9); (D) expected exceedance, which has the same median as A at a point and is compared at stock
     level; (C) reported only.
 1d  Locked rule: main metric = MAE against observed MACROSEISMIC intensity for pairs with hypocentral R <= 300 km and
     observed intensity >= III, on the de-duplicated union set (DYFI rows first, then ShakeMap stationlist macroseismic
     points not already covered; rounded to 0.01 degree per event; DYFI rows flagged suspect dropped). If the MAE gap
     between candidates is < 0.1 MMI, A is kept. If the set has < 1,000 pairs or < 30 events, the validation is
     descriptive and A is kept.
Predictions use M, depth and epicentre of the wide catalogue; R = sqrt(max(Repi, 0.1)^2 + depth^2) as p62; regime =
STREC rule of p12 on the wide catalogue (as p14).
Input : 00. input/{usgs_comcat_m45, usgs_comcat_m45_lebar, usgs_intensitas_teramati};
        4. cleandata/{p17 kernel + flags, c11_mmi_satuan_gempa_CAS26.parquet, c11_mmi_gempa_ringkas_CAS26.parquet,
        d10_panel_paparan_v3_vi.dta (columns uid, unit_id only)}
Output: 5. output/tables/p73_{gempa_baru,unduhan,validasi_titik,validasi_stok,validasi_c,pemilihan,cek}.csv;
        2. log/p73c_validasi.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p73c_validasi.py"
"""
import csv
import gzip
import io
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p73_umum as U  # noqa: E402

K = U.K
log = K.get_log("p73c_validasi")
CEK = []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


def save(name: str, df: pd.DataFrame) -> None:
    df.to_csv(K.TAB / f"p73_{name}.csv", index=False)
    with pd.option_context("display.width", 330, "display.max_columns", 50, "display.max_colwidth", 70, "display.max_rows", 400):
        log.info(f"table p73_{name}.csv:\n" + df.round(3).to_string(index=False))


# ── catalogues ───────────────────────────────────────────────────────────────────────────────────────────────
EL_all, EO_all = U.katalog(K.INPUT / "usgs_comcat_m45_lebar"), U.katalog(K.INPUT / "usgs_comcat_m45")
EL = U.kernel_katalog(EL_all)
old_ids = set(EO_all.id)
EL["baru"] = ~EL.id.isin(old_ids)
i00 = EL.tq >= U.T_MULAI
log.info(f"wide catalogue: {len(EL_all):,} earthquakes M >= 4.5 1990-2024 (old box download: {len(EO_all[EO_all.time < '2025-01-01']):,}); index "
         f"catalogue M >= 5, 1990 to the 2024 enumeration start: {len(EL):,} ({int(i00.sum()):,} since 2000), of which not in the old "
         f"download {int(EL.baru.sum()):,} ({int((EL.baru & i00).sum()):,} since 2000; {int((EL.baru & ~EL.luar_kotak_lama).sum())} of them "
         f"inside the old box, i.e. catalogue revisions); zones {EL.zone.value_counts().to_dict()}; old-box quakes missing from the "
         f"wide download: {int((~EO_all[(EO_all.mag >= 5) & (EO_all.time < U.T0 + pd.Timedelta(days=float(U.EN[-1])))].id.isin(set(EL_all.id))).sum())}")
S = U.satuan()
ipe = U.allen_ipe()
N = len(S["uid"])

# ── 1a: new events reaching MMI >= V on sample units ─────────────────────────────────────────────────────────
KA = U.kernel_allen(S["lat_r"], S["lon_r"], EL, ipe).tocsc()
nA = np.diff(KA.indptr)
mxA = np.array([KA.data[KA.indptr[j]:KA.indptr[j + 1]].max() + U.THR if nA[j] else np.nan for j in range(len(EL))])
ID = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid").set_index("uid").unit_id.reindex(S["uid"])
assert ID.notna().all()
SM = pd.read_parquet(K.CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
SM = SM[SM.unit_id.isin(set(ID))]
smv = SM[SM.mmi_mean >= 5].groupby("event_id").agg(n_satuan_shakemap_V=("unit_id", "nunique"), mmi_maks_shakemap=("mmi_mean", "max"))
RK = pd.read_parquet(K.CLEAN / "c11_mmi_gempa_ringkas_CAS26.parquet", columns=["event_id", "time_utc", "lat", "lon", "mag", "depth_km", "map_status"])
G1 = EL.assign(n_satuan_allen_V=nA, mmi_maks_allen=mxA)[EL.baru & i00.to_numpy()].merge(smv, left_on="id", right_index=True, how="left")
G1["ada_peta_shakemap"] = G1.id.isin(set(RK.event_id))
G1 = G1[(G1.n_satuan_allen_V > 0) | (G1.n_satuan_shakemap_V.fillna(0) > 0)]
G1 = G1[["id", "time", "latitude", "longitude", "depth", "mag", "magType", "zone", "regime", "luar_kotak_lama", "n_satuan_allen_V",
         "mmi_maks_allen", "ada_peta_shakemap", "n_satuan_shakemap_V", "mmi_maks_shakemap"]].sort_values("n_satuan_allen_V", ascending=False)
G1["time"] = G1.time.dt.strftime("%Y-%m-%d %H:%M")
# ShakeMap events that reach V on sample units but are in neither catalogue (M >= 5 since 2000)
rest = smv[~smv.index.isin(set(EL_all.id))].merge(RK.set_index("event_id"), left_index=True, right_index=True, how="left")
rest = rest[(rest.mag >= 5) & (pd.to_datetime(rest.time_utc).dt.year >= 2000)]
log.info(f"1a: ShakeMap events (M >= 5 since 2000) with MMI >= V on sample units that are NOT in the wide catalogue by id: {len(rest)}"
         + ("" if rest.empty else "\n" + rest.round(2).to_string()))
save("gempa_baru", G1)
G1b = EL[EL.baru & i00.to_numpy()]
log.info(f"1a summary: new M >= 5 quakes since 2000: {len(G1b):,}; with predicted MMI > 5 on >= 1 sample unit (Allen): {int((nA[G1b.index] > 0).sum())}; "
         f"with ShakeMap MMI >= V on >= 1 sample unit: {int(G1b.id.isin(smv.index).sum())}; sample units reached by any new quake (Allen): "
         f"{int((np.asarray(KA[:, G1b.index.to_numpy()].sum(1)).ravel() > 0).sum()):,}")

# ── observed intensities from the cache ──────────────────────────────────────────────────────────────────────
CACHE = K.INPUT / "usgs_intensitas_teramati"
MAN = pd.read_csv(CACHE / "manifest.csv")
ev = MAN.drop_duplicates("id")
UN = pd.DataFrame([dict(butir="gempa M >= 5 2000-2024 berproduk ShakeMap atau DYFI (daftar API)", nilai=len(ev)),
                   dict(butir="gempa dengan berkas stationlist.json", nilai=int((MAN.kind == "stationlist").sum())),
                   dict(butir="gempa dengan DYFI cdi_geo", nilai=int((MAN.kind == "dyfi_cdi_geo").sum())),
                   dict(butir="gempa dengan DYFI cdi_zip saja", nilai=int((MAN.kind == "dyfi_cdi_zip").sum())),
                   dict(butir="gempa tanpa berkas (status)", nilai=int(MAN.kind.isna().sum()),
                        keterangan=str(MAN[MAN.kind.isna()].status.str[:50].value_counts().to_dict()))])
rows = []
for r in MAN[MAN.kind.notna()].itertuples():
    f = CACHE / r.file
    if r.kind == "stationlist":
        J = json.loads(gzip.decompress(f.read_bytes()))
        for ft in J.get("features", []):
            p, g = ft["properties"], ft["geometry"]["coordinates"]
            try:
                inten = float(p.get("intensity"))
            except (TypeError, ValueError):
                inten = np.nan
            pm = next((q.get("value") for q in (p.get("predictions") or []) if q.get("name") == "mmi"), np.nan)
            rows.append(dict(id=r.id, sumber="stationlist_" + str(p.get("station_type")), lat=g[1], lon=g[0], I=inten, nresp=p.get("nresp"),
                             jaringan=str(p.get("network")), pred_shakemap=pm if pm is not None else np.nan, suspect=0))
    else:
        txt = f.read_text(errors="replace")
        for rec in csv.reader(io.StringIO("\n".join(l for l in txt.splitlines() if l and not l.startswith("#")))):
            if len(rec) >= 7:
                rows.append(dict(id=r.id, sumber=r.kind, lat=float(rec[4]), lon=float(rec[5]), I=float(rec[1]), nresp=float(rec[2]),
                                 jaringan="DYFI", pred_shakemap=np.nan, suspect=int(float(rec[6] or 0))))
OB = pd.DataFrame(rows)
OB["nresp"] = pd.to_numeric(OB.nresp, errors="coerce")
log.info(f"observation rows read: {len(OB):,}; by source {OB.sumber.value_counts().to_dict()}; intensity missing {int(OB.I.isna().sum()):,}; "
         f"suspect DYFI rows {int(OB.suspect.sum())}; stationlist networks {OB[OB.sumber.str.startswith('stationlist')].jaringan.value_counts().head(8).to_dict()}")
OB = OB[OB.I.notna() & (OB.suspect == 0)]
cat = EL.set_index("id")
OB["dalam_katalog"] = OB.id.isin(cat.index) & OB.id.map(cat.tq).ge(U.T_MULAI)
UN.loc[len(UN)] = dict(butir="baris pengamatan berintensitas, tidak suspect", nilai=len(OB))
UN.loc[len(UN)] = dict(butir="baris pada gempa di luar katalog indeks (M < 5 menurut katalog, sebelum 2000, atau sesudah awal pencacahan 2024): dibuang",
                       nilai=int((~OB.dalam_katalog).sum()), keterangan=f"{OB[~OB.dalam_katalog].id.nunique()} gempa")
OB = OB[OB.dalam_katalog].copy()
c = cat.loc[OB.id]
la1, lo1, la2, lo2 = np.radians(OB.lat.to_numpy()), np.radians(OB.lon.to_numpy()), np.radians(c.latitude.to_numpy()), np.radians(c.longitude.to_numpy())
hh = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
rep = np.maximum(2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(hh, 0, 1))), 0.1)
OB["R"] = np.sqrt(rep ** 2 + c.depth.to_numpy() ** 2)
OB["M"], OB["rezim"], OB["zona"] = c.mag.to_numpy(), c.regime.map({0: "kerak", 1: "antarmuka", 2: "intraslab"}).to_numpy(), c.zone.to_numpy()
OB["A"] = ipe(OB.M.to_numpy(), OB.R.to_numpy())
OB["B"] = ipe(np.minimum(OB.M.to_numpy(), 7.9), OB.R.to_numpy())
OB["dA"], OB["dB"] = np.maximum(0, OB.A - 5), np.where(OB.R <= 300, np.maximum(0, OB.B - 5), 0.0)
OB["dD"], OB["dObs"] = U.lampaui(OB.A.to_numpy(), OB.R.to_numpy()), np.maximum(0, OB.I - 5)
OB["kelasM"] = pd.cut(OB.M, [4.99, 5.95, 6.95, 7.95, 10], labels=["M5-5,9", "M6-6,9", "M7-7,9", "M>=8"]).astype(str)
OB["kelasR"] = pd.cut(OB.R, [0, 50, 100, 200, 300, 1e9], labels=["R<=50", "R50-100", "R100-200", "R200-300", "R>300"]).astype(str)
OB["k1"], OB["k2"] = OB.lat.round(2), OB.lon.round(2)
dy = OB[OB.sumber.str.startswith("dyfi")]
sl = OB[OB.sumber == "stationlist_macroseismic"]
key = set(zip(dy.id, dy.k1, dy.k2))
sl_add = sl[[k_ not in key for k_ in zip(sl.id, sl.k1, sl.k2)]].drop_duplicates(["id", "k1", "k2"])
SETS = {"utama: makroseismik gabungan tanpa ganda": pd.concat([dy.drop_duplicates(["id", "k1", "k2"]), sl_add]),
        "DYFI saja": dy, "DYFI >= 3 responden": dy[dy.nresp >= 3], "stationlist makroseismik saja": sl,
        "kedua: stationlist instrumen (intensitas turunan)": OB[OB.sumber == "stationlist_seismic"]}
UN.loc[len(UN)] = dict(butir="titik makroseismik stationlist yang ditambahkan ke himpunan utama (tidak bertindih DYFI)", nilai=len(sl_add),
                       keterangan=f"dari {len(sl):,} titik makroseismik stationlist; DYFI {len(dy):,} baris")
save("unduhan", UN)


def stat(d: pd.DataFrame) -> dict:
    if d.empty:
        return dict(n_pasangan=0, n_gempa=0)
    eA, eB = d.A - d.I, d.B - d.I
    return dict(n_pasangan=len(d), n_gempa=d.id.nunique(), mae_A=eA.abs().mean(), mae_B=eB.abs().mean(), selisih_mae_B_A=eB.abs().mean() - eA.abs().mean(),
                bias_A=eA.mean(), bias_B=eB.mean(), rmse_A=np.sqrt((eA ** 2).mean()), rmse_B=np.sqrt((eB ** 2).mean()),
                rata_I_teramati=d.I.mean(), rata_M=d.M.mean(), median_R=d.R.median())


VT = []
for nm, d in SETS.items():
    d = d[(d.R <= 300) & (d.I >= 3)]
    VT.append(dict(himpunan=nm, dimensi="semua", kelompok="semua", **stat(d)))
    for dim, col in (("kelas magnitudo", "kelasM"), ("rezim", "rezim"), ("jarak", "kelasR"), ("magnitudo x jarak", None)):
        if col is None:
            if not nm.startswith("utama"):
                continue
            for (a_, b_), dd in d.groupby(["kelasM", "kelasR"]):
                VT.append(dict(himpunan=nm, dimensi=dim, kelompok=f"{a_} | {b_}", **stat(dd)))
        else:
            for a_, dd in d.groupby(col):
                VT.append(dict(himpunan=nm, dimensi=dim, kelompok=a_, **stat(dd)))
VTdf = pd.DataFrame(VT)
save("validasi_titik", VTdf)
# outside the rule's window, for information: all distances and all observed intensities
d0 = SETS["utama: makroseismik gabungan tanpa ganda"]
log.info("for information (not the rule): main set without the R <= 300 and I >= III filters: " + str({k: round(float(v), 3) for k, v in stat(d0).items()})
         + "; R > 300 km only: " + str({k: round(float(v), 3) for k, v in stat(d0[d0.R > 300]).items()}))

# ── stock level for D (observation locations with >= 2 events) ───────────────────────────────────────────────
d0 = d0.assign(l1=d0.lat.round(1), l2=d0.lon.round(1))
VS = []
for nm, d in (("semua pasangan (tanpa saringan jarak atau intensitas)", d0), ("R <= 300 km", d0[d0.R <= 300])):
    g = d.groupby(["l1", "l2"]).agg(n=("id", "nunique"), obs=("dObs", "sum"), A=("dA", "sum"), B=("dB", "sum"), D=("dD", "sum"))
    g2 = g[g.n >= 2]
    for lab, gg in (("lokasi dengan >= 2 gempa", g2), ("semua lokasi", g)):
        row = dict(himpunan=nm, lokasi=lab, n_lokasi=len(gg), n_pasangan=int(d.set_index(["l1", "l2"]).index.isin(gg.index).sum()),
                   rata_stok_teramati=gg.obs.mean(), pangsa_lokasi_stok_teramati_pos=(gg.obs > 0).mean())
        for k_ in "ABD":
            row.update({f"rata_{k_}": gg[k_].mean(), f"kor_{k_}": np.corrcoef(gg[k_], gg.obs)[0, 1] if len(gg) > 2 else np.nan,
                        f"mae_{k_}": (gg[k_] - gg.obs).abs().mean(), f"bias_{k_}": (gg[k_] - gg.obs).mean()})
        VS.append(row)
    VS.append(dict(himpunan=nm, lokasi="tingkat pasangan (dosis per gempa-titik)", n_lokasi=np.nan, n_pasangan=len(d), rata_stok_teramati=d.dObs.mean(),
                   pangsa_lokasi_stok_teramati_pos=(d.dObs > 0).mean(),
                   **{f"{s_}_{k_}": v for k_ in "ABD" for s_, v in (("rata", d[f"d{k_}"].mean()), ("kor", np.corrcoef(d[f"d{k_}"], d.dObs)[0, 1]),
                                                                  ("mae", (d[f"d{k_}"] - d.dObs).abs().mean()), ("bias", (d[f"d{k_}"] - d.dObs).mean()))}))
save("validasi_stok", pd.DataFrame(VS))
log.info("stock-level note: observations exist only where someone reported, so this set is selected towards felt shaking; "
         "D adds expected dose where the median prediction is below V, which this set can only partly test.")

# ── C, descriptive only: ShakeMap's own prediction at the stationlist macroseismic points ────────────────────
sc = sl[sl.pred_shakemap.notna() & (sl.R <= 300) & (sl.I >= 3)]
VC = [dict(himpunan="titik makroseismik stationlist dengan kolom predictions, R <= 300, I >= III", kelompok="semua", n_pasangan=len(sc), n_gempa=sc.id.nunique(),
           mae_prediksi_shakemap=(sc.pred_shakemap - sc.I).abs().mean() if len(sc) else np.nan, bias_prediksi_shakemap=(sc.pred_shakemap - sc.I).mean() if len(sc) else np.nan,
           mae_A=(sc.A - sc.I).abs().mean() if len(sc) else np.nan, bias_A=(sc.A - sc.I).mean() if len(sc) else np.nan)]
for a_, dd in sc.groupby("kelasM"):
    VC.append(dict(himpunan=VC[0]["himpunan"], kelompok=a_, n_pasangan=len(dd), n_gempa=dd.id.nunique(), mae_prediksi_shakemap=(dd.pred_shakemap - dd.I).abs().mean(),
                   bias_prediksi_shakemap=(dd.pred_shakemap - dd.I).mean(), mae_A=(dd.A - dd.I).abs().mean(), bias_A=(dd.A - dd.I).mean()))
save("validasi_c", pd.DataFrame(VC))
log.info("C note: the ShakeMap grid is conditioned on these same observations, so a grid-against-observation error would be circular; the "
         "column `predictions` is ShakeMap's ground-motion-model prediction at the point before conditioning. C is not eligible under D104.")

# ── 1d: the locked rule, applied mechanically ────────────────────────────────────────────────────────────────
m = VTdf[(VTdf.himpunan.str.startswith("utama")) & (VTdf.dimensi == "semua")].iloc[0]
cukup = m.n_pasangan >= 1000 and m.n_gempa >= 30
gap = float(m.mae_B - m.mae_A)
if not cukup:
    pilih, alasan = "A", f"data terlalu tipis menurut ambang D104 ({int(m.n_pasangan)} pasangan, {int(m.n_gempa)} gempa): validasi deskriptif, A dipertahankan"
elif abs(gap) < 0.1:
    pilih, alasan = "A", f"selisih MAE B - A = {gap:+.4f} MMI, |selisih| < 0,1: A dipertahankan (status quo); D bermedian sama dengan A di tingkat titik"
elif gap < 0:
    pilih, alasan = "B", f"MAE B lebih rendah dari A sebesar {-gap:.4f} MMI (>= 0,1)"
else:
    pilih, alasan = "A", f"MAE A lebih rendah dari B sebesar {gap:.4f} MMI (>= 0,1)"
PL = pd.DataFrame([dict(kandidat_terpilih=pilih, alasan=alasan, n_pasangan=int(m.n_pasangan), n_gempa=int(m.n_gempa), ambang_terpenuhi=bool(cukup),
                        mae_A=m.mae_A, mae_B=m.mae_B, selisih_mae_B_A=gap, bias_A=m.bias_A, bias_B=m.bias_B,
                        catatan="kriteria: MAE keseluruhan himpunan utama, R hiposentral <= 300 km, intensitas teramati >= III (D104, D104a); C tidak ikut aturan")])
save("pemilihan", PL)
log.info(f"SELECTION (D104 rule): candidate {pilih}. {alasan}")
pd.DataFrame(CEK).to_csv(K.TAB / "p73_cek.csv", index=False)
for f in sorted(K.TAB.glob("p73_*.csv")):
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done; no conflict data were opened")
