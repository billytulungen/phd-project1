"""
z_audit_00_inti.py  (v2_fable, independent estimator audit, 13 Nov 2026)
-----------------
Independent re-implementation of the PAP v2 design from the lowest-level inputs. Imports NOTHING from c00-c11.
Written from the PAP text (sections 3-7), not from the pipeline code. Shared by the z_audit_0x scripts.

Input:  4. cleandata/podes_desa_gelombang.parquet (village outcomes), jadwal_pencacahan.csv, mmi_gempa_ringkas.parquet,
        crosswalk (CAS26: v2_fable/4. cleandata/A2_crosswalk_cas26.parquet; CW2: crosswalk_unit_induk2005.parquet),
        unit x event MMI and unit points of the matching crosswalk.
Output: none (library); callers write tables.

Notes:
  - every rule is coded from the PAP wording; where the wording is ambiguous the pipeline's reading is the default
    and the alternative reading is a switch, so the ambiguity can be priced.
"""
from __future__ import annotations

import itertools
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
V2 = ROOT / "v2_fable"
OLD, NEW = ROOT / "4. cleandata", V2 / "4. cleandata"
TAB, LOGD = V2 / "5. output/tables", V2 / "2. log"

SRC = {
    "CAS26": dict(cw=NEW / "A2_crosswalk_cas26.parquet", mmi=NEW / "c11_mmi_satuan_gempa_CAS26.parquet",
                  pts=NEW / "c11_units_titik_CAS26.parquet", suf="_CAS26"),
    "CW2": dict(cw=OLD / "crosswalk_unit_induk2005.parquet", mmi=OLD / "mmi_satuan_gempa.parquet",
                pts=OLD / "units_titik.parquet", suf=""),
}
T_MIN, VI_MIN, C_LO, C_HI = 7.0, 6.0, 4.0, 6.0
GAP_DAYS, DIST_KM, SEQ_DAYS, SEQ_KM = 60, 100.0, 2, 400.0
MIN_T = MIN_C = 10
DKI = "ID31"
MAIN_LABEL = {64: "Yogyakarta 2006", 84: "Sumatera Barat 2009", 121: "Pidie Jaya 2016", 128: "Lombok 2018",
              129: "Palu 2018", 148: "Cianjur 2022", 149: "Maluku 2023"}


def get_log(name: str) -> logging.Logger:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.FileHandler(LOGD / f"{name}.log", mode="w"),
                                  logging.StreamHandler(sys.stdout)], force=True)
    lg = logging.getLogger(name)
    lg.info(f"# {name}  python {sys.version.split()[0]}  pandas {pd.__version__}  numpy {np.__version__}")
    return lg


def schedule() -> pd.DataFrame:
    """Enumeration schedule straight from the csv (no constants retyped)."""
    J = pd.read_csv(OLD / "jadwal_pencacahan.csv", parse_dates=["enum_start", "win_start"])
    J = J.sort_values("wave").reset_index(drop=True)
    assert (J.win_start == J.enum_start - pd.DateOffset(months=12)).all(), "recall window is not 12 months"
    return J


