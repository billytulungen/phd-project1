"""
q46_jenis_kejahatan_v8.py  (v2_fable; deviations D170, D171, logged BEFORE this code; EXPLORATORY)
-------------------------
Fight types and crimes in the v8 specification (D165), replacing the pre-v8 numbers (q25_v2: full population, no
population control). Engine copied unchanged from q45 (D169):
  sample: 2011-basis units of PU040 / PU025 (q30 v2) whose every 2011 member village is in SP2010 (as q40/q45);
  control: ln(pop SP2010) x wave dummies (2011 = reference), partialled out (FWL);
  exposure: Gs = G / SD(G over the 5-wave estimation panel, as q40);
  outcome: unit-wave mean over answering member villages of q33 items (0-100), 2011-2024;
  FE: F2 unit + province x wave (locked), F1 unit + wave, F4 unit + district x wave; CR1 SE by kecamatan and kabupaten.
Difference outcomes (coefficient = difference of coefficients on the common sample): y - theft, y - assault,
between-village - between-group fights.
D171 adds the remaining Table 5 items (security, mutual aid, deliberation; family "lain"); the six also in q45 must equal
q45 a_F2 exactly, and the D170 families must be unchanged.
Locked cell: PU040, index 10, F2, kecamatan SE; BH q within family (fight types 6, crimes 9) in the locked cell.
Input : 4. cleandata/q30_pop_pu{040,025}_v2.parquet, q01_crosswalk_2011.parquet, q01_satuan_2011.parquet,
        q17_indeks_semua.parquet, q33_butir_desa.parquet; ../00. input/cassidy/extracted/census/pop_village_2010.dta;
        5. output/tables/q40/q40_twfe.csv (gate), q25_v2/q25_hasil.csv (pre-v8 comparison)
Output: 5. output/tables/q46/q46_{hasil,cek}.csv (aggregates only); 2. log/q46_jenis_kejahatan_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q46_jenis_kejahatan_v8.py"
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
OUT = TAB / "q46"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q46_jenis_kejahatan_v8")
log.info("# q46 started (D170)")
W5 = [2011, 2014, 2018, 2021, 2024]
IDX = ["MMI_SM", "PGA_SM"]
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
FIGHT = [f"konflik_{t}" for t in ["grp", "vil", "sec", "gov", "stu", "eth"]]
CRIME = [f"kej_{c}" for c in ["theft", "robbery", "fraud", "assault", "arson", "rape", "drugs", "gambling", "murder"]]
OTHER = ["kam_regu", "kam_pos", "polisi_pos", "gotong_umum_mayoritas", "gotong_musibah_ada", "gotong_musibah_mayoritas", "musy_n"]
DIFF = {"d_y_theft": ("y", "kej_theft"), "d_y_assault": ("y", "kej_assault"), "d_vil_grp": ("konflik_vil", "konflik_grp")}
FAM = {**{c: "perkelahian" for c in FIGHT}, **{c: "kejahatan" for c in CRIME}, **{c: "selisih" for c in DIFF}, **{c: "lain" for c in OTHER}, "y": "utama"}
SPECS = {"F2": "prov", "F1": "one", "F4": "kab"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q46_cek.csv", index=False)
    assert lolos, nama


def demean(A, ui, gi, tol=1e-12, it=10000):
    """Two-way FE (unit, group x wave) by alternating projections (as q45)."""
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
    """OLS with CR1 cluster covariance; returns b, se, p (t with G-1 df), G (as q45)."""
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
    """FE regression with unit + grp x wave FE and ln pop x wave (FWL); both cluster levels (as q45)."""
    ui = np.unique(d.unit11_id, return_inverse=True)[1]
    gi = np.unique(d[grp].astype(str) + "_" + d.wave.astype(str), return_inverse=True)[1]
    ws = sorted(d.wave.unique())
    Zc = np.column_stack([(d.wave == w).to_numpy(float) * d.lnpop.to_numpy(float) for w in ws[1:]])
    A = demean(np.column_stack([d[ycol].to_numpy(float)] + [d[c].to_numpy(float) for c in xcols] + [Zc]), ui, gi)
    k = 1 + len(xcols)
    P = np.linalg.lstsq(A[:, k:], A[:, :k], rcond=None)[0]
    R = A[:, :k] - A[:, k:] @ P
    return {nm: ols_cl(R[:, 0], R[:, 1:], d[nm].to_numpy()) for nm in ("kec", "kab")}


def bh(p):
    """Benjamini-Hochberg q values."""
    p = np.asarray(p, float)
    n = len(p)
    o = np.argsort(p)
    q = np.empty(n)
    q[o] = np.minimum.accumulate((p[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    return np.minimum(q, 1)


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

X = pd.read_parquet(CLEAN / "q33_butir_desa.parquet", columns=["wave", "code"] + FIGHT + CRIME + OTHER)
X["code"] = X.code.astype(str).str.zfill(10)
for c in FIGHT + CRIME + [o for o in OTHER if o != "musy_n"]:
    v = X.loc[X.wave.isin(W5), c].dropna()
    assert v.isin([0, 100]).all(), c
MV = CW.merge(X, on=["wave", "code"], how="left", validate="1:1")
log.info("village coverage by wave:\n" + MV.groupby("wave")[FIGHT + CRIME + OTHER].apply(lambda x: x.notna().mean()).round(3).to_string())
UI = MV.groupby(["unit11_id", "wave"])[FIGHT + CRIME + OTHER].mean().reset_index()

Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010]
Q25 = pd.read_csv(TAB / "q25_v2/q25_hasil.csv")
Q25 = Q25[Q25.spek == 2][["populasi", "luaran", "indeks", "b", "se_kab", "p_t_kab", "rata", "n_satuan"]].rename(
    columns={"b": "b_prav8", "se_kab": "se_kab_prav8", "p_t_kab": "p_kab_prav8", "rata": "rata_prav8", "n_satuan": "n_satuan_prav8"})

R = []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates()
    units = units[UP.reindex(units).lengkap.to_numpy(bool)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)].merge(EXP.drop(columns=[f"G_{k}" for k in IDX]), on=["unit11_id", "wave"], how="left", validate="1:1")
    S = SAT.reindex(units).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    Q = Q.join(S[["prov", "kab", "kec"]], on="unit11_id")
    Q["one"] = 0
    Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    Q = Q.merge(UI, on=["unit11_id", "wave"], how="left", validate="1:1")
    for dn, (a, b) in DIFF.items():
        Q[dn] = Q[a] - Q[b]
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}
    for k in IDX:
        Q[f"Gs_{k}"] = Q[f"G_{k}"] / SD[k]
    log.info(f"{pop}: {len(units):,} units; {len(Q):,} unit-waves; SD {({k: round(v, 6) for k, v in SD.items()})}")
    for k in IDX:
        for sp, grp in (("F2", "prov"), ("F1", "one")):
            o = est(Q, "y", [f"Gs_{k}"], grp)
            r = Q40[(Q40.populasi == pop) & (Q40.indeks == k) & (Q40.spek == int(sp[1]))].iloc[0]
            cek(f"G0 {pop} {k} {sp} y on Gs = q40", f"b {o['kec'][0][0]:.8f} vs {r.b:.8f}; se_kec {o['kec'][1][0]:.6f} vs {r.se_kec:.6f}",
                abs(o["kec"][0][0] - r.b) < 1e-7 and abs(o["kec"][1][0] - r.se_kec) < 1e-6 and abs(o["kab"][1][0] - r.se_kab) < 1e-6)
    for oc in ["y"] + FIGHT + CRIME + list(DIFF) + OTHER:
        d = Q[Q[oc].notna()]
        for k in IDX:
            for sp, grp in SPECS.items():
                o = est(d, oc, [f"Gs_{k}"], grp)
                b = float(o["kec"][0][0])
                row = dict(populasi=pop, luaran=oc, keluarga=FAM[oc], indeks=k, spek=sp, n_obs=len(d), n_satuan=d.unit11_id.nunique(),
                           gelombang="-".join(map(str, sorted(d.wave.unique()))), rata=float(d[oc].mean()), sd_g=SD[k], b=b)
                for cl in ("kec", "kab"):
                    _, se, p, G_ = o[cl]
                    t = stats.t.ppf(0.975, G_ - 1)
                    row.update({f"se_{cl}": float(se[0]), f"p_{cl}": float(p[0]), f"G_{cl}": int(G_),
                                f"ci_lo_{cl}": b - t * float(se[0]), f"ci_hi_{cl}": b + t * float(se[0])})
                row["pct_rata"] = 100 * b / row["rata"] if FAM[oc] != "selisih" and row["rata"] > 0 else np.nan
                R.append(row)

D = pd.DataFrame(R)
D["q_bh_kec"] = np.nan
for fam in ("perkelahian", "kejahatan", "lain"):
    for pop in POPS:
        for k in IDX:
            for sp in SPECS:
                m = (D.keluarga == fam) & (D.populasi == pop) & (D.indeks == k) & (D.spek == sp)
                D.loc[m, "q_bh_kec"] = bh(D.loc[m, "p_kec"])
D = D.merge(Q25, on=["populasi", "luaran", "indeks"], how="left")
D.to_csv(OUT / "q46_hasil.csv", index=False)

# checks: y in this run equals gate; difference coefficient = difference of coefficients on the common sample
L = D[(D.populasi == "PU040") & (D.indeks == "MMI_SM") & (D.spek == "F2")].set_index("luaran")
cek("C1 rows", f"{len(D)}", len(D) == (1 + len(FIGHT) + len(CRIME) + len(DIFF) + len(OTHER)) * 2 * 2 * 3)
# D171: same as q45 a_F2 for the six shared items; D170 families unchanged
Q45 = pd.read_csv(TAB / "q45/q45_hasil.csv")[["populasi", "butir", "indeks", "a_F2", "se_a_F2_kec", "se_a_F2_kab"]]
m = D[D.spek == "F2"].merge(Q45, left_on=["populasi", "luaran", "indeks"], right_on=["populasi", "butir", "indeks"])
e_ = max(np.abs(m.b - m.a_F2).max(), np.abs(m.se_kec - m.se_a_F2_kec).max(), np.abs(m.se_kab - m.se_a_F2_kab).max())
cek("C3 shared items = q45 a_F2", f"{len(m)} cells; max diff {e_:.1e}", len(m) == 6 * 2 * 2 and e_ < 1e-8)
OLD = V2 / "3. temp/q46_hasil_d170.csv"
if OLD.exists():
    o_ = pd.read_csv(OLD).merge(D, on=["populasi", "luaran", "indeks", "spek"], suffixes=("_o", ""))
    e_ = max(np.abs(o_.b - o_.b_o).max(), np.abs(o_.se_kec - o_.se_kec_o).max(), np.abs(o_.q_bh_kec - o_.q_bh_kec_o).max())
    cek("C4 D170 rows unchanged", f"{len(o_)} rows; max diff {e_:.1e}", len(o_) == 228 and e_ < 1e-10)
for dn, (a, b) in DIFF.items():
    same_n = L.loc[dn, "n_obs"] == L.loc[a, "n_obs"] == L.loc[b, "n_obs"]
    if same_n:
        e_ = abs(L.loc[dn, "b"] - (L.loc[a, "b"] - L.loc[b, "b"]))
        cek(f"C2 {dn}: b(diff) = b(a) - b(b)", f"{e_:.1e}", e_ < 1e-8)
    else:
        log.info(f"NOTE {dn}: samples differ (n {L.loc[dn, 'n_obs']}, {L.loc[a, 'n_obs']}, {L.loc[b, 'n_obs']}); identity not checked")
with pd.option_context("display.width", 260, "display.max_columns", 40):
    log.info("LOCKED (PU040, index 10, F2; per SD of the v8 stock; SE kecamatan, p kabupaten; pre-v8 = q25_v2 F2):\n" + L[[
        "keluarga", "n_satuan", "rata", "b", "se_kec", "p_kec", "ci_lo_kec", "ci_hi_kec", "p_kab", "pct_rata", "q_bh_kec",
        "b_prav8", "p_kab_prav8"]].round(4).to_string())
    log.info("COMPANIONS (b with p_kec):\n" + D.pivot_table(index="luaran", columns=["populasi", "indeks", "spek"], values="b",
                                                             aggfunc="first").round(3).to_string())
    log.info("COMPANIONS p_kec:\n" + D.pivot_table(index="luaran", columns=["populasi", "indeks", "spek"], values="p_kec",
                                                    aggfunc="first").round(3).to_string())
log.info(f"checks: {len(CEK)} passed\n# done (D170, D171)")
