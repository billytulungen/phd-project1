"""
p47_pap5_estimasi.py  (v2_fable; gate G4: estimation exactly as quality_reports/PAP_v5.md, frozen 2026-11-22 08:22)
--------------------
Implements PAP v5 sections 2-8: K0 (SNPK kecamatan a_komunal, primary, tested alone), families K, M1, M2, M3, V,
the distributed lag with placebo F (section 4.2), randomization inference (5,000 counterfactual catalogues, seed
20261212; mu from 2,000 catalogues, seed 20261210), conditional RI, balance (section 4.4, printed BEFORE any
coefficient), Westfall-Young step-down max-|t| within each family on the same draws, the locked sensitivities of
section 7 (all of them, nothing else), the Allen et al. (2012) sibling index for K0, lexp and bs_any, and the reading
rules and labels of section 6, computed and printed automatically.

Frozen code reused through reuse() (source parsed, set-up statements and named definitions executed; the frozen files
are not modified and their logs are not touched):
  p41_kausal_bersyarat.py : catalogue, kernel for B11, draw(), cl_se(), inv_ci(), part(), constants, C and the 2005
                            characteristics (X), the D83 PODES panel (reference row only);
  p42_daya_validasi.py    : ipe() (Allen et al. 2012 intensity, used for the sibling kernel exactly as in p43);
  p46_d87_daya.py         : agg_matrix() (kecamatan means over kernel units), Group and null_draw() (cross-check of
                            this script's FWL on the first draws of K0).
The kernel for all 46,882 kernel (KRB) units is rebuilt with the p41/p46 formula and checked against p41 (B11 rows),
and the exposure at every new date is checked against p46_paparan_*.parquet.

Identity checks (section 8; the script stops when one fails):
  (i)   z and mu at the PODES enumeration starts = p40_mu_B11.parquet (z always; mu in the full run);
  (ii)  the D83 reference row (B11_N_C, PODES outcome already seen) reproduces p41_estimasi.csv (b and SE always;
        p RI, RI set, conditional p and set in the full run) and the joint balance R2 of p41_keseimbangan.csv;
  (iii) z and mu at the Susenas, ACLED and SNPK dates = p46_paparan_satuan.parquet and p46_paparan_kecamatan.parquet
        (z always; mu in the full run); Allen index and its mu at the PODES dates = p43_indeks_varian_B11.parquet;
  (iv)  sample sizes of every specification that also appears in D87 equal p46_d87_mde.csv (always) and the SD of
        the null distribution equals D87 (full run);
  (v)   L0 + L1 + L2 + Sisa = the index at every target date; this FWL = p46 Group/null_draw on the first draws.

Implementation choices where PAP v5 is silent (chosen from the PAP text and D83, not from results):
  1. Annual windows of section 4.2 are calendar windows: L0 = [T - 1 year, T), L1 = [T - 2y, T - 1y),
     L2 = [T - 3y, T - 2y), Sisa = older quakes still inside the index window (180 monthly blocks, quakes since 2000).
     The pre-date components are the exact decomposition of the index at the target date T (weights of the index
     relative to T, so they sum to z). The post-date components (C0, F) are the quakes in their window weighted with
     the index decay relative to the END of their window, which is how D83 built F1 (the new component of the next
     wave weighted at that wave's date). Hence C0(t) = L0 at 1 Jan t+1 and F(t) = L0 at 1 Jan t+2 for conflict;
     Susenas F(t) = L0 at 1 March t+1 (2015-2023) and L0 at 1 December t+1 (2012-2014). Each component is divided by
     the SD of the observed component in the distributed-lag estimation sample (D83 rule) and recentred with its
     own mu (same 2,000 draws).
  2. Distributed-lag years: the last year of each source is dropped exactly as listed in section 4.2 (SNPK 2014,
     ACLED 2024, Susenas 2024). The catalogue ends 30 April 2024, so F for ACLED 2023 (quakes in 2024) is observed
     for January-April only; it is kept as the PAP lists only 2024 and this is reported as an issue. No other year
     is dropped.
  3. RI p for static coefficients: share of draws with |b_b| >= |b| (p41 rule); for distributed-lag coefficients and
     balance correlations the distribution is centred on its mean (p41 rule); joint balance R2: share of draws with
     R2_b >= R2. Test inversion under a constant effect uses p41 inv_ci() with the statistic pair (b, c) of p41
     (c = coefficient of the observed index level on the draw). The grid is outcome specific (b +- 12 SD of the null
     distribution, 1,201 points), because the D83 grid (-3 to 2) is in PODES percentage points; sets that touch a
     grid edge are flagged. The D83 reference row uses the D83 grid.
  4. Westfall-Young step-down max-|t|: t_j = b_j / SD_null(b_j) for observed and for every draw (the same 5,000
     catalogues for all outcomes of a family), so the marginal step reproduces the raw RI p of each outcome.
     Families: K = K1-K6, M1 = lexp, kerja_share, tani_share, food_share; M2 = bs_any, bs_pkh, bs_kks, bs_bpnt;
     M3 = migran_kab_share; V = V1, V2, V3 (lantai_tanah, atap_rapuh, rumah_milik). Main columns only.
  5. Balance (section 4.4): per-unit (per-kecamatan) OLS slope over its own years of the exposure recentred and
     residualised on the design's fixed effects (and C), standardised, regressed on the ten 2005 characteristics
     (standardised); joint R2 and RI p (p41 balance() generalised to unbalanced panels). Kecamatan characteristics are
     means over the kecamatan's kernel units with non-missing values; kecamatan without a value are left out of the
     balance regression (missing is not zero). Computed for every main-column design and for the D83 reference.
     The V1/V2 cross-section has no slope; balance and conditional RI are not defined for it and are reported as NA.
  6. Conditional RI (section 4.3): imbalance vector = correlation of the per-unit slope of the recentred exposure
     (not residualised) with k05, k08, log_pop (p41 imbalance()); for kecamatan the kecamatan means of those three
     over kernel units with values. 10% of draws closest in Mahalanobis distance. Main-column static designs only.
  7. Samples: K0/K1 = SNPK kecamatan-years in coverage (cakupan = 1), 1998-2014; K2-K5 = ACLED kecamatan-years
     2015-2024; kecamatan observed once are dropped (p46 rule). Susenas main column = units with complete C
     (the 17,333 B11 units, p41 definition), year FE + C x year; side column 'tanpa_C' = all linked kernel units.
     The '>= 2 years' frame of section 3.3 is the per-sample singleton drop for panels; for the V1/V2 cross-section
     it is a unit observed in >= 2 Susenas years 2012-2024. migran_kab_share uses 2012-2021 only (section 3.2).
  8. V1/V2: province fixed effects, C (k05, k08, log_pop, urban) as level controls in the main column (the C x year
     of the Susenas main column collapses to C in one year), no C in the side column; kabupaten clusters.
  9. Sensitivities (section 7), each a single change to the main column: (1) province x year (all panel outcomes;
     not applicable to V1/V2, which already have province FE); (2) without 2020-2022 (ACLED, Susenas); (3) kecamatan
     with >= 80% of their units (k01_satuan_wilayah, all 70,126 units) in the kernel; (4) SNPK: kecamatan mean of the
     outcome (indicator x 100) over 1998-2000 x year, on kecamatan with 1998-2000 coverage; (5) Susenas without C on
     all linked kernel units; (6) Susenas weighted by the number of sample households of the unit-year
     (n_households); (7) log(1 + count) for K0-K5; (8) Allen index for K0, lexp, bs_any. Unit-level ACLED and SNPK
     are reported as descriptive (section 7, last paragraph).
 10. Clusters: kabupaten = d10 kabn for units (D83), kab2011 (first 4 digits of kec2011) for SNPK kecamatan,
     HDX adm2 (first 6 characters of adm3) for ACLED kecamatan. Province: prov2011 for units, kec2011[:2],
     adm3[2:4].
 11. Reading rules: rule 2 (positive, p < 0.05) gives the causal label only when rule 4 is not triggered
     (placebo F and balance p >= 0.10), because rule 4 says any result is then not interpretable as an index effect.

Smoke test (P47_NMU, P47_NRI set to small numbers): prints only sample sizes, balance diagnostics and identity
checks. The estimation block runs on a PSEUDO observed catalogue (a counterfactual draw, seed 424242) to test the
code path; nothing of it is printed or written. Outputs are written only in the full run (2,000 and 5,000 draws),
which also requires the script hash to equal the last line of quality_reports/PAP_v5_kode.sha256.

Input : 1. dofiles/p41_kausal_bersyarat.py, p42_daya_validasi.py, p46_d87_daya.py (source, read only);
        4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p04_ide3_krb_B{05,11}.dta,
        d24_kovariat2005_v3.dta, d10_panel_paparan_v3_vi.dta, s01_susenas_satuan_tahun.parquet,
        k01_{acled,snpk}_{satuan,kecamatan}_tahun.parquet, k01_satuan_wilayah.parquet, p40_mu_B11.parquet,
        p46_paparan_{satuan,kecamatan}.parquet, p43_indeks_varian_B11.parquet}; 5. output/tables/p41_*.csv,
        p46_d87_mde.csv
Output: 5. output/tables/p47_{statis,dl,keseimbangan,wy,aturan_baca,cek_identitas}.csv;
        quality_reports/hasil_pap_v5.md; 2. log/p47_pap5_estimasi.log (smoke test: p47_pap5_estimasi_uji.log)
Run   : /Users/billytulungen/gis-env/bin/python3 -I p47_pap5_estimasi.py   (smoke: P47_NMU=20 P47_NRI=40)
"""
import ast
import hashlib
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

NMU = int(os.environ.get("P47_NMU", "2000"))
NRI = int(os.environ.get("P47_NRI", "5000"))
FULL = (NMU == 2000 and NRI == 5000)
log = K.get_log("p47_pap5_estimasi" if FULL else "p47_pap5_estimasi_uji")
SEED_MU, SEED_RI, SEED_PSEUDO, KEEP = 20261210, 20261212, 424242, 0.10
MDE_K = 2.8
DROP_COVID = {2020, 2021, 2022}
log.info(f"seeds: mu {SEED_MU}, RI {SEED_RI}; draws mu {NMU}, RI {NRI}; full run {FULL}")


