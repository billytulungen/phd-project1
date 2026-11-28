"""
p46_d87_daya.py  (v2_fable; deviation D87, logged in quality_reports/log_deviasi_v3.md before this code; gate G2)
---------------
Power of candidate PAP v5 outcomes from the null distribution of counterfactual catalogues ONLY.

For every candidate outcome y and specification s:
    b_s(y; b) = coefficient of the TWFE regression of observed y on x_b = (z_b - mu) / sd_s,   b = 1..NRI,
where z_b is the report exposure index (D80; promotor index) computed from counterfactual catalogue b, mu is the mean
over NMU counterfactual catalogues and sd_s is the SD of the observed index in the estimation sample (D83 rule).
SD_null = SD over b of b_s; MDE (80% power, two-sided 5%) = 2.8 x SD_null; also relative to the mean and SD of y.

FORBIDDEN (D87): any coefficient, correlation, plot or statistic pairing the OBSERVED exposure (z or z - mu) with a
new outcome. In this script the observed index is used only (a) for the scale sd_s, (b) for the outcome-free exposure
files 4. cleandata/p46_*.parquet, and (c) for the identity check against p41 on the B11 PODES panel (D83 outcome,
already seen). The residualised outcomes are multiplied only by counterfactual exposures (function `null_draw`).

Index (D80): z_it = sum_{t'} exp(-theta (t - t')) sum_k M_k / r_ik^2 1{epicentral distance <= 100 km}, monthly
blocks back from the target date (theta = ln2/72, 180 blocks), hypocentral r, ComCat M >= 5, quakes since 2000-01-01.
Counterfactual catalogues: Gardner-Knopoff sequence start dates permuted within Slab2 zone (p41 `draw`, reused).
Seeds: mu 20261210 (NMU = 2,000 draws); null distribution 20261212 (NRI = 5,000 draws) -- the D83 seeds and draws.

Target dates (design choices logged in D87 before running):
  Susenas  1 March of year t (2015-2024); 2012-2014 (one-year files, quarter not identifiable): mean of the index on
           1 March, 1 June, 1 September, 1 December. 2025 excluded: the catalogue ends at the 2024 PODES enumeration
           start (2 May 2024), so the March 2025 index would miss the most heavily weighted months.
  ACLED    1 January of year t, 2015-2024 (2025 has 9 months only); the whole outcome year lies after the date.
  SNPK     1 January of year t, 1998-2014 (index from 2000 is zero for every unit and draw up to 1 Jan 2000).
Specifications: unit (or kecamatan) + year fixed effects, unweighted, unbalanced panel (exact FWL); Susenas without C
(all linked KRB units) and with C x year (C = k05, k08, log_pop, urban; units with complete C and the 10 other 2005
characteristics, the p41 definition); all years vs without 2020-2022. SNPK and ACLED are never combined.
Kecamatan level: exposure = mean of the index over kernel (KRB) units in the kecamatan; outcome = kecamatan panel.

Input : 1. dofiles/p41_kausal_bersyarat.py (source, read only; set-up and functions reused);
        4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p04_ide3_krb_B{05,11}.dta,
        d24_kovariat2005_v3.dta, d10_panel_paparan_v3_vi.dta, s01_susenas_satuan_tahun.parquet,
        k01_{acled,snpk}_{satuan,kecamatan}_tahun.parquet, k01_satuan_wilayah.parquet, p40_mu_B11.parquet}
Output: 5. output/tables/p46_d87_mde.csv; 4. cleandata/p46_paparan_satuan.parquet, p46_paparan_kecamatan.parquet
        (no outcome); quality_reports/p46_d87_daya.md; 2. log/p46_d87_daya.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I p46_d87_daya.py   (smoke test: P46_NMU=20 P46_NRI=30)
"""
import ast
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p46_d87_daya")
NMU = int(os.environ.get("P46_NMU", "2000"))
NRI = int(os.environ.get("P46_NRI", "5000"))
FULL = (NMU == 2000 and NRI == 5000)
SEED_MU, SEED_RI = 20261210, 20261212
MDE_K = 2.8                                            # (1.96 + 0.84)
T0 = pd.Timestamp("1990-01-01")
SUS_VARS = ["lexp", "food_share", "bs_any", "bs_pkh", "bs_bpnt", "bs_kks", "rumah_milik", "atap_rapuh",
            "lantai_tanah", "korban_any", "kerja_share", "tani_share", "migran_kab_share"]
