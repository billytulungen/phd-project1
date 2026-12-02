"""
q45_dekomposisi_v8.py  (v2_fable; deviation D169, logged BEFORE this code; EXPLORATORY)
---------------------
Sign decomposition X -> M -> Y in the v8 specification (D165), replacing the pre-v8 battery numbers (q38, D154):
  sample: 2011-basis units of PU040 / PU025 (q30 v2) whose every 2011 member village is in SP2010 (as q40/q42/q44);
  control: ln(pop SP2010) x wave dummies (first wave of the item panel = reference), partialled out (FWL);
  exposure: Gs = G / SD(G over the 5-wave estimation panel, as q40), so a and c share units;
  unit-wave item = mean over answering member villages (items already 0/100 for binary ones), as q38.
  Item panels are unbalanced where member villages do not answer; two-way FE by alternating projections
  (gate: y on Gs, 5 waves, = q40 exactly).
Steps per item (locked cell PU040, index 10, F2, kecamatan SE; PU025 / index 9 / district SE as companions):
  (a)  M on Gs, unit + province x wave (F2) and unit + district x wave (F4);
  (b0) y on M / SD(M), F2 (descriptive, as the old table);
  (b1) y on M / SD(M) and Gs jointly, F2 (coefficient of M conditional on X; descriptive);
  (cb) y on Gs on the item sample, F2.
Aid 2011 (cross-section): aid items on N_2011 / SD and L_2011 / SD, province FE + ln(pop 2010), v8 sample.
Reading: signs of a x b only; no direct / indirect split (sequential ignorability is not credible).
Input : 4. cleandata/q30_pop_pu{040,025}_v2.parquet, q01_crosswalk_2011.parquet, q01_satuan_2011.parquet, q17_indeks_semua.parquet,
        q33_butir_desa.parquet, q35_butir_lain.parquet, q37_butir_semua.parquet; ../4. cleandata/podes_desa_tambahan.parquet;
        ../00. input/cassidy/extracted/census/pop_village_2010.dta
Output: 5. output/tables/q45/q45_{hasil,bantuan,cek}.csv (aggregates only); 2. log/q45_dekomposisi_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q45_dekomposisi_v8.py"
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
CLEAN, TAB, CLEAN_OLD = V2 / "4. cleandata", V2 / "5. output/tables", ROOT / "4. cleandata"
OUT = TAB / "q45"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q45_dekomposisi_v8")
log.info("# q45 started (D169)")
W5 = [2011, 2014, 2018, 2021, 2024]
IDX = ["MMI_SM", "PGA_SM"]
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
ITEMS = {  # item: (mechanism, source file)
    "gotong_umum_mayoritas": ("M1", "q33_butir_desa"), "gotong_musibah_mayoritas": ("M1", "q33_butir_desa"),
    "gotong_musibah_ada": ("M1", "q33_butir_desa"), "musy_n": ("M1", "q33_butir_desa"),
    "internet_4g": ("M2", "q33_butir_desa"), "kam_regu": ("M3", "q33_butir_desa"), "kam_pos": ("M3", "q33_butir_desa"),
    "jalur_evakuasi": ("M4", "q35_butir_lain"), "rpjmdes_ada": ("M4", "q37_butir_semua"), "jalan_r4_tahun": ("C6", "q35_butir_lain")}
AID = ["aid_kab", "aid_prov", "aid_center", "aid_nongov", "aid_comm"]
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q45_cek.csv", index=False)
    assert lolos, nama


def demean(A, ui, gi, tol=1e-12, it=10000):
    """Two-way FE (unit, group x wave) by alternating projections; exact for balanced panels at convergence."""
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
    """OLS with CR1 cluster covariance; returns b, se, p (t with G-1 df), G."""
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    kk = np.unique(cl, return_inverse=True)[1]
    G_ = kk.max() + 1
    S = np.vstack([np.bincount(kk, X[:, j] * e, minlength=G_) for j in range(X.shape[1])]).T
    V = XtXi @ (S.T @ S) @ XtXi * G_ / (G_ - 1)
    se = np.sqrt(np.diag(V))
    return b, se, 2 * stats.t.sf(np.abs(b / se), G_ - 1), G_


def kec_of(codes, kab):
    """q24 rule (as q40)."""
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


def est(d, ycol, xcols, grp):
    """FE regression of ycol on xcols with unit + grp x wave FE and ln pop x wave (FWL); both cluster levels."""
    ui = np.unique(d.unit11_id, return_inverse=True)[1]
    gi = np.unique(d[grp].astype(str) + "_" + d.wave.astype(str), return_inverse=True)[1]
    ws = sorted(d.wave.unique())
    Zc = np.column_stack([(d.wave == w).to_numpy(float) * d.lnpop.to_numpy(float) for w in ws[1:]])
    A = demean(np.column_stack([d[ycol].to_numpy(float)] + [d[c].to_numpy(float) for c in xcols] + [Zc]), ui, gi)
    k = 1 + len(xcols)
    P = np.linalg.lstsq(A[:, k:], A[:, :k], rcond=None)[0]
    R = A[:, :k] - A[:, k:] @ P
    out = {}
    for nm in ("kec", "kab"):
        b, se, p, G_ = ols_cl(R[:, 0], R[:, 1:], d[nm].to_numpy())
        out[nm] = (b, se, p, G_)
    return out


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

VI = None
for src in sorted({s for _, s in ITEMS.values()}):
    cols = [i for i, (_, s) in ITEMS.items() if s == src]
    X = pd.read_parquet(CLEAN / f"{src}.parquet", columns=["wave", "code"] + cols)
    X["code"] = X.code.astype(str).str.zfill(10)
    VI = X if VI is None else VI.merge(X, on=["wave", "code"], how="outer", validate="1:1")
MV = CW.merge(VI, on=["wave", "code"], how="left", validate="1:1")
UI = MV.groupby(["unit11_id", "wave"])[list(ITEMS)].mean().reset_index()   # mean over answering member villages
log.info("village coverage of items by wave:\n" + MV.groupby("wave")[list(ITEMS)].apply(lambda x: x.notna().mean()).round(3).to_string())
AIDV = pd.read_parquet(CLEAN_OLD / "podes_desa_tambahan.parquet", columns=["code", "wave"] + AID)
AIDV = AIDV[AIDV.wave == 2011].copy()
AIDV["code"] = AIDV.code.astype(str).str.zfill(10)
for c in AID:
    AIDV[c] = 100 * pd.to_numeric(AIDV[c], errors="raise").astype(float)
UA = CW[CW.wave == 2011].merge(AIDV, on=["wave", "code"], how="left", validate="1:1").groupby("unit11_id")[AID].mean()

Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010 & (Q40.spek == 2)]

R, RB = [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates()
    units = units[UP.reindex(units).lengkap.to_numpy(bool)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)].merge(EXP.drop(columns=[f"G_{k}" for k in IDX]), on=["unit11_id", "wave"], how="left", validate="1:1")
    S = SAT.reindex(units).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    Q = Q.join(S[["prov", "kab", "kec"]], on="unit11_id")
    Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    Q = Q.merge(UI, on=["unit11_id", "wave"], how="left", validate="1:1")
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}
    for k in IDX:
        Q[f"Gs_{k}"] = Q[f"G_{k}"] / SD[k]
    e_ = max(float(np.abs(Q[f"G_{k}"] - Q[f"N_{k}"] - Q[f"L_{k}"]).max()) for k in IDX)
    cek(f"C1 {pop} G = N + L", f"{e_:.1e}", e_ < 1e-9)
    log.info(f"{pop}: {len(units):,} units; y mean {Q.y.mean():.4f}; SD {({k: round(v, 6) for k, v in SD.items()})}")
    # gate: y on Gs, 5 waves, F2 = q40
    for k in IDX:
        o = est(Q, "y", [f"Gs_{k}"], "prov")
        r = Q40[(Q40.populasi == pop) & (Q40.indeks == k)].iloc[0]
        cek(f"G0 {pop} {k} y on Gs (F2) = q40", f"b {o['kec'][0][0]:.8f} vs {r.b:.8f}; se_kec {o['kec'][1][0]:.6f} vs {r.se_kec:.6f}",
            abs(o["kec"][0][0] - r.b) < 1e-7 and abs(o["kec"][1][0] - r.se_kec) < 1e-6 and abs(o["kab"][1][0] - r.se_kab) < 1e-6)
    for it, (mech, _) in ITEMS.items():
        d = Q[Q[it].notna()].copy()
        sdm = d[it].std(ddof=1)
        d["Ms"] = d[it] / sdm
        gel = sorted(d.wave.unique())
        for k in IDX:
            row = dict(populasi=pop, butir=it, mekanisme=mech, indeks=k, gelombang="-".join(map(str, gel)), n_obs=len(d),
                       n_satuan=d.unit11_id.nunique(), rata=float(d[it].mean()), sd_butir=sdm, sd_g=SD[k], rata_y=float(d.y.mean()))
            for tag, ycol, xc, grp in (("a_F2", it, [f"Gs_{k}"], "prov"), ("a_F4", it, [f"Gs_{k}"], "kab"),
                                       ("b0", "y", ["Ms"], "prov"), ("b1", "y", ["Ms", f"Gs_{k}"], "prov"),
                                       ("cb", "y", [f"Gs_{k}"], "prov")):
                o = est(d, ycol, xc, grp)
                row[tag] = float(o["kec"][0][0])
                for cl in ("kec", "kab"):
                    row[f"se_{tag}_{cl}"], row[f"p_{tag}_{cl}"] = float(o[cl][1][0]), float(o[cl][2][0])
                if tag == "b1":
                    row["c_given_M"] = float(o["kec"][0][1])
            row["tanda_ab0"] = int(np.sign(row["a_F2"]) * np.sign(row["b0"]))
            row["tanda_ab1"] = int(np.sign(row["a_F2"]) * np.sign(row["b1"]))
            R.append(row)
    # aid 2011 cross-section: N_2011 / SD and L_2011 / SD, province FE + ln pop
    d0 = Q[Q.wave == 2011].join(UA, on="unit11_id")
    for oc in AID:
        dd = d0[d0[oc].notna()]
        gi = np.unique(dd.prov, return_inverse=True)[1]
        for k in IDX:
            A = np.column_stack([dd[oc], dd[f"N_{k}"] / SD[k], dd[f"L_{k}"] / SD[k], dd.lnpop]).astype(float)
            A = A - np.vstack([np.bincount(gi, A[:, j]) / np.bincount(gi) for j in range(A.shape[1])]).T[gi]
            row = dict(populasi=pop, luaran=oc, indeks=k, n_satuan=len(dd), rata=float(dd[oc].mean()))
            for cl in ("kec", "kab"):
                b, se, p, G_ = ols_cl(A[:, 0], A[:, 1:], dd[cl].to_numpy())
                row.update({"b_N": float(b[0]), "b_L": float(b[1]), f"se_N_{cl}": float(se[0]), f"p_N_{cl}": float(p[0]),
                            f"se_L_{cl}": float(se[1]), f"p_L_{cl}": float(p[1])})
            RB.append(row)

D = pd.DataFrame(R)
B = pd.DataFrame(RB)
D.to_csv(OUT / "q45_hasil.csv", index=False)
B.to_csv(OUT / "q45_bantuan.csv", index=False)
L = D[(D.populasi == "PU040") & (D.indeks == "MMI_SM")].set_index("butir")
with pd.option_context("display.width", 260, "display.max_columns", 40):
    log.info("LOCKED (PU040, index 10; a per SD of the v8 stock; b per SD of the item; SE kecamatan):\n" + L[[
        "mekanisme", "gelombang", "n_satuan", "rata", "a_F2", "se_a_F2_kec", "p_a_F2_kec", "p_a_F2_kab", "a_F4", "se_a_F4_kec", "p_a_F4_kec",
        "b0", "se_b0_kec", "p_b0_kec", "b1", "se_b1_kec", "p_b1_kec", "cb", "c_given_M", "tanda_ab0", "tanda_ab1"]].round(4).to_string())
    log.info("COMPANION cells (sign of a_F2 and p_kec):\n" + D.pivot_table(index="butir", columns=["populasi", "indeks"], values=["a_F2", "p_a_F2_kec"],
                                                                            aggfunc="first").round(3).to_string())
    log.info("AID 2011 (province FE + ln pop; per SD of the v8 stock):\n" + B[["populasi", "luaran", "indeks", "n_satuan", "rata", "b_N", "se_N_kec",
                                                                                "se_N_kab", "p_N_kab", "b_L", "se_L_kab", "p_L_kab"]].round(4).to_string(index=False))
cek("C2 rows", f"{len(D)} items x pop x index; {len(B)} aid rows", len(D) == len(ITEMS) * 2 * 2 and len(B) == len(AID) * 2 * 2)
log.info(f"checks: {len(CEK)} passed\n# done (D169)")
