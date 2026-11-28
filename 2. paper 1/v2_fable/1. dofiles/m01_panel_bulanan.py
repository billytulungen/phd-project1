"""
m01_panel_bulanan.py  (v2_fable; monthly design, PAP_bulanan_v1.md locked 13 Nov 2026 21:04, sha256 da4683e1...)
--------------------
Builds the episode x kecamatan x relative-month panel of the monthly design:
  exposure  : kecamatan (7-digit BPS code at the last PODES wave enumerated before the main shock) MMI = mean of the
              member villages' unit MMI (CAS26-R units, d01_satuan_episode_v3); kecamatan kept if >= 50% of its
              villages have an MMI; T >= 6, C in [4, 5), band 5-6 dropped; C same province (C_prov) or anywhere (C_all)
  contamination: another episode with kecamatan mean MMI >= 6 and main shock within +-24 (and +-12) months
  outcomes  : SNPK (shocks 2007-01-01 .. 2013-01-31, covered provinces): jenis_kek == 1 (conflict); broad = all
              incidents; communal = meta types 88881 resource, 88884 identity, 88885 vigilante
              ACLED (shocks 2017-01-01 .. 2023-11-08): disorder_type contains "Political violence"; broad = all but
              "Strategic developments"; geo_precision 1-2, nearest village unit within 25 km
  relative month m = floor((event date - main shock date) / 30.4375 days), window m in [-24, 23]
Output: 4. cleandata/m01_panel_bulanan.parquet, 5. output/tables/m01_episode_bulanan.csv; log 2. log/m01_panel_bulanan.log
"""
from __future__ import annotations

import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("m01_panel_bulanan")
assert (K.QR / "PAP_bulanan_v1.sha256").read_text().split()[0] == K.sha256(K.QR / "PAP_bulanan_v1.md"), "PAP changed"
MD = 30.4375
M_LO, M_HI = -24, 23
SNPK_PROV = {"11", "12", "18", "31", "32", "35", "36", "52", "53", "61", "62", "71", "72", "73", "81", "82", "91", "94"}
SNPK_ERA = (pd.Timestamp("2007-01-01"), pd.Timestamp("2012-12-31"))   # window +23 months must end in 2014 (fix 21:53)
ACLED_ERA = (pd.Timestamp("2017-01-01"), pd.Timestamp("2023-11-08"))
ENUM = K.ENUM_START

EPI = pd.read_parquet(K.CLEAN / "c11_episode_CAS26.parquet")
SE = pd.read_parquet(K.CLEAN / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "mmi"])
# main shock date for every episode: from the frozen shock file (episode main-event date)
SH = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet").groupby("ep").date.first()
EPI["main"] = EPI.ep.map(SH).fillna(EPI.start)
EPI["main"] = pd.to_datetime(EPI.main)
CW = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id"])
CW["code"] = CW.code.astype(str)


def era(d):
    if SNPK_ERA[0] <= d <= SNPK_ERA[1]:
        return "SNPK"
    if ACLED_ERA[0] <= d <= ACLED_ERA[1]:
        return "ACLED"
    return None


EPI["src"] = EPI.main.map(era)
cand = EPI[EPI.src.notna()].copy()
log.info(f"episodes with main shock in an era: {len(cand)} ({cand.src.value_counts().to_dict()})")


def kec_map(wave: int) -> pd.DataFrame:
    c = CW[CW.wave == wave][["code", "unit_id"]].copy()
    c["kec"] = c.code.str[:7]
    return c


def kec_mmi(mp: pd.DataFrame, ep: int) -> pd.DataFrame:
    """PAP §2: mean MMI over the distinct member village UNITS of the kecamatan (fix 21:53: was a mean over village
    codes, which counted split units several times, plus an unregistered >= 50% coverage rule, now removed)"""
    s = SE[SE.ep == ep].set_index("unit_id").mmi
    nd = mp.groupby("kec").code.size().rename("n_desa")
    x = mp[["kec", "unit_id"]].drop_duplicates().assign(mmi=lambda d: d.unit_id.map(s))
    g = x.groupby("kec").agg(n_satuan=("unit_id", "size"), n_mmi=("mmi", "count"), mmi=("mmi", "mean"))
    return g.join(nd)


