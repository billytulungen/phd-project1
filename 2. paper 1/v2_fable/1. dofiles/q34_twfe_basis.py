"""
q34_twfe_basis.py  (v2_fable; deviation D151, logged BEFORE this code; EXPLORATORY)
-----------------
Plain TWFE of the main outcome and all mechanism items on ShakeMap exposure, for every base year (2005, 2011, 2014, 2018):
  m_it = b * G_it / SD + a_i + l_{g(i)t} + e_it, waves >= base where the item exists;
  indices [9] PGA_SM, [10] MMI_SM; FE F1 unit + wave, F3 unit + island x wave, F2 unit + province x wave;
  populations PU040 / PU025 (PU 2010 v2 majority rule) and SEMUA, balanced and located units of the base (q32).
Unit-wave outcome: mean over answering member villages (items, as q25); y = q01b strict any-member rule on conf_any.
SD = SD of G over the population panel of the base (waves >= base). Inference: CLUSTERED BY KECAMATAN (2011 codes;
Billy's choice for this analysis), CR1, p from t with G - 1 df; district-clustered SE reported alongside.
GATE C4 (base 2011): y = q30 (b and district SE), selected items = q25_v2 / q27_v2 / q28_v2.
Output: 5. output/tables/q34/q34_{hasil,cek}.csv; 2. log/q34_twfe_basis.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q34_twfe_basis.py"
"""
import os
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
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
BUTIR = os.environ.get("Q34_BUTIR")          # D152: optional extra item file (q35); default = q33 items
OUT = TAB / os.environ.get("Q34_OUT", "q34")
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q34_twfe_basis" + ("" if BUTIR is None else "_" + Path(BUTIR).stem))
log.info("# q34 started (D151)")
CEK = []
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
BASES = [2005, 2011, 2014, 2018]


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def demean(cols, ui, gi, tol=1e-11, it=5000):
    nu, ng = np.bincount(ui), np.bincount(gi)
    R = cols.copy()
    for _ in range(it):
        prev = R.copy()
        R = R - np.vstack([np.bincount(ui, R[:, j], minlength=len(nu)) / nu for j in range(R.shape[1])]).T[ui]
        R = R - np.vstack([np.bincount(gi, R[:, j], minlength=len(ng)) / ng for j in range(R.shape[1])]).T[gi]
        if np.abs(R - prev).max() < tol:
            break
    return R


def ols_cl(y, x, cl):
    b = float(x @ y / (x @ x))
    e = y - b * x
    kk = np.unique(cl, return_inverse=True)[1]
    NG = kk.max() + 1
    sc = np.bincount(kk, x * e, minlength=NG)
    se = float(np.sqrt((sc @ sc) / (x @ x) ** 2 * NG / (NG - 1)))
    return b, se, float(2 * stats.t.sf(abs(b / se), NG - 1)), NG, stats.t.ppf(0.975, NG - 1)


XW = pd.read_parquet(CLEAN / "q32_crosswalk_basis.parquet")
SATB = pd.read_parquet(CLEAN / "q32_satuan_basis.parquet")
PAP = pd.read_parquet(CLEAN / "q32_paparan_basis.parquet")
VI = pd.read_parquet(CLEAN / "q33_butir_desa.parquet")
if BUTIR is not None:                       # y (conf_any) from q33, items from the extra file only
    VI = VI[["wave", "code", "conf_any"]].merge(pd.read_parquet(CLEAN / BUTIR), on=["wave", "code"], how="outer", validate="1:1")
    log.info(f"items from {BUTIR}; output {OUT.name}")
