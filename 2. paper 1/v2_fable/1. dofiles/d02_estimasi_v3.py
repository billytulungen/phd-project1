"""
d02_estimasi_v3.py  (v2_fable, PAP v3)
------------------
Every estimand of PAP v3 sections 5-12 on the d01 sample (crosswalk CAS26-R), derived from the frozen
c02_estimasi.py (through c11_estimasi_cas26.py) and from the audit code z_audit_02/03/05.

What changed against the frozen v2 code (PAP v3 section 0; nothing else):
  - PRIMARY INFERENCE = CV3 jackknife over episodes, t(E-1) interval and p-value, for every estimand. The
    placebo-in-time distribution is ENUMERATED in full (all combinations of one eligible placebo pair per episode;
    seeded Monte Carlo only above K.MAX_ENUM combinations, flagged) and is reported as a reference distribution,
    with its measured coverage (--mode plasebo), never as the basis of a "rules out" statement. No RI columns for
    leads (audit B1: the placebo assignments do not share the lead's episode composition).
  - Computation is by (episode, pair) CELLS: every estimand is a (weighted) mean over episodes of a per-episode
    quantity that depends only on that episode's pair, so six evaluations give every placebo cell.
  - Pre-trend Wald (Hotelling) and the HonestDiD inputs use the episode-jackknife covariance on FIXED episode sets:
    L1 = episodes with lead -2 (vector lead -2, tau), L3 = episodes with leads -4..-2 (vector lead -4, -3, -2, tau).
  - Lead rule = PAP section 7 wording (d01.kontaminasi_antara; audit B2). Lead composition is tabulated.
  - R3 direct COVID test = permutation of the pair label over each episode's eligible placebo pairs (audit B3).
  - riwayat(): missing stays missing (audit B4); the same for the kelurahan flag of R2.
  - R7 second-best crosswalk = CW2 (frozen c01 sample, hash-checked) instead of B12.
  - R12 = composition-balanced event study (five episodes, units clean and observed at all five waves).
  - tau_A is a secondary estimand; its algebraic decomposition is written out per episode.
  - MDE = (t_{.975,E-1} + t_{.80,E-1}) x SE_CV3, SE_CV3 from the placebo assignments (root mean square).
  - Pre-trend power by simulation calibrated to the placebo cells (no actual pair is read for it).
  - Alternative estimators (Wing et al. weights, Callaway-Sant'Anna type, Borusyak et al. type, MMI slope) as a
    pre-specified descriptive appendix; in --mode plasebo they run on a pseudo timing one wave early.

Modes
  --mode plasebo : every episode gets a PLACEBO pair (seed K.SEED_PSEUDO) as pseudo-actual; all power / MDE /
                   coverage numbers of PAP section 13 come from here. No actual pair is ever formed.
  --mode aktual  : actual pairs. REFUSES unless sha256(PAP_v3.md) == PAP_v3.sha256 (PAP section 15.2).
Outputs carry the suffix _v3_PLASEBO or _v3. Aggregates only: no village code or unit id leaves the script.

Input:  v2_fable/4. cleandata/d01_*_v3.parquet; frozen CW2 sample c01_*.parquet (R7)
Output: v2_fable/5. output/tables/d02_{estimasi, per_episode, sel_plasebo, sel_plasebo_lead, pasangan_plasebo, mde, cakupan,
        pratren, daya_pratren, honestdid_bV, komposisi_lead, ancova_dekomposisi, keseimbangan, tumpukan, bh,
        alternatif, alternatif_kohort}{SUF}.csv; log v2_fable/2. log/d02_estimasi{SUF}.log
"""
from __future__ import annotations

import argparse
import itertools
import sys
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import d00_konfig_v3 as K  # noqa: E402
from d01_sampel_v3 import kontaminasi, kontaminasi_antara  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["plasebo", "aktual"], default="plasebo")
ARGS = ap.parse_args()
MODE = ARGS.mode
SUF = K.SUFX + ("_PLASEBO" if MODE == "plasebo" else "")
log = K.get_log(f"d02_estimasi{SUF}")
NP = K.NW - 1                       # number of adjacent wave pairs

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
    Y03: dict                    # wave -> n_units vector (2000, 2003)
    j_act: np.ndarray
    keep_b: np.ndarray | None    # (n_rows x NW x NW) lead mask of PAP section 7 (None for the CW2 sample)
    masks: dict                  # static row masks
    nE: int


def bangun(kind: str) -> Sampel:
    """kind 'v3': the d01 sample on CAS26-R; kind 'cw2': the frozen c01 sample on CW2 (R7 only)."""
    pre, sfx = ("d01", K.SUFX) if kind == "v3" else ("c01", "")
    if kind == "cw2":
        K.check_inputs(log, K.CW2_SHA256, K.CLEAN)
    EP = pd.read_parquet(K.CLEAN / f"{pre}_episode{sfx}.parquet")
    EP = EP[EP.utama | EP.perluasan_VI | EP.v1_utama].reset_index(drop=True)
    pos = pd.Series(np.arange(len(EP)), index=EP.ep)
    R = pd.read_parquet(K.CLEAN / f"{pre}_satuan_episode{sfx}.parquet")
    R = R[R.ep.isin(EP.ep)].reset_index(drop=True)
    units = np.sort(R.unit_id.unique())
    upos = pd.Series(np.arange(len(units)), index=units)
    R["e"] = pos.loc[R.ep].to_numpy()
    R["u"] = upos.loc[R.unit_id].to_numpy()
    SH = pd.read_parquet(K.CLEAN / f"{pre}_guncangan{sfx}.parquet")
    SH = SH[SH.unit_id.isin(units)].copy()
    SH["u"] = upos.loc[SH.unit_id].to_numpy()
    P = pd.read_parquet(K.CLEAN / f"{pre}_panel_satuan{sfx}.parquet")
    P = P[P.unit_id.isin(units)]
    Y = {}
    ui, wi = upos.loc[P.unit_id].to_numpy(), P.wave.map(K.WIDX).to_numpy()
    for c in OUTCOME_COLS:
        M = np.full((len(units), K.NW), np.nan)
        M[ui, wi] = P[c].to_numpy(float)
        Y[c] = M
    P03 = pd.read_parquet(K.CLEAN / f"{pre}_panel_2000_2003{sfx}.parquet")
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
    keep_b = kontaminasi_antara(R, SH, j_act) if kind == "v3" else None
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
    S = Sampel(EP, R, R.e.to_numpy(), R.u.to_numpy(), SH, Y, Y03, j_act, keep_b, masks, len(EP))
    S.eps["alt_ada"] = [bool(np.any(~np.isnan(ma[S.e == e])) and (masks["altT"][S.e == e].sum() >= 1))
                        for e in range(S.nE)]
    log.info(f"[{kind}] episodes {len(EP)} (main {int(EP.utama.sum())}, VI expansion {int(EP.perluasan_VI.sum())}, "
             f"v1 set {int(EP.v1_utama.sum())}); rows {len(R):,}; units {len(units):,}; shocks {len(SH):,}")
    return S


