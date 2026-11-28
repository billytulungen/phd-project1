"""
p25_keterbandingan_promotor.py  (v2_fable; deviation D62, logged in log_deviasi_v3.md before this code)
------------------------------
Are high- and low-exposure units comparable under the promotor's index (since 1990, p17)? Panel B11 (17,505 balanced
high-hazard units, waves 2011-2024). Characteristics: 13 of 2005 (d24) plus the mass-fight report in 2005 and 2008.
 (1) descriptive: means by tercile of the unit's mean index 2011-2024; standardized top-bottom gap, raw and within
     province;
 (2) Borusyak-Hull balance: each standardized characteristic on the unit mean of the recentred index (index - mu),
     province effects; randomization inference over 2,000 S3 draws (seed 20261207), joint statistic = sum of squared
     draw-standardized coefficients;
 (3) trajectory balance (what TWFE with unit effects relies on): the two-way demeaned index (unit and province x wave)
     regressed on characteristic x (wave index - mean); joint RI statistic as in (2).
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p17_perlakuan_tiga_v4.parquet, p04_ide3_krb_B11.dta,
        d24_kovariat2005_v3.dta, p01_panel_seimbang_2005_2024.parquet, d10_panel_paparan_v3_vi.dta}
Output: 5. output/tables/p25_keterbandingan_promotor.csv; 2. log/p25_keterbandingan_promotor.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p25_keterbandingan_promotor.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p25_keterbandingan_promotor")
NDRAW, SEED = 2000, 20261207
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "y"])
units = np.sort(S.uid.unique())
prov = S.drop_duplicates("uid").set_index("uid").prov.reindex(units).to_numpy()
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV].reindex(units)
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05[B05.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y").reindex(units)
X["konflik_2005"], X["konflik_2008"] = pre[2005].to_numpy(), pre[2008].to_numpy()
CHAR = list(X.columns)
ok = X.notna().all(axis=1).to_numpy()
log.info(f"units {len(units):,}; with all characteristics {int(ok.sum()):,}")
Xs = ((X - X.mean()) / X.std(ddof=1)).to_numpy()[ok]
pv = prov[ok]


def within(a: np.ndarray, g: np.ndarray) -> np.ndarray:
    return a - pd.DataFrame(a).groupby(g).transform("mean").to_numpy() if a.ndim == 2 else \
        a - pd.Series(a).groupby(g).transform("mean").to_numpy()


Xw = within(Xs, pv)

Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
cols = [WAVES.index(w) for w in (2011, 2014, 2018, 2021, 2024)]
rows = pd.Index(UID).get_indexer(units)
assert (rows >= 0).all()
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
KD = np.empty((len(units), len(tq)), np.float32)
for i0 in range(0, len(units), 2000):
    sl = slice(i0, min(i0 + 2000, len(units)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    KD[sl] = (mag[None, :] / np.maximum(d, 10.0) ** 2).astype(np.float32)


def index(t: np.ndarray) -> np.ndarray:
    W = np.zeros((len(t), len(cols)), np.float32)
    for j, c in enumerate(cols):
        age = (EN[c] - t) / 365.25
        m = (age > 0) & (age <= 15)
        W[m, j] = 2.0 ** (-age[m] / 6)
    return (KD @ W).astype(float)


E0 = index(tq)
P17 = pd.read_parquet(K.CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "prom", "mu_prom"])
ref = P17.pivot(index="uid", columns="wave", values="prom").reindex(index=units, columns=[2011, 2014, 2018, 2021, 2024])
assert np.nanmax(np.abs(ref.to_numpy() - E0) / ref.to_numpy()) < 1e-5
MU = P17.pivot(index="uid", columns="wave", values="mu_prom").reindex(index=units, columns=[2011, 2014, 2018, 2021, 2024]).to_numpy()

# (1) descriptive
mE = E0.mean(1)
terc = pd.qcut(mE, 3, labels=["rendah", "sedang", "tinggi"])
D = pd.DataFrame(X.to_numpy(), columns=CHAR, index=units)
desc = D.groupby(np.asarray(terc)).mean().T
sd = D.std(ddof=1)
desc["beda_baku_tinggi_rendah"] = (desc["tinggi"] - desc["rendah"]) / sd
Dw = pd.DataFrame(Xw, columns=CHAR)
tw = np.asarray(terc)[ok]
desc["beda_baku_dalam_provinsi"] = (Dw[tw == "tinggi"].mean() - Dw[tw == "rendah"].mean()).to_numpy() / 1.0
log.info("(1) means by tercile of mean index 2011-2024; standardized gaps (raw; within province, in SD units):\n"
         + desc.round(3).to_string())

# (2) and (3)
tidx = np.arange(len(cols), dtype=float)
tidx -= tidx.mean()


def stat2(E: np.ndarray) -> np.ndarray:
    x = (E - MU).mean(1)[ok]
    x = within(x, pv)
    return (Xw * x[:, None]).sum(0) / (x * x).sum()


def stat3(E: np.ndarray) -> np.ndarray:
    e = E[ok] - E[ok].mean(1, keepdims=True)
    e = e - pd.DataFrame(e).groupby(pv).transform("mean").to_numpy()      # unit and province x wave demeaned
    # regress on characteristic x wave trend, one characteristic at a time
    out = []
    for j in range(Xs.shape[1]):
        r = Xw[:, [j]] * tidx[None, :]
        r = r - r.mean(1, keepdims=True)
        r = r - pd.DataFrame(r).groupby(pv).transform("mean").to_numpy()
        out.append(float((e * r).sum() / (r * r).sum()))
    return np.array(out)


o2, o3 = stat2(E0), stat3(E0)
heads = np.unique(seq)
head_zone = zones[heads]
offset = tq - tq[seq]
pos_of_head = {hh: n for n, hh in enumerate(heads)}
member_head = np.array([pos_of_head[hh] for hh in seq])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}
rng = np.random.default_rng(SEED)
D2, D3 = [], []
for b in range(NDRAW):
    hs = tq[heads].copy()
    for idx in head_by_zone.values():
        hs[idx] = tq[heads][rng.permutation(idx)]
    Eb = index(hs[member_head] + offset)
    D2.append(stat2(Eb)), D3.append(stat3(Eb))
    if (b + 1) % 500 == 0:
        log.info(f"  {b + 1}/{NDRAW} draws")
D2, D3 = np.array(D2), np.array(D3)
rows_out = []
for nm, o, Dd in (("BH_rekentering", o2, D2), ("lintasan_tren", o3, D3)):
    m, s = Dd.mean(0), Dd.std(0, ddof=1)
    p = (np.abs(Dd - m) >= np.abs(o - m) - 1e-15).mean(0)
    for j, c in enumerate(CHAR):
        rows_out.append(dict(uji=nm, karakteristik=c, koef=o[j], rata_tarikan=m[j], sd_tarikan=s[j], z=(o[j] - m[j]) / s[j],
                             p_ri=p[j], beda_baku_mentah=desc.loc[c, "beda_baku_tinggi_rendah"]))
    J = (((o - m) / s) ** 2).sum()
    Jb = (((Dd - m) / s) ** 2).sum(1)
    rows_out.append(dict(uji=nm, karakteristik="GABUNGAN", koef=J, p_ri=float((Jb >= J - 1e-12).mean())))
R = pd.DataFrame(rows_out)
R.to_csv(K.TAB / "p25_keterbandingan_promotor.csv", index=False)
with pd.option_context("display.width", 200):
    log.info("(2) recentred-index balance and (3) trajectory balance, RI over S3 draws:\n" + R.round(3).to_string(index=False))
log.info("# done")
