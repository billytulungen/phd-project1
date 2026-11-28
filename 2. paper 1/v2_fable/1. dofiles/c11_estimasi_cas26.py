"""
c11_estimasi_cas26.py  (v2_fable, exploratory CAS26 robustness; log_deviasi_v2.md 13 Nov 04:36)
------------------------------------
COPY of the frozen c02_estimasi.py. Changed (and nothing else): config module c11_konfig_cas26, kontaminasi imported
from c11_sampel_cas26 (identical function), input files c01_*_CAS26.parquet, output suffix _CAS26 (placebo:
_CAS26_PLASEBO). Estimand names are kept as in c02 (e.g. tau_v1_cw2 = the v1 specification, here on CAS26 units).

Original docstring follows.
Every estimand of PAP v2 §5-§12 on the c01 sample, with randomization inference by placebo wave pairs
(Fisher inversion), CV3 jackknife over episodes, leave-one-episode-out ranges, pre-trend Wald test with the RI
covariance and Roth-style power, and the (b, V) inputs for HonestDiD (c03) and the stacked file for boottest (c04).

Modes
  --mode plasebo : every episode is assigned a PLACEBO pair (seed c00.SEED_PSEUDO) instead of its actual pair;
                   the RI distribution (N_RI draws, seed c00.SEED) gives SD -> MDE (PAP §13). Allowed before freezing.
  --mode aktual  : actual pairs. Refuses to run unless sha256(PAP_v2.md) == PAP_v2.sha256 (PAP §15.2).
Outputs carry the suffix _PLASEBO or nothing. Aggregates only: no village code or unit id leaves the script.

Design rules implemented here (all from PAP v2; see C1_daya_uji.md for the two clarifications):
  - pair (pre, post) = (WAVES[j], WAVES[j+1]); contamination per PAP §4 rule 6 with the focal episode counting as
    a contaminant whenever the pair is not its actual pair (§6.1);
  - placebo pair eligibility per episode: not actual, post recall window not containing the main shock (§6.1),
    and rule 4 (>= MIN_T T, >= MIN_C C) satisfied after re-contamination [clarification 1];
  - leads never cross the main shock: a lead wave and the pre wave lie on the same side of the quake
    [clarification 2]; in --mode plasebo this is also asserted;
  - unit outcome = share of member villages (strict); lenient and max variants as robustness.

Input:  v2_fable/4. cleandata/c01_*.parquet
Output: v2_fable/5. output/tables/c02_estimasi{SUF}.csv, c02_per_episode{SUF}.csv, c02_mde{SUF}.csv,
        c02_daya_pratren{SUF}.csv, c02_honestdid_bV{SUF}.csv, c02_keseimbangan{SUF}.csv,
        c02_tumpukan{SUF}.csv (for c04), c02_pasangan_plasebo{SUF}.csv;
        v2_fable/4. cleandata/c02_ri_undian{SUF}.parquet; log v2_fable/2. log/c02_estimasi{SUF}.log
"""
from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import c11_konfig_cas26 as K  # noqa: E402
from c11_sampel_cas26 import kontaminasi  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["plasebo", "aktual"], default="plasebo")
ap.add_argument("--n_ri", type=int, default=K.N_RI)
ARGS = ap.parse_args()
MODE = ARGS.mode
SUF = K.SUFX + ("_PLASEBO" if MODE == "plasebo" else "")
log = K.get_log(f"c02_estimasi{SUF}")

OUTCOME_COLS = ["conf_any", "conf_any_lg", "conf_any_max", "conf_death_any", "eq_rep_any", "eq_death_any",
                "crime_theft", "crime_assault", "conf_cause_prop", "cause_prop_policy", "conf_gov_any", "musy_n",
                "aid_center", "aid_kab", "multi_ethnic", "coastal", "st_kel", "conf_miss", "n_vil", "pop",
                "agri_main", "urban", "fac_sd_n", "fac_pusk", "fac_market"]


# ── sample object ──────────────────────────────────────────────────────────────────────────────────────────────
@dataclass
class Sampel:
    eps: pd.DataFrame            # relevant episodes (position e)
    rows: pd.DataFrame           # unit x episode rows (e, u, ep, ...)
    e: np.ndarray
    u: np.ndarray
    sh: pd.DataFrame             # shocks (u, ep, date)
    Y: dict                      # col -> (n_units x NW) matrix
    Y03: dict                    # col -> n_units vector (2000, 2003)
    j_act: np.ndarray
    keep_w: np.ndarray           # (n_rows x NW) single-wave contamination mask (own quake allowed at actual post)
    masks: dict                  # static row masks
    nE: int
    attr: pd.DataFrame           # unit attributes aligned to units


