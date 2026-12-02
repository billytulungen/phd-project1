"""
q36_covid.py  (v2_fable; deviation D153, logged BEFORE this code; EXPLORATORY)
------------
COVID-19 controls for the main outcome and the mechanism items, bases 2011 and 2018 (q32 units), PU040/PU025,
indices [9] PGA_SM and [10] MMI_SM, plain TWFE m_it = b * G_it / SD + controls + a_i + FE_t + e_it:
  V0 unit + province x wave (F2) = q34 / q34_lain exactly (gate);
  V1 V0 without wave 2021 (enumerated during the pandemic);
  V2 V0 + village COVID controls, unit-wave means of: COVID-19 outbreak (KLB) in the past year (2021 R709HK2,
     2024 R711HK2; 1 = yes) and asinh(number of COVID-19 patients) (R709HK3 / R711HK3; 0 when no outbreak, following
     the questionnaire skip); waves <= 2018 = 0 (structural: COVID-19 did not exist; PODES 2018 enumerated May 2018);
  V3 unit + DISTRICT x wave (absorbs PPKM levels set by kabupaten/kota and district COVID waves; Olken 2009 uses
     district x wave FE).
SD = q34 SD (population panel, waves >= base), kept fixed across variants; raw-unit b = b / SD also stored.
Diagnostic: TWFE of the COVID controls themselves on G (F2), to see whether they are post-treatment (bad controls).
Inference: CR1 clustered by kecamatan (2011 codes) and by kabupaten; p from t with G - 1 df.
Output: 5. output/tables/q36/q36_{hasil,cek}.csv; 2. log/q36_covid.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q36_covid.py"
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
ROOT = V2.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
OUT = TAB / "q36"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q36_covid")
log.info("# q36 started (D153)")
spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)
CEK = []
IDX = ["PGA_SM", "MMI_SM"]
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
BASES = [2011, 2018]
OUTC = ["y", "konflik_vil", "gotong_umum_mayoritas", "gotong_musibah_mayoritas", "internet_4g",
        "jalan_r4_tahun", "penerangan_jalan"]
CV = ["cov_klb", "cov_kasus"]


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def demean(cols, ui, gi, tol=1e-11, it=5000):
    """Alternating projections (as q34)."""
    nu, ng = np.bincount(ui), np.bincount(gi)
    R = cols.copy()
    for _ in range(it):
        prev = R.copy()
        R = R - np.vstack([np.bincount(ui, R[:, j], minlength=len(nu)) / nu for j in range(R.shape[1])]).T[ui]
        R = R - np.vstack([np.bincount(gi, R[:, j], minlength=len(ng)) / ng for j in range(R.shape[1])]).T[gi]
        if np.abs(R - prev).max() < tol:
            break
    return R


def ols_cl(y, X, cl):
    """OLS of demeaned y on demeaned X (first column = exposure); CR1 = G/(G-1) as q34; returns b, se, p, G, t975."""
    X = X.reshape(len(y), -1)
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    kk = np.unique(cl, return_inverse=True)[1]
    NG = kk.max() + 1
    S = np.vstack([np.bincount(kk, X[:, j] * e, minlength=NG) for j in range(X.shape[1])]).T
    V = XtXi @ (S.T @ S) @ XtXi * NG / (NG - 1)
    se = float(np.sqrt(V[0, 0]))
    return float(b[0]), se, float(2 * stats.t.sf(abs(b[0] / se), NG - 1)), NG, stats.t.ppf(0.975, NG - 1)


# ═════ COVID items (village) ═══════════════════════════════════════════════════════════════════════════════════
C = []
for w, (klb, kas) in {2021: ("r709hk2", "r709hk3"), 2024: ("r711hk2", "r711hk3")}.items():
    d = A2.load(w, [klb, kas])
    k, n = pd.to_numeric(d[klb], errors="coerce"), pd.to_numeric(d[kas], errors="coerce")
    log.info(f"{w} {klb}: {k.value_counts(dropna=False).to_dict()}; {kas} among KLB=1: n {int(n[k == 1].notna().sum())}, "
             f"p50 {n[k == 1].median()}, maks {n.max()}; {kas} non-missing when KLB!=1: {int(n[k != 1].notna().sum())}")
    cek(f"C0 {w} KLB codes in {{1,2}}", sorted(k.dropna().unique().tolist()), set(k.dropna().unique()) <= {1, 2})
    o = pd.DataFrame(index=d.index)
    o["cov_klb"] = np.where(k == 1, 1.0, np.where(k == 2, 0.0, np.nan))
    o["cov_kasus"] = np.where(k == 1, np.arcsinh(n.where(n < 9999)), np.where(k == 2, 0.0, np.nan))
    o["wave"] = w
    C.append(o.reset_index())
C = pd.concat(C, ignore_index=True)
C["code"] = C.code.astype(str).str.zfill(10)
log.info("COVID share with outbreak by wave: " + C.groupby("wave").cov_klb.mean().round(3).to_dict().__repr__())

# ═════ items and units (as q34) ═══════════════════════════════════════════════════════════════════════════════
XW = pd.read_parquet(CLEAN / "q32_crosswalk_basis.parquet")
SATB = pd.read_parquet(CLEAN / "q32_satuan_basis.parquet")
PAP = pd.read_parquet(CLEAN / "q32_paparan_basis.parquet")
VI = pd.read_parquet(CLEAN / "q33_butir_desa.parquet", columns=["wave", "code", "conf_any", "konflik_vil",
                     "gotong_umum_mayoritas", "gotong_musibah_mayoritas", "internet_4g"])
VI = (VI.merge(pd.read_parquet(CLEAN / "q35_butir_lain.parquet", columns=["wave", "code", "jalan_r4_tahun", "penerangan_jalan"]),
               on=["wave", "code"], how="outer", validate="1:1")
      .merge(C, on=["wave", "code"], how="left", validate="1:1"))
for c in CV:                                                       # structural zero before the pandemic
    VI.loc[VI.wave <= 2018, c] = 0.0
ITEMS = [c for c in VI.columns if c not in ("wave", "code", "conf_any")]
Q34 = pd.concat([pd.read_csv(TAB / "q34/q34_hasil.csv"), pd.read_csv(TAB / "q34_lain/q34_hasil.csv")], ignore_index=True)
R = []
for b in BASES:
    W = [w for w in U.WAVES if w >= b]
    S = SATB[(SATB.basis == b) & SATB.balanced & SATB.located].set_index("unit_id")
    x = XW[(XW.basis == b) & XW.wave.isin(W) & XW.unit_id.isin(S.index)].merge(VI, on=["wave", "code"], how="left", validate="1:1")
    g = x.groupby(["unit_id", "wave"])
    nn, one, cnt = g.size(), g.conf_any.max(), g.conf_any.count()
    UW = g[ITEMS].mean()
    UW["y"] = 100 * one.where((one == 1) | (cnt == nn))
    UW = UW.reset_index().merge(PAP[PAP.basis == b].drop(columns="basis"), on=["unit_id", "wave"], how="left", validate="1:1")
    UW = UW.join(S[["prov", "kab", "kec", "pu040", "pu025"]], on="unit_id")
    UW["pulau"] = [PULAU[p_[0]] for p_ in UW.prov]
    cvm = UW[UW.wave >= 2021][CV].notna().mean().round(4).to_dict()
    log.info(f"base {b}: COVID controls non-missing share (2021+ unit-waves): {cvm}")
    for pop in ("PU040", "PU025"):
        P = UW[UW[pop.lower()].astype(bool)]
        SD = {k: P[f"G_{k}"].std(ddof=1) for k in IDX}
        for oc in OUTC + CV:
            for var in (["V0", "V1", "V2", "V3"] if oc in OUTC else ["V0"]):
                d = P[P[oc].notna()]
                if var == "V1":
                    d = d[d.wave != 2021]
                if var == "V2":
                    d = d[d[CV].notna().all(axis=1)]
                if d.wave.nunique() < 2:
                    continue
                ui = np.unique(d.unit_id, return_inverse=True)[1]
                fe = (d.kab if var == "V3" else d.prov) + "_" + d.wave.astype(str)
                gi = np.unique(fe, return_inverse=True)[1]
                ctrl = [d[c].to_numpy(float) for c in CV] if var == "V2" else []
                for k in IDX:
                    A = demean(np.column_stack([d[oc].to_numpy(float), d[f"G_{k}"].to_numpy(float) / SD[k]] + ctrl), ui, gi)
                    bk, sk, pk, nk, tk = ols_cl(A[:, 0], A[:, 1:], d.kec.to_numpy())
                    _, sb, pb, nb, _ = ols_cl(A[:, 0], A[:, 1:], d.kab.to_numpy())
                    W_ = sorted(d.wave.unique())
                    R.append(dict(basis=b, populasi=pop, luaran=oc, varian=var, indeks=k, gelombang="-".join(map(str, W_)),
                                  n_obs=len(d), n_satuan=d.unit_id.nunique(), n_kec=nk, n_kab=nb, rata=float(d[oc].mean()),
                                  sd_g=SD[k], b=bk, b_mentah=bk / SD[k], se_kec=sk, p_kec=pk, ci_bawah=bk - tk * sk,
                                  ci_atas=bk + tk * sk, se_kab=sb, p_kab=pb))
D = pd.DataFrame(R)

# ═════ gate: V0 = q34 / q34_lain (F2) ══════════════════════════════════════════════════════════════════════════
for r in D[(D.varian == "V0") & D.luaran.isin(OUTC)].itertuples():
    q = Q34[(Q34.basis == r.basis) & (Q34.populasi == r.populasi) & (Q34.luaran == r.luaran) & (Q34.indeks == r.indeks) & (Q34.spek == 2)]
    q = q.iloc[0]
    cek(f"G0 {r.basis} {r.populasi} {r.luaran} {r.indeks} = q34", f"b {r.b:.8f} vs {q.b:.8f}; se_kab {r.se_kab:.8f} vs {q.se_kab:.8f}",
        abs(r.b - q.b) < 1e-8 and abs(r.se_kab - q.se_kab) < 1e-7)

D.to_csv(OUT / "q36_hasil.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "q36_cek.csv", index=False)
sel = D[(D.indeks == "MMI_SM") & (D.populasi == "PU040")].copy()
sel["c"] = sel.apply(lambda r: f"{r.b:+.2f} ({r.se_kec:.2f}) pk{r.p_kec:.3f} pK{r.p_kab:.3f} n{r.n_satuan}", axis=1)
with pd.option_context("display.width", 300, "display.max_rows", 200, "display.max_colwidth", 45):
    for b in BASES:
        log.info(f"LOCKED SUMMARY base {b} (index 10, PU040; per SD; pk = kecamatan, pK = kabupaten):\n"
                 + sel[sel.basis == b].pivot(index="luaran", columns="varian", values="c").to_string())
log.info(f"checks: {len(CEK)} passed; rows {len(D):,}; sha256 {K.sha256(OUT / 'q36_hasil.csv')}\n# done (D153)")
