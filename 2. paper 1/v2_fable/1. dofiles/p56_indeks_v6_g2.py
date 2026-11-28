"""
p56_indeks_v6_g2.py  (v2_fable; deviation D91, logged in log_deviasi_v3.md BEFORE this code; gates G1-G2 of the
DRAFT PAP v6; no observed exposure-outcome pairing; p55 is reserved for the post-freeze estimation)
-------------------
Outcome-free build of the PAP v6 exposure index, its properties, balance on pre-period characteristics and G2 power.

MAIN INDEX (a decaying stock of shaking that jumps with every new shaking):
    z_it = sum_q 2^(-a_iq / h) * PGA_iq * 1{MMI_iq >= thr},   quakes q with 2000-01-01 <= date_q < E_t
    a_iq   = age of quake q in years (continuous, days / 365.25) at E_t, the start of the wave-t PODES enumeration;
    PGA_iq = median peak ground acceleration (g) at the unit point, Zhao et al. (2006), existing kernel p17 (not
             recomputed here); MMI_iq = Worden et al. (2012) intensity from that PGA (monotone in PGA).
    No maximum window: the literature gives no cut-off age, so only the decay lowers the weight of old quakes.
Decomposition by Gardner-Knopoff sequence s (as p54): z_its = sum_{q in s}(...), z_max = max_s z_its,
    z_ulang = z - z_max. Recentring: mu of each component = mean over 2,000 counterfactual catalogues (sequence start
    dates permuted within Slab2 zone, offsets within sequence kept; draw() of p41; seed 20261210).

HOW DISTANCE AND DEPTH ENTER (read from p12_paparan_gmpe.py, which built the kernel; nothing is refitted here):
  1. Tectonic regime per quake from hypocentral depth against the Slab2 interface depth at the epicentre (USGS STREC
     rules: interface if |depth - slab| <= 20 km and depth <= zone maximum; intraslab if deeper than slab - 10 km;
     otherwise crustal; without a slab model crustal if depth <= 40 km, else intraslab).
  2. Distance: crustal = expected rupture distance = ps2ff ratio (Thompson & Worden 2018; Wells & Coppersmith 1994
     dimensions, seismogenic depth 0-20 km) x epicentral distance; interface = sqrt(Rrup^2 + max(0, depth - 20)^2);
     intraslab = hypocentral distance sqrt(Repi^2 + depth^2).
  3. Zhao et al. (2006): ln PGA = a M + b r - ln(r + c exp(d M)) + e (depth - 15) 1{depth >= 15} + regime terms +
     site term; depth capped at 125 km; site class from USGS Vs30 at the unit point (time-invariant geology).
  So distance attenuates PGA through b r - ln(r + c e^{dM}); depth enters through the regime, the distance and the
  depth term. Magnitude enters exponentially (a M), not linearly.

NUMERIC CHOICES, RULE = LITERATURE ONLY (table with DOIs in PAP v6 draft section 13; none chosen from outcomes):
  thr = V (main), VI (locked sensitivity). Rule: the dose counts shaking inside the range where instrumental PGA has
        been calibrated against observed intensity. Wald et al. (1999, Earthquake Spectra 15(3), 10.1193/1.1586058,
        abstract): the PGA relation holds for V <= MMI <= VIII. VI is the lowest level USGS (1989) describes with
        damage ("Damage slight"). Both are conventions of the intensity scale; V has been the project value since
        D51 (p12), before any v6 work.
  h   = 6 years (main). STATUS: ASSUMPTION; the point value is BELUM TERVERIFIKASI. No study estimates a half-life
        of the social effect of shaking. The literature gives horizons: recovery after 2-5 years and gains at 6-12
        years after earthquakes in Indonesia (Gignoux & Menendez 2016, JDE, 10.1016/j.jdeveco.2015.08.004); flood
        insurance take-up back to baseline after 9 years (Gallagher 2014, AEJ Applied, 10.1257/app.6.3.206); price
        discounts gone after 4-9 years (Atreya et al. 2013, Land Econ., 10.3368/le.89.4.577) and 5-6 years (Bin &
        Landry 2013, JEEM, 10.1016/j.jeem.2012.12.002); conflict studies use 12 months or the following year
        (Kreutz 2012, 10.1080/03050629.2012.697404; Berrebi & Ostwald 2011, 10.1007/s11127-011-9868-x). Six years
        is the project value since D51 and lies inside the 2-12 year range; it is kept because changing it now could
        only be motivated by results already seen.
  Locked sensitivity grid: h in {1, 2, 3, 6, 9, 12} years (1 = conflict literature; 2 and 12 = ends of the Gignoux &
        Menendez range; 3 = Cameron & Shah 2015 "past three years"; 9 = Gallagher / Atreya upper end) x thr {V, VI}.
  Start 2000-01-01: DESIGN reason, not seismology. The data start with PODES 2000, whose controls C00 are measured
        in 1999, before every quake in the index. (Catalogue completeness Mc <= 4.7 since 1995 holds before 2000 too.)
  M >= 5, Gardner-Knopoff windows, Slab2 zones: unchanged from the kernel (rujukan_angka_indeks rows 1, 6, 7).
LOCKED COMPARISON (not main): promotor index of p54/p41: sum e^{-theta a} M / (d^2 + depth^2), epicentral distance
  <= 100 km, monthly blocks, theta = ln2/72, at most 180 blocks, quakes since 2000-01-01.

WHAT IS COMPUTED
  Part A (no outcome file is opened): index for the 46,882 KRB 3-4 units x 7 waves, all grid cells, the promotor
     comparison and a ShakeMap index (same time weights on max(0, MMI_ShakeMap - 5)); mu from 2,000 draws; toy check
     of the decay-and-jump property; identity check of the kernel against p17; parquet written.
  Part B (panels B05, B08, B11; sample rule of p49: balanced y, complete C00 and 14 characteristics):
     exposure-only descriptives; sequences that carry the identifying variation; balance of the recentred exposure
     slope (net of unit and wave effects and C00 x wave) on pre-period characteristics with RI p of the joint R^2
     (B11: 14; B08: 13 without k08; B05: 12 without k05 and k08, which are panel outcomes there);
     G2 power by the D87 rule: observed y residual regressed on COUNTERFACTUAL recentred exposures only (5,000
     draws, seed 20261212), MDE = 2.8 x SD of the null coefficients, for beta_ulang (two-component model) and for
     the total index (one regressor); main index and promotor comparison only.
  NOT computed: any coefficient or correlation of the OBSERVED exposure with the panel outcome, the placebo
     regression, RI sets. SNPK, ACLED and PODES Updating are not used.
Binding identity check: G2 of the promotor comparison reproduces p54_g2{,_B08,_B05}.csv (D90, D90b).

Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p17_perlakuan_tiga_v4.parquet (check)},
        ../00. input/gmpe_sumber/wgrw12_shakelib.txt (Worden constants);
        Part B only: 4. cleandata/{p04_ide3_krb_B{05,08,11}.dta, d24_kovariat2005_v3.dta, p49_kontrol2000.parquet},
        5. output/tables/p54_g2*.csv (check)
Output: 4. cleandata/p56_indeks_v6.parquet (uid, wave, index components and mu; internal, not for sharing);
        5. output/tables/p56_{deskripsi,rangkaian,keseimbangan,g2,cek}.csv (aggregates only);
        2. log/p56_indeks_v6_g2.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p56_indeks_v6_g2.py"
        smoke test: P56_SMOKE=1 (20 / 30 draws; outputs to P56_OUT, log p56_indeks_v6_g2_smoke.log)
"""
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

