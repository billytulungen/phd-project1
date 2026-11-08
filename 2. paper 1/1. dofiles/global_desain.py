"""
global_desain.py
----------------
Modul bersama desain global: membangun sampel (urutan gempa, sel jejak per pita, sel cincin luar, sel tetangga,
pasangan pencemar) dan menghitung estimand kontras di dalam urutan pada tanggal tertentu. Dipakai oleh gerbang G2
(tanggal plasebo saja) dan estimasi G4 (tanggal aktual, hanya bila PAP sudah beku: lihat `pap_beku()`).

Definisi (PAP v1, bagian 3):
  - Urutan Gardner-Knopoff (g1_02). Jejak urutan = MMI maksimum per sel atas semua gempa anggota.
  - Urutan layak: >= 1 sel jejak MMI >= 7 berpenduduk di negara sasaran (non-OECD; varian B: semua negara), bulan
    gempa utama 1992-01..2022-12.
  - Pita sel jejak: C = 4 <= MMI < 6 (terasa), VI = 6 <= MMI < 7, T = MMI >= 7 (VII = 7-8, VIII = >= 8).
    R = cincin luar: sel daratan negara sasaran yang bertetangga (8 arah) dengan sel jejak tetapi tidak ada di jejak.
    Tetangga = sel C yang bertetangga dengan sel T urutan yang sama; jauh = sel C lainnya.
  - Sel dibuang dari urutan s bila terguncang MMI >= 6 oleh urutan lain dalam +-36 bulan dari s.
  - Estimand: rata-rata atas urutan (bobot sama) dari selisih rata-rata kelompok A dan B dalam perubahan luaran
    (jendela sesudah dikurangi jendela pra), memakai urutan yang punya kedua kelompok.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
QR = PROJECT_ROOT / "quality_reports"
M0, M1 = pd.Period("1989-01", "M"), pd.Period("2025-12", "M")
NM = (M1 - M0).n + 1
LO, HI = 36, NM - 1 - 36
CLEAN = 36
PRONE_FROM, PRONE_TO = -120, -37
OECD = {"AUS", "AUT", "BEL", "CAN", "CHL", "COL", "CRI", "CZE", "DNK", "EST", "FIN", "FRA", "DEU", "GRC", "HUN",
        "ISL", "IRL", "ISR", "ITA", "JPN", "KOR", "LVA", "LTU", "LUX", "MEX", "NLD", "NZL", "NOR", "POL", "PRT",
        "SVK", "SVN", "ESP", "SWE", "CHE", "TUR", "GBR", "USA"}


def pap_beku() -> bool:
    """True only if PAP_v1.md exists and matches the SHA-256 recorded at freezing."""
    pap, rec = QR / "PAP_v1.md", QR / "PAP_v1.sha256"
    if not (pap.exists() and rec.exists()):
        return False
    return hashlib.sha256(pap.read_bytes()).hexdigest() == rec.read_text().split()[0]


def month_index(t) -> int:
    return (pd.Period(t, "M") - M0).n


def unit_of(gid: np.ndarray, res: str) -> np.ndarray:
    if res == "0.5":
        return gid
    r, c = (gid - 1) // 720, (gid - 1) % 720
    return (r // 2) * 360 + (c // 2) + 1


def neighbours(units: np.ndarray, res: str) -> pd.DataFrame:
    """Queen neighbours (8) of each unit; longitude wraps."""
    ncol = 720 if res == "0.5" else 360
    nrow = 360 if res == "0.5" else 180
    r, c = (units - 1) // ncol, (units - 1) % ncol
    out = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            rr, cc = r + dr, (c + dc) % ncol
            ok = (rr >= 0) & (rr < nrow)
            out.append(pd.DataFrame({"unit": units[ok], "nb": rr[ok] * ncol + cc[ok] + 1}))
    return pd.concat(out, ignore_index=True)


def haversine_km(lat1, lon1, lat2, lon2):
    p = np.pi / 180
    a = (np.sin((lat2 - lat1) * p / 2) ** 2
         + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2)
    return 2 * 6371 * np.arcsin(np.sqrt(a))


@dataclass
class Sampel:
    res: str
    rows: pd.DataFrame                  # one row per (sequence, unit) in the analysis sample
    seqs: pd.DataFrame                  # eligible sequences (index = seq position s)
    units: np.ndarray
    pairs: pd.DataFrame                 # contamination pairs
    cache: dict = field(default_factory=dict)


def bangun(res: str = "0.5", semua_negara: bool = False) -> Sampel:
    """Build the analysis sample. Reads exposure and cell attributes only (no outcome)."""
    E = pd.read_parquet(CD / "global_gempa.parquet")
    X = pd.read_parquet(CD / "global_paparan_sel_gempa.parquet", columns=["id", "gid", "mmi_max", "pop", "iso3", "seq_id"])
    A = pd.read_parquet(CD / "global_atribut_sel.parquet")
    F = X.groupby(["seq_id", "gid"]).agg(mmi=("mmi_max", "max"), pop=("pop", "max"), iso3=("iso3", "first")).reset_index()
    if res == "1":
        F["unit"] = unit_of(F.gid.to_numpy(), "1")
        F = F.sort_values("pop", ascending=False).groupby(["seq_id", "unit"]).agg(
            mmi=("mmi", "max"), pop=("pop", "sum"), iso3=("iso3", "first")).reset_index()
        A["unit"] = unit_of(A.gid.to_numpy(), "1")
        Au = A.sort_values("pop", ascending=False).groupby("unit").agg(
            pop_cell=("pop", "sum"), iso3_cell=("iso3", "first"), lat=("lat", "mean"), lon=("lon", "mean"),
            land_share=("land_share", "mean")).reset_index()
    else:
        F["unit"] = F.gid
        Au = A.rename(columns={"gid": "unit", "pop": "pop_cell", "iso3": "iso3_cell"})[
            ["unit", "pop_cell", "iso3_cell", "lat", "lon", "land_share"]]
    main = E[E.is_main].set_index("id")
    F["month"] = F.seq_id.map({s: month_index(main.loc[s, "time"]) for s in F.seq_id.unique()})
    target = (lambda iso: pd.Series(True, index=iso.index)) if semua_negara else (lambda iso: ~iso.isin(OECD))
    F["target"] = target(F.iso3)
    first = F.groupby("seq_id").month.first()
    elig = F[(F.mmi >= 7) & (F["pop"] > 0) & F.target].seq_id.unique()
    m = first.loc[elig]
    S = list(m[(m >= LO) & (m <= HI)].index)
    sidx = pd.Series(np.arange(len(S)), index=S)
    # sequence table
    ev = E[E.seq_id.isin(S) & E.has_grid].sort_values("grid_maxmmi", ascending=False).drop_duplicates("seq_id")
    seqs = pd.DataFrame(index=pd.Index(S, name="seq_id"))
    seqs["month"] = first.loc[S]
    seqs["time"] = main.loc[S, "time"]
    seqs["mag"] = main.loc[S, "mag"]
    seqs["lat"], seqs["lon"] = main.loc[S, "lat"], main.loc[S, "lon"]
    seqs["place"] = main.loc[S, "place"]
    seqs["era"] = ev.set_index("seq_id").era.reindex(S)
    seqs = seqs.reset_index()
    # footprint rows in target countries
    R = F[F.seq_id.isin(S) & F.target & (F.mmi >= 4)].copy()
    R["band"] = np.select([R.mmi >= 8, R.mmi >= 7, R.mmi >= 6], ["VIII", "VII", "VI"], "C")
    # outer ring: land target-country units adjacent to any footprint unit (any country) of the sequence, not in it
    if res == "0.5":
        allfp = F[F.seq_id.isin(S)][["seq_id", "unit"]]
        nb = neighbours(np.unique(allfp.unit.to_numpy()), res)
        ring = allfp.merge(nb, on="unit")[["seq_id", "nb"]].rename(columns={"nb": "unit"}).drop_duplicates()
        ring = ring.merge(allfp.assign(infp=1), on=["seq_id", "unit"], how="left")
        ring = ring[ring.infp.isna()].drop(columns="infp")
        ring = ring.merge(Au[["unit", "iso3_cell"]], on="unit")          # land cells only
        ring = ring[target(ring.iso3_cell)].drop(columns="iso3_cell")
        ring["mmi"], ring["band"] = np.nan, "R"
        ring["month"] = ring.seq_id.map(seqs.set_index("seq_id").month)
        R = pd.concat([R, ring], ignore_index=True)
    R = R.merge(Au, on="unit", how="left")
    R["pop"] = R["pop"].fillna(R.pop_cell)
    R["T"] = R.band.isin(["VII", "VIII"])
    # neighbour flag for C cells
    Tset = R[R["T"]][["seq_id", "unit"]]
    nbT = Tset.merge(neighbours(np.unique(Tset.unit.to_numpy()), res), on="unit")[["seq_id", "nb"]]
    nbT = nbT.rename(columns={"nb": "unit"}).drop_duplicates().assign(nbT=True)
    R = R.merge(nbT, on=["seq_id", "unit"], how="left")
    R["nbT"] = R.nbT.fillna(False).astype(bool) & (R.band == "C")
    R["s"] = sidx.loc[R.seq_id].to_numpy()
    sq = seqs.set_index("seq_id")
    R["dist_km"] = haversine_km(R.lat.to_numpy(), R.lon.to_numpy(), sq.loc[R.seq_id, "lat"].to_numpy(),
                                sq.loc[R.seq_id, "lon"].to_numpy())
    units = np.sort(R.unit.unique())
    R["g"] = pd.Series(np.arange(len(units)), index=units).loc[R.unit].to_numpy()
    R = R.reset_index(drop=True)
    # contamination: another sequence (any country, any eligibility) with MMI >= 6 at the unit
    C6 = F[F.mmi >= 6][["seq_id", "unit", "month"]].rename(columns={"seq_id": "r", "month": "r_month"})
    P = R[["seq_id", "unit"]].reset_index().rename(columns={"index": "row"}).merge(C6, on="unit")
    P = P[P.r != P.seq_id].copy()
    P["r_s"] = P.r.map(sidx).fillna(-1).astype(int)
    return Sampel(res, R, seqs, units, P.reset_index(drop=True))


def luaran(S: Sampel, col: str, kind: str = "ind") -> np.ndarray:
    """Cumulative unit-month outcome for the sample units: 'ind' = >= 1 event, 'count' = events."""
    key = (col, kind)
    if key in S.cache:
        return S.cache[key]
    O = pd.read_parquet(CD / "global_luaran_sel_bulan.parquet", columns=["priogrid_gid", "ym", col])
    O = O[O[col] > 0].copy()
    O["unit"] = unit_of(O.priogrid_gid.to_numpy(), S.res)
    O = O[O.unit.isin(S.units)]
    O["mi"] = O.ym.map(month_index)
    O = O[(O.mi >= 0) & (O.mi < NM)].groupby(["unit", "mi"])[col].sum().reset_index()
    upos = pd.Series(np.arange(len(S.units)), index=S.units)
    Y = np.zeros((len(S.units), NM), dtype=np.int64)
    Y[upos.loc[O.unit].to_numpy(), O.mi.to_numpy()] = (O[col] > 0).astype(int) if kind == "ind" else O[col]
    cs = np.zeros((len(S.units), NM + 1), dtype=np.int64)
    cs[:, 1:] = np.cumsum(Y, axis=1)
    S.cache[key] = cs
    return cs


class Tanggal:
    """Per-row quantities at a given assignment of sequence dates."""

    def __init__(self, S: Sampel, dates: np.ndarray, actual_ok: bool = False, hanya_paparan: bool = False):
        actual = S.seqs.month.to_numpy()
        self.hanya_paparan = hanya_paparan          # exposure-only use (balance): outcome methods are disabled
        if hanya_paparan:
            pass
        elif not actual_ok:
            assert not np.array_equal(dates, actual), "estimator called with the actual dates before the PAP"
            assert np.mean(dates == actual) < 0.2, "placebo too close to the actual assignment"
        else:
            assert pap_beku(), "actual dates requested but PAP_v1 is not frozen (hash mismatch)"
        self.S, self.dates = S, dates
        R, P = S.rows, S.pairs
        self.d = dates[R.s.to_numpy()]
        rm = np.where(P.r_s.to_numpy() >= 0, dates[np.clip(P.r_s.to_numpy(), 0, None)], P.r_month.to_numpy())
        bad = np.abs(rm - self.d[P.row.to_numpy()]) <= CLEAN
        self.keep = np.ones(len(R), bool)
        self.keep[P.row.to_numpy()[bad]] = False
        self.g = R.g.to_numpy()
        self.s = R.s.to_numpy()
        self.nS = len(S.seqs)

    def win(self, cs: np.ndarray, a: int, b: int, stat: str) -> np.ndarray:
        assert not self.hanya_paparan, "outcome window requested in an exposure-only object"
        n = cs[self.g, self.d + b + 1] - cs[self.g, self.d + a]
        return (n > 0).astype(float) if stat == "any" else n / (b - a + 1)

    def prone(self) -> np.ndarray:
        assert not self.hanya_paparan, "outcome-based flag requested in an exposure-only object"
        cs = luaran(self.S, "n_all", "ind")
        lo = np.clip(self.d + PRONE_FROM, 0, None)
        return (cs[self.g, self.d + PRONE_TO + 1] - cs[self.g, lo]) > 0

    def kontras(self, v: np.ndarray, A: np.ndarray, B: np.ndarray, w: np.ndarray | None = None) -> np.ndarray:
        """Per-sequence mean_A(v) - mean_B(v) over kept rows (NaN where a group is empty); w = cell weights."""
        w = np.ones(len(v)) if w is None else w
        out = []
        for M in (A & self.keep, B & self.keep):
            sw = np.bincount(self.s[M], weights=w[M], minlength=self.nS)
            sv = np.bincount(self.s[M], weights=(w * v)[M], minlength=self.nS)
            with np.errstate(invalid="ignore", divide="ignore"):
                out.append(np.where(sw > 0, sv / np.where(sw > 0, sw, 1), np.nan))
        return out[0] - out[1]


def rata(dvec: np.ndarray, wseq: np.ndarray | None = None) -> float:
    ok = ~np.isnan(dvec)
    if not ok.any():
        return np.nan
    if wseq is None:
        return float(dvec[ok].mean())
    return float(np.average(dvec[ok], weights=wseq[ok]))