def stop(msg: str) -> None:
    log.error("STOP: " + msg)
    sys.exit(1)


# ── PAP hash (and, in the full run, the recorded code hash) ──────────────────────────────────────────────────────
PAP_MD, PAP_SHA, KODE_SHA = K.QR / "PAP_v5.md", K.QR / "PAP_v5.sha256", K.QR / "PAP_v5_kode.sha256"
exp_pap = PAP_SHA.read_text().split()[0]
got_pap = K.sha256(PAP_MD)
log.info(f"PAP_v5.md sha256 {got_pap} (recorded {exp_pap})")
if got_pap != exp_pap:
    stop("PAP_v5.md differs from PAP_v5.sha256")
SCRIPT_SHA = K.sha256(Path(__file__).resolve())
log.info(f"script sha256 {SCRIPT_SHA}")
if FULL:
    if not KODE_SHA.exists():
        stop("full run requires quality_reports/PAP_v5_kode.sha256")
    last = [ln for ln in KODE_SHA.read_text().splitlines() if ln.strip()][-1].split()[0]
    if last != SCRIPT_SHA:
        stop(f"script hash differs from the last line of PAP_v5_kode.sha256 ({last})")


# ── reuse of frozen code ─────────────────────────────────────────────────────────────────────────────────────────
def reuse(path: Path, stop_marker, extra_defs: tuple, base: dict | None = None) -> dict:
    src = path.read_text()
    tree = ast.parse(src)
    body = []
    if stop_marker is not None:
        for node in tree.body:
            seg = ast.get_source_segment(src, node) or ""
            if seg.startswith(stop_marker):
                break
            if isinstance(node, ast.Expr) and isinstance(getattr(node, "value", None), ast.Constant):
                continue
            if isinstance(node, ast.Assign) and seg.startswith("log = K.get_log"):
                continue
            body.append(node)
    body += [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in extra_defs
             and n not in body]
    ns = dict(base or {})
    ns.update({"__file__": str(path), "__name__": f"reused_{path.stem}", "log": log})
    exec(compile(ast.Module(body=body, type_ignores=[]), str(path), "exec"), ns)
    return ns


P41 = reuse(HERE / "p41_kausal_bersyarat.py", "G0, B0 = expo(tq)", ("part", "inv_ci"))
assert "IPE = (2.085, 1.428, -1.402, 0.078, -0.209, 2.042)" in (HERE / "p42_daya_validasi.py").read_text()
P42 = reuse(HERE / "p42_daya_validasi.py", None, ("ipe",), base={"np": np, "IPE": (2.085, 1.428, -1.402, 0.078, -0.209, 2.042)})
P46 = reuse(HERE / "p46_d87_daya.py", None, ("agg_matrix", "Group", "null_draw"), base={"np": np, "pd": pd, "sparse": sparse})
Z, tq, seq, mag, depth = P41["Z"], P41["tq"], P41["seq"], P41["mag"], P41["depth"]
EN, WAVES = P41["EN"], P41["WAVES"]
BLEN, MBLK, THETA, T_MULAI = P41["BLEN"], P41["MBLK"], P41["THETA"], P41["T_MULAI"]
draw, cl_se, inv_ci = P41["draw"], P41["cl_se"], P41["inv_ci"]
CVARS, OTHER, IMB = P41["CVARS"], P41["OTHER"], P41["IMB"]
GRID_D83 = P41["GRID"].copy()
X = P41["X"]
B11_uid, B11_Y, B11_cols, B11_rows, B11_kab, B11_Xu = P41["uid"], P41["Y"], P41["cols"], P41["rows"], P41["kab"], P41["Xu"]
assert len(B11_uid) == 17333
UID = Z["uid"]
NU = len(UID)
T0 = pd.Timestamp("1990-01-01")
log.info(f"kernel units {NU:,}; quakes {len(tq):,}; catalogue ends {T0 + pd.Timedelta(days=float(tq.max())):%Y-%m-%d}")

# ── kernels: promotor (p41/p46 formula) and Allen sibling (p43 formula), all kernel units ──────────────────────────
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"]), np.radians(Z["ulon"])
ii_, jj_, dd_ = [], [], []
for i0 in range(0, NU, 2000):
    sl = slice(i0, min(i0 + 2000, NU))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    a, b = np.nonzero(d <= 100.0)
    ii_.append(a + i0), jj_.append(b), dd_.append(d[a, b])
ii, jj, dd = np.concatenate(ii_), np.concatenate(jj_), np.concatenate(dd_)
del h, d
KM = sparse.csr_matrix((mag[jj] / (dd ** 2 + depth[jj] ** 2), (ii, jj)), shape=(NU, len(tq)))
rh = np.sqrt(dd ** 2 + depth[jj] ** 2)
KI = sparse.csr_matrix((np.maximum(P42["ipe"](mag[jj], rh) - 4, 0), (ii, jj)), shape=(NU, len(tq)))
if abs(KM[B11_rows] - P41["KM"]).max() >= 1e-15:
    stop("promotor kernel differs from p41 on the B11 rows")
log.info(f"kernel pairs within 100 km {KM.nnz:,}; B11 rows identical to the p41 kernel; Allen positive pairs "
         f"{int((KI.data > 0).sum()):,}")


# ── target dates and exposure columns ────────────────────────────────────────────────────────────────────────────
def dnum(s) -> float:
    return float((pd.Timestamp(s) - T0).days)


LAB = {}
for y in (2012, 2013, 2014):
    LAB[f"sus_{y}"] = [f"{y}-03-01", f"{y}-06-01", f"{y}-09-01", f"{y}-12-01"]
for y in range(2015, 2025):
    LAB[f"sus_{y}"] = [f"{y}-03-01"]
for y in (2013, 2014, 2015):                              # ends of the Susenas F windows for 2012-2014
    LAB[f"d_{y}-12-01"] = [f"{y}-12-01"]
for y in range(2015, 2026):                               # ACLED; 2025 only as window end (C0 2024, F 2023)
    LAB[f"acled_{y}"] = [f"{y}-01-01"]
for y in range(1998, 2016):                               # SNPK; 2015 only as window end (C0 2014, F 2013)
    LAB[f"snpk_{y}"] = [f"{y}-01-01"]
for c, w in enumerate(WAVES):
    LAB[f"podes_{w}"] = [str((T0 + pd.Timedelta(days=float(EN[c]))).date())]
    assert dnum(LAB[f"podes_{w}"][0]) == EN[c]
RAW = sorted({s for v in LAB.values() for s in v})
RIX = {s: i for i, s in enumerate(RAW)}
ND = len(RAW)
DR = np.array([dnum(s) for s in RAW])
DRk = [np.array([dnum(pd.Timestamp(s) - pd.DateOffset(years=k)) for s in RAW]) for k in (1, 2, 3)]
PIECES = ("L0", "L1", "L2", "S")
COLS, CI = [], {}
ACOLS, ACI = [], {}


def col(piece: str, lab: str) -> int:
    key = (piece, lab)
    if key not in CI:
        CI[key] = len(COLS)
        COLS.append(key)
    return CI[key]


def acol(lab: str) -> int:
    if lab not in ACI:
        ACI[lab] = len(ACOLS)
        ACOLS.append(lab)
    return ACI[lab]


def basis(t: np.ndarray) -> np.ndarray:
    """Quakes x (4 pieces x raw dates): index weights of p41/p46 split into calendar windows before each date."""
    ddd = DR[None, :] - t[:, None]
    a_ = np.floor(ddd / BLEN)
    ok = (ddd > 0) & (a_ <= MBLK) & (t[:, None] >= T_MULAI)
    g = np.where(ok, np.exp(-THETA * np.where(ok, a_, 0.0)), 0.0)
    tt = t[:, None]
    m0 = tt >= DRk[0][None, :]
    m1 = (tt >= DRk[1][None, :]) & ~m0
    m2 = (tt >= DRk[2][None, :]) & ~m0 & ~m1
    m3 = ~(m0 | m1 | m2)
    return np.hstack([g * m0, g * m1, g * m2, g * m3])


def index_w(t: np.ndarray) -> np.ndarray:
    ddd = DR[None, :] - t[:, None]
    a_ = np.floor(ddd / BLEN)
    ok = (ddd > 0) & (a_ <= MBLK) & (t[:, None] >= T_MULAI)
    return np.where(ok, np.exp(-THETA * np.where(ok, a_, 0.0)), 0.0)


# ── unit maps, regions, covariates ───────────────────────────────────────────────────────────────────────────────
IDM = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id", "kabn"]).drop_duplicates("uid")
assert IDM.unit_id.is_unique
U2ROW = pd.Series(np.arange(NU), index=UID)
IDM["row"] = IDM.uid.map(U2ROW)
IDk = IDM.dropna(subset=["row"]).copy()
IDk["row"] = IDk.row.astype(int)
UNIT2ROW = IDk.set_index("unit_id").row
assert len(UNIT2ROW) == NU
KAB_ROW = np.zeros(NU, dtype=np.int64)
KAB_ROW[IDk.row.to_numpy()] = IDk.kabn.to_numpy()
WIL = pd.read_parquet(K.CLEAN / "k01_satuan_wilayah.parquet")
WIL["row"] = WIL.unit_id.map(UNIT2ROW)
WK = WIL.dropna(subset=["row"]).copy()
WK["row"] = WK.row.astype(int)
assert len(WK) == NU
PROV_ROW = np.zeros(NU, dtype=np.int64)
PROV_ROW[WK.row.to_numpy()] = WK.prov2011.astype(int).to_numpy()
log.info(f"kabupaten clusters of B11 units equal p41 kab: "
         f"{bool((KAB_ROW[B11_rows] == B11_kab).all())} (D83 reference row uses p41 kab)")
