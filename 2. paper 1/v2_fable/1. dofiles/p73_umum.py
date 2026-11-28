"""
p73_umum.py  (v2_fable; deviations D104/D104a and D105/D105a; shared pieces of p73c and p74; NO conflict data)
-----------
Catalogue, zone/regime, sequences, Allen formula, sample units and the kernel/draw machinery, all obtained by
executing segments of the existing scripts (p12: Slab2 zone and STREC regime; p14: Gardner-Knopoff; p62/p04c: Allen
IPE; p56: Kern, w_gmpe, draw; p66: w_new), not by retyping them. Dates are those of schedule v2 (p70_jadwal_v2_inj).
The only project files read are the catalogue folders, p17 kernel file (unit ids and points) and p17 flags.
Importing this module computes nothing heavy and writes nothing.
"""
import glob
import hashlib
import re
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
import d00_konfig_v3 as K  # noqa: E402
import p70_jadwal_v2_inj as INJ  # noqa: E402

T0 = pd.Timestamp("1990-01-01")
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
EN = np.array([float((pd.Timestamp(INJ.JADWAL_V2[w]) - T0).days) for w in WAVES])
T_MULAI = float((pd.Timestamp("2000-01-01") - T0).days)
HALF, THR = 6.0, 5.0
B11 = [2011, 2014, 2018, 2021, 2024]
cB = [WAVES.index(w) for w in B11]
cP = [c - 1 for c in cB]
NW5 = len(cB)
DEC = 2.0 ** (-(EN[cB] - EN[cP]) / 365.25 / HALF)
SG1, SG2, SG3 = 0.82, 0.37, 22.9                                   # Allen et al. (2012) Table 3, Rhyp (as p72)
KOTAK_LAMA = dict(lat=(-12.0, 7.0), lon=(94.0, 142.0))
P12 = (HERE / "p12_paparan_gmpe.py").read_text()
P14 = (HERE / "p14_paparan_v41.py").read_text()
P56 = (HERE / "p56_indeks_v6_g2.py").read_text()
P62 = (HERE / "p62_indeks_allen.py").read_text()
P66 = (HERE / "p66_cek_pra_pap.py").read_text()


def katalog(folder: Path) -> pd.DataFrame:
    """All earthquakes of a ComCat download folder (manifest hashes checked), sorted by time."""
    man = pd.read_csv(folder / "manifest.csv")
    for _, r in man.iterrows():
        assert hashlib.sha256((folder / r.file).read_bytes()).hexdigest() == r.sha256, r.file
    E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(folder / "[12]*.csv")))], ignore_index=True)
    E["time"] = pd.to_datetime(E.time, utc=True).dt.tz_localize(None)
    E = E[E.type == "earthquake"].drop_duplicates("id").sort_values("time").reset_index(drop=True)
    return E


def kernel_katalog(E: pd.DataFrame) -> pd.DataFrame:
    """The index catalogue: M >= 5, 1990-01-01 to the 2024 enumeration start (as p14), with zone, regime, sequence."""
    E5 = E[(E.mag >= 5.0) & (E.time >= T0) & (E.time < T0 + pd.Timedelta(days=float(EN[-1])))].sort_values("time").reset_index(drop=True)
    with tempfile.TemporaryDirectory() as td:
        ns = dict(np=np, pd=pd, glob=glob, zipfile=zipfile, rasterio=rasterio, E=E5, SCR=Path(td), INP=K.INPUT)
        for pat in (r"^SLABS = \[.*\]$", r"^DD_INTERF, DD_INTRA, NOSLAB_CRUST = .*$"):
            exec(re.search(pat, P12, re.M).group(0), ns)
        exec(compile(P12[P12.index("SCR.mkdir(parents=True, exist_ok=True)"):P12.index('log.info(f"quakes {len(E):,}: with a slab model')],
                     "p12_zone_regime", "exec"), ns)
    nsg = dict(np=np, E=E5)
    exec(compile(P14[P14.index("mag, tdays = E.mag.to_numpy()"):P14.index('sz = E.groupby("seq").size()')], "p14_gk", "exec"), nsg)
    E5["tq"] = ((E5.time.to_numpy() - np.datetime64(T0)) / np.timedelta64(1, "D")).astype(float)
    E5["luar_kotak_lama"] = ~(E5.latitude.between(*KOTAK_LAMA["lat"]) & E5.longitude.between(*KOTAK_LAMA["lon"]))
    return E5


def allen_ipe():
    """ipe(mag, r_hypo) of p04c through the p62 segment (coefficients checked against the stored OpenQuake source)."""
    ns = dict(K=K, HERE=HERE, hashlib=hashlib, re=re, np=np, pd=pd, cek=lambda *a, **k: None,
              log=type("L", (), {"info": staticmethod(lambda *a, **k: None)})())
    exec(compile(P62[P62.index("# ── Allen, Wald & Worden (2012) Rhypo"):P62.index("# ── kernel: all unit x quake pairs")], "p62_allen", "exec"), ns)
    return ns["ipe"]