# ── pair object ────────────────────────────────────────────────────────────────────────────────────────────────
class Pasangan:
    """All row-level quantities for a pre-wave assignment j (per episode; -1 = episode excluded)."""

    def __init__(self, S: Sampel, j: np.ndarray, months: int = K.CONTAM_MONTHS, window_days: int | None = None,
                 allow_actual: bool = False):
        self.S = S
        valid = j >= 0
        if allow_actual:
            assert MODE == "aktual" and K.pap_beku(), "actual pairs requested but PAP_v3 is not frozen"
        else:
            assert not np.any(valid & (j == S.j_act)), "actual pair used without a frozen PAP"
        self.valid = valid
        self.j = np.where(valid, j, 0)
        keep = kontaminasi(S.rows, S.sh, self.j, S.j_act, months=months, window_days=window_days)
        keep &= valid[S.e] & S.masks["not_dki"]
        self.keep = keep
        self.jr = self.j[S.e]
        self.cross = (self.j > S.j_act)[S.e]        # pair lies after the quake: leads must not reach back over it
        self._idx = np.arange(len(self.jr))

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

    def lead_ok(self, w: np.ndarray) -> np.ndarray:
        """Row mask: wave w usable as a lead of the pair's pre wave (PAP section 7): no MMI >= VI shock between the
        lead wave's contamination-window start and the pre wave's enumeration; never across the focal quake."""
        ok = (w >= 0) & (w <= self.jr)
        ok[ok] &= self.S.keep_b[self._idx[ok], w[ok], self.jr[ok]]
        ok &= ~(self.cross & (w <= self.S.j_act[self.S.e]))
        return ok

    def lead(self, col: str, k: int) -> np.ndarray:
        """Pairwise long difference Y[w_pre + k + 1] - Y[w_pre], k <= -2, under the lead rule of PAP section 7."""
        w = self.jr + k + 1
        v = self.Yw(col, w) - self.pre(col)
        ok = self.lead_ok(w)
        if MODE == "plasebo":
            assert not np.any(ok & (w == self.S.j_act[self.S.e]) & (self.jr == self.S.j_act[self.S.e] + 1)), \
                "lead would reproduce the actual contrast"
        return np.where(ok, v, np.nan)

    def baseline_rata(self, col: str) -> np.ndarray:
        """Post minus the mean of all usable pre waves (R11); earlier waves under the lead rule of section 7."""
        n = len(self.jr)
        num = np.zeros(n); den = np.zeros(n)
        for w in range(K.NW - 1):
            ww = np.full(n, w)
            use = self.lead_ok(ww)
            v = self.Yw(col, ww)
            use &= ~np.isnan(v)
            num[use] += v[use]; den[use] += 1
        base = np.where(den > 0, num / np.maximum(den, 1), np.nan)
        return self.post(col) - base

    def seimbang(self, col: str) -> dict:
        """R12: event-study differences on a FIXED unit set: pairs with three leads, units clean under the lead rule
        and observed at all five waves (leads -4, -3, -2, pre, post). Returns {k: row vector}, k = 0 is post - pre."""
        ypre, ypost = self.pre(col), self.post(col)
        ok = (self.jr >= -min(K.LEADS_WALD) - 1) & ~np.isnan(ypre) & ~np.isnan(ypost)
        out = {}
        for k in K.LEADS_WALD:
            w = self.jr + k + 1
            yl = self.Yw(col, w)
            ok &= self.lead_ok(w) & ~np.isnan(yl)
            out[k] = yl - ypre
        out[0] = ypost - ypre
        return {k: np.where(ok, v, np.nan) for k, v in out.items()}

    # pair-dependent unit characteristics
    def riwayat(self) -> np.ndarray:
        """Any mass fight reported before the pre wave. 1 when any observed earlier wave reports one; 0 only when
        EVERY earlier panel wave is observed and reports none; otherwise missing (audit B4: missing is not zero).
        Pre wave 2005: PODES 2003 defines the history and its link is required (PAP section 11.1); a mass fight in
        PODES 2000, where observed, also counts."""
        S = self.S
        out = np.full(len(self.jr), np.nan)
        M = S.Y["conf_any"]
        for jj in range(K.NW):
            sel = self.jr == jj
            if not sel.any():
                continue
            if jj == 0:
                a, b = S.Y03[2003][S.u[sel]], S.Y03[2000][S.u[sel]]
                pos = (a > 0) | (b > 0)                       # comparisons with NaN are False
                v = np.where(np.isnan(a), np.nan, pos.astype(float))
            else:
                H = M[S.u[sel], :jj]
                pos = (H > 0).any(axis=1)
                allobs = ~np.isnan(H).any(axis=1)
                v = np.where(pos, 1.0, np.where(allobs, 0.0, np.nan))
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

    def ancova_bagian(self, A, B) -> dict:
        """Pieces of the identity tau_A = L1 - (pT - pC) rho_C and tau = L1 - L0 (PAP section 5.3), per episode, on
        the units with pre and post observed: L1, L0 = post and pre level gaps; pT, pC = shares with Y_pre > 0;
        rho_C = E[Y_post | C, S=1] - E[Y_post | C, S=0]."""
        pre, post = self.pre("conf_any"), self.post("conf_any")
        both = ~np.isnan(pre) & ~np.isnan(post)
        s1 = np.where(both, (pre > 0).astype(float), np.nan)
        g = lambda v, M: self.mean_e(np.where(both, v, np.nan), M)[0]
        c1, _ = self.mean_e(np.where(both & (pre > 0), post, np.nan), B)
        c0, _ = self.mean_e(np.where(both & ~(pre > 0), post, np.nan), B)
        return dict(L1=g(post, A) - g(post, B), L0=g(pre, A) - g(pre, B), pT=g(s1, A), pC=g(s1, B), rho_C=c1 - c0)

    def kemiringan_e(self, v: np.ndarray, A: np.ndarray):
        """Within-episode OLS slope of v on MMI over rows A, and the weights sxx_e / n_e that make the weighted mean
        of the episode slopes equal to the pooled within-episode slope with episode weights 1/n_e (PAP 5.5)."""
        S = self.S
        ok = A & self.keep & ~np.isnan(v)
        e, x, y = S.e[ok], S.rows.mmi.to_numpy()[ok], v[ok]
        n = np.bincount(e, minlength=S.nE).astype(float)
        xb = np.bincount(e, weights=x, minlength=S.nE) / np.maximum(n, 1)
        yb = np.bincount(e, weights=y, minlength=S.nE) / np.maximum(n, 1)
        sxy = np.bincount(e, weights=(x - xb[e]) * (y - yb[e]), minlength=S.nE)
        sxx = np.bincount(e, weights=(x - xb[e]) ** 2, minlength=S.nE)
        use = (n >= 2) & (sxx > 0)
        return np.where(use, sxy / np.where(use, sxx, 1), np.nan), np.where(use, sxx / np.maximum(n, 1), np.nan)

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
        idx = S.e * 2 + np.nan_to_num(z).astype(int)        # rows with missing z are excluded by `ok`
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


# ── placebo eligibility ────────────────────────────────────────────────────────────────────────────────────────
def pasangan_layak(S: Sampel, tag: str, excl_covid_pair: bool = False) -> list[list[int]]:
    """Per episode: pre-wave indices j of eligible placebo pairs (PAP section 6.2: not the actual pair, post window
    not containing the main shock, rule 4 satisfied after re-contamination)."""
    el = [[] for _ in range(S.nE)]
    m = S.masks
    for jj in range(NP):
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
    log.info(f"[{tag}] eligible placebo pairs per episode" + (" (without 2018-2021)" if excl_covid_pair else "")
             + ":\n" + tab[S.eps.utama | S.eps.perluasan_VI].to_string(index=False))
    return el


# ── estimands ──────────────────────────────────────────────────────────────────────────────────────────────────
def spesifikasi(S: Sampel, p: Pasangan, p24: Pasangan, p48: Pasangan, pv1: Pasangan) -> dict:
    """Per-episode vectors for every estimand on the main sample: name -> (vector over episodes, weights or None)."""
    m = S.masks
    E = S.eps
    utama = E.utama.to_numpy(); perl = E.perluasan_VI.to_numpy(); v1set = E.v1_utama.to_numpy()
    T, C, Cs, Cf, VI, VII, VIII, Rr = (m[k] for k in ("T", "C", "Cs", "Cf", "VI", "VII", "VIII", "R"))
    dY = p.delta("conf_any")
    out = {}

    def add(name, vec, sel=utama, w=None):
        out[name] = (np.where(sel, vec, np.nan), None if w is None else np.where(sel, w, np.nan))

    tau_e = p.kontras(dY, T, Cs)
    # §5.1-5.4 main, secondary, fixed lead sets, v1 specification
    add("tau", tau_e)
    add("tau_A", p.ancova(T, Cs))
    add("tau_L1", tau_e, sel=utama & (p.j >= 1))                       # episodes with lead -2
    add("tau_L3", tau_e, sel=utama & (p.j >= -min(K.LEADS_WALD) - 1))  # episodes with leads -4..-2
    nT = np.bincount(S.e[p.keep & T & ~np.isnan(dY)], minlength=S.nE).astype(float)
    add("tau_bobot_T", tau_e, w=nT)
    add("tau_v1", pv1.kontras(pv1.delta("conf_any_max"), T, C), sel=v1set)
    # §5.5 dose bands and the within-episode slope on MMI
    for b, Mb in (("VI", VI), ("VII", VII), ("VIII", VIII)):
        add(f"dosis_{b}", p.kontras(dY, Mb, Cs, minA=K.MIN_BAND))
    sl, wsl = p.kemiringan_e(dY, (m["T6"] | C | T) & m["not_dki"] & S.rows.samep.to_numpy())
    add("dosis_kemiringan_per_MMI", sl, w=wsl)
    add("dosis_kemiringan_rata_episode", sl)
    add("dosis_kemiringan_T_dan_C", p.kemiringan_e(dY, T | Cs)[0])
    # §5.2 leads: pairwise long differences
    for k in K.LEADS_ALL:
        add(f"lead_m{-k}", p.kontras(p.lead("conf_any", k), T, Cs))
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
    add("H_fase_awal", tau_e, sel=utama & (fase == "awal"))
    add("H_fase_akhir", tau_e, sel=utama & (fase == "akhir"))
    # §11 heterogeneity (units with a missing moderator are in neither group)
    for name, z in (("riwayat", p.riwayat()), ("multietnis", p.flag_pre("multi_ethnic")), ("krb", m["krb"])):
        z1 = z == 1; z0 = z == 0
        t1 = p.kontras(dY, T & z1, Cs & z1); t0 = p.kontras(dY, T & z0, Cs & z0)
        add(f"HET_{name}_1", t1); add(f"HET_{name}_0", t0); add(f"HET_{name}_selisih", t1 - t0)
    # §12 robustness
    add("R1_tanpa_sumbar", tau_e, sel=utama & (E.ep.to_numpy() != K.EP_SUMBAR))
    bukan_kel = p.pre("st_kel") == 0                           # missing status is not read as "not a kelurahan"
    add("R2_tanpa_kelurahan", p.kontras(dY, T & bukan_kel, Cs & bukan_kel))
    add("R3_bebas_covid", tau_e, sel=utama & ~E.covid_pra.to_numpy() & ~E.covid_sesudah.to_numpy())
    add("R4_T6", p.kontras(dY, m["T6"], Cs))
    add("R4_T75", p.kontras(dY, m["T75"], Cs))
    add("R4_perluasan_VI", p.kontras(dY, m["T6"], Cs), sel=utama | perl)
    add("R5_pasti", p.kontras(dY, m["pastiT"], m["pastiC"]))
    add("R5_alt_shakemap", p.kontras(dY, m["altT"], m["altC"]), sel=utama & E.alt_ada.to_numpy())
    add("R5_mmi_titik", p.kontras(dY, m["ptT"], m["ptC"]))
    add("R6_tanpa_dua_terbesar", tau_e, sel=utama & ~np.isin(E.ep.to_numpy(), [K.EP_SUMBAR, K.EP_PIDIE]))
    ve = p.var_e(dY, T, Cs)
    add("R6_bobot_invers_varians", tau_e, w=np.where(ve > 0, 1 / np.where(ve > 0, ve, 1), np.nan))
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
    sb = p.seimbang("conf_any")
    for k in K.LEADS_WALD:
        add(f"R12_seimbang_lead_m{-k}", p.kontras(sb[k], T, Cs))
    add("R12_seimbang_tau", p.kontras(sb[0], T, Cs))
    # stacked event study on the balanced window (-2, -1, 0): appendix of alternative estimators
    l2 = p.lead("conf_any", -2)
    b3 = ~np.isnan(l2) & ~np.isnan(dY)
    n3 = np.bincount(S.e[p.keep & T & b3], minlength=S.nE).astype(float)
    add("ALT_jendela_seimbang_e0", p.kontras(np.where(b3, dY, np.nan), T, Cs))
    add("ALT_jendela_seimbang_em2", p.kontras(np.where(b3, l2, np.nan), T, Cs))
    add("ALT_jendela_seimbang_e0_bobot_T", p.kontras(np.where(b3, dY, np.nan), T, Cs), w=n3)
    add("ALT_jendela_seimbang_em2_bobot_T", p.kontras(np.where(b3, l2, np.nan), T, Cs), w=n3)
    return out