P46["WK"], P46["NU"] = WK, NU
AGG_S, KEC_S, NKS = P46["agg_matrix"](WK.kec2011)
AGG_A, KEC_A, NKA = P46["agg_matrix"](WK.adm3_hdx)
assert all(len(c) == 9 and c.startswith("ID") for c in KEC_A) and all(len(c) == 7 for c in KEC_S)
SH_S = NKS / WIL.groupby("kec2011").size().reindex(KEC_S).to_numpy()
SH_A = NKA / WIL.groupby("adm3_hdx").size().reindex(KEC_A).to_numpy()
log.info(f"kecamatan with >= 1 kernel unit: SNPK {len(KEC_S):,} ({int((SH_S >= 0.8).sum()):,} with >= 80% units in KRB); "
         f"ACLED {len(KEC_A):,} ({int((SH_A >= 0.8).sum()):,})")
Xk = X.reindex(UID)
C_OK = Xk[CVARS + OTHER].notna().all(axis=1).to_numpy()
CU = Xk[CVARS].to_numpy(float)
OM_U = Xk[OTHER].to_numpy(float)
IM_U = Xk[IMB].to_numpy(float)
IN_B11 = np.isin(UID, B11_uid)
assert C_OK.sum() == 17333 and (C_OK == IN_B11).all()


def kec_mean(A, V: np.ndarray) -> np.ndarray:
    M = (A > 0).astype(float)
    ok = ~np.isnan(V)
    num, cnt = M @ np.where(ok, V, 0.0), M @ ok.astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cnt > 0, num / np.maximum(cnt, 1), np.nan)


COV = {"unit": (OM_U, IM_U), "kec_snpk": (kec_mean(AGG_S, OM_U), kec_mean(AGG_S, IM_U)),
       "kec_acled": (kec_mean(AGG_A, OM_U), kec_mean(AGG_A, IM_U))}
REG = {"kec_snpk": (np.array([int(c[:2]) for c in KEC_S]), np.array([int(c[:4]) for c in KEC_S])),
       "kec_acled": (np.array([int(c[2:4]) for c in KEC_A]), np.array([int(c[2:6]) for c in KEC_A])),
       "unit": (PROV_ROW, KAB_ROW)}


# ── specifications ───────────────────────────────────────────────────────────────────────────────────────────────
SPECS = []


def add_spec(**kw) -> None:
    rows, ucode = kw["rows"], kw["ucode"]
    cnt = pd.Series(ucode).map(pd.Series(ucode).value_counts()).to_numpy()
    k = cnt >= 2                                              # singletons carry no within variation
    for f in ("rows", "ucode", "years", "y", "clus", "prov", "C", "w"):
        if kw.get(f) is not None:
            kw[f] = kw[f][k]
    kw["comps"] = {c: v[k] for c, v in kw["comps"].items()}
    kw.setdefault("ref", False)
    SPECS.append(kw)


def conf_comps(src: str, yrs: np.ndarray, model: str) -> dict:
    if model == "statis":
        return {"z": np.array([col("z", f"{src}_{y}") for y in yrs])}
    return {"F": np.array([col("L0", f"{src}_{y + 2}") for y in yrs]),
            "C0": np.array([col("L0", f"{src}_{y + 1}") for y in yrs]),
            **{p: np.array([col(p, f"{src}_{y}") for y in yrs]) for p in PIECES}}


# conflict, kecamatan
FAM_K = {"snpk": [("K0", "a_komunal"), ("K1", "b_konflik")],
         "acled": [("K2", "a_komunal"), ("K3", "a2_kerusuhan"), ("K4", "b_kekerasan"), ("K5", "c_protes")]}
LINK = {}
for src, path, idc, yrs_all, cats, lvl, shr in (
        ("snpk", "k01_snpk_kecamatan_tahun.parquet", "kec2011", range(1998, 2015), KEC_S, "kec_snpk", SH_S),
        ("acled", "k01_acled_kecamatan_tahun.parquet", "adm3_pcode", range(2015, 2025), KEC_A, "kec_acled", SH_A)):
    outs = [o for _, o in FAM_K[src]]
    D = pd.read_parquet(K.CLEAN / path, columns=[idc, "tahun", "cakupan"] + outs)
    D = D[D.tahun.isin(yrs_all) & (D.cakupan == 1)].copy()
    D["row"] = pd.Series(np.arange(len(cats)), index=cats).reindex(D[idc]).to_numpy()
    D = D[D.row.notna()].copy()
    D["row"] = D.row.astype(int)
    assert D[outs].notna().all().all()
    prov_k, kab_k = REG[lvl]
    pre = None
    if src == "snpk":                                         # sensitivity 4: SNPK mean 1998-2000 of the outcome
        P0 = D[D.tahun.isin([1998, 1999, 2000])]
        pre = {o: (100.0 * (P0[o] >= 1)).groupby(P0.row).mean() for o in outs}
    variants = [("utama", None), ("prov_tahun", None), ("krb80", None)]
    if src == "acled":
        variants.append(("tanpa_2020_2022", None))
    else:
        variants += [("snpk9800", o) for o in outs]
    variants.append(("dl", None))
    for kol, o_only in variants:
        d = D
        if kol == "tanpa_2020_2022":
            d = d[~d.tahun.isin(DROP_COVID)]
        if kol == "krb80":
            d = d[shr[d.row.to_numpy()] >= 0.8]
        if kol == "snpk9800":
            d = d[d.row.isin(pre[o_only].index)]
        if kol == "dl":
            d = d[d.tahun < max(yrs_all)]
        rows, yrs = d.row.to_numpy(), d.tahun.to_numpy()
        model = "dl" if kol == "dl" else "statis"
        comps = conf_comps(src, yrs, model)
        for kode, o in FAM_K[src]:
            if o_only is not None and o != o_only:
                continue
            forms = [("biner_x100", 100.0 * (d[o].to_numpy() >= 1))]
            if kol == "utama":
                forms.append(("log1p", np.log1p(d[o].to_numpy().astype(float))))
            for bentuk, y in forms:
                Cm = pre[o].reindex(rows).to_numpy()[:, None] if kol == "snpk9800" else None
                add_spec(kode=kode, luaran=o, sumber=src, tingkat="kecamatan", kolom=("log1p" if bentuk == "log1p" else kol),
                         bentuk=bentuk, model=model, paparan="promotor", level=lvl, rows=rows, ucode=rows, years=yrs,
                         clus=kab_k[rows], prov=prov_k[rows], C=Cm, c_mode="inter",
                         fe="prov_tahun" if kol == "prov_tahun" else "tahun", w=None, y=y, comps=comps,
                         utama=(kol == "utama" and bentuk == "biner_x100"), ctag=f"{kol}_{o_only}")
        if kol == "utama" and src == "snpk":                  # sensitivity 8: Allen index, K0
            add_spec(kode="K0", luaran="a_komunal", sumber=src, tingkat="kecamatan", kolom="allen", bentuk="biner_x100",
                     model="statis", paparan="allen", level=lvl, rows=rows, ucode=rows, years=yrs, clus=kab_k[rows],
                     prov=prov_k[rows], C=None, c_mode="inter", fe="tahun", w=None,
                     comps={"z": np.array([acol(f"snpk_{y}") for y in yrs])},
                     y=100.0 * (d["a_komunal"].to_numpy() >= 1), utama=False, ctag="allen")

# conflict, unit level (descriptive appendix, section 7)
for src, path, yrs_all, fams in (("snpk", "k01_snpk_satuan_tahun.parquet", range(1998, 2015), FAM_K["snpk"]),
                                 ("acled", "k01_acled_satuan_tahun.parquet", range(2015, 2025), FAM_K["acled"])):
    outs = [o for _, o in fams]
    D = pd.read_parquet(K.CLEAN / path, columns=["unit_id", "tahun", "cakupan"] + outs)
    D = D[D.tahun.isin(yrs_all) & (D.cakupan == 1)].copy()
    D["row"] = D.unit_id.map(UNIT2ROW)
    if src == "acled":
        D = D[D.unit_id.map(WIL.set_index("unit_id").acled_poligon).fillna(False).astype(bool)]
    D = D[D.row.notna()].copy()
    D["row"] = D.row.astype(int)
    rows, yrs = D.row.to_numpy(), D.tahun.to_numpy()
    for kode, o in fams:
        assert D[o].notna().all()
        add_spec(kode=kode, luaran=o, sumber=src, tingkat="satuan", kolom="satuan_deskriptif", bentuk="biner_x100",
                 model="statis", paparan="promotor", level="unit", rows=rows, ucode=rows, years=yrs,
                 clus=KAB_ROW[rows], prov=PROV_ROW[rows], C=None, c_mode="inter", fe="tahun", w=None,
                 comps=conf_comps(src, yrs, "statis"), y=100.0 * (D[o].to_numpy() >= 1), utama=False, ctag="satuan")

# Susenas
SUS = [("K6", "korban_any", "K"), ("M1", "lexp", "M1"), ("M1", "kerja_share", "M1"), ("M1", "tani_share", "M1"),
       ("M1", "food_share", "M1"), ("M2", "bs_any", "M2"), ("M2", "bs_pkh", "M2"), ("M2", "bs_kks", "M2"),
       ("M2", "bs_bpnt", "M2"), ("M3", "migran_kab_share", "M3"), ("V3", "lantai_tanah", "V"),
       ("V3", "atap_rapuh", "V"), ("V3", "rumah_milik", "V")]
S = pd.read_parquet(K.CLEAN / "s01_susenas_satuan_tahun.parquet",
                    columns=["unit_id", "year", "n_households"] + [v for _, v, _ in SUS] + ["bencana_alami", "bencana_trauma"])
LINK["susenas_satuan_s01"] = S.unit_id.nunique()
S = S[S.year <= 2024].copy()                                 # 2025 not used (section 2)
S["row"] = S.unit_id.map(UNIT2ROW)
S = S[S.row.notna()].copy()
S["row"] = S.row.astype(int)
S["c_ok"] = C_OK[S.row]
LINK["susenas_satuan_kernel"] = S.unit_id.nunique()
LINK["susenas_satuan_kernel_C"] = S.loc[S.c_ok, "unit_id"].nunique()
NY = S.groupby("row").year.nunique()
S["ge2"] = S.row.map(NY).to_numpy() >= 2
LINK["susenas_satuan_kernel_ge2tahun"] = int((NY >= 2).sum())


