"""
p68_twfe_f_s.py  (v2_fable; deviations D99 and D99a, logged in log_deviasi_v3.md BEFORE this code; EXPLORATORY,
outside any frozen PAP; requested by Billy on 23 Nov 2026. Consequence recorded in section 0 of the PAP v6 draft:
beta1 and the recurrence test beta3 are no longer confirmatory.)
-----------------
TWFE of PODES perkelahian massal (y = 100 x indicator), waves 2011-2024, 17,505 balanced B11 KRB 4 units, no PODES
controls, on the time split of the Allen index (construction of p66 / D98, its functions are executed, not copied):
   F_it      = sum of max(0, MMI_hat - 5) over quakes with E_{t-1} <= date < E_t (weight 1; E = enumeration start)
   S_{i,t-1} = Allen stock at E_{t-1}
   y_it = a_i + d_{p(i)t} + b1 F~_it + b2 S~_{i,t-1} + b3 (F x S)~_it + e_it
Recentring with 2,000 counterfactual catalogues (draw() of p41, seed 20261210): mu_F, mu_S, mu_FS = mean_b(F_b S_b).
Scale: F / SD(F), S / SD(S), (F S - mu_FS) / (SD(F) SD(S)); beta3 also per SD(F x S) (scale conversion).
Spec (1) unit + wave effects; spec (2) unit + province x wave effects (proposed main).
Models: (a) F, S, FxS; (b) F, S; (c1) F12, Fold, S; (c2) + F12xS, FoldxS, where F12 = new quakes inside the 12
calendar months before E_t (the recall window of the outcome, K.WIN_START) and Fold = F - F12; (d1) model (a) with
the April 2010 Sumatra sequence (M7.8) removed from the catalogue; (d2) model (a) without Sumatra units (province
codes 1-10 of the data = ID11-ID21); (e) model (a) plus the FUTURE new shock (quakes in [E_t, E_{t+1}), recentred),
last wave dropped. (d1), (d2), (e) use the SDs of model (a) so the units of beta are the same.
Inference per coefficient: district-clustered SE (G/(G-1)), t(G-1) interval; two-sided RI p and 95% RI set by test
inversion (5,000 catalogues, seed 20261212; every regressor recomputed per draw). RI in a multi-regressor model
(D99, D99a): for coefficient k the others are held at their estimates, y* = y~ - sum_{j != k} bhat_j x~_j; the
statistic is coefficient k of the joint regression of (y* - b0 z_k) on all COUNTERFACTUAL recentred regressors, where
z_k is the observed regressor net of the fixed effects (not recentred), as in p41/p63; p at b0 = 0; set = b0 not
rejected at 5%. With one regressor this is p63: the total Allen stock is run as a binding check against
p63_twfe_allen.csv.
Input : as p62; 1. dofiles/{p66_cek_pra_pap.py, p63_twfe_allen.py} (code segments executed);
        4. cleandata/{p04_ide3_krb_B11.dta, d10_panel_paparan_v3_vi.dta (uid, unit_id), c11_units_titik_CAS26.parquet
        (adm1, to verify the province codes)}; 5. output/tables/p63_twfe_allen.csv (check)
Output: 5. output/tables/p68_{twfe_f_s,cek}.csv (aggregates only); 3. temp/p68_twfe.dta (temporary input of
        p68_reghdfe.do, deleted by the caller); 2. log/p68_twfe_f_s.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p68_twfe_f_s.py"   (smoke: P68_SMOKE=1 P68_OUT=dir)
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
src = (HERE / "p62_indeks_allen.py").read_text()
head = src[src.index("import hashlib\n"):src.index("# ── toy check: one unit, two sequences")]
for a, b in (('"p62_indeks_allen" + ("_smoke" if SMOKE else "")', '"p68_twfe_f_s" + ("_smoke" if SMOKE else "")'),
             ('os.environ.get("P62_SMOKE", "0")', 'os.environ.get("P68_SMOKE", "0")'),
             ('os.environ["P62_OUT"]', 'os.environ["P68_OUT"]')):
    assert head.count(a) == 1, a
    head = head.replace(a, b)
g: dict = {"__name__": "p62_head", "__file__": str(HERE / "p62_indeks_allen.py")}
exec(compile(head, "p62_head", "exec"), g)
log, K, cek, CEK, SMOKE = g["log"], g["K"], g["cek"], g["CEK"], g["SMOKE"]
UID, tq, EN, WAVES, NU, NQ, mag = (g[k] for k in ("UID", "tq", "EN", "WAVES", "NU", "NQ", "mag"))
draw, w_gmpe, T_MULAI, KA_csr, SIDX, SEQ_LABEL = (g[k] for k in ("draw", "w_gmpe", "T_MULAI", "KA_csr", "SIDX", "SEQ_LABEL"))
NMU, NRI, SEED_MU, SEED_RI, OUT_TAB, HALF, B11, cB = (g[k] for k in ("NMU", "NRI", "SEED_MU", "SEED_RI", "OUT_TAB", "HALF", "B11", "cB"))
log.info("p68 (D99, EXPLORATORY): p62 code executed up to the toy check (Allen kernel, weights, draw())")
T0 = pd.Timestamp("1990-01-01")
NW5 = len(cB)
cP = [c - 1 for c in cB]
SPECS = {"1_FE": "N", "2_ProvGel": "P"}

# ── sample (as p59 / p63) ────────────────────────────────────────────────────────────────────────────────────
SD_ = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = SD_.pivot(index="uid", columns="wave", values="y")
Yw = Yw[Yw.notna().all(axis=1)]
U1 = SD_.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
uid, Y, kab, prov = Yw.index.to_numpy(), Yw.to_numpy(float), U1.kabn.to_numpy(), U1.prov.to_numpy()
assert [int(c) for c in Yw.columns] == B11
N = len(uid)
ROWS = pd.Index(UID).get_indexer(uid)
assert (ROWS >= 0).all() and N == 17505 and set(np.unique(Y)) <= {0.0, 100.0}
ybar = Y.mean()
log.info(f"sample: {N:,} units, {len(np.unique(kab))} districts, {len(np.unique(prov))} provinces, waves {B11}, mean y {ybar:.4f}")
KAs = KA_csr[ROWS].tocsr()

# province codes: verified against adm1 of the unit points (no ids written anywhere)
ID = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid").set_index("uid").unit_id.reindex(uid)
adm1 = pd.read_parquet(K.CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "adm1"]).set_index("unit_id").adm1.reindex(ID.to_numpy()).to_numpy()
SUM_ADM = {f"ID{c}" for c in (11, 12, 13, 14, 15, 16, 17, 18, 19, 21)}
SUMATRA = (prov >= 1) & (prov <= 10)
known = pd.notna(adm1)
cek("P0 province codes 1-10 of the data = ID11-ID21 (Sumatra) on every unit with a known adm1",
    f"Sumatra units {int(SUMATRA.sum()):,}; codes {sorted(np.unique(prov[SUMATRA]).tolist())}",
    (np.isin(adm1[known], list(SUM_ADM)) == SUMATRA[known]).all(),
    f"units with province code 0 (not coded), kept outside Sumatra: {int((prov == 0).sum())}; of them with a point west of 106 E "
    f"and north of -6: {int(((prov == 0) & (np.degrees(g['ulon_r'][ROWS]) < 106) & (np.degrees(g['ulat_r'][ROWS]) > -6)).sum())}")

# ── construction of p66 (functions executed from its source) ─────────────────────────────────────────────────
p66 = (HERE / "p66_cek_pra_pap.py").read_text()
G66 = dict(np=np, NW5=NW5, cB=cB, EN=EN, T_MULAI=T_MULAI, HALF=HALF, KAs=KAs, w_gmpe=w_gmpe)
exec(compile(p66[p66.index("def w_new(t"):p66.index("OBS = pieces(tq)")], "p66_pieces", "exec"), G66)
w_new, pieces66 = G66["w_new"], G66["pieces"]
WIN = np.array([(K.WIN_START[w] - T0).days for w in B11], float)        # start of the 12-month recall window
assert (WIN > EN[cP]).all() and (WIN < EN[cB]).all()
seq_x = np.flatnonzero(SEQ_LABEL == "M7.8 2010-04 sum")
assert len(seq_x) == 1
QX = SIDX == seq_x[0]
KAx = (KAs @ sparse.diags((~QX).astype(float))).tocsr()
log.info(f"sequence removed in (d1): {SEQ_LABEL[seq_x[0]]}, {int(QX.sum())} quakes, dates "
         f"{T0 + pd.Timedelta(days=float(tq[QX].min())):%Y-%m-%d} to {T0 + pd.Timedelta(days=float(tq[QX].max())):%Y-%m-%d}, "
         f"magnitudes {np.sort(mag[QX])[::-1][:5].tolist()}; recall-window starts {[str(K.WIN_START[w].date()) for w in B11]}")


def w12(t: np.ndarray) -> np.ndarray:
    """Weight 1 for quakes inside the 12 calendar months before E_t (since 2000)."""
    W = np.zeros((len(t), NW5))
    for j, c in enumerate(cB):
        W[:, j] = ((t >= WIN[j]) & (t < EN[c]) & (t >= T_MULAI)).astype(float)
    return W


def terms(t: np.ndarray) -> dict:
    """Raw (unscaled) terms for one catalogue, N x 5 each (Ffut: last column not used)."""
    Wg = w_gmpe(t, HALF)
    Wm = np.hstack([Wg[:, 1:], w_new(t), w12(t)])
    A, Ax = np.asarray(KAs @ Wm), np.asarray(KAx @ Wm[:, :11])
    D = dict(z=A[:, 1:6], S=A[:, 0:5], F=A[:, 6:11], F12=A[:, 11:16], Sx=Ax[:, 0:5], Fx=Ax[:, 6:11])
    D["Fold"] = D["F"] - D["F12"]
    D["FS"], D["F12S"], D["FoldS"], D["FSx"] = D["F"] * D["S"], D["F12"] * D["S"], D["Fold"] * D["S"], D["Fx"] * D["Sx"]
    D["Ffut"] = np.column_stack([D["F"][:, 1:], np.zeros(len(A))])
    return D


OBS = terms(tq)
P = pieces66(tq)
e_ = max(np.abs(OBS[k] - P[k]).max() for k in ("z", "S", "F"))
cek("P1 F, S and the stock = pieces() of p66 (max |diff|)", f"{e_:.1e}", e_ == 0,
    f"F12 + Fold = F; share of F from the last 12 months by wave {(OBS['F12'].sum(0) / OBS['F'].sum(0)).round(3).tolist()}")
KEYS = [k for k in OBS]
MU = {k: np.zeros((N, NW5)) for k in KEYS}
rng = np.random.default_rng(SEED_MU)
for b in range(NMU):
    D = terms(draw(rng))
    for k in KEYS:
        MU[k] += D[k]
    if (b + 1) % 500 == 0:
        log.info(f"  mu: {b + 1}/{NMU}")
for k in KEYS:
    MU[k] /= NMU
sd = {k: OBS[k].std(ddof=1) for k in ("z", "S", "F", "F12", "Fold", "FS")}
sd["Ffut"] = OBS["Ffut"][:, :-1].std(ddof=1)
SC = dict(z=sd["z"], S=sd["S"], F=sd["F"], FS=sd["F"] * sd["S"], F12=sd["F12"], Fold=sd["Fold"], F12S=sd["F12"] * sd["S"],
          FoldS=sd["Fold"] * sd["S"], Sx=sd["S"], Fx=sd["F"], FSx=sd["F"] * sd["S"], Ffut=sd["Ffut"])
KFS = sd["FS"] / (sd["F"] * sd["S"])
if not SMOKE:
    C1 = pd.read_csv(K.TAB / "p66_c1_mde.csv")
    k66 = (C1[C1.satuan.str.startswith("per SD(F x S)")].sd_nol.to_numpy() / C1[C1.satuan == "per SD(F) x SD(S)"].sd_nol.to_numpy())
    cek("P2 scale factor SD(FxS) / (SD(F) SD(S)) = the one implied by p66_c1_mde.csv", f"{KFS:.6f}", np.allclose(k66, KFS, rtol=1e-9))
log.info(f"scales on the sample: SD(F) {sd['F']:.4f}, SD(S) {sd['S']:.4f}, SD(FxS) {sd['FS']:.4f} = {KFS:.4f} x SD(F) SD(S); SD(F12) "
         f"{sd['F12']:.4f}, SD(Fold) {sd['Fold']:.4f}, SD(Ffut, waves 2011-2021) {sd['Ffut']:.4f}, SD(z) {sd['z']:.4f}; corr(F12, Fold) "
         f"{np.corrcoef(OBS['F12'].ravel(), OBS['Fold'].ravel())[0, 1]:.3f}; share of unit-waves F12 > 0 {(OBS['F12'] > 0).mean():.4f}, "
         f"Fold > 0 {(OBS['Fold'] > 0).mean():.4f}")

# ── estimation machinery: demean, cl_se, inv_ci of p63 (executed) ────────────────────────────────────────────
p63 = (HERE / "p63_twfe_allen.py").read_text()
GRID = np.round(np.arange(-8.0, 8.0 + 1e-9, 0.005), 3)
G63 = dict(np=np, GRID=GRID)
exec(compile(p63[p63.index("def cl_se(A"):p63.index("CELLS, PLAC = {}, {}")], "p63_inf", "exec"), G63)
cl_se, inv_ci = G63["cl_se"], G63["inv_ci"]


def make_demean(rows: np.ndarray):
    pi = np.unique(prov[rows], return_inverse=True)[1]
    ns_ = dict(np=np, prov_i=pi, prov_n=np.bincount(pi).astype(float))
    exec(compile(p63[p63.index("def demean(A"):p63.index("def cl_se(A")], "p63_demean", "exec"), ns_)
    return ns_["demean"]


ALLU, NOSUM = np.ones(N, bool), ~SUMATRA
W5, W4 = list(range(NW5)), list(range(NW5 - 1))
SETS = {"semua": (ALLU, W5), "tanpa_sumatra": (NOSUM, W5), "tanpa_2024": (ALLU, W4)}
DM = {s: make_demean(r) for s, (r, _) in SETS.items()}
MODELS = {"a_F_S_FxS": (["F", "S", "FS"], "semua"), "b_F_S": (["F", "S"], "semua"),
          "c1_F12_Fold_S": (["F12", "Fold", "S"], "semua"), "c2_F12_Fold_S_interaksi": (["F12", "Fold", "S", "F12S", "FoldS"], "semua"),
          "d1_tanpa_rangkaian_apr2010": (["Fx", "Sx", "FSx"], "semua"), "d2_tanpa_satuan_sumatra": (["F", "S", "FS"], "tanpa_sumatra"),
          "e_plasebo_F_depan": (["F", "S", "FS", "Ffut"], "tanpa_2024"), "cek_stok_total": (["z"], "semua")}
NEED = {s: sorted({k for ks_, s2 in MODELS.values() if s2 == s for k in ks_}) for s in SETS}


def dmall(D: dict, fe: str) -> dict:
    """Scaled terms net of the fixed effects, for every (sample set, term) that some model needs."""
    out = {}
    for s, (r, cols) in SETS.items():
        for k in NEED[s]:
            out[s, k] = DM[s](D[k][np.ix_(r, cols)] / SC[k], fe)
    return out


ST = {}
for sp, fe in SPECS.items():
    zo, mo = dmall(OBS, fe), dmall(MU, fe)
    for m, (ks_, s) in MODELS.items():
        r, cols = SETS[s]
        yt = DM[s](Y[np.ix_(r, cols)], fe)
        Xo = np.column_stack([zo[s, k] - mo[s, k] for k in ks_])
        Zo = np.column_stack([zo[s, k] for k in ks_])
        bh = np.linalg.lstsq(Xo, yt, rcond=None)[0]
        se, G_ = cl_se(Xo, yt - Xo @ bh, np.repeat(kab[r], len(cols)))
        ystar = np.column_stack([yt - Xo @ bh + bh[k_] * Xo[:, k_] for k_ in range(len(ks_))])
        c_obs = np.diag(np.linalg.lstsq(Xo, Zo, rcond=None)[0])
        ST[sp, m] = dict(fe=fe, ks=ks_, s=s, bh=bh, se=se, G=G_, TG=np.column_stack([ystar, Zo]), c_obs=c_obs,
                         mo=np.column_stack([mo[s, k] for k in ks_]), n=int(r.sum()), nw=len(cols), ybar=Y[np.ix_(r, cols)].mean(),
                         a=[], c=[])
rng = np.random.default_rng(SEED_RI)
for b in range(NRI):
    D = terms(draw(rng))
    for sp, fe in SPECS.items():
        db = dmall(D, fe)
        for m, (ks_, s) in MODELS.items():
            S_ = ST[sp, m]
            Xb = np.column_stack([db[s, k] for k in ks_]) - S_["mo"]
            C = np.linalg.solve(Xb.T @ Xb, Xb.T @ S_["TG"])
            kk = len(ks_)
            S_["a"].append(np.diag(C[:, :kk]).copy())
            S_["c"].append(np.diag(C[:, kk:]).copy())
    if (b + 1) % 500 == 0:
        log.info(f"  RI: {b + 1}/{NRI} draws")

LAB = dict(F="beta_F", S="beta_S", FS="beta_FxS", F12="beta_F12", Fold="beta_Fold", F12S="beta_F12xS", FoldS="beta_FoldxS",
           Fx="beta_F", Sx="beta_S", FSx="beta_FxS", Ffut="beta_F_depan (plasebo)", z="beta_total")
UNIT = dict(F="per SD(F)", S="per SD(S)", FS="per SD(F) x SD(S)", F12="per SD(F12)", Fold="per SD(Fold)",
            F12S="per SD(F12) x SD(S)", FoldS="per SD(Fold) x SD(S)", Fx="per SD(F) model a", Sx="per SD(S) model a",
            FSx="per SD(F) x SD(S) model a", Ffut="per SD(F depan)", z="per SD stok")
OUT = []
for (sp, m), S_ in ST.items():
    A, Cc = np.array(S_["a"]), np.array(S_["c"])
    t_ = stats.t.ppf(0.975, S_["G"] - 1)
    for k_, k in enumerate(S_["ks"]):
        bk, sek = S_["bh"][k_], S_["se"][k_]
        lo, hi = inv_ci(bk, S_["c_obs"][k_], A[:, k_], Cc[:, k_])
        row = dict(model=m, spek=sp, koef=LAB[k], satuan=UNIT[k], b=bk, pct_rata=100 * bk / S_["ybar"], se_kab=sek, lo_kab=bk - t_ * sek,
                   hi_kab=bk + t_ * sek, p_ri=float((np.abs(A[:, k_]) >= abs(bk) - 1e-15).mean()), lo_ri=lo, hi_ri=hi,
                   ri_tepi_grid=int(lo <= GRID.min() + 1e-9 or hi >= GRID.max() - 1e-9), sd_nol_ri=A[:, k_].std(ddof=1),
                   n_satuan=S_["n"], n_gelombang=S_["nw"], n_kab=S_["G"], rata_y=S_["ybar"], sd_skala=SC[k], n_tarikan=NRI)
        OUT.append(row)
        if k in ("FS", "FSx"):                                    # the same coefficient per SD of the product (model a scale)
            OUT.append({**row, "satuan": "per SD(F x S) [konversi skala]", **{c: row[c] * KFS for c in
                        ("b", "pct_rata", "se_kab", "lo_kab", "hi_kab", "lo_ri", "hi_ri", "sd_nol_ri")}, "sd_skala": sd["FS"]})
OUTdf = pd.DataFrame(OUT)
with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 200):
    log.info("TWFE on F, S, FxS (EXPLORATORY, D99); b in pp; RI as stated in the header:\n"
             + OUTdf.drop(columns=["n_tarikan", "sd_skala", "ri_tepi_grid"]).round(4).to_string(index=False))
if not SMOKE:
    P63 = pd.read_csv(K.TAB / "p63_twfe_allen.csv").query("jenis == 'utama' and indeks == 'allen_V'").set_index("spek")
    me = OUTdf[OUTdf.model == "cek_stok_total"].set_index("spek")
    e_ = max(float(np.abs(me.loc[sp, ["b", "se_kab", "p_ri", "lo_ri", "hi_ri"]].to_numpy(float)
                          - P63.loc[sp, ["b", "se_kab", "p_ri", "lo_ri", "hi_ri"]].to_numpy(float)).max()) for sp in SPECS)
    cek("P3 total Allen stock through this machinery = p63_twfe_allen.csv (max |diff| over b, SE, RI p, RI set, both specs)",
        f"{e_:.1e}", e_ < 1e-9)
cek("P4 number of RI sets that touch the grid edge (reported, not binding)", int(OUTdf.ri_tepi_grid.sum()), True, "rows touching the edge are flagged in the csv")
OUTdf.to_csv(OUT_TAB / "p68_twfe_f_s.csv", index=False)

if not SMOKE:                                   # temporary file for reghdfe: internal numeric unit id only
    fr = []
    for j, w in enumerate(B11):
        df = pd.DataFrame({"uid": uid, "wave": w, "prov": prov, "kab": kab, "y": Y[:, j]})
        for k in ("F", "S", "FS"):
            df[f"x{k}"] = (OBS[k][:, j] - MU[k][:, j]) / SC[k]
        fr.append(df)
    tmp = K.V2 / "3. temp" / "p68_twfe.dta"
    pd.concat(fr, ignore_index=True).to_stata(tmp, write_index=False, version=118)
    log.info(f"temporary file for reghdfe written: {tmp.name} ({N * NW5:,} rows)")
pd.DataFrame(CEK).to_csv(OUT_TAB / "p68_cek.csv", index=False)
for f in ("p68_twfe_f_s.csv", "p68_cek.csv"):
    log.info(f"output {f}  sha256 {K.sha256(OUT_TAB / f)}")
log.info("# done (EXPLORATORY)")
