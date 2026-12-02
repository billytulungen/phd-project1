"""
q29_moderator_bersama.py  (v2_fable; deviation D149, logged BEFORE this code; descriptive heterogeneity)
------------------------
Joint-moderator test: does the exposure x 2011-mobile-signal interaction (q28) survive development and diversity
moderators entered together?
  y_it = b * Gs_it + sum_m g_m * Gs_it * Z_mi + a_i + l_{g(i)t} + e_it, all Z standardised over the units in the sample.
Moderators (2011): strong signal share (R1007b = 2), BTS share (R1007a = 1), kelurahan share (urban proxy), asphalt road
share (R1001b1 = 1; water-only access = 0), log population, multi-ethnic share (R806); Bazzi F and P (district) in M2.
Models: M0 signal only (M1 sample); M1 signal + BTS + kelurahan + asphalt + log population + multi-ethnic (all units);
M2 = M1 + F + P (units with Bazzi values); M0b signal only (M2 sample). Outcomes y and inter-village fights.
Plain TWFE as q24: indices [9] PGA_SM and [10] MMI_SM; FE F1/F3/F2; populations KRB/PU040/PU025/SEMUA;
district-clustered SE (CR1), p from t with G - 1 df. Check: y with no interaction on the full sample = q24.
Output: 5. output/tables/q29/q29_{hasil,cek,korelasi}.csv; 2. log/q29_moderator_bersama.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q29_moderator_bersama.py"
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
OUT = TAB / ("q29_v2" if V2SET else "q29")
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q29_moderator_bersama")
log.info("# q29 started (D149)")
spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


# ═════ 2011 moderators ════════════════════════════════════════════════════════════════════════════════════════
d = A2.load(2011, ["r1007a", "r1007b", "r1001a", "r1001b1"])
cek("C0 2011 columns present", [c for c in ["r1007a", "r1007b", "r1001a", "r1001b1"] if c not in d.columns] or "none",
    all(c in d.columns for c in ["r1007a", "r1007b", "r1001a", "r1001b1"]))
n = {c: pd.to_numeric(d[c], errors="coerce") for c in d.columns}
V = pd.DataFrame(index=d.index)
V["sinyal_kuat"] = np.where(n["r1007b"].isin([0, 1, 2]), (n["r1007b"] == 2).astype(float), np.nan)
V["bts"] = np.where(n["r1007a"].isin([1, 2]), (n["r1007a"] == 1).astype(float), np.nan)
V["aspal"] = np.where(n["r1001b1"].isin([1, 2, 3, 4]), (n["r1001b1"] == 1).astype(float), np.where(n["r1001a"] == 2, 0.0, np.nan))
V = V.reset_index()
G0 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_gelombang.parquet", columns=["wave", "code", "pop_m", "pop_f"])
T0 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_tambahan.parquet", columns=["wave", "code", "st_kel", "multi_ethnic"])
G0, T0 = G0[G0.wave == 2011].copy(), T0[T0.wave == 2011].copy()
G0["pop"] = G0.pop_m + G0.pop_f
for D_ in (V, G0, T0):
    D_["code"] = D_.code.astype(str).str.zfill(10)
VV = V.merge(G0[["code", "pop"]], on="code", how="outer", validate="1:1").merge(T0[["code", "st_kel", "multi_ethnic"]], on="code",
                                                                                 how="outer", validate="1:1")
C = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
C = C[C.has_podes & (C.wave == 2011)].copy()
C["code"] = C.code.astype(str).str.zfill(10)
M = C.merge(VV, on="code", how="left", validate="1:1")
g = M.groupby("unit11_id")
Z = pd.DataFrame({"Z_sinyal": g.sinyal_kuat.mean(), "Z_bts": g.bts.mean(), "Z_kelurahan": g.st_kel.mean(),
                  "Z_aspal": g.aspal.mean(), "Z_logpend": np.log(g["pop"].sum(min_count=1)), "Z_multietnis": g.multi_ethnic.mean()})
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab"]).set_index("unit11_id")
B = pd.read_stata("/Users/billytulungen/PhD Project/0. dataset/replikasi/Bazzi/All2010Kab_Polarization_wdistances.dta",
                  columns=["id_dec10", "F2010", "P2010_delta0p05"])
B["kab"] = B.id_dec10.astype(int).astype(str).str.zfill(4)
kb = SAT.kab.astype(str).str.zfill(4).to_frame("kab").reset_index().merge(B, on="kab", how="left", validate="m:1").set_index("unit11_id")
Z["Z_F"], Z["Z_P"] = kb.F2010, kb.P2010_delta0p05
log.info("moderator coverage (all q01 units): " + str(Z.reindex(SAT.index).notna().mean().round(4).to_dict()))
MODS1 = ["Z_sinyal", "Z_bts", "Z_kelurahan", "Z_aspal", "Z_logpend", "Z_multietnis"]
MODELS = {"M0": ["Z_sinyal"], "M1": MODS1, "M2": MODS1 + ["Z_F", "Z_P"], "M0b": ["Z_sinyal"]}
SAMPLE = {"M0": MODS1, "M1": MODS1, "M2": MODS1 + ["Z_F", "Z_P"], "M0b": MODS1 + ["Z_F", "Z_P"]}

# ═════ estimation ═════════════════════════════════════════════════════════════════════════════════════════════
POPS = {"KRB": "q06_indeks_2011.parquet", "PU040": "q15_indeks_pu2010_ge040.parquet",
        "PU025": "q15_indeks_pu2010_ge025.parquet", "SEMUA": "q17_indeks_semua.parquet"}
if V2SET:
    POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet", "SEMUA": "q17_indeks_semua.parquet"}
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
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


R, KOR = [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    S = SAT.reindex(Q.unit11_id)
    Q["prov"], Q["kab"] = S.prov.astype(str).to_numpy(), S.kab.astype(str).to_numpy()
    Q["pulau"] = [PULAU[p_[0]] for p_ in Q.prov]
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}
    Q = Q.merge(M25, on=["unit11_id", "wave"], how="left", validate="1:1").join(Z, on="unit11_id")
    zu = Q.drop_duplicates("unit11_id")[list(Z.columns)]
    kor = zu.corr().round(3)
    kor.insert(0, "populasi", pop)
    KOR.append(kor.reset_index().rename(columns={"index": "moderator"}))
    log.info(f"{pop}: {Q.unit11_id.nunique():,} units; correlation of Z_sinyal with others: "
             + str(zu.corr()["Z_sinyal"].round(3).to_dict()))
    for k in IDX:                                               # check vs q24
        for sp in SPECS:
            grp = {1: Q.wave.astype(str), 3: Q.pulau + "_" + Q.wave.astype(str), 2: Q.prov + "_" + Q.wave.astype(str)}[sp]
            A = demean(np.column_stack([Q.y.to_numpy(float), Q[f"G_{k}"].to_numpy(float) / SD[k]]),
                       np.unique(Q.unit11_id, return_inverse=True)[1], np.unique(grp, return_inverse=True)[1])
            b, V_, NG = ols_cl(A[:, 0], A[:, [1]], Q.kab.to_numpy())
            r = Q24[(Q24.populasi == pop) & (Q24.indeks == k) & (Q24.spek == sp)].iloc[0]
            cek(f"C1 {pop} {k} spek {sp} y = q24", f"b {b[0]:.8f} vs {r.b:.8f}", abs(b[0] - r.b) < 1e-8)
    for oc in ["y", "konflik_vil"]:
        for mdl, mods in MODELS.items():
            dd = Q[Q[oc].notna() & Q[SAMPLE[mdl]].notna().all(axis=1)].copy()
            zz = dd.drop_duplicates("unit11_id")[mods]
            for m_ in mods:
                dd[m_ + "_s"] = (dd[m_] - zz[m_].mean()) / zz[m_].std(ddof=1)
            ui = np.unique(dd.unit11_id, return_inverse=True)[1]
            grp = {1: dd.wave.astype(str), 3: dd.pulau + "_" + dd.wave.astype(str), 2: dd.prov + "_" + dd.wave.astype(str)}
            for sp in SPECS:
                gi = np.unique(grp[sp], return_inverse=True)[1]
                for k in IDX:
                    gs = dd[f"G_{k}"].to_numpy(float) / SD[k]
                    A = demean(np.column_stack([dd[oc].to_numpy(float), gs] + [gs * dd[m_ + "_s"].to_numpy() for m_ in mods]), ui, gi)
                    b, V_, NG = ols_cl(A[:, 0], A[:, 1:], dd.kab.to_numpy())
                    se = np.sqrt(np.diag(V_))
                    names = ["G"] + mods
                    for j, nm in enumerate(names):
                        R.append(dict(populasi=pop, luaran=oc, model=mdl, indeks=k, spek=sp, efek_tetap=SPECS[sp], koef=nm,
                                      b=float(b[j]), se_kab=float(se[j]), p_t_kab=float(2 * stats.t.sf(abs(b[j] / se[j]), NG - 1)),
                                      n_satuan=dd.unit11_id.nunique(), n_kab=NG, rata=float(dd[oc].mean())))

D = pd.DataFrame(R)
D.to_csv(OUT / "q29_hasil.csv", index=False)
pd.concat(KOR).to_csv(OUT / "q29_korelasi.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "q29_cek.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 400):
    sel = D[(D.luaran == "y") & (D.spek == 2)]
    log.info("LOCKED SUMMARY (y, F2):\n" + sel.pivot_table(index=["populasi", "indeks", "koef"], columns="model", values="b",
                                                             aggfunc="first").round(3).to_string())
log.info(f"checks: {len(CEK)} passed; rows {len(D):,}")
for f in ("hasil", "cek", "korelasi"):
    log.info(f"output q29_{f}.csv sha256 {K.sha256(OUT / f'q29_{f}.csv')}")
log.info("# done (D149)")