def sus_comps(yrs: np.ndarray, model: str, paparan: str) -> dict:
    if paparan == "allen":
        return {"z": np.array([acol(f"sus_{y}") for y in yrs])}
    if model == "statis":
        return {"z": np.array([col("z", f"sus_{y}") for y in yrs])}
    flab = [f"d_{y + 1}-12-01" if y <= 2014 else f"sus_{y + 1}" for y in yrs]
    return {"F": np.array([col("L0", f) for f in flab]), **{p: np.array([col(p, f"sus_{y}") for y in yrs]) for p in PIECES}}


for kode, v, fam in SUS:
    cols_ = ["utama", "tanpa_C", "prov_tahun", "tanpa_2020_2022", "bobot", "dl"] + (["allen"] if v in ("lexp", "bs_any") else [])
    for kol in cols_:
        m = S[v].notna()
        if v == "migran_kab_share":
            m &= S.year.between(2012, 2021)
        if kol != "tanpa_C":
            m &= S.c_ok
        if kol == "tanpa_2020_2022":
            m &= ~S.year.isin(DROP_COVID)
        if kol == "dl":
            m &= S.year < 2024
        d = S[m]
        rows, yrs = d.row.to_numpy(), d.year.to_numpy()
        model = "dl" if kol == "dl" else "statis"
        paparan = "allen" if kol == "allen" else "promotor"
        add_spec(kode=kode, luaran=v, sumber="susenas", tingkat="satuan", kolom=kol, bentuk="nilai", model=model,
                 paparan=paparan, level="unit", rows=rows, ucode=rows, years=yrs, clus=KAB_ROW[rows], prov=PROV_ROW[rows],
                 C=None if kol == "tanpa_C" else CU[rows], c_mode="inter", fe="prov_tahun" if kol == "prov_tahun" else "tahun",
                 w=d.n_households.to_numpy(float) if kol == "bobot" else None, comps=sus_comps(yrs, model, paparan),
                 y=d[v].to_numpy(float), utama=(kol == "utama"), ctag=kol, keluarga=fam)

# V1, V2: Kor 2017 cross-section; regressor = L0 component at 1 March 2017, province FE, kabupaten clusters
for kode, v in (("V1", "bencana_alami"), ("V2", "bencana_trauma")):
    for kol in ("utama", "tanpa_C", "bobot"):
        m = S[v].notna() & (S.year == 2017) & S.ge2
        if kol != "tanpa_C":
            m &= S.c_ok
        d = S[m]
        rows = d.row.to_numpy()
        add_spec(kode=kode, luaran=v, sumber="susenas", tingkat="satuan", kolom=kol, bentuk="nilai", model="statis",
                 paparan="promotor", level="unit", rows=rows, ucode=PROV_ROW[rows], years=d.year.to_numpy(),
                 clus=KAB_ROW[rows], prov=PROV_ROW[rows], C=None if kol == "tanpa_C" else CU[rows], c_mode="lev",
                 fe="none", w=d.n_households.to_numpy(float) if kol == "bobot" else None,
                 comps={"z": np.full(len(rows), col("L0", "sus_2017"))}, y=d[v].to_numpy(float), utama=(kol == "utama"),
                 ctag=f"xs_{kol}", keluarga="V", xs=True)

# D83 reference row (PODES outcome already seen; identity check only)
nb, nw = len(B11_uid), len(B11_cols)
add_spec(kode="D83", luaran="konflik_massal_B11", sumber="podes_D83_rujukan", tingkat="satuan", kolom="rujukan_D83",
         bentuk="biner_x100", model="statis", paparan="promotor", level="unit", rows=np.repeat(B11_rows, nw),
         ucode=np.repeat(B11_rows, nw), years=np.tile(np.array([WAVES[c] for c in B11_cols]), nb),
         clus=np.repeat(B11_kab, nw), prov=np.repeat(PROV_ROW[B11_rows], nw),
         C=np.repeat(B11_Xu[CVARS].to_numpy(float), nw, axis=0), c_mode="inter", fe="tahun", w=None,
         comps={"z": np.tile(np.array([col("z", f"podes_{WAVES[c]}") for c in B11_cols]), nb)}, y=B11_Y.ravel(),
         utama=False, ctag="d83", ref=True)
for s in SPECS:
    s.setdefault("keluarga", {"K0": "K0", "D83": "D83"}.get(s["kode"], "K"))
    s.setdefault("xs", False)
# identity-check columns (all p46 labels), Allen at the PODES dates
for lab in [f"sus_{y}" for y in range(2012, 2025)] + [f"acled_{y}" for y in range(2015, 2025)] + \
           [f"snpk_{y}" for y in range(1998, 2015)] + [f"podes_{w}" for w in WAVES]:
    col("z", lab)
for w in WAVES:
    acol(f"podes_{w}")
log.info(f"specifications {len(SPECS)}; exposure columns {len(COLS)} (promotor), {len(ACOLS)} (Allen); raw dates {ND}")

# combination matrices
CMB = np.zeros((4 * ND, len(COLS)))
for j, (piece, lab) in enumerate(COLS):
    ps = range(4) if piece == "z" else [PIECES.index(piece)]
    for s_ in LAB[lab]:
        for p in ps:
            CMB[p * ND + RIX[s_], j] += 1.0 / len(LAB[lab])
CMBA = np.zeros((ND, len(ACOLS)))
for j, lab in enumerate(ACOLS):
    for s_ in LAB[lab]:
        CMBA[RIX[s_], j] += 1.0 / len(LAB[lab])


def expo_all(t: np.ndarray) -> np.ndarray:
    return np.asarray(KM @ (basis(t) @ CMB))


def expo_allen(t: np.ndarray) -> np.ndarray:
    return np.asarray(KI @ (index_w(t) @ CMBA))


def levels(E: np.ndarray) -> dict:
    return {"unit": E, "kec_snpk": np.asarray(AGG_S @ E), "kec_acled": np.asarray(AGG_A @ E)}


# ── observed exposure, mu, identity checks (i), (iii), (v) ───────────────────────────────────────────────────────
CHK = []


def check(name: str, val: float, tol: float, binding: bool) -> None:
    ok = bool(val <= tol)
    CHK.append(dict(cek=name, nilai=val, toleransi=tol, mengikat=binding, lolos=ok))
    log.info(f"CHECK {name}: {val:.3e} (tol {tol:.0e}; {'binding' if binding else 'not binding (smoke test)'}) "
             f"-> {'ok' if ok else 'FAIL'}")
    if binding and not ok:
        stop(f"identity check failed: {name}")


t0 = time.time()
E0, EA0 = expo_all(tq), expo_allen(tq)
rng = np.random.default_rng(SEED_MU)
MU, MUA = np.zeros_like(E0), np.zeros_like(EA0)
for bb in range(NMU):
    tb = draw(rng)
    MU += expo_all(tb)
    MUA += expo_allen(tb)
    if (bb + 1) % 250 == 0:
        log.info(f"  mu: {bb + 1}/{NMU} ({time.time() - t0:.0f} s)")
MU /= NMU
MUA /= NMU
log.info(f"mu from {NMU} draws in {time.time() - t0:.0f} s")
# (v) decomposition, for every label that has all pieces
dec_labs = [lab for (piece, lab) in COLS if piece == "L1"]
dmax = 0.0
for lab in dec_labs:
    if ("z", lab) in CI and all((p, lab) in CI for p in PIECES):
        dmax = max(dmax, float(np.abs(E0[:, CI[("z", lab)]] - sum(E0[:, CI[(p, lab)]] for p in PIECES)).max()))
check("(v) L0+L1+L2+Sisa = index at the target date, max |diff|", dmax, 1e-12, True)
# (i) PODES dates vs p40
ref = pd.read_parquet(K.CLEAN / "p40_mu_B11.parquet")
rr = U2ROW.reindex(ref.uid).to_numpy()
cc = np.array([CI[("z", f"podes_{w}")] for w in ref.wave])
check("(i) z at PODES dates = p40_mu_B11 z", float(np.abs(E0[rr, cc] - ref.z.to_numpy()).max()), 1e-12, True)
check("(i) mu at PODES dates = p40_mu_B11 mu", float(np.abs(MU[rr, cc] - ref.mu.to_numpy()).max()), 1e-12, FULL)
MU_D83 = MU.copy()                                           # D83 reference row: mu of p40 (= MU in the full run,
MU_D83[rr, cc] = ref.mu.to_numpy()                           # check (i)), so that check (ii) binds in the smoke test
# (iii) new dates vs p46
r46 = pd.read_parquet(K.CLEAN / "p46_paparan_satuan.parquet")
rr = U2ROW.reindex(r46.uid).to_numpy()
cc = np.array([CI[("z", k)] for k in r46.kolom])
scale = max(1.0, float(np.abs(r46.z).max()))
check("(iii) z at new dates = p46_paparan_satuan z (abs)", float(np.abs(E0[rr, cc] - r46.z.to_numpy()).max()), 1e-12 * scale, True)
check("(iii) mu at new dates = p46_paparan_satuan mu (abs)", float(np.abs(MU[rr, cc] - r46.mu.to_numpy()).max()), 1e-12 * scale, FULL)
del r46
k46 = pd.read_parquet(K.CLEAN / "p46_paparan_kecamatan.parquet")
for tng, lvl, cats in (("snpk_kec2011", "kec_snpk", KEC_S), ("acled_adm3", "kec_acled", KEC_A)):
    kk = k46[k46.tingkat == tng]
    L0_, LM_ = levels(E0)[lvl], levels(MU)[lvl]
    rr = pd.Series(np.arange(len(cats)), index=cats).reindex(kk.kecamatan).to_numpy()
    cc = np.array([CI[("z", k)] for k in kk.kolom])
    check(f"(iii) z kecamatan {tng} = p46", float(np.abs(L0_[rr, cc] - kk.z.to_numpy()).max()), 1e-12 * scale, True)
    check(f"(iii) mu kecamatan {tng} = p46", float(np.abs(LM_[rr, cc] - kk.mu.to_numpy()).max()), 1e-12 * scale, FULL)