def bangun(panel_name: str, rows_name: str, log) -> Sampel:
    EP = pd.read_parquet(K.CLEAN / f"c01_episode{K.SUFX}.parquet")
    EP = EP[EP.utama | EP.perluasan_VI | EP.v1_utama].reset_index(drop=True)
    pos = pd.Series(np.arange(len(EP)), index=EP.ep)
    R = pd.read_parquet(K.CLEAN / rows_name)
    R = R[R.ep.isin(EP.ep)].reset_index(drop=True)
    units = np.sort(R.unit_id.unique())
    upos = pd.Series(np.arange(len(units)), index=units)
    R["e"] = pos.loc[R.ep].to_numpy()
    R["u"] = upos.loc[R.unit_id].to_numpy()
    SH = pd.read_parquet(K.CLEAN / f"c01_guncangan{K.SUFX}.parquet")
    SH = SH[SH.unit_id.isin(units)].copy()
    SH["u"] = upos.loc[SH.unit_id].to_numpy()
    P = pd.read_parquet(K.CLEAN / panel_name)
    P = P[P.unit_id.isin(units)]
    Y = {}
    ui, wi = upos.loc[P.unit_id].to_numpy(), P.wave.map(K.WIDX).to_numpy()
    for c in OUTCOME_COLS:
        M = np.full((len(units), K.NW), np.nan)
        M[ui, wi] = P[c].to_numpy(float)
        Y[c] = M
    P03 = pd.read_parquet(K.CLEAN / f"c01_panel_2000_2003{K.SUFX}.parquet")
    P03 = P03[P03.unit_id.isin(units)]
    Y03 = {}
    for w in (2000, 2003):
        v = np.full(len(units), np.nan)
        d = P03[P03.wave == w]
        v[upos.loc[d.unit_id].to_numpy()] = d.conf_any.to_numpy(float)
        Y03[w] = v
    j_act = EP.j_act.to_numpy()
    # same-province flag from raw T units (exposure only, pair independent); DKI excluded everywhere
    tp = R[(R.band == "T") & ~R.adm1.isin(K.PROV_EXCLUDED)].groupby("e").adm1.apply(set)
    R["samep"] = [a in tp.get(e, set()) for e, a in zip(R.e, R.adm1)]
    _, keep_w = kontaminasi(R, SH, np.where(j_act >= 0, j_act, 0), j_act, lead_waves=True)
    not_dki = ~R.adm1.isin(K.PROV_EXCLUDED).to_numpy()
    m = R.mmi.to_numpy(); sd = R.mmi_std.to_numpy(); mp = R.mmi_point.to_numpy(); ma = R.mmi_alt.to_numpy()
    band = R.band.to_numpy(); samep = R.samep.to_numpy()
    masks = dict(
        T=(band == "T"), VI=(band == "VI"), VII=(m >= K.MMI_T) & (m < K.MMI_VIII), VIII=(m >= K.MMI_VIII),
        T75=(m >= K.MMI_T75), T6=(m >= K.MMI_VI), C=(band == "C"), Cs=(band == "C") & samep,
        Cf=(band == "C") & ~samep, R=(band == "R"),
        pastiT=(m - sd >= K.MMI_T), pastiC=(m + sd < K.MMI_C_HI) & (m >= K.MMI_C_LO) & samep,
        altT=(ma >= K.MMI_T), altC=(ma >= K.MMI_C_LO) & (ma < K.MMI_C_HI) & samep,
        ptT=(mp >= K.MMI_T), ptC=(mp >= K.MMI_C_LO) & (mp < K.MMI_C_HI) & samep,
        not_dki=not_dki, krb=R.krb_high.to_numpy(),
    )
    attr = pd.DataFrame({"unit_id": units}).merge(
        pd.read_parquet(K.CLEAN / f"c01_satuan_atribut{K.SUFX}.parquet", columns=["unit_id", "adm1", "krb_high"]),
        on="unit_id", how="left")
    log.info(f"{rows_name}: episodes {len(EP)} (main {int(EP.utama.sum())}, VI expansion "
             f"{int(EP.perluasan_VI.sum())}, v1 set {int(EP.v1_utama.sum())}); rows {len(R):,}; units {len(units):,}; "
             f"shocks {len(SH):,}")
    return Sampel(EP, R, R.e.to_numpy(), R.u.to_numpy(), SH, Y, Y03, j_act, keep_w, masks, len(EP), attr)