def spesifikasi_cw2(S: Sampel, p: Pasangan, pv1: Pasangan) -> dict:
    """R7 on the second-best crosswalk CW2: the main contrast and the v1 specification."""
    m = S.masks
    utama = S.eps.utama.to_numpy(); v1set = S.eps.v1_utama.to_numpy()
    return {"R7_crosswalk_cw2": (np.where(utama, p.kontras(p.delta("conf_any"), m["T"], m["Cs"]), np.nan), None),
            "R7_v1_cw2": (np.where(v1set, pv1.kontras(pv1.delta("conf_any_max"), m["T"], m["C"]), np.nan), None)}


LEVEL = {"F_VI", "F_VII", "F_VIII", "F_T", "F_C_vs_R", "F_korban_T", "F_korban_VIII", "MBp_bantuan_pusat",
         "MBp_bantuan_kab"}
BASE_COL = {"MA_pencurian_minus_penganiayaan": "crime_theft", "MAp_pencurian": "crime_theft",
            "MAp_penganiayaan": "crime_assault", "MAp_pencurian_minus_perkelahian": "crime_theft",
            "MB_sebab_harta_kebijakan": "conf_cause_prop", "MD_musyawarah": "musy_n",
            "MBpp_perkelahian_aparat": "conf_gov_any", "R10_isian_kosong": "conf_miss",
            "R10_kematian": "conf_death_any", "F_VI": "eq_rep_any", "F_VII": "eq_rep_any", "F_VIII": "eq_rep_any",
            "F_T": "eq_rep_any", "F_C_vs_R": "eq_rep_any", "F_korban_T": "eq_death_any",
            "F_korban_VIII": "eq_death_any", "MBp_bantuan_pusat": "aid_center", "MBp_bantuan_kab": "aid_kab",
            "R7_maks_anggota": "conf_any_max", "R7_longgar_anggota": "conf_any_lg", "tau_v1": "conf_any_max",
            "R7_v1_cw2": "conf_any_max"}
GRUP_C = {"CR_konflik", "MC_C_dekat_vs_jauh"} | LEVEL          # base = comparison-group mean
TANPA_RI = lambda name: name.startswith("lead_m") or name.startswith("R12_seimbang_lead") or "_em2" in name


def dasar_e(S: Sampel, p: Pasangan, name: str) -> np.ndarray:
    """Per-episode reporting base (PAP section 8): pre mean of the T group (comparison group for C-vs contrasts);
    for level estimands the comparison-group post mean."""
    col = BASE_COL.get(name, "conf_any")
    grp = S.masks["Cs"] if name in GRUP_C else S.masks["T"]
    mT, n = p.mean_e(p.post(col) if name in LEVEL else p.pre(col), grp)
    return np.where(n > 0, mT, np.nan)


# ── inference helpers ──────────────────────────────────────────────────────────────────────────────────────────
def rata_baris(V: np.ndarray, W: np.ndarray | None = None) -> np.ndarray:
    """Row-wise (weighted) mean ignoring NaN; rows without any value give NaN."""
    ok = ~np.isnan(V) if W is None else ~np.isnan(V) & ~np.isnan(W)
    w = ok.astype(float) if W is None else np.where(ok, W, 0.0)
    den = w.sum(axis=1)
    num = (np.where(ok, V, 0.0) * w).sum(axis=1)
    return np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)


def rata(vec: np.ndarray, w: np.ndarray | None) -> float:
    return float(rata_baris(vec[None, :], None if w is None else w[None, :])[0])


def cv3_baris(V: np.ndarray, W: np.ndarray | None = None):
    """Row-wise delete-one-episode jackknife (CV3) of the (weighted) mean: returns SE, number of episodes E,
    leave-one-out minimum and maximum. SE = sqrt((E-1)/E sum_e (theta_(-e) - mean theta_(.))^2); NaN when E < 3."""
    ok = ~np.isnan(V) if W is None else ~np.isnan(V) & ~np.isnan(W)
    E = ok.sum(axis=1)
    loo = np.full(V.shape, np.nan)
    for i in range(V.shape[1]):
        V2 = V.copy(); V2[:, i] = np.nan
        loo[:, i] = np.where(ok[:, i], rata_baris(V2, W), np.nan)
    lm = np.nanmean(np.where(ok, loo, np.nan), axis=1) if V.shape[1] else np.full(len(V), np.nan)
    ss = np.nansum(np.where(ok, (loo - lm[:, None]) ** 2, 0.0), axis=1)
    se = np.where(E >= 3, np.sqrt((E - 1) / np.maximum(E, 1) * ss), np.nan)
    with np.errstate(all="ignore"):
        lo = np.where(E >= 2, np.nanmin(np.where(ok, loo, np.inf), axis=1), np.nan)
        hi = np.where(E >= 2, np.nanmax(np.where(ok, loo, -np.inf), axis=1), np.nan)
    return se, E, lo, hi


def cv3(vec: np.ndarray, w: np.ndarray | None) -> dict:
    """CV3 inference for one estimand: SE, t(E-1) interval, two-sided and upper-tail p-values, leave-one-out range."""
    se, E, lo, hi = (x[0] for x in cv3_baris(vec[None, :], None if w is None else w[None, :]))
    est = rata(vec, w)
    E = int(E)
    if E < 3 or not np.isfinite(se) or se == 0:
        return dict(se=np.nan, lo=np.nan, hi=np.nan, p=np.nan, p_kanan=np.nan, E=E, loo_lo=lo, loo_hi=hi)
    t = stats.t.ppf(1 - K.ALPHA / 2, E - 1)
    ts = est / se
    return dict(se=se, lo=est - t * se, hi=est + t * se, p=float(2 * stats.t.sf(abs(ts), E - 1)),
                p_kanan=float(stats.t.sf(ts, E - 1)), E=E, loo_lo=lo, loo_hi=hi)


def faktor_mde(E: int) -> float:
    """(t_{1-alpha/2, E-1} + t_{power, E-1}): MDE = factor x SE_CV3 (PAP section 13)."""
    return float(stats.t.ppf(1 - K.ALPHA / 2, E - 1) + stats.t.ppf(K.POWER, E - 1)) if E >= 3 else np.nan


def kombinasi(sets: tuple, seed: int):
    """All combinations of one eligible pair per episode (rows) or, above K.MAX_ENUM, a seeded sample of them."""
    total = int(np.prod([len(x) for x in sets]))
    if total <= K.MAX_ENUM:
        return np.array(list(itertools.product(*sets)), dtype=int).reshape(total, len(sets)), True, total
    rng = np.random.default_rng(seed)
    return np.column_stack([rng.choice(np.array(x), K.N_MC_RI) for x in sets]), False, total


def acuan(V: np.ndarray, W: np.ndarray | None, el: list[list[int]], seed: int):
    """Placebo reference for one estimand from its cells V (nE x NP): matrix of assignments x episodes (values and
    weights), over the episodes that have at least one non-missing eligible cell."""
    eps = [e for e in range(V.shape[0]) if el[e] and np.isfinite(V[e, el[e]]).any()]
    if not eps:
        return None
    idx, penuh, total = kombinasi(tuple(tuple(el[e]) for e in eps), seed)
    ee = np.array(eps)[None, :]
    return dict(Vm=V[ee, idx], Wm=None if W is None else W[ee, idx], penuh=penuh, total=total, eps=eps, idx=idx)


def fisher(est: float, dist: np.ndarray):
    """Centred two-sided p and the 95% interval by inversion under a constant additive effect (reference only)."""
    dist = dist[~np.isnan(dist)]
    if len(dist) < 20 or np.isnan(est):
        return (np.nan,) * 5
    mu = dist.mean()
    dev = np.abs(dist - mu)
    p = float(np.mean(dev >= abs(est - mu) - 1e-12))
    q = float(np.quantile(dev, 0.95))
    return p, est - mu - q, est - mu + q, mu, float(dist.std(ddof=1))