del k46
v43 = pd.read_parquet(K.CLEAN / "p43_indeks_varian_B11.parquet")
v43 = v43[v43.varian == "allen"]
rr = U2ROW.reindex(v43.uid).to_numpy()
cc = np.array([ACI[f"podes_{w}"] for w in v43.wave])
check("(iii) Allen index at PODES dates = p43 (B11)", float(np.abs(EA0[rr, cc] - v43.indeks.to_numpy()).max()), 1e-12, True)
check("(iii) Allen mu at PODES dates = p43 (B11)", float(np.abs(MUA[rr, cc] - v43.mu.to_numpy()).max()), 1e-12, FULL)
del v43
if FULL:
    OBS_SRC = "observed catalogue"
    E_OBS, EA_OBS = E0, EA0
else:                                                        # pseudo observed catalogue: code path test only
    OBS_SRC = f"PSEUDO catalogue (counterfactual draw, seed {SEED_PSEUDO}); estimates are neither printed nor written"
    tp = draw(np.random.default_rng(SEED_PSEUDO))
    E_OBS, EA_OBS = expo_all(tp), expo_allen(tp)
log.info(f"estimation block uses the {OBS_SRC}")
LEV_REAL, LEVA_REAL = levels(E0), levels(EA0)
LEV_MU, LEVA_MU = levels(MU), levels(MUA)
LEV_MU_D83 = levels(MU_D83)
LEV_OBS, LEVA_OBS = levels(E_OBS), levels(EA_OBS)


# ── weighted exact FWL for unbalanced panels ─────────────────────────────────────────────────────────────────────
def build_D(t: np.ndarray, T: int, fe: str, prov, C, c_mode: str):
    n = len(t)
    ri, ci, vv = [], [], []

    def add(idx, vals):
        ri.append(idx), ci.append(np.full(len(idx), len(ri) - 1)), vv.append(np.asarray(vals, float))
    if fe == "tahun":
        for s_ in range(1, T):
            idx = np.flatnonzero(t == s_)
            add(idx, np.ones(len(idx)))
    elif fe == "prov_tahun":
        for p in np.unique(prov):
            mp = prov == p
            for s_ in np.unique(t[mp])[1:]:
                idx = np.flatnonzero(mp & (t == s_))
                add(idx, np.ones(len(idx)))
    if C is not None:
        for c_ in range(C.shape[1]):
            if c_mode == "inter":
                for s_ in range(1, T):
                    idx = np.flatnonzero(t == s_)
                    add(idx, C[idx, c_])
            else:
                add(np.arange(n), C[:, c_])
    if not ri:
        return None
    return sparse.csr_matrix((np.concatenate(vv), (np.concatenate(ri), np.concatenate(ci))), shape=(n, len(ri)))


class Panel:
    """y = a_u + D g + X b + e, weights w; exact FWL (unit means, then projection on the demeaned D)."""

    def __init__(self, ucode, D, w=None):
        self.u = pd.factorize(ucode)[0]
        self.n, self.nu = len(self.u), int(self.u.max()) + 1
        self.w = np.ones(self.n) if w is None else np.asarray(w, float)
        self.sw = np.bincount(self.u, self.w, self.nu)
        self.Dt = None
        if D is not None:
            Pw = sparse.csr_matrix((self.w, (self.u, np.arange(self.n))), shape=(self.nu, self.n))
            Mu = (sparse.diags(1.0 / self.sw) @ (Pw @ D)).tocsr()
            self.Dt = (D - Mu[self.u]).tocsc()
            self.DtT = self.Dt.T.tocsr()
            self.Ainv = np.linalg.pinv((self.DtT @ (sparse.diags(self.w) @ self.Dt)).toarray())

    def mu_(self, v):
        if v.ndim == 1:
            return v - (np.bincount(self.u, self.w * v, self.nu) / self.sw)[self.u]
        return np.column_stack([self.mu_(v[:, j]) for j in range(v.shape[1])])

    def resid(self, v):
        vt = self.mu_(v)
        if self.Dt is None:
            return vt
        g = self.DtT @ (self.w * vt if vt.ndim == 1 else self.w[:, None] * vt)
        return vt - self.Dt @ (self.Ainv @ g)


class Design:
    def __init__(self, sps: list):
        s0 = sps[0]
        self.sps, self.level, self.model, self.paparan = sps, s0["level"], s0["model"], s0["paparan"]
        self.rows, self.comps, self.clus = s0["rows"], s0["comps"], s0["clus"]
        self.K = list(self.comps)
        ylev = np.sort(np.unique(s0["years"]))
        t = np.searchsorted(ylev, s0["years"])
        self.ylev = ylev
        self.P = Panel(s0["ucode"], build_D(t, len(ylev), s0["fe"], s0["prov"], s0["C"], s0["c_mode"]), s0["w"])
        self.Y = np.column_stack([s["y"] for s in sps])
        self.Yt = self.P.resid(self.Y)
        self.n, self.nu = self.P.n, self.P.nu
        lev = LEVA_REAL if self.paparan == "allen" else LEV_REAL
        self.sd = {k: float(lev[self.level][self.rows, c].std(ddof=1)) for k, c in self.comps.items()}
        if min(self.sd.values()) <= 0:
            stop(f"zero SD of an exposure component in {s0['kode']} {s0['kolom']}")
        self.static = self.model == "statis"
        self.flag_bal = self.static and self.paparan == "promotor" and not s0["xs"] and any(s["utama"] or s["ref"] for s in sps)
        self.R, self.Cb, self.B, self.BAL, self.IMBd = [], [], [], [], []
        if self.flag_bal:                                     # per-unit slope machinery, balance and imbalance sets
            yr = s0["years"].astype(float)
            ym = (np.bincount(self.P.u, yr, self.nu) / np.bincount(self.P.u, minlength=self.nu))[self.P.u]
            self.dy = yr - ym
            self.sdy = np.bincount(self.P.u, self.dy ** 2, self.nu)
            first = pd.Series(np.arange(self.n)).groupby(self.P.u).first().to_numpy()
            Om, Im = COV[self.level]
            ur = self.rows[first]
            om, im = Om[ur], Im[ur]
            self.ok_om = ~np.isnan(om).any(1)
            self.ok_im = ~np.isnan(im).any(1)
            om = om[self.ok_om]
            self.Om = (om - om.mean(0)) / om.std(0)
            self.OQ = np.linalg.qr(np.column_stack([np.ones(len(om)), self.Om]))[0]
            im = im[self.ok_im]
            self.Im = (im - im.mean(0)) / im.std(0)

    def set_obs(self, lev_obs: dict, lev_mu: dict) -> None:
        self.mu_lev = lev_mu[self.level]
        if self.static:
            z = lev_obs[self.level][self.rows, self.comps["z"]] / self.sd["z"]
            self.Zt = self.P.resid(z)
            self.x_obs = (lev_obs[self.level][self.rows, self.comps["z"]] - self.mu_lev[self.rows, self.comps["z"]]) / self.sd["z"]
        else:
            self.X_obs = np.column_stack([(lev_obs[self.level][self.rows, c] - self.mu_lev[self.rows, c]) / self.sd[k]
                                          for k, c in self.comps.items()])

    def slope(self, v):
        return np.bincount(self.P.u, self.dy * v, self.nu) / self.sdy

    def stat_static(self, x):
        P = self.P
        xt = P.mu_(x)
        wx = P.w * xt
        den = wx @ xt
        Ag = None
        if P.Dt is not None:
            g = P.DtT @ wx
            Ag = P.Ainv @ g
            den -= g @ Ag
        return (wx @ self.Yt) / den, (wx @ self.Zt) / den, xt, Ag

    def xtil(self, xt, Ag):
        return xt if Ag is None else xt - self.P.Dt @ Ag

    def stat_dl(self, Xm):
        P = self.P
        Xt = P.mu_(Xm)
        WX = P.w[:, None] * Xt
        M = Xt.T @ WX
        AG = None
        if P.Dt is not None:
            G = P.DtT @ WX
            AG = P.Ainv @ G
            M = M - G.T @ AG
        return np.linalg.solve(M, WX.T @ self.Yt), Xt, AG

    def balance(self, xt, Ag):
        r = self.slope(self.xtil(xt, Ag))[self.ok_om]
        r = (r - r.mean()) / r.std()
        fit = self.OQ @ (self.OQ.T @ r)
        return np.append(self.Om.T @ r / len(r), (fit @ fit) / (r @ r))

    def imbalance(self, x):
        s_ = self.slope(x)[self.ok_im]
        s_ = (s_ - s_.mean()) / s_.std()
        return self.Im.T @ s_ / len(s_)

    def draw_(self, lev_rec: dict) -> None:
        L = lev_rec[self.level]
        if self.static:
            x = L[self.rows, self.comps["z"]] / self.sd["z"]
            a_, c_, xt, Ag = self.stat_static(x)
            self.R.append(a_)
            self.Cb.append(c_)
            if self.flag_bal:
                self.BAL.append(self.balance(xt, Ag))
                self.IMBd.append(self.imbalance(x))
        else:
            Xm = np.column_stack([L[self.rows, c] / self.sd[k] for k, c in self.comps.items()])
            self.B.append(self.stat_dl(Xm)[0])


def h(*arrs) -> str:
    m = hashlib.sha1()
    for a_ in arrs:
        if a_ is None:
            m.update(b"none")
        else:
            m.update(np.ascontiguousarray(a_).tobytes())
    return m.hexdigest()


GROUPS = {}
for s in SPECS:
    key = (s["level"], s["model"], s["paparan"], s["fe"], s["c_mode"], s["xs"],
           h(s["rows"], s["ucode"], s["years"], s["C"], s["w"], s["clus"], *[s["comps"][k] for k in sorted(s["comps"])]))
    GROUPS.setdefault(key, []).append(s)
t1 = time.time()
DES = [Design(v) for v in GROUPS.values()]
for d_ in DES:
    for j, s in enumerate(d_.sps):
        s["_D"], s["_j"] = d_, j
    if any(s["ref"] for s in d_.sps):
        d_.set_obs(LEV_REAL, LEV_MU_D83)
    else:
        d_.set_obs(LEVA_OBS if d_.paparan == "allen" else LEV_OBS, LEVA_MU if d_.paparan == "allen" else LEV_MU)
log.info(f"designs {len(DES)} built in {time.time() - t1:.0f} s; obs per design {min(d_.n for d_ in DES):,}-"
         f"{max(d_.n for d_ in DES):,}")