ACLED_FAM = ["a_komunal", "a2_kerusuhan", "b_kekerasan", "c_protes"]
SNPK_FAM = ["a_komunal", "b_konflik"]
DROP_COVID = {2020, 2021, 2022}
log.info(f"seeds: mu {SEED_MU}, null {SEED_RI}; draws mu {NMU}, null {NRI}; full run {FULL}")


# ── reuse the frozen p41 set-up and functions (as in p43) ─────────────────────────────────────────────────────
def reuse(path: Path, stop_marker: str, extra_funcs: tuple) -> dict:
    src = path.read_text()
    tree = ast.parse(src)
    body = []
    for node in tree.body:
        seg = ast.get_source_segment(src, node) or ""
        if seg.startswith(stop_marker):
            break
        if isinstance(node, ast.Expr) and isinstance(getattr(node, "value", None), ast.Constant):
            continue
        if isinstance(node, ast.Assign) and seg.startswith("log = K.get_log"):
            continue
        body.append(node)
    body += [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in extra_funcs and n not in body]
    ns = {"__file__": str(path), "__name__": f"reused_{path.stem}", "log": log}
    exec(compile(ast.Module(body=body, type_ignores=[]), str(path), "exec"), ns)
    return ns


P41 = reuse(HERE / "p41_kausal_bersyarat.py", "G0, B0 = expo(tq)", ("part",))
Z, tq, seq, mag, depth = P41["Z"], P41["tq"], P41["seq"], P41["mag"], P41["depth"]
EN, WAVES = P41["EN"], P41["WAVES"]
BLEN, MBLK, THETA, T_MULAI = P41["BLEN"], P41["MBLK"], P41["THETA"], P41["T_MULAI"]
draw, demean, part, ctrlQ = P41["draw"], P41["demean"], P41["part"], P41["ctrlQ"]
CVARS, OTHER = P41["CVARS"], P41["OTHER"]
X = P41["X"]                                           # d24 2005 characteristics + k05, k08 (all uids)
B11_uid, B11_Y, B11_cols, B11_rows = P41["uid"], P41["Y"], P41["cols"], P41["rows"]
assert len(B11_uid) == 17333
UID = Z["uid"]
NU = len(UID)
log.info(f"kernel units (KRB) {NU:,}; quakes {len(tq):,}; sequences {len(np.unique(seq)):,}; "
         f"catalogue ends {T0 + pd.Timedelta(days=float(tq.max())):%Y-%m-%d}")

# ── promotor kernel for all 46,882 kernel units (p41 formula) ────────────────────────────────────────────────
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"]), np.radians(Z["ulon"])
ii_, jj_, vv_ = [], [], []
for i0 in range(0, NU, 2000):
    sl = slice(i0, min(i0 + 2000, NU))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    a, b = np.nonzero(d <= 100.0)
    ii_.append(a + i0), jj_.append(b), vv_.append(mag[b] / (d[a, b] ** 2 + depth[b] ** 2))
KM = sparse.csr_matrix((np.concatenate(vv_), (np.concatenate(ii_), np.concatenate(jj_))), shape=(NU, len(tq)))
del h, d
assert abs(KM[B11_rows] - P41["KM"]).max() < 1e-15, "kernel differs from p41"
log.info(f"kernel pairs within 100 km {KM.nnz:,}; B11 rows identical to p41 kernel")


