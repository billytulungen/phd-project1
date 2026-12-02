"""
q26_heterogenitas_etnis.py  (v2_fable; deviation D146, logged BEFORE this code)
--------------------------
Heterogeneity of the plain-TWFE exposure effect (q24 specification) by ethnic diversity:
  y_it = b * Gs_it + g * Gs_it * Z_i + a_i + l_{g(i)t} + e_it,  Gs = G / SD(G of the population panel),
  Z = time-invariant moderator standardised over the units in the estimation sample (mean 0, SD 1).
Moderators: Z1 share of 2011 member villages that are multi-ethnic (PODES 2011 R806; registered moderator 2 of the
v2 framework); Z2 ethnic fractionalization F2010 and Z3 polarization P2010_delta0p05 from the local Bazzi district file
(2000 Census, 2010 district boundaries). Indices [9] PGA_SM and [10] MMI_SM; FE F1 / F3 / F2; populations KRB, PU040,
PU025, SEMUA. Outcomes: y (mass fight, unit any-member rule as q01b), and unit means of inter-ethnic and inter-village
fights from q25. District-clustered SE (CR1), p from t with G - 1 df; effects at the 25th and 75th percentile of Z
from the clustered covariance.
Check: the no-interaction coefficient of y on the full population sample equals q24.
Output: 5. output/tables/q26/q26_{hasil,cek}.csv; 2. log/q26_heterogenitas_etnis.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q26_heterogenitas_etnis.py"
"""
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
OUT = TAB / ("q26_v2" if V2SET else "q26")
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q26_heterogenitas_etnis")
log.info("# q26 started (D146)")

POPS = {"KRB": "q06_indeks_2011.parquet", "PU040": "q15_indeks_pu2010_ge040.parquet",
        "PU025": "q15_indeks_pu2010_ge025.parquet", "SEMUA": "q17_indeks_semua.parquet"}