# ── sample sizes; check (iv) against D87 ─────────────────────────────────────────────────────────────────────────
NTAB = pd.DataFrame([dict(kode=s["kode"], keluarga=s["keluarga"], sumber=s["sumber"], tingkat=s["tingkat"], luaran=s["luaran"],
                          kolom=s["kolom"], bentuk=s["bentuk"], model=s["model"], paparan=s["paparan"], n_unit=s["_D"].nu,
                          n_obs=s["_D"].n, n_kab=len(np.unique(s["clus"])), tahun=",".join(map(str, s["_D"].ylev)))
                     for s in SPECS])
with pd.option_context("display.width", 250, "display.max_rows", 400, "display.max_columns", 20):
    log.info("SAMPLE SIZES (after dropping units observed once):\n" + NTAB.to_string(index=False))
log.info("links: " + "; ".join(f"{k} {v:,}" for k, v in LINK.items()))
M87 = pd.read_csv(K.TAB / "p46_d87_mde.csv")
MAP87 = {"utama": ("semua", "N_C"), "tanpa_C": ("semua", "N"), "tanpa_2020_2022": ("tanpa_2020_2022", "N_C")}
P87 = []
for s in SPECS:
    if s["model"] != "statis" or s["paparan"] != "promotor" or s["xs"] or s["luaran"] == "migran_kab_share":
        continue
    if s["sumber"] == "susenas":
        if s["kolom"] not in MAP87:
            continue
        th, kt = MAP87[s["kolom"]]
        bt = "nilai"
    elif s["kolom"] in ("utama", "log1p", "satuan_deskriptif", "tanpa_2020_2022"):
        th, kt, bt = ("tanpa_2020_2022" if s["kolom"] == "tanpa_2020_2022" else "semua"), "N", s["bentuk"]
    elif s["kolom"] == "rujukan_D83":
        th, kt, bt = "semua", "N_C", "biner_x100"
    else:
        continue
    m = M87[(M87.sumber == s["sumber"]) & (M87.tingkat == s["tingkat"]) & (M87.luaran == s["luaran"]) &
            (M87.bentuk == bt) & (M87.tahun == th) & (M87.kontrol == kt)]
    if len(m) != 1:
        stop(f"no unique D87 row for {s['kode']} {s['luaran']} {s['kolom']}")
    P87.append((s, m.iloc[0]))
dn = max(max(abs(int(r.n_unit) - s["_D"].nu), abs(int(r.n_unit_tahun) - s["_D"].n)) for s, r in P87)
check(f"(iv) sample sizes = p46_d87_mde.csv ({len(P87)} specifications), max |diff|", float(dn), 0.0, True)
dsd = max(abs(r.sd_paparan_teramati - s["_D"].sd["z"]) / r.sd_paparan_teramati for s, r in P87)
check("(iv) SD of the observed index in each sample = D87 (relative)", float(dsd), 1e-10, True)

# ── randomization draws ──────────────────────────────────────────────────────────────────────────────────────────
G46 = {}                                                     # p46 Group on every design matched to D87
for s, _ in P87:
    d_ = s["_D"]
    if id(d_) not in G46:
        g_ = P46["Group"]((id(d_),), d_.level, d_.rows, d_.comps["z"], s["ucode"], s["years"], s["C"], d_.Y, [{}])
        g_.sd = d_.sd["z"]
        G46[id(d_)] = (d_, g_)
t1 = time.time()
rng = np.random.default_rng(SEED_RI)
c46 = []
for bb in range(NRI):
    tb = draw(rng)
    Lr = levels(expo_all(tb) - MU)
    LAr = levels(expo_allen(tb) - MUA)
    for d_ in DES:
        d_.draw_(LAr if d_.paparan == "allen" else Lr)
    if bb < 5:
        for d_, g_ in G46.values():
            P46["null_draw"](g_, Lr[d_.level])
            c46.append(float(np.abs((g_.out[-1] - d_.R[-1]) / np.maximum(np.abs(g_.out[-1]), 1e-300)).max()))
    if (bb + 1) % 250 == 0 or bb == 9:
        el = time.time() - t1
        log.info(f"  RI: {bb + 1}/{NRI} draws ({el:.0f} s; est. total {el / (bb + 1) * NRI / 60:.1f} min)")
log.info("FWL vs p46 Group, first 5 draws, max relative |diff| per design: " + "; ".join(
    f"{d_.sps[0]['kode']} {d_.sps[0]['luaran']} {d_.sps[0]['kolom']}: "
    f"{max(abs((a_ - b_) / b_).max() for a_, b_ in zip(d_.R[:5], g_.out[:5])):.1e}" for d_, g_ in G46.values()))
check(f"(v) this FWL = p46 Group/null_draw, {len(G46)} designs matched to D87, first 5 draws, max relative |diff|",
      max(c46), 1e-6, True)
for d_ in DES:
    if d_.static:
        d_.R, d_.Cb = np.array(d_.R), np.array(d_.Cb)
        if d_.flag_bal:
            d_.BAL, d_.IMBd = np.array(d_.BAL), np.array(d_.IMBd)
    else:
        d_.B = np.array(d_.B)
for s, r in P87:
    if s["kolom"] == "rujukan_D83":
        continue
    sd0 = s["_D"].R[:, s["_j"]].std(ddof=1)
    s["_sd87"] = abs(sd0 - r.sd_nol) / r.sd_nol
w87 = max((s for s, _ in P87 if "_sd87" in s), key=lambda s: s["_sd87"])
log.info(f"largest relative SD difference vs D87: {w87['kode']} {w87['luaran']} {w87['kolom']} {w87['bentuk']} "
         f"({w87['_sd87']:.2e}); differences of draws or samples would be of order 1e-2")
check("(iv) SD of the null distribution = D87 (relative, all matched specifications)",
      max(s["_sd87"] for s, _ in P87 if "_sd87" in s), 1e-6, FULL)

# ── balance FIRST (section 4.4; outcome free, real observed catalogue) ───────────────────────────────────────────
BALROWS = []
for d_ in DES:
    if not d_.flag_bal:
        continue
    lmu = LEV_MU_D83 if any(s["ref"] for s in d_.sps) else LEV_MU
    x0 = (LEV_REAL[d_.level][d_.rows, d_.comps["z"]] - lmu[d_.level][d_.rows, d_.comps["z"]]) / d_.sd["z"]
    xt0 = d_.P.mu_(x0)
    Ag0 = None if d_.P.Dt is None else d_.P.Ainv @ (d_.P.DtT @ (d_.P.w * xt0))
    b0 = d_.balance(xt0, Ag0)
    d_.imb0 = d_.imbalance(x0)
    Vi = np.linalg.inv(np.cov(d_.IMBd.T))
    dist = np.einsum("ij,jk,ik->i", d_.IMBd - d_.imb0, Vi, d_.IMBd - d_.imb0)
    d_.keep = dist <= np.quantile(dist, KEEP)
    lab = "; ".join(sorted({f"{s['kode']} {s['luaran']} {s['kolom']}" for s in d_.sps}))
    for k, nm in enumerate(OTHER + ["R2_gabungan"]):
        dd0, v = d_.BAL[:, k], b0[k]
        p = float((dd0 >= v - 1e-15).mean()) if nm == "R2_gabungan" else \
            float((np.abs(dd0 - dd0.mean()) >= abs(v - dd0.mean()) - 1e-15).mean())
        BALROWS.append(dict(desain=lab, tingkat=d_.level, n_unit_balance=int(d_.ok_om.sum()), variabel=nm, statistik=v,
                            rata_tarikan=dd0.mean(), sd_tarikan=dd0.std(ddof=1), p_ri=p))
    for k, nm in enumerate(IMB):
        dd0 = d_.IMBd[:, k]
        BALROWS.append(dict(desain=lab, tingkat=d_.level, n_unit_balance=int(d_.ok_im.sum()), variabel=f"ketimpangan_{nm}",
                            statistik=d_.imb0[k], rata_tarikan=dd0.mean(), sd_tarikan=dd0.std(ddof=1),
                            p_ri=float((np.abs(dd0 - dd0.mean()) >= abs(d_.imb0[k] - dd0.mean()) - 1e-15).mean())))
    d_.p_bal = [r for r in BALROWS if r["desain"] == lab and r["variabel"] == "R2_gabungan"][-1]["p_ri"]
    d_.r2_bal = b0[-1]
BAL = pd.DataFrame(BALROWS)
with pd.option_context("display.width", 260, "display.max_rows", 600, "display.max_colwidth", 70):
    log.info("BALANCE (section 4.4; printed before any coefficient): joint R2 of the exposure slope on the 2005 "
             "characteristics, RI p\n" + BAL[BAL.variabel == "R2_gabungan"].round(4).to_string(index=False))
    log.info("balance per characteristic and imbalance vector:\n" + BAL[BAL.variabel != "R2_gabungan"].round(4).to_string(index=False))
dref = [s for s in SPECS if s["ref"]][0]["_D"]
b41 = pd.read_csv(K.TAB / "p41_keseimbangan.csv").set_index("variabel")
check("(ii) D83 joint balance R2 = p41_keseimbangan", abs(dref.r2_bal - b41.loc["R2_gabungan", "statistik"]), 1e-9, True)
check("(ii) D83 joint balance RI p = p41_keseimbangan", abs(dref.p_bal - b41.loc["R2_gabungan", "p_ri"]), 1e-12, FULL)
check("(ii) D83 imbalance vector = p41 (k05, k08, log_pop)",
      float(np.abs(dref.imb0 - b41.loc[[f"tanpa_C_{v}" for v in IMB], "statistik"].to_numpy()).max()), 1e-9, True)

# ── estimation ───────────────────────────────────────────────────────────────────────────────────────────────────
def grid_for(a: float, sdn: float) -> np.ndarray:
    return a + sdn * np.linspace(-12, 12, 1201)