ITEMS = [c for c in VI.columns if c not in ("wave", "code", "conf_any")]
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
    assert UW[["G_PGA_SM", "G_MMI_SM"]].notna().all().all()
    log.info(f"base {b}: {S.shape[0]:,} balanced & located units; PU040 {int(S.pu040.sum()):,}; PU025 {int(S.pu025.sum()):,}; "
             f"kecamatan {S.kec.nunique():,}; kabupaten {S.kab.nunique()}")
    for pop, mask in (("PU040", UW.pu040), ("PU025", UW.pu025), ("SEMUA", pd.Series(True, index=UW.index))):
        P = UW[mask.astype(bool)]
        SD = {k: P[f"G_{k}"].std(ddof=1) for k in IDX}
        for oc in ["y"] + ITEMS:
            d = P[P[oc].notna()]
            waves = sorted(d.wave.unique())
            if len(waves) < 2:
                continue
            ui = np.unique(d.unit_id, return_inverse=True)[1]
            grp = {1: d.wave.astype(str), 3: d.pulau + "_" + d.wave.astype(str), 2: d.prov + "_" + d.wave.astype(str)}
            for sp in SPECS:
                gi = np.unique(grp[sp], return_inverse=True)[1]
                A = demean(np.column_stack([d[oc].to_numpy(float)] + [d[f"G_{k}"].to_numpy(float) / SD[k] for k in IDX]), ui, gi)
                for j, k in enumerate(IDX, start=1):
                    bk, sk, pk, nk, tk = ols_cl(A[:, 0], A[:, j], d.kec.to_numpy())
                    _, sb, pb, nb, _ = ols_cl(A[:, 0], A[:, j], d.kab.to_numpy())
                    R.append(dict(basis=b, populasi=pop, luaran=oc, gelombang=f"{waves[0]}-{waves[-1]}", n_gel=len(waves),
                                  n_obs=len(d), n_satuan=d.unit_id.nunique(), n_kec=nk, n_kab=nb, rata=float(d[oc].mean()),
                                  indeks=k, spek=sp, efek_tetap=SPECS[sp], sd_g=SD[k], b=bk, se_kec=sk, p_kec=pk,
                                  ci_bawah=bk - tk * sk, ci_atas=bk + tk * sk, se_kab=sb, p_kab=pb))
D = pd.DataFrame(R)

# ═════ GATE C4 (base 2011) ════════════════════════════════════════════════════════════════════════════════════
d11 = D[D.basis == 2011]
Q30 = pd.read_csv(TAB / "q30/q30_twfe.csv")
for r in Q30[Q30.indeks.isin(IDX)].itertuples():
    a = d11[(d11.luaran == "y") & (d11.populasi == r.populasi) & (d11.indeks == r.indeks) & (d11.spek == r.spek)].iloc[0]
    cek(f"C4 y {r.populasi} {r.indeks} spek {r.spek} = q30", f"b {a.b:.8f} vs {r.b:.8f}; se_kab {a.se_kab:.8f} vs {r.se_kab:.8f}",
        abs(a.b - r.b) < 1e-8 and abs(a.se_kab - r.se_kab) < 1e-7)
for fn, items in (("q25_v2/q25_hasil.csv", ["konflik_vil", "kej_theft", "kam_regu", "sktm_asinh"]),
                  ("q27_v2/q27_hasil.csv", ["gotong_umum_mayoritas", "musy_n"]), ("q28_v2/q28_luaran.csv", ["internet_4g", "bts_ada"])):
    Q = pd.read_csv(TAB / fn)
    for r in Q[Q.luaran.isin([i for i in items if i in ITEMS]) & Q.indeks.isin(IDX)].itertuples():
        a = d11[(d11.luaran == r.luaran) & (d11.populasi == r.populasi) & (d11.indeks == r.indeks) & (d11.spek == r.spek)].iloc[0]
        cek(f"C4 {r.luaran} {r.populasi} {r.indeks} spek {r.spek} = {fn.split('/')[0]}", f"b {a.b:.8f} vs {r.b:.8f}",
            abs(a.b - r.b) < 1e-8 and abs(a.se_kab - r.se_kab) < 1e-7)

D.to_csv(OUT / "q34_hasil.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "q34_cek.csv", index=False)
sel = D[(D.indeks == "MMI_SM") & (D.spek == 2) & (D.populasi == "PU040")].copy()
sel["c"] = sel.apply(lambda r: f"{r.b:+.2f} ({r.se_kec:.2f}) p{r.p_kec:.2f} n{r.n_satuan}", axis=1)
with pd.option_context("display.width", 260, "display.max_rows", 200, "display.max_colwidth", 40):
    log.info("LOCKED SUMMARY (index 10, F2, PU040; SE kecamatan):\n" + sel.pivot(index="luaran", columns="basis", values="c").to_string())
log.info(f"checks: {len(CEK)} passed; rows {len(D):,}")
for f in ("hasil", "cek"):
    log.info(f"output q34_{f}.csv sha256 {K.sha256(OUT / f'q34_{f}.csv')}")
log.info("# done (D151)")