# ── target dates ─────────────────────────────────────────────────────────────────────────────────────────────
def days(s: str) -> float:
    return float((pd.Timestamp(s) - T0).days)


RAW, COLS = [], []                                     # raw dates; exposure columns = averages of raw dates
def add_col(label: str, dates: list) -> None:          # noqa: E302
    idx = []
    for s in dates:
        if s not in RAW:
            RAW.append(s)
        idx.append(RAW.index(s))
    COLS.append((label, idx))


for y in (2012, 2013, 2014):
    add_col(f"sus_{y}", [f"{y}-03-01", f"{y}-06-01", f"{y}-09-01", f"{y}-12-01"])
for y in range(2015, 2025):
    add_col(f"sus_{y}", [f"{y}-03-01"])
for y in range(2015, 2025):
    add_col(f"acled_{y}", [f"{y}-01-01"])
for y in range(1998, 2015):
    add_col(f"snpk_{y}", [f"{y}-01-01"])
for c, w in enumerate(WAVES):                          # PODES enumeration starts (identity check only)
    add_col(f"podes_{w}", [str((T0 + pd.Timedelta(days=float(EN[c]))).date())])
assert all(days(str((T0 + pd.Timedelta(days=float(EN[c]))).date())) == EN[c] for c in range(len(WAVES)))
DR = np.array([days(s) for s in RAW])
assert DR.max() <= EN.max(), "a target date lies beyond the catalogue end (2024 PODES enumeration start)"
CMB = np.zeros((len(RAW), len(COLS)))
for j, (_, idx) in enumerate(COLS):
    CMB[idx, j] = 1.0 / len(idx)
CI = {lab: j for j, (lab, _) in enumerate(COLS)}
log.info(f"raw target dates {len(RAW)}; exposure columns {len(COLS)}; last raw date {max(RAW)}")


def expo(t: np.ndarray) -> np.ndarray:
    """Units x exposure columns for catalogue dates t (p41 weights() evaluated at arbitrary target dates)."""
    dd = DR[None, :] - t[:, None]
    a = np.floor(dd / BLEN)
    ok = (dd > 0) & (a <= MBLK) & (t[:, None] >= T_MULAI)
    W = np.where(ok, np.exp(-THETA * np.where(ok, a, 0.0)), 0.0)
    return np.asarray(KM @ (W @ CMB))


# ── unit maps ────────────────────────────────────────────────────────────────────────────────────────────────
IDM = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id", "kabn"]).drop_duplicates("uid")
assert IDM.unit_id.is_unique
U2ROW = pd.Series(np.arange(NU), index=UID)
IDM["row"] = IDM.uid.map(U2ROW)
UNIT2ROW = IDM.dropna(subset=["row"]).set_index("unit_id").row.astype(int)
assert len(UNIT2ROW) == NU, (len(UNIT2ROW), NU)
WIL = pd.read_parquet(K.CLEAN / "k01_satuan_wilayah.parquet")
WIL["row"] = WIL.unit_id.map(UNIT2ROW)
WK = WIL.dropna(subset=["row"]).copy()
WK["row"] = WK.row.astype(int)
log.info(f"kernel units in k01_satuan_wilayah {len(WK):,} of {NU:,}; with ACLED polygon {int(WK.acled_poligon.sum()):,}; "
         f"with HDX adm3 {int(WK.adm3_hdx.notna().sum()):,}")
assert len(WK) == NU

# C availability (p41 definition: C and the 10 other 2005 characteristics complete)
Xk = X.reindex(UID)
C_OK = Xk[CVARS + OTHER].notna().all(axis=1).to_numpy()
CU = Xk[CVARS].to_numpy(float)
B11_SET = set(B11_uid.tolist())
IN_B11 = np.isin(UID, B11_uid)
log.info(f"kernel units with complete C (p41 definition) {C_OK.sum():,}; of which in B11 (17,333) {int((C_OK & IN_B11).sum()):,}")