# ── pair object ────────────────────────────────────────────────────────────────────────────────────────────────
class Pasangan:
    """All row-level quantities for a pre-wave assignment j (per episode; -1 = episode excluded)."""

    def __init__(self, S: Sampel, j: np.ndarray, months: int = K.CONTAM_MONTHS, window_days: int | None = None,
                 allow_actual: bool = False):
        self.S = S
        valid = j >= 0
        if allow_actual:
            assert K.pap_beku(), "actual pairs requested but PAP_v2 is not frozen"
        else:
            assert not np.any(valid & (j == S.j_act)), "actual pair used without a frozen PAP"
        self.valid = valid
        self.j = np.where(valid, j, 0)
        keep = kontaminasi(S.rows, S.sh, self.j, S.j_act, months=months, window_days=window_days)
        keep &= valid[S.e] & S.masks["not_dki"]
        self.keep = keep
        self.jr = self.j[S.e]
        self.cross = (self.j > S.j_act)[S.e]        # pair lies after the quake: leads must not reach back over it

    def Yw(self, col: str, w: np.ndarray) -> np.ndarray:
        """Outcome at wave index w (row-wise), NaN where w is out of range."""
        ok = (w >= 0) & (w < K.NW)
        out = np.full(len(w), np.nan)
        out[ok] = self.S.Y[col][self.S.u[ok], w[ok]]
        return out

    def pre(self, col):
        return self.Yw(col, self.jr)

    def post(self, col):
        return self.Yw(col, self.jr + 1)

    def delta(self, col):
        return self.post(col) - self.pre(col)

    def lead(self, col: str, k: int) -> np.ndarray:
        """Long difference Y[w_pre + k + 1] - Y[w_pre], k <= -2, masked by single-wave contamination and by the
        no-crossing rule (lead wave on the same side of the quake as the pre wave)."""
        w = self.jr + k + 1
        v = self.Yw(col, w) - self.pre(col)
        ok = (w >= 0)
        ok[ok] &= self.S.keep_w[np.flatnonzero(ok), w[ok]]
        ok &= ~(self.cross & (w <= self.S.j_act[self.S.e]))
        if MODE == "plasebo":
            assert not np.any(ok & (w == self.S.j_act[self.S.e]) & (self.jr == self.S.j_act[self.S.e] + 1)), \
                "lead would reproduce the actual contrast"
        return np.where(ok, v, np.nan)

    def baseline_rata(self, col: str) -> np.ndarray:
        """Post minus the mean of all available pre waves (R11), same contamination and crossing rules."""
        num = np.zeros(len(self.jr)); den = np.zeros(len(self.jr))
        for w in range(K.NW - 1):
            use = (w <= self.jr) & self.S.keep_w[:, w] & ~(self.cross & (w <= self.S.j_act[self.S.e]))
            v = self.Yw(col, np.full(len(self.jr), w))
            use &= ~np.isnan(v)
            num[use] += v[use]; den[use] += 1
        base = np.where(den > 0, num / np.maximum(den, 1), np.nan)
        return self.post(col) - base

    # pair-dependent unit characteristics
    def riwayat(self) -> np.ndarray:
        """Any mass fight reported before the pre wave (PODES 2000/2003 for pre = 2005); NaN if unknown."""
        S = self.S
        out = np.full(len(self.jr), np.nan)
        M = S.Y["conf_any"]
        for jj in range(K.NW):
            sel = self.jr == jj
            if not sel.any():
                continue
            if jj == 0:
                a, b = S.Y03[2003][S.u[sel]], S.Y03[2000][S.u[sel]]
                v = np.where(np.isnan(a) & np.isnan(b), np.nan, (np.nan_to_num(a) > 0) | (np.nan_to_num(b) > 0))
                v = np.where(np.isnan(a), np.nan, v)        # the 2003 link is required (PAP §11.1)
            else:
                H = M[S.u[sel], :jj]
                anyv = ~np.isnan(H).all(axis=1)
                v = np.where(anyv, (np.nan_to_num(H) > 0).any(axis=1), np.nan)
            out[sel] = v
        return out

    def flag_pre(self, col: str, thr: float = 0.5) -> np.ndarray:
        v = self.pre(col)
        return np.where(np.isnan(v), np.nan, v >= thr)

    def tahap1_teramati(self) -> np.ndarray:
        """Episode-level: main shock inside the disaster recall window of the pair's post wave."""
        S = self.S
        out = np.zeros(S.nE, bool)
        for e in range(S.nE):
            if not self.valid[e]:
                continue
            w = K.WAVES[self.j[e] + 1]
            lo, hi = K.DISASTER_WINDOW[w]
            out[e] = lo <= S.eps.main_date.iloc[e] <= hi
        return out

    # per-episode contrasts
    def mean_e(self, v: np.ndarray, A: np.ndarray, w: np.ndarray | None = None):
        ok = A & self.keep & ~np.isnan(v)
        e = self.S.e[ok]
        if w is None:
            n = np.bincount(e, minlength=self.S.nE).astype(float)
            s = np.bincount(e, weights=v[ok], minlength=self.S.nE)
        else:
            n = np.bincount(e, weights=w[ok], minlength=self.S.nE)
            s = np.bincount(e, weights=v[ok] * w[ok], minlength=self.S.nE)
        return np.where(n > 0, s / np.where(n > 0, n, 1), np.nan), n

    def kontras(self, v, A, B, minA: int = 1, minB: int = 1, wB=None):
        mA, nA = self.mean_e(v, A)
        mB, nB = self.mean_e(v, B, wB)
        out = mA - mB
        return np.where((nA >= minA) & (nB >= minB), out, np.nan)

    def ancova(self, A, B) -> np.ndarray:
        """PAP eq. (5): post-level T-C within strata S = 1[Y_pre > 0], weighted by the T share per stratum."""
        S = self.S
        pre, post = self.pre("conf_any"), self.post("conf_any")
        ok = self.keep & ~np.isnan(pre) & ~np.isnan(post)
        s = (pre > 0).astype(int)
        idx = S.e * 2 + s
        out = np.full(S.nE, np.nan)
        nT = np.bincount(idx[ok & A], minlength=2 * S.nE).astype(float)
        nC = np.bincount(idx[ok & B], minlength=2 * S.nE).astype(float)
        sT = np.bincount(idx[ok & A], weights=post[ok & A], minlength=2 * S.nE)
        sC = np.bincount(idx[ok & B], weights=post[ok & B], minlength=2 * S.nE)
        both = (nT > 0) & (nC > 0)
        d = np.where(both, sT / np.maximum(nT, 1) - sC / np.maximum(nC, 1), 0.0)
        wgt = np.where(both, nT, 0.0).reshape(S.nE, 2)
        num = (d.reshape(S.nE, 2) * wgt).sum(axis=1)
        den = wgt.sum(axis=1)
        out[den > 0] = num[den > 0] / den[den > 0]
        return out

    def kemiringan(self, v: np.ndarray, A: np.ndarray) -> float:
        """Pooled within-episode slope of v on MMI over rows A, episode weights 1/n_e (descriptive)."""
        S = self.S
        ok = A & self.keep & ~np.isnan(v)
        e, x, y = S.e[ok], S.rows.mmi.to_numpy()[ok], v[ok]
        n = np.bincount(e, minlength=S.nE).astype(float)
        xb = np.bincount(e, weights=x, minlength=S.nE) / np.maximum(n, 1)
        yb = np.bincount(e, weights=y, minlength=S.nE) / np.maximum(n, 1)
        w = 1 / np.maximum(n, 1)
        sxy = np.bincount(e, weights=(x - xb[e]) * (y - yb[e]), minlength=S.nE)
        sxx = np.bincount(e, weights=(x - xb[e]) ** 2, minlength=S.nE)
        use = n >= 2
        return float((w * sxy)[use].sum() / (w * sxx)[use].sum()) if sxx[use].sum() > 0 else np.nan

    def dicocokkan(self, v: np.ndarray, A: np.ndarray, B: np.ndarray, sel: np.ndarray) -> np.ndarray:
        """R8: 3 nearest comparison units per T unit (with replacement) within province on
        (prior conflict, log 2005 population); contrast against the match-weighted comparison mean."""
        S = self.S
        riw = self.riwayat()
        pop = np.log1p(S.Y["pop"][S.u, 0])
        adm = S.rows.adm1.to_numpy()
        ok = self.keep & ~np.isnan(v) & ~np.isnan(riw) & ~np.isnan(pop)
        out = np.full(S.nE, np.nan)
        for e in np.flatnonzero(sel & self.valid):
            ie = (S.e == e) & ok
            tm, cm = ie & A, ie & B
            if tm.sum() == 0 or cm.sum() == 0:
                continue
            num = 0.0; wsum = 0.0; tsum = 0.0; tn = 0
            for prov in np.unique(adm[tm]):
                ti = np.flatnonzero(tm & (adm == prov)); ci = np.flatnonzero(cm & (adm == prov))
                if len(ci) == 0:
                    continue
                X = np.c_[riw, pop]
                sd = X[ie].std(axis=0); sd[sd == 0] = 1
                tree = cKDTree(X[ci] / sd)
                _, nn = tree.query(X[ti] / sd, k=min(3, len(ci)))
                nn = np.atleast_2d(nn).reshape(len(ti), -1)
                cnt = np.bincount(nn.ravel(), minlength=len(ci)).astype(float)
                num += (cnt * v[ci]).sum(); wsum += cnt.sum()
                tsum += v[ti].sum(); tn += len(ti)
            if wsum > 0 and tn > 0:
                out[e] = tsum / tn - num / wsum
        return out

    def strata(self, v, A, B, z: np.ndarray) -> np.ndarray:
        """Contrast within strata of a binary unit flag z, weighted by the T share per stratum."""
        S = self.S
        ok = self.keep & ~np.isnan(v) & ~np.isnan(z)
        idx = S.e * 2 + np.nan_to_num(z).astype(int)
        nT = np.bincount(idx[ok & A], minlength=2 * S.nE).astype(float)
        nC = np.bincount(idx[ok & B], minlength=2 * S.nE).astype(float)
        sT = np.bincount(idx[ok & A], weights=v[ok & A], minlength=2 * S.nE)
        sC = np.bincount(idx[ok & B], weights=v[ok & B], minlength=2 * S.nE)
        both = (nT > 0) & (nC > 0)
        d = np.where(both, sT / np.maximum(nT, 1) - sC / np.maximum(nC, 1), 0.0).reshape(S.nE, 2)
        w = np.where(both, nT, 0.0).reshape(S.nE, 2)
        den = w.sum(axis=1)
        return np.where(den > 0, (d * w).sum(axis=1) / np.maximum(den, 1e-12), np.nan)

    def var_e(self, v, A, B) -> np.ndarray:
        """Within-episode variance of the T-C contrast (for inverse-variance weights, R6)."""
        S = self.S
        out = np.full(S.nE, np.nan)
        for e in range(S.nE):
            ie = (S.e == e) & self.keep & ~np.isnan(v)
            a, b = v[ie & A], v[ie & B]
            if len(a) >= 2 and len(b) >= 2:
                out[e] = a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)
        return out