def bh(p: pd.Series) -> pd.Series:
    """Benjamini-Hochberg q-values."""
    q = pd.Series(np.nan, index=p.index)
    ok = p.dropna().sort_values()
    n = len(ok)
    if n:
        adj = (ok * n / np.arange(1, n + 1))[::-1].cummin()[::-1].clip(upper=1)
        q.loc[adj.index] = adj
    return q


# ── coverage of the placebo-in-time interval and of CV3 on the placebo cells (PAP section 6.3) ─────────────────
def outer_mean(vals: list[np.ndarray]) -> np.ndarray:
    s = vals[0]
    for v in vals[1:]:
        s = np.add.outer(s, v).ravel()
    return s / len(vals)


def cakupan_plasebo(SEL: dict, el: list[list[int]], main: np.ndarray, excl_next: bool) -> dict:
    """Every joint choice of one eligible placebo cell per main episode is taken as the pseudo-actual pair; the
    reference set is the episode's other eligible cells (minus the cell starting at the pseudo post wave when
    excl_next, as the own-quake contamination rule does in the real design). Coverage of the true value 0 by the
    Fisher interval, the normal interval and the CV3 t(E-1) interval (port of z_audit_02_ri.py section D1)."""
    out = {}
    for nm in ("tau", "tau_A"):
        V = SEL[nm][0]
        sets = [[j for j in el[e] if np.isfinite(V[e, j])] for e in main]
        combos = list(itertools.product(*[range(len(s)) for s in sets]))
        if len(combos) > K.N_PSEUDO_CAKUPAN:
            rng = np.random.default_rng(K.SEED)
            combos = [combos[i] for i in rng.choice(len(combos), K.N_PSEUDO_CAKUPAN, replace=False)]
        t975 = stats.t.ppf(0.975, len(main) - 1)
        res = []
        for c in combos:
            ev, refs, ok = [], [], True
            for e, s, i in zip(main, sets, c):
                jj = s[i]
                ref = [j for j in s if j != jj and (j != jj + 1 or not excl_next)]
                if len(ref) < 2:
                    ok = False
                    break
                ev.append(V[e, jj]); refs.append(V[e, ref])
            if not ok:
                continue
            ev = np.array(ev); est = ev.mean()
            dist = outer_mean(refs)
            mu = dist.mean(); q = np.quantile(np.abs(dist - mu), 0.95)
            se = ev.std(ddof=1) / np.sqrt(len(ev))
            res.append((abs(est - mu) <= q, abs(est) <= K.Z_ALPHA * dist.std(ddof=1), abs(est) <= t975 * se,
                        2 * q, 2 * t975 * se))
        R = np.array(res, float)
        out[nm] = dict(estimand=nm, buang_sel_berikutnya=excl_next, n_pseudo=len(R), cakupan_fisher=R[:, 0].mean(),
                       cakupan_normal=R[:, 1].mean(), cakupan_cv3_t=R[:, 2].mean(),
                       lebar_fisher_pp=100 * R[:, 3].mean(), lebar_cv3_pp=100 * R[:, 4].mean())
    return out


# ── pre-trend test on fixed episode sets, and its power by simulation ──────────────────────────────────────────
HIMPUNAN = {"L1": ["lead_m2", "tau"], "L3": ["lead_m4", "lead_m3", "lead_m2", "tau"]}


def hotelling(M: np.ndarray):
    """Rows = episodes, columns = (leads..., tau). Returns b, V = S/n (the episode-jackknife covariance of the mean
    vector), the Wald statistic of the lead part, and its p-values: Hotelling F(K, n-K) and chi2(K)."""
    n, k = M.shape[0], M.shape[1] - 1
    b = M.mean(axis=0)
    if n < 3:
        return b, np.full((k + 1, k + 1), np.nan), np.nan, np.nan, np.nan
    V = np.atleast_2d(np.cov(M.T, ddof=1)) / n
    bp, Vp = b[:k], V[:k, :k]
    W = float(bp @ np.linalg.pinv(Vp) @ bp)
    pF = float(stats.f.sf(W * (n - k) / (k * (n - 1)), k, n - k)) if n > k else np.nan
    return b, V, W, pF, float(stats.chi2.sf(W, k))


def daya_pratren(s_e: np.ndarray, j_act: np.ndarray, basis: dict) -> pd.DataFrame:
    """Power of the two pre-trend tests against a linear differential trend, by simulation calibrated to the placebo
    cells only. Model: the T-C level gap of episode e at wave w is g_ew + gamma x (event time + 1); g_ew is normal
    with sd s_e / sqrt(2), s_e = sd of the episode's eligible placebo contrasts, so that a one-pair contrast has sd
    s_e. 'iid_level': g independent across waves (level gaps revert, as the placebo cells show); 'random_walk': the
    one-pair contrasts are independent (gaps persist). No treatment effect; the trend biases tau by gamma.
    Tests at 5%: T3 = Hotelling test of leads -4..-2 on the episodes with all three (F(3, n-3)); T1 = t-test of
    lead -2 on the episodes that have it (t(n-1)). Reported: rejection rates, the rate at which either rejects,
    and the mean of the seven-episode tau-hat given that neither rejects."""
    rng = np.random.default_rng(K.SEED + 7)
    nE = len(s_e)
    L1 = np.flatnonzero(j_act >= 1); L3 = np.flatnonzero(j_act >= 3)
    rows = []
    for model in ("iid_level", "random_walk"):
        for nama, base in basis.items():
            for share in (0.0,) + K.POWER_TREND_SHARES:
                g = share * base
                r1 = r3 = rany = 0
                tau_pass = []
                for _ in range(K.N_SIM_DAYA):
                    z = rng.normal(0, 1, (nE, 5))                      # event times -4, -3, -2, -1, 0
                    if model == "iid_level":
                        lev = z * (s_e[:, None] / np.sqrt(2))
                    else:
                        lev = np.cumsum(z * s_e[:, None], axis=1)
                    lev = lev + g * (np.arange(-4, 1) + 1)[None, :]
                    d = lev - lev[:, [3]]                              # differences against the pre wave
                    tau = d[:, 4]
                    x1 = d[L1, 2]
                    t1 = x1.mean() / (x1.std(ddof=1) / np.sqrt(len(x1)))
                    rej1 = abs(t1) > stats.t.ppf(0.975, len(x1) - 1)
                    _, _, W, pF, _ = hotelling(np.column_stack([d[L3, 0], d[L3, 1], d[L3, 2], tau[L3]]))
                    rej3 = pF < 0.05
                    r1 += rej1; r3 += rej3; rany += (rej1 or rej3)
                    if not (rej1 or rej3):
                        tau_pass.append(tau.mean())
                rows.append(dict(model=model, dasar=nama, dasar_pp=100 * base, tren_pct_dasar=int(100 * share),
                                 gamma_pp=100 * g, n_L1=len(L1), n_L3=len(L3), daya_T1_lead_m2=r1 / K.N_SIM_DAYA,
                                 daya_T3_hotelling=r3 / K.N_SIM_DAYA, daya_salah_satu=rany / K.N_SIM_DAYA,
                                 E_tau_bersyarat_lolos_pp=100 * float(np.mean(tau_pass)) if tau_pass else np.nan,
                                 bias_tau_pp=100 * g))
    return pd.DataFrame(rows)


# ── alternative estimators on the staggered panel (descriptive appendix; port of z_audit_05) ───────────────────
def jk_se(v, w=None) -> float:
    v = np.asarray(v, float)
    w = None if w is None else np.asarray(w, float)
    return float(cv3_baris(v[None, :], None if w is None else w[None, :])[0][0])


