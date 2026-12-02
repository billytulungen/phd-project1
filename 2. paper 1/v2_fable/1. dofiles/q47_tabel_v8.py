"""
q47_tabel_v8.py  (v2_fable; deviation D172, logged BEFORE this code; EXPLORATORY)
---------------
Tables 3, 4, 6, 7 and appendix Table A1 of draft v8 in the v8 specification (D165), replacing the versions on the full
populations without population controls (q41 D161, q27/q28/q29 v2). Engine as q45/q46:
  sample: 2011-basis units of PU040 / PU025 (q30 v2) whose every 2011 member village is in SP2010;
  control: ln(pop SP2010) x wave dummies (first wave of the panel = reference), partialled out (FWL);
  exposure: Gs = G / SD(G over the 5-wave estimation panel, as q40); N and L also divided by SD(G);
  FE: unit + province x wave (F2, locked), unit + wave (F1), unit + island x wave (F3); CR1 by kecamatan and kabupaten.
Parts: (1) first stage eq_rep_any, eq_death_any, eq_rep_asinh on Gs, then on Ns and Ls (Wald N = L);
       (2) timing y, konflik_vil, kej_theft, kam_regu on Ns and Ls (Wald N = L);
       (3) aid 2011 cross-section on N_2011/SD and L_2011/SD + ln pop, province FE (as q45);
       (4) y on Gs, waves 2011-2014 and 2018-2024;
       (5) interaction with the 2011 strong-signal share (q28/q29 definition), q42 method; F_bazzi and P_bazzi re-run as gate;
       (6) joint moderator model q29 M2.
Gates: y on Gs = q40; konflik_vil, kej_theft, kam_regu on Gs (F2) = q46; aid (5 items) = q45; F/P interactions = q42.
Input : 4. cleandata/q30_pop_pu{040,025}_v2.parquet, q01_crosswalk_2011.parquet, q01_satuan_2011.parquet, q17_indeks_semua.parquet,
        q33_butir_desa.parquet; ../4. cleandata/podes_desa_{gelombang,tambahan}.parquet; PODES 2011 raw via 02a load();
        ../00. input/cassidy/extracted/census/pop_village_2010.dta; Bazzi All2010Kab_Polarization_wdistances.dta
Output: 5. output/tables/q47/q47_{tahap1,waktu,bantuan,periode,hetero,gabungan,cek}.csv (aggregates only); 2. log/q47_tabel_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q47_tabel_v8.py"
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
CLEAN, TAB, CLEAN_OLD = V2 / "4. cleandata", V2 / "5. output/tables", ROOT / "4. cleandata"
OUT = TAB / "q47"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q47_tabel_v8")
log.info("# q47 started (D172)")
W5 = [2011, 2014, 2018, 2021, 2024]
IDX = ["MMI_SM", "PGA_SM"]
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
SPECS = {"F2": "prov", "F1": "one", "F3": "pulau"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
EQ = ["eq_rep_any", "eq_death_any", "eq_rep_asinh"]
TIM = ["y", "konflik_vil", "kej_theft", "kam_regu"]
AID = ["dis_any", "aid_comm", "aid_vgov", "aid_kab", "aid_prov", "aid_center", "aid_nongov", "aid_worst_eq"]
MODS1 = ["Z_sinyal", "Z_bts", "Z_kelurahan", "Z_aspal", "Z_logpend", "Z_multietnis"]
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q47_cek.csv", index=False)
    assert lolos, nama


def demean(A, ui, gi, tol=1e-12, it=10000):
    """Two-way FE (unit, group x wave) by alternating projections (as q45/q46)."""
    nu, ng = np.bincount(ui), np.bincount(gi)
    R = A.copy()
    for _ in range(it):
        prev = R.copy()
        R = R - np.vstack([np.bincount(ui, R[:, j], minlength=len(nu)) / nu for j in range(R.shape[1])]).T[ui]
        R = R - np.vstack([np.bincount(gi, R[:, j], minlength=len(ng)) / ng for j in range(R.shape[1])]).T[gi]
        if np.abs(R - prev).max() < tol:
            break
    return R


def ols_cl(y, X, cl):
    """OLS with CR1 cluster covariance; returns b, V, G."""
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    kk = np.unique(cl, return_inverse=True)[1]
    G_ = kk.max() + 1
    S = np.vstack([np.bincount(kk, X[:, j] * e, minlength=G_) for j in range(X.shape[1])]).T
    return b, XtXi @ (S.T @ S) @ XtXi * G_ / (G_ - 1), G_


def tp(b, se, G_):
    return float(2 * stats.t.sf(abs(b / se), G_ - 1))


def kec_of(codes, kab):
    """q24 rule (as q40)."""
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


def est(d, ycol, X, grp):
    """FE regression of ycol on columns X (arrays) with unit + grp x wave FE and ln pop x wave (FWL)."""
    ui = np.unique(d.unit11_id, return_inverse=True)[1]
    gi = np.unique(d[grp].astype(str) + "_" + d.wave.astype(str), return_inverse=True)[1]
    ws = sorted(d.wave.unique())
    Zc = np.column_stack([(d.wave == w).to_numpy(float) * d.lnpop.to_numpy(float) for w in ws[1:]])
    A = demean(np.column_stack([d[ycol].to_numpy(float)] + list(X) + [Zc]), ui, gi)
    k = 1 + len(X)
    P = np.linalg.lstsq(A[:, k:], A[:, :k], rcond=None)[0]
    R = A[:, :k] - A[:, k:] @ P
    return {nm: ols_cl(R[:, 0], R[:, 1:], d[nm].to_numpy()) for nm in ("kec", "kab")}


# ═════ data ══════════════════════════════════════════════════════════════════════════════════════════════════
SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
CW = CW[CW.has_podes & CW.wave.isin(W5)].copy()
CW["code"] = CW.code.astype(str).str.zfill(10)
MEM = CW[CW.wave == 2011][["code", "unit11_id"]].merge(SP[["code", "pop_2010"]], on="code", how="left")
UP = MEM.groupby("unit11_id").agg(n_desa=("code", "size"), n_cocok=("pop_2010", "count"), pop=("pop_2010", "sum"))
UP["lengkap"] = UP.n_desa == UP.n_cocok
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011"]).set_index("unit11_id")
EXP = pd.read_parquet(CLEAN / "q17_indeks_semua.parquet", columns=["unit11_id", "wave"] + [f"{c}_{k}" for k in IDX for c in ("G", "N", "L")])

# first-stage items (q41 definitions)
A = pd.read_parquet(CLEAN_OLD / "podes_desa_gelombang.parquet", columns=["code", "wave", "eq_rep_any", "eq_rep_n", "eq_rep_deaths"])
for c in ("eq_rep_any", "eq_rep_n", "eq_rep_deaths"):
    A[c] = pd.to_numeric(A[c], errors="raise").astype(float)
A = A[A.wave.isin(W5)].copy()
A["eq_death_any"] = (A.eq_rep_deaths > 0).astype(float).where(A.eq_rep_deaths.notna())
A["eq_rep_asinh"] = np.arcsinh(A.eq_rep_n)
for c in ("eq_rep_any", "eq_death_any"):
    A[c] = 100 * A[c]
A["code"] = A.code.astype(str).str.zfill(10)
X33 = pd.read_parquet(CLEAN / "q33_butir_desa.parquet", columns=["wave", "code", "konflik_vil", "kej_theft", "kam_regu"])
X33["code"] = X33.code.astype(str).str.zfill(10)
MV = CW.merge(A[["wave", "code"] + EQ], on=["wave", "code"], how="left", validate="1:1").merge(X33, on=["wave", "code"], how="left",
                                                                                               validate="1:1")
UI = MV.groupby(["unit11_id", "wave"])[EQ + ["konflik_vil", "kej_theft", "kam_regu"]].mean().reset_index()
# aid 2011 (q41 definitions)
B = pd.read_parquet(CLEAN_OLD / "podes_desa_tambahan.parquet", columns=["code", "wave"] + AID)
B = B[B.wave == 2011].copy()
B["code"] = B.code.astype(str).str.zfill(10)
for c in AID:
    B[c] = pd.to_numeric(B[c], errors="raise").astype(float)
    assert B[c].dropna().isin([0, 1]).all(), c
    B[c] = 100 * B[c]
UA = CW[CW.wave == 2011].merge(B, on=["wave", "code"], how="left", validate="1:1").groupby("unit11_id")[AID].mean()
# 2011 moderators (q29 definitions)
spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)
d11 = A2.load(2011, ["r1007a", "r1007b", "r1001a", "r1001b1"])
cek("C0 2011 moderator columns present", [c for c in ["r1007a", "r1007b", "r1001a", "r1001b1"] if c not in d11.columns] or "none",
    all(c in d11.columns for c in ["r1007a", "r1007b", "r1001a", "r1001b1"]))
n = {c: pd.to_numeric(d11[c], errors="coerce") for c in d11.columns}
VM = pd.DataFrame(index=d11.index)
VM["sinyal_kuat"] = np.where(n["r1007b"].isin([0, 1, 2]), (n["r1007b"] == 2).astype(float), np.nan)
VM["bts"] = np.where(n["r1007a"].isin([1, 2]), (n["r1007a"] == 1).astype(float), np.nan)
VM["aspal"] = np.where(n["r1001b1"].isin([1, 2, 3, 4]), (n["r1001b1"] == 1).astype(float), np.where(n["r1001a"] == 2, 0.0, np.nan))
VM = VM.reset_index()
G0 = pd.read_parquet(CLEAN_OLD / "podes_desa_gelombang.parquet", columns=["wave", "code", "pop_m", "pop_f"])
T0 = pd.read_parquet(CLEAN_OLD / "podes_desa_tambahan.parquet", columns=["wave", "code", "st_kel", "multi_ethnic"])
G0, T0 = G0[G0.wave == 2011].copy(), T0[T0.wave == 2011].copy()
G0["pop"] = G0.pop_m + G0.pop_f
for D_ in (VM, G0, T0):
    D_["code"] = D_.code.astype(str).str.zfill(10)
VV = VM.merge(G0[["code", "pop"]], on="code", how="outer", validate="1:1").merge(T0[["code", "st_kel", "multi_ethnic"]], on="code",
                                                                                  how="outer", validate="1:1")
g = CW[CW.wave == 2011].merge(VV, on="code", how="left", validate="1:1").groupby("unit11_id")
ZM = pd.DataFrame({"Z_sinyal": g.sinyal_kuat.mean(), "Z_bts": g.bts.mean(), "Z_kelurahan": g.st_kel.mean(),
                   "Z_aspal": g.aspal.mean(), "Z_logpend": np.log(g["pop"].sum(min_count=1)), "Z_multietnis": g.multi_ethnic.mean()})
BZ = pd.read_stata(ROOT.parent / "0. dataset/replikasi/Bazzi/All2010Kab_Polarization_wdistances.dta",
                   columns=["id_dec10", "F2010", "P2010_delta0p05"])
BZ["kab"] = BZ.id_dec10.astype(int).astype(str).str.zfill(4)
kb = SAT.kab.astype(str).str.zfill(4).to_frame("kab").reset_index().merge(BZ, on="kab", how="left", validate="m:1").set_index("unit11_id")
ZM["Z_F"], ZM["Z_P"] = kb.F2010, kb.P2010_delta0p05

Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010]
Q46 = pd.read_csv(TAB / "q46/q46_hasil.csv")
Q45B = pd.read_csv(TAB / "q45/q45_bantuan.csv")
Q42 = pd.read_csv(TAB / "q42/q42_hasil.csv")

T1, TW, TB, TP, TH, TG = [], [], [], [], [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates()
    units = units[UP.reindex(units).lengkap.to_numpy(bool)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)].merge(EXP.drop(columns=[f"G_{k}" for k in IDX]), on=["unit11_id", "wave"], how="left", validate="1:1")
    S = SAT.reindex(units).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    Q = Q.join(S[["prov", "kab", "kec"]], on="unit11_id")
    Q["one"] = 0
    Q["pulau"] = [PULAU[str(p_)[0]] for p_ in Q.prov]
    Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    Q = Q.merge(UI, on=["unit11_id", "wave"], how="left", validate="1:1").join(ZM, on="unit11_id")
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}
    for k in IDX:
        for c in ("G", "N", "L"):
            Q[f"{c}s_{k}"] = Q[f"{c}_{k}"] / SD[k]
    e_ = max(float(np.abs(Q[f"G_{k}"] - Q[f"N_{k}"] - Q[f"L_{k}"]).max()) for k in IDX)
    cek(f"C1 {pop} G = N + L", f"{e_:.1e}", e_ < 1e-9)
    log.info(f"{pop}: {len(units):,} units; SD {({k: round(v, 6) for k, v in SD.items()})}")
    # ── (1)(2) first stage and timing ──
    for oc in ["y"] + EQ + ["konflik_vil", "kej_theft", "kam_regu"]:
        d = Q[Q[oc].notna()]
        for sp, grp in SPECS.items():
            for k in IDX:
                base = dict(populasi=pop, luaran=oc, n_obs=len(d), n_satuan=d.unit11_id.nunique(), rata=float(d[oc].mean()),
                            indeks=k, spek=sp, sd_g=SD[k])
                o1 = est(d, oc, [d[f"Gs_{k}"].to_numpy(float)], grp)
                o2 = est(d, oc, [d[f"Ns_{k}"].to_numpy(float), d[f"Ls_{k}"].to_numpy(float)], grp)
                out = dict(base)
                for nm in ("kec", "kab"):
                    b, V, G_ = o1[nm]
                    se = float(np.sqrt(V[0, 0]))
                    out.update({"b_G": float(b[0]), f"se_G_{nm}": se, f"p_G_{nm}": tp(b[0], se, G_), f"n_{nm}": int(G_)})
                    b, V, G_ = o2[nm]
                    seN, seL = float(np.sqrt(V[0, 0])), float(np.sqrt(V[1, 1]))
                    seD = float(np.sqrt(V[0, 0] + V[1, 1] - 2 * V[0, 1]))
                    out.update({"b_N": float(b[0]), "b_L": float(b[1]), f"se_N_{nm}": seN, f"se_L_{nm}": seL,
                                f"p_N_{nm}": tp(b[0], seN, G_), f"p_L_{nm}": tp(b[1], seL, G_), f"p_N_eq_L_{nm}": tp(b[0] - b[1], seD, G_)})
                (T1 if oc in EQ else TW).append(out)
                if oc == "y":
                    r = Q40[(Q40.populasi == pop) & (Q40.indeks == k) & (Q40.spek == int(sp[1]))].iloc[0]
                    cek(f"G0 {pop} {k} {sp} y on Gs = q40", f"b {out['b_G']:.8f} vs {r.b:.8f}",
                        abs(out["b_G"] - r.b) < 1e-7 and abs(out["se_G_kec"] - r.se_kec) < 1e-6 and abs(out["se_G_kab"] - r.se_kab) < 1e-6)
                if oc in ("konflik_vil", "kej_theft", "kam_regu") and sp in ("F2", "F1"):
                    r = Q46[(Q46.populasi == pop) & (Q46.indeks == k) & (Q46.spek == sp) & (Q46.luaran == oc)].iloc[0]
                    cek(f"G1 {pop} {k} {sp} {oc} on Gs = q46", f"b {out['b_G']:.8f} vs {r.b:.8f}",
                        abs(out["b_G"] - r.b) < 1e-7 and abs(out["se_G_kec"] - r.se_kec) < 1e-6 and abs(out["se_G_kab"] - r.se_kab) < 1e-6)
    # ── (3) aid 2011 ──
    d0 = Q[Q.wave == 2011].join(UA, on="unit11_id")
    for oc in AID:
        dd = d0[d0[oc].notna()]
        gi = np.unique(dd.prov, return_inverse=True)[1]
        for k in IDX:
            M_ = np.column_stack([dd[oc], dd[f"N_{k}"] / SD[k], dd[f"L_{k}"] / SD[k], dd.lnpop]).astype(float)
            M_ = M_ - np.vstack([np.bincount(gi, M_[:, j]) / np.bincount(gi) for j in range(M_.shape[1])]).T[gi]
            out = dict(populasi=pop, luaran=oc, indeks=k, efek_tetap="provinsi", n_satuan=len(dd), rata=float(dd[oc].mean()), sd_g=SD[k])
            for nm in ("kec", "kab"):
                b, V, G_ = ols_cl(M_[:, 0], M_[:, 1:], dd[nm].to_numpy())
                seN, seL = float(np.sqrt(V[0, 0])), float(np.sqrt(V[1, 1]))
                out.update({"b_N": float(b[0]), "b_L": float(b[1]), f"se_N_{nm}": seN, f"se_L_{nm}": seL,
                            f"p_N_{nm}": tp(b[0], seN, G_), f"p_L_{nm}": tp(b[1], seL, G_), f"n_{nm}": int(G_)})
            TB.append(out)
            if oc in ("aid_kab", "aid_prov", "aid_center", "aid_nongov", "aid_comm"):
                r = Q45B[(Q45B.populasi == pop) & (Q45B.indeks == k) & (Q45B.luaran == oc)].iloc[0]
                cek(f"G2 {pop} {k} {oc} = q45", f"b_N {out['b_N']:.8f} vs {r.b_N:.8f}",
                    abs(out["b_N"] - r.b_N) < 1e-8 and abs(out["se_N_kab"] - r.se_N_kab) < 1e-8)
    # ── (4) periods ──
    for per, ws in (("2011_2014", [2011, 2014]), ("2018_2024", [2018, 2021, 2024])):
        d = Q[Q.wave.isin(ws)]
        for sp, grp in SPECS.items():
            for k in IDX:
                o = est(d, "y", [d[f"Gs_{k}"].to_numpy(float)], grp)
                out = dict(populasi=pop, luaran=f"y_{per}", indeks=k, spek=sp, n_satuan=d.unit11_id.nunique(), rata=float(d.y.mean()))
                for nm in ("kec", "kab"):
                    b, V, G_ = o[nm]
                    se = float(np.sqrt(V[0, 0]))
                    out.update({"b": float(b[0]), f"se_{nm}": se, f"p_{nm}": tp(b[0], se, G_)})
                TP.append(out)
    # ── (5) single-moderator interactions (q42 method): signal 2011 (new), F and P (gate vs q42) ──
    for zc, zname in (("Z_sinyal", "sinyal_kuat_2011"), ("Z_F", "F_bazzi"), ("Z_P", "P_bazzi")):
        d = Q[Q[zc].notna()].copy()
        zu = d.drop_duplicates("unit11_id")[zc]
        mu_, sd_ = zu.mean(), zu.std(ddof=1)
        d["z"] = (d[zc] - mu_) / sd_
        z25, z75 = ((zu - mu_) / sd_).quantile([0.25, 0.75]).to_numpy()
        for sp, grp in SPECS.items():
            for k in IDX:
                gs = d[f"Gs_{k}"].to_numpy(float)
                o = est(d, "y", [gs, gs * d.z.to_numpy(float)], grp)
                ob = est(d, "y", [gs], grp)
                out = dict(populasi=pop, luaran="y", moderator=zname, indeks=k, spek=sp, n_satuan=d.unit11_id.nunique(), rata=float(d.y.mean()),
                           z_rata=mu_, z_sd=sd_, z25=z25, z75=z75, z25_mentah=mu_ + z25 * sd_, z75_mentah=mu_ + z75 * sd_)
                for nm in ("kec", "kab"):
                    b, V, G_ = o[nm]
                    for lab, w_ in (("b_rata", [1.0, 0.0]), ("g", [0.0, 1.0]), ("b_p25", [1.0, z25]), ("b_p75", [1.0, z75])):
                        w_ = np.array(w_)
                        est_, se = float(w_ @ b), float(np.sqrt(w_ @ V @ w_))
                        out.update({lab: est_, f"se_{lab}_{nm}": se, f"p_{lab}_{nm}": tp(est_, se, G_)})
                    out[f"b_tanpa"] = float(ob[nm][0][0])
                TH.append(out)
                if zname in ("F_bazzi", "P_bazzi"):
                    r = Q42[(Q42.populasi == pop) & (Q42.luaran == "y") & (Q42.moderator == zname) & (Q42.indeks == k)
                            & (Q42.spek == int(sp[1]))].iloc[0]
                    cek(f"G3 {pop} {k} {sp} {zname} = q42", f"g {out['g']:.8f} vs {r.g:.8f}; n {out['n_satuan']} vs {r.n_satuan}",
                        abs(out["g"] - r.g) < 1e-6 and abs(out["se_g_kec"] - r.se_g_kec) < 1e-6
                        and abs(out["se_g_kab"] - r.se_g_kab) < 1e-6 and out["n_satuan"] == r.n_satuan)
    # ── (6) joint moderator model (q29 M2) ──
    mods = MODS1 + ["Z_F", "Z_P"]
    d = Q[Q[mods].notna().all(axis=1)].copy()
    zz = d.drop_duplicates("unit11_id")[mods]
    for m_ in mods:
        d[m_ + "_s"] = (d[m_] - zz[m_].mean()) / zz[m_].std(ddof=1)
    for sp, grp in SPECS.items():
        for k in IDX:
            gs = d[f"Gs_{k}"].to_numpy(float)
            o = est(d, "y", [gs] + [gs * d[m_ + "_s"].to_numpy(float) for m_ in mods], grp)
            for j, nm_ in enumerate(["G"] + mods):
                out = dict(populasi=pop, luaran="y", model="M2", indeks=k, spek=sp, koef=nm_, n_satuan=d.unit11_id.nunique(),
                           rata=float(d.y.mean()))
                for nm in ("kec", "kab"):
                    b, V, G_ = o[nm]
                    se = float(np.sqrt(V[j, j]))
                    out.update({"b": float(b[j]), f"se_{nm}": se, f"p_{nm}": tp(b[j], se, G_), f"n_{nm}": int(G_)})
                TG.append(out)

for nm, R_ in (("tahap1", T1), ("waktu", TW), ("bantuan", TB), ("periode", TP), ("hetero", TH), ("gabungan", TG)):
    pd.DataFrame(R_).to_csv(OUT / f"q47_{nm}.csv", index=False)
cek("C2 rows", f"{len(T1)}, {len(TW)}, {len(TB)}, {len(TP)}, {len(TH)}, {len(TG)}",
    len(T1) == 3 * 2 * 3 * 2 and len(TW) == 4 * 2 * 3 * 2 and len(TB) == 8 * 2 * 2 and len(TP) == 2 * 2 * 3 * 2
    and len(TH) == 3 * 2 * 3 * 2 and len(TG) == 9 * 2 * 3 * 2)
cols = ["populasi", "luaran", "indeks", "n_satuan", "rata", "b_G", "se_G_kec", "p_G_kab", "b_N", "se_N_kec", "p_N_kab", "b_L", "se_L_kec",
        "p_L_kab", "p_N_eq_L_kab"]
with pd.option_context("display.width", 260, "display.max_rows", 400, "display.max_columns", 40):
    for nm, R_ in (("tahap1", T1), ("waktu", TW)):
        D = pd.DataFrame(R_)
        log.info(f"{nm} (F2):\n" + D[D.spek == "F2"][cols].round(4).to_string(index=False))
    D = pd.DataFrame(TB)
    log.info("bantuan 2011 (province FE + ln pop):\n" + D[["populasi", "luaran", "indeks", "n_satuan", "rata", "b_N", "se_N_kec", "se_N_kab",
                                                            "p_N_kab", "b_L", "se_L_kab", "p_L_kab"]].round(4).to_string(index=False))
    D = pd.DataFrame(TP)
    log.info("periode (F2):\n" + D[D.spek == "F2"].round(4).to_string(index=False))
    D = pd.DataFrame(TH)
    log.info("hetero (F2):\n" + D[D.spek == "F2"][["populasi", "moderator", "indeks", "n_satuan", "g", "se_g_kec", "se_g_kab", "p_g_kab",
                                                   "b_p25", "b_p75", "z25_mentah", "z75_mentah"]].round(4).to_string(index=False))
    D = pd.DataFrame(TG)
    log.info("gabungan M2 (F2):\n" + D[D.spek == "F2"][["populasi", "indeks", "koef", "n_satuan", "b", "se_kec", "se_kab", "p_kab"]]
             .round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed\n# done (D172)")