def satuan() -> dict:
    """The 17,505 balanced KRB 4 units flagged in p17 (no outcome file): internal id and point, in radians."""
    Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
    fl = (pd.read_parquet(K.CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "krb_high", "seimbang"])
          .query("wave == 2011").set_index("uid").reindex(Z["uid"]))
    rows = np.flatnonzero(fl.seimbang.to_numpy() == 1)
    assert len(rows) == 17505 and (fl.krb_high.to_numpy()[rows] == 1).all()
    return dict(uid=Z["uid"][rows], lat_r=np.radians(Z["ulat"][rows]), lon_r=np.radians(Z["ulon"][rows]))


def pasangan(lat_r: np.ndarray, lon_r: np.ndarray, E5: pd.DataFrame, ipe, mcap: float | None = None, chunk: int = 300):
    """Yields (quake indices, hypocentral R, MMI_hat) for all points x a chunk of quakes; distance lines as p62."""
    qlat, qlon = np.radians(E5.latitude.to_numpy()), np.radians(E5.longitude.to_numpy())
    mag, dep = E5.mag.to_numpy(), E5.depth.to_numpy()
    if mcap is not None:
        mag = np.minimum(mag, mcap)
    for j0 in range(0, len(E5), chunk):
        jq = np.arange(j0, min(j0 + chunk, len(E5)))
        hh = (np.sin((qlat[None, jq] - lat_r[:, None]) / 2) ** 2
              + np.cos(lat_r[:, None]) * np.cos(qlat[None, jq]) * np.sin((qlon[None, jq] - lon_r[:, None]) / 2) ** 2)
        rep = np.maximum(2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(hh, 0, 1))), 0.1)
        R = np.sqrt(rep ** 2 + dep[None, jq] ** 2)
        yield jq, R, ipe(np.broadcast_to(mag[None, jq], rep.shape), R)


def kernel_allen(lat_r, lon_r, E5, ipe, mcap=None, rmax=None) -> sparse.csr_matrix:
    """max(0, MMI_hat - 5) for pairs with MMI_hat > 5 (candidate A; with mcap and rmax candidate B)."""
    ai, aj, av = [], [], []
    for jq, R, ma in pasangan(lat_r, lon_r, E5, ipe, mcap):
        ok = ma > THR if rmax is None else (ma > THR) & (R <= rmax)
        a_, b_ = np.nonzero(ok)
        ai.append(a_), aj.append(jq[b_]), av.append(ma[a_, b_] - THR)
    return sparse.csr_matrix((np.concatenate(av), (np.concatenate(ai), np.concatenate(aj))), shape=(len(lat_r), len(E5)))


def lampaui(m: np.ndarray, R: np.ndarray) -> np.ndarray:
    """Candidate D: E[max(0, I - 5)] with I ~ N(m, sigma(R)), sigma of Allen Table 3."""
    s = SG1 + SG2 / (1.0 + (R / SG3) ** 2)
    d = (m - THR) / s
    return s * stats.norm.pdf(d) + (m - THR) * stats.norm.cdf(d)


def mesin(E5: pd.DataFrame) -> dict:
    """Kern class, weights and the S3 draw of p56 bound to this catalogue."""
    seq, tq, zones, mag = E5.seq.to_numpy(), E5.tq.to_numpy(), E5.zone.to_numpy().astype(str), E5.mag.to_numpy()
    sq_codes, SIDX = np.unique(seq, return_inverse=True)
    nk = dict(np=np, SIDX=SIDX)
    exec(compile(P56[P56.index("class Kern:"):P56.index("def w_gmpe(t")], "p56_kern", "exec"), nk)
    nw = dict(np=np, EN=EN, T_MULAI=T_MULAI)
    exec(compile(P56[P56.index("def w_gmpe(t"):P56.index("def w_prom(t")], "p56_w", "exec"), nw)
    nd = dict(np=np, seq=seq, tq=tq, zones=zones)
    exec(compile(P56[P56.index("heads = np.unique(seq)"):P56.index("OBS = {k: kern.waves(wf(tq))")], "p56_draw", "exec"), nd)
    nn = dict(np=np, NW5=NW5, cB=cB, EN=EN, T_MULAI=T_MULAI)
    exec(compile(P66[P66.index("def w_new(t"):P66.index("def w_all(t")], "p66_w_new", "exec"), nn)
    label = np.array([f"M{mag[j]:.1f} {T0 + pd.Timedelta(days=float(tq[j])):%Y-%m} {zones[j]}" for j in sq_codes])
    return dict(Kern=nk["Kern"], w_gmpe=nw["w_gmpe"], draw=nd["draw"], w_new=nn["w_new"], heads=nd["heads"], SIDX=SIDX,
                sq_codes=sq_codes, label=label, tq=tq, zones=zones, mag=mag, seq=seq)