SMOKE = os.environ.get("P56_SMOKE", "0") == "1"
log = K.get_log("p56_indeks_v6_g2" + ("_smoke" if SMOKE else ""))
NMU, NRI = (20, 30) if SMOKE else (2000, 5000)
SEED_MU, SEED_RI = 20261210, 20261212
OUT_TAB = Path(os.environ["P56_OUT"]) if SMOKE else K.TAB
OUT_CLEAN = Path(os.environ["P56_OUT"]) if SMOKE else K.CLEAN
OUT_TAB.mkdir(parents=True, exist_ok=True)

H_MAIN, THR_MAIN = 6.0, 5.0
H_GRID, THR_GRID = [1.0, 2.0, 3.0, 6.0, 9.0, 12.0], [5.0, 6.0]
BLEN, MBLK, THETA = 30.4375, 180, np.log(2) / 72            # promotor comparison (p41/p54)
T_MULAI = float((pd.Timestamp("2000-01-01") - pd.Timestamp("1990-01-01")).days)
CVARS = ["k00", "lpop00", "urb00"]
OTHER = ["multi_ethnic", "coastal", "agri_main", "st_kel", "fac_pusk", "fac_market", "fac_sd_n", "n_vil",
         "crime_theft", "crime_assault", "k05", "k08", "log_pop", "urban"]
BAL_DROP = {"B11": [], "B08": ["k08"], "B05": ["k05", "k08"]}   # panel outcomes are not pre-period characteristics
PANELS = ["B05", "B08", "B11"]
CEK = []


def cek(nama: str, nilai, lolos: bool, ket: str = "") -> None:
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# PART A: index from the catalogue and time-invariant site data only. No outcome file is opened in this part.
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
IN_A = [K.CLEAN / "p17_kernel_tiga_v4.npz", K.CLEAN / "p14_gempa_rangkaian.csv",
        K.INPUT / "gmpe_sumber/wgrw12_shakelib.txt"]
for f in IN_A:
    log.info(f"input (Part A) {f.name}  sha256 {K.sha256(f)}")