def alternatif_bertahap(geser: int) -> list[dict]:
    """Staggered panel, treatment = first MMI >= VII shaking after the 2005 enumeration (all units in scope, no
    contamination or recall-window rule, unit weights): Callaway-Sant'Anna-type ATT(g, g) with not-yet-treated
    controls and Borusyak-Jaravel-Spiess-type imputation. `geser` = 0 is the actual timing (--mode aktual only);
    `geser` = 1 moves every cohort one wave EARLIER and never reads a wave at or after the true first exposure of a
    treated unit (pseudo timing for --mode plasebo)."""
    assert geser == 1 or (MODE == "aktual" and K.pap_beku()), "actual timing requested without a frozen PAP"
    P = pd.read_parquet(K.CLEAN / f"d01_panel_satuan{K.SUFX}.parquet", columns=["unit_id", "wave", "conf_any"])
    Y = P.pivot(index="unit_id", columns="wave", values="conf_any").reindex(columns=K.WAVES)
    A = pd.read_parquet(K.CLEAN / f"d01_satuan_atribut{K.SUFX}.parquet", columns=["unit_id", "adm1", "geo_src"])
    A = A[(A.geo_src != "none") & ~A.adm1.isin(K.PROV_EXCLUDED)].set_index("unit_id")
    units = Y.index.intersection(A.index)
    Yp, adm = Y.loc[units], A.adm1.reindex(units)
    enum = K.ENUM_START.to_numpy()
    SH = pd.read_parquet(K.CLEAN / f"d01_guncangan{K.SUFX}.parquet")
    sh = SH[SH.unit_id.isin(units)]
    base_lo = (K.WIN_START[2005] - pd.DateOffset(months=K.CONTAM_MONTHS)).to_datetime64()
    in_panel = (sh.date.to_numpy() > enum[0]) & (sh.date.to_numpy() < enum[-1])
    f7 = sh[(sh.mmi >= K.MMI_T) & in_panel].groupby("unit_id").date.min()
    base7 = set(sh[(sh.mmi >= K.MMI_T) & (sh.date >= base_lo) & (sh.date <= enum[0])].unit_id)
    G = pd.Series(99, index=units)
    G.loc[f7.index] = np.searchsorted(enum, f7.to_numpy(), side="left")       # first wave enumerated after the shock
    keepu = ~pd.Series(units.isin(list(base7)), index=units)
    f6 = sh[sh.date >= base_lo].groupby("unit_id").date.min().reindex(units)
    W = K.WAVES
    out, coh = [], []
    for gi in range(1, K.NW):
        gp = gi - geser                                   # wave at which the (pseudo) effect is measured
        tr = keepu & (G == gi)
        if gp < 1 or not tr.any():
            continue
        dy = Yp[W[gp]] - Yp[W[gp - 1]]
        dpre = (Yp[W[gp - 2]] - Yp[W[gp - 1]]) if gp >= 2 else pd.Series(np.nan, index=units)
        nyt = keepu & (G > gi)
        unsh = nyt & ~(f6 <= enum[gi]).fillna(False)
        t_ = tr & dy.notna()
        r = dict(g=W[gi], gelombang_ukur=W[gp], nT=int(t_.sum()))
        if r["nT"] == 0:
            continue
        provT = set(adm[t_])
        for nm, c in (("nyt", nyt), ("unshaken", unsh), ("unshaken_prov", unsh & adm.isin(provT))):
            cc = c & dy.notna()
            if nm == "unshaken_prov":                     # province-by-province contrasts weighted by treated counts
                num = den = nump = denp = 0.0
                for pr in provT:
                    tp_, cp_ = t_ & (adm == pr), cc & (adm == pr)
                    if tp_.sum() and cp_.sum() >= K.MIN_C:
                        num += tp_.sum() * (dy[tp_].mean() - dy[cp_].mean()); den += tp_.sum()
                        a, b = tp_ & dpre.notna(), cp_ & dpre.notna()
                        if a.sum() and b.sum():
                            nump += a.sum() * (dpre[a].mean() - dpre[b].mean()); denp += a.sum()
                r[f"att_{nm}"] = num / den if den else np.nan
                r[f"pre_{nm}"] = nump / denp if denp else np.nan
            else:
                r[f"att_{nm}"] = dy[t_].mean() - dy[cc].mean()
                a, b = tr & dpre.notna(), c & dpre.notna()
                r[f"pre_{nm}"] = (dpre[a].mean() - dpre[b].mean()) if a.sum() and b.sum() else np.nan
            r[f"nC_{nm}"] = int(cc.sum())
        coh.append(r)
    CH = pd.DataFrame(coh)
    for nm, lab in (("nyt", "not yet shaken at MMI >= VII, all Indonesia"),
                    ("unshaken", "not yet shaken at MMI >= VI, all Indonesia"),
                    ("unshaken_prov", "not yet shaken at MMI >= VI, same province")):
        v, w = CH[f"att_{nm}"].to_numpy(), CH.nT.to_numpy(float)
        ok = ~np.isnan(v)
        pv = CH[f"pre_{nm}"].to_numpy(); okp = ~np.isnan(pv)
        out.append(dict(estimator=f"Callaway-Sant'Anna-type ATT(g,g); controls: {lab}",
                        estimand="event time 0, cohort-size weights",
                        estimasi_pp=100 * float(np.average(v[ok], weights=w[ok])) if ok.any() else np.nan,
                        se_jackknife_pp=100 * jk_se(v[ok], w[ok]) if ok.sum() >= 3 else np.nan,
                        n_klaster=int(ok.sum()), n_T=int(w[ok].sum()),
                        em2_pp=100 * float(np.average(pv[okp], weights=w[okp])) if okp.any() else np.nan))
    # imputation: Y(0) = unit effect + wave (or province x wave) effect fitted on untreated observations
    M = Yp[keepu.to_numpy()]
    Gk = G[keepu].to_numpy() - geser
    Gk = np.where(G[keepu].to_numpy() == 99, 99, Gk)
    yy = M.to_numpy()
    nU, nW = yy.shape
    untreated = np.isfinite(yy) & (np.arange(nW)[None, :] < Gk[:, None])
    for pw, lab in ((False, "unit and wave effects"), (True, "unit and province-by-wave effects")):
        pc = pd.factorize(adm[keepu].fillna("tanpa_provinsi"))[0] if pw else np.zeros(nU, int)
        nP = pc.max() + 1
        a = np.zeros(nU); lam = np.zeros((nP, nW))
        cnt_u = untreated.sum(axis=1)
        for _ in range(500):
            a_new = np.where(cnt_u > 0, np.where(untreated, yy - lam[pc], 0.0).sum(axis=1) / np.maximum(cnt_u, 1), 0.0)
            res = np.where(untreated, yy - a_new[:, None], 0.0)
            lam_new = np.zeros((nP, nW))
            for w in range(nW):
                s = np.bincount(pc, weights=res[:, w], minlength=nP)
                n = np.bincount(pc, weights=untreated[:, w].astype(float), minlength=nP)
                lam_new[:, w] = np.where(n > 0, s / np.maximum(n, 1), np.nan)
            conv = np.nanmax(np.abs(lam_new - lam)) < 1e-10 and np.max(np.abs(a_new - a)) < 1e-10
            a, lam = a_new, (lam_new if conv else np.nan_to_num(lam_new))
            if conv:
                break
        eff, gg = [], []
        for i in np.flatnonzero((Gk >= 1) & (Gk < nW) & (cnt_u > 0)):
            w = Gk[i]
            if np.isfinite(yy[i, w]) and np.isfinite(lam[pc[i], w]):
                eff.append(yy[i, w] - a[i] - lam[pc[i], w]); gg.append(w)
        eff, gg = np.array(eff), np.array(gg)
        cm = np.array([eff[gg == w].mean() for w in np.unique(gg)])
        cn = np.array([(gg == w).sum() for w in np.unique(gg)], float)
        out.append(dict(estimator=f"Borusyak-Jaravel-Spiess-type imputation; {lab}",
                        estimand="event time 0, treated-unit weights", estimasi_pp=100 * float(eff.mean()),
                        se_jackknife_pp=100 * jk_se(cm, cn) if len(cm) >= 3 else np.nan, n_klaster=len(cm),
                        n_T=len(eff), em2_pp=np.nan))
    for r in out:
        r["waktu"] = "aktual" if geser == 0 else "semu: satu gelombang lebih awal"
    return out, CH


