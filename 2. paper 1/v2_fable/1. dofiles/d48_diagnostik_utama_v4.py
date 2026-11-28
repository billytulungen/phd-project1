"""
d48_diagnostik_utama_v4.py  (v2_fable; deviation D32, logged in log_deviasi_v3.md 01:00 before this code; exploratory)
--------------------------
Diagnostics on the D22 main estimator (rung R2 of d39: cells province x outcome status at F-2, outcome-regression
adjustment for 13 covariates of 2005, overlap rule 30, 45,980 units). None replaces the main estimate.
  (a) remedies of d31 moved onto R2 (CV3 leave-one-earthquake-out, t(E*-1), no recentring) + without the 2008 cohort
  (b) falsification outcomes on R2 (CV3)
  (c) balanced event study on R2 with the conditional RI of d39 (same d34 draws, +-25%)
  (d) R2 at threshold VII (d10 VII panel, KRB), CV3
  (e) percentile intervals of the conditional RI for the main estimate (saved d39 draws)
  (f) central/provincial/district disaster aid as outcome (2008 and 2011 only -> cohort 2011, l = 0), CV3
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d10_panel_paparan_v3.dta, d21b_krb_satuan_v3.dta,
        d24_kovariat2005_v3.dta, d34_tarikan_waktu_v4.npz, d34_mu_v4.parquet, d01_*_v3.parquet,
        d31_formulir_nagari2011_v3.parquet, c11_episode_CAS26.parquet}; 5. output/tables/{d39_tangga_v4.csv,
        d39_tarikan_v4.csv}
Output: 5. output/tables/d48_diagnostik_v4.csv
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d48_diagnostik_utama_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d21c_daftar_episode import episodes  # noqa: E402

log = K.get_log("d48_diagnostik_utama_v4")
T, MINC, TOL, SEED = 7, 30, 1e-8, 20261115
W = K.WAVES
I08, I11, I21, I24 = K.WIDX[2008], K.WIDX[2011], K.WIDX[2021], K.WIDX[2024]
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
KEYS = [("Placebo_2", "k=-3"), ("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")]


def load(panel: str):
    L = pd.read_stata(K.CLEAN / panel)
    KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
    L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
    return L, np.sort(L.uid.unique())


L, uids = load("d10_panel_paparan_v3_vi.dta")
n = len(uids)


def wide(Lx, col, u=uids):
    return Lx.pivot(index="uid", columns="t", values=col).reindex(index=u, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, ep, unit = U1.prov.to_numpy(int), U1.ep_fe.to_numpy(int), U1.unit_id.to_numpy()
G = U1.G_fe.to_numpy(int)
Yraw, Y0, D0 = wide(L, "y"), wide(L, "y_fe"), wide(L, "d_fe").astype(int)
ti = np.arange(T)[None, :]
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
assert int(np.isfinite(X).all(1).sum()) == 45980


def cell_fm2(Y, pv=prov):
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return pv[:, None] * 3 + s


def dcdh_r2(Y, D, cell, Xm, minc=MINC, cexcl=None, skipF=(), L_=2, P_=2):
    """d39.dcdh_x (adj=True) plus comparator exclusions cexcl[:, f] and skipped cohorts (d31 semantics)."""
    n_, T_ = Y.shape
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T_ + 99)
    sw = (D1 == 0) & (F < T_) & (F >= 1) & ~np.isin(F, list(skipF))
    base0 = D1 == 0
    xok = np.isfinite(Xm).all(1)
    if cexcl is None:
        cexcl = np.zeros((n_, T_), bool)
    excl = {}
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1]) & xok
        ca = cell[:, f - 1]
        cs = np.unique(ca[sw & (F == f) & ok])
        cnt = pd.Series(ca[base0 & (F > f) & ok & ~cexcl[:, f]]).value_counts()
        excl[f] = [c for c in cs if cnt.get(c, 0) < minc]
    out = {}
    for kind, rng in (("Effect", range(1, L_ + 1)), ("Placebo", range(1, P_ + 1))):
        for l in rng:
            num = den = ybase = 0.0
            for f in np.unique(F[sw]):
                a = f - 1
                b = f - 1 + l if kind == "Effect" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T_ or lim >= T_:
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy) & xok
                if kind == "Placebo":
                    ok &= np.isfinite(Y[:, lim])
                ca = cell[:, a]
                s_i = sw & (F == f) & ok & ~np.isin(ca, excl.get(f, []))
                c_i = base0 & (F > lim) & ok & ~cexcl[:, f] & np.isin(ca, np.unique(ca[s_i]))
                s_i &= np.isin(ca, np.unique(ca[c_i]))
                if not s_i.any():
                    continue
                uc, inv = np.unique(ca[c_i], return_inverse=True)
                cnt = np.bincount(inv)
                my = np.bincount(inv, weights=dy[c_i]) / cnt
                Xc = Xm[c_i]
                mx = np.vstack([np.bincount(inv, weights=Xc[:, q]) for q in range(Xc.shape[1])]).T / cnt[:, None]
                beta = np.linalg.lstsq(Xc - mx[inv], dy[c_i] - my[inv], rcond=None)[0]
                js = np.searchsorted(uc, ca[s_i])
                pred = my[js] + (Xm[s_i] - mx[js]) @ beta
                num += (dy[s_i] - pred).sum()
                den += int(s_i.sum())
                ybase += Y[s_i, a].sum()
            out[f"{kind}_{l}"] = 100 * num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
            out[f"Ybase_{kind}_{l}"] = 100 * ybase / den if den else np.nan
    return out


D39 = pd.read_csv(K.TAB / "d39_tangga_v4.csv")
D39 = D39[(D39.aturan_overlap == MINC) & (D39.anak_tangga == "R2")].set_index("horizon")
base = dcdh_r2(Y0, D0, cell_fm2(Y0), X)
for k, h in (("Effect_1", "l=0"), ("Effect_2", "l=1"), ("Placebo_1", "k=-2")):
    assert abs(base[k] - D39.loc[h, "tau_hat"]) < 1e-9, (h, base[k])
log.info("check: dcdh_r2 without exclusions reproduces d39 R2 (overlap 30)")


def estar(Yv, Gv, epv):
    ok = np.array([g > 1 and np.isfinite(Yv[i, g - 1]) and np.isfinite(Yv[i, g - 2]) for i, g in enumerate(Gv)])
    return max(int((pd.Series(epv[ok]).value_counts() >= 20).sum()), 2)


ROWS = []


def cv3(part, label, Y, D=None, Xm=X, cell=None, cexcl=None, skipF=(), epv=None, Gv=None, horizons=None, L_=2,
        P_=2):
    """full estimate + leave-one-earthquake-out jackknife (CV3), t(E*-1); appends rows."""
    D = D0 if D is None else D
    epv = ep if epv is None else epv
    Gv = G if Gv is None else Gv
    fixed_cell = cell is not None              # falsification/aid outcomes keep the mass-fight cells of Y0
    cell = cell_fm2(Y) if cell is None else cell
    Es = estar(Y, Gv, epv)
    full = dcdh_r2(Y, D, cell, Xm, cexcl=cexcl, skipF=skipF, L_=L_, P_=P_)
    eplist = sorted(int(e) for e in np.unique(epv[(Gv > 0)]) if e > 0)
    reps = []
    for e in eplist:
        Yk = Y.copy()
        Yk[epv == e] = np.nan
        reps.append(dcdh_r2(Yk, D, cell if fixed_cell else cell_fm2(Yk), Xm, cexcl=cexcl, skipF=skipF,
                            L_=L_, P_=P_))
    R = pd.DataFrame(reps)
    tq = stats.t.ppf(0.975, Es - 1)
    for k, h in KEYS:
        if k not in full or (horizons and h not in horizons):
            continue
        b = full[k]
        v = R[k].to_numpy(float)
        v = v[np.isfinite(v)]
        c = v[np.abs(v - b) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
        ROWS.append(dict(bagian=part, varian=label, inferensi="CV3", horizon=h, b=b, lo=b - tq * se, hi=b + tq * se,
                         p=float(2 * stats.t.sf(abs(b / se), Es - 1)) if se and se > 0 else np.nan,
                         N=int(full[f"N_{k}"]), dasar=full[f"Ybase_{k}"], E_star=Es,
                         loo_min=c.min() if E else np.nan, loo_max=c.max() if E else np.nan))


# ── (a) remedies on R2 ─────────────────────────────────────────────────────────────────────────────────────────
cv3("a", "Main estimator (CV3, not recentred)", Y0, horizons=("k=-2", "l=0", "l=1"), P_=1)
FL = pd.read_parquet(K.CLEAN / "d31_formulir_nagari2011_v3.parquet").set_index("unit_id").reindex(unit)
nag = FL.nagari2011.fillna(False).to_numpy(bool)
Ym = Y0.copy()
Ym[nag, I11] = np.nan
cv3("a", "2011 outcome of nagari-form units set missing", Ym, P_=1)

SE = pd.read_parquet(K.CLEAN / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "mmi"])
EP = pd.read_parquet(K.CLEAN / "d01_episode_v3.parquet", columns=["ep", "main_date"])
EPI = pd.read_parquet(K.CLEAN / "c11_episode_CAS26.parquet", columns=["ep", "start", "end"])
EP = EP.merge(EPI, on="ep", how="left", validate="1:1")
en = K.ENUM_START.to_numpy()
EP["g"] = np.searchsorted(en, EP.main_date.to_numpy(), side="right")
EP["inpanel"] = (EP.start > K.ENUM_START[2005]) & (EP.g < K.NW)
upos = pd.Series(np.arange(n), index=unit)
SE = SE[SE.unit_id.isin(set(unit))].merge(EP, on="ep", how="left", validate="many_to_one")
SE["i"] = upos.reindex(SE.unit_id).to_numpy()


def band_matrix(lo, hi):
    m = np.zeros((n, T), bool)
    s = SE[(SE.mmi >= lo) & (SE.mmi < hi) & SE.inpanel]
    m[s.i.to_numpy(), s.g.to_numpy(int)] = True
    return m


V56, V556 = band_matrix(5.0, 6.0), band_matrix(5.5, 6.0)
cv3("a", "Comparison units shaken at 5.0-5.9 dropped", Y0, cexcl=V56, P_=1)
AT = pd.read_parquet(K.CLEAN / "d01_satuan_atribut_v3.parquet", columns=["unit_id", "lon", "lat"]).set_index("unit_id")
AT = AT.reindex(unit)
lam, phi = np.radians(AT.lon.to_numpy()), np.radians(AT.lat.to_numpy())
xyz = np.column_stack([np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)])
tree = cKDTree(xyz)


def dist_matrix(km):
    m = np.zeros((n, T), bool)
    chord = 2 * np.sin(km / 6371.0088 / 2)
    for g in np.unique(G[G >= 2]):
        src = np.where(G == g)[0]
        near = tree.query_ball_point(xyz[src], chord)
        idx = np.unique(np.concatenate([np.asarray(a, int) for a in near])) if len(near) else np.array([], int)
        m[idx, g - 1] = True
    return m


for km in (25, 50):
    cv3("a", f"Comparison units within {km} km dropped", Y0, cexcl=dist_matrix(km), P_=1)
SH = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet", columns=["unit_id", "ep", "mmi"])
mdef = SH.set_index(["unit_id", "ep"]).mmi.reindex(pd.MultiIndex.from_arrays([unit, ep])).to_numpy()
near = (G > 0) & (mdef < 6.5)
Ym = Y0.copy()
Ym[near] = np.nan
cv3("a", "Shaken >= 6.5 against < 5.5", Ym, cexcl=V556, P_=1)
cv3("a", "Without the 2021 cohort", Y0, skipF=(I21,), P_=1)
Ym = Y0.copy()
Ym[:, I21] = np.nan
cv3("a", "Without the 2021 wave", Ym, P_=1)
cv3("a", "Without the 2008 cohort", Y0, skipF=(I08,), P_=1)

# ── (b) falsification outcomes ────────────────────────────────────────────────────────────────────────────────
FV = {"coastal": "Sea border", "st_kel": "Ward status", "crime_theft": "Theft", "crime_assault": "Assault",
      "crime_robbery": "Robbery", "eq_rep_any": "Earthquake with losses reported (first stage)"}
P = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet", columns=["wave", "unit_id"] + list(FV) +
                    ["aid_center", "aid_prov", "aid_kab"])
P = P[P.unit_id.isin(set(unit))]
P["t"] = P.wave.map({w: i + 1 for i, w in enumerate(W)})
C0 = cell_fm2(Y0)


def pv(v):
    return P.pivot(index="unit_id", columns="t", values=v).reindex(index=unit, columns=range(1, T + 1)).to_numpy(float)


for v, lab in FV.items():
    Xv = np.where(np.isfinite(Y0), pv(v), np.nan)
    cv3("b", lab, Xv, cell=C0, P_=1)

# ── (f) aid as outcome (cohort 2011, l = 0) ───────────────────────────────────────────────────────────────────
for v, lab in (("aid_center", "Central-government disaster aid"), ("aid_prov", "Provincial disaster aid"),
               ("aid_kab", "District disaster aid")):
    Av = np.where(np.isfinite(Y0), pv(v), np.nan)
    cv3("f", lab, Av, cell=C0, L_=1, P_=0, horizons=("l=0",))

# ── (d) threshold VII ─────────────────────────────────────────────────────────────────────────────────────────
L7, u7 = load("d10_panel_paparan_v3.dta")
assert np.array_equal(u7, uids)
U7 = L7[L7.t == 1].set_index("uid").reindex(uids)
Y7, D7 = wide(L7, "y_fe"), wide(L7, "d_fe").astype(int)
ep7, G7 = U7.ep_fe.to_numpy(int), U7.G_fe.to_numpy(int)
log.info(f"(d) VII panel: switchers {int(((D7[:, 0] == 0) & (D7.max(1) > 0)).sum())}")
cv3("d", "Threshold VII (first shaking at VII or above)", Y7, D=D7, epv=ep7, Gv=G7, P_=1)

# ── (c) balanced event study with the conditional RI ──────────────────────────────────────────────────────────
SETS = {"balanced, cohorts 2011-2021": dict(skipF=(I08, I24), P_=1),
        "balanced, cohorts 2014-2021": dict(skipF=(I08, I11, I24), P_=2)}


def stat_bal(Y, D):
    o = {}
    cf = cell_fm2(Y)
    for nm, kw in SETS.items():
        r = dcdh_r2(Y, D, cf, X, **kw)
        for k, h in KEYS:
            if k in r:
                o[f"{nm}|{h}"] = r[k]
                o[f"{nm}|{h}|N"] = r[f"N_{k}"]
                o[f"{nm}|{h}|base"] = r[f"Ybase_{k}"]
    return o


obs = stat_bal(Y0, D0)
Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = (nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW)
dr = []
for b in range(len(Gb)):
    if not sel[b]:
        continue
    Y = np.where((ti < Cb[b][:, None]) & ~Db[b][:, None], Yraw, np.nan)
    Dd = ((Gb[b][:, None] > 0) & (ti >= Gb[b][:, None])).astype(int)
    dr.append(stat_bal(Y, Dd))
DR = pd.DataFrame(dr)
TQ = stats.t.ppf(0.975, 16)
for nm in SETS:
    for k, h in KEYS:
        key = f"{nm}|{h}"
        if key not in obs:
            continue
        v, d = obs[key], DR[key].to_numpy(float)
        d = d[np.isfinite(d)]
        m, sd = d.mean(), d.std(ddof=1)
        rc = v - m
        ROWS.append(dict(bagian="c", varian=nm, inferensi="RI conditional (t16)", horizon=h, b=rc, lo=rc - TQ * sd,
                         hi=rc + TQ * sd, p=float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()), N=int(obs[key + "|N"]),
                         dasar=obs[key + "|base"], E_star=16, loo_min=np.nan, loo_max=np.nan))
log.info(f"(c) conditional redraws used: {len(DR)}")

# ── (e) percentile RI intervals from the saved d39 draws ──────────────────────────────────────────────────────
T39 = pd.read_csv(K.TAB / "d39_tarikan_v4.csv")
s39 = (T39.n_berpindah_tarikan >= 0.75 * OBS_SW) & (T39.n_berpindah_tarikan <= 1.25 * OBS_SW)
for h in ("k=-2", "l=0", "l=1", "ATT"):
    d = T39.loc[s39, f"R2|{h}|{MINC}"].to_numpy(float)
    d = d[np.isfinite(d)]
    m = d.mean()
    rc = D39.loc[h, "tau_hat"] - m
    q_lo, q_hi = np.quantile(d - m, [0.025, 0.975])
    ROWS.append(dict(bagian="e", varian="Main estimate, percentile interval", inferensi="RI conditional percentile",
                     horizon=h, b=rc, lo=rc - q_hi, hi=rc - q_lo, p=D39.loc[h, "p_ri"], N=int(D39.loc[h, "N0"]),
                     dasar=D39.loc[h, "dasar"], E_star=np.nan, loo_min=np.nan, loo_max=np.nan))
    assert abs(rc - D39.loc[h, "tau_rc"]) < 1e-9

R = pd.DataFrame(ROWS)
R.to_csv(K.TAB / "d48_diagnostik_v4.csv", index=False)
pd.set_option("display.width", 250)
log.info("D32 results (pp):\n" + R.round(3).to_string(index=False))
log.info("# done")