# ── placebo eligibility and draws ──────────────────────────────────────────────────────────────────────────────
def pasangan_layak(S: Sampel, log, excl_covid_pair: bool = False) -> list[list[int]]:
    """Per episode: pre-wave indices j of eligible placebo pairs (PAP §6.1 + rule 4 after re-contamination)."""
    el = [[] for _ in range(S.nE)]
    m = S.masks
    for jj in range(K.NW - 1):
        j = np.full(S.nE, jj)
        j[S.j_act == jj] = -1                                   # never the actual pair
        if excl_covid_pair:
            j[j == K.COVID_PAIR_J] = -1
        p = Pasangan(S, j)
        nT = np.bincount(S.e[p.keep & m["T"]], minlength=S.nE)
        nT6 = np.bincount(S.e[p.keep & m["T6"]], minlength=S.nE)
        nC = np.bincount(S.e[p.keep & m["Cs"]], minlength=S.nE)
        post_ws, post_es = K.WIN_START[K.WAVES[jj + 1]], K.ENUM_START[K.WAVES[jj + 1]]
        for e in range(S.nE):
            if j[e] < 0:
                continue
            if post_ws <= S.eps.main_date.iloc[e] <= post_es:   # post window contains the quake
                continue
            need_T = nT6[e] if (S.eps.perluasan_VI.iloc[e] and not S.eps.utama.iloc[e]) else nT[e]
            if need_T >= K.MIN_T and nC[e] >= K.MIN_C:
                el[e].append(jj)
    tab = pd.DataFrame({"ep": S.eps.ep, "label": S.eps.label, "j_aktual": S.j_act,
                        "pasangan_plasebo": [",".join(f"{K.WAVES[j]}-{K.WAVES[j + 1]}" for j in x) for x in el],
                        "n_plasebo": [len(x) for x in el]})
    log.info(("eligible placebo pairs per episode" + (" (without 2018-2021)" if excl_covid_pair else "") + ":\n")
             + tab[S.eps.utama | S.eps.perluasan_VI].to_string(index=False))
    return el


def undi(el: list[list[int]], rng: np.random.Generator) -> np.ndarray:
    return np.array([rng.choice(x) if len(x) else -1 for x in el])


# ── estimands ──────────────────────────────────────────────────────────────────────────────────────────────────
def spesifikasi(S: Sampel, p: Pasangan, SB: Sampel | None, pb: Pasangan | None, p24: Pasangan, p48: Pasangan,
                pv1: Pasangan, pbv1: Pasangan | None, full: bool = True) -> dict:
    """Per-episode vectors for every estimand: name -> (vector over episodes, episode weights or None, selection)."""
    m = S.masks
    E = S.eps
    utama = E.utama.to_numpy(); perl = E.perluasan_VI.to_numpy(); v1set = E.v1_utama.to_numpy()
    T, C, Cs, Cf, VI, VII, VIII, Rr = (m[k] for k in ("T", "C", "Cs", "Cf", "VI", "VII", "VIII", "R"))
    dY = p.delta("conf_any")
    lead_ep = utama & (p.j >= 1)
    out = {}

    def add(name, vec, sel=utama, w=None):
        out[name] = (np.where(sel, vec, np.nan), w)

    # §5.1-5.3 main, bracket, secondary weights
    add("tau", p.kontras(dY, T, Cs))
    add("tau_A", p.ancova(T, Cs))
    add("tau_lead7", p.kontras(dY, T, Cs), sel=lead_ep)
    nT = np.bincount(S.e[p.keep & T & ~np.isnan(dY)], minlength=S.nE).astype(float)
    add("tau_bobot_T", p.kontras(dY, T, Cs), w=nT)
    # §5.4 v1 specification (max-of-members outcome, all-footprint C, v1 contamination days, v1 episode set)
    add("tau_v1_cw2", pv1.kontras(pv1.delta("conf_any_max"), T, C), sel=v1set)
    if SB is not None:
        mb = SB.masks
        add("tau_v1_b12", pbv1.kontras(pbv1.delta("conf_any_max"), mb["T"], mb["C"]), sel=SB.eps.v1_utama.to_numpy())
        add("R7_crosswalk_b12", pb.kontras(pb.delta("conf_any"), mb["T"], mb["Cs"]))
    # §5.5 dose bands
    for b, Mb in (("VI", VI), ("VII", VII), ("VIII", VIII)):
        add(f"dosis_{b}", p.kontras(dY, Mb, Cs, minA=K.MIN_BAND))
    # §5.2 leads (event-study)
    for k in K.LEADS_ALL:
        add(f"lead_m{-k}", p.kontras(p.lead("conf_any", k), T, Cs))
    if not full:
        return out
    # §9 first stage (level at post), observable episodes only
    obs = p.tahap1_teramati()
    eq = p.post("eq_rep_any")
    for b, Mb in (("VI", VI), ("VII", VII), ("VIII", VIII), ("T", T)):
        add(f"F_{b}", p.kontras(eq, Mb, Cs, minA=K.MIN_BAND if b != "T" else 1), sel=utama & obs)
    add("F_C_vs_R", p.kontras(eq, Cs, Rr), sel=utama & obs)
    add("F_korban_T", p.kontras(p.post("eq_death_any"), T, Cs), sel=utama & obs)
    add("F_korban_VIII", p.kontras(p.post("eq_death_any"), VIII, Cs, minA=K.MIN_BAND), sel=utama & obs)
    add("CR_konflik", p.kontras(dY, Cs, Rr))
    # §10 mechanisms
    add("MA_pencurian_minus_penganiayaan", p.kontras(p.delta("crime_theft") - p.delta("crime_assault"), T, Cs))
    pre_w = p.j
    cause = np.where((pre_w >= K.WIDX[2011])[S.e], p.delta("cause_prop_policy"), p.delta("conf_cause_prop"))
    add("MB_sebab_harta_kebijakan", p.kontras(cause, T, Cs), sel=utama & (pre_w >= K.WIDX[2008]))
    add("MC_C_dekat_vs_jauh", p.kontras(dY, Cs, Cf, minB=K.MIN_C_FAR))
    add("MD_musyawarah", p.kontras(p.delta("musy_n"), T, Cs), sel=utama & (pre_w >= K.WIDX[2018]))
    post_w = p.j + 1
    aidsel = utama & np.isin(post_w, [K.WIDX[2008], K.WIDX[2011]])
    add("MBp_bantuan_pusat", p.kontras(p.post("aid_center"), T, Cs), sel=aidsel)
    add("MBp_bantuan_kab", p.kontras(p.post("aid_kab"), T, Cs), sel=aidsel)
    add("MBpp_perkelahian_aparat", p.kontras(p.delta("conf_gov_any"), T, Cs), sel=utama & (pre_w >= K.WIDX[2008]))
    add("MAp_pencurian", p.kontras(p.delta("crime_theft"), T, Cs))
    add("MAp_penganiayaan", p.kontras(p.delta("crime_assault"), T, Cs))
    add("MAp_pencurian_minus_perkelahian", p.kontras(p.delta("crime_theft") - dY, T, Cs))
    fase = E.fase.to_numpy()
    add("H_fase_awal", p.kontras(dY, T, Cs), sel=utama & (fase == "awal"))
    add("H_fase_akhir", p.kontras(dY, T, Cs), sel=utama & (fase == "akhir"))
    # §11 heterogeneity
    for name, z in (("riwayat", p.riwayat()), ("multietnis", p.flag_pre("multi_ethnic")), ("krb", m["krb"])):
        z1 = np.nan_to_num(z) == 1; z0 = np.nan_to_num(z, nan=-1) == 0
        t1 = p.kontras(dY, T & z1, Cs & z1); t0 = p.kontras(dY, T & z0, Cs & z0)
        add(f"HET_{name}_1", t1); add(f"HET_{name}_0", t0); add(f"HET_{name}_selisih", t1 - t0)
    # §12 robustness
    add("R1_tanpa_sumbar", p.kontras(dY, T, Cs), sel=utama & (E.ep.to_numpy() != K.EP_SUMBAR))
    kel = np.nan_to_num(p.pre("st_kel")) > 0
    add("R2_tanpa_kelurahan", p.kontras(dY, T & ~kel, Cs & ~kel))
    add("R3_bebas_covid", p.kontras(dY, T, Cs), sel=utama & ~E.covid_pra.to_numpy() & ~E.covid_sesudah.to_numpy())
    add("R4_T6", p.kontras(dY, m["T6"], Cs))
    add("R4_T75", p.kontras(dY, m["T75"], Cs))
    add("R4_perluasan_VI", p.kontras(dY, m["T6"], Cs), sel=utama | perl)
    add("R5_pasti", p.kontras(dY, m["pastiT"], m["pastiC"]))
    add("R5_alt_shakemap", p.kontras(dY, m["altT"], m["altC"]), sel=utama & E.alt_ada.to_numpy())
    add("R5_mmi_titik", p.kontras(dY, m["ptT"], m["ptC"]))
    add("R6_tanpa_dua_terbesar", p.kontras(dY, T, Cs), sel=utama & ~np.isin(E.ep.to_numpy(), [K.EP_SUMBAR, K.EP_PIDIE]))
    ve = p.var_e(dY, T, Cs)
    add("R6_bobot_invers_varians", p.kontras(dY, T, Cs), w=np.where(ve > 0, 1 / np.where(ve > 0, ve, 1), np.nan))
    add("R7_maks_anggota", p.kontras(p.delta("conf_any_max"), T, Cs))
    add("R7_longgar_anggota", p.kontras(p.delta("conf_any_lg"), T, Cs))
    single = (p.pre("n_vil") == 1) & (p.post("n_vil") == 1)
    add("R7_anggota_tunggal", p.kontras(dY, T & single, Cs & single))
    add("R8_C_seluruh_jejak", p.kontras(dY, T, C))
    add("R8_dicocokkan", p.dicocokkan(dY, T, Cs, utama))
    add("R8_strata_pesisir", p.strata(dY, T, Cs, p.flag_pre("coastal")))
    add("R9_pencemaran_24", p24.kontras(p24.delta("conf_any"), T, Cs))
    add("R9_pencemaran_48", p48.kontras(p48.delta("conf_any"), T, Cs))
    add("R10_isian_kosong", p.kontras(p.delta("conf_miss"), T, Cs))
    add("R10_kematian", p.kontras(p.delta("conf_death_any"), T, Cs))
    add("R11_baseline_rata", p.kontras(p.baseline_rata("conf_any"), T, Cs))
    # descriptives that are scalars (slope) are stored as a one-episode vector
    sl = np.full(S.nE, np.nan); sl[0] = p.kemiringan(dY, (m["T6"] | C | T) & m["not_dki"] & (S.rows.samep.to_numpy()))
    out["dosis_kemiringan_per_MMI"] = (sl, None)
    return out


