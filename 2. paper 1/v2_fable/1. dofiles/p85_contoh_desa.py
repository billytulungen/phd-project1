"""
p85_contoh_desa.py  (v2_fable; D117, logged before code; illustration for the promotor report, NO conflict data)
------------------
One sample village near Padang: every quake since 2000 that contributes to its exposure, by tectonic type, with
magnitude, depth, epicentral and hypocentral distance, the promotor index (without and with depth), Allen MMI and the
PuSGeN-GMPE MMI (D113 machinery executed from the p82 source, outputs redirected), dose and age weight at 2011-04-01.
Output: 5. output/tables/p85_contoh_desa.csv; quality_reports/laporan_promotor_2026-11-23b/tab_contoh_desa_jenis.tex
"""
import logging
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
V2 = HERE.parent
OUTR = V2 / "quality_reports/laporan_promotor_2026-11-23b"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p85_contoh_desa.log", mode="w"), logging.StreamHandler()])
log = logging.getLogger("p85")

P82 = (HERE / "p82_ukuran_pusgen.py").read_text()
REPL = {'SMOKE = os.environ.get("P82_SMOKE", "0") == "1"': "SMOKE = False",
        'log = K.get_log("p82_ukuran_pusgen" + ("_smoke" if SMOKE else ""))': "log = LOG85",
        'OUT_TAB = Path(os.environ["P82_OUT"]) if SMOKE else K.TAB': "OUT_TAB = SCR85",
        'OUT_CLEAN = Path(os.environ["P82_OUT"]) if SMOKE else K.CLEAN': "OUT_CLEAN = SCR85"}
END = "# ═════ (2c) unit x quake kernel for P"
assert P82.count(END) == 1 and all(P82.count(a) == 1 for a in REPL)
src = P82[:P82.index(END)]
for a, b in REPL.items():
    src = src.replace(a, b)
TD = tempfile.TemporaryDirectory()
g = {"__name__": "p82_exec", "__file__": str(HERE / "p82_ukuran_pusgen.py"), "LOG85": log, "SCR85": Path(TD.name)}
exec(compile(src, "p82_segment", "exec"), g)
U, EM, RP = g["U"], g["EM"], g["RP"]

C0, C1, C2, C4, M1, M2 = 2.085, 1.428, -1.402, 0.078, -0.209, 2.042         # Allen et al. (2012) Rhypo


def allen(m, r):
    rm = M1 + M2 * np.exp(m - 5.0)
    i = C0 + C1 * m + C2 * np.log(np.sqrt(r ** 2 + rm ** 2))
    return i + np.where(r > 50.0, C4 * np.log(np.maximum(r, 50.0) / 50.0), 0.0)


S = U.satuan()
ulon, ulat = np.degrees(S["lon_r"]), np.degrees(S["lat_r"])
tlat, tlon = -0.95, 100.35
dkm = g["hav_km"](tlat, tlon, ulat, ulon)
k = int(np.argmin(dkm))
vlon, vlat = float(ulon[k]), float(ulat[k])
log.info(f"nearest sample unit to central Padang: {dkm[k]:.1f} km away at ({vlat:.3f}, {vlon:.3f})")
vs = float(g["vs30_at"](np.array([vlon]), np.array([vlat]))[0])
sc = g["uniq_sites"](np.array([vlon]), np.array([vlat]), np.array([vs if np.isfinite(vs) else 392.0]))

E = EM[(EM.tq >= U.T_MULAI)].copy()
E["epi"] = g["hav_km"](vlat, vlon, E.latitude.to_numpy(), E.longitude.to_numpy())
E = E[E.epi <= 1500.0]                                              # P integrates to 700 km rrup (MAXD); Allen has no cap
REZN = {0: "kerak dangkal", 1: "subduksi antarmuka", 2: "intraslab"}
rows = []
for r in E.itertuples():
    rr = RP.loc[r.id]
    R = float(np.hypot(r.epi, r.depth))
    mA = float(allen(np.array(rr.Mw), np.array(R)))
    sids, rrup, lp = g["gmpe_all"](rr, sc)
    mP = float(g["worden"](lp.mean(axis=0))[0]) if len(sids) else np.nan
    if r.id in ("usp000gyv9", "usp000h237", "usp000f65w"):          # per-GMPE MMI for the illustration text
        log.info(f"{r.id} gset {int(rr.gset)} rrup {float(rrup[0]):.1f}: per-GMPE MMI " + str([round(float(g['worden'](lp[k:k + 1].mean(axis=0))[0]), 2) for k in range(lp.shape[0])]))
    age = (np.datetime64("2011-04-01") - np.datetime64(r.time.to_datetime64(), "D")) / np.timedelta64(1, "D") / 365.25
    rows.append(dict(id=r.id, tanggal=str(r.time)[:10], jenis=REZN[int(rr.regime)], gset=int(rr.gset), Mw=float(rr.Mw), kedalaman=float(r.depth),
                     jarak_episentrum=float(r.epi), jarak_hiposenter=R, rrup=float(rrup[0]) if len(sids) else np.nan,
                     prom_tanpa=float(rr.Mw / max(r.epi, 10.0) ** 2) if r.epi <= 100 else 0.0,
                     prom_dengan=float(rr.Mw / R ** 2) if r.epi <= 100 else 0.0,
                     mmi_allen=mA, dosis_allen=max(0.0, mA - 5.0), mmi_pusgen=mP, dosis_pusgen=max(0.0, mP - 5.0) if np.isfinite(mP) else 0.0,
                     bobot_2011=float(2 ** (-age / 6.0)) if age > 0 else np.nan, seq=int(r.seq)))
