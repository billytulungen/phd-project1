"""
q41_uji_mekanisme.py  (v2_fable; deviation D161, logged BEFORE this code; EXPLORATORY)
--------------------
Discriminating tests for the mechanism story, plain TWFE as q24/q25/q30 on the 2011 basis (SP2010 village frame),
indices [9] PGA_SM and [10] MMI_SM, FE F1 unit + wave, F3 unit + island x wave, F2 unit + province x wave;
populations PU040v2 (main), PU025v2, SEMUA; SE clustered by subdistrict (q24 rule) and by district (CR1, t with G-1 df).
Unit-wave outcome = mean over answering member villages (x100 for binary items), as q25; unbalanced FE by alternating
projections (q25 demean).
  (1) first stage: eq_rep_any (earthquake with losses in the recall window), eq_death_any (any earthquake death),
      asinh(eq_rep_n), 2011-2024; on G, then on N and L jointly.
  (2) timing: y, konflik_vil, kej_theft, kam_regu (q25 unit panel) on N and L jointly (both per SD of G); Wald b_N = b_L.
  (3) aid, 2011 only (cross-section): dis_any, aid_comm, aid_vgov, aid_kab, aid_prov, aid_center, aid_nongov, aid_worst_eq
      on N_2011 (shaking since the 2008 census) and L_2011, with province / island / no group FE.
Gates: G alone on y = q30 (b, district SE); konflik_vil on G = q25_v2.
Input : ../4. cleandata/podes_desa_gelombang.parquet, podes_desa_tambahan.parquet; 4. cleandata/q01_crosswalk_2011.parquet,
        q01_satuan_2011.parquet, q17_indeks_semua.parquet, q30_pop_pu{040,025}_v2.parquet, q25_mekanisme_satuan.parquet
Output: 5. output/tables/q41/q41_{tahap1,waktu,bantuan,cek}.csv (aggregates only); 2. log/q41_uji_mekanisme.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q41_uji_mekanisme.py"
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
CLEAN, TAB, CLEAN_OLD = V2 / "4. cleandata", V2 / "5. output/tables", V2.parent / "4. cleandata"
OUT = TAB / "q41"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q41_uji_mekanisme")
log.info("# q41 started (D161)")
W5 = [2011, 2014, 2018, 2021, 2024]
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet", "SEMUA": "q17_indeks_semua.parquet"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q41_cek.csv", index=False)
    assert lolos, nama


def demean(cols, ui, gi, tol=1e-11, it=5000):
    """q25: alternating projections, unit FE and group FE."""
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
    """OLS on already-transformed data; CR1 cluster covariance with factor G/(G-1) (as q24 for k = 1)."""
    X = X.reshape(len(y), -1)
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    gi = np.unique(cl, return_inverse=True)[1]
    G_ = gi.max() + 1
    S = np.vstack([np.bincount(gi, X[:, j] * e, minlength=G_) for j in range(X.shape[1])]).T
    V = XtXi @ (S.T @ S) @ XtXi * G_ / (G_ - 1)
    return b, V, G_


def tp(b, se, G_):
    return float(2 * stats.t.sf(abs(b / se), G_ - 1))


def kec_of(codes, kab):
    """q24 rule."""
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


# ═════ (0) village items -> unit-wave means ═════════════════════════════════════════════════════════════════════
A = pd.read_parquet(CLEAN_OLD / "podes_desa_gelombang.parquet", columns=["code", "wave", "eq_rep_any", "eq_rep_n", "eq_rep_deaths"])
B = pd.read_parquet(CLEAN_OLD / "podes_desa_tambahan.parquet",
                    columns=["code", "wave", "dis_any", "aid_comm", "aid_vgov", "aid_kab", "aid_prov", "aid_center", "aid_nongov", "aid_worst_eq"])
for D_ in (A, B):
    for c in D_.columns:
        if c not in ("code", "wave"):
            D_[c] = pd.to_numeric(D_[c], errors="raise").astype(float)
A = A[A.wave.isin(W5)].copy()
A["eq_death_any"] = (A.eq_rep_deaths > 0).astype(float).where(A.eq_rep_deaths.notna())
A["eq_rep_asinh"] = np.arcsinh(A.eq_rep_n)
for c in ("eq_rep_any", "eq_death_any"):
    A[c] = 100 * A[c]
B = B[B.wave == 2011].copy()
AID = ["dis_any", "aid_comm", "aid_vgov", "aid_kab", "aid_prov", "aid_center", "aid_nongov", "aid_worst_eq"]
bad = {c: sorted(set(B[c].dropna().unique()) - {0.0, 1.0}) for c in AID}
cek("C0 2011 aid items binary", str({k: v for k, v in bad.items() if v}), all(not v for v in bad.values()))
for c in AID:
    B[c] = 100 * B[c]
C = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
C = C[C.has_podes & C.wave.isin(W5)]
C["code"] = C.code.astype(str).str.zfill(10)
A["code"], B["code"] = A.code.astype(str).str.zfill(10), B.code.astype(str).str.zfill(10)
MA = C.merge(A, on=["wave", "code"], how="left", validate="1:1")
MB = C[C.wave == 2011].merge(B, on=["wave", "code"], how="left", validate="1:1")
EQ = ["eq_rep_any", "eq_death_any", "eq_rep_asinh"]
UA = MA.groupby(["unit11_id", "wave"])[EQ].mean().reset_index()
UB = MB.groupby("unit11_id")[AID].mean().reset_index()
log.info("village coverage eq items by wave:\n" + MA.groupby("wave")[EQ].apply(lambda x: x.notna().mean()).round(4).to_string())
log.info(f"village coverage aid items 2011: {MB[AID].notna().mean().round(4).to_dict()}")
Q25 = pd.read_parquet(CLEAN / "q25_mekanisme_satuan.parquet", columns=["unit11_id", "wave", "konflik_vil", "kej_theft", "kam_regu"])
EXP = pd.read_parquet(CLEAN / "q17_indeks_semua.parquet",
                      columns=["unit11_id", "wave"] + [f"{c}_{k}" for k in IDX for c in ("G", "N", "L")])
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011"]).set_index("unit11_id")
Q30 = pd.read_csv(TAB / "q30/q30_twfe.csv")
Q25V2 = pd.read_csv(TAB / "q25_v2/q25_hasil.csv")

T1, TW, TB = [], [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y", "G_PGA_SM", "G_MMI_SM"])
    Q = Q.merge(EXP.drop(columns=["G_PGA_SM", "G_MMI_SM"]), on=["unit11_id", "wave"], how="left", validate="1:1")
    e_ = max(float(np.abs(Q[f"G_{k}"] - Q[f"N_{k}"] - Q[f"L_{k}"]).max()) for k in IDX)
    cek(f"C1 {pop} G = N + L", f"{e_:.1e}", e_ < 1e-9)
    S = SAT.reindex(Q.unit11_id.drop_duplicates())
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    assert S.kec.notna().all()
    Q = Q.merge(S[["prov", "kab", "kec"]].astype(str), left_on="unit11_id", right_index=True, how="left")
    Q["pulau"] = [PULAU[p_[0]] for p_ in Q.prov]
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}
    Q = Q.merge(UA, on=["unit11_id", "wave"], how="left", validate="1:1").merge(Q25, on=["unit11_id", "wave"], how="left", validate="1:1")
    log.info(f"{pop}: {Q.unit11_id.nunique():,} units, {Q.kab.nunique()} districts, {Q.kec.nunique():,} subdistricts")
    for oc in ["y"] + EQ + ["konflik_vil", "kej_theft", "kam_regu"]:
        d = Q[Q[oc].notna()]
        ui = np.unique(d.unit11_id, return_inverse=True)[1]
        grp = {1: d.wave.astype(str), 3: d.pulau + "_" + d.wave.astype(str), 2: d.prov + "_" + d.wave.astype(str)}
        for sp in SPECS:
            gi = np.unique(grp[sp], return_inverse=True)[1]
            for k in IDX:
                Z = demean(np.column_stack([d[oc].to_numpy(float)] + [d[f"{c}_{k}"].to_numpy(float) / SD[k] for c in ("G", "N", "L")]), ui, gi)
                base = dict(populasi=pop, luaran=oc, n_obs=len(d), n_satuan=d.unit11_id.nunique(), rata=float(d[oc].mean()),
                            indeks=k, nama_indeks=IDX[k], spek=sp, efek_tetap=SPECS[sp], sd_g=SD[k])
                # G alone
                out = dict(base)
                for cl, nm in ((d.kab.to_numpy(), "kab"), (d.kec.to_numpy(), "kec")):
                    b, V, G_ = ols_cl(Z[:, 0], Z[:, 1], cl)
                    se = float(np.sqrt(V[0, 0]))
                    out.update({f"b_G": float(b[0]), f"se_G_{nm}": se, f"p_G_{nm}": tp(b[0], se, G_), f"n_{nm}": G_})
                # N and L jointly
                for cl, nm in ((d.kab.to_numpy(), "kab"), (d.kec.to_numpy(), "kec")):
                    b, V, G_ = ols_cl(Z[:, 0], Z[:, 2:4], cl)
                    seN, seL = float(np.sqrt(V[0, 0])), float(np.sqrt(V[1, 1]))
                    r_ = np.array([1.0, -1.0])
                    seD = float(np.sqrt(r_ @ V @ r_))
                    out.update({"b_N": float(b[0]), "b_L": float(b[1]), f"se_N_{nm}": seN, f"se_L_{nm}": seL,
                                f"p_N_{nm}": tp(b[0], seN, G_), f"p_L_{nm}": tp(b[1], seL, G_),
                                f"p_N_eq_L_{nm}": tp(b[0] - b[1], seD, G_)})
                out["pangsa_N_var"] = float(Z[:, 2].var() / (Z[:, 2].var() + Z[:, 3].var()))
                (T1 if oc in EQ else TW).append(out)
                if oc == "y":
                    r = Q30[(Q30.populasi == pop) & (Q30.indeks == k) & (Q30.spek == sp)].iloc[0]
                    cek(f"C2 {pop} {k} spek {sp} y on G = q30", f"b {out['b_G']:.8f} vs {r.b:.8f}; se {out['se_G_kab']:.8f} vs {r.se_kab:.8f}",
                        abs(out["b_G"] - r.b) < 1e-8 and abs(out["se_G_kab"] - r.se_kab) < 1e-7)
                if oc == "konflik_vil":
                    r = Q25V2[(Q25V2.populasi == pop) & (Q25V2.indeks == k) & (Q25V2.spek == sp) & (Q25V2.luaran == oc)].iloc[0]
                    cek(f"C3 {pop} {k} spek {sp} konflik_vil on G = q25_v2", f"b {out['b_G']:.8f} vs {r.b:.8f}",
                        abs(out["b_G"] - r.b) < 1e-7 and abs(out["se_G_kab"] - r.se_kab) < 1e-6)
    # (3) aid 2011 cross-section
    d = Q[Q.wave == 2011].merge(UB, on="unit11_id", how="left", validate="1:1")
    for oc in AID:
        dd = d[d[oc].notna()]
        for gname, gcol in (("tanpa", None), ("pulau", "pulau"), ("provinsi", "prov")):
            for k in IDX:
                X = np.column_stack([dd[f"N_{k}"] / SD[k], dd[f"L_{k}"] / SD[k]])
                y_ = dd[oc].to_numpy(float)
                if gcol is None:
                    X, y_ = X - X.mean(0), y_ - y_.mean()
                else:
                    gi = np.unique(dd[gcol], return_inverse=True)[1]
                    X = X - np.vstack([np.bincount(gi, X[:, j]) / np.bincount(gi) for j in range(2)]).T[gi]
                    y_ = y_ - (np.bincount(gi, y_) / np.bincount(gi))[gi]
                out = dict(populasi=pop, luaran=oc, n_satuan=len(dd), rata=float(dd[oc].mean()), indeks=k, efek_tetap=gname, sd_g=SD[k])
                for cl, nm in ((dd.kab.to_numpy(), "kab"), (dd.kec.to_numpy(), "kec")):
                    b, V, G_ = ols_cl(y_, X, cl)
                    seN, seL = float(np.sqrt(V[0, 0])), float(np.sqrt(V[1, 1]))
                    out.update({"b_N": float(b[0]), "b_L": float(b[1]), f"se_N_{nm}": seN, f"se_L_{nm}": seL,
                                f"p_N_{nm}": tp(b[0], seN, G_), f"p_L_{nm}": tp(b[1], seL, G_), f"n_{nm}": G_})
                TB.append(out)

for nm, R in (("tahap1", T1), ("waktu", TW), ("bantuan", TB)):
    pd.DataFrame(R).to_csv(OUT / f"q41_{nm}.csv", index=False)
with pd.option_context("display.width", 260, "display.max_rows", 400):
    for nm, R in (("tahap1", T1), ("waktu", TW)):
        D = pd.DataFrame(R)
        D = D[D.spek == 2]
        log.info(f"{nm} (F2):\n" + D[["populasi", "luaran", "indeks", "rata", "b_G", "se_G_kec", "se_G_kab", "p_G_kab", "b_N", "se_N_kab",
                                     "p_N_kab", "b_L", "se_L_kab", "p_L_kab", "p_N_eq_L_kab", "p_N_eq_L_kec"]].round(4).to_string(index=False))
    D = pd.DataFrame(TB)
    log.info("bantuan 2011 (provinsi):\n" + D[D.efek_tetap == "provinsi"][["populasi", "luaran", "indeks", "rata", "b_N", "se_N_kab", "p_N_kab",
                                                                          "b_L", "se_L_kab", "p_L_kab"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)}/{len(CEK)} passed")
for f in ("tahap1", "waktu", "bantuan", "cek"):
    log.info(f"output q41_{f}.csv sha256 {K.sha256(OUT / f'q41_{f}.csv')}")
log.info("# done (D161)")