def rata(vec: np.ndarray, w: np.ndarray | None) -> float:
    ok = ~np.isnan(vec)
    if w is not None:
        ok &= ~np.isnan(w)
    if not ok.any():
        return np.nan
    return float(vec[ok].mean()) if w is None else float(np.average(vec[ok], weights=w[ok]))


def ringkas(vecs: dict) -> dict:
    return {k: rata(v, w) for k, (v, w) in vecs.items()}


def dasar(S: Sampel, p: Pasangan, col: str, A: np.ndarray, sel: np.ndarray, level: bool = False) -> float:
    """Equal-weight mean over selected episodes of the group pre mean (reporting base, PAP §8); for level
    estimands (first stage, aid) the comparison-group post mean."""
    mT, n = p.mean_e(p.post(col) if level else p.pre(col), A)
    use = sel & (n > 0)
    return float(mT[use].mean()) if use.any() else np.nan


LEVEL = {"F_VI", "F_VII", "F_VIII", "F_T", "F_C_vs_R", "F_korban_T", "F_korban_VIII", "MBp_bantuan_pusat",
         "MBp_bantuan_kab"}
BASE_DRAW = {"conf_any": "tau", "crime_theft": "MAp_pencurian", "crime_assault": "MAp_penganiayaan",
             "conf_cause_prop": "MB_sebab_harta_kebijakan", "musy_n": "MD_musyawarah", "conf_gov_any": "MBpp_perkelahian_aparat"}


BASE_COL = {"MA_pencurian_minus_penganiayaan": "crime_theft", "MAp_pencurian": "crime_theft",
            "MAp_penganiayaan": "crime_assault", "MAp_pencurian_minus_perkelahian": "crime_theft",
            "MB_sebab_harta_kebijakan": "conf_cause_prop", "MD_musyawarah": "musy_n", "MBpp_perkelahian_aparat": "conf_gov_any",
            "R10_isian_kosong": "conf_miss", "R10_kematian": "conf_death_any", "F_VI": "eq_rep_any", "F_VII": "eq_rep_any",
            "F_VIII": "eq_rep_any", "F_T": "eq_rep_any", "F_C_vs_R": "eq_rep_any", "F_korban_T": "eq_death_any",
            "F_korban_VIII": "eq_death_any", "MBp_bantuan_pusat": "aid_center", "MBp_bantuan_kab": "aid_kab",
            "R7_maks_anggota": "conf_any_max", "R7_longgar_anggota": "conf_any_lg", "tau_v1_cw2": "conf_any_max",
            "tau_v1_b12": "conf_any_max"}