Z = np.load(IN_A[0], allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
EN, WAVES = Z["enum_days"], [int(w) for w in Z["waves"]]
NW, NU, NQ, NR = len(WAVES), int(Z["nu"]), int(Z["nq"]), int(Z["nr"])
Cq = pd.read_csv(IN_A[1])
assert len(Cq) == NQ and (Cq.seq.to_numpy() == seq).all() and np.allclose(Cq.mag.to_numpy(), mag)
depth = Cq.depth.to_numpy(float)
log.info(f"kernel: {NU:,} KRB 3-4 units, {NQ:,} ComCat M >= 5 quakes 1990-01-01 to the 2024 enumeration start "
         f"({int((tq >= T_MULAI).sum()):,} since 2000-01-01), {len(np.unique(seq)):,} Gardner-Knopoff sequences, "
         f"zones {dict(zip(*np.unique(zones, return_counts=True)))}; waves {WAVES}")

# Worden et al. (2012) PGA -> MMI, constants read from the stored ShakeMap source (as p12)
src = IN_A[2].read_text()
m = re.search(r"__pga: \{'C1':\s*([-\d.]+), 'C2':\s*([-\d.]+), 'C3':\s*([-\d.]+), 'C4':\s*([-\d.]+),", src)
GM = dict(zip(["C1", "C2", "C3", "C4"], map(float, m.groups())))
GM["T1"] = float(re.search(r"__pga: \{[^}]*'T1':\s*([-\d.]+)", src).group(1))
assert GM == {"C1": 1.78, "C2": 1.55, "C3": -1.60, "C4": 3.70, "T1": 1.57}
G_ACC = 9.80665


def mmi_from_pga(pga_g: np.ndarray) -> np.ndarray:
    """Worden et al. (2012), upper segment (log10 PGA >= T1, i.e. MMI >= 4.21); every stored pair is above it."""
    la = np.log10(G_ACC * 100 * pga_g)
    assert (la >= GM["T1"]).all()
    return GM["C3"] + GM["C4"] * la


KP = sparse.csr_matrix((Z["pga_data"], Z["pga_indices"], Z["pga_indptr"]), shape=(NU, NQ)).tocoo()
pu, pq, pv = KP.row.astype(np.int64), KP.col.astype(np.int64), KP.data.astype(float)
pmmi = mmi_from_pga(pv)
cek("A1 kernel stores PGA (g) for pairs with predicted MMI >= 5 (minimum predicted MMI)", round(float(pmmi.min()), 6),
    4.999 <= pmmi.min() < 5.01, f"pairs {len(pv):,}; PGA min {pv.min():.4f} g, median {np.median(pv):.4f}, max {pv.max():.4f}")
for thr in THR_GRID:
    pg = 10 ** ((thr - GM["C3"]) / GM["C4"]) / (G_ACC * 100)
    log.info(f"threshold MMI >= {thr:.0f} <=> PGA >= {pg:.4f} g; pairs {int((pmmi >= thr).sum()):,} "
             f"({int(((pmmi >= thr) & (tq[pq] >= T_MULAI)).sum()):,} with quakes since 2000), units with >= 1 such pair "
             f"since 2000: {len(np.unique(pu[(pmmi >= thr) & (tq[pq] >= T_MULAI)])):,} of {NU:,}")

# distance and depth of the pairs that enter (descriptive: how the kernel carries them)
ulat_r, ulon_r, qlat_r, qlon_r = np.radians(Z["ulat"]), np.radians(Z["ulon"]), np.radians(Z["qlat"]), np.radians(Z["qlon"])
hh = (np.sin((qlat_r[pq] - ulat_r[pu]) / 2) ** 2
      + np.cos(ulat_r[pu]) * np.cos(qlat_r[pq]) * np.sin((qlon_r[pq] - ulon_r[pu]) / 2) ** 2)
prepi = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(hh, 0, 1)))
s00 = tq[pq] >= T_MULAI
log.info(f"pairs since 2000 (MMI >= 5): epicentral distance median {np.median(prepi[s00]):.0f} km, p90 "
         f"{np.quantile(prepi[s00], .9):.0f}, max {prepi[s00].max():.0f}; quake depth median {np.median(depth[pq][s00]):.0f} km, "
         f"p90 {np.quantile(depth[pq][s00], .9):.0f}; magnitude median {np.median(mag[pq][s00]):.1f}; share of pairs beyond "
         f"100 km {np.mean(prepi[s00] > 100):.3f}; Spearman(PGA, epicentral distance) "
         f"{stats.spearmanr(pv[s00], prepi[s00]).statistic:.3f}; partial sign check within magnitude bins:")
for lo, hi in ((5, 6), (6, 7), (7, 9.5)):
    mm_ = s00 & (mag[pq] >= lo) & (mag[pq] < hi)
    if mm_.sum() > 30:
        log.info(f"   M [{lo}, {hi}): pairs {int(mm_.sum()):,}; Spearman(PGA, distance) "
                 f"{stats.spearmanr(pv[mm_], prepi[mm_]).statistic:.3f}; Spearman(PGA, depth) "
                 f"{stats.spearmanr(pv[mm_], depth[pq][mm_]).statistic:.3f}; median distance {np.median(prepi[mm_]):.0f} km")

sq_codes, SIDX = np.unique(seq, return_inverse=True)
NS = len(sq_codes)
SEQ_LABEL = np.array([f"M{mag[j]:.1f} {pd.Timestamp('1990-01-01') + pd.Timedelta(days=float(tq[j])):%Y-%m} {zones[j]}"
                      for j in sq_codes])


class Kern:
    """Sparse unit x quake kernel with the (unit, sequence) group structure for the decomposition."""

    def __init__(self, u: np.ndarray, q: np.ndarray, v: np.ndarray, nu: int):
        s = SIDX[q]
        o = np.lexsort((s, u))
        self.u, self.q, self.v, s = u[o], q[o], v[o], s[o]
        new = np.r_[True, (self.u[1:] != self.u[:-1]) | (s[1:] != s[:-1])]
        self.gid = np.cumsum(new) - 1
        self.G = int(self.gid[-1]) + 1
        self.gu, self.gs = self.u[new], s[new]
        self.ustart = np.flatnonzero(np.r_[True, self.gu[1:] != self.gu[:-1]])
        self.upresent = self.gu[self.ustart]
        self.nu = nu

    def comp(self, w: np.ndarray) -> tuple:
        """z, z_max and the (unit, sequence) contributions for one vector of quake weights."""
        zs = np.bincount(self.gid, self.v * w[self.q], minlength=self.G)
        z = np.bincount(self.gu, zs, minlength=self.nu)
        zm = np.zeros(self.nu)
        zm[self.upresent] = np.maximum.reduceat(zs, self.ustart)
        return z, zm, zs

    def waves(self, W: np.ndarray) -> tuple:
        z, zm = np.zeros((self.nu, W.shape[1])), np.zeros((self.nu, W.shape[1]))
        for c in range(W.shape[1]):
            z[:, c], zm[:, c], _ = self.comp(W[:, c])
        return z, zm

    def sub(self, rows: np.ndarray) -> "Kern":
        loc = np.full(self.nu, -1, np.int64)
        loc[rows] = np.arange(len(rows))
        k = loc[self.u] >= 0
        return Kern(loc[self.u[k]], self.q[k], self.v[k], len(rows))


def w_gmpe(t: np.ndarray, h: float, en: np.ndarray = EN) -> np.ndarray:
    """Quake x date weights 2^(-age/h), age in years, quakes with 2000-01-01 <= t < evaluation date; no window."""
    age = (en[None, :] - t[:, None]) / 365.25
    ok = (age > 0) & (t[:, None] >= T_MULAI)
    return np.where(ok, 2.0 ** (-np.where(ok, age, 0.0) / h), 0.0)