rows, meta = [], []
for r in cand.itertuples():
    pre_idx = int(np.searchsorted(ENUM.to_numpy(), np.datetime64(r.main), side="right")) - 1
    pre_wave = K.WAVES[pre_idx]
    mp = kec_map(pre_wave)
    g = kec_mmi(mp, r.ep)
    g["prov"] = g.index.str[:2]
    if r.src == "SNPK":
        g = g[g.prov.isin(SNPK_PROV)]
    T = g[g.mmi >= 6]
    if len(T) == 0:
        continue
    provT = set(T.prov)
    g["grp"] = np.where(g.mmi >= 6, "T", np.where((g.mmi >= 4) & (g.mmi < 5), "C", None))
    g = g[g.grp.notna()].copy()
    g["c_prov"] = (g.grp == "T") | g.prov.isin(provT)
    # contamination by other episodes within +-24 / +-12 months
    g["contam24"] = False
    g["contam12"] = False
    for o in EPI[(EPI.ep != r.ep)].itertuples():
        dm = (o.main - r.main).days / MD
        if abs(dm) > 24:
            continue
        if (SE.ep == o.ep).sum() == 0:     # no unit MMI rows for this episode (outside ep 57-152)
            log.info(f"contamination: ep {r.ep} window holds ep {o.ep} without MMI rows; cannot contaminate")
            continue
        go = kec_mmi(mp, o.ep).reindex(g.index)
        hit = go.mmi >= 6
        g.loc[hit.fillna(False).to_numpy(), "contam24"] = True
        if abs(dm) <= 12:
            g.loc[hit.fillna(False).to_numpy(), "contam12"] = True
    g = g.reset_index()
    g["ep"] = r.ep; g["src"] = r.src; g["main"] = r.main; g["pre_wave"] = pre_wave
    rows.append(g)
    meta.append(dict(ep=r.ep, src=r.src, main=r.main.date(), mag=r.mag, pre_wave=pre_wave,
                     nT=int(((g.grp == "T") & ~g.contam24).sum()),
                     nC_prov=int(((g.grp == "C") & g.c_prov & ~g.contam24).sum()),
                     nC_all=int(((g.grp == "C") & ~g.contam24).sum())))
KE = pd.concat(rows, ignore_index=True)
ME = pd.DataFrame(meta)
ME["masuk_utama"] = (ME.nT >= 5) & (ME.nC_prov >= 5)
log.info("episodes with any T kecamatan:\n" + ME.to_string(index=False))

# ── outcomes ──────────────────────────────────────────────────────────────────────────────────────────────
fs = sorted(glob.glob(str(K.P.parent / "0. dataset/non-gis/SNPK/DATA SNPK *.dta")))
S = pd.concat([pd.read_stata(f, convert_categoricals=False,
                             columns=["tanggal_kejadian", "kodebpsprop", "kodebpskec1", "jenis_kek",
                                      "meta_tp_kek1_new", "kil_total"])
               for f in fs], ignore_index=True)
S["date"] = pd.to_datetime(S.tanggal_kejadian, format="%d/%m/%Y", errors="coerce")
kc = pd.to_numeric(S.kodebpskec1, errors="coerce")
S["kec"] = kc.where(kc > 0).astype("Int64").astype(str).where(kc > 0)   # code 0 = "TIDAK ADA" (district only): missing
S["prov"] = pd.to_numeric(S.kodebpsprop, errors="coerce").astype("Int64").astype(str)
log.info(f"SNPK incidents {len(S)}; date parsed {S.date.notna().mean():.4f}; kecamatan code present (non-zero) "
         f"{S.kec.notna().mean():.4f}")
S["y_main"] = (S.jenis_kek == 1).astype(int)
S["y_broad"] = 1
S["y_komunal"] = S.meta_tp_kek1_new.isin([88881, 88884, 88885]).astype(int)

A = pd.read_csv(K.P.parent / "0. dataset/konflik/acled_global/acled_global_1997-01-01_2025-11-08_unduh_2026-11-08.csv.gz",
                usecols=["event_id_cnty", "event_date", "country", "disorder_type", "latitude", "longitude",
                         "geo_precision"], low_memory=False)