# kecamatan aggregation (mean over kernel units)
def agg_matrix(codes: pd.Series) -> tuple:              # noqa: E302
    ok = codes.notna().to_numpy()
    cats = pd.Index(np.sort(codes[ok].unique()))
    r = cats.get_indexer(codes[ok])
    M = sparse.csr_matrix((np.ones(ok.sum()), (r, WK.row.to_numpy()[ok])), shape=(len(cats), NU))
    n = np.asarray(M.sum(1)).ravel()
    return sparse.diags(1.0 / n) @ M, cats, n


AGG_SNPK, KEC_SNPK, NKS = agg_matrix(WK.kec2011)
AGG_ACLED, KEC_ACLED, NKA = agg_matrix(WK.adm3_hdx)
log.info(f"kecamatan with >= 1 kernel unit: SNPK kec2011 {len(KEC_SNPK):,} (median units {np.median(NKS):.0f}); "
         f"ACLED adm3 HDX {len(KEC_ACLED):,} (median units {np.median(NKA):.0f})")

# ── observed index and mu ────────────────────────────────────────────────────────────────────────────────────
t0 = time.time()
E0 = expo(tq)
G0_p41 = P41["expo"](tq)[0]
dif = np.abs(E0[B11_rows][:, [CI[f"podes_{w}"] for w in WAVES]] - G0_p41).max()
log.info(f"CHECK (i): index at PODES enumeration starts vs p41 G0 (B11 rows): max |diff| {dif:.2e}")
assert dif < 1e-12
rng = np.random.default_rng(SEED_MU)
MU = np.zeros_like(E0)
for bb in range(NMU):
    MU += expo(draw(rng))
    if (bb + 1) % 500 == 0:
        log.info(f"  mu: {bb + 1}/{NMU}")
MU /= NMU
log.info(f"mu from {NMU} draws in {time.time() - t0:.0f} s")
if FULL:
    ref = pd.read_parquet(K.CLEAN / "p40_mu_B11.parquet")
    rr = U2ROW.reindex(ref.uid).to_numpy()
    cc = np.array([CI[f"podes_{w}"] for w in ref.wave])
    dz, dm = np.abs(E0[rr, cc] - ref.z.to_numpy()).max(), np.abs(MU[rr, cc] - ref.mu.to_numpy()).max()
    log.info(f"CHECK (iii): z and mu at PODES dates vs p40_mu_B11.parquet (B11, 2,000 draws, seed 20261210): "
             f"max |diff| z {dz:.2e}, mu {dm:.2e}")

# outcome-free exposure files (numeric uid only; kecamatan codes are BPS kecamatan codes)
lab_new = [lab for lab, _ in COLS if not lab.startswith("podes_")]
jn = [CI[l] for l in lab_new]
pd.DataFrame({"uid": np.repeat(UID, len(jn)).astype("int32"), "kolom": np.tile(lab_new, NU),
              "z": E0[:, jn].ravel(), "mu": MU[:, jn].ravel()}).to_parquet(K.CLEAN / "p46_paparan_satuan.parquet",
                                                                          index=False)
kk = []
for nm, A, cats, pre in (("snpk_kec2011", AGG_SNPK, KEC_SNPK, "snpk_"), ("acled_adm3", AGG_ACLED, KEC_ACLED, "acled_")):
    j = [CI[l] for l in lab_new if l.startswith(pre)]
    zk, mk = (A @ E0)[:, j], (A @ MU)[:, j]
    kk.append(pd.DataFrame({"tingkat": nm, "kecamatan": np.repeat(cats.to_numpy(), len(j)),
                            "kolom": np.tile([lab_new[jn.index(x)] for x in j], len(cats)),
                            "z": zk.ravel(), "mu": mk.ravel()}))
pd.concat(kk).to_parquet(K.CLEAN / "p46_paparan_kecamatan.parquet", index=False)
log.info("wrote 4. cleandata/p46_paparan_satuan.parquet and p46_paparan_kecamatan.parquet (no outcome)")


