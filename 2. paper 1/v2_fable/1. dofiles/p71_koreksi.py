"""
p71_koreksi.py  (v2_fable; deviation D102, logged in log_deviasi_v3.md BEFORE this code; EXPLORATORY, outside any
frozen PAP; requested by Billy on 23 Nov 2026 after an external review; enumeration schedule v2 as p70)
--------------
Corrections to the F, S, interaction models of p68/p70 and checks of their inference. 17,505 balanced B11 KRB 4 units,
waves 2011-2024, y = 100 x perkelahian massal, no PODES controls; spec (1) unit + wave, spec (2) unit + province x
wave. mu from 2,000 counterfactual catalogues (seed 20261210), RI from 5,000 (seed 20261212).

STEP 1  corrected models
  a'  y = G + b1 F~ + b2 S~ + b3 H~,  H = (F - mu_F)(S - mu_S) with unit-wave mu, recentred by
      E*[H] = mean_b (F_b - mu_F)(S_b - mu_S) = mu_FS - mu_F mu_S, scaled by SD(F) SD(S). b1 is the response to F at
      S = mu_S. Marginal effect of F at S - mu_S = c (p10, p50, p90 among unit-waves with F > 0): the coefficient on
      F~ in the reparametrised model with the interaction H~ - (c / SD(S)) F~ (same fit), so cluster SE and the
      per-coefficient RI apply directly.
  b'  exact split of the stock: Sdec = 2^(-gap/6) S_{t-1}, Fdec = sum 2^(-(E_t - tau)/6) max(0, MMI_hat - 5) over
      quakes with E_{t-1} <= tau < E_t; Sdec + Fdec = Allen stock at E_t. Models (Fdec, Sdec) and (Fdec, Sdec, Hdec).
  RI per coefficient k, two methods always reported side by side:
     (A) unrestricted plug-in (D99/D99a): y* = y~ - sum_{j != k} bhat_j x~_j;
     (B) restricted plug-in: the other coefficients are re-estimated under b_k = b0 and then held, i.e.
         y*(b0) = M_{-k} y~ - b0 M_{-k} z_k, M_{-k} = residual maker of the other observed recentred regressors.
     In both the statistic is coefficient k of the joint regression of y*(b0) on all COUNTERFACTUAL recentred
     regressors; z_k = observed regressor net of fixed effects (not recentred), as p41/p63. D87 null SD and MDE too.
STEP 2  size of (A), (B) and (C) = district-clustered t-test for a partial null, model a', both specs:
     b1 = 0 with b2, b3 at the step-1 estimates, and b3 = 0 with b1, b2 at the estimates.
     MC-1 (as requested): observed exposure fixed, y_sim = model part + residual x Rademacher weight per district
          (wild cluster bootstrap of the step-1 residuals), 1,000 replications, RI over all 5,000 draws.
     MC-2 (design-based, added): residual fixed, the "observed" exposure is one counterfactual catalogue, reference
          distribution = the other stored draws (400 stored: 400 replications x 399 references).
STEP 3  leave-one-sequence-out, model a' spec (2): every Gardner-Knopoff sequence with >= 1% of the identifying
     variation (FWL residual) of b1 (by new-shock sequence) or b3 (by new-shock or by old-stock sequence); its quakes
     get weight zero in the observed and counterfactual catalogues, mu recomputed (2,000), RI p from the first 1,000
     draws of the seed-20261212 stream, no RI sets.
STEP 4  scheme S4, circular shift: within each Slab2 zone all sequence start dates since 2000 are moved by one common
     random offset (continuous uniform) on the circle 2000-01-01 .. 2024 enumeration start (end of the kernel
     catalogue), with wrap-around; offsets inside a sequence and the spacing between sequences are kept; sequences
     that start before 2000 are not moved. mu (2,000) and RI (5,000) under S4; a' and the total Allen stock.
Code of p62 (Allen kernel, weights, draw()), p66 (w_new), p63 (demean, inv_ci) and p70 (schedule v2 block) is executed
from the sources, not copied.
Input : as p62; 4. cleandata/{p04_ide3_krb_B11.dta, jadwal_pencacahan_v2.csv}; 5. output/tables/p70_twfe_f_s.csv (check)
Output: 5. output/tables/p71_{s1_model,s1_kuantil,s2_ukuran,s3_rangkaian,s3_loso,s4_skema,cek}.csv (aggregates only);
        2. log/p71_koreksi.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p71_koreksi.py"   (smoke: P71_SMOKE=1 P71_OUT=dir)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p70_jadwal_v2_inj as INJ  # noqa: E402

src = (HERE / "p62_indeks_allen.py").read_text()
head = src[src.index("import hashlib\n"):src.index("# ── toy check: one unit, two sequences")]
for a, b in (('"p62_indeks_allen" + ("_smoke" if SMOKE else "")', '"p71_koreksi" + ("_smoke" if SMOKE else "")'),
             ('os.environ.get("P62_SMOKE", "0")', 'os.environ.get("P71_SMOKE", "0")'),
             ('os.environ["P62_OUT"]', 'os.environ["P71_OUT"]')):
    assert head.count(a) == 1, a
    head = head.replace(a, b)
g: dict = {"__name__": "p62_head", "__file__": str(HERE / "p62_indeks_allen.py")}
exec(compile(head, "p62_head", "exec"), g)
exec(compile(INJ.block("g", ()), "p70_schedule_v2", "exec"), {**g, "g": g})        # EN overwritten in place
log, K, cek, CEK, SMOKE = g["log"], g["K"], g["cek"], g["CEK"], g["SMOKE"]
UID, tq, EN, WAVES, NQ, mag, heads = (g[k] for k in ("UID", "tq", "EN", "WAVES", "NQ", "mag", "heads"))
draw, w_gmpe, T_MULAI, KA_csr, KA, SIDX, SEQ_LABEL, NS_ = (g[k] for k in ("draw", "w_gmpe", "T_MULAI", "KA_csr", "KA", "SIDX", "SEQ_LABEL", "NS_"))
NMU, NRI, SEED_MU, SEED_RI, OUT_TAB, HALF, B11, cB = (g[k] for k in ("NMU", "NRI", "SEED_MU", "SEED_RI", "OUT_TAB", "HALF", "B11", "cB"))
member, offset, byzone = g["ns"]["member"], g["ns"]["offset"], g["ns"]["byzone"]
log.info("p71 (D102, EXPLORATORY): p62 head executed, schedule v2 in force")
T0 = pd.Timestamp("1990-01-01")
NW5, cP = len(cB), [c - 1 for c in cB]
SPECS = {"1_FE": "N", "2_ProvGel": "P"}
NMC1, NSTORE, NLOSO = (40, 12, 10) if SMOKE else (1000, 400, 1000)
assert [str((T0 + pd.Timedelta(days=float(EN[c]))).date()) for c in cB] == ["2011-04-01", "2014-04-01", "2018-05-02", "2021-06-02", "2024-05-02"]

# ── sample (as p68) ──────────────────────────────────────────────────────────────────────────────────────────
SD_ = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = SD_.pivot(index="uid", columns="wave", values="y")
Yw = Yw[Yw.notna().all(axis=1)]
U1 = SD_.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
uid, Y, kab, prov = Yw.index.to_numpy(), Yw.to_numpy(float), U1.kabn.to_numpy(), U1.prov.to_numpy()
N = len(uid)
ROWS = pd.Index(UID).get_indexer(uid)
assert [int(c) for c in Yw.columns] == B11 and (ROWS >= 0).all() and N == 17505
ybar = Y.mean()
kab_i = np.unique(kab, return_inverse=True)[1]
NG = int(kab_i.max()) + 1
GI = np.repeat(kab_i, NW5)                                         # cluster of every row of a raveled N x 5 array
log.info(f"sample: {N:,} units, {NG} districts, waves {B11}, mean y {ybar:.4f}")
KAs = KA_csr[ROWS].tocsr()
KAc = KAs.tocsc()
ks = KA["V"].sub(ROWS)
p66 = (HERE / "p66_cek_pra_pap.py").read_text()
G66 = dict(np=np, NW5=NW5, cB=cB, EN=EN, T_MULAI=T_MULAI)
exec(compile(p66[p66.index("def w_new(t"):p66.index("def w_all(t")], "p66_w_new", "exec"), G66)
w_new = G66["w_new"]
DEC = 2.0 ** (-(EN[cB] - EN[cP]) / 365.25 / HALF)                  # decay of the old stock from E_{t-1} to E_t
p63 = (HERE / "p63_twfe_allen.py").read_text()
GRID = np.round(np.arange(-8.0, 8.0 + 1e-9, 0.005), 3)
pi_ = np.unique(prov, return_inverse=True)[1]
G63 = dict(np=np, GRID=GRID, prov_i=pi_, prov_n=np.bincount(pi_).astype(float))
exec(compile(p63[p63.index("def demean(A"):p63.index("CELLS, PLAC = {}, {}")], "p63_inf", "exec"), G63)
demean, inv_ci = G63["demean"], G63["inv_ci"]


def base(t: np.ndarray) -> tuple:
    """Raw terms of one catalogue (N x 5): stock z, old stock S, new shock F, decayed Fd and Sd; and the weights."""
    Wg, Wn = w_gmpe(t, HALF), w_new(t)
    Wm = np.hstack([Wg[:, 1:], Wn, Wg[:, cB] * Wn])
    A = np.asarray(KAs @ Wm)
    return dict(z=A[:, 1:6], S=A[:, 0:5], F=A[:, 6:11], Fd=A[:, 11:16], Sd=A[:, 0:5] * DEC[None, :]), Wm


def draw4(rng) -> np.ndarray:
    """Scheme S4: one common circular shift of the sequence start dates since 2000 per Slab2 zone."""
    h0 = tq[heads]
    hs, L = h0.copy(), EN[-1] - T_MULAI
    for idx in byzone:
        sel = idx[h0[idx] >= T_MULAI]
        hs[sel] = T_MULAI + (h0[sel] - T_MULAI + rng.uniform(0.0, L)) % L
    return hs[member] + offset


def mu_loop(drawer, seed, extra=None) -> dict:
    """Expectations over NMU catalogues; extra(D, Wm) may return more arrays to average."""
    rng, acc = np.random.default_rng(seed), {}
    for b in range(NMU):
        D, Wm = base(drawer(rng))
        D["FS"], D["FdSd"] = D["F"] * D["S"], D["Fd"] * D["Sd"]
        if extra is not None:
            D = extra(D, Wm)
        for k, v in D.items():
            acc[k] = acc.get(k, 0.0) + v
    return {k: v / NMU for k, v in acc.items()}


OBS, WM_OBS = base(tq)
e_ = np.abs(OBS["Fd"] + OBS["Sd"] - OBS["z"]).max()
cek("K1 exact split: Fdec + Sdec = Allen stock at E_t (max |diff|)", f"{e_:.1e}", e_ < 1e-12,
    f"decay factors {DEC.round(4).tolist()}; share of the stock that is Fdec by wave {(OBS['Fd'].sum(0) / OBS['z'].sum(0)).round(3).tolist()}")
MU3 = mu_loop(draw, SEED_MU)
log.info(f"mu under S3: {NMU} draws (seed {SEED_MU})")
sd = {k: OBS[k].std(ddof=1) for k in ("z", "S", "F", "Fd", "Sd")}
SCL = dict(F=sd["F"], S=sd["S"], H=sd["F"] * sd["S"], FS=sd["F"] * sd["S"], Fd=sd["Fd"], Sd=sd["Sd"], Hd=sd["Fd"] * sd["Sd"], z=sd["z"])


def tr(D: dict, m: dict, full: bool = True) -> dict:
    """Scaled terms of a catalogue; H and Hd are products of deviations from the (fixed) expectations m."""
    T = {"F": D["F"] / SCL["F"], "S": D["S"] / SCL["S"], "H": (D["F"] - m["F"]) * (D["S"] - m["S"]) / SCL["H"]}
    if full:
        T.update(FS=D["F"] * D["S"] / SCL["FS"], Fd=D["Fd"] / SCL["Fd"], Sd=D["Sd"] / SCL["Sd"],
                 Hd=(D["Fd"] - m["Fd"]) * (D["Sd"] - m["Sd"]) / SCL["Hd"], z=D["z"] / SCL["z"])
    return T


def ex(m: dict, full: bool = True) -> dict:
    """Expectations of the scaled terms over the counterfactual catalogues."""
    E = {"F": m["F"] / SCL["F"], "S": m["S"] / SCL["S"], "H": (m["FS"] - m["F"] * m["S"]) / SCL["H"]}
    if full:
        E.update(FS=m["FS"] / SCL["FS"], Fd=m["Fd"] / SCL["Fd"], Sd=m["Sd"] / SCL["Sd"],
                 Hd=(m["FdSd"] - m["Fd"] * m["Sd"]) / SCL["Hd"], z=m["z"] / SCL["z"])
    return E


def csum(v: np.ndarray) -> np.ndarray:
    return np.bincount(GI, v, minlength=NG)


def clvcov(X: np.ndarray, e: np.ndarray) -> np.ndarray:
    XtXi = np.linalg.pinv(X.T @ X)
    Sg = np.column_stack([csum(X[:, j] * e) for j in range(X.shape[1])])
    return XtXi @ (Sg.T @ Sg) @ XtXi * NG / (NG - 1)


class Est:
    """One model: fit on the observed recentred regressors, then RI statistics draw by draw (methods A and B, D87)."""

    def __init__(self, name, sp, keys, To, Eo, yt, A=None, mc=False):
        self.name, self.sp, self.keys, self.K = name, sp, keys, len(keys)
        self.A = np.eye(self.K) if A is None else A
        Zb = np.column_stack([To[k] for k in keys])
        self.mo = np.column_stack([Eo[k] for k in keys])
        self.X0, self.Z0, self.yt = (Zb - self.mo) @ self.A, Zb @ self.A, yt
        self.bh = np.linalg.lstsq(self.X0, yt, rcond=None)[0]
        self.e = yt - self.X0 @ self.bh
        self.V = clvcov(self.X0, self.e)
        cols = {"yA": [], "zA": [], "yB": [], "zB": []}
        for k in range(self.K):
            oth = [j for j in range(self.K) if j != k]
            Xo = self.X0[:, oth]
            cols["yA"].append(yt - Xo @ self.bh[oth])
            cols["zA"].append(self.Z0[:, k])
            if oth:
                cols["yB"].append(yt - Xo @ np.linalg.lstsq(Xo, yt, rcond=None)[0])
                cols["zB"].append(self.Z0[:, k] - Xo @ np.linalg.lstsq(Xo, self.Z0[:, k], rcond=None)[0])
            else:
                cols["yB"].append(yt), cols["zB"].append(self.Z0[:, k])
        self.TG = np.column_stack(cols["yA"] + cols["zA"] + cols["yB"] + cols["zB"] + [yt])
        self.C0 = np.linalg.lstsq(self.X0, self.TG, rcond=None)[0]
        self.st, self.mc = [], mc
        if mc:
            self.Gb, self.Cb, self.Pb, self.XS, self.RR = [], [], [], [], []

    def add(self, Tb: dict) -> None:
        Xb = (np.column_stack([Tb[k] for k in self.keys]) - self.mo) @ self.A
        Gb = Xb.T @ Xb
        C = np.linalg.solve(Gb, Xb.T @ self.TG)
        K_ = self.K
        self.st.append(np.concatenate([np.diag(C[:, j * K_:(j + 1) * K_]) for j in range(4)] + [C[:, 4 * K_]]))
        if self.mc:
            self.Gb.append(Gb), self.Cb.append(Xb.T @ self.X0)
            self.Pb.append(np.column_stack([csum(Xb[:, j] * self.e) for j in range(K_)]))
            if len(self.XS) < NSTORE:
                self.XS.append(Xb.astype(np.float32))
                self.RR.append(np.array([[csum(Xb[:, i] * Xb[:, j]) for j in range(K_)] for i in range(K_)]).transpose(2, 0, 1))

    def rows(self, lab: dict, unit: dict, sets: bool = True, extra: dict | None = None) -> list:
        R, K_, t_ = np.array(self.st), self.K, stats.t.ppf(0.975, NG - 1)
        out = []
        for k, key in enumerate(self.keys):
            bk, sek = self.bh[k], float(np.sqrt(self.V[k, k]))
            row = dict(model=self.name, spek=self.sp, koef=lab.get(key, key), satuan=unit.get(key, ""), b=bk, pct_rata=100 * bk / ybar,
                       se_kab=sek, lo_kab=bk - t_ * sek, hi_kab=bk + t_ * sek, p_t_kab=float(2 * stats.t.sf(abs(bk / sek), NG - 1)))
            for m_, j in (("A", 0), ("B", 2)):
                a_b, c_b = R[:, j * K_ + k], R[:, (j + 1) * K_ + k]
                a_o, c_o = self.C0[k, j * K_ + k], self.C0[k, (j + 1) * K_ + k]
                row[f"p_ri_{m_}"] = float((np.abs(a_b) >= abs(a_o) - 1e-15).mean())
                if sets:
                    lo, hi = inv_ci(a_o, c_o, a_b, c_b)
                    row[f"lo_ri_{m_}"], row[f"hi_ri_{m_}"] = lo, hi
                    row[f"ri_tepi_grid_{m_}"] = int(lo <= GRID.min() + 1e-9 or hi >= GRID.max() - 1e-9)
            s0 = R[:, 4 * K_ + k].std(ddof=1)
            row.update(sd_nol_d87=s0, mde_pp=2.8 * s0, mde_pct=100 * 2.8 * s0 / ybar, n_satuan=N, n_kab=NG, n_tarikan=len(R), **(extra or {}))
            out.append(row)
        return out


# ── observed fits, S3 ────────────────────────────────────────────────────────────────────────────────────────
dS = OBS["S"] - MU3["S"]
fpos = OBS["F"] > 0
QS = {q: float(np.quantile(dS[fpos], q)) for q in (0.1, 0.5, 0.9)}
KU = [dict(butir="S - mu_S di antara satuan-gelombang F > 0: " + f"p{int(q * 100)}", mentah=v, per_sd_S=v / sd["S"]) for q, v in QS.items()]
KU += [dict(butir="pangsa satuan-gelombang F > 0", mentah=float(fpos.mean())),
       dict(butir="di antara F > 0: pangsa S mentah = 0", mentah=float((OBS["S"][fpos] == 0).mean())),
       dict(butir="di antara F > 0: pangsa S < mu_S", mentah=float((dS[fpos] < 0).mean())),
       dict(butir="di antara F > 0: rata-rata S - mu_S", mentah=float(dS[fpos].mean()), per_sd_S=float(dS[fpos].mean() / sd["S"])),
       dict(butir="semua satuan-gelombang: rata-rata S - mu_S", mentah=float(dS.mean()), per_sd_S=float(dS.mean() / sd["S"])),
       dict(butir="rata-rata mu_S", mentah=float(MU3["S"].mean()), per_sd_S=float(MU3["S"].mean() / sd["S"])),
       dict(butir="korelasi F~ dengan H~ mentah / dengan (FxS)~ lama", mentah=float(np.corrcoef((OBS["F"] - MU3["F"]).ravel(),
            ((OBS["F"] - MU3["F"]) * dS - (MU3["FS"] - MU3["F"] * MU3["S"])).ravel())[0, 1]),
            per_sd_S=float(np.corrcoef((OBS["F"] - MU3["F"]).ravel(), (OBS["F"] * OBS["S"] - MU3["FS"]).ravel())[0, 1])),
       dict(butir="SD(F), SD(S), SD(Fdec), SD(Sdec), SD(z)", mentah=sd["F"], per_sd_S=sd["S"],
            keterangan=f"SD(Fdec) {sd['Fd']:.4f}; SD(Sdec) {sd['Sd']:.4f}; SD(z) {sd['z']:.4f}")]
KUdf = pd.DataFrame(KU)
KUdf.to_csv(OUT_TAB / "p71_s1_kuantil.csv", index=False)
with pd.option_context("display.width", 250, "display.max_colwidth", 120):
    log.info("step 1, where the marginal effect is evaluated (exposure only):\n" + KUdf.round(4).to_string(index=False))
LAB = dict(F="beta1_F", S="beta2_S", H="beta3_H", FS="beta3_FxS_lama", Fd="gamma1_Fdec", Sd="gamma2_Sdec", Hd="gamma3_Hdec", z="beta_total")
UNI = dict(F="per SD(F)", S="per SD(S)", H="per SD(F) x SD(S)", FS="per SD(F) x SD(S)", Fd="per SD(Fdec)", Sd="per SD(Sdec)",
           Hd="per SD(Fdec) x SD(Sdec)", z="per SD stok")
MODS = {"a1_F_S_H": (["F", "S", "H"], None), "b1_Fdec_Sdec": (["Fd", "Sd"], None), "b2_Fdec_Sdec_Hdec": (["Fd", "Sd", "Hd"], None),
        "cek_a_lama_F_S_FxS": (["F", "S", "FS"], None), "cek_stok_total": (["z"], None)}
for q, v in QS.items():
    A_ = np.eye(3)
    A_[0, 2] = -v / sd["S"]
    MODS[f"a1_efek_marginal_F_p{int(q * 100)}"] = (["F", "S", "H"], A_)


def dm_terms(T: dict, fe: str) -> dict:
    return {k: demean(v, fe) for k, v in T.items()}


def fit_all(mu: dict, mods: dict, mc_name: str | None = None) -> dict:
    out = {}
    for sp, fe in SPECS.items():
        To, Eo, yt = dm_terms(tr(OBS, mu), fe), dm_terms(ex(mu), fe), demean(Y, fe)
        for nm, (keys, A_) in mods.items():
            out[sp, nm] = Est(nm, sp, keys, To, Eo, yt, A_, mc=(nm == mc_name))
    return out


def ri_loop(E: dict, mu: dict, drawer, seed: int, tag: str, hook=None) -> None:
    rng = np.random.default_rng(seed)
    for b in range(NRI):
        D, Wm = base(drawer(rng))
        T = tr(D, mu)
        for sp, fe in SPECS.items():
            Tb = dm_terms(T, fe)
            for (sp2, _), est in E.items():
                if sp2 == sp:
                    est.add(Tb)
        if hook is not None and b < NLOSO:
            hook(D, Wm)
        if (b + 1) % 500 == 0:
            log.info(f"  RI {tag}: {b + 1}/{NRI} draws")


E3 = fit_all(MU3, MODS, mc_name="a1_F_S_H")

# ── step 3 preparation: sequences that carry the identifying variation of beta1 and beta3 (a', spec 2) ───────
ea = E3["2_ProvGel", "a1_F_S_H"]
RF = {}
for k in (0, 2):
    oth = [j for j in range(3) if j != k]
    RF[k] = (ea.X0[:, k] - ea.X0[:, oth] @ np.linalg.lstsq(ea.X0[:, oth], ea.X0[:, k], rcond=None)[0]).reshape(N, NW5)
dF = OBS["F"] - MU3["F"]
NUM = {c: np.zeros(NS_) for c in ("beta1_gempa_baru", "beta3_gempa_baru", "beta3_stok_lama")}
for j in range(NW5):
    zf, zs = ks.comp(WM_OBS[:, 6 + j])[2], ks.comp(WM_OBS[:, j])[2]
    NUM["beta1_gempa_baru"] += np.bincount(ks.gs, zf / SCL["F"] * RF[0][ks.gu, j], minlength=NS_)
    NUM["beta3_gempa_baru"] += np.bincount(ks.gs, zf * dS[ks.gu, j] / SCL["H"] * RF[2][ks.gu, j], minlength=NS_)
    NUM["beta3_stok_lama"] += np.bincount(ks.gs, zs * dF[ks.gu, j] / SCL["H"] * RF[2][ks.gu, j], minlength=NS_)
SH = {c: v / v.sum() for c, v in NUM.items()}
SEL = np.flatnonzero((SH["beta1_gempa_baru"] >= 0.01) | (SH["beta3_gempa_baru"] >= 0.01) | (SH["beta3_stok_lama"] >= 0.01))
if SMOKE:
    SEL = SEL[:3]
SQ = pd.DataFrame({"rangkaian": SEQ_LABEL[SEL], "n_gempa": [int((SIDX == s).sum()) for s in SEL],
                   **{f"pangsa_{c}": SH[c][SEL] for c in SH}}).sort_values("pangsa_beta1_gempa_baru", ascending=False)
SQ.to_csv(OUT_TAB / "p71_s3_rangkaian.csv", index=False)
log.info(f"step 3: {len(SEL)} sequences with >= 1% of the identifying variation of beta1 or beta3 (a', spec 2); effective number "
         + str({c: round(float(1 / (v ** 2).sum()), 2) for c, v in SH.items()}) + "\n" + SQ.round(4).to_string(index=False))
QSEQ = {s: np.flatnonzero(SIDX == s) for s in SEL}
KSEQ = {s: KAc[:, q].tocsr() for s, q in QSEQ.items()}
CS = list(range(0, 5)) + list(range(6, 11))


def minus(D: dict, Wm: np.ndarray, s: int) -> dict:
    """F and S of the catalogue without sequence s."""
    c = np.asarray(KSEQ[s] @ Wm[QSEQ[s]][:, CS])
    return {"F": D["F"] - c[:, 5:], "S": D["S"] - c[:, :5]}


def mu_extra(D: dict, Wm: np.ndarray) -> dict:
    out = {}
    for s in SEL:
        d = minus(D, Wm, s)
        out[s, "F"], out[s, "S"], out[s, "FS"] = d["F"], d["S"], d["F"] * d["S"]
    return out


ML = mu_loop(draw, SEED_MU, extra=mu_extra)
log.info(f"mu of the {len(SEL)} leave-one-out catalogues: {NMU} draws (same stream)")
FE2 = SPECS["2_ProvGel"]
YT2 = demean(Y, FE2)
LO = {}
for s in SEL:
    m = {k: ML[s, k] for k in ("F", "S", "FS")}
    LO[s] = (m, Est(f"a1_tanpa_{SEQ_LABEL[s]}", "2_ProvGel", ["F", "S", "H"], dm_terms(tr(minus(OBS, WM_OBS, s), m, False), FE2),
                    dm_terms(ex(m, False), FE2), YT2))


def loso_hook(D: dict, Wm: np.ndarray) -> None:
    for s, (m, est) in LO.items():
        est.add(dm_terms(tr(minus(D, Wm, s), m, False), FE2))


ri_loop(E3, MU3, draw, SEED_RI, "S3", hook=loso_hook)

# ── step 1 table ─────────────────────────────────────────────────────────────────────────────────────────────
S1 = []
for (sp, nm), est in E3.items():
    r = est.rows(LAB, UNI)
    if "efek_marginal" in nm:
        r = [dict(r[0], koef="efek marginal F", satuan=f"per SD(F), pada S - mu_S = {QS[int(nm[-2:]) / 100]:.3f} "
                                                     f"({QS[int(nm[-2:]) / 100] / sd['S']:+.3f} SD(S))")]
    S1 += r
S1df = pd.DataFrame(S1)
S1df.to_csv(OUT_TAB / "p71_s1_model.csv", index=False)
SHOW = ["model", "spek", "koef", "b", "pct_rata", "se_kab", "p_t_kab", "p_ri_A", "lo_ri_A", "hi_ri_A", "p_ri_B", "lo_ri_B", "hi_ri_B", "mde_pct"]
with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 300):
    log.info("STEP 1 (EXPLORATORY): corrected models, scheme S3; RI methods A (unrestricted plug-in) and B (restricted plug-in):\n"
             + S1df[SHOW].round(4).to_string(index=False))
if not SMOKE:
    P70 = pd.read_csv(K.TAB / "p70_twfe_f_s.csv")
    P70 = P70[~P70.satuan.str.contains("konversi")]
    e_ = 0.0
    for old, new in (("a_F_S_FxS", "cek_a_lama_F_S_FxS"), ("cek_stok_total", "cek_stok_total")):
        a_ = P70[P70.model == old].sort_values(["spek"], kind="stable")[["b", "se_kab", "p_ri", "lo_ri", "hi_ri"]].to_numpy(float)
        b_ = S1df[S1df.model == new].sort_values(["spek"], kind="stable")[["b", "se_kab", "p_ri_A", "lo_ri_A", "hi_ri_A"]].to_numpy(float)
        e_ = max(e_, float(np.abs(a_ - b_).max()))
    cek("K2 old model (a) and the total stock through this machinery, method A = p70_twfe_f_s.csv (max |diff| b, SE, RI p, RI set)",
        f"{e_:.1e}", e_ < 1e-9)
    ea1, eb = E3["1_FE", "a1_F_S_H"], E3["1_FE", "b1_Fdec_Sdec"]
    log.info(f"R2-type check: residual SS of a' vs old (a), spec 1: {float(ea1.e @ ea1.e):.2f} vs "
             f"{float(E3['1_FE', 'cek_a_lama_F_S_FxS'].e @ E3['1_FE', 'cek_a_lama_F_S_FxS'].e):.2f}; b' (Fdec, Sdec): {float(eb.e @ eb.e):.2f}")


# ── step 2: size of the tests of a partial null ──────────────────────────────────────────────────────────────
def rate(p: np.ndarray) -> dict:
    out = {}
    for a_ in (0.05, 0.10):
        r = float((p < a_).mean())
        out[f"tolak_{int(a_ * 100)}pct"], out[f"se_mc_{int(a_ * 100)}pct"] = r, float(np.sqrt(r * (1 - r) / len(p)))
    return out


def mc1(est: Est, k: int, seed: int) -> dict:
    """Observed exposure fixed; wild cluster (Rademacher by district) residuals; RI over all stored draws."""
    X0, e, K_, fe = est.X0, est.e, est.K, SPECS[est.sp]
    oth = [j for j in range(K_) if j != k]
    XtX = X0.T @ X0
    XtXi = np.linalg.inv(XtX)
    P0 = np.column_stack([csum(X0[:, j] * e) for j in range(K_)])
    Gi, Cb, Pb = np.linalg.inv(np.array(est.Gb)), np.array(est.Cb), np.array(est.Pb)
    b0 = est.bh.copy()
    b0[k] = 0.0
    rng, P = np.random.default_rng(seed), {m: [] for m in "ABC"}
    for _ in range(NMC1):
        w = rng.choice([-1.0, 1.0], NG)
        Xy = XtX @ b0 + P0.T @ w
        bs = XtXi @ Xy
        Mew = demean((w[GI] * e).reshape(N, NW5), fe)
        u = Mew - X0 @ (bs - b0)
        Sg = np.column_stack([csum(X0[:, j] * u) for j in range(K_)])
        V = XtXi @ (Sg.T @ Sg) @ XtXi * NG / (NG - 1)
        P["C"].append(2 * stats.t.sf(abs(bs[k] / np.sqrt(V[k, k])), NG - 1))
        base_ = Cb @ b0 + np.einsum("bgk,g->bk", Pb, w)
        bt = np.linalg.solve(XtX[np.ix_(oth, oth)], Xy[oth])
        for m_, bo, tobs in (("A", bs[oth], bs[k]), ("B", bt, (XtXi @ (Xy - XtX[:, oth] @ bt))[k])):
            Tb = np.einsum("bij,bj->bi", Gi, base_ - Cb[:, :, oth] @ bo)[:, k]
            P[m_].append(float((np.abs(Tb) >= abs(tobs) - 1e-15).mean()))
    return {m: np.array(v) for m, v in P.items()}


def mc2(est: Est, k: int) -> dict:
    """Design-based: residual fixed, each stored counterfactual catalogue in turn is the realised exposure."""
    K_, ns = est.K, len(est.XS)
    oth = [j for j in range(K_) if j != k]
    Xf = np.stack(est.XS, axis=1).reshape(len(est.e), ns * K_)
    GR = (Xf.T @ Xf).astype(float).reshape(ns, K_, ns, K_)
    pu = (Xf.T @ est.e.astype(np.float32)).astype(float).reshape(ns, K_)
    del Xf
    Gi = np.linalg.inv(np.array([GR[b, :, b, :] for b in range(ns)]))
    Q, RR = np.array(est.Pb[:ns]), np.array(est.RR)
    b0 = est.bh.copy()
    b0[k] = 0.0
    P = {m: [] for m in "ABC"}
    keep = np.ones(ns, bool)
    for r in range(ns):
        Grr = GR[r, :, r, :]
        Gri = np.linalg.inv(Grr)
        Xy = Grr @ b0 + pu[r]
        bs = Gri @ Xy
        Sg = Q[r] - RR[r] @ (bs - b0)
        V = Gri @ (Sg.T @ Sg) @ Gri * NG / (NG - 1)
        P["C"].append(2 * stats.t.sf(abs(bs[k] / np.sqrt(V[k, k])), NG - 1))
        Cbr = GR[:, :, r, :]
        base_ = Cbr @ b0 + pu
        bt = np.linalg.solve(Grr[np.ix_(oth, oth)], Xy[oth])
        keep[:] = True
        keep[r] = False
        for m_, bo, tobs in (("A", bs[oth], bs[k]), ("B", bt, (Gri @ (Xy - Grr[:, oth] @ bt))[k])):
            Tb = np.einsum("bij,bj->bi", Gi, base_ - Cbr[:, :, oth] @ bo)[keep, k]
            P[m_].append(float((np.abs(Tb) >= abs(tobs) - 1e-15).mean()))
    return {m: np.array(v) for m, v in P.items()}


MC = []
NMLAB = {"A": "A plug-in tak terbatas (RI)", "B": "B plug-in terbatas (RI)", "C": "C uji t klaster kabupaten"}
for sp in SPECS:
    est = E3[sp, "a1_F_S_H"]
    for k, hyp in ((0, "beta1 = 0 (beta2, beta3 pada estimasi)"), (2, "beta3 = 0 (beta1, beta2 pada estimasi)")):
        for sim, res, nrep, nref in (("MC-1 paparan tetap, residual liar klaster", mc1(est, k, 20261214 + k), NMC1, len(est.st)),
                                     ("MC-2 berbasis rancangan, paparan tandingan", mc2(est, k), len(est.XS), len(est.XS) - 1)):
            for m_, p in res.items():
                MC.append(dict(spek=sp, hipotesis=hyp, simulasi=sim, metode=NMLAB[m_], **rate(p), rata_p=float(p.mean()),
                               n_replikasi=nrep, n_tarikan_acuan=nref if m_ != "C" else np.nan))
    est.XS, est.RR = [], []                                       # free memory
MCdf = pd.DataFrame(MC)
MCdf.to_csv(OUT_TAB / "p71_s2_ukuran.csv", index=False)
with pd.option_context("display.width", 300, "display.max_columns", 30, "display.max_colwidth", 60):
    log.info("STEP 2: rejection rates under a true partial null (nominal 5% and 10%), model a':\n" + MCdf.round(4).to_string(index=False))

# ── step 3 table ─────────────────────────────────────────────────────────────────────────────────────────────
L3 = []
main_ = {r["koef"]: r for r in E3["2_ProvGel", "a1_F_S_H"].rows(LAB, UNI, sets=False)}
for s, (m, est) in LO.items():
    rr = {r["koef"]: r for r in est.rows(LAB, UNI, sets=False)}
    L3.append(dict(rangkaian_dibuang=SEQ_LABEL[s], n_gempa=len(QSEQ[s]), **{f"pangsa_{c}": SH[c][s] for c in SH},
                   **{f"{c}_{k}": rr[k][c] for k in ("beta1_F", "beta3_H") for c in ("b", "se_kab", "p_ri_A", "p_ri_B")},
                   n_tarikan=rr["beta1_F"]["n_tarikan"]))
L3df = pd.DataFrame(L3)
L3df.loc[len(L3df)] = dict(rangkaian_dibuang="(tidak ada; a' penuh, 5.000 tarikan)", **{f"{c}_{k}": main_[k][c] for k in ("beta1_F", "beta3_H")
                                                                                       for c in ("b", "se_kab", "p_ri_A", "p_ri_B")},
                           n_tarikan=main_["beta1_F"]["n_tarikan"])
L3df.to_csv(OUT_TAB / "p71_s3_loso.csv", index=False)
lo_ = L3df.iloc[:-1]
with pd.option_context("display.width", 330, "display.max_columns", 30, "display.max_rows", 200):
    log.info("STEP 3: leave-one-sequence-out, a' spec 2:\n" + L3df.drop(columns=[c for c in L3df if c.startswith("pangsa_")]).round(4).to_string(index=False))
log.info("step 3 ranges over the leave-one-out fits: " + "; ".join(
    f"{c} min {lo_[c].min():.4f} (without {lo_.rangkaian_dibuang[lo_[c].idxmin()]}) max {lo_[c].max():.4f} (without "
    f"{lo_.rangkaian_dibuang[lo_[c].idxmax()]})" for c in ("b_beta1_F", "p_ri_A_beta1_F", "p_ri_B_beta1_F", "b_beta3_H", "p_ri_A_beta3_H", "p_ri_B_beta3_H")))
del LO, ML, KSEQ

# ── step 4: scheme S4 (circular shift within zone) ───────────────────────────────────────────────────────────
rng = np.random.default_rng(1)
t4 = draw4(rng)
h4 = t4[heads]


def cgaps(v: np.ndarray) -> np.ndarray:
    """Sorted gaps between neighbouring dates on the circle."""
    v = np.sort((v - T_MULAI) % (EN[-1] - T_MULAI))
    return np.sort(np.diff(np.r_[v, v[0] + EN[-1] - T_MULAI]))


ok4 = all(np.allclose(cgaps(h4[idx][tq[heads][idx] >= T_MULAI]), cgaps(tq[heads][idx][tq[heads][idx] >= T_MULAI]), atol=1e-6) for idx in byzone)
n00 = int((tq[heads] >= T_MULAI).sum())
cek("K3 S4: shifted starts stay inside [2000-01-01, 2024 enumeration start), circular spacing within zone is kept, pre-2000 starts unchanged",
    f"{n00:,} starts shifted", bool(((h4[tq[heads] >= T_MULAI] >= T_MULAI) & (h4[tq[heads] >= T_MULAI] < EN[-1])).all()
                                    and (h4[tq[heads] < T_MULAI] == tq[heads][tq[heads] < T_MULAI]).all() and ok4),
    f"zones {len(byzone)}; one offset per zone, so the scheme has {len(byzone)} free offsets")
MU4 = mu_loop(draw4, SEED_MU)
log.info(f"mu under S4: {NMU} draws (seed {SEED_MU}); corr(mu_S4, mu_S3) of z {np.corrcoef(MU4['z'].ravel(), MU3['z'].ravel())[0, 1]:.4f}, "
         f"of F {np.corrcoef(MU4['F'].ravel(), MU3['F'].ravel())[0, 1]:.4f}, of S {np.corrcoef(MU4['S'].ravel(), MU3['S'].ravel())[0, 1]:.4f}; "
         f"mean mu_F S4 {MU4['F'].mean():.4f} vs S3 {MU3['F'].mean():.4f} vs observed F {OBS['F'].mean():.4f}; mean mu_S S4 {MU4['S'].mean():.4f} "
         f"vs S3 {MU3['S'].mean():.4f} vs observed S {OBS['S'].mean():.4f}")
M4 = {k: MODS[k] for k in ("a1_F_S_H", "cek_stok_total")}
E4 = fit_all(MU4, M4)
ri_loop(E4, MU4, draw4, SEED_RI, "S4")
S4 = []
for sch, E_ in (("S3 (utama)", E3), ("S4 (geser melingkar)", E4)):
    for (sp, nm), est in E_.items():
        if nm in M4:
            S4 += [dict(skema=sch, **r) for r in est.rows(LAB, UNI)]
S4df = pd.DataFrame(S4).sort_values(["model", "spek", "koef", "skema"], kind="stable")
S4df.to_csv(OUT_TAB / "p71_s4_skema.csv", index=False)
with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 200):
    log.info("STEP 4: scheme S4 against S3 (recentring AND inference under each scheme):\n"
             + S4df[["skema"] + SHOW + ["sd_nol_d87"]].round(4).to_string(index=False))
cek("K4 RI sets that touch the grid edge (count; reported, not binding)",
    int(S1df[["ri_tepi_grid_A", "ri_tepi_grid_B"]].sum().sum() + S4df[S4df.skema.str.startswith("S4")][["ri_tepi_grid_A", "ri_tepi_grid_B"]].sum().sum()), True)
pd.DataFrame(CEK).to_csv(OUT_TAB / "p71_cek.csv", index=False)
for f in sorted(OUT_TAB.glob("p71_*.csv")):
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done (EXPLORATORY)")
