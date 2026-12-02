"""
q28_sinyal_bts.py  (v2_fable; deviation D148, logged BEFORE this code; EXPLORATORY)
-----------------
Adoption of Yudhistira et al. (2021, Conflict, Security & Development): mobile signal eases coordination of local conflict.
(A) Outcomes: BTS present, any mobile signal, strong signal (2011-2024); 4G signal and most residents use a phone
    (2018-2024); plain TWFE as q25 (indices [9] PGA_SM, [10] MMI_SM; FE F1/F3/F2; populations KRB/PU040/PU025/SEMUA;
    unit-wave mean over answering member villages x100; district-clustered SE CR1, p from t with G - 1 df).
(B) Heterogeneity as q26: y and inter-village fights on Gs and Gs x Z, Z = share of 2011 member villages with strong
    signal / with a BTS tower, standardised over the units in the sample; effects at the 25th and 75th percentile of Z.
Check: y without interaction = q24.
Output: 5. output/tables/q28/q28_{luaran,heterogen,cek}.csv; 2. log/q28_sinyal_bts.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q28_sinyal_bts.py"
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
V2SET = __import__("os").environ.get("POP_SET") == "v2"          # D150: PU v2 populations, KRB dropped
OUT = TAB / ("q28_v2" if V2SET else "q28")
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q28_sinyal_bts")
log.info("# q28 started (D148)")
spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def ind(cond, valid):
    return pd.Series(np.where(valid, cond.astype(float), np.nan), index=cond.index)


# ═════ village items ══════════════════════════════════════════════════════════════════════════════════════════
RAW = {2011: ["r1007a", "r1007b"], 2014: ["r1005a", "r1005b"], 2018: ["r1005a", "r1005c", "r1005d", "r1003b"],
       2021: ["r1005a", "r1005c", "r1005d", "r1003b"], 2024: ["r1005a", "r1005c", "r1005d", "r1003b"]}
V = []
for w, cols in RAW.items():
    d = A2.load(w, cols)
    miss = [c for c in cols if c not in d.columns]
    cek(f"C0 {w} columns present", miss or "none", not miss)
    n = {c: pd.to_numeric(d[c], errors="coerce") for c in cols}
    o = pd.DataFrame(index=d.index)
    if w in (2011, 2014):
        a, b = (n["r1007a"], n["r1007b"]) if w == 2011 else (n["r1005a"], n["r1005b"])
        o["bts_ada"] = ind(a == 1, a.isin([1, 2]))
        o["sinyal_ada"] = ind(b.isin([1, 2]), b.isin([0, 1, 2]))
        o["sinyal_kuat"] = ind(b == 2, b.isin([0, 1, 2]))
    else:
        a, c, g, h = n["r1005a"], n["r1005c"], n["r1005d"], n["r1003b"]
        o["bts_ada"] = ind(a > 0, a.notna())
        o["sinyal_ada"] = ind(c.isin([1, 2, 3]), c.isin([1, 2, 3, 4]))
        o["sinyal_kuat"] = ind(c.isin([1, 2]), c.isin([1, 2, 3, 4]))
        o["internet_4g"] = ind(g == 1, g.isin([0, 1, 2, 3, 4]) | (c == 4))
        o["hp_mayoritas"] = ind(h == 1, h.isin([1, 2, 3]))
    o["wave"] = w
    V.append(o.reset_index())
V = pd.concat(V, ignore_index=True)
OUTC = ["bts_ada", "sinyal_ada", "sinyal_kuat", "internet_4g", "hp_mayoritas"]
for c in OUTC:
    V[c] = 100 * V[c]
V["code"] = V.code.astype(str).str.zfill(10)
C = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
C = C[C.has_podes].copy()
C["code"] = C.code.astype(str).str.zfill(10)
M = C.merge(V, on=["wave", "code"], how="left", validate="1:1")
cov = M.groupby("wave")[OUTC].apply(lambda x: x.notna().mean()).T.round(3)
mean_ = M.groupby("wave")[OUTC].mean().T.round(1)
log.info("village coverage by wave:\n" + cov.to_string() + "\nvillage means (%) by wave:\n" + mean_.to_string())
UW = M.groupby(["unit11_id", "wave"])[OUTC].mean().reset_index()
Z = M[M.wave == 2011].groupby("unit11_id")[["sinyal_kuat", "bts_ada"]].mean() / 100
Z.columns = ["Z_sinyal_kuat_2011", "Z_bts_2011"]

# ═════ estimation ═════════════════════════════════════════════════════════════════════════════════════════════
POPS = {"KRB": "q06_indeks_2011.parquet", "PU040": "q15_indeks_pu2010_ge040.parquet",
        "PU025": "q15_indeks_pu2010_ge025.parquet", "SEMUA": "q17_indeks_semua.parquet"}
if V2SET:
    POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet", "SEMUA": "q17_indeks_semua.parquet"}
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab"]).set_index("unit11_id")
Q24 = pd.read_csv(TAB / ("q30/q30_twfe.csv" if V2SET else "q24/q24_twfe.csv"))
M25 = pd.read_parquet(CLEAN / "q25_mekanisme_satuan.parquet", columns=["unit11_id", "wave", "konflik_vil"])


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


def ols_cl(y, X, kab):
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    kk = np.unique(kab, return_inverse=True)[1]
    NG = kk.max() + 1
    Sg = np.column_stack([np.bincount(kk, X[:, j] * e, minlength=NG) for j in range(X.shape[1])])
    return b, XtXi @ (Sg.T @ Sg) @ XtXi * NG / (NG - 1), NG


pv = lambda est, se, NG: float(2 * stats.t.sf(abs(est / se), NG - 1))  # noqa: E731
RA, RB = [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    S = SAT.reindex(Q.unit11_id)
    Q["prov"], Q["kab"] = S.prov.astype(str).to_numpy(), S.kab.astype(str).to_numpy()
    Q["pulau"] = [PULAU[p_[0]] for p_ in Q.prov]
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}
    Q = Q.merge(UW, on=["unit11_id", "wave"], how="left", validate="1:1").merge(M25, on=["unit11_id", "wave"], how="left",
                                                                                 validate="1:1").join(Z, on="unit11_id")
    log.info(f"{pop}: {Q.unit11_id.nunique():,} units; Z coverage {Q.drop_duplicates('unit11_id')[list(Z.columns)].notna().mean().round(4).to_dict()}")
    # (A) outcomes, plus y check
    for oc in ["y"] + OUTC:
        d = Q[Q[oc].notna()]
        ui = np.unique(d.unit11_id, return_inverse=True)[1]
        grp = {1: d.wave.astype(str), 3: d.pulau + "_" + d.wave.astype(str), 2: d.prov + "_" + d.wave.astype(str)}
        waves = sorted(d.wave.unique())
        for sp in SPECS:
            gi = np.unique(grp[sp], return_inverse=True)[1]
            A = demean(np.column_stack([d[oc].to_numpy(float)] + [d[f"G_{k}"].to_numpy(float) / SD[k] for k in IDX]), ui, gi)
            for j, k in enumerate(IDX, start=1):
                b, V_, NG = ols_cl(A[:, 0], A[:, [j]], d.kab.to_numpy())
                se = float(np.sqrt(V_[0, 0]))
                if oc == "y":
                    r = Q24[(Q24.populasi == pop) & (Q24.indeks == k) & (Q24.spek == sp)].iloc[0]
                    cek(f"C1 {pop} {k} spek {sp} y = q24", f"b {b[0]:.8f} vs {r.b:.8f}", abs(b[0] - r.b) < 1e-8 and abs(se - r.se_kab) < 1e-7)
                    continue
                RA.append(dict(populasi=pop, luaran=oc, gelombang=f"{waves[0]}-{waves[-1]}", n_satuan=d.unit11_id.nunique(), n_kab=NG,
                               rata=float(d[oc].mean()), indeks=k, spek=sp, efek_tetap=SPECS[sp], b=float(b[0]), se_kab=se,
                               p_t_kab=pv(b[0], se, NG)))
    # (B) heterogeneity
    for oc in ["y", "konflik_vil"]:
        for mz in Z.columns:
            d = Q[Q[oc].notna() & Q[mz].notna()].copy()
            zu = d.drop_duplicates("unit11_id")[mz]
            mu_, sd_ = zu.mean(), zu.std(ddof=1)
            d["z"] = (d[mz] - mu_) / sd_
            z25, z75 = ((zu - mu_) / sd_).quantile([0.25, 0.75]).to_numpy()
            ui = np.unique(d.unit11_id, return_inverse=True)[1]
            grp = {1: d.wave.astype(str), 3: d.pulau + "_" + d.wave.astype(str), 2: d.prov + "_" + d.wave.astype(str)}
            for sp in SPECS:
                gi = np.unique(grp[sp], return_inverse=True)[1]
                cols = [d[oc].to_numpy(float)]
                for k in IDX:
                    gs = d[f"G_{k}"].to_numpy(float) / SD[k]
                    cols += [gs, gs * d.z.to_numpy()]
                A = demean(np.column_stack(cols), ui, gi)
                for j, k in enumerate(IDX):
                    b, V_, NG = ols_cl(A[:, 0], A[:, [1 + 2 * j, 2 + 2 * j]], d.kab.to_numpy())
                    row = dict(populasi=pop, luaran=oc, moderator=mz, indeks=k, spek=sp, efek_tetap=SPECS[sp],
                               n_satuan=d.unit11_id.nunique(), n_kab=NG, rata=float(d[oc].mean()), z_mean_raw=mu_, z_sd_raw=sd_,
                               z25_raw=mu_ + z25 * sd_, z75_raw=mu_ + z75 * sd_)
                    for nm, w_ in (("b_rata", [1.0, 0.0]), ("g_interaksi", [0.0, 1.0]), ("b_p25", [1.0, z25]), ("b_p75", [1.0, z75])):
                        w_ = np.array(w_)
                        est, se = float(w_ @ b), float(np.sqrt(w_ @ V_ @ w_))
                        row.update({nm: est, f"se_{nm}": se, f"p_{nm}": pv(est, se, NG)})
                    RB.append(row)

DA, DB = pd.DataFrame(RA), pd.DataFrame(RB)
DA.to_csv(OUT / "q28_luaran.csv", index=False)
DB.to_csv(OUT / "q28_heterogen.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "q28_cek.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 300):
    log.info("LOCKED SUMMARY A (F2):\n" + DA[DA.spek == 2][["populasi", "indeks", "luaran", "gelombang", "rata", "b", "se_kab", "p_t_kab"]]
             .round(4).to_string(index=False))
    log.info("LOCKED SUMMARY B (F2):\n" + DB[DB.spek == 2][["populasi", "luaran", "moderator", "indeks", "b_rata", "g_interaksi",
                                                              "se_g_interaksi", "p_g_interaksi", "b_p25", "b_p75"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed")
for f in ("luaran", "heterogen", "cek"):
    log.info(f"output q28_{f}.csv sha256 {K.sha256(OUT / f'q28_{f}.csv')}")
log.info("# done (D148)")