if V2SET:
    POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet", "SEMUA": "q17_indeks_semua.parquet"}
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
OUTC = {"y": "Perkelahian massal (utama)", "konflik_eth": "Perkelahian antarsuku", "konflik_vil": "Perkelahian antar desa"}
MODS = {"Z1_desa_multietnis": "Pangsa desa multietnis 2011 (PODES; terdaftar)",
        "Z2_F_bazzi": "Fraksionalisasi etnis F (Bazzi, Sensus 2000, batas 2010)",
        "Z3_P_bazzi": "Polarisasi etnis P, delta 0,05 (Bazzi)"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


# ═════ moderators ═════════════════════════════════════════════════════════════════════════════════════════════
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab"]).set_index("unit11_id")
SAT["kab"] = SAT.kab.astype(str).str.zfill(4)
C = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
C = C[C.has_podes & (C.wave == 2011)].copy()
C["code"] = C.code.astype(str).str.zfill(10)
T = pd.read_parquet(ROOT / "4. cleandata/podes_desa_tambahan.parquet", columns=["wave", "code", "multi_ethnic"])
T = T[T.wave == 2011].copy()
T["code"] = T.code.astype(str).str.zfill(10)
assert T.multi_ethnic.dropna().isin([0, 1]).all()
Z1 = C.merge(T, on=["wave", "code"], how="left", validate="1:1").groupby("unit11_id").multi_ethnic.mean()
B = pd.read_stata("/Users/billytulungen/PhD Project/0. dataset/replikasi/Bazzi/All2010Kab_Polarization_wdistances.dta",
                  columns=["id_dec10", "F2010", "P2010_delta0p05"])
B["kab"] = B.id_dec10.astype(int).astype(str).str.zfill(4)
assert B.kab.is_unique
ZK = SAT[["kab"]].reset_index().merge(B[["kab", "F2010", "P2010_delta0p05"]], on="kab", how="left", validate="m:1").set_index("unit11_id")
ZZ = pd.DataFrame({"Z1_desa_multietnis": Z1, "Z2_F_bazzi": ZK.F2010, "Z3_P_bazzi": ZK.P2010_delta0p05})
log.info("moderator coverage over all q01 units: " + str(ZZ.notna().mean().round(4).to_dict()))
log.info("Bazzi rows with F missing by province: " + str(B[B.F2010.isna()].kab.str[:2].value_counts().to_dict()))

M25 = pd.read_parquet(CLEAN / "q25_mekanisme_satuan.parquet", columns=["unit11_id", "wave", "konflik_eth", "konflik_vil"])
Q24 = pd.read_csv(TAB / ("q30/q30_twfe.csv" if V2SET else "q24/q24_twfe.csv"))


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
    V = XtXi @ (Sg.T @ Sg) @ XtXi * NG / (NG - 1)
    return b, V, NG


R = []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    S = SAT.reindex(Q.unit11_id)
    Q["prov"], Q["kab"] = S.prov.astype(str).to_numpy(), S.kab.to_numpy()
    Q["pulau"] = [PULAU[p_[0]] for p_ in Q.prov]
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}
    Q = Q.merge(M25, on=["unit11_id", "wave"], how="left", validate="1:1")
    Q = Q.join(ZZ, on="unit11_id")
    log.info(f"{pop}: {Q.unit11_id.nunique():,} units; moderator coverage (units): "
             + str(Q.drop_duplicates("unit11_id")[list(MODS)].notna().mean().round(4).to_dict()))
    # check: no interaction, full sample, y = q24
    for k in IDX:
        for sp in SPECS:
            grp = {1: Q.wave.astype(str), 3: Q.pulau + "_" + Q.wave.astype(str), 2: Q.prov + "_" + Q.wave.astype(str)}[sp]
            ui = np.unique(Q.unit11_id, return_inverse=True)[1]
            gi = np.unique(grp, return_inverse=True)[1]
            A = demean(np.column_stack([Q.y.to_numpy(float), Q[f"G_{k}"].to_numpy(float) / SD[k]]), ui, gi)
            b, V, NG = ols_cl(A[:, 0], A[:, 1:], Q.kab.to_numpy())
            r = Q24[(Q24.populasi == pop) & (Q24.indeks == k) & (Q24.spek == sp)].iloc[0]
            cek(f"C1 {pop} {k} spek {sp} no-interaction = q24", f"b {b[0]:.8f} vs {r.b:.8f}; se {np.sqrt(V[0, 0]):.8f} vs {r.se_kab:.8f}",
                abs(b[0] - r.b) < 1e-8 and abs(np.sqrt(V[0, 0]) - r.se_kab) < 1e-7)
    for oc in OUTC:
        for mz in MODS:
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
                    X = A[:, [1 + 2 * j, 2 + 2 * j]]
                    b, V, NG = ols_cl(A[:, 0], X, d.kab.to_numpy())
                    tq = lambda est, se: (est, se, float(2 * stats.t.sf(abs(est / se), NG - 1)))  # noqa: E731
                    row = dict(populasi=pop, luaran=oc, nama_luaran=OUTC[oc], moderator=mz, nama_moderator=MODS[mz], indeks=k,
                               nama_indeks=IDX[k], spek=sp, efek_tetap=SPECS[sp], n_obs=len(d), n_satuan=d.unit11_id.nunique(),
                               n_kab=NG, rata=float(d[oc].mean()), z_mean_raw=mu_, z_sd_raw=sd_, z25=z25, z75=z75,
                               z25_raw=mu_ + z25 * sd_, z75_raw=mu_ + z75 * sd_)
                    for nm, w in (("b_rata", np.array([1.0, 0.0])), ("g_interaksi", np.array([0.0, 1.0])),
                                  ("b_p25", np.array([1.0, z25])), ("b_p75", np.array([1.0, z75]))):
                        est, se, p = tq(float(w @ b), float(np.sqrt(w @ V @ w)))
                        row.update({nm: est, f"se_{nm}": se, f"p_{nm}": p})
                    R.append(row)

D = pd.DataFrame(R)
D.to_csv(OUT / "q26_hasil.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "q26_cek.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 200):
    sel = D[(D.luaran == "y") & (D.spek == 2)]
    log.info("LOCKED SUMMARY (y, F2):\n" + sel[["populasi", "moderator", "indeks", "n_satuan", "b_rata", "p_b_rata", "g_interaksi",
                                                "se_g_interaksi", "p_g_interaksi", "b_p25", "b_p75"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed; rows {len(D):,}")
for f in ("hasil", "cek"):
    log.info(f"output q26_{f}.csv sha256 {K.sha256(OUT / f'q26_{f}.csv')}")
log.info("# done (D146)")