# ── main ───────────────────────────────────────────────────────────────────────────────────────────────────────
def main() -> None:
    t0 = time.time()
    log.info(f"MODE {MODE}; seed {K.SEED}")
    if MODE == "aktual" and not K.pap_beku():
        log.error("REFUSED: --mode aktual requires PAP_v3.md with sha256 equal to PAP_v3.sha256 (PAP v3 section 15.2)")
        sys.exit(2)
    K.check_crosswalk(log)
    S = bangun("v3")
    SB = bangun("cw2")
    utama = S.eps.utama.to_numpy()
    main_e = np.flatnonzero(utama)
    el = pasangan_layak(S, "v3")
    el_nc = pasangan_layak(S, "v3", excl_covid_pair=True)
    elB = pasangan_layak(SB, "cw2")
    for e in main_e:
        assert len(el[e]) > 0, f"main episode {S.eps.ep.iloc[e]} has no eligible placebo pair"
    assert set(S.eps.ep[utama]) == set(SB.eps.ep[SB.eps.utama]), "main episode sets differ between CAS26-R and CW2"

    def semua(j, allow_actual=False):
        p = Pasangan(S, j, allow_actual=allow_actual)
        p24 = Pasangan(S, j, months=K.CONTAM_MONTHS_ALT[0], allow_actual=allow_actual)
        p48 = Pasangan(S, j, months=K.CONTAM_MONTHS_ALT[1], allow_actual=allow_actual)
        pv1 = Pasangan(S, j, window_days=K.V1["CONTAM_DAYS"], allow_actual=allow_actual)
        v = spesifikasi(S, p, p24, p48, pv1)
        return p, v, {nm: dasar_e(S, p, nm) for nm in v}

    def semua_cw2(j, allow_actual=False):
        p = Pasangan(SB, j, allow_actual=allow_actual)
        pv1 = Pasangan(SB, j, window_days=K.V1["CONTAM_DAYS"], allow_actual=allow_actual)
        v = spesifikasi_cw2(SB, p, pv1)
        return p, v, {nm: dasar_e(SB, p, nm) for nm in v}

    # ── placebo cells: one evaluation per wave pair gives the cell of every episode eligible for that pair ──
    SEL, DAS = {}, {}                           # name -> (V, W) with V (nE x NP); name -> base cells (nE x NP)
    for Sx, elx, fn in ((S, el, semua), (SB, elB, semua_cw2)):
        for jj in range(NP):
            j = np.array([jj if jj in elx[e] else -1 for e in range(Sx.nE)])
            if (j < 0).all():
                continue
            _, v, bs = fn(j)
            for nm, (vec, w) in v.items():
                if nm not in SEL:
                    SEL[nm] = (np.full((Sx.nE, NP), np.nan), None if w is None else np.full((Sx.nE, NP), np.nan))
                    DAS[nm] = np.full((Sx.nE, NP), np.nan)
                SEL[nm][0][:, jj] = vec
                if w is not None:
                    SEL[nm][1][:, jj] = w
                DAS[nm][:, jj] = np.where(np.isnan(vec), np.nan, bs[nm])
        log.info(f"placebo cells done for {'CAS26-R' if Sx is S else 'CW2'} ({time.time() - t0:.0f} s)")
    CW2_NAMES = {"R7_crosswalk_cw2", "R7_v1_cw2"}
    el_of = lambda nm: elB if nm in CW2_NAMES else el
    S_of = lambda nm: SB if nm in CW2_NAMES else S

    # ── assignment under study: actual pairs (aktual) or one placebo pair per episode (plasebo) ──
    if MODE == "aktual":
        j0, j0B, allow = S.j_act.copy(), SB.j_act.copy(), True
    else:
        rng0 = np.random.default_rng(K.SEED_PSEUDO)
        j0 = np.array([rng0.choice(x) if len(x) else -1 for x in el])
        ep2j = dict(zip(S.eps.ep, j0))
        j0B = np.array([ep2j.get(ep, -1) if ep2j.get(ep, -1) in elB[i] else -1 for i, ep in enumerate(SB.eps.ep)])
        allow = False
    p0, vecs, das0 = semua(j0, allow)
    _, vB, dB = semua_cw2(j0B, allow)
    vecs.update(vB); das0.update(dB)
    log.info("assignment used: " + ", ".join(f"{l}:{K.WAVES[j]}-{K.WAVES[j + 1]}" if j >= 0 else f"{l}:-"
                                             for l, j, u in zip(S.eps.label, j0, utama) if u))
    T, Cs = S.masks["T"], S.masks["Cs"]
    dY0 = p0.delta("conf_any")
    nTc = np.bincount(S.e[p0.keep & T & ~np.isnan(dY0)], minlength=S.nE)
    nCc = np.bincount(S.e[p0.keep & Cs & ~np.isnan(dY0)], minlength=S.nE)
    shr = nTc[utama] / max(nTc[utama].sum(), 1)
    log.info(f"effective shocks: equal weights {int(utama.sum())}; unit weights 1/sum s_e^2 = {1 / (shr ** 2).sum():.2f}")

    # ── R3 direct COVID test: the fixed calendar pair against a permutation of the pair label (placebo cells) ──
    r3 = {}
    Vt = SEL["tau"][0]
    for jj, name in ((K.WIDX[2018], "R3_uji_langsung_2018_2021"), (K.WIDX[2021], "R3_uji_langsung_2021_2024")):
        eps3 = [e for e in main_e if jj in el[e] and np.isfinite(Vt[e, jj])]
        vec = np.full(S.nE, np.nan); vec[eps3] = Vt[eps3, jj]
        idx, penuh, total = kombinasi(tuple(tuple(el[e]) for e in eps3), K.SEED)
        dist = rata_baris(Vt[np.array(eps3)[None, :], idx])
        vecs[name] = (vec, None)
        bvec = np.full(S.nE, np.nan); bvec[eps3] = DAS["tau"][eps3, jj]
        das0[name] = bvec
        r3[name] = (dist, penuh, total)

    # ── summary table ──
    rows, acu = [], {}
    for i, (name, (vec, w)) in enumerate(vecs.items()):
        est = rata(vec, w)
        c = cv3(vec, w)
        sel = ~np.isnan(vec)
        base = float(np.nanmean(das0[name][sel])) if sel.any() and np.isfinite(das0[name][sel]).any() else np.nan
        r = dict(estimand=name, estimasi_pp=100 * est, n_episode=c["E"], dasar_pp=100 * base,
                 estimasi_pct_dasar=100 * est / base if base else np.nan,
                 se_cv3_pp=100 * c["se"], db_t=c["E"] - 1, p_cv3=c["p"], p_cv3_kanan=c["p_kanan"],
                 ci95_cv3_lo_pp=100 * c["lo"], ci95_cv3_hi_pp=100 * c["hi"],
                 loo_min_pp=100 * c["loo_lo"], loo_max_pp=100 * c["loo_hi"])
        ri = dict(acuan_rata_plasebo_pp=np.nan, acuan_sd_plasebo_pp=np.nan, acuan_p=np.nan, acuan_fisher_lo_pp=np.nan,
                  acuan_fisher_hi_pp=np.nan, acuan_n_penugasan=np.nan, acuan_enumerasi_penuh=np.nan,
                  acuan_pangsa_komposisi_sama=np.nan, acuan_sd_tanpa_2018_2021_pp=np.nan)
        if name in r3:
            dist, penuh, total = r3[name]
            pr, lo, hi, mu, sd = fisher(est, dist)
            ri.update(acuan_rata_plasebo_pp=100 * mu, acuan_sd_plasebo_pp=100 * sd, acuan_p=pr,
                      acuan_fisher_lo_pp=100 * lo, acuan_fisher_hi_pp=100 * hi, acuan_n_penugasan=total,
                      acuan_enumerasi_penuh=penuh, acuan_pangsa_komposisi_sama=1.0)
        elif not TANPA_RI(name) and name in SEL:
            a = acuan(SEL[name][0], SEL[name][1], el_of(name), K.SEED + i)
            if a is not None:
                dist = rata_baris(a["Vm"], a["Wm"])
                pr, lo, hi, mu, sd = fisher(est, dist)
                # share of placebo assignments in which exactly the episodes of the estimate contribute
                ep_est = set(np.flatnonzero(sel))
                same = np.all(np.isfinite(a["Vm"]) == np.array([e in ep_est for e in a["eps"]])[None, :], axis=1)
                same &= ep_est <= set(a["eps"])
                ri.update(acuan_rata_plasebo_pp=100 * mu, acuan_sd_plasebo_pp=100 * sd, acuan_p=pr,
                          acuan_fisher_lo_pp=100 * lo, acuan_fisher_hi_pp=100 * hi, acuan_n_penugasan=a["total"],
                          acuan_enumerasi_penuh=a["penuh"], acuan_pangsa_komposisi_sama=float(same.mean()))
                if name not in CW2_NAMES:
                    anc = acuan(SEL[name][0], SEL[name][1], el_nc, K.SEED + i)
                    if anc is not None:
                        dn = rata_baris(anc["Vm"], anc["Wm"])
                        if np.isfinite(dn).sum() > 20:
                            ri["acuan_sd_tanpa_2018_2021_pp"] = 100 * float(np.nanstd(dn, ddof=1))
                acu[name] = a
        r.update(ri)
        rows.append(r)
    O = pd.DataFrame(rows)
    O.to_csv(K.TAB / f"d02_estimasi{SUF}.csv", index=False)
    pd.set_option("display.width", 300); pd.set_option("display.max_rows", 300)
    log.info("summary (primary inference CV3 t(E-1); 'acuan' = placebo reference distribution):\n" + O[
        ["estimand", "estimasi_pp", "n_episode", "dasar_pp", "se_cv3_pp", "p_cv3", "ci95_cv3_lo_pp", "ci95_cv3_hi_pp",
         "loo_min_pp", "loo_max_pp", "acuan_sd_plasebo_pp", "acuan_p", "acuan_enumerasi_penuh",
         "acuan_pangsa_komposisi_sama"]].round(3).to_string(index=False))

    # ── Benjamini-Hochberg families on the CV3 p-values (PAP section 14.3) ──
    P = O.set_index("estimand").p_cv3
    fam = {"mekanisme": ["MA_pencurian_minus_penganiayaan", "MB_sebab_harta_kebijakan", "MC_C_dekat_vs_jauh"],
           "heterogenitas": ["HET_riwayat_selisih", "HET_multietnis_selisih"]}
    B = pd.concat([pd.DataFrame({"keluarga": f, "estimand": n, "p_cv3": P.reindex(n).to_numpy(),
                                 "q_bh": bh(P.reindex(n)).to_numpy()}) for f, n in fam.items()], ignore_index=True)
    B["lolos_q10"] = B.q_bh < K.BH_Q
    B.to_csv(K.TAB / f"d02_bh{SUF}.csv", index=False)

    # ── per-episode table (labels only) and the placebo cells of tau and tau_A ──
    per = S.eps[["ep", "label", "utama", "perluasan_VI", "v1_utama", "fase"]].copy()
    per["pra"] = [K.WAVES[j] if j >= 0 else None for j in j0]
    per["sesudah"] = [K.WAVES[j + 1] if j >= 0 else None for j in j0]
    per["n_T_bersih"], per["n_C_bersih"] = nTc, nCc
    for name in ("tau", "tau_A", "tau_v1", "dosis_VI", "dosis_VII", "dosis_VIII", "lead_m2", "lead_m3", "lead_m4",
                 "lead_m5", "F_T", "F_VI", "F_VII", "F_VIII", "MA_pencurian_minus_penganiayaan",
                 "MB_sebab_harta_kebijakan", "MC_C_dekat_vs_jauh", "MD_musyawarah", "R8_dicocokkan", "R8_C_seluruh_jejak",
                 "R11_baseline_rata", "R12_seimbang_tau", "dosis_kemiringan_rata_episode"):
        per[name + "_pp"] = 100 * vecs[name][0]
    per["dasar_tau_pp"] = 100 * das0["tau"]
    ep2pos = dict(zip(SB.eps.ep, range(SB.nE)))
    per["R7_crosswalk_cw2_pp"] = [100 * vecs["R7_crosswalk_cw2"][0][ep2pos[ep]] if ep in ep2pos else np.nan
                                  for ep in S.eps.ep]
    per.to_csv(K.TAB / f"d02_per_episode{SUF}.csv", index=False)
    cel = []
    for e in main_e:
        for jj in el[e]:
            j = np.where(np.arange(S.nE) == e, jj, -1)
            pj = Pasangan(S, j)
            d = pj.delta("conf_any")
            cel.append(dict(label=S.eps.label.iloc[e], pra=K.WAVES[jj], sesudah=K.WAVES[jj + 1],
                            sesudah_gempa=bool(jj > S.j_act[e]), berbagi_gelombang_dgn_aktual=bool(jj == S.j_act[e] - 1),
                            nT=int((pj.keep & T & ~np.isnan(d) & (S.e == e)).sum()),
                            nC=int((pj.keep & Cs & ~np.isnan(d) & (S.e == e)).sum()),
                            tau_pp=100 * SEL["tau"][0][e, jj], tauA_pp=100 * SEL["tau_A"][0][e, jj],
                            dasar_pp=100 * DAS["tau"][e, jj], **{f"{k}_plasebo": 100 * v[e] if k in ("L1", "L0") else v[e]
                                                                 for k, v in pj.ancova_bagian(T, Cs).items()}))
    lc = [dict(label=S.eps.label.iloc[e], pra=K.WAVES[jj], sesudah=K.WAVES[jj + 1], k=k,
               lead_pp=100 * SEL[f"lead_m{-k}"][0][e, jj])
          for e in main_e for jj in el[e] for k in K.LEADS_ALL if np.isfinite(SEL[f"lead_m{-k}"][0][e, jj])]
    pd.DataFrame(lc).to_csv(K.TAB / f"d02_sel_plasebo_lead{SUF}.csv", index=False)
    CEL = pd.DataFrame(cel)
    CEL.to_csv(K.TAB / f"d02_sel_plasebo{SUF}.csv", index=False)
    pd.DataFrame({"ep": S.eps.ep, "label": S.eps.label, "utama": utama, "perluasan_VI": S.eps.perluasan_VI,
                  "pra_aktual": [K.WAVES[j] if j >= 0 else None for j in S.j_act],
                  "pasangan_plasebo": [",".join(f"{K.WAVES[j]}-{K.WAVES[j + 1]}" for j in x) for x in el],
                  "pasangan_plasebo_tanpa_2018_2021": [",".join(f"{K.WAVES[j]}-{K.WAVES[j + 1]}" for j in x) for x in el_nc]}
                 ).to_csv(K.TAB / f"d02_pasangan_plasebo{SUF}.csv", index=False)
    log.info(f"placebo cells of tau: {len(CEL)}; after the quake {int(CEL.sesudah_gempa.sum())}; sharing the actual pre "
             f"wave {int(CEL.berbagi_gelombang_dgn_aktual.sum())}")

    # ── tau_A decomposition at the assignment under study (PAP section 5.3) ──
    bg = p0.ancova_bagian(T, Cs)
    AD = pd.DataFrame({"label": S.eps.label, "tau_pp": 100 * vecs["tau"][0], "tauA_pp": 100 * vecs["tau_A"][0],
                       "L1_pp": 100 * bg["L1"], "L0_pp": 100 * bg["L0"], "pT": bg["pT"], "pC": bg["pC"],
                       "rho_C": bg["rho_C"]})[utama]
    AD["tauA_identitas_pp"] = AD.L1_pp - 100 * (AD.pT - AD.pC) * AD.rho_C
    AD["rata_tauA_plasebo_pp"] = [100 * np.nanmean(SEL["tau_A"][0][e, el[e]]) for e in main_e]
    AD["tauA_terpusat_pp"] = AD.tauA_pp - AD.rata_tauA_plasebo_pp
    AD.to_csv(K.TAB / f"d02_ancova_dekomposisi{SUF}.csv", index=False)
    ta, tb = vecs["tau"][0][utama], vecs["tau_A"][0][utama]
    log.info(f"tau_A (secondary estimand): mean of per-episode min(tau_e, tauA_e) {100 * np.nanmean(np.fmin(ta, tb)):.3f}, of "
             f"max {100 * np.nanmean(np.fmax(ta, tb)):.3f}; episode-centred tau_A {AD.tauA_terpusat_pp.mean():.3f} pp")

    # ── MDE under the primary inference (PAP section 13): placebo assignments only ──
    # tau on the two fixed lead sets, with the DESIGN composition (episodes with j_act >= 1 and >= 3; exposure and
    # schedule only): the placebo cells of tau restricted to those episodes
    for nm, need in (("tau_L1_desain", 1), ("tau_L3_desain", -min(K.LEADS_WALD) - 1)):
        SEL[nm] = (np.where((utama & (S.j_act >= need))[:, None], SEL["tau"][0], np.nan), None)
        DAS[nm] = np.where((utama & (S.j_act >= need))[:, None], DAS["tau"], np.nan)
        acu[nm] = acuan(SEL[nm][0], None, el, K.SEED)
    mde = []
    for name in ["tau", "tau_A", "tau_L1_desain", "tau_L3_desain", "tau_bobot_T", "tau_v1", "dosis_VI", "dosis_VII", "dosis_VIII",
                 "MA_pencurian_minus_penganiayaan", "MB_sebab_harta_kebijakan", "MC_C_dekat_vs_jauh", "MD_musyawarah",
                 "MBpp_perkelahian_aparat", "MAp_pencurian", "MAp_penganiayaan", "CR_konflik", "HET_riwayat_selisih",
                 "HET_multietnis_selisih", "HET_krb_selisih", "R8_dicocokkan", "R11_baseline_rata", "R7_crosswalk_cw2"]:
        a = acu.get(name)
        if a is None:
            continue
        se, E, _, _ = cv3_baris(a["Vm"], a["Wm"])
        dist = rata_baris(a["Vm"], a["Wm"])
        ok = np.isfinite(se)
        Emod = int(pd.Series(E[ok]).mode().iloc[0]) if ok.any() else 0
        se_rms = float(np.sqrt(np.mean(se[ok] ** 2))) if ok.any() else np.nan
        f = faktor_mde(Emod)
        Sx, elx = S_of(name), el_of(name)
        bcell = [np.nanmean(DAS[name][e, elx[e]]) for e in a["eps"] if np.isfinite(DAS[name][e, elx[e]]).any()]
        bpl = float(np.mean(bcell)) if bcell else np.nan
        mde.append(dict(estimand=name, n_penugasan=a["total"], enumerasi_penuh=a["penuh"], E_modus=Emod,
                        pangsa_penugasan_E_modus=float((E[ok] == Emod).mean()) if ok.any() else np.nan,
                        se_cv3_rms_pp=100 * se_rms, se_cv3_median_pp=100 * float(np.median(se[ok])) if ok.any() else np.nan,
                        faktor_t=f, mde_pp=100 * f * se_rms, dasar_plasebo_pp=100 * bpl,
                        mde_pct_dasar_plasebo=100 * f * se_rms / bpl if bpl else np.nan,
                        sd_plasebo_pp=100 * float(np.nanstd(dist, ddof=1)), rata_plasebo_pp=100 * float(np.nanmean(dist))))
    MDE = pd.DataFrame(mde)
    for nm, b in (("tau", K.DASAR_TERLIHAT["tau"]), ("tau_L1_desain", K.DASAR_TERLIHAT["tau_L1"])):   # disclosed bases
        MDE.loc[MDE.estimand == nm, "mde_pct_dasar_terlihat"] = (MDE.mde_pp / (100 * b))[MDE.estimand == nm] * 100
    MDE.to_csv(K.TAB / f"d02_mde{SUF}.csv", index=False)
    log.info("MDE = (t_.975 + t_.80)(E-1) x rms SE_CV3 over placebo assignments:\n" + MDE.round(3).to_string(index=False))

    # ── coverage on the placebo cells (plasebo mode: about two minutes) ──
    if MODE == "plasebo":
        cov = []
        for ex in (True, False):
            cov += list(cakupan_plasebo(SEL, el, list(main_e), ex).values())
        CV = pd.DataFrame(cov)
        CV.to_csv(K.TAB / f"d02_cakupan{SUF}.csv", index=False)
        log.info(f"coverage on the placebo cells, nominal 0.95 ({time.time() - t0:.0f} s):\n" + CV.round(4).to_string(index=False))

    # ── pre-trend power by simulation (placebo cells only) ──
    s_e = np.array([np.nanstd(SEL["tau"][0][e, el[e]], ddof=1) for e in main_e])
    if MODE == "aktual":
        basis = {"dasar aktual tau (7 episode)": float(np.nanmean(das0["tau"][utama])),
                 "dasar aktual tau_L1 (6 episode)": float(np.nanmean(das0["tau_L1"][~np.isnan(vecs["tau_L1"][0])]))}
    else:
        basis = {"dasar aktual tau (7 episode; sudah terlihat di A3)": K.DASAR_TERLIHAT["tau"],
                 "dasar aktual tau_L1 (6 episode; sudah terlihat di audit)": K.DASAR_TERLIHAT["tau_L1"]}
    PW = daya_pratren(s_e, S.j_act[main_e], basis)
    PW.to_csv(K.TAB / f"d02_daya_pratren{SUF}.csv", index=False)
    log.info("episode scales s_e (pp): " + ", ".join(f"{l}: {100 * s:.2f}" for l, s in zip(S.eps.label[utama], s_e)))
    log.info(f"pre-trend power, simulation calibrated to placebo cells ({K.N_SIM_DAYA:,} replications):\n"
             + PW.round(4).to_string(index=False))

    # ── pre-trend test and HonestDiD inputs on the fixed episode sets; lead composition ──
    pt, bv = [], []
    for hs, cols in HIMPUNAN.items():
        M = np.column_stack([vecs[c][0] for c in cols])
        need = 1 if hs == "L1" else -min(K.LEADS_WALD) - 1
        cand = utama & (j0 >= need)
        ok = cand & np.isfinite(M).all(axis=1)
        b, V, W, pF, pchi = hotelling(M[ok]) if ok.sum() >= 2 else (np.full(len(cols), np.nan),
                                                                    np.full((len(cols),) * 2, np.nan), np.nan, np.nan, np.nan)
        pt.append(dict(himpunan=hs, n_episode_kandidat=int(cand.sum()), n_episode=int(ok.sum()), n_lead=len(cols) - 1,
                       wald=W, p_hotelling_F=pF, p_chi2=pchi,
                       episode="; ".join(S.eps.label[ok]), tau_himpunan_pp=100 * b[-1]))
        for i, c in enumerate(cols):
            bv.append(dict(himpunan=hs, urut=i + 1, koef=c, b=b[i], n_episode=int(ok.sum()),
                           **{f"V_{k + 1}": (V[i, k] if k < len(cols) else np.nan) for k in range(4)}))
    pd.DataFrame(pt).to_csv(K.TAB / f"d02_pratren{SUF}.csv", index=False)
    pd.DataFrame(bv).to_csv(K.TAB / f"d02_honestdid_bV{SUF}.csv", index=False)
    log.info("pre-trend tests on fixed episode sets (jackknife covariance):\n" + pd.DataFrame(pt).round(4).to_string(index=False))
    komp = []
    for k in K.LEADS_ALL:
        v = p0.lead("conf_any", k)
        nTl = np.bincount(S.e[p0.keep & T & ~np.isnan(v)], minlength=S.nE)
        nCl = np.bincount(S.e[p0.keep & Cs & ~np.isnan(v)], minlength=S.nE)
        for e in main_e:
            if j0[e] + k + 1 >= 0:
                komp.append(dict(label=S.eps.label.iloc[e], k=k, gelombang_lead=K.WAVES[j0[e] + k + 1], nT_lead=int(nTl[e]),
                                 nC_lead=int(nCl[e]), nT_tau=int(nTc[e]), nC_tau=int(nCc[e]),
                                 pangsa_T=nTl[e] / nTc[e] if nTc[e] else np.nan, lead_pp=100 * vecs[f"lead_m{-k}"][0][e]))
    sbv = p0.seimbang("conf_any")[0]
    nTb = np.bincount(S.e[p0.keep & T & ~np.isnan(sbv)], minlength=S.nE)
    nCb = np.bincount(S.e[p0.keep & Cs & ~np.isnan(sbv)], minlength=S.nE)
    for e in main_e:
        if j0[e] >= 3:
            komp.append(dict(label=S.eps.label.iloc[e], k=0, gelombang_lead="R12 komposisi tetap", nT_lead=int(nTb[e]),
                             nC_lead=int(nCb[e]), nT_tau=int(nTc[e]), nC_tau=int(nCc[e]),
                             pangsa_T=nTb[e] / nTc[e] if nTc[e] else np.nan, lead_pp=np.nan))
    pd.DataFrame(komp).to_csv(K.TAB / f"d02_komposisi_lead{SUF}.csv", index=False)

    # ── balance (2005 covariates; outcome rows only in aktual mode) ──
    m = S.masks
    cov = {"pesisir_2005": S.Y["coastal"][S.u, 0], "pertanian_2005": S.Y["agri_main"][S.u, 0],
           "multietnis_2005": S.Y["multi_ethnic"][S.u, 0], "kelurahan_2005": S.Y["st_kel"][S.u, 0],
           "perkotaan_2005": S.Y["urban"][S.u, 0], "SD_per_desa_2005": S.Y["fac_sd_n"][S.u, 0],
           "puskesmas_2005": S.Y["fac_pusk"][S.u, 0], "pasar_2005": S.Y["fac_market"][S.u, 0],
           "log_penduduk_2005": np.log1p(S.Y["pop"][S.u, 0]), "jarak_hiposentral_km": S.rows.dist_hypo_km.to_numpy(),
           "zona_KRB_tinggi": m["krb"].astype(float)}
    if MODE == "aktual":
        cov["perkelahian_pra"] = p0.pre("conf_any"); cov["riwayat_perkelahian"] = p0.riwayat()
    bal = []
    for name, v in cov.items():
        mT, nT_ = p0.mean_e(v, T); mC, nC_ = p0.mean_e(v, Cs)
        sdT = np.array([np.nanstd(v[(S.e == e) & p0.keep & T]) if nT_[e] > 1 else np.nan for e in range(S.nE)])
        sdC = np.array([np.nanstd(v[(S.e == e) & p0.keep & Cs]) if nC_[e] > 1 else np.nan for e in range(S.nE)])
        sdp = np.sqrt((sdT ** 2 + sdC ** 2) / 2)
        d = (mT - mC) / np.where(sdp > 0, sdp, np.nan)
        use = utama & (nT_ > 0) & (nC_ > 0)
        bal.append(dict(variabel=name, rata_T=np.nanmean(mT[use]), rata_C=np.nanmean(mC[use]),
                        beda_standar=np.nanmean(d[use]), n_episode=int(use.sum()), n_T=int(nT_[utama].sum()),
                        n_C=int(nC_[utama].sum())))
    pd.DataFrame(bal).to_csv(K.TAB / f"d02_keseimbangan{SUF}.csv", index=False)

    # ── stacked first-difference file for boottest (d04): episode position, D, dY, equal-episode weights ──
    Cf = m["Cf"]
    pre_w = p0.j
    cause = np.where((pre_w >= K.WIDX[2011])[S.e], p0.delta("cause_prop_policy"), p0.delta("conf_cause_prop"))
    stk = []
    for nm, v, A, Bm, sel in (("tau", dY0, T, Cs, utama),
                              ("MA_pencurian_minus_penganiayaan", p0.delta("crime_theft") - p0.delta("crime_assault"), T, Cs, utama),
                              ("MB_sebab_harta_kebijakan", cause, T, Cs, utama & (pre_w >= K.WIDX[2008])),
                              ("MC_C_dekat_vs_jauh", dY0, Cs, Cf, utama)):
        epok = sel & ~np.isnan(vecs[nm][0])
        use = p0.keep & ~np.isnan(v) & (A | Bm) & epok[S.e]
        e = S.e[use]; D_ = A[use].astype(int)
        nA = np.bincount(e[D_ == 1], minlength=S.nE); nB = np.bincount(e[D_ == 0], minlength=S.nE)
        w = np.where(D_ == 1, 1 / (2 * np.maximum(nA[e], 1)), 1 / (2 * np.maximum(nB[e], 1)))
        stk.append(pd.DataFrame({"estimand": nm, "e": e + 1, "D": D_, "dY": v[use], "w": w}))
    pd.concat(stk, ignore_index=True).to_csv(K.TAB / f"d02_tumpukan{SUF}.csv", index=False, float_format="%.17g")

    # ── alternative estimators (descriptive appendix) ──
    alt = []
    for nm, lab, est_lab in (
            ("tau", "PAP eq. (2): pairwise first difference, same-province C", "equal-episode mean"),
            ("tau_bobot_T", "Stacked DiD with the corrective weights of Wing et al. (2024)", "trimmed aggregate ATT (treated-unit weights)"),
            ("ALT_jendela_seimbang_e0", "Stacked event study, balanced window (-2, -1, 0)", "event time 0, equal-episode"),
            ("ALT_jendela_seimbang_e0_bobot_T", "Stacked event study, balanced window (-2, -1, 0)", "event time 0, Wing et al. weights"),
            ("dosis_kemiringan_rata_episode", "Continuous dose: within-episode slope on MMI (bands >= IV)", "pp per MMI unit, equal-episode mean"),
            ("dosis_kemiringan_per_MMI", "Continuous dose: pooled within-episode slope on MMI", "pp per MMI unit, weights 1/n_e"),
            ("dosis_kemiringan_T_dan_C", "Continuous dose: slope on MMI, T and C units only", "pp per MMI unit, equal-episode mean")):
        r = O[O.estimand == nm].iloc[0]
        em2 = nm.replace("_e0", "_em2")
        alt.append(dict(estimator=lab, estimand=est_lab, estimasi_pp=r.estimasi_pp, se_jackknife_pp=r.se_cv3_pp,
                        n_klaster=r.n_episode, n_T=np.nan,
                        em2_pp=O[O.estimand == em2].estimasi_pp.iloc[0] if em2 != nm else np.nan,
                        waktu="aktual" if MODE == "aktual" else "semu: pasangan plasebo"))
    stg, CH = alternatif_bertahap(0 if MODE == "aktual" else 1)
    pd.DataFrame(alt + stg).to_csv(K.TAB / f"d02_alternatif{SUF}.csv", index=False)
    CH.to_csv(K.TAB / f"d02_alternatif_kohort{SUF}.csv", index=False)
    log.info("alternative estimators (descriptive appendix):\n" + pd.DataFrame(alt + stg).round(3).to_string(index=False))
    log.info(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
