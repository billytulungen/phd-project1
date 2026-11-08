"""
indonesia_desain.py
-------------------
Modul bersama desain pendamping desa Indonesia (PODES 2005-2024). Membangun sampel episode gempa dan satuan desa
per pita guncangan, lalu menghitung estimand kontras di dalam episode untuk suatu penugasan pasangan gelombang
(pra, sesudah). Dipakai gerbang G2 (pasangan plasebo saja) dan G4 (pasangan aktual, hanya bila PAP beku).

Definisi (PAP v1, bagian 4):
  - Episode = urutan gempa 04d (gabungan gempa <= 60 hari dan <= 100 km). Paparan satuan = MMI maksimum episode.
  - Gelombang: 2005, 2008, 2011, 2014, 2018, 2021, 2024; tanggal pencacahan pertama di jadwal_pencacahan.csv.
  - Episode layak: mulai sesudah pencacahan 2005 dan sebelum pencacahan 2024; tidak jatuh dalam 61 hari sesudah
    awal pencacahan suatu gelombang (waktu pra/sesudah ambigu); punya >= 1 satuan T dan >= 1 satuan C bersih.
  - Pasangan aktual: pra = gelombang terakhir yang pencacahannya dimulai sebelum episode, sesudah = gelombang
    berikutnya. Horizon = bulan dari episode ke pencacahan sesudah.
  - Pita: T = MMI >= 7; VI = 6-7; C = 4-6 (IV-V); R = MMI < 4 (di dalam cakupan ShakeMap).
  - Pencemaran: satuan dibuang dari episode e untuk pasangan (pra, sesudah) bila episode lain (termasuk episode e
    sendiri bila pasangan bukan pasangan aktualnya) mengguncangnya MMI >= 6 dalam [awal ingatan pra - 36 bulan,
    pencacahan sesudah].
  - Estimand: rata-rata atas episode (bobot sama) dari mean_A(Y_sesudah - Y_pra) - mean_B(Y_sesudah - Y_pra).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

import global_desain as gd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
BUFFER_MONTHS = 36
AMBIG_DAYS = 61


@dataclass
class SampelID:
    rows: pd.DataFrame          # (episode position e, unit position u, band, mmi, adm1)
    eps: pd.DataFrame           # eligible episodes, with actual pair index
    units: np.ndarray
    shocks: pd.DataFrame        # (unit position, start) of all MMI >= 6 episode exposures
    enum: pd.DataFrame
    Y: dict


def bangun() -> SampelID:
    J = pd.read_csv(CD / "jadwal_pencacahan.csv", parse_dates=["enum_start", "win_start"])
    J = J.set_index("wave").loc[WAVES].reset_index()
    E = pd.read_parquet(CD / "episode.parquet")
    SE = pd.read_parquet(CD / "satuan_episode.parquet")
    U = pd.read_parquet(CD / "units_titik.parquet", columns=["unit_id", "adm1"])
    es = J.enum_start.to_numpy()
    E = E[(E.start > es[0]) & (E.start < es[-1])].copy()
    ambig = np.zeros(len(E), bool)
    for t in es:
        dd = (E.start - t).dt.days
        ambig |= (dd >= 0) & (dd < AMBIG_DAYS)
    E["ambigu"] = ambig
    E["j"] = np.searchsorted(es, E.start.to_numpy(), side="left") - 1      # pre-wave index
    E["horizon_bln"] = [(es[j + 1] - t) / np.timedelta64(1, "D") / 30.44 for j, t in zip(E.j, E.start)]
    has = SE.groupby("ep").agg(nT=("mmi", lambda m: (m >= 7).sum()), nC=("mmi", lambda m: ((m >= 4) & (m < 6)).sum()))
    E = E.join(has, on="ep")
    eps = E[~E.ambigu & (E.nT > 0) & (E.nC > 0)].reset_index(drop=True)
    units = np.sort(SE.unit_id.unique())
    upos = pd.Series(np.arange(len(units)), index=units)
    R = SE[SE.ep.isin(eps.ep)].copy()
    R["band"] = np.select([R.mmi >= 7, R.mmi >= 6, R.mmi >= 4], ["T", "VI", "C"], "R")
    R["e"] = pd.Series(np.arange(len(eps)), index=eps.ep).loc[R.ep].to_numpy()
    R["u"] = upos.loc[R.unit_id].to_numpy()
    R = R.merge(U, on="unit_id", how="left").reset_index(drop=True)
    sh = SE[SE.mmi >= 6][["unit_id", "ep", "start"]].copy()
    sh["u"] = upos.loc[sh.unit_id].to_numpy()
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet",
                        columns=["unit_id", "wave", "conf_any", "crime_theft", "crime_assault", "eq_rep_any",
                                 "conf_n_total", "conf_death_any"])
    P = P[P.unit_id.isin(units) & P.wave.isin(WAVES)]
    Y = {}
    for c in ["conf_any", "crime_theft", "crime_assault", "eq_rep_any", "conf_n_total", "conf_death_any"]:
        M = np.full((len(units), len(WAVES)), np.nan)
        M[upos.loc[P.unit_id].to_numpy(), P.wave.map({w: i for i, w in enumerate(WAVES)}).to_numpy()] = P[c].to_numpy()
        Y[c] = M
    return SampelID(R[["e", "u", "ep", "band", "mmi", "adm1"]], eps, units, sh[["u", "ep", "start"]], J, Y)


class Pasangan:
    """Per-row quantities for a given pre-wave index per episode (post = pre + 1)."""

    def __init__(self, S: SampelID, j: np.ndarray, actual_ok: bool = False):
        if not actual_ok:
            assert np.mean(j == S.eps.j.to_numpy()) < 1e-9, "actual pair used before the PAP"
        else:
            assert gd.pap_beku(), "actual pairs requested but PAP_v1 is not frozen"
        self.S, self.j = S, j
        R = S.rows
        jr = j[R.e.to_numpy()]
        lo = S.enum.win_start.to_numpy()[jr] - np.timedelta64(BUFFER_MONTHS * 30, "D")
        hi = S.enum.enum_start.to_numpy()[jr + 1]
        # contamination: any MMI >= 6 shock at the unit inside [lo, hi], except the focal episode at its actual pair
        sh = S.shocks.merge(R[["u", "e", "ep"]].reset_index().rename(columns={"ep": "focal", "index": "row"}), on="u")
        inwin = (sh.start.to_numpy() >= lo[sh.row.to_numpy()]) & (sh.start.to_numpy() <= hi[sh.row.to_numpy()])
        own_actual = (sh.ep.to_numpy() == sh.focal.to_numpy()) & (j[sh.e.to_numpy()] == S.eps.j.to_numpy()[sh.e.to_numpy()])
        self.keep = np.ones(len(R), bool)
        self.keep[sh.row.to_numpy()[inwin & ~own_actual]] = False
        self.u, self.e, self.jr = R.u.to_numpy(), R.e.to_numpy(), jr
        self.nE = len(S.eps)

    def delta(self, col: str) -> np.ndarray:
        M = self.S.Y[col]
        return M[self.u, self.jr + 1] - M[self.u, self.jr]

    def kontras(self, v: np.ndarray, A: np.ndarray, B: np.ndarray) -> np.ndarray:
        ok = ~np.isnan(v) & self.keep
        out = []
        for M in (A & ok, B & ok):
            n = np.bincount(self.e[M], minlength=self.nE)
            sv = np.bincount(self.e[M], weights=v[M], minlength=self.nE)
            out.append(np.where(n > 0, sv / np.where(n > 0, n, 1), np.nan))
        return out[0] - out[1]


def undi_plasebo(S: SampelID, rng: np.random.Generator) -> np.ndarray:
    """Random adjacent pre-wave index per episode, never the actual one."""
    act = S.eps.j.to_numpy()
    j = rng.integers(0, len(WAVES) - 2, size=len(act))          # 0..4 -> skip actual
    return np.where(j >= act, j + 1, j)