# ── inference helpers ──────────────────────────────────────────────────────────────────────────────────────────
def fisher(est: float, ri: np.ndarray):
    ri = ri[~np.isnan(ri)]
    if len(ri) < 20 or np.isnan(est):
        return np.nan, np.nan, np.nan, np.nan, np.nan
    mu = ri.mean()
    dev = np.abs(ri - mu)
    p = float(np.mean(dev >= abs(est - mu)))
    q = float(np.quantile(dev, 0.95))
    return p, est - mu - q, est - mu + q, mu, float(ri.std(ddof=1))


def cv3(vec: np.ndarray, w: np.ndarray | None):
    ok = ~np.isnan(vec) if w is None else ~np.isnan(vec) & ~np.isnan(w)
    idx = np.flatnonzero(ok)
    E = len(idx)
    if E < 3:
        return np.nan, np.nan, np.nan, [np.nan], E
    loo = []
    for i in idx:
        v2 = vec.copy(); v2[i] = np.nan
        loo.append(rata(v2, w))
    loo = np.array(loo)
    se = np.sqrt((E - 1) / E * ((loo - loo.mean()) ** 2).sum())
    t = stats.t.ppf(0.975, E - 1)
    est = rata(vec, w)
    return se, est - t * se, est + t * se, loo, E


def keseimbangan(S: Sampel, p: Pasangan, with_outcome: bool) -> pd.DataFrame:
    """T vs same-province C on 2005 covariates (and pre-period outcome rows in aktual mode), equal episode weights."""
    m = S.masks; utama = S.eps.utama.to_numpy()
    cov = {"pesisir_2005": S.Y["coastal"][S.u, 0], "pertanian_2005": S.Y["agri_main"][S.u, 0],
           "multietnis_2005": S.Y["multi_ethnic"][S.u, 0], "kelurahan_2005": S.Y["st_kel"][S.u, 0],
           "perkotaan_2005": S.Y["urban"][S.u, 0], "SD_per_desa_2005": S.Y["fac_sd_n"][S.u, 0],
           "puskesmas_2005": S.Y["fac_pusk"][S.u, 0], "pasar_2005": S.Y["fac_market"][S.u, 0],
           "log_penduduk_2005": np.log1p(S.Y["pop"][S.u, 0]), "jarak_hiposentral_km": S.rows.dist_hypo_km.to_numpy(),
           "zona_KRB_tinggi": m["krb"].astype(float)}
    if with_outcome:
        cov["perkelahian_pra"] = p.pre("conf_any"); cov["riwayat_perkelahian"] = p.riwayat()
    rows = []
    for name, v in cov.items():
        mT, nT = p.mean_e(v, m["T"]); mC, nC = p.mean_e(v, m["Cs"])
        sdT = np.array([np.nanstd(v[(S.e == e) & p.keep & m["T"]]) if nT[e] > 1 else np.nan for e in range(S.nE)])
        sdC = np.array([np.nanstd(v[(S.e == e) & p.keep & m["Cs"]]) if nC[e] > 1 else np.nan for e in range(S.nE)])
        sdp = np.sqrt((sdT ** 2 + sdC ** 2) / 2)
        d = (mT - mC) / np.where(sdp > 0, sdp, np.nan)
        use = utama & (nT > 0) & (nC > 0)
        rows.append(dict(variabel=name, rata_T=np.nanmean(mT[use]), rata_C=np.nanmean(mC[use]),
                         beda_standar=np.nanmean(d[use]), n_episode=int(use.sum()),
                         n_T=int(nT[utama].sum()), n_C=int(nC[utama].sum())))
    return pd.DataFrame(rows)