# ── exact FWL for unbalanced two-way FE (+ C x year) ─────────────────────────────────────────────────────────
class Group:
    """One estimation sample: obs (level row, exposure column, unit code, year code), controls, outcomes."""

    def __init__(self, key, level, rows, cols, ucode, years, Cobs, Y, meta):
        # drop singleton units (no within variation; they do not affect the FE estimator)
        cnt0 = pd.Series(ucode).map(pd.Series(ucode).value_counts()).to_numpy()
        k = cnt0 >= 2
        rows, cols, ucode, years, Y = rows[k], cols[k], ucode[k], years[k], Y[k]
        Cobs = None if Cobs is None else Cobs[k]
        self.key, self.level, self.rows, self.cols, self.meta = key, level, rows, cols, meta
        self.u = pd.factorize(ucode)[0]
        ylev = np.sort(np.unique(years))
        self.t = np.searchsorted(ylev, years)
        self.years, self.T, self.n = ylev, len(ylev), len(rows)
        self.nu = self.u.max() + 1
        self.cnt = np.bincount(self.u)
        self.C = Cobs
        cols_D = [(self.t == s).astype(float) for s in range(1, self.T)]
        if Cobs is not None:
            for c in range(Cobs.shape[1]):
                cols_D += [Cobs[:, c] * (self.t == s) for s in range(1, self.T)]
        D = np.column_stack(cols_D)
        Dt = self.mu_(D)
        self.Ainv = np.linalg.pinv(Dt.T @ Dt)
        Yt = self.mu_(Y)
        self.Yt = Yt - Dt @ (self.Ainv @ (Dt.T @ Yt))      # residualised outcomes (never paired with observed x)
        self.Ystat = Y
        del D, Dt
        self.out = []
        self.ee = []

    def mu_(self, v: np.ndarray) -> np.ndarray:
        if v.ndim == 1:
            return v - (np.bincount(self.u, v, self.nu) / self.cnt)[self.u]
        return np.column_stack([self.mu_(v[:, j]) for j in range(v.shape[1])])

    def denom(self, x: np.ndarray) -> float:
        xt = self.mu_(x)
        g = [np.bincount(self.t, xt, self.T)[1:]]
        if self.C is not None:
            g += [np.bincount(self.t, self.C[:, c] * xt, self.T)[1:] for c in range(self.C.shape[1])]
        g = np.concatenate(g)
        return xt @ xt - g @ self.Ainv @ g


def null_draw(G: Group, Dlev: np.ndarray) -> None:
    """Coefficients of the residualised outcomes on one COUNTERFACTUAL recentred exposure (z_b - mu) / sd."""
    x = Dlev[G.rows, G.cols] / G.sd
    e = G.denom(x)
    G.out.append((x @ G.Yt) / e)
    G.ee.append(e)


# ── build the groups ─────────────────────────────────────────────────────────────────────────────────────────
GROUPS = {}
SPECS = []                                             # rows of the output table (spec -> group, outcome column)
LINK = {}


def register(spec_meta: dict, level: str, rows, cols, ucode, years, Cobs, y: np.ndarray) -> None:
    key = (level, spec_meta["kontrol"], hash(rows.tobytes()), hash(cols.tobytes()))
    SPECS.append(dict(spec_meta, _key=key, _y=y, _rows=rows, _cols=cols, _ucode=ucode, _years=years, _C=Cobs))