def w_prom(t: np.ndarray) -> np.ndarray:
    """Promotor weights of p41/p54 (total component): monthly blocks, theta = ln2/72, <= 180 blocks, since 2000."""
    W = np.zeros((len(t), NW))
    for c in range(NW):
        days = EN[c] - t
        a = np.floor(days / BLEN)
        okk = (days > 0) & (a <= MBLK) & (t >= T_MULAI)
        W[:, c] = np.where(okk, np.exp(-THETA * np.where(okk, a, 0.0)), 0.0)
    return W


# ── (b) toy check: one unit, two sequences; the stock decays, then jumps at the second sequence ──────────────
def toy() -> None:
    global SIDX
    keep = SIDX
    d0 = lambda s_: float((pd.Timestamp(s_) - pd.Timestamp("1990-01-01")).days)
    tt = np.array([d0("2003-01-01"), d0("2003-02-01"), d0("2012-01-01")])          # A mainshock, A aftershock, B
    SIDX = np.array([0, 0, 1])
    kt = Kern(np.zeros(3, np.int64), np.arange(3), np.array([0.20, 0.08, 0.10]), 1)
    dates = pd.to_datetime([f"{y}-07-01" for y in range(2002, 2021)])
    en = np.array([d0(d) for d in dates])
    W = w_gmpe(tt, H_MAIN, en)
    z = np.array([kt.comp(W[:, c])[0][0] for c in range(len(en))])
    zm = np.array([kt.comp(W[:, c])[1][0] for c in range(len(en))])
    SIDX = keep
    zu = z - zm
    age = lambda j: np.maximum(en - tt[j], 0) / 365.25
    live = lambda j: (en > tt[j]).astype(float)
    exact = sum(v * live(j) * 2.0 ** (-age(j) / H_MAIN) for j, v in enumerate((0.20, 0.08, 0.10)))
    yrs = dates.year.to_numpy()
    log.info("toy unit (PGA 0.20 g on 2003-01-01 and 0.08 g aftershock 2003-02-01 = sequence A; 0.10 g on 2012-01-01 = "
             "sequence B; h = 6):\n" + pd.DataFrame({"1 Jul": yrs, "z": z.round(4), "z_max": zm.round(4),
                                                     "z_ulang": zu.round(4)}).to_string(index=False))
    pre, a_only, both = yrs <= 2002, (yrs >= 2003) & (yrs <= 2011), yrs >= 2012
    ok = (np.abs(z - exact).max() < 1e-12 and (z[pre] == 0).all() and (np.diff(z[a_only]) < 0).all()
          and (zu[a_only] == 0).all() and z[yrs == 2012][0] > z[yrs == 2011][0] and (np.diff(z[both]) < 0).all()
          and (zu[both] > 0).all()
          and np.allclose(z[a_only][1:] / z[a_only][:-1], 2.0 ** (-(np.diff(en[a_only]) / 365.25) / H_MAIN)))
    cek("B toy: zero before the first quake, exponential decay with half-life 6 y, jump at the second sequence, "
        "z_ulang = 0 with one sequence and > 0 with two", f"z 2011 {z[yrs == 2011][0]:.4f} -> 2012 {z[yrs == 2012][0]:.4f}", ok)


toy()

# ── kernels ──────────────────────────────────────────────────────────────────────────────────────────────────
KV = {5.0: Kern(pu, pq, pv, NU), 6.0: Kern(pu[pmmi >= 6.0], pq[pmmi >= 6.0], pv[pmmi >= 6.0], NU)}
ii_, jj_, vv_ = [], [], []
for i0 in range(0, NU, 2000):
    sl = slice(i0, min(i0 + 2000, NU))
    h_ = (np.sin((qlat_r[None, :] - ulat_r[sl, None]) / 2) ** 2
          + np.cos(ulat_r[sl, None]) * np.cos(qlat_r[None, :]) * np.sin((qlon_r[None, :] - ulon_r[sl, None]) / 2) ** 2)
    d_ = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h_, 0, 1)))
    a_, b_ = np.nonzero(d_ <= 100.0)
    ii_.append(a_ + i0), jj_.append(b_), vv_.append(mag[b_] / (d_[a_, b_] ** 2 + depth[b_] ** 2))
KPROM = Kern(np.concatenate(ii_).astype(np.int64), np.concatenate(jj_).astype(np.int64), np.concatenate(vv_), NU)
del h_, d_, ii_, jj_, vv_
log.info(f"promotor comparison kernel: {len(KPROM.v):,} unit x quake pairs within 100 km")
KMM = sparse.csr_matrix((Z["mmi_data"].astype(float), Z["mmi_indices"], Z["mmi_indptr"]), shape=(NU, NR))
r_t = Z["r_t"].astype(float)

nm_cfg = lambda h, thr: f"g_h{int(h)}_{'V' if thr == 5.0 else 'VI'}"
MAIN = nm_cfg(H_MAIN, THR_MAIN)
CFG = {nm_cfg(h, thr): (KV[thr], (lambda t, h=h: w_gmpe(t, h))) for thr in THR_GRID for h in H_GRID}
CFG["prom"] = (KPROM, w_prom)
log.info(f"index cells: {list(CFG)}; MAIN = {MAIN}")

# identity with p17: same kernel with p17's own weights (15-year window, catalogue from 1990) reproduces its PGA total
age17 = (EN[None, :] - tq[:, None]) / 365.25
W17 = np.where((age17 > 0) & (age17 <= 15), 2.0 ** (-np.clip(age17, 0, None) / 6), 0.0)
z17 = KV[5.0].waves(W17)[0]
P17 = pd.read_parquet(K.CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "pga"])
ref17 = P17.pivot(index="uid", columns="wave", values="pga").reindex(index=UID, columns=WAVES).to_numpy()
cek("A2 kernel read correctly: PGA total with p17 weights = p17_perlakuan_tiga_v4.parquet (max |diff|)",
    f"{np.abs(z17 - ref17).max():.2e}", np.abs(z17 - ref17).max() < 1e-10)