def static_row(s: dict) -> dict:
    d_, j = s["_D"], s["_j"]
    a_, c_, xt, Ag = d_.stat_static(d_.x_obs)
    a_, c_ = float(a_[j]), float(c_)
    xs = d_.xtil(xt, Ag)
    sw = np.sqrt(d_.P.w)
    se, G_ = cl_se((sw * xs)[:, None], sw * (d_.Yt[:, j] - a_ * xs), d_.clus, 1)
    tcr = stats.t.ppf(0.975, G_ - 1)
    R, Cb = d_.R[:, j], d_.Cb
    sdn = R.std(ddof=1)
    P41["GRID"] = GRID_D83 if s["ref"] else grid_for(a_, sdn)
    lo, hi = inv_ci(a_, c_, R, Cb)
    edge = bool(np.isfinite(lo) and (lo <= P41["GRID"].min() + 1e-12 or hi >= P41["GRID"].max() - 1e-12))
    out = dict(kode=s["kode"], keluarga=s["keluarga"], sumber=s["sumber"], tingkat=s["tingkat"], luaran=s["luaran"],
               kolom=s["kolom"], bentuk=s["bentuk"], paparan=s["paparan"], b=a_, se_kab=se[0], lo_kab=a_ - tcr * se[0],
               hi_kab=a_ + tcr * se[0], p_ri=float((np.abs(R) >= abs(a_) - 1e-15).mean()), lo_ri=lo, hi_ri=hi,
               ri_batas_grid=edge, p_ri_bersyarat=np.nan, lo_ri_bersyarat=np.nan, hi_ri_bersyarat=np.nan,
               rata_y=float(np.average(d_.Y[:, j], weights=d_.P.w)) if s["w"] is not None else float(d_.Y[:, j].mean()),
               sd_nol=sdn, mde=MDE_K * sdn, sd_paparan=d_.sd["z"], n_unit=d_.nu, n_obs=d_.n, n_kab=G_,
               tahun=",".join(map(str, d_.ylev)), n_tarikan=len(R))
    if d_.flag_bal:
        kp = d_.keep
        lo2, hi2 = inv_ci(a_, c_, R[kp], Cb[kp])
        out.update(p_ri_bersyarat=float((np.abs(R[kp]) >= abs(a_) - 1e-15).mean()), lo_ri_bersyarat=lo2, hi_ri_bersyarat=hi2,
                   p_keseimbangan=d_.p_bal, r2_keseimbangan=d_.r2_bal)
    out["pct_rata"] = 100 * a_ / out["rata_y"] if out["rata_y"] != 0 else np.nan
    P41["GRID"] = GRID_D83
    return out


def dl_rows(s: dict) -> list:
    d_, j = s["_D"], s["_j"]
    b_, Xt, AG = d_.stat_dl(d_.X_obs)
    Xs = Xt if AG is None else Xt - d_.P.Dt @ AG
    sw = np.sqrt(d_.P.w)
    se, G_ = cl_se(sw[:, None] * Xs, sw * (d_.Yt[:, j] - Xs @ b_[:, j]), d_.clus, len(d_.K))
    out = []
    for k, nm in enumerate(d_.K):
        dd0 = d_.B[:, k, j]
        out.append(dict(kode=s["kode"], keluarga=s["keluarga"], sumber=s["sumber"], tingkat=s["tingkat"], luaran=s["luaran"],
                        komponen=nm, b=float(b_[k, j]), se_kab=se[k],
                        p_ri=float((np.abs(dd0 - dd0.mean()) >= abs(b_[k, j] - dd0.mean()) - 1e-15).mean()),
                        rata_tarikan=dd0.mean(), sd_tarikan=dd0.std(ddof=1), sd_komponen=d_.sd[nm], n_unit=d_.nu,
                        n_obs=d_.n, n_kab=G_, tahun=",".join(map(str, d_.ylev))))
    return out


t1 = time.time()
ST = pd.DataFrame([static_row(s) for s in SPECS if s["model"] == "statis"])
DLT = pd.DataFrame([r for s in SPECS if s["model"] == "dl" for r in dl_rows(s)])
log.info(f"estimation block done ({len(ST)} static rows, {len(DLT)} distributed-lag rows, {time.time() - t1:.0f} s; "
         f"non-finite b: {int((~np.isfinite(ST.b)).sum() + (~np.isfinite(DLT.b)).sum())})")

# identity check (ii): D83 reference row vs p41_estimasi.csv
E41 = pd.read_csv(K.TAB / "p41_estimasi.csv").set_index("spek").loc["B11_N_C"]
rref = ST[ST.kolom == "rujukan_D83"].iloc[0]
check("(ii) D83 b = p41_estimasi B11_N_C", abs(rref.b - E41.b), 1e-9, True)
check("(ii) D83 se_kab = p41_estimasi B11_N_C", abs(rref.se_kab - E41.se_kab), 1e-9, True)
for c_ in ("p_ri", "lo_ri", "hi_ri", "p_ri_bersyarat", "lo_ri_bersyarat", "hi_ri_bersyarat"):
    check(f"(ii) D83 {c_} = p41_estimasi B11_N_C", abs(rref[c_] - E41[c_]), 1e-9, FULL)
log.info(f"D83 reference row (PODES, already seen): b {rref.b:.4f}, SE {rref.se_kab:.4f}, p RI {rref.p_ri:.4f}, "
         f"set [{rref.lo_ri:.3f}; {rref.hi_ri:.3f}], conditional p {rref.p_ri_bersyarat:.4f}")
CHKdf = pd.DataFrame(CHK)

if not FULL:
    log.info("SMOKE TEST: estimation code path ran on the pseudo catalogue; no coefficient of a new outcome is printed. "
             "Identity checks above; balance above (real observed catalogue).")
    if not os.environ.get("P47_UJI_DIR"):
        log.info("# done (smoke test)")
        sys.exit(0)
OUT_TAB = K.TAB if FULL else Path(os.environ["P47_UJI_DIR"])
OUT_QR = K.QR if FULL else Path(os.environ["P47_UJI_DIR"])
if not FULL:
    assert not str(OUT_TAB).startswith(str(K.V2)), "smoke-test outputs must stay outside the project"
    log.info(f"SMOKE TEST: WY, reading rules and writers run on the pseudo catalogue; files go to {OUT_TAB} only")

# ── Westfall-Young step-down max-|t| (main columns, same draws) ──────────────────────────────────────────────────
FAMS = {"K": ["K1", "K2", "K3", "K4", "K5", "K6"], "M1": ["lexp", "kerja_share", "tani_share", "food_share"],
        "M2": ["bs_any", "bs_pkh", "bs_kks", "bs_bpnt"], "M3": ["migran_kab_share"],
        "V": ["V1", "V2", "lantai_tanah", "atap_rapuh", "rumah_milik"]}


def main_spec(key: str) -> dict:
    c = [s for s in SPECS if s["model"] == "statis" and s["paparan"] == "promotor" and s["utama"]
         and (s["kode"] == key or (s["luaran"] == key and s["sumber"] == "susenas"))]
    assert len(c) == 1, key
    return c[0]


WYR = []
for fam, keys in FAMS.items():
    sps = [main_spec(k) for k in keys]
    rows_ = [ST[(ST.kode == s["kode"]) & (ST.luaran == s["luaran"]) & (ST.kolom == "utama") & (ST.paparan == "promotor")
                & (ST.bentuk == s["bentuk"])].iloc[0] for s in sps]
    Rm = np.column_stack([s["_D"].R[:, s["_j"]] for s in sps])
    sdn = Rm.std(axis=0, ddof=1)
    tobs = np.abs(np.array([r.b for r in rows_])) / sdn
    Tb = np.abs(Rm) / sdn
    order = np.argsort(-tobs)
    q = np.maximum.accumulate(Tb[:, order][:, ::-1], axis=1)[:, ::-1]
    pt = (q >= tobs[order][None, :] * (1 - 1e-12)).mean(0)
    padj = np.maximum.accumulate(pt)
    pw = np.empty(len(keys))
    pw[order] = padj
    for k, (s, r) in enumerate(zip(sps, rows_)):
        WYR.append(dict(keluarga=fam, kode=s["kode"], sumber=s["sumber"], luaran=s["luaran"], b=r.b, rata_y=r.rata_y,
                        pct_rata=r.pct_rata, t_nol=tobs[k], p_ri=r.p_ri, p_wy=pw[k], lo_ri=r.lo_ri, hi_ri=r.hi_ri, mde=r.mde))
WY = pd.DataFrame(WYR)


# ── reading rules and labels (section 6) ─────────────────────────────────────────────────────────────────────────
def strow(kode, luaran, kolom="utama", paparan="promotor", bentuk=None):
    m = (ST.kode == kode) & (ST.luaran == luaran) & (ST.kolom == kolom) & (ST.paparan == paparan)
    if bentuk is not None:
        m &= ST.bentuk == bentuk
    r = ST[m]
    return r.iloc[0] if len(r) else None


def dlF(kode, luaran):
    r = DLT[(DLT.kode == kode) & (DLT.luaran == luaran) & (DLT.komponen == "F")]
    return r.iloc[0] if len(r) else None


def excl(r) -> str:
    if not np.isfinite(r.lo_ri):
        return "himpunan RI kosong"
    return (f"efek < {r.lo_ri:.3f} atau > {r.hi_ri:.3f} tersingkir ({100 * r.lo_ri / r.rata_y:.1f}% dan "
            f"{100 * r.hi_ri / r.rata_y:.1f}% rata-rata)")


AT = []
k0 = strow("K0", "a_komunal", bentuk="biner_x100")
k0F = dlF("K0", "a_komunal")
pb0 = float(k0.p_keseimbangan)
r1 = bool(k0.b < 0 and k0.p_ri < 0.05 and k0F.p_ri >= 0.10 and pb0 >= 0.10)
r2 = bool(k0.b > 0 and k0.p_ri < 0.05)
r4 = bool(k0F.p_ri < 0.10 or pb0 < 0.10)
gagal = ", ".join(n for n, f in (("plasebo F", k0F.p_ri < 0.10), ("keseimbangan", pb0 < 0.10)) if f)
lab0 = "kausal di bawah asumsi desain" if (r1 or (r2 and not r4)) else "estimasi tidak cukup tepat untuk klaim kausal"
d17 = -0.17 * k0.rata_y
AT.append(dict(kode="K0", luaran="SNPK kecamatan a_komunal", aturan_1_mendukung_PODES=r1, aturan_2_berlawanan=r2,
               aturan_3_lainnya=not (r1 or r2), aturan_4_plasebo_atau_keseimbangan_gagal=r4, uji_gagal=gagal,
               p_ri=k0.p_ri, p_plasebo_F=k0F.p_ri, p_keseimbangan=pb0, label=lab0,
               rentang_tersingkir=excl(k0), himpunan_ri_menyingkirkan_minus17pct=bool(k0.lo_ri > d17),
               efek_minus17pct_pp=d17, mde_pap_pp=2.78, mde_skrip_pp=k0.mde))
