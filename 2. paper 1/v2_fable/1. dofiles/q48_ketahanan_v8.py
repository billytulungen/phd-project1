"""
q48_ketahanan_v8.py  (v2_fable; deviation D174, logged BEFORE this code; EXPLORATORY)
-------------------
Robustness and descriptive tables for draft v8, plain TWFE in the v8 specification (D165; engine as q46/q47):
  sample: 2011-basis units of PU040 / PU025 (q30 v2) whose every 2011 member village is in SP2010;
  control: ln(pop SP2010) x wave dummies (first wave of the sample = reference), partialled out (FWL);
  exposure: Gs = G / SD(G over the 5-wave estimation panel, as q40); FE unit + province x wave (F2);
  CR1 SE by kecamatan and kabupaten, p from t(G - 1).
(1) lead placebo: y_it on Gs_it and Ns_{i,t+1} / SD(G) (shaking between census t and t+1), waves 2011-2021;
(2) leave-out: without Central Sulawesi (72), without West Nusa Tenggara (52), without wave 2021, without 72 and 2021;
(3) descriptive statistics of the estimation samples;
(4) balance: pre-panel characteristics (q42 moderators: PODES 2003 items, Bazzi F/P; ln pop 2010) on the unit mean of Gs
    over 2011-2024, province FE, district-clustered SE.
Gate: y on Gs, 5 waves, F2 = q40.
Input : 4. cleandata/q30_pop_pu{040,025}_v2.parquet, q01_crosswalk_2011.parquet, q01_satuan_2011.parquet, q17_indeks_semua.parquet,
        q33_butir_desa.parquet; ../4. cleandata/podes_desa_{gelombang,tambahan}.parquet, crosswalk_induk2003.parquet (via the
        q42 moderator block, executed verbatim); census 2010 population; Bazzi district file
Output: 5. output/tables/q48/q48_{lead,buang,deskriptif,seimbang,cek}.csv (aggregates only); 2. log/q48_ketahanan_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q48_ketahanan_v8.py"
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
OUT = TAB / "q48"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q48_ketahanan_v8")
log.info("# q48 started (D174)")
W5 = [2011, 2014, 2018, 2021, 2024]
IDX = ["MMI_SM", "PGA_SM"]
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
NEXT = {2011: 2014, 2014: 2018, 2018: 2021, 2021: 2024}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q48_cek.csv", index=False)
    assert lolos, nama


def demean(A, ui, gi, tol=1e-12, it=10000):
    """Two-way FE by alternating projections (as q46/q47)."""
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


def est(d, ycol, X, grp="prov"):
    """FE regression with unit + grp x wave FE and ln pop x wave (FWL); both cluster levels."""
    ui = np.unique(d.unit11_id, return_inverse=True)[1]
    gi = np.unique(d[grp].astype(str) + "_" + d.wave.astype(str), return_inverse=True)[1]
    ws = sorted(d.wave.unique())
    Zc = np.column_stack([(d.wave == w).to_numpy(float) * d.lnpop.to_numpy(float) for w in ws[1:]])
    A = demean(np.column_stack([d[ycol].to_numpy(float)] + list(X) + [Zc]), ui, gi)
    k = 1 + len(X)
    P = np.linalg.lstsq(A[:, k:], A[:, :k], rcond=None)[0]
    R = A[:, :k] - A[:, k:] @ P
    return {nm: ols_cl(R[:, 0], R[:, 1:], d[nm].to_numpy()) for nm in ("kec", "kab")}


def row_from(o, j, base):
    out = dict(base)
    for nm in ("kec", "kab"):
        b, V, G_ = o[nm]
        se = float(np.sqrt(V[j, j]))
        t = stats.t.ppf(0.975, G_ - 1)
        out.update({"b": float(b[j]), f"se_{nm}": se, f"p_{nm}": tp(b[j], se, G_), f"G_{nm}": int(G_),
                    f"ci_lo_{nm}": float(b[j]) - t * se, f"ci_hi_{nm}": float(b[j]) + t * se})
    return out


# ═════ q42 moderator block, executed verbatim (D166 definitions) ═════════════════════════════════════════════
src = (HERE / "q42_heterogenitas_v8.py").read_text()
s_mods = src[src.index('MODS = {"F_bazzi"'):src.index('OUTC = {"y"')]
s_blk = src[src.index("# ═════ moderators"):src.index("# ═════ SP2010 population")]
ns = dict(np=np, pd=pd, CLEAN=CLEAN, ROOT=ROOT, log=log, cek=cek)
exec(compile(s_mods + s_blk, "q42_heterogenitas_v8.py[moderators]", "exec"), ns)
ZZ, MODS = ns["ZZ"], ns["MODS"]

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
X33 = pd.read_parquet(CLEAN / "q33_butir_desa.parquet", columns=["wave", "code", "konflik_vil", "kej_theft"])
X33["code"] = X33.code.astype(str).str.zfill(10)
UI = CW.merge(X33, on=["wave", "code"], how="left", validate="1:1").groupby(["unit11_id", "wave"])[["konflik_vil", "kej_theft"]].mean().reset_index()
Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010 & (Q40.spek == 2)]

RL, RB, RD, RS = [], [], [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates()
    units = units[UP.reindex(units).lengkap.to_numpy(bool)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)].merge(EXP.drop(columns=[f"G_{k}" for k in IDX]), on=["unit11_id", "wave"], how="left", validate="1:1")
    S = SAT.reindex(units).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    Q = Q.join(S[["prov", "kab", "kec"]], on="unit11_id")
    Q["prov"] = Q.prov.astype(str)
    Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    Q = Q.merge(UI, on=["unit11_id", "wave"], how="left", validate="1:1")
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}
    for k in IDX:
        for c in ("G", "N", "L"):
            Q[f"{c}s_{k}"] = Q[f"{c}_{k}"] / SD[k]
        nxt = Q[["unit11_id", "wave", f"Ns_{k}"]].rename(columns={"wave": "wnext", f"Ns_{k}": f"Nlead_{k}"})
        Q["wnext"] = Q.wave.map(NEXT)
        Q = Q.merge(nxt, on=["unit11_id", "wnext"], how="left", validate="m:1")
    log.info(f"{pop}: {len(units):,} units; SD {({k: round(v, 6) for k, v in SD.items()})}")
    for k in IDX:
        o = est(Q, "y", [Q[f"Gs_{k}"].to_numpy(float)])
        r = Q40[(Q40.populasi == pop) & (Q40.indeks == k)].iloc[0]
        cek(f"G0 {pop} {k} y on Gs (F2) = q40", f"b {o['kec'][0][0]:.8f} vs {r.b:.8f}",
            abs(o["kec"][0][0] - r.b) < 1e-7 and abs(np.sqrt(o["kab"][1][0, 0]) - r.se_kab) < 1e-6)
        base0 = row_from(o, 0, dict(populasi=pop, indeks=k, uji="utama", koef="G", n_satuan=Q.unit11_id.nunique(), n_obs=len(Q),
                                    rata=float(Q.y.mean())))
        RB.append(base0)
        # (1) lead placebo
        d = Q[Q.wave <= 2021].copy()
        cek(f"C1 {pop} {k} lead defined on 2011-2021", int(d[f"Nlead_{k}"].isna().sum()), d[f"Nlead_{k}"].notna().all())
        o = est(d, "y", [d[f"Gs_{k}"].to_numpy(float), d[f"Nlead_{k}"].to_numpy(float)])
        b_ = dict(populasi=pop, indeks=k, n_satuan=d.unit11_id.nunique(), n_obs=len(d), rata=float(d.y.mean()))
        RL.append(row_from(o, 1, dict(b_, koef="lead_N_t+1")))
        RL.append(row_from(o, 0, dict(b_, koef="G_t")))
        o = est(d, "y", [d[f"Gs_{k}"].to_numpy(float)])
        RL.append(row_from(o, 0, dict(b_, koef="G_t_tanpa_lead")))
        # (2) leave-out
        for uji, m in (("tanpa_sulteng", Q.prov != "72"), ("tanpa_ntb", Q.prov != "52"), ("tanpa_2021", Q.wave != 2021),
                       ("tanpa_sulteng_2021", (Q.prov != "72") & (Q.wave != 2021))):
            d = Q[m]
            o = est(d, "y", [d[f"Gs_{k}"].to_numpy(float)])
            RB.append(row_from(o, 0, dict(populasi=pop, indeks=k, uji=uji, koef="G", n_satuan=d.unit11_id.nunique(), n_obs=len(d),
                                          rata=float(d.y.mean()))))
    # (3) descriptive
    U1 = Q.drop_duplicates("unit11_id")
    for v, lab in (("y", "mass fight"), ("konflik_vil", "fight between villages"), ("kej_theft", "theft"),
                   ("G_MMI_SM", "stock, intensity above V"), ("G_PGA_SM", "stock, PGA"), ("N_MMI_SM", "new shaking, intensity"),
                   ("L_MMI_SM", "older stock, intensity")):
        x = Q[v].dropna()
        RD.append(dict(populasi=pop, variabel=v, label=lab, tingkat="satuan-gelombang", n=len(x), rata=x.mean(), sd=x.std(ddof=1),
                       min=x.min(), maks=x.max(), pangsa_nol=float((x == 0).mean())))
    x = UP.reindex(U1.unit11_id)["pop"]
    RD.append(dict(populasi=pop, variabel="pop2010", label="population 2010", tingkat="satuan", n=int(x.notna().sum()), rata=x.mean(),
                   sd=x.std(ddof=1), min=x.min(), maks=x.max(), pangsa_nol=float((x == 0).mean())))
    # (4) balance on pre-panel characteristics
    mg = Q.groupby("unit11_id")["Gs_MMI_SM"].mean()
    B = pd.DataFrame({"mG": mg}).join(ZZ).join(S[["prov", "kab"]])
    B["lnpop2010"] = np.log(UP.reindex(B.index)["pop"])
    for z in list(MODS) + ["lnpop2010"]:
        bb = B[B[z].notna()]
        gi = np.unique(bb.prov.astype(str), return_inverse=True)[1]
        M_ = np.column_stack([bb[z], bb.mG]).astype(float)
        M_ = M_ - np.vstack([np.bincount(gi, M_[:, j]) / np.bincount(gi) for j in range(2)]).T[gi]
        b, V, G_ = ols_cl(M_[:, 0], M_[:, [1]], bb.kab.to_numpy())
        se = float(np.sqrt(V[0, 0]))
        RS.append(dict(populasi=pop, ciri=z, n_satuan=len(bb), rata=float(bb[z].mean()), sd=float(bb[z].std(ddof=1)), b=float(b[0]),
                       se_kab=se, p_kab=tp(b[0], se, G_), b_per_sd_ciri=float(b[0]) / float(bb[z].std(ddof=1)), sd_mG=float(bb.mG.std(ddof=1))))

for nm, R_ in (("lead", RL), ("buang", RB), ("deskriptif", RD), ("seimbang", RS)):
    pd.DataFrame(R_).to_csv(OUT / f"q48_{nm}.csv", index=False)
cek("C2 rows", f"{len(RL)}, {len(RB)}, {len(RD)}, {len(RS)}",
    len(RL) == 2 * 2 * 3 and len(RB) == 2 * 2 * 5 and len(RD) == 2 * 8 and len(RS) == 2 * (len(MODS) + 1))
with pd.option_context("display.width", 260, "display.max_rows", 200, "display.max_columns", 30):
    log.info("lead:\n" + pd.DataFrame(RL).round(4).to_string(index=False))
    log.info("leave-out:\n" + pd.DataFrame(RB)[["populasi", "indeks", "uji", "n_satuan", "n_obs", "rata", "b", "se_kec", "p_kec", "se_kab",
                                                 "p_kab", "ci_lo_kab", "ci_hi_kab"]].round(4).to_string(index=False))
    log.info("descriptive:\n" + pd.DataFrame(RD).round(4).to_string(index=False))
    log.info("balance:\n" + pd.DataFrame(RS).round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed\n# done (D174)")