del P17, ref17, z17, W17, age17

heads = np.unique(seq)
offset = tq - tq[seq]
pos_ = {hh_: n for n, hh_ in enumerate(heads)}
member = np.array([pos_[hh_] for hh_ in seq])
byzone = [np.flatnonzero(zones[heads] == z_) for z_ in np.unique(zones[heads])]


def draw(rng) -> np.ndarray:
    """Counterfactual quake dates: sequence start dates permuted within Slab2 zone (p41/p54, same stream)."""
    hs = tq[heads].copy()
    for idx in byzone:
        hs[idx] = tq[heads][rng.permutation(idx)]
    return hs[member] + offset


OBS = {k: kern.waves(wf(tq)) for k, (kern, wf) in CFG.items()}          # (z, z_max), NU x 7
SM = np.asarray(KMM @ w_gmpe(r_t, H_MAIN))                                # ShakeMap index, same time weights
rng = np.random.default_rng(SEED_MU)
MU = {k: [np.zeros((NU, NW)), np.zeros((NU, NW))] for k in CFG}           # mu of z_max and of z_ulang
for b in range(NMU):
    t = draw(rng)
    for k, (kern, wf) in CFG.items():
        zb, zmb = kern.waves(wf(t))
        MU[k][0] += zmb
        MU[k][1] += zb - zmb
    if (b + 1) % 250 == 0:
        log.info(f"  mu: {b + 1}/{NMU}")
for k in CFG:
    MU[k][0] /= NMU
    MU[k][1] /= NMU

frames = []
for c, w in enumerate(WAVES):
    df = pd.DataFrame({"uid": UID, "wave": w, "shakemap_h6": SM[:, c]})
    for k in CFG:
        z, zm = OBS[k]
        df[f"z_{k}"], df[f"zmax_{k}"], df[f"zulang_{k}"] = z[:, c], zm[:, c], z[:, c] - zm[:, c]
        df[f"mu_max_{k}"], df[f"mu_ulang_{k}"] = MU[k][0][:, c], MU[k][1][:, c]
    frames.append(df)
PQ = pd.concat(frames, ignore_index=True)
assert PQ.notna().all().all()
pq_path = OUT_CLEAN / "p56_indeks_v6.parquet"
PQ.to_parquet(pq_path, index=False)
log.info(f"written {pq_path.name}: {len(PQ):,} unit-waves x {PQ.shape[1]} columns (main cell {MAIN}); mu from {NMU} draws, "
         f"seed {SEED_MU}")
zA, zmA = OBS[MAIN]
dz = np.diff(zA, axis=1)
log.info(f"main index, all {NU:,} units: share of unit-waves with z > 0 by wave "
         + str({w: round(float((zA[:, c] > 0).mean()), 3) for c, w in enumerate(WAVES)})
         + f"; wave-to-wave changes: rises (new shaking outweighs decay) {np.mean(dz > 0):.3f}, falls (decay only or "
           f"mostly) {np.mean(dz < 0):.3f}, stays zero {np.mean((dz == 0) & (zA[:, 1:] == 0)):.3f}")
del frames, PQ
cek("A3 (a) inputs of the index: catalogue (ComCat dates, magnitudes, hypocentres), Slab2/STREC regime, ps2ff, "
    "Zhao 2006, Worden 2012, Vs30 and unit points only; index and mu written before any outcome file is opened",
    "; ".join(f.name for f in IN_A) + "; p17_perlakuan_tiga_v4.parquet (pga column, check only)", True)

# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
# PART B: panels. The outcome enters only as (i) the balanced-sample rule and (ii) the D87 null distribution.
# ═════════════════════════════════════════════════════════════════════════════════════════════════════════════
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")
B05f = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05f[B05f.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y")
X["k05"], X["k08"] = pre[2005], pre[2008]
X = X.join(pd.read_parquet(K.CLEAN / "p49_kontrol2000.parquet").set_index("uid"), how="left")


def demean(A: np.ndarray) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    return Ai - Ai.mean(0, keepdims=True)


def ctrlQ(xc: np.ndarray, nw: int) -> np.ndarray:
    ctrl = []
    for k_ in range(xc.shape[1]):
        for w in range(1, nw):
            mm = np.zeros((xc.shape[0], nw))
            mm[:, w] = xc[:, k_]
            ctrl.append(demean(mm).ravel())
    return np.linalg.qr(np.column_stack(ctrl))[0]


PN = {}
for nm in PANELS:
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{nm}.dta", columns=["uid", "wave", "y"])
    Yw = S.pivot(index="uid", columns="wave", values="y")
    n_all = len(Yw)
    Yw = Yw[Yw.notna().all(axis=1)]
    Xu = X.reindex(Yw.index)[CVARS + OTHER]
    ok = Xu.notna().all(axis=1).to_numpy()
    Yw, Xu = Yw[ok], Xu[ok]
    years = [int(y) for y in Yw.columns]
    balv = [v for v in OTHER if v not in BAL_DROP[nm]]
    Om = Xu[balv].to_numpy(float)
    Om = (Om - Om.mean(0)) / Om.std(0)
    yr = np.array(years, float)
    Q = ctrlQ(Xu[CVARS].to_numpy(float), len(years))
    Y = Yw.to_numpy(float)
    PN[nm] = dict(uid=Yw.index.to_numpy(), years=years, cols=[WAVES.index(w) for w in years], Y=Y, ybar=Y.mean(), Q=Q,
                  yt=demean(Y).ravel() - Q @ (Q.T @ demean(Y).ravel()), balv=balv, Om=Om,
                  OQ=np.linalg.qr(np.column_stack([np.ones(len(Om)), Om]))[0],
                  ycoef=(yr - yr.mean()) / ((yr - yr.mean()) ** 2).sum())
    log.info(f"{nm}: units in file {n_all:,}; balanced y {int(len(ok)):,}; with complete C00 and 14 characteristics "
             f"{len(Yw):,}; waves {years}; mean y {Y.mean():.4f}; balance variables {len(balv)}")
UALL = np.unique(np.concatenate([p["uid"] for p in PN.values()]))
ROWS = pd.Index(UID).get_indexer(UALL)
assert (ROWS >= 0).all()
for p in PN.values():
    p["loc"] = pd.Index(UALL).get_indexer(p["uid"])
    assert (p["loc"] >= 0).all()
log.info(f"union of the panel samples: {len(UALL):,} units")


def part(x: np.ndarray, Q: np.ndarray) -> np.ndarray:
    return x - Q @ (Q.T @ x)


def resid(A: np.ndarray, p: dict) -> np.ndarray:
    """Unit x wave matrix -> vector net of unit and wave effects and C00 x wave."""
    return part(demean(A).ravel(), p["Q"])


# ── exposure-only descriptives for every cell and panel ──────────────────────────────────────────────────────
DES = []
xt_main = {}
for nm, p in PN.items():
    r_, c_ = ROWS[p["loc"]], p["cols"]
    for k, (kern, wf) in CFG.items():
        z, zm = OBS[k][0][np.ix_(r_, c_)], OBS[k][1][np.ix_(r_, c_)]
        zu = z - zm
        mM, mU = MU[k][0][np.ix_(r_, c_)], MU[k][1][np.ix_(r_, c_)]
        sdz, sdM, sdU = z.std(ddof=1), zm.std(ddof=1), zu.std(ddof=1)
        xm, xu, xt = (zm - mM) / sdM, (zu - mU) / sdU, (z - mM - mU) / sdz
        ne = np.zeros_like(z)
        ks = kern.sub(r_)
        Wf = wf(tq)
        for j, c in enumerate(c_):
            zs = ks.comp(Wf[:, c])[2]
            s2 = np.bincount(ks.gu, zs ** 2, minlength=ks.nu)
            ne[:, j] = np.where(s2 > 0, z[:, j] ** 2 / np.where(s2 > 0, s2, 1.0), 0.0)
        if k == MAIN:
            xt_main[nm] = xt
        row = dict(panel=nm, sel=k, utama=int(k == MAIN), n_satuan=len(r_), n_gelombang=len(c_),
                   pangsa_z_pos=(z > 0).mean(), pangsa_satuan_pernah_pos=(z > 0).any(1).mean(),
                   pangsa_zulang_pos=(zu > 0).mean(), pangsa_zulang_pos_bila_z_pos=(zu[z > 0] > 0).mean(),
                   pangsa_indeks_zulang=zu.sum() / z.sum(), kor_xmax_xulang=np.corrcoef(xm.ravel(), xu.ravel())[0, 1],
                   kor_xmax_xulang_dalam=np.corrcoef(resid(xm, p), resid(xu, p))[0, 1],
                   rangkaian_efektif_median=np.median(ne[z > 0]), rangkaian_efektif_p90=np.quantile(ne[z > 0], 0.9),
                   pangsa_satuan_z_naik=(np.diff(z, axis=1) > 0).any(1).mean(),
                   pangsa_satuan_zulang_naik=(np.diff(zu, axis=1) > 0).any(1).mean(),
                   sd_z=sdz, sd_zmax=sdM, sd_zulang=sdU,
                   sd_dalam_x=resid(xt, p).std(), sd_dalam_xulang=resid(xu, p).std(), sd_dalam_xmax=resid(xm, p).std())
        DES.append(row)
    # correlations of the main cell with the promotor comparison, ShakeMap and the grid (exposure only)
    zM = OBS[MAIN][0][np.ix_(r_, c_)]
    zP = OBS["prom"][0][np.ix_(r_, c_)]
    sm = SM[np.ix_(r_, c_)]
    xP = (zP - MU["prom"][0][np.ix_(r_, c_)] - MU["prom"][1][np.ix_(r_, c_)]) / zP.std(ddof=1)
    either = (zM > 0) | (sm > 0)
    log.info(f"{nm} (c) main index vs promotor: Pearson {np.corrcoef(zM.ravel(), zP.ravel())[0, 1]:.3f}, Spearman "
             f"{stats.spearmanr(zM.ravel(), zP.ravel()).statistic:.3f}, recentred Pearson "
             f"{np.corrcoef(xt_main[nm].ravel(), xP.ravel())[0, 1]:.3f}, recentred within (net of FE and C00 x wave) "
             f"{np.corrcoef(resid(xt_main[nm], p), resid(xP, p))[0, 1]:.3f} | vs ShakeMap index: Pearson "
             f"{np.corrcoef(zM.ravel(), sm.ravel())[0, 1]:.3f}, Spearman {stats.spearmanr(zM.ravel(), sm.ravel()).statistic:.3f}; "
             f"where either > 0 ({either.mean():.3f} of unit-waves): Pearson {np.corrcoef(zM[either], sm[either])[0, 1]:.3f}, "
             f"Spearman {stats.spearmanr(zM[either], sm[either]).statistic:.3f}; promotor vs ShakeMap Pearson "
             f"{np.corrcoef(zP.ravel(), sm.ravel())[0, 1]:.3f}, Spearman {stats.spearmanr(zP.ravel(), sm.ravel()).statistic:.3f}")
    for rr in DES:
        if rr["panel"] == nm:
            zz = OBS[rr["sel"]][0][np.ix_(r_, c_)]
            mu_ = MU[rr["sel"]][0][np.ix_(r_, c_)] + MU[rr["sel"]][1][np.ix_(r_, c_)]
            rr["kor_z_utama"] = np.corrcoef(zz.ravel(), zM.ravel())[0, 1]
            rr["kor_xtilde_utama"] = np.corrcoef((zz - mu_).ravel(), xt_main[nm].ravel())[0, 1]
            rr["kor_xtilde_utama_dalam"] = np.corrcoef(resid(zz - mu_, p), resid(xt_main[nm], p))[0, 1]
            rr["kor_z_shakemap"] = np.corrcoef(zz.ravel(), sm.ravel())[0, 1]
            rr["spearman_z_shakemap"] = stats.spearmanr(zz.ravel(), sm.ravel()).statistic
DESdf = pd.DataFrame(DES)
with pd.option_context("display.width", 300, "display.max_columns", 40, "display.max_rows", 200):
    log.info("(d) exposure-only descriptives by panel and cell:\n" + DESdf.round(4).to_string(index=False))
DESdf.to_csv(OUT_TAB / "p56_deskripsi.csv", index=False)

# ── sequences that carry the identifying variation (observed exposure only) ──────────────────────────────────
SEQ = []
for nm, p in PN.items():
    r_, c_ = ROWS[p["loc"]], p["cols"]
    for k in (MAIN, "prom"):
        kern, wf = CFG[k]
        ks = kern.sub(r_)
        Wf = wf(tq)
        z, zm = OBS[k][0][np.ix_(r_, c_)], OBS[k][1][np.ix_(r_, c_)]
        for comp_nm, target in (("total", z), ("ulang", z - zm), ("max", zm)):
            R = resid(target, p).reshape(len(r_), len(c_))
            num, anyc, ties = np.zeros(NS), np.zeros(NS, bool), 0
            for j, c in enumerate(c_):
                zs = ks.comp(Wf[:, c])[2]
                ismax = zs >= zm[ks.gu, j] - 1e-15
                use = {"total": zs, "ulang": np.where(ismax, 0.0, zs), "max": np.where(ismax, zs, 0.0)}[comp_nm]
                ties += int(ismax.sum() - (zm[:, j] > 0).sum() - ((zs == 0) & ismax).sum())
                num += np.bincount(ks.gs, use * R[ks.gu, j], minlength=NS)
                anyc |= np.bincount(ks.gs, use > 0, minlength=NS) > 0
            tot = float((R ** 2).sum())
            assert abs(num.sum() - tot) <= 1e-6 * tot + 1e-12 or ties > 0, (nm, k, comp_nm, num.sum(), tot, ties)
            sh = num / tot
            o = np.argsort(-sh)
            cum = np.cumsum(sh[o])
            SEQ.append(dict(panel=nm, indeks="utama" if k == MAIN else "promotor", komponen=comp_nm,
                            n_rangkaian_menyumbang=int(anyc.sum()), n_pangsa_di_atas_1pct=int((sh > 0.01).sum()),
                            n_efektif_varians=1.0 / (sh ** 2).sum(), n_untuk_50pct=int(np.searchsorted(cum, 0.5) + 1),
                            n_untuk_90pct=int(np.searchsorted(cum, 0.9) + 1), pangsa_terbesar=sh[o[0]],
                            pangsa_rangkaian_sebelum_panel=sh[tq[sq_codes] < EN[c_[0]]].sum(),
                            lima_terbesar="; ".join(f"{SEQ_LABEL[s_]} {100 * sh[s_]:.1f}%" for s_ in o[:5]),
                            n_seri=ties))
SEQdf = pd.DataFrame(SEQ)
with pd.option_context("display.width", 320, "display.max_columns", 40, "display.max_colwidth", 200):
    log.info("(d) sequences carrying the within-unit variation net of wave effects and C00 x wave (share of sequence s "
             "= <z_s, Mz> / <Mz, Mz>; shares sum to one; pangsa_rangkaian_sebelum_panel = share from sequences that "
             "start before the panel's first enumeration, whose within-panel variation is decay only):\n" + SEQdf.round(3).to_string(index=False))
SEQdf.to_csv(OUT_TAB / "p56_rangkaian.csv", index=False)

# ── balance and G2 null distribution: one loop over 5,000 counterfactual catalogues ──────────────────────────
IDX = {"utama": MAIN, "promotor": "prom"}
SUBK = {a: CFG[k][0].sub(ROWS) for a, k in IDX.items()}
ST = {}
for nm, p in PN.items():
    r_, c_ = ROWS[p["loc"]], p["cols"]
    for a, k in IDX.items():
        z, zm = OBS[k][0][np.ix_(r_, c_)], OBS[k][1][np.ix_(r_, c_)]
        mM, mU = MU[k][0][np.ix_(r_, c_)], MU[k][1][np.ix_(r_, c_)]
        sd = dict(max=zm.std(ddof=1), ulang=(z - zm).std(ddof=1), total=z.std(ddof=1))
        mo = dict(max=resid(mM / sd["max"], p), ulang=resid(mU / sd["ulang"], p), total=resid((mM + mU) / sd["total"], p))
        ST[nm, a] = dict(sd=sd, mo=mo, z=z, zm=zm)


def bal_stat(xres: np.ndarray, p: dict) -> np.ndarray:
    """Per-unit slope over waves of a recentred residualised exposure vs the characteristics: correlations, joint R2."""
    r = xres.reshape(len(p["uid"]), len(p["cols"])) @ p["ycoef"]
    sd_ = r.std()
    if sd_ == 0:
        return np.full(p["Om"].shape[1] + 1, np.nan)
    r = (r - r.mean()) / sd_
    fit = p["OQ"] @ (p["OQ"].T @ r)
    return np.append(p["Om"].T @ r / len(r), (fit @ fit) / (r @ r))


def pieces(z: np.ndarray, zm: np.ndarray, nm: str, a: str) -> dict:
    """Recentred, standardised, residualised components for unit x wave matrices of one catalogue."""
    p, s = PN[nm], ST[nm, a]
    return {c: resid(v / s["sd"][c], p) - s["mo"][c] for c, v in (("max", zm), ("ulang", z - zm), ("total", z))}


BAL0 = {(nm, a): {c: bal_stat(v, PN[nm]) for c, v in pieces(ST[nm, a]["z"], ST[nm, a]["zm"], nm, a).items()}
        for nm in PN for a in IDX}
WF = {"utama": CFG[MAIN][1], "promotor": w_prom}
rng = np.random.default_rng(SEED_RI)
NULL2 = {key: [] for key in ST}
NULL1 = {key: [] for key in ST}
RBAL = {key: {c: [] for c in ("max", "ulang", "total")} for key in ST}
for b in range(NRI):
    t = draw(rng)
    for a in IDX:
        zb, zmb = SUBK[a].waves(WF[a](t))
        for nm, p in PN.items():
            Z_, ZM_ = zb[np.ix_(p["loc"], p["cols"])], zmb[np.ix_(p["loc"], p["cols"])]
            pc = pieces(Z_, ZM_, nm, a)
            A = np.column_stack([pc["max"], pc["ulang"]])
            NULL2[nm, a].append(np.linalg.lstsq(A, p["yt"], rcond=None)[0])       # y residual x COUNTERFACTUAL only
            NULL1[nm, a].append((pc["total"] @ p["yt"]) / (pc["total"] @ pc["total"]))
            for c in pc:
                RBAL[nm, a][c].append(bal_stat(pc[c], p))
    if (b + 1) % 250 == 0:
        log.info(f"  null and balance draws: {b + 1}/{NRI}")

G2, BAL = [], []
for (nm, a) in ST:
    p = PN[nm]
    n2, n1 = np.array(NULL2[nm, a]), np.array(NULL1[nm, a])
    for koef, sd_ in (("beta_max", n2[:, 0].std(ddof=1)), ("beta_ulang", n2[:, 1].std(ddof=1)), ("beta_total", n1.std(ddof=1))):
        G2.append(dict(panel=nm, indeks=a, koef=koef, sd_nol=sd_, mde_pp=2.8 * sd_, rata_y=p["ybar"],
                       mde_pct=100 * 2.8 * sd_ / p["ybar"], n_satuan=len(p["uid"]), n_gelombang=len(p["cols"]),
                       n_tarikan=NRI))
    for c in ("ulang", "max", "total"):
        R = np.array(RBAL[nm, a][c])
        v0 = BAL0[nm, a][c]
        for j, var in enumerate(p["balv"] + ["R2_gabungan"]):
            d = R[:, j]
            d = d[np.isfinite(d)]
            pv_ = (float((d >= v0[j] - 1e-15).mean()) if var == "R2_gabungan"
                   else float((np.abs(d - d.mean()) >= abs(v0[j] - d.mean()) - 1e-15).mean()))
            BAL.append(dict(panel=nm, indeks=a, komponen=c, variabel=var, statistik=v0[j], rata_tarikan=d.mean(),
                            sd_tarikan=d.std(ddof=1), p_ri=pv_, n_variabel=len(p["balv"]), n_tarikan=len(d)))
G2df, BALdf = pd.DataFrame(G2), pd.DataFrame(BAL)
with pd.option_context("display.width", 300, "display.max_columns", 40, "display.max_rows", 500):
    log.info("G2 power, D87 rule (observed y residual x counterfactual exposures only; MDE = 2.8 x SD null):\n"
             + G2df.round(4).to_string(index=False))
    log.info("balance, joint R2 of the exposure slope on pre-period characteristics (RI p = share of draws with R2 >= "
             "observed):\n" + BALdf[BALdf.variabel == "R2_gabungan"].round(4).to_string(index=False))
    log.info("balance per variable (correlation of the slope with the standardised characteristic; two-sided RI p):\n"
             + BALdf[BALdf.variabel != "R2_gabungan"].round(4).to_string(index=False))
G2df.to_csv(OUT_TAB / "p56_g2.csv", index=False)
BALdf.to_csv(OUT_TAB / "p56_keseimbangan.csv", index=False)

# ── binding identity: the promotor comparison reproduces p54 (D90, D90b) ─────────────────────────────────────
for nm in PANELS:
    ref = pd.read_csv(K.TAB / f"p54_g2{'' if nm == 'B11' else '_' + nm}.csv").set_index("koef")
    d_ = DESdf[(DESdf.panel == nm) & (DESdf.sel == "prom")].iloc[0]
    g_ = G2df[(G2df.panel == nm) & (G2df.indeks == "promotor")].set_index("koef")
    e1 = max(abs(d_.pangsa_zulang_pos - ref.pangsa_zulang_pos.iloc[0]), abs(d_.pangsa_indeks_zulang - ref.pangsa_indeks_zulang.iloc[0]))
    cek(f"C1 {nm} promotor exposure descriptives = p54 (share z_ulang > 0, share of index; max |diff|); units and mean y equal",
        f"{e1:.2e}", e1 < 1e-9 and int(ref.n_satuan.iloc[0]) == int(d_.n_satuan) and abs(ref.rata_y.iloc[0] - PN[nm]["ybar"]) < 1e-9)
    if not SMOKE:
        e2 = abs(d_.kor_xmax_xulang - ref.kor_xmax_xulang.iloc[0])
        e3 = max(abs(g_.sd_nol[c] / ref.sd_nol[c] - 1) for c in ("beta_max", "beta_ulang"))
        cek(f"C2 {nm} promotor corr(x_max, x_ulang) and SD of the null (beta_max, beta_ulang) = p54 (abs diff; max relative diff)",
            f"{e2:.2e}; {e3:.2e}", e2 < 1e-9 and e3 < 1e-6)
pd.DataFrame(CEK).to_csv(OUT_TAB / "p56_cek.csv", index=False)
for f in [pq_path] + [OUT_TAB / f"p56_{x}.csv" for x in ("deskripsi", "rangkaian", "keseimbangan", "g2", "cek")]:
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done")