for _, w_ in WY.iterrows():
    s = main_spec(w_.kode if w_.sumber != "susenas" else w_.luaran)
    r = strow(s["kode"], s["luaran"], bentuk=s["bentuk"])
    F = dlF(s["kode"], s["luaran"]) if not s["xs"] else None
    pF = np.nan if F is None else F.p_ri
    pb = r.get("p_keseimbangan", np.nan)
    mech = bool(w_.p_wy < 0.05 and np.isfinite(pF) and pF >= 0.10)
    d = dict(kode=s["kode"], luaran=s["luaran"], keluarga=w_.keluarga, p_ri=r.p_ri, p_wy=w_.p_wy, p_plasebo_F=pF,
             p_keseimbangan=pb, rentang_tersingkir=excl(r), mde=r.mde)
    if s["sumber"] == "susenas" and not s["xs"]:
        kb = bool(mech and np.isfinite(pb) and pb >= 0.10)
        d["label"] = "kausal bersyarat" if kb else "estimasi tidak cukup tepat untuk klaim kausal"
        if w_.keluarga in ("M1", "M2", "M3"):
            d["mekanisme"] = (f"konsisten dengan jalur {w_.keluarga}" if mech else "estimasi beserta MDE (syarat jalur tidak terpenuhi)")
    if s["kode"] == "V1":
        d["validasi"] = ("indeks tervalidasi oleh pelapor rumah tangga" if (r.b > 0 and r.p_ri < 0.05)
                         else "tidak tervalidasi (butir mencakup semua bencana alam)")
    if s["kode"] == "K2":
        d["catatan"] = "kurang daya (MDE relatif ACLED a_komunal 71%)"
    if s["sumber"] in ("acled", "susenas") and not s["xs"]:
        c19 = strow(s["kode"], s["luaran"], kolom="tanpa_2020_2022", bentuk=s["bentuk"])
        same = bool(np.sign(c19.b) == np.sign(r.b) and r.lo_ri <= c19.b <= r.hi_ri)
        d["tanpa_2020_2022_b"] = c19.b
        d["tidak_bergantung_covid"] = same
    AT.append(d)
ATdf = pd.DataFrame(AT)

# ── outputs ──────────────────────────────────────────────────────────────────────────────────────────────────────
du = shutil.disk_usage("/")
log.info(f"disk free {du.free / 1e9:.1f} GB before writing outputs")
ST.to_csv(OUT_TAB / "p47_statis.csv", index=False)
DLT.to_csv(OUT_TAB / "p47_dl.csv", index=False)
BAL.to_csv(OUT_TAB / "p47_keseimbangan.csv", index=False)
WY.to_csv(OUT_TAB / "p47_wy.csv", index=False)
ATdf.to_csv(OUT_TAB / "p47_aturan_baca.csv", index=False)
CHKdf.to_csv(OUT_TAB / "p47_cek_identitas.csv", index=False)
if FULL:                                                     # estimates are printed in the full run only
    with pd.option_context("display.width", 300, "display.max_rows", 600, "display.max_columns", 40,
                           "display.max_colwidth", 90):
        log.info("STATIC ESTIMATES (per SD of the recentred index; conflict in pp):\n"
                 + ST.drop(columns=["tahun"]).round(4).to_string(index=False))
        log.info("DISTRIBUTED LAG (per SD of each recentred component):\n"
                 + DLT.drop(columns=["tahun"]).round(4).to_string(index=False))
        log.info("WESTFALL-YOUNG (main columns):\n" + WY.round(4).to_string(index=False))
        log.info("READING RULES AND LABELS (section 6):\n" + ATdf.T.to_string())


# ── markdown summary ─────────────────────────────────────────────────────────────────────────────────────────────
def f(x, dgt=3):
    if isinstance(x, (bool, np.bool_)):
        return "ya" if x else "tidak"
    return "" if (x is None or (isinstance(x, float) and not np.isfinite(x))) else f"{x:,.{dgt}f}"


def tab(df: pd.DataFrame, cols: list, dgt=3) -> list:
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(f(r[c], dgt) if not isinstance(r[c], str) else r[c] for c in cols) + " |")
    return out


k0c = strow("K0", "a_komunal", kolom="utama", bentuk="biner_x100")
k0dl = DLT[(DLT.kode == "K0")]
L = ["# Hasil PAP v5 (gerbang G4)", "",
     f"Dibangun {time.strftime('%Y-%m-%d %H:%M')} oleh `1. dofiles/p47_pap5_estimasi.py` (sha256 {SCRIPT_SHA[:12]}…, "
     f"tercatat di `PAP_v5_kode.sha256`; log `2. log/p47_pap5_estimasi.log`). PAP `PAP_v5.md` sha256 {got_pap[:12]}…, "
     f"diperiksa sama dengan `PAP_v5.sha256`. Tarikan μ {NMU:,} (seed {SEED_MU}), RI {NRI:,} (seed {SEED_RI}), "
     "tarikan yang sama dengan D83. Semua hasil di bawah dilaporkan apa pun arahnya. Semua koefisien per SD indeks "
     "terekentering (z − μ) di sampel estimasi masing-masing; konflik dalam poin persen (indikator × 100), Susenas dalam "
     "satuan aslinya (pangsa 0–1, lexp log rupiah).", "",
     "## 1. Cek identitas", "",
     "Semua cek mengikat lolos (skrip berhenti bila tidak). Tabel lengkap: `5. output/tables/p47_cek_identitas.csv`.", ""]
L += tab(CHKdf.assign(lolos_s=CHKdf.lolos.map({True: "lolos", False: "GAGAL"})), ["cek", "nilai", "lolos_s"], 3)
L += ["", "## 2. K0: SNPK kecamatan, indikator ≥ 1 kejadian a_komunal (luaran primer, diuji sendirian)", "",
      f"Sampel {k0c.n_unit:,} kecamatan, {k0c.n_obs:,} kecamatan-tahun ({k0c.tahun.split(',')[0]}–{k0c.tahun.split(',')[-1]}), "
      f"{k0c.n_kab:,} klaster kabupaten; rata-rata luaran {k0c.rata_y:.2f}%.", "",
      f"β = {k0c.b:.3f} pp per SD ({k0c.pct_rata:.1f}% rata-rata), SE klaster kabupaten {k0c.se_kab:.3f}, "
      f"p RI {k0c.p_ri:.4f}, himpunan RI 95% [{k0c.lo_ri:.3f}; {k0c.hi_ri:.3f}] pp, p RI bersyarat {k0c.p_ri_bersyarat:.4f} "
      f"(himpunan bersyarat [{k0c.lo_ri_bersyarat:.3f}; {k0c.hi_ri_bersyarat:.3f}]). Keseimbangan gabungan: R² "
      f"{k0c.r2_keseimbangan:.4f}, p RI {k0c.p_keseimbangan:.4f}. Plasebo F (lag terdistribusi): β {k0F.b:.3f}, p RI {k0F.p_ri:.4f}. "
      f"MDE dari sebaran nol {k0c.mde:.2f} pp (PAP: 2,78).", "",
      f"Aturan baca §6: aturan 1 (mendukung PODES) {f(r1)}; aturan 2 (berlawanan) {f(r2)}; aturan 4 (plasebo atau "
      f"keseimbangan gagal) {f(r4)}{' (' + gagal + ')' if gagal else ''}. Label: **{lab0}**. {excl(k0c).capitalize()}. "
      f"Efek −17% rata-rata (besaran D83) = {d17:.2f} pp; himpunan RI "
      f"{'menyingkirkannya' if k0c.lo_ri > d17 else 'tidak menyingkirkannya'}.", "",
      "Lag terdistribusi K0 (per SD tiap komponen; C0 dilaporkan, tidak dipakai untuk aturan baca):", ""]
L += tab(k0dl, ["komponen", "b", "se_kab", "p_ri", "n_obs"], 3)
L += ["", "## 3. Keluarga sekunder: p RI mentah dan Westfall–Young", ""]
L += tab(WY, ["keluarga", "kode", "luaran", "b", "pct_rata", "p_ri", "p_wy", "lo_ri", "hi_ri", "mde"], 4)
L += ["", "## 4. Aturan baca dan label per luaran", ""]
L += tab(ATdf.fillna(""), [c for c in ["kode", "luaran", "p_ri", "p_wy", "p_plasebo_F", "p_keseimbangan", "label",
                                         "mekanisme", "validasi", "tidak_bergantung_covid", "catatan"] if c in ATdf], 4)
L += ["", "Rentang efek yang tersingkir (kolom utama):", ""]
L += [f"- {r.kode} {r.luaran}: {r.rentang_tersingkir}" for r in ATdf.itertuples()]
L += ["", "## 5. Semua estimasi statis (kolom utama, kepekaan §7, Allen, satuan deskriptif)", ""]
L += tab(ST, ["kode", "sumber", "tingkat", "luaran", "kolom", "bentuk", "paparan", "b", "se_kab", "p_ri", "lo_ri", "hi_ri",
              "p_ri_bersyarat", "rata_y", "n_unit", "n_obs"], 4)
L += ["", "## 6. Lag terdistribusi dan plasebo F (semua luaran panel, kolom utama)", ""]
L += tab(DLT, ["kode", "luaran", "komponen", "b", "se_kab", "p_ri", "n_obs"], 4)
L += ["", "## 7. Keseimbangan (§4.4)", ""]
L += tab(BAL[BAL.variabel == "R2_gabungan"], ["desain", "n_unit_balance", "statistik", "p_ri"], 4)
(OUT_QR / "hasil_pap_v5.md").write_text("\n".join(L) + "\n")
log.info("wrote 5. output/tables/p47_{statis,dl,keseimbangan,wy,aturan_baca,cek_identitas}.csv and quality_reports/hasil_pap_v5.md")
log.info("# done")