def daya_pratren(D: pd.DataFrame, est: dict, base: float, log) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Joint Wald test of leads with the RI covariance; power against linear differential trends (Roth 2022)."""
    cols = [f"lead_m{-k}" for k in K.LEADS_WALD] + ["tau_lead7"]
    Dd = D[cols].dropna()
    V = np.cov(Dd.to_numpy().T)
    mu_ri = Dd.mean().to_numpy()
    b = np.array([est[c] for c in cols])
    Vp = V[:3, :3]
    Vinv = np.linalg.pinv(Vp)
    bp = b[:3] - mu_ri[:3]                      # centred on the placebo mean, as the RI p-value is
    W = float(bp @ Vinv @ bp) if not np.isnan(bp).any() else np.nan
    crit = stats.chi2.ppf(0.95, 3)
    pW = float(1 - stats.chi2.cdf(W, 3)) if not np.isnan(W) else np.nan
    rng = np.random.default_rng(K.SEED)
    rows = []
    for share in K.POWER_TREND_SHARES:
        g = share * base
        mu = np.array([(k + 1) * g for k in K.LEADS_WALD] + [g])     # E[beta_k] = gamma (k+1); bias on tau = gamma
        ncp = float(mu[:3] @ Vinv @ mu[:3])
        power = float(1 - stats.ncx2.cdf(crit, 3, ncp))
        Z = rng.multivariate_normal(mu, V, size=K.N_MC_POWER)
        Wz = np.einsum("ij,jk,ik->i", Z[:, :3], Vinv, Z[:, :3])
        pas = Wz <= crit
        rows.append(dict(tren_pct_dasar=int(100 * share), gamma_pp=100 * g, daya=power, p_lolos=float(pas.mean()),
                         E_tau_bersyarat_lolos_pp=100 * float(Z[pas, 3].mean()) if pas.any() else np.nan,
                         bias_tau_pp=100 * g))
    P = pd.DataFrame(rows)
    T = pd.DataFrame([dict(statistik="Wald_3_lead", nilai=W, p=pW, n_undian=len(Dd), dasar_pp=100 * base)])
    log.info(f"pre-trend Wald (RI cov, {len(Dd)} draws): W = {W:.3f}, p = {pW:.3f}; base {100 * base:.2f} pp\n"
             + P.round(4).to_string(index=False))
    return T, P, V, mu_ri


# ── main ───────────────────────────────────────────────────────────────────────────────────────────────────────
def main() -> None:
    t0 = time.time()
    log.info(f"MODE {MODE}; N_RI {ARGS.n_ri}; seed {K.SEED}")
    if MODE == "aktual" and not K.pap_beku():
        log.error("REFUSED: --mode aktual requires PAP_v2.md with sha256 equal to PAP_v2.sha256 (PAP §15.2)")
        sys.exit(2)
    K.check_crosswalk(log)
    S = bangun(f"c01_panel_satuan{K.SUFX}.parquet", f"c01_satuan_episode{K.SUFX}.parquet", log)
    S.eps["alt_ada"] = [bool(np.any(~np.isnan(S.rows.mmi_alt.to_numpy()[S.e == e])) and
                             (S.masks["altT"][S.e == e].sum() >= 1)) for e in range(S.nE)]
    SB = bangun(f"c01_panel_satuan_b12{K.SUFX}.parquet", f"c01_satuan_episode_b12{K.SUFX}.parquet", log)
    SB.eps["alt_ada"] = False
    assert (SB.eps.ep.to_numpy() == S.eps.ep.to_numpy()).all()
    el = pasangan_layak(S, log)
    el_nc = pasangan_layak(S, log, excl_covid_pair=True)
    pd.DataFrame({"ep": S.eps.ep, "label": S.eps.label, "utama": S.eps.utama, "perluasan_VI": S.eps.perluasan_VI,
                  "pra_aktual": [K.WAVES[j] if j >= 0 else None for j in S.j_act],
                  "pasangan_plasebo": [",".join(f"{K.WAVES[j]}-{K.WAVES[j + 1]}" for j in x) for x in el],
                  "pasangan_plasebo_tanpa_2018_2021": [",".join(f"{K.WAVES[j]}-{K.WAVES[j + 1]}" for j in x) for x in el_nc]}
                 ).to_csv(K.TAB / f"c02_pasangan_plasebo{SUF}.csv", index=False)
    for e in np.flatnonzero(S.eps.utama.to_numpy()):
        assert len(el[e]) > 0, f"main episode {S.eps.ep.iloc[e]} has no eligible placebo pair"

    def semua(j, allow_actual=False):
        p = Pasangan(S, j, allow_actual=allow_actual)
        pb = Pasangan(SB, j, allow_actual=allow_actual)
        p24 = Pasangan(S, j, months=K.CONTAM_MONTHS_ALT[0], allow_actual=allow_actual)
        p48 = Pasangan(S, j, months=K.CONTAM_MONTHS_ALT[1], allow_actual=allow_actual)
        pv1 = Pasangan(S, j, window_days=K.V1["CONTAM_DAYS"], allow_actual=allow_actual)
        pbv1 = Pasangan(SB, j, window_days=K.V1["CONTAM_DAYS"], allow_actual=allow_actual)
        return p, spesifikasi(S, p, SB, pb, p24, p48, pv1, pbv1)

    # (pseudo-)actual assignment
    if MODE == "aktual":
        j0, allow = S.j_act.copy(), True
    else:
        j0, allow = undi(el, np.random.default_rng(K.SEED_PSEUDO)), False
    p0, vecs = semua(j0, allow)
    est = ringkas(vecs)
    log.info("assignment used: " + ", ".join(f"{l}:{K.WAVES[j]}-{K.WAVES[j + 1]}" if j >= 0 else f"{l}:-"
                                             for l, j in zip(S.eps.label, j0) if S.eps.utama[S.eps.label == l].any()))
    # R3 direct COVID test: fixed pairs 2018-2021 and 2021-2024 on episodes whose actual pair is another one
    for jj, name in ((K.WIDX[2018], "R3_uji_langsung_2018_2021"), (K.WIDX[2021], "R3_uji_langsung_2021_2024")):
        j = np.where(S.j_act == jj, -1, jj)
        pj = Pasangan(S, j)
        v = pj.kontras(pj.delta("conf_any"), S.masks["T"], S.masks["Cs"], minA=K.MIN_T, minB=K.MIN_C)
        vecs[name] = (np.where(S.eps.utama.to_numpy(), v, np.nan), None)
        est[name] = rata(*vecs[name])
    nTc = np.bincount(S.e[p0.keep & S.masks["T"] & ~np.isnan(p0.delta("conf_any"))], minlength=S.nE)
    nCc = np.bincount(S.e[p0.keep & S.masks["Cs"] & ~np.isnan(p0.delta("conf_any"))], minlength=S.nE)
    sh = nTc[S.eps.utama] / nTc[S.eps.utama].sum()
    log.info(f"effective shocks: equal weights {int(S.eps.utama.sum())}; unit weights 1/sum s_e^2 = {1 / (sh ** 2).sum():.2f}")

    # RI draws
    rng = np.random.default_rng(K.SEED)
    draws, draws_nc, bases = [], [], []
    for r in range(ARGS.n_ri):
        j = undi(el, rng)
        _, v = semua(j)
        d = ringkas(v)
        p_ = Pasangan(S, j)
        for col, nm in BASE_DRAW.items():
            d[f"_dasar_{col}"] = dasar(S, p_, col, S.masks["T"], ~np.isnan(v[nm][0]))
        d["_n_episode_tau"] = int((~np.isnan(v["tau"][0])).sum())
        draws.append(d)
        if r % 200 == 0:
            log.info(f"  RI draw {r}/{ARGS.n_ri} ({time.time() - t0:.0f} s)")
    D = pd.DataFrame(draws)
    rng2 = np.random.default_rng(K.SEED + 1)
    for r in range(ARGS.n_ri):
        j = undi(el_nc, rng2)
        p_ = Pasangan(S, j)
        pv = Pasangan(S, j, window_days=K.V1["CONTAM_DAYS"])
        v = spesifikasi(S, p_, None, None, p_, p_, pv, None, full=False)
        draws_nc.append(ringkas(v))
    Dnc = pd.DataFrame(draws_nc)
    D.to_parquet(K.CLEAN / f"c02_ri_undian{SUF}.parquet", index=False)
    Dnc.to_parquet(K.CLEAN / f"c02_ri_undian_tanpa_2018_2021{SUF}.parquet", index=False)
    log.info(f"RI done: {len(D)} draws x {D.shape[1]} estimands ({time.time() - t0:.0f} s)")

    # summary table
    rows = []
    for name, (vec, w) in vecs.items():
        ri = D[name].to_numpy() if name in D else D["tau"].to_numpy()
        p_ri, lo, hi, mu, sd = fisher(est[name], ri)
        se3, lo3, hi3, loo, E = cv3(vec, w)
        col = BASE_COL.get(name, "conf_any")
        grpA = S.masks["Cs"] if name in ("CR_konflik", "MC_C_dekat_vs_jauh") or name in LEVEL else S.masks["T"]
        sel = ~np.isnan(vec)
        base = dasar(S, p0, col, grpA, sel, level=name in LEVEL) if col in S.Y else np.nan
        loo = np.asarray(loo, float)
        loo_lo = 100 * np.nanmin(loo) if np.isfinite(loo).any() else np.nan
        loo_hi = 100 * np.nanmax(loo) if np.isfinite(loo).any() else np.nan
        ri_nc = Dnc[name].to_numpy() if name in Dnc else np.full(1, np.nan)
        rows.append(dict(estimand=name, estimasi_pp=100 * est[name], n_episode=E, dasar_pra_pp=100 * base,
                         estimasi_pct_dasar=100 * est[name] / base if base else np.nan,
                         p_ri=p_ri, ci95_fisher_lo_pp=100 * lo, ci95_fisher_hi_pp=100 * hi,
                         ci95_normal_lo_pp=100 * (est[name] - K.Z_ALPHA * sd), ci95_normal_hi_pp=100 * (est[name] + K.Z_ALPHA * sd),
                         rata_plasebo_pp=100 * mu, sd_ri_pp=100 * sd, sd_ri_tanpa_2018_2021_pp=100 * np.nanstd(ri_nc, ddof=1) if np.isfinite(ri_nc).sum() > 20 else np.nan,
                         se_cv3_pp=100 * se3, ci95_cv3_lo_pp=100 * lo3, ci95_cv3_hi_pp=100 * hi3,
                         loo_min_pp=loo_lo, loo_max_pp=loo_hi))
    O = pd.DataFrame(rows)
    O.to_csv(K.TAB / f"c02_estimasi{SUF}.csv", index=False)
    pd.set_option("display.width", 300); pd.set_option("display.max_rows", 200)
    log.info("\n" + O[["estimand", "estimasi_pp", "n_episode", "dasar_pra_pp", "p_ri", "ci95_fisher_lo_pp",
                       "ci95_fisher_hi_pp", "sd_ri_pp", "se_cv3_pp", "loo_min_pp", "loo_max_pp"]].round(3).to_string(index=False))

    # per-episode table (labels only)
    per = S.eps[["ep", "label", "utama", "perluasan_VI", "v1_utama", "fase"]].copy()
    per["pra"] = [K.WAVES[j] if j >= 0 else None for j in j0]
    per["sesudah"] = [K.WAVES[j + 1] if j >= 0 else None for j in j0]
    per["n_T_bersih"], per["n_C_bersih"] = nTc, nCc
    for name in ("tau", "tau_A", "tau_v1_cw2", "R7_crosswalk_b12", "dosis_VI", "dosis_VII", "dosis_VIII", "lead_m2",
                 "lead_m3", "lead_m4", "lead_m5", "F_T", "F_VI", "F_VII", "F_VIII", "MA_pencurian_minus_penganiayaan",
                 "MB_sebab_harta_kebijakan", "MC_C_dekat_vs_jauh", "MD_musyawarah", "R8_dicocokkan", "R11_baseline_rata"):
        per[name + "_pp"] = 100 * vecs[name][0]
    per.to_csv(K.TAB / f"c02_per_episode{SUF}.csv", index=False)

    # MDE (PAP §13): 2.80 x SD of the RI distribution, in pp and in % of the placebo T pre mean
    base_pl = float(D["_dasar_conf_any"].mean())
    mde_rows = []
    for name in ["tau", "tau_A", "tau_lead7", "tau_bobot_T", "tau_v1_cw2", "MA_pencurian_minus_penganiayaan",
                 "MB_sebab_harta_kebijakan", "MC_C_dekat_vs_jauh", "MD_musyawarah", "MBpp_perkelahian_aparat",
                 "MAp_pencurian", "MAp_penganiayaan", "dosis_VI", "dosis_VII", "dosis_VIII", "lead_m2", "lead_m3",
                 "lead_m4", "F_T", "CR_konflik", "HET_riwayat_selisih", "HET_multietnis_selisih", "HET_krb_selisih",
                 "R8_dicocokkan", "R11_baseline_rata"]:
        ri = D[name].to_numpy()
        ok = ~np.isnan(ri)
        sd = float(np.nanstd(ri, ddof=1)) if ok.sum() > 20 else np.nan
        nd = D.loc[ok, "_n_episode_tau"].mean() if name == "tau" else np.nan
        col = BASE_COL.get(name, "conf_any")
        bcol = float(D[f"_dasar_{col}"].mean()) if f"_dasar_{col}" in D else np.nan
        mde_rows.append(dict(estimand=name, n_undian_valid=int(ok.sum()), n_nilai_unik=int(pd.Series(ri[ok]).round(10).nunique()),
                             rata_plasebo_pp=100 * float(np.nanmean(ri)) if ok.any() else np.nan, sd_ri_pp=100 * sd,
                             mde_pp=100 * K.MDE_FACTOR * sd,
                             dasar_plasebo_pp=100 * bcol, mde_pct_dasar=100 * K.MDE_FACTOR * sd / bcol if bcol else np.nan,
                             n_episode_rata=nd))
    MDE = pd.DataFrame(mde_rows)
    MDE.to_csv(K.TAB / f"c02_mde{SUF}.csv", index=False)
    log.info("MDE from placebo pairs:\n" + MDE.round(3).to_string(index=False))

    # pre-trend test and power; HonestDiD inputs (RI covariance, and jackknife covariance for R12)
    Tw, Pw, V, mu_ri = daya_pratren(D, est, base_pl, log)
    Tw.to_csv(K.TAB / f"c02_pratren_wald{SUF}.csv", index=False)
    Pw.to_csv(K.TAB / f"c02_daya_pratren{SUF}.csv", index=False)
    cols = [f"lead_m{-k}" for k in K.LEADS_WALD] + ["tau_lead7"]
    b = np.array([est[c] for c in cols])
    # jackknife covariance over episodes with leads
    lead_ep = np.flatnonzero(S.eps.utama.to_numpy() & (j0 >= 1))
    J = []
    for e in lead_ep:
        vv = []
        for c in cols:
            v2 = vecs[c][0].copy(); v2[e] = np.nan
            vv.append(rata(v2, None))
        J.append(vv)
    J = np.array(J)
    Vjk = (len(J) - 1) / len(J) * np.cov(J.T, bias=True) * len(J) if len(J) >= 3 else np.full((4, 4), np.nan)
    bv = pd.DataFrame({"koef": cols, "b": b, "b_terpusat_ri": b - mu_ri})
    for i, c in enumerate(cols):
        bv[f"V_ri_{c}"] = V[:, i]
        bv[f"V_jk_{c}"] = Vjk[:, i]
    bv.to_csv(K.TAB / f"c02_honestdid_bV{SUF}.csv", index=False)

    # balance (non-outcome 2005 covariates; outcome rows only in aktual mode)
    keseimbangan(S, p0, with_outcome=(MODE == "aktual")).to_csv(K.TAB / f"c02_keseimbangan{SUF}.csv", index=False)
    # stacked first-difference file for boottest (c04): episode position, D, dY, equal-episode weights
    dY = p0.delta("conf_any")
    T, Cs = S.masks["T"], S.masks["Cs"]
    use = p0.keep & ~np.isnan(dY) & (T | Cs) & S.eps.utama.to_numpy()[S.e]
    e = S.e[use]; D_ = T[use].astype(int)
    nT_e = np.bincount(e[D_ == 1], minlength=S.nE); nC_e = np.bincount(e[D_ == 0], minlength=S.nE)
    w = np.where(D_ == 1, 1 / (2 * nT_e[e]), 1 / (2 * nC_e[e]))
    pd.DataFrame({"e": e + 1, "D": D_, "dY": dY[use], "w": w}).to_csv(K.TAB / f"c02_tumpukan{SUF}.csv", index=False)
    log.info(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