def km(lon1, lat1, lon2, lat2):
    p = np.pi / 180
    a = np.sin((lat2 - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(a))


class Desain:
    """Units, outcomes, episodes and exposure for one crosswalk, built from scratch."""

    def __init__(self, which: str, log: logging.Logger, outcome: str = "conf_any"):
        self.which, self.log = which, log
        s = SRC[which]
        self.J = schedule()
        self.waves = self.J.wave.tolist()
        self.enum = self.J.enum_start.to_numpy()
        self.win = self.J.win_start.to_numpy()
        self._units(s)
        self._outcome(outcome)
        self._episodes(s)

    # ── units in scope ────────────────────────────────────────────────────────────────────────────────────────
    def _units(self, s) -> None:
        X = pd.read_parquet(s["cw"])
        if self.which == "CAS26":
            g05 = X[X.wave == 2005].groupby("unit_id").has_podes.agg(n="size", n_data="sum")
            X = X[X.unit_id.isin(g05.index)].copy()                       # unit holds a 2005 record
            nodata = X.unit_id.map(g05.n_data).eq(0)
            X = X[~(nodata & (X.code.str[:2] >= "91"))]                   # Papua not enumerated in 2005
            X["rec"] = X.has_podes
        else:
            X = X[X.in_2005_unit & X.unit_id.notna() & ~X.keluar_papua05].copy()
            X["rec"] = True          # CW2 has no record flag; presence is tested against the village file below
        self.X = X[["wave", "code", "unit_id", "rec"]].reset_index(drop=True)
        self.log.info(f"[{self.which}] crosswalk rows in scope {len(self.X):,}; units {self.X.unit_id.nunique():,}")

    # ── strict mean-of-members outcome ────────────────────────────────────────────────────────────────────────
    def _outcome(self, col: str) -> None:
        V = pd.read_parquet(OLD / "podes_desa_gelombang.parquet", columns=["wave", "code", col])
        V = V[V.wave.isin(self.waves)]
        assert not V.duplicated(["wave", "code"]).any()
        M = self.X.merge(V.assign(inV=True), on=["wave", "code"], how="left")
        M["inV"] = M.inV.fillna(False).astype(bool)
        self.n_norow = M[M.rec & ~M.inV].groupby("wave").size().to_dict()      # member record, no outcome row
        self.n_norec = M[~M.rec].groupby("wave").size().to_dict()             # crosswalk row without a record
        # membership: CAS26 = rows with a PODES record; CW2 = rows found in the village file (pipeline reading)
        mem = M[M.rec] if self.which == "CAS26" else M[M.inV]
        g = mem.groupby(["unit_id", "wave"])[col]
        strict = g.mean().where(g.count() == g.size())
        self.Ystrict = strict.unstack("wave").reindex(columns=self.waves)
        self.Ymax = g.max().where(g.count() == g.size()).unstack("wave").reindex(columns=self.waves)
        self.Ylen = g.mean().unstack("wave").reindex(columns=self.waves)      # lenient: members that answered
        self.nvil = g.size().unstack("wave").reindex(columns=self.waves)
        self.nans = g.count().unstack("wave").reindex(columns=self.waves)
        # alternative strict reading for CW2: a crosswalk member without an outcome row makes the unit-wave missing
        g2 = M.groupby(["unit_id", "wave"])[col]
        self.Ystrict_allrows = g2.mean().where(g2.count() == g2.size()).unstack("wave").reindex(columns=self.waves)
        self.M = M
        self.log.info(f"[{self.which}] member records without an outcome row by wave {self.n_norow}; crosswalk rows "
                      f"without a record by wave {self.n_norec}")

    # ── episodes from event-level MMI (PAP 3.3) ───────────────────────────────────────────────────────────────
    def _episodes(self, s) -> None:
        A = pd.read_parquet(s["mmi"], columns=["event_id", "unit_id", "mmi_mean"])
        A = A[A.unit_id.isin(set(self.X.unit_id))]
        S = pd.read_parquet(OLD / "mmi_gempa_ringkas.parquet", columns=["event_id", "time_utc", "mag"])
        S["t"] = pd.to_datetime(S.time_utc, format="ISO8601").dt.tz_localize(None)
        S["date"] = S.t.dt.normalize()
        P = pd.read_parquet(s["pts"], columns=["unit_id", "adm1", "geo_src", "lon", "lat"])
        self.P = P.set_index("unit_id")
        vi = A[A.mmi_mean >= VI_MIN].merge(P[["unit_id", "lon", "lat"]], on="unit_id")
        ev = vi.groupby("event_id").agg(n6=("unit_id", "size"), lon=("lon", "mean"), lat=("lat", "mean")).reset_index()
        ev = ev.merge(S, on="event_id").sort_values(["t", "event_id"]).reset_index(drop=True)
        eps: list[dict] = []
        for r in ev.itertuples(index=False):
            hit = None
            for e in eps:                              # first matching open episode, in order of creation
                gap = (r.date - e["end"]).days
                d = km(r.lon, r.lat, e["lon"], e["lat"])
                if gap <= GAP_DAYS and (d <= DIST_KM or (gap <= SEQ_DAYS and d <= SEQ_KM)):
                    hit = e
                    break
            if hit is None:
                eps.append(dict(ev=[r.event_id], n6=[r.n6], dates=[r.date], end=r.date, lon=r.lon, lat=r.lat))
            else:
                k = len(hit["ev"])
                hit["lon"], hit["lat"] = (hit["lon"] * k + r.lon) / (k + 1), (hit["lat"] * k + r.lat) / (k + 1)
                hit["ev"].append(r.event_id); hit["n6"].append(r.n6); hit["dates"].append(r.date)
                hit["end"] = max(hit["end"], r.date)
        rows = []
        for i, e in enumerate(eps, start=1):
            m = int(np.argmax(e["n6"]))               # main shock = member event with most VI+ units
            rows.append(dict(ep=i, events=tuple(sorted(e["ev"])), main_event=e["ev"][m], main_date=e["dates"][m],
                             first_date=min(e["dates"]), end_date=e["end"], n_events=len(e["ev"])))
        E = pd.DataFrame(rows)
        ev2ep = {x: r.ep for r in E.itertuples() for x in r.events}
        A["ep"] = A.event_id.map(ev2ep)
        A = A.dropna(subset=["ep"])
        A["ep"] = A.ep.astype(int)
        UE = A.groupby(["unit_id", "ep"]).mmi_mean.max().rename("mmi").reset_index()
        UE = UE.merge(P[["unit_id", "adm1", "geo_src"]], on="unit_id", how="left")
        UE = UE[UE.geo_src.notna() & (UE.geo_src != "none")]
        self.E, self.UE = E.set_index("ep"), UE
        # shocks: unit x episode at VI+, dated by the main shock (pipeline reading); event-dated alternative
        sh = UE[UE.mmi >= VI_MIN][["unit_id", "ep", "mmi"]].copy()
        sh["date"] = sh.ep.map(self.E.main_date)
        self.SH = sh
        a6 = A[A.mmi_mean >= VI_MIN].merge(S[["event_id", "date"]], on="event_id")
        self.SH_event = a6[["unit_id", "ep", "date"]].rename(columns={})
        # actual pair: pre = last wave whose enumeration starts before the main shock
        md = E.main_date.to_numpy()
        j = np.searchsorted(self.enum, md, side="left") - 1
        j[(j < 0) | (j >= len(self.waves) - 1)] = -1
        self.E["j_act"] = j
        self.log.info(f"[{self.which}] events with >=1 VI unit {len(ev)}; episodes {len(E)}; unit x episode rows {len(UE):,}")

    # ── one (episode, pair) cell ──────────────────────────────────────────────────────────────────────────────
    def sel(self, ep: int, j: int, months: int = 36, shocks: str = "main", samep_after: bool = False,
            own_counts: bool | None = None) -> pd.DataFrame:
        """Clean T/C rows of episode `ep` for pair (waves[j], waves[j+1]).
        Contamination: another episode shook the unit at VI+ inside [win(pre) - months, enum(post)]; the focal
        episode itself is a contaminant unless the pair is its actual pair."""
        d = self.UE[self.UE.ep == ep]
        d = d[d.adm1 != DKI].copy()
        lo = pd.Timestamp(self.win[j]) - pd.DateOffset(months=months)
        hi = pd.Timestamp(self.enum[j + 1])
        SH = self.SH if shocks == "main" else self.SH_event
        own = (j != self.E.j_act[ep]) if own_counts is None else own_counts
        bad = SH[(SH.date >= lo) & (SH.date <= hi) & ((SH.ep != ep) | own)].unit_id.unique()
        d["clean"] = ~d.unit_id.isin(bad)
        provT = set(d.loc[(d.mmi >= T_MIN) & (d.clean | (not samep_after)), "adm1"])
        d["T"] = d.mmi >= T_MIN
        d["C"] = (d.mmi >= C_LO) & (d.mmi < C_HI) & d.adm1.isin(provT)
        d["Cfar"] = (d.mmi >= C_LO) & (d.mmi < C_HI) & ~d.adm1.isin(provT)
        return d[d.clean]

    def cell(self, ep: int, j: int, Y: pd.DataFrame | None = None, **kw) -> dict:
        Y = self.Ystrict if Y is None else Y
        d = self.sel(ep, j, **kw)
        w0, w1 = self.waves[j], self.waves[j + 1]
        d = d.assign(y0=d.unit_id.map(Y[w0]), y1=d.unit_id.map(Y[w1]))
        out = dict(ep=ep, j=j, pra=w0, sesudah=w1, aktual=bool(j == self.E.j_act[ep]),
                   nT_raw=int(d["T"].sum()), nC_raw=int(d["C"].sum()))
        out["layak"] = (out["nT_raw"] >= MIN_T) and (out["nC_raw"] >= MIN_C)
        b = d.dropna(subset=["y0", "y1"])
        t, c = b[b["T"]], b[b["C"]]
        out.update(nT=len(t), nC=len(c))
        if len(t) == 0 or len(c) == 0:
            out.update(tau=np.nan, tauA=np.nan)
            return out
        out.update(y0T=t.y0.mean(), y1T=t.y1.mean(), y0C=c.y0.mean(), y1C=c.y1.mean())
        out["tau"] = (t.y1 - t.y0).mean() - (c.y1 - c.y0).mean()
        out["tauA"] = self.ancova(t, c)
        out["tauA_dekomp"], out["rho_C"], out["pT"], out["pC"] = self.ancova_parts(t, c)
        return out

    @staticmethod
    def ancova(t: pd.DataFrame, c: pd.DataFrame) -> float:
        """PAP eq. (5): strata S = 1[Y_pre > 0]; weights = T share per stratum; empty strata dropped, renormalised."""
        num = den = 0.0
        for s in (False, True):
            ts, cs = t[(t.y0 > 0) == s], c[(c.y0 > 0) == s]
            if len(ts) and len(cs):
                num += len(ts) * (ts.y1.mean() - cs.y1.mean()); den += len(ts)
        return num / den if den else np.nan

    @staticmethod
    def ancova_parts(t: pd.DataFrame, c: pd.DataFrame):
        """Identity check: tauA = (y1T - y1C) - (pT - pC) * rho_C, with rho_C = E[Y1|C,S=1] - E[Y1|C,S=0],
        pT, pC = shares with Y_pre > 0 (exact when both strata are non-empty in T and C)."""
        pT, pC = (t.y0 > 0).mean(), (c.y0 > 0).mean()
        c1, c0 = c[c.y0 > 0], c[~(c.y0 > 0)]
        if len(c1) == 0 or len(c0) == 0:
            return np.nan, np.nan, pT, pC
        rho = c1.y1.mean() - c0.y1.mean()
        return (t.y1.mean() - c.y1.mean()) - (pT - pC) * rho, rho, pT, pC

    def lead(self, ep: int, j: int, k: int, months: int = 36, strict_between: bool = False,
             balanced_post: bool = False) -> dict:
        """Lead k <= -2 of PAP eq. (4) as a long difference Y[w_pre + k + 1] - Y[w_pre], T minus C.
        Pipeline reading: the lead wave is dropped for a unit when a shock other than the focal quake at its actual
        post wave lies in [win(w) - months, enum(w)]; a lead may not reach back over the focal quake.
        strict_between=True is the PAP section 7 wording: no VI+ shock of ANY episode between the lead wave's
        contamination window start and the pre wave."""
        jl = j + k + 1
        ja = self.E.j_act[ep]
        if jl < 0 or (j > ja and jl <= ja):
            return dict(ep=ep, j=j, k=k, lead=np.nan, nT=0, nC=0)
        d = self.sel(ep, j, months=months)
        lo = pd.Timestamp(self.win[jl]) - pd.DateOffset(months=months)
        hi = pd.Timestamp(self.enum[j] if strict_between else self.enum[jl])
        SH = self.SH
        own_ok = (SH.ep == ep) & (jl == ja + 1)
        bad = SH[(SH.date >= lo) & (SH.date <= hi) & ~own_ok].unit_id.unique()
        d = d[~d.unit_id.isin(bad)]
        Y = self.Ystrict
        d = d.assign(yl=d.unit_id.map(Y[self.waves[jl]]), y0=d.unit_id.map(Y[self.waves[j]]),
                     y1=d.unit_id.map(Y[self.waves[j + 1]]))
        d = d.dropna(subset=["yl", "y0"] + (["y1"] if balanced_post else []))
        t, c = d[d["T"]], d[d["C"]]
        if len(t) == 0 or len(c) == 0:
            return dict(ep=ep, j=j, k=k, lead=np.nan, nT=len(t), nC=len(c))
        return dict(ep=ep, j=j, k=k, lead=(t.yl - t.y0).mean() - (c.yl - c.y0).mean(), nT=len(t), nC=len(c))

    # ── candidate and main episodes (PAP section 4) ───────────────────────────────────────────────────────────
    def utama(self) -> pd.DataFrame:
        rows = []
        for ep, r in self.E.iterrows():
            if r.j_act < 0 or not (pd.Timestamp(self.enum[0]) < r.main_date < pd.Timestamp(self.enum[-1])):
                continue
            j = int(r.j_act)
            d = self.sel(ep, j)
            nT, nC = int(d["T"].sum()), int(d["C"].sum())
            rule3 = pd.Timestamp(self.win[j + 1]) >= r.end_date
            rows.append(dict(ep=ep, main_date=r.main_date, end_date=r.end_date, j_act=j, pra=self.waves[j],
                             sesudah=self.waves[j + 1], n_T=nT, n_C=nC, aturan3=rule3,
                             utama=bool(rule3 and nT >= MIN_T and nC >= MIN_C)))
        return pd.DataFrame(rows)

    def sel_plasebo(self, eps: list[int], **kw) -> pd.DataFrame:
        """All (episode, pair) cells, with eligibility of non-actual pairs (PAP 6.1)."""
        rows = [self.cell(ep, j, **kw) for ep in eps for j in range(len(self.waves) - 1)]
        return pd.DataFrame(rows)


def enumerate_ri(cells: pd.DataFrame, col: str = "tau"):
    """Exact joint distribution over episodes of the equal-weight mean of one eligible placebo cell per episode."""
    pl = cells[~cells.aktual & cells.layak & cells[col].notna()]
    vals = [g[col].to_numpy() for _, g in pl.groupby("ep")]
    nE = cells.ep.nunique()
    assert len(vals) == nE, "an episode has no eligible placebo pair"
    dist = np.array([sum(c) for c in itertools.product(*vals)]) / nE
    return dist, [len(v) for v in vals]


def fisher(est: float, dist: np.ndarray, centre: bool = True, include_actual: bool = False):
    """PAP 6.1: two-sided p and 95% interval by inversion under a constant additive effect."""
    mu = dist.mean() if centre else 0.0
    dev = np.abs(dist - mu)
    stat = abs(est - mu)
    if include_actual:
        p = (1 + np.sum(dev >= stat - 1e-12)) / (1 + len(dev))
    else:
        p = float(np.mean(dev >= stat - 1e-12))
    q = float(np.quantile(dev, 0.95))
    return p, est - mu - q, est - mu + q, mu, float(dist.std(ddof=1)), q