D = pd.DataFrame(rows)
D = D[(D.dosis_allen > 0) | (D.dosis_pusgen > 0) | (D.prom_tanpa > 0)].sort_values("tanggal").reset_index(drop=True)
D.drop(columns=["id"]).to_csv(V2 / "5. output/tables/p85_contoh_desa.csv", index=False)
log.info(f"Vs30 {vs:.0f} m/s; quakes contributing: {len(D)}\n" + D.drop(columns=["id"]).round(4).to_string())


# ── report table: selected quakes (one strong and one contrasting per type) and the 2011 stock of each index ────
PILIH = [("2007-03-06", 6.4, "Solok, Sesar Sumatra"), ("2009-07-02", 5.1, "dekat Padang"),
         ("2009-09-30", 7.6, "Padang"), ("2012-03-06", 5.3716, "dalam, dekat Padang"),
         ("2007-09-12", 7.9, "Pagai, Mentawai"), ("2010-10-25", 7.8, "Mentawai"),
         ("2004-12-26", 9.1, "Aceh")]


def fm(x, d=1):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ShakeMap MMI at the village (USGS rasters already on disk; looked up by the ComCat id or its alias list)
import glob
import rasterio
SMD = V2.parent.parent / "0. dataset/gempa/usgs_shakemap"
SMK = pd.read_csv(SMD / "catalog_1990_2024.csv", usecols=["event_id", "ids"])


def shakemap_mmi(eid):
    cand = [eid] + SMK.loc[SMK.ids.fillna("").str.contains("," + eid + ",", regex=False), "event_id"].tolist()
    for c in cand:
        f = glob.glob(str(SMD / "raster" / "*" / f"{c}_mmi_mean.tif"))
        if f:
            with rasterio.open(f[0]) as r:
                v = float(list(r.sample([(vlon, vlat)]))[0][0])
            return v if v != r.nodata else np.nan
    return np.nan


lines = []
for tg, mw, nm in PILIH:
    x = D[(D.tanggal == tg) & (np.abs(D.Mw - mw) < 0.01)]
    assert len(x) == 1, (tg, mw, len(x))
    r = x.iloc[0]
    sm = shakemap_mmi(r.id)
    log.info(f"{tg} M{r.Mw:.1f} id {r.id}: ShakeMap MMI at village {sm:.2f}")
    lines.append(f"{nm} ({tg[:4]}) & {r.jenis} & {fm(r.Mw)} & {fm(r.kedalaman, 0)} & {fm(r.jarak_episentrum, 0)} & {fm(r.jarak_hiposenter, 0)} & "
                 f"{fm(10000 * r.prom_tanpa, 1)} & {fm(10000 * r.prom_dengan, 1)} & {fm(r.mmi_allen)} & {fm(r.mmi_pusgen)} & {fm(sm) if np.isfinite(sm) else '--'} \\\\")
pre = D[D.bobot_2011.notna()]
st = {c: float((pre[c] * pre.bobot_2011).sum()) for c in ("prom_tanpa", "prom_dengan", "dosis_allen", "dosis_pusgen")}
pre = pre.assign(mmi_shakemap=[shakemap_mmi(i) for i in pre.id])
st["dosis_shakemap"] = float((np.maximum(0, pre.mmi_shakemap - 5).fillna(0) * pre.bobot_2011).sum())
st["n_pre"], st["n_pre_shakemap"] = len(pre), int(pre.mmi_shakemap.notna().sum())
log.info("pre-2011 quakes with ShakeMap at the village:\n" + pre[["tanggal", "jenis", "Mw", "mmi_allen", "mmi_pusgen", "mmi_shakemap"]].round(2).to_string())
lines.append("\\addlinespace\n\\multicolumn{6}{l}{Stok 1 April 2011 (jumlah berbobot umur; kolom MMI: jumlah dosis MMI$-$5)} & "
             f"{fm(10000 * st['prom_tanpa'], 1)} & {fm(10000 * st['prom_dengan'], 1)} & {fm(st['dosis_allen'], 2)} & {fm(st['dosis_pusgen'], 2)} & {fm(st['dosis_shakemap'], 2)} \\\\")
tab = ("\\begin{tabular}{llrrrrrrrrr}\n\\toprule\n & & & & \\multicolumn{2}{c}{Jarak (km)} & \\multicolumn{2}{c}{Indeks promotor ($\\times10^{4}$)} & \\multicolumn{3}{c}{MMI di desa} \\\\\n"
       "\\cmidrule(lr){5-6}\\cmidrule(lr){7-8}\\cmidrule(lr){9-11}\n"
       "Gempa & Jenis & $M_w$ & \\makecell{Kedalaman\\\\(km)} & Episentrum & Hiposenter & \\makecell{Tanpa\\\\kedalaman} & \\makecell{Dengan\\\\kedalaman} & Allen & PuSGeN & ShakeMap \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUTR / "tab_contoh_desa_jenis.tex").write_text(tab)
pd.DataFrame([st]).to_csv(V2 / "5. output/tables/p85_stok_2011.csv", index=False)
log.info("report table:\n" + tab)
log.info("# done (D117, illustration, no conflict data)")