# Susenas
S = pd.read_parquet(K.CLEAN / "s01_susenas_satuan_tahun.parquet", columns=["unit_id", "year"] + SUS_VARS)
LINK["susenas_satuan_s01"] = S.unit_id.nunique()
S = S[S.year <= 2024]                                  # 2025 excluded (catalogue ends 2 May 2024)
S["row"] = S.unit_id.map(UNIT2ROW)
LINK["susenas_satuan_kernel"] = S.loc[S.row.notna(), "unit_id"].nunique()
LINK["susenas_satuan_tahun_kernel"] = int(S.row.notna().sum())
S = S[S.row.notna()].copy()
S["row"] = S.row.astype(int)
S["c_ok"] = C_OK[S.row]
S["b11"] = IN_B11[S.row]
LINK["susenas_satuan_kernel_C"] = S.loc[S.c_ok, "unit_id"].nunique()
LINK["susenas_satuan_B11_17333"] = S.loc[S.b11, "unit_id"].nunique()
LINK["susenas_satuan_B11_17333_ge2tahun"] = int((S[S.b11].groupby("unit_id").size() >= 2).sum())
log.info("Susenas links: " + "; ".join(f"{k} {v:,}" for k, v in LINK.items()))
for v in SUS_VARS:
    for var in ("semua", "tanpa_2020_2022"):
        for ctrl in ("N", "N_C"):
            m = S[v].notna() & (S.year.isin(range(2012, 2025)))
            if var != "semua":
                m &= ~S.year.isin(DROP_COVID)
            if ctrl == "N_C":
                m &= S.c_ok
            d = S[m]
            if d.empty:
                continue
            rows = d.row.to_numpy()
            cols = np.array([CI[f"sus_{y}"] for y in d.year])
            register(dict(sumber="susenas", tingkat="satuan", luaran=v, bentuk="nilai", tahun=var, kontrol=ctrl),
                     "unit", rows, cols, d.unit_id.to_numpy(), d.year.to_numpy(),
                     CU[rows] if ctrl == "N_C" else None, d[v].to_numpy(float))


def conflict(src: str, level: str, fams: list, path: str, idcol: str, years: range, variants: tuple) -> None:
    D = pd.read_parquet(K.CLEAN / path, columns=[idcol, "tahun", "cakupan"] + fams)
    D = D[D.tahun.isin(years) & (D.cakupan == 1)]
    if level == "unit":
        D["row"] = D[idcol].map(UNIT2ROW)
        if src == "acled":
            D = D[D[idcol].map(WIL.set_index("unit_id").acled_poligon).fillna(False).astype(bool)]
    else:
        cats = KEC_SNPK if src == "snpk" else KEC_ACLED
        D["row"] = pd.Series(np.arange(len(cats)), index=cats).reindex(D[idcol]).to_numpy()
    LINK[f"{src}_{level}_unit_dalam_cakupan"] = D[idcol].nunique()
    D = D[D.row.notna()].copy()
    D["row"] = D.row.astype(int)
    LINK[f"{src}_{level}_unit_kernel"] = D[idcol].nunique()
    LINK[f"{src}_{level}_unit_tahun_kernel"] = len(D)
    if level == "unit":
        LINK[f"{src}_{level}_unit_B11"] = int(IN_B11[D.row.unique()].sum())
    for var in variants:
        d = D if var == "semua" else D[~D.tahun.isin(DROP_COVID)]
        rows = d.row.to_numpy()
        cols = np.array([CI[f"{src}_{y}"] for y in d.tahun])
        for f in fams:
            assert d[f].notna().all()
            for bentuk, y in (("biner_x100", 100.0 * (d[f].to_numpy() >= 1)), ("log1p", np.log1p(d[f].to_numpy()))):
                register(dict(sumber=src, tingkat="satuan" if level == "unit" else "kecamatan", luaran=f, bentuk=bentuk,
                              tahun=var, kontrol="N"), level + "_" + src, rows, cols, d[idcol].to_numpy(),
                         d.tahun.to_numpy(), None, y)


conflict("acled", "unit", ACLED_FAM, "k01_acled_satuan_tahun.parquet", "unit_id", range(2015, 2025),
         ("semua", "tanpa_2020_2022"))
conflict("acled", "kec", ACLED_FAM, "k01_acled_kecamatan_tahun.parquet", "adm3_pcode", range(2015, 2025),
         ("semua", "tanpa_2020_2022"))
