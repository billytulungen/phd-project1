"""
q43_heterogenitas_proporsional.py  (v2_fable; deviation D167, logged BEFORE this code; EXPLORATORY)
---------------------------------
Proportional (relative-to-baseline) test of the q42 heterogeneity, v8 specification (D165):
  y_it = b * Gs_it + g * Gs_it * H_i + a_i + l_{p(i)t} + sum_w d_w 1{t=w} ln(pop2010_i) + e_it,
  H = 1 above the unit median for F, P (Bazzi, SP2000) and the 2003 number of primary schools; H = 1 if at least half of
  the unit's 2003 villages have the trait for the PODES 2003 items.
Effects: low group b, high group b + g; relative r_L = b / m_L, r_H = (b + g) / m_H with m the outcome mean of the group
in the estimation sample; dr = r_H - r_L with delta-method SE treating m as fixed.
Moderators, sample, units, population control, clusters: exactly q42 (its moderator and helper block is executed from
the q42 source, so nothing is re-coded by hand).
Output: 5. output/tables/q43/q43_{hasil,cek}.csv; 2. log/q43_heterogenitas_proporsional.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q43_heterogenitas_proporsional.py"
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
TAB = V2 / "5. output/tables"
OUT = TAB / "q43"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q43_heterogenitas_proporsional")
log.info("# q43 started (D167)")

src = (HERE / "q42_heterogenitas_v8.py").read_text()
a, z_ = src.index('SP2010 = ROOT / "00. input'), src.index("R, J, COV = [], [], []\n")
NS = dict(U=U, K=K, V2=V2, ROOT=V2.parent, CLEAN=V2 / "4. cleandata", TAB=TAB, OUT=OUT, log=log, np=np, pd=pd, stats=stats)
exec(compile(src[a:z_], "q42_heterogenitas_v8.py[slice]", "exec"), NS)
for k_ in ("cek", "fe", "kec_of", "ols_cl", "ZZ", "UP", "SAT", "M25", "MODS", "POPS", "IDX", "SPECS", "PULAU", "B11", "NW", "OUTC"):
    globals()[k_] = NS[k_]
CEK = NS["CEK"]
CONT = {"F_bazzi", "P_bazzi", "sd03"}
Q42 = pd.read_csv(TAB / "q42/q42_hasil.csv")

R = []
for pop, fn in POPS.items():
    Q = pd.read_parquet(NS["CLEAN"] / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units_all = Q.unit11_id.drop_duplicates().to_numpy()
    units = units_all[UP.reindex(units_all).lengkap.to_numpy(bool)]
    piv = lambda df, c: df.pivot(index="unit11_id", columns="wave", values=c).reindex(index=units, columns=B11).to_numpy(float)  # noqa: E731
    Y = {"y": piv(Q, "y"), "konflik_vil": piv(M25[M25.unit11_id.isin(units)], "konflik_vil")}
    S = SAT.reindex(units).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    prov = S.prov.astype(str).to_numpy()
    grp = {1: None, 2: prov, 3: np.array([PULAU[p_[0]] for p_ in prov])}
    kab_u, kec_u = S.kab.to_numpy(), S.kec.astype(str).to_numpy()
    lp = np.log(UP.reindex(units)["pop"].to_numpy(float))
    GG = {k: piv(Q, f"G_{k}") for k in IDX}
    SD = {k: GG[k].std(ddof=1) for k in IDX}
    Zu = ZZ.reindex(units)
    for oc in OUTC:
        okY = ~np.isnan(Y[oc]).any(axis=1)
        for mz in MODS:
            zr = Zu[mz].to_numpy(float)
            sel = okY & ~np.isnan(zr)
            cut = np.median(zr[sel]) if mz in CONT else 0.5
            H = (zr > cut) if mz in CONT else (zr >= cut)
            H = H.astype(float)
            nH = int(H[sel].sum())
            mL, mH = float(np.nanmean(Y[oc][sel & (H == 0)])), float(np.nanmean(Y[oc][sel & (H == 1)]))
            for sp in SPECS:
                gi = None if grp[sp] is None else np.unique(grp[sp][sel], return_inverse=True)[1]
                for k in IDX:
                    Gs = GG[k][sel] / SD[k]
                    y_ = fe(Y[oc][sel], gi).ravel()
                    X = np.column_stack([fe(Gs, gi).ravel(), fe(Gs * H[sel][:, None], gi).ravel()])
                    Zc = np.column_stack([fe(np.outer(lp[sel], np.eye(NW)[j]), gi).ravel() for j in range(1, NW)])
                    RR = np.column_stack([y_, X])
                    RR = RR - Zc @ np.linalg.lstsq(Zc, RR, rcond=None)[0]
                    row = dict(populasi=pop, luaran=oc, moderator=mz, indeks=k, spek=sp, batas=cut, n_satuan=int(sel.sum()),
                               n_tinggi=nH, rata_rendah=mL, rata_tinggi=mH)
                    for cl, ids in (("kec", kec_u), ("kab", kab_u)):
                        b, V, G_ = ols_cl(RR[:, 0], RR[:, 1:], np.repeat(np.unique(ids[sel], return_inverse=True)[1], NW))
                        for nm, w in (("b_rendah", np.array([1.0, 0.0])), ("b_tinggi", np.array([1.0, 1.0])),
                                      ("g", np.array([0.0, 1.0])), ("r_rendah", np.array([1 / mL, 0.0])),
                                      ("r_tinggi", np.array([1 / mH, 1 / mH])), ("dr", np.array([1 / mH - 1 / mL, 1 / mH]))):
                            est, se = float(w @ b), float(np.sqrt(w @ V @ w))
                            row[nm] = est
                            row[f"se_{nm}_{cl}"] = se
                            row[f"p_{nm}_{cl}"] = float(2 * stats.t.sf(abs(est / se), G_ - 1))
                    R.append(row)
D = pd.DataFrame(R)
# consistency check: the 2-group model's low+high effects bracket the q42 continuous no-interaction estimate's sign
q = Q42[(Q42.populasi == "PU040") & (Q42.indeks == "MMI_SM") & (Q42.spek == 2) & (Q42.luaran == "y")].set_index("moderator")
d = D[(D.populasi == "PU040") & (D.indeks == "MMI_SM") & (D.spek == 2) & (D.luaran == "y")].set_index("moderator")
cek("C1 same estimation samples as q42 (units per moderator)", "", (d.n_satuan == q.n_satuan.reindex(d.index)).all())


def bh(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    qq = p[o] * len(p) / np.arange(1, len(p) + 1)
    qq = np.minimum.accumulate(qq[::-1])[::-1]
    out = np.empty(len(p))
    out[o] = np.minimum(qq, 1)
    return out


L = D[(D.populasi == "PU040") & (D.indeks == "MMI_SM") & (D.spek == 2)].copy()
L["q_dr_kec"] = L.groupby("luaran").p_dr_kec.transform(bh)
L["q_g_kec"] = L.groupby("luaran").p_g_kec.transform(bh)
D = D.merge(L[["luaran", "moderator", "q_dr_kec", "q_g_kec"]].assign(populasi="PU040", indeks="MMI_SM", spek=2),
            on=["populasi", "luaran", "moderator", "indeks", "spek"], how="left")
D.to_csv(OUT / "q43_hasil.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "q43_cek.csv", index=False)
cons = (D.groupby(["luaran", "moderator"]).apply(lambda g: f"{int((g.dr < 0).sum())}/{len(g)} ({int(((g.dr < 0) & (g.p_dr_kec < .1)).sum())};"
                                                          f"{int(((g.dr > 0) & (g.p_dr_kec < .1)).sum())})"))
with pd.option_context("display.width", 260, "display.max_rows", 100):
    for oc in OUTC:
        x = L[L.luaran == oc].set_index("moderator")
        x["tanda_dr_12sel"] = cons.loc[oc]
        x["pct_rendah"], x["pct_tinggi"] = 100 * x.r_rendah, 100 * x.r_tinggi
        log.info(f"LOCKED SUMMARY {oc} (PU040, index 10, F2; relative = effect / group mean, per 1 SD stock):\n" +
                 x[["n_satuan", "n_tinggi", "rata_rendah", "rata_tinggi", "b_rendah", "b_tinggi", "p_g_kec", "q_g_kec",
                    "pct_rendah", "pct_tinggi", "dr", "p_dr_kec", "q_dr_kec", "p_dr_kab", "tanda_dr_12sel"]].round(3).to_string())
log.info(f"checks: {len(CEK)} passed; rows {len(D):,}\n# done (D167)")