A = A[(A.country == "Indonesia") & (A.geo_precision <= 2)].copy()
A["date"] = pd.to_datetime(A.event_date)
A["y_main"] = A.disorder_type.str.contains("Political violence").astype(int)
A["y_broad"] = (A.disorder_type != "Strategic developments").astype(int)
A["y_komunal"] = np.nan
U = pd.read_parquet(K.CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lon", "lat"]).dropna()


def xyz(lon, lat):
    lo, la = np.deg2rad(lon), np.deg2rad(lat)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


tree = cKDTree(xyz(U.lon.to_numpy(), U.lat.to_numpy()))
dist, idx = tree.query(xyz(A.longitude.to_numpy(), A.latitude.to_numpy()))
A["unit_id"] = np.where(dist * 6371.0 <= 25.0, U.unit_id.to_numpy()[idx], None)
log.info(f"ACLED Indonesia events (geo_precision <= 2) {len(A)}; within 25 km of a village unit "
         f"{A.unit_id.notna().mean():.4f}; political violence {A.y_main.sum()}")

panels, match = [], []
months = np.arange(M_LO, M_HI + 1)
for (ep, src), g in KE.groupby(["ep", "src"]):
    main = g.main.iloc[0]
    lo, hi = main + pd.Timedelta(days=M_LO * MD), main + pd.Timedelta(days=(M_HI + 1) * MD)
    if src == "SNPK":
        ev = S[(S.date >= lo) & (S.date < hi) & S.prov.isin(set(g.prov))].copy()
        allkec = set(kec_map(g.pre_wave.iloc[0]).kec)
        match.append(dict(ep=ep, src=src, kejadian_jendela=len(ev), pangsa_kode_kec_nol=float(ev.kec.isna().mean()),
                          pangsa_tertaut_kecamatan=float(ev.kec.isin(allkec).mean())))
        ev = ev[ev.kec.isin(set(g.kec))]
    else:
        ev_all = A[(A.date >= lo) & (A.date < hi)]
        ev = ev_all[ev_all.unit_id.notna()].copy()
        mp = kec_map(g.pre_wave.iloc[0])
        u2k = mp.groupby("unit_id").kec.agg(lambda s: s.mode().iloc[0])
        ev["kec"] = ev.unit_id.map(u2k)
        match.append(dict(ep=ep, src=src, kejadian_jendela=len(ev_all), pangsa_kode_kec_nol=np.nan,
                          pangsa_tertaut_kecamatan=float(ev.kec.notna().sum() / max(len(ev_all), 1))))
        ev = ev[ev.kec.isin(set(g.kec))]
    ev["m"] = np.floor((ev.date - main).dt.days / MD).astype(int)
    ev = ev[(ev.m >= M_LO) & (ev.m <= M_HI)]
    agg = ev.groupby(["kec", "m"]).agg(n_main=("y_main", "sum"), n_broad=("y_broad", "sum"),
                                       n_komunal=("y_komunal", "sum")).reset_index()
    grid = pd.MultiIndex.from_product([g.kec.unique(), months], names=["kec", "m"]).to_frame(index=False)
    pnl = grid.merge(agg, on=["kec", "m"], how="left").fillna({"n_main": 0, "n_broad": 0})
    if src == "SNPK":
        pnl["n_komunal"] = pnl.n_komunal.fillna(0)
    pnl = pnl.merge(g[["kec", "grp", "c_prov", "contam24", "contam12", "mmi", "n_desa", "n_satuan", "prov"]], on="kec")
    pnl["ep"] = ep; pnl["src"] = src
    panels.append(pnl)
PN = pd.concat(panels, ignore_index=True)
for c in ("main", "broad", "komunal"):
    PN[f"y_{c}"] = (PN[f"n_{c}"] > 0).astype(float).where(PN[f"n_{c}"].notna())
PN.to_parquet(K.CLEAN / "m01_panel_bulanan.parquet", index=False)
MT = pd.DataFrame(match)
ME = ME.merge(MT, on=["ep", "src"], how="left")
ME.to_csv(K.TAB / "m01_episode_bulanan.csv", index=False)
log.info("location match per episode (SNPK: window events in episode provinces by kodebpsprop; share with code 0 and "
         "share whose kecamatan code exists at the pre wave; ACLED: all window events nationwide, share assigned to a "
         "kecamatan):\n" + MT.round(3).to_string(index=False))
log.info(f"panel rows {len(PN)}; episodes {PN.ep.nunique()}; main-sample episodes {int(ME.masuk_utama.sum())} "
         f"({ME[ME.masuk_utama].src.value_counts().to_dict()})")
log.info("# done")