conflict("snpk", "unit", SNPK_FAM, "k01_snpk_satuan_tahun.parquet", "unit_id", range(1998, 2015), ("semua",))
conflict("snpk", "kec", SNPK_FAM, "k01_snpk_kecamatan_tahun.parquet", "kec2011", range(1998, 2015), ("semua",))
log.info("links: " + "; ".join(f"{k} {v:,}" for k, v in LINK.items()))

# group specs with identical samples (outcomes stacked as columns)
for sp in SPECS:
    k = sp["_key"]
    GROUPS.setdefault(k, []).append(sp)
GL = []
for k, sps in GROUPS.items():
    s0 = sps[0]
    lvl = k[0]
    Y = np.column_stack([s["_y"] for s in sps])
    G = Group(k, lvl, s0["_rows"], s0["_cols"], s0["_ucode"], s0["_years"], s0["_C"], Y, sps)
    if lvl == "kec_snpk":
        Ez = AGG_SNPK @ E0
    elif lvl == "kec_acled":
        Ez = AGG_ACLED @ E0
    else:
        Ez = E0
    G.sd = Ez[G.rows, G.cols].std(ddof=1)            # SD of the observed index in the estimation sample (scale only)
    for s in sps:
        s["_G"], s["_j"] = G, sps.index(s)
    GL.append(G)
log.info(f"specifications {len(SPECS)}; distinct samples {len(GL)}; obs per sample "
         f"{min(g.n for g in GL):,}-{max(g.n for g in GL):,}")

# identity check (ii): p41 statistic for B11_N_C (PODES D83 outcome) vs this script's FWL on the same panel
nb, nw = len(B11_uid), len(B11_cols)
pod_cols = np.array([CI[f"podes_{WAVES[c]}"] for c in B11_cols])
GB = Group(("check",), "unit", np.repeat(B11_rows, nw), np.tile(pod_cols, nb), np.repeat(B11_uid, nw),
           np.tile(np.array([WAVES[c] for c in B11_cols]), nb), np.repeat(P41["Xu"][CVARS].to_numpy(float), nw, axis=0),
           B11_Y.ravel()[:, None], [dict(sumber="podes_D83_rujukan", tingkat="satuan", luaran="konflik_massal_B11",
                                         bentuk="biner_x100", tahun="semua", kontrol="N_C")])
G0b = E0[B11_rows][:, pod_cols]
GB.sd = G0b.std(ddof=1)
Qc = ctrlQ(nw, "N")
yt41 = part(demean(B11_Y, "N").ravel(), Qc)
mo41 = part(demean(MU[B11_rows][:, pod_cols] / GB.sd, "N").ravel(), Qc)
GL.append(GB)
GB.meta[0].update(_G=GB, _j=0, _y=B11_Y.ravel())
SPECS.append(GB.meta[0])

# ── null distribution ────────────────────────────────────────────────────────────────────────────────────────
t0 = time.time()
rng = np.random.default_rng(SEED_RI)
chk = []
for bb in range(NRI):
    Db = expo(draw(rng)) - MU
    Dk = {"kec_snpk": AGG_SNPK @ Db, "kec_acled": AGG_ACLED @ Db}
    for G in GL:
        null_draw(G, Dk.get(G.level, Db))
    if bb < 20:
        x41 = part(demean(Db[B11_rows][:, pod_cols] / GB.sd + MU[B11_rows][:, pod_cols] / GB.sd, "N").ravel(), Qc) - mo41
        chk.append(abs((x41 @ yt41) / (x41 @ x41) - GB.out[-1][0]))
    if bb == 19:
        log.info(f"CHECK (ii): p41 stat() vs this FWL, B11_N_C, first 20 draws: max |diff| {max(chk):.2e}")
        assert max(chk) < 1e-9
    if (bb + 1) % 250 == 0 or bb == 9:
        el = time.time() - t0
        log.info(f"  null: {bb + 1}/{NRI} draws ({el:.0f} s; est. total {el / (bb + 1) * NRI / 60:.1f} min)")

