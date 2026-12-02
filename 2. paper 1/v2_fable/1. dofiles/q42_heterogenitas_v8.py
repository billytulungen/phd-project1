"""
q42_heterogenitas_v8.py  (v2_fable; deviation D166, logged BEFORE this code; EXPLORATORY)
-----------------------
Heterogeneity of the v8 main specification (D165) by moderators measured BEFORE the panel:
  y_it = b * Gs_it + g * Gs_it * z_i + a_i + l_{p(i)t} + sum_{w>2011} d_w 1{t=w} ln(pop2010_i) + e_it,
  Gs = G / SD(G over the SP2010 estimation sample, as q40); z = moderator standardised over the units that have it.
Sample: 2011-basis units of PU040 / PU025 (q30 v2) whose every 2011 member village is in SP2010 (q40 "sp2010");
ln(pop SP2010) x wave partialled out by FWL after the exact balanced within transformation (as q40).
Fixed effects: F1 wave, F3 island x wave, F2 province x wave (locked: F2). Indices [9] PGA_SM, [10] MMI_SM (locked: 10).
Inference: CR1 clustered by kecamatan (q24 rule; locked) and by kabupaten; p from t with G - 1 df.
Moderators (all measured before the panel):
  Bazzi & Gudgeon district file (universal 2000 Population Census, 2010 district boundaries): F2010, P2010_delta0p05;
  PODES 2003 (enumerated Aug 2002; items defined and verified in 02c_bersih_podes_tambahan / 02a_bersih_podes), mapped to
  2011 units through the induk-2003 crosswalk: village-weighted mean over the 2003 villages of the induk units that contain
  the unit's 2011 member villages (links of quality "lepas" or "unmatched" dropped).
Outcomes: y (mass fight; main) and the inter-village fight share (q25 unit means; units with any wave missing dropped).
Reported: b at the mean of z, interaction g, effects at the 25th / 75th percentile of z, the no-interaction b on the
same subsample; BH q over moderators within outcome (locked cell); joint model with all moderators on a common sample.
Gate: no interaction, full sp2010 sample, y = q40 (sp2010, population control) for PU040/PU025 x index x F1/F2/F3.
Output: 5. output/tables/q42/q42_{hasil,gabungan,cakupan,cek}.csv; 2. log/q42_heterogenitas_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q42_heterogenitas_v8.py"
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
OUT = TAB / "q42"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q42_heterogenitas_v8")
log.info("# q42 started (D166)")
SP2010 = ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta"
B11 = [2011, 2014, 2018, 2021, 2024]
NW = len(B11)
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
MODS = {"F_bazzi": "Fraksionalisasi etnis kabupaten (SP2000)", "P_bazzi": "Polarisasi etnis kabupaten (SP2000)",
        "adat03": "Lembaga adat ada (PODES 2003)", "multietnis03": "Desa multietnis (PODES 2003)",
        "bpd03": "BPD ada (PODES 2003)", "kota03": "Perkotaan (PODES 2003)", "tani03": "Sumber utama pertanian (PODES 2003)",
        "pasar03": "Pasar bangunan (PODES 2003)", "pusk03": "Puskesmas (PODES 2003)", "sd03": "Jumlah SD, asinh (PODES 2003)",
        "konflik03": "Konflik setahun terakhir (PODES 2003)", "kejahatan03": "Kejahatan inti (PODES 2003)",
        "gempa03": "Gempa dilaporkan 3 tahun (PODES 2003)"}
OUTC = {"y": "Perkelahian massal", "konflik_vil": "Perkelahian antar desa"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q42_cek.csv", index=False)
    assert lolos, nama


def gw(A, gi):
    n_ = np.bincount(gi)
    return np.vstack([np.bincount(gi, A[:, j], minlength=len(n_)) / n_ for j in range(A.shape[1])]).T[gi]


def fe(A, gi):
    """Exact within transformation, balanced panel (as q40): unit FE, then group x wave FE (gi None = wave FE)."""
    r = A - A.mean(1, keepdims=True)
    return r - r.mean(0, keepdims=True) if gi is None else r - gw(r, gi)


def kec_of(codes, kab):
    """q24 rule."""
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


def ols_cl(y, X, cl):
    """OLS with CR1 cluster covariance; returns b, V, number of clusters."""
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    kk = np.unique(cl, return_inverse=True)[1]
    G_ = kk.max() + 1
    S = np.vstack([np.bincount(kk, X[:, j] * e, minlength=G_) for j in range(X.shape[1])]).T
    return b, XtXi @ (S.T @ S) @ XtXi * G_ / (G_ - 1), G_


# ═════ moderators ═══════════════════════════════════════════════════════════════════════════════════════════
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011"]).set_index("unit11_id")
SAT["kab"] = SAT.kab.astype(str).str.zfill(4)
B = pd.read_stata("/Users/billytulungen/PhD Project/0. dataset/replikasi/Bazzi/All2010Kab_Polarization_wdistances.dta",
                  columns=["id_dec10", "F2010", "P2010_delta0p05"])
B["kab"] = B.id_dec10.astype(int).astype(str).str.zfill(4)
assert B.kab.is_unique
ZB = SAT[["kab"]].reset_index().merge(B, on="kab", how="left", validate="m:1").set_index("unit11_id")

T3 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_tambahan.parquet",
                     columns=["wave", "code", "adat_inst", "multi_ethnic", "bpd", "urban", "agri_main", "fac_market", "fac_pusk",
                              "fac_sd_n", "crime_core_any"])
G3 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_gelombang.parquet", columns=["wave", "code", "conf_any", "eq_rep_any"])
V3 = T3[T3.wave == 2003].merge(G3[G3.wave == 2003], on=["wave", "code"], how="outer", validate="1:1")
V3["code"] = V3.code.astype(str).str.zfill(10)
V3 = V3.rename(columns={"adat_inst": "adat03", "multi_ethnic": "multietnis03", "bpd": "bpd03", "urban": "kota03",
                        "agri_main": "tani03", "fac_market": "pasar03", "fac_pusk": "pusk03", "crime_core_any": "kejahatan03",
                        "conf_any": "konflik03", "eq_rep_any": "gempa03"})
V3["sd03"] = np.arcsinh(V3.fac_sd_n)
M03 = [m for m in MODS if m.endswith("03")]
for m in M03:
    vals = V3[m].dropna()
    if m != "sd03":
        cek(f"C0 {m} binary 0/1 in PODES 2003", sorted(vals.unique().tolist())[:4], vals.isin([0, 1]).all())
XI = pd.read_parquet(ROOT / "4. cleandata/crosswalk_induk2003.parquet", columns=["wave", "code", "unit_id", "link", "mutu"])
XI = XI[XI.unit_id.notna() & (XI.mutu != "lepas") & (XI.link != "unmatched")].copy()
XI["code"] = XI.code.astype(str).str.zfill(10)
X03 = XI[XI.wave == 2003][["code", "unit_id"]].merge(V3, on="code", how="inner")
S03 = X03.groupby("unit_id")[M03].agg(["sum", "count"])
S03.columns = [f"{a}|{b_}" for a, b_ in S03.columns]
C11 = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
C11 = C11[C11.has_podes & (C11.wave == 2011)].copy()
C11["code"] = C11.code.astype(str).str.zfill(10)
PAIR = C11.merge(XI[XI.wave == 2011][["code", "unit_id"]], on="code", how="left")[["unit11_id", "unit_id"]].dropna().drop_duplicates()
PS = PAIR.join(S03, on="unit_id")
Z03 = pd.DataFrame({m: PS.groupby("unit11_id")[f"{m}|sum"].sum(min_count=1) / PS.groupby("unit11_id")[f"{m}|count"].sum().replace(0, np.nan)
                    for m in M03})
ZZ = Z03.reindex(SAT.index)
ZZ["F_bazzi"], ZZ["P_bazzi"] = ZB.F2010.reindex(SAT.index), ZB.P2010_delta0p05.reindex(SAT.index)
ZZ = ZZ[list(MODS)]
log.info(f"2003 villages linked to an induk unit: {X03.code.nunique():,} of {V3.code.nunique():,}; "
         f"2011 units with an induk link: {PAIR.unit11_id.nunique():,} of {SAT.shape[0]:,}")

# ═════ SP2010 population (as q40) ═══════════════════════════════════════════════════════════════════════════
SP = pd.read_stata(SP2010, columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
MEM = C11[["code", "unit11_id"]].merge(SP[["code", "pop_2010"]], on="code", how="left")
UP = MEM.groupby("unit11_id").agg(n_desa=("code", "size"), n_cocok=("pop_2010", "count"), pop=("pop_2010", "sum"))
UP["lengkap"] = UP.n_desa == UP.n_cocok
M25 = pd.read_parquet(CLEAN / "q25_mekanisme_satuan.parquet", columns=["unit11_id", "wave", "konflik_vil"])
Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010]

R, J, COV = [], [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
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
    COV.append(dict(populasi=pop, n_satuan=len(units), **{m: float(Zu[m].notna().mean()) for m in MODS}))
    log.info(f"{pop}: {len(units):,} units (sp2010); moderator coverage: {Zu.notna().mean().round(3).to_dict()}")

    def run(oc, sel, zcols, sp, k):
        """Estimate on units sel: regressors Gs and Gs*z for each z column; returns b, V for kec and kab, counts."""
        n = int(sel.sum())
        gi = None if grp[sp] is None else np.unique(grp[sp][sel], return_inverse=True)[1]
        Gs = GG[k][sel] / SD[k]
        cols = [Gs] + [Gs * z[:, None] for z in zcols]
        y_ = fe(Y[oc][sel], gi).ravel()
        X = np.column_stack([fe(c, gi).ravel() for c in cols])
        Zc = np.column_stack([fe(np.outer(lp[sel], np.eye(NW)[j]), gi).ravel() for j in range(1, NW)])
        P_ = np.linalg.lstsq(Zc, np.column_stack([y_, X]), rcond=None)[0]
        R_ = np.column_stack([y_, X]) - Zc @ P_
        y_, X = R_[:, 0], R_[:, 1:]
        out = {}
        for nm, cl in (("kec", np.repeat(np.unique(kec_u[sel], return_inverse=True)[1], NW)),
                       ("kab", np.repeat(np.unique(kab_u[sel], return_inverse=True)[1], NW))):
            out[nm] = ols_cl(y_, X, cl)
        return out, n

    # gate: no interaction, full sample, y = q40
    for k in IDX:
        for sp in SPECS:
            o, n = run("y", np.ones(len(units), bool), [], sp, k)
            r = Q40[(Q40.populasi == pop) & (Q40.indeks == k) & (Q40.spek == sp)].iloc[0]
            b, Vk, _ = o["kec"]
            _, Vb, _ = o["kab"]
            cek(f"G0 {pop} {k} spek {sp} no-interaction = q40", f"b {b[0]:.8f} vs {r.b:.8f}; se_kec {np.sqrt(Vk[0, 0]):.6f} vs {r.se_kec:.6f}",
                abs(b[0] - r.b) < 1e-8 and abs(np.sqrt(Vk[0, 0]) - r.se_kec) < 1e-7 and abs(np.sqrt(Vb[0, 0]) - r.se_kab) < 1e-7)

    for oc in OUTC:
        okY = ~np.isnan(Y[oc]).any(axis=1)
        for mz in MODS:
            zr = Zu[mz].to_numpy(float)
            sel = okY & ~np.isnan(zr)
            mu_, sd_ = zr[sel].mean(), zr[sel].std(ddof=1)
            z = (zr - mu_) / sd_
            z25, z75 = np.quantile(z[sel], [0.25, 0.75])
            for sp in SPECS:
                for k in IDX:
                    o, n = run(oc, sel, [z[sel]], sp, k)
                    o0, _ = run(oc, sel, [], sp, k)
                    row = dict(populasi=pop, luaran=oc, nama_luaran=OUTC[oc], moderator=mz, nama_moderator=MODS[mz], indeks=k,
                               spek=sp, efek_tetap=SPECS[sp], n_satuan=n, rata=float(np.nanmean(Y[oc][sel])),
                               z_rata=mu_, z_sd=sd_, z25=z25, z75=z75, z25_mentah=mu_ + z25 * sd_, z75_mentah=mu_ + z75 * sd_)
                    for cl in ("kec", "kab"):
                        b, V, G_ = o[cl]
                        row[f"n_{cl}"] = G_
                        for nm, w in (("b_rata", np.array([1.0, 0.0])), ("g", np.array([0.0, 1.0])),
                                      ("b_p25", np.array([1.0, z25])), ("b_p75", np.array([1.0, z75]))):
                            est, se = float(w @ b), float(np.sqrt(w @ V @ w))
                            row[nm] = est
                            row[f"se_{nm}_{cl}"] = se
                            row[f"p_{nm}_{cl}"] = float(2 * stats.t.sf(abs(est / se), G_ - 1))
                        b0, V0, _ = o0[cl]
                        row["b_tanpa"] = float(b0[0])
                        row[f"se_b_tanpa_{cl}"] = float(np.sqrt(V0[0, 0]))
                    R.append(row)
        # joint model on the common sample (all moderators)
        Zall = Zu[list(MODS)].to_numpy(float)
        sel = okY & ~np.isnan(Zall).any(axis=1)
        zs = [(Zall[sel, j] - Zall[sel, j].mean()) / Zall[sel, j].std(ddof=1) for j in range(len(MODS))]
        for k in IDX:
            o, n = run(oc, sel, zs, 2, k)
            for cl in ("kec", "kab"):
                b, V, G_ = o[cl]
                for j, nm in enumerate(["G"] + list(MODS)):
                    se = float(np.sqrt(V[j, j]))
                    J.append(dict(populasi=pop, luaran=oc, indeks=k, spek=2, n_satuan=n, klaster=cl, n_klaster=G_, suku=nm,
                                  b=float(b[j]), se=se, p=float(2 * stats.t.sf(abs(b[j] / se), G_ - 1))))
D = pd.DataFrame(R)


def bh(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    q = p[o] * len(p) / np.arange(1, len(p) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(len(p))
    out[o] = np.minimum(q, 1)
    return out


L = D[(D.populasi == "PU040") & (D.indeks == "MMI_SM") & (D.spek == 2)].copy()
L["q_g_kec"] = L.groupby("luaran").p_g_kec.transform(bh)
L["q_g_kab"] = L.groupby("luaran").p_g_kab.transform(bh)
D = D.merge(L[["luaran", "moderator", "q_g_kec", "q_g_kab"]].assign(populasi="PU040", indeks="MMI_SM", spek=2),
            on=["populasi", "luaran", "moderator", "indeks", "spek"], how="left")
cons = (D[D.luaran.isin(OUTC)].groupby(["luaran", "moderator"])
        .apply(lambda g: f"{int((g.g < 0).sum())}/{len(g)} ({int(((g.g < 0) & (g.p_g_kec < .1)).sum())};{int(((g.g > 0) & (g.p_g_kec < .1)).sum())})"))
D.to_csv(OUT / "q42_hasil.csv", index=False)
pd.DataFrame(J).to_csv(OUT / "q42_gabungan.csv", index=False)
pd.DataFrame(COV).to_csv(OUT / "q42_cakupan.csv", index=False)
with pd.option_context("display.width", 260, "display.max_rows", 100):
    for oc in OUTC:
        x = L[L.luaran == oc].set_index("moderator")
        x["tanda_12sel"] = cons.loc[oc]
        log.info(f"LOCKED SUMMARY {oc} (PU040, index 10, F2, SE kec; g = interaction per 1 SD of z):\n" +
                 x[["n_satuan", "b_tanpa", "b_rata", "g", "se_g_kec", "p_g_kec", "q_g_kec", "p_g_kab", "b_p25", "b_p75", "tanda_12sel"]]
                 .round(3).to_string())
    Jd = pd.DataFrame(J)
    log.info("JOINT MODEL (PU040, index 10, F2):\n" + Jd[(Jd.populasi == "PU040") & (Jd.indeks == "MMI_SM")]
             .pivot_table(index=["luaran", "suku"], columns="klaster", values=["b", "p"], aggfunc="first").round(3).to_string())
log.info(f"checks: {len(CEK)} passed; rows {len(D):,}\n# done (D166)")
