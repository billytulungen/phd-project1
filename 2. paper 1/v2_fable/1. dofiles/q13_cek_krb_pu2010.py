"""
q13_cek_krb_pu2010.py  (v2_fable; deviation D129, logged BEFORE this code; DESCRIPTIVE, no conflict outcome used)
---------------------
Why do the PVMBG KRB classes and the 2010 PU hazard map (q12, D128) disagree, and is KRB contaminated by
earthquakes after the 2011 base year? Village level (PODES 2011 villages with a location).

 (1) Soil. 1{KRB = 4} and the KRB class (1-4) on NEHRP site classes from USGS Vs30 at the village point (q03):
     E < 180, D 180-360, C 360-760 (reference), B >= 760 m/s (USGS Vs30 has no village < 180: no E); with PU-class fixed effects (10 classes), then also
     province fixed effects. If KRB carries site amplification and PU (bedrock) does not, soft soil (D, E) raises
     KRB within a PU class. USGS Vs30 is a topographic-slope proxy, so "soft" also means "flat lowland".
 (2) Contamination. Observed ShakeMap shaking per village (q04a): number of events with MMI >= VI and
     sum of max(0, MMI - 5), in a pre window 2000-01-01..2010-12-31 and a post window 2011-01-01..2024-05-01.
     Each outcome is divided by its sample mean, then regressed on 1{KRB = 4} with PU-class FE (and province FE).
     If KRB only adds long-run hazard information, the relative coefficients pre and post are similar; if KRB
     encodes post-2011 events, post >> pre. Also: R^2 of post (and pre) shaking on KRB-class FE only, PU-class FE
     only, both; and leave-one-event-out for the five post events with the most villages at MMI >= VI.
     Villages without a q04a row for an event lie outside that event's grid (shaking below the grid extent):
     their count of MMI >= VI is a structural zero.
Inference: OLS, standard errors clustered by 2011 kabupaten (CR1). Shaking comes from few events, so these SEs
are descriptive only (no claim of design-based inference).

Input : 4. cleandata/{q03_atribut_desa_2011.parquet, q12_hazard_pu2010_desa.parquet, q04a_shakemap_desa_2011.parquet}
Output: 5. output/tables/q13_{1_tanah,2_kontaminasi,3_r2,4_buang_gempa,cek}.csv; 2. log/q13_cek_krb_pu2010.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q13_cek_krb_pu2010.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
log = K.get_log("q13_cek_krb_pu2010")
PRE = (pd.Timestamp("2000-01-01", tz="UTC"), pd.Timestamp("2011-01-01", tz="UTC"))
POST = (pd.Timestamp("2011-01-01", tz="UTC"), pd.Timestamp("2024-05-02", tz="UTC"))
VS_CUTS = [-np.inf, 180, 360, 760, np.inf]
VS_LAB = ["E <180", "D 180-360", "C 360-760", "B >=760"]
CEK = []


def cek(nama: str, nilai, lolos: bool, ket: str = "") -> None:
    """Record and assert a check."""
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(TAB / "q13_cek.csv", index=False)
    assert lolos, nama


def dummies(s: pd.Series, prefix: str, drop: str | None = None) -> pd.DataFrame:
    """Dummy columns; drop the given level (or the first) as reference."""
    d = pd.get_dummies(s.astype(str), prefix=prefix, dtype=float)
    ref = f"{prefix}_{drop}" if drop is not None else d.columns[0]
    return d.drop(columns=[ref])


def ols_cl(y: np.ndarray, X: pd.DataFrame, cl: np.ndarray) -> tuple[pd.Series, pd.Series, float]:
    """OLS with a constant and CR1 cluster-robust SE. Returns (b, se, R2)."""
    Xm = np.column_stack([np.ones(len(y)), X.to_numpy(float)])
    names = ["const"] + list(X.columns)
    XtX_inv = np.linalg.pinv(Xm.T @ Xm)
    b = XtX_inv @ Xm.T @ y
    u = y - Xm @ b
    S = pd.DataFrame(Xm * u[:, None]).groupby(cl).sum().to_numpy()
    n, k, g = len(y), Xm.shape[1], len(np.unique(cl))
    V = XtX_inv @ (S.T @ S) @ XtX_inv * (g / (g - 1)) * ((n - 1) / (n - k))
    r2 = 1 - (u @ u) / ((y - y.mean()) @ (y - y.mean()))
    return pd.Series(b, names), pd.Series(np.sqrt(np.diag(V)), names), r2


def r2_only(y: np.ndarray, X: pd.DataFrame) -> float:
    """R^2 of OLS with a constant."""
    Xm = np.column_stack([np.ones(len(y)), X.to_numpy(float)])
    b, *_ = np.linalg.lstsq(Xm, y, rcond=None)
    u = y - Xm @ b
    return 1 - (u @ u) / ((y - y.mean()) @ (y - y.mean()))


# ═════ data ═════════════════════════════════════════════════════════════════════════════════════════════════════
AT = pd.read_parquet(CLEAN / "q03_atribut_desa_2011.parquet",
                     columns=["code2011", "lon", "prov2011", "kab2011", "krb_maj", "vs30"])
HZ = pd.read_parquet(CLEAN / "q12_hazard_pu2010_desa.parquet", columns=["code2011", "hz_kelas"])
AT["code2011"] = AT.code2011.astype(str)
HZ["code2011"] = HZ.code2011.astype(str)
D = AT.merge(HZ, on="code2011", how="left", validate="1:1")
cek("q03 x q12 satu-satu", len(D), len(D) == len(AT))
D = D[D.lon.notna()].copy()                       # villages without any location: no KRB, no hazard, no shaking
log.info(f"villages with a location: {len(D):,}")
D = D.dropna(subset=["krb_maj", "hz_kelas"]).copy()   # both maps needed for the comparison
D["krb"] = D.krb_maj.astype(int)
D["hz"] = D.hz_kelas.astype(int)
D["krb4"] = (D.krb == 4).astype(float)
log.info(f"villages with KRB and PU class: {len(D):,}; KRB=4 share {D.krb4.mean():.3f}")

# ═════ (1) soil ═════════════════════════════════════════════════════════════════════════════════════════════════
T1 = D[np.isfinite(D.vs30) & (D.vs30 > 0)].copy()
T1["site"] = pd.cut(T1.vs30, VS_CUTS, labels=VS_LAB, right=False).astype(str)
log.info("villages by site class\n" + T1.site.value_counts().reindex(VS_LAB).to_string())
sh = T1.groupby(["hz", "site"]).krb4.mean().unstack().reindex(columns=VS_LAB)
sh.round(3).to_csv(TAB / "q13_1_tanah_porsi_krb4.csv")
log.info("share KRB=4 by PU class (rows) and site class (cols)\n" + sh.round(3).to_string())
rows = []
for yname in ("krb4", "krb"):
    for fe in ("PU", "PU + provinsi"):
        X = pd.concat([dummies(T1.site, "site", "C 360-760"), dummies(T1.hz, "hz")]
                      + ([dummies(T1.prov2011, "prov")] if fe != "PU" else []), axis=1)
        b, se, r2 = ols_cl(T1[yname].to_numpy(float), X, T1.kab2011.to_numpy())
        for v in [c for c in X.columns if c.startswith("site_")]:
            rows.append(dict(luaran=yname, fe=fe, kelas_tanah=v.replace("site_", ""), koef=b[v], se=se[v],
                             rata_luaran=T1[yname].mean(), n=len(T1), klaster=T1.kab2011.nunique(), r2=r2))
R1 = pd.DataFrame(rows)
R1.to_csv(TAB / "q13_1_tanah.csv", index=False)
log.info("soil regressions (ref = C 360-760)\n" + R1.round(4).to_string(index=False))

# ═════ (2) contamination ════════════════════════════════════════════════════════════════════════════════════════
SM = pd.read_parquet(CLEAN / "q04a_shakemap_desa_2011.parquet", columns=["event_id", "time_utc", "code2011", "mmi_mean"])
SM["code2011"] = SM.code2011.astype(str)
log.info(f"q04a rows {len(SM):,}; events {SM.event_id.nunique():,}; time {SM.time_utc.min()} .. {SM.time_utc.max()}")
SM = SM[SM.code2011.isin(D.code2011)]
SM["ge6"] = (SM.mmi_mean >= 6).astype(float)
SM["dose"] = np.maximum(0, SM.mmi_mean - 5)
SM["per"] = np.where((SM.time_utc >= PRE[0]) & (SM.time_utc < PRE[1]), "pra",
                     np.where((SM.time_utc >= POST[0]) & (SM.time_utc < POST[1]), "pasca", "luar"))
cek("semua baris q04a dalam jendela", int((SM.per == "luar").sum()), (SM.per == "luar").sum() == 0)
agg = SM.groupby(["code2011", "per"])[["ge6", "dose"]].sum().unstack("per").fillna(0.0)   # no row = outside grid
agg.columns = [f"{a}_{p}" for a, p in agg.columns]
D = D.merge(agg, left_on="code2011", right_index=True, how="left")
for c in ("ge6_pra", "ge6_pasca", "dose_pra", "dose_pasca"):
    D[c] = D[c].fillna(0.0)                      # structural zero: outside every event grid in that window
desc = D[["ge6_pra", "ge6_pasca", "dose_pra", "dose_pasca"]].agg(["mean", "std", "max"]).T
desc["porsi_desa_positif"] = [(D[c] > 0).mean() for c in desc.index]
log.info("shaking per village\n" + desc.round(4).to_string())
rows = []
for out in ("ge6", "dose"):
    for fe in ("PU", "PU + provinsi"):
        X = pd.concat([D[["krb4"]], dummies(D.hz, "hz")] + ([dummies(D.prov2011, "prov")] if fe != "PU" else []), axis=1)
        for per in ("pra", "pasca"):
            y = D[f"{out}_{per}"].to_numpy(float)
            m = y.mean()
            b, se, r2 = ols_cl(y / m, X, D.kab2011.to_numpy())
            rows.append(dict(luaran=out, periode=per, fe=fe, rata=m, koef_relatif=b["krb4"], se=se["krb4"],
                             n=len(D), klaster=D.kab2011.nunique()))
R2 = pd.DataFrame(rows)
R2.to_csv(TAB / "q13_2_kontaminasi.csv", index=False)
log.info("1{KRB=4} on shaking / mean, by window (PU-class FE)\n" + R2.round(4).to_string(index=False))

rows = []
for out in ("ge6", "dose"):
    for per in ("pra", "pasca"):
        y = D[f"{out}_{per}"].to_numpy(float)
        rows.append(dict(luaran=out, periode=per, r2_krb=r2_only(y, dummies(D.krb, "krb")),
                         r2_pu=r2_only(y, dummies(D.hz, "hz")),
                         r2_keduanya=r2_only(y, pd.concat([dummies(D.krb, "krb"), dummies(D.hz, "hz")], axis=1))))
R3 = pd.DataFrame(rows)
R3.to_csv(TAB / "q13_3_r2.csv", index=False)
log.info("R2 of shaking on map classes\n" + R3.round(4).to_string(index=False))

post = SM[(SM.per == "pasca") & (SM.ge6 == 1)]
top = post.groupby("event_id").agg(desa_ge6=("code2011", "nunique"), waktu=("time_utc", "min")).nlargest(5, "desa_ge6")
X = pd.concat([D[["krb4"]], dummies(D.hz, "hz")], axis=1)
rows = []
for ev, r in [("(semua)", None)] + list(top.iterrows()):
    drop = post[post.event_id == ev].groupby("code2011").ge6.sum() if r is not None else pd.Series(dtype=float)
    y = D.ge6_pasca.to_numpy(float) - D.code2011.map(drop).fillna(0).to_numpy(float)
    b, se, _ = ols_cl(y / y.mean(), X, D.kab2011.to_numpy())
    rows.append(dict(dibuang=ev, waktu=None if r is None else str(r.waktu.date()),
                     desa_ge6=None if r is None else int(r.desa_ge6), koef_relatif=b["krb4"], se=se["krb4"]))
R4 = pd.DataFrame(rows)
R4.to_csv(TAB / "q13_4_buang_gempa.csv", index=False)
log.info("leave-one-event-out, MMI>=VI count post / mean, PU-class FE\n" + R4.round(4).to_string(index=False))
log.info("# q13 done")