# ── table ────────────────────────────────────────────────────────────────────────────────────────────────────
OUT = []
for sp in SPECS:
    G, j = sp["_G"], sp["_j"]
    R = np.array([o[j] for o in G.out])
    y = G.Ystat[:, j]
    sd0 = R.std(ddof=1)
    mde = MDE_K * sd0
    OUT.append(dict(sumber=sp["sumber"], tingkat=sp["tingkat"], luaran=sp["luaran"], bentuk=sp["bentuk"],
                    tahun=sp["tahun"], kontrol=sp["kontrol"], n_unit=int(G.nu), n_unit_tahun=int(G.n),
                    tahun_dipakai=",".join(str(v) for v in G.years), rata_y=y.mean(), sd_y=y.std(ddof=1),
                    sd_paparan_teramati=G.sd, rata_nol=R.mean(), sd_nol=sd0, mde=mde,
                    mde_per_rata=mde / y.mean() if y.mean() != 0 else np.nan, mde_per_sd=mde / y.std(ddof=1),
                    sd_x_sisa_tandingan=float(np.sqrt(np.mean(G.ee) / G.n)), n_tarikan=len(R)))
T = pd.DataFrame(OUT)
T.to_csv(K.TAB / "p46_d87_mde.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 200):
    log.info("MDE table:\n" + T.drop(columns=["tahun_dipakai"]).round(4).to_string(index=False))
log.info(f"wrote {K.TAB / 'p46_d87_mde.csv'} ({len(T)} rows)")

# ── markdown summary ─────────────────────────────────────────────────────────────────────────────────────────
def f(x, d=3):                                           # noqa: E302
    return "" if pd.isna(x) else f"{x:,.{d}f}"


L = [f"# p46 D87: daya uji luaran kandidat PAP v5 dari sebaran nol katalog tandingan (G2)", "",
     f"Dibangun {time.strftime('%Y-%m-%d %H:%M')} oleh `1. dofiles/p46_d87_daya.py` (log `2. log/p46_d87_daya.log`; "
     f"deviasi D87). Tarikan μ {NMU:,} (seed {SEED_MU}), sebaran nol {NRI:,} (seed {SEED_RI}); run penuh: {FULL}.",
     "",
     "Tidak ada statistik yang memasangkan paparan teramati dengan luaran baru. Setiap koefisien di bawah adalah "
     "koefisien luaran teramati pada paparan TANDINGAN terekentering (z_b − μ) per SD indeks teramati di sampel "
     "estimasi; SD nol = SD koefisien itu antartarikan; MDE = 2,8 × SD nol (daya 80%, uji dua sisi 5%). Biner dalam "
     "poin persen (×100). Susenas dalam satuan aslinya (pangsa 0–1; lexp log rupiah).", "",
     "## Tautan", "", "| butir | n |", "|---|---|"]
L += [f"| {k} | {v:,} |" for k, v in LINK.items()]
L += ["", "## Tabel MDE", "",
      "| sumber | tingkat | luaran | bentuk | tahun | kontrol | n satuan | n satuan-tahun | rata-rata | SD | SD nol | MDE | MDE/rata | MDE/SD |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in T.itertuples():
    L.append(f"| {r.sumber} | {r.tingkat} | {r.luaran} | {r.bentuk} | {r.tahun} | {r.kontrol} | {r.n_unit:,} | "
             f"{r.n_unit_tahun:,} | {f(r.rata_y, 4)} | {f(r.sd_y, 4)} | {f(r.sd_nol, 4)} | {f(r.mde, 4)} | "
             f"{f(r.mde_per_rata, 3)} | {f(r.mde_per_sd, 3)} |")
(K.QR / "p46_d87_daya.md").write_text("\n".join(L) + "\n")
log.info(f"wrote {K.QR / 'p46_d87_daya.md'}")
log.info("# done")
