"""
d31_endogenitas_v3.py  (v2_fable; deviations D10-D16, all logged in log_deviasi_v3.md before the run)
----------------------
Design-based remedies for named identification threats of main specification A1
(KRB 3-4 x first wave that sees MMI >= VI x same-province-same-wave comparators, dCdH DID_l; FE main, AB beside;
leave-one-earthquake-out jackknife CV3, t(E*-1)). Every variant below was fixed before its outcome was seen and is
reported whatever the result; none replaces the main specification.

  D10  measurement : PODES 2011 in 11 West Sumatra kabupaten used a nagari form plus a jorong form; the 2011 outcome of
                     units enumerated with those forms is set missing (not comparable with 2008 and 2014).
  D11  spillover   : comparators for cohort f dropped when (a) they felt MMI 5.0-<6.0 from an earthquake seen by wave
                     f, (b) lie < 25 km or (c) < 50 km from any unit that switches in cohort f.
  D12  MMI error   : units whose defining shaking is 6.0-<6.5 dropped; comparators that felt 5.5-<6.0 dropped for that
                     cohort (contrast >= 6.5 vs < 5.5).
  D13  placebo dose: pseudo-treatment = first wave that sees MMI 5.0-<6.0 among units never shaken >= VI.
  D14  falsification outcomes on the A1 sample: coastal, kelurahan status (pure); theft, assault, robbery (same
                     questionnaire block, not clean); village reports an earthquake (manipulation check).
  D15  regression to the mean: comparator cell = province x 1[Y_{F-1} > 0].
  D16  COVID       : (a) cohort 2021 not used as switchers; (b) outcome of wave 2021 set missing.
Each: all cells and with the overlap rule (>= 30 observed comparators in the switcher cell, counted after the
variant's exclusions).

Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d01_panel_satuan_v3.parquet,
        d01_satuan_atribut_v3.parquet, d01_satuan_episode_v3.parquet, d01_guncangan_v3.parquet, d01_episode_v3.parquet,
        c11_episode_CAS26.parquet}, crosswalk (K.CROSSWALK), PODES 2011 nagari/jorong files (read in place)
Output: 5. output/tables/d31_{hasil, sumbar_formulir, buang_satu, plasebo_ambang_kohort}_v3.csv,
        4. cleandata/d31_formulir_nagari2011_v3.parquet (unit flag, no village codes);
        log 2. log/d31_endogenitas_v3.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d31_endogenitas_v3.py"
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

TOL, MINC, T = 1e-8, 30, 7
TAB, CLEAN = K.TAB, K.CLEAN
W = K.WAVES
I11, I21 = K.WIDX[2011], K.WIDX[2021]


# ── dCdH DID_l with comparator exclusions (same arithmetic as d13_dcdh.dcdh and d24.dcdh_x) ────────────────────
def dcdh_g(Y, D, cell, minc=0, cexcl=None, skipF=(), L_=2, P_=2):
    """Y, D (n, T); cell (n,) or (n, T) (read at F-1); cexcl (n, T) bool: unit i is not an eligible comparator for
    the cohort whose first treated period is f; skipF: cohorts not used as switchers; minc: switcher (cell, F) groups
    with fewer than minc eligible comparators in the effect-1 sample are dropped at every horizon."""
    n_, T_ = Y.shape
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T_ + 99)
    sw = (D1 == 0) & (F < T_) & (F >= 1) & ~np.isin(F, list(skipF))
    base0 = D1 == 0
    cell2 = cell if cell.ndim == 2 else np.repeat(cell[:, None], T_, axis=1)
    if cexcl is None:
        cexcl = np.zeros((n_, T_), bool)
    excl = set()
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1])
        ca = cell2[:, f - 1]
        for c in np.unique(ca[sw & (F == f) & ok]):
            if (base0 & (F > f) & ok & (ca == c) & ~cexcl[:, f]).sum() < minc:
                excl.add((int(c), int(f)))
    out = {"n_sel_dibuang": len(excl)}
    for kind, rng in (("Effect", range(1, L_ + 1)), ("Placebo", range(1, P_ + 1))):
        for l in rng:
            num = den = 0.0
            ybase = 0.0
            ncomp = 0
            for f in np.unique(F[sw]):
                a = f - 1
                b = f - 1 + l if kind == "Effect" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T_ or lim >= T_:
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy)
                if kind == "Placebo":
                    ok &= np.isfinite(Y[:, lim])
                ca = cell2[:, a]
                s_i, c_i = sw & (F == f) & ok, base0 & (F > lim) & ok & ~cexcl[:, f]
                for c in np.unique(ca[s_i]):
                    if (int(c), int(f)) in excl:
                        continue
                    s, cc = s_i & (ca == c), c_i & (ca == c)
                    if cc.any():
                        num += s.sum() * (dy[s].mean() - dy[cc].mean())
                        ybase += Y[s, a].sum()
                        den += int(s.sum())
                        ncomp += int(cc.sum())
            out[f"{kind}_{l}"] = num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
            out[f"C_{kind}_{l}"] = ncomp
            out[f"Ybase_{kind}_{l}"] = ybase / den if den else np.nan
    return out


def main() -> None:
    log = K.get_log("d31_endogenitas_v3")
    # ── data (as d24) ──────────────────────────────────────────────────────────────────────────────────────────
    L = pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta")
    KRB = pd.read_stata(CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
    L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
    uids = np.sort(L.uid.unique())
    n = len(uids)

    def wide(col):
        return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)

    U1 = L[L.t == 1].set_index("uid").reindex(uids)
    prov = U1.prov.to_numpy(int)
    unit = U1.unit_id.to_numpy()
    upos = pd.Series(np.arange(n), index=unit)
    Yraw = wide("y")
    ARR = {d: dict(Y=wide(f"y_{d}"), D=wide(f"d_{d}").astype(int), ep=U1[f"ep_{d}"].to_numpy(int),
                   G=U1[f"G_{d}"].to_numpy(int)) for d in ("fe", "ab")}
    EPS = {d: episodes(d, "krb", "6") for d in ("fe", "ab")}
    log.info(f"KRB 3-4 units {n:,}; defining earthquakes FE {len(EPS['fe'])}, AB {len(EPS['ab'])}")

    # check: the generalised loop reproduces d24 (csv of the logged A1 run)
    M24 = pd.read_csv(TAB / "d24_utama_v3.csv")
    for d in ("fe", "ab"):
        for minc in (0, MINC):
            o = dcdh_g(ARR[d]["Y"], ARR[d]["D"], prov, minc=minc)
            for k, h in (("Effect_1", "l=0"), ("Effect_2", "l=1"), ("Placebo_1", "k=-2")):
                ref = M24[(M24.desain == d) & (M24.aturan_overlap == minc) & (M24.horizon == h)].b.iloc[0]
                assert abs(100 * o[k] - ref) < 1e-6, (d, minc, k, 100 * o[k], ref)
    log.info("check: dcdh_g reproduces d24_utama_v3.csv (FE, AB; all cells and overlap >= 30; l = 0, 1, k = -2)")

    def estar(Y, G, ep):
        ok = np.array([g > 1 and np.isfinite(Y[i, g - 1]) and np.isfinite(Y[i, g - 2]) for i, g in enumerate(G)])
        return max(int((pd.Series(ep[ok]).value_counts() >= 20).sum()), 2)

    def run(label, ancaman, d, Y=None, cell=None, cexcl=None, skipF=(), ep=None, eplist=None, D=None, G=None,
            mincs=(0, MINC), keep_reps=False):
        """Full estimate + leave-one-earthquake-out CV3; returns rows (pp)."""
        Y = ARR[d]["Y"] if Y is None else Y
        D = ARR[d]["D"] if D is None else D
        ep = ARR[d]["ep"] if ep is None else ep
        G = ARR[d]["G"] if G is None else G
        eplist = EPS[d] if eplist is None else eplist
        cell = prov if cell is None else cell
        Es = estar(Y, G, ep)
        rows, reps_out = [], None
        for minc in mincs:
            full = dcdh_g(Y, D, cell, minc=minc, cexcl=cexcl, skipF=skipF)
            reps = {}
            for e in eplist:
                Yk = Y.copy()
                Yk[ep == e] = np.nan
                reps[e] = dcdh_g(Yk, D, cell, minc=minc, cexcl=cexcl, skipF=skipF)
            R = pd.DataFrame(reps).T
            if keep_reps and minc == 0:
                reps_out = (full, R)
            for k, h in (("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")):
                b = full[k]
                v = R[k].to_numpy(float)
                v = v[np.isfinite(v)]
                c = v[np.abs(v - b) > TOL]
                E = len(c)
                se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
                tq = stats.t.ppf(0.975, Es - 1)
                rows.append(dict(varian=label, ancaman=ancaman, desain=d, aturan_overlap=minc, horizon=h,
                                 b=100 * b, se=100 * se, lo=100 * (b - tq * se), hi=100 * (b + tq * se),
                                 p=float(2 * stats.t.sf(abs(b / se), Es - 1)) if se and se > 0 else np.nan,
                                 N_berpindah=int(full[f"N_{k}"]), N_pembanding_sel=int(full[f"C_{k}"]),
                                 dasar_T=100 * full[f"Ybase_{k}"], sel_dibuang=full["n_sel_dibuang"],
                                 loo_min=100 * c.min() if E else np.nan, loo_max=100 * c.max() if E else np.nan,
                                 tanda_stabil=bool(E > 0 and np.all(np.sign(c) == np.sign(b))), E=E, E_star=Es))
        return rows, reps_out

    ROWS = []

    # ── base (A1) and leave-one-earthquake-out table ─────────────────────────────────────────────────────────────
    for d in ("fe", "ab"):
        r, rp = run("A1 (spesifikasi utama)", "-", d, keep_reps=True)
        ROWS += r
        if d == "fe":
            full, R = rp
            for minc in (0, MINC):
                fullm = dcdh_g(ARR[d]["Y"], ARR[d]["D"], prov, minc=minc)
                loo = []
                for e in EPS[d]:
                    Yk = ARR[d]["Y"].copy()
                    Yk[ARR[d]["ep"] == e] = np.nan
                    o = dcdh_g(Yk, ARR[d]["D"], prov, minc=minc)
                    loo.append(dict(aturan_overlap=minc, gempa=e, label=K.EPISODE_LABEL.get(e, ""),
                                    n_satuan=int((ARR[d]["ep"] == e).sum()),
                                    l0_tanpa=100 * o["Effect_1"], l1_tanpa=100 * o["Effect_2"],
                                    l0_penuh=100 * fullm["Effect_1"], l1_penuh=100 * fullm["Effect_2"]))
                LOO = pd.DataFrame(loo)
                LOO["geser_l0"] = LOO.l0_tanpa - LOO.l0_penuh
                LOO["geser_l1"] = LOO.l1_tanpa - LOO.l1_penuh
                if minc == 0:
                    LOOALL = LOO
                else:
                    LOOALL = pd.concat([LOOALL, LOO])
            LOOALL.to_csv(TAB / "d31_buang_satu_v3.csv", index=False)
            log.info("leave-one-earthquake-out, FE (pp), five largest shifts per rule:\n" + pd.concat(
                [g.reindex(g.geser_l0.abs().sort_values(ascending=False).index).head(5)
                 for _, g in LOOALL.groupby("aturan_overlap")]).round(3).to_string(index=False))

    # ── D10 measurement: 2011 nagari/jorong forms ────────────────────────────────────────────────────────────────
    sys.path.insert(0, str(K.P / "1. dofiles" / "indonesia" / "02_podes"))
    import podes2011_nagari as n11  # noqa: E402
    N, J = n11.nagari(), n11.jorong()
    gate_n = N.r1101a == 1
    gate_j = (J.r1101a == 1).groupby(level="code").any().reindex(N.index)
    log.info(f"D10 nagari form: {len(N)} nagari, {len(J)} jorong; nagari gate r1101a equals 'any jorong reports' for "
             f"{int((gate_n == gate_j).sum())} of {len(N)}; nagari reporting {gate_n.mean():.4f}; "
             f"jorong reporting {(J.r1101a == 1).mean():.4f}")
    X = pd.read_parquet(K.CROSSWALK, columns=["wave", "code", "unit_id"])
    X = X[X.wave == 2011]
    X["nag"] = X.code.isin(N.index)
    X["nj"] = X.code.map(J.groupby(level="code").size())
    FL = X.groupby("unit_id").agg(nagari2011=("nag", "max"), nagari2011_semua=("nag", "min"), n_jorong=("nj", "sum"))
    FL = FL.reindex(unit)
    FL.index.name = "unit_id"
    nag = FL.nagari2011.fillna(False).to_numpy(bool)
    FL.reset_index().to_parquet(CLEAN / "d31_formulir_nagari2011_v3.parquet", index=False)
    log.info(f"D10 units (KRB 3-4) whose 2011 record comes from the nagari form: {int(nag.sum())}; mixed-form units "
             f"{int((FL.nagari2011.fillna(False) & ~FL.nagari2011_semua.fillna(False)).sum())}")
    rows = []
    sb = U1.adm1.to_numpy() == "ID13"
    for d in ("fe", "ab"):
        Y, G = ARR[d]["Y"], ARR[d]["G"]
        for gl, gm in (("berpindah kohort 2011", G == I11 + 1), ("tidak pernah terguncang", G == 0),
                       ("berpindah kohort 2008", G == 2)):
            for fl, fm in (("formulir nagari", nag), ("formulir desa", ~nag)):
                m = sb & gm & fm
                me = m & np.isfinite(Y[:, I11]) & np.isfinite(Y[:, I11 - 1])
                rows.append(dict(desain=d, kelompok=gl, formulir_2011=fl, n_satuan=int(m.sum()),
                                 n_sampel_l0=int(me.sum()), jorong_per_satuan=FL.n_jorong.to_numpy()[me].mean()
                                 if me.any() and fl == "formulir nagari" else np.nan,
                                 **{f"y{w}": 100 * np.nanmean(Y[me, i]) if me.any() else np.nan
                                    for i, w in enumerate(W) if w in (2005, 2008, 2011, 2014)}))
    for fl, fm in (("formulir nagari", nag), ("formulir desa", ~nag)):
        m = sb & fm
        rows.append(dict(desain="semua satuan Sumbar (luaran mentah)", kelompok="semua", formulir_2011=fl,
                         n_satuan=int(m.sum()), n_sampel_l0=int(m.sum()),
                         **{f"y{w}": 100 * np.nanmean(Yraw[m, i]) for i, w in enumerate(W)
                            if w in (2005, 2008, 2011, 2014)}))
    SB = pd.DataFrame(rows)
    SB.to_csv(TAB / "d31_sumbar_formulir_v3.csv", index=False)
    log.info("D10 West Sumatra by 2011 form (share reporting a mass fight, %):\n" + SB.round(2).to_string(index=False))
    for d in ("fe", "ab"):
        Ym = ARR[d]["Y"].copy()
        Ym[nag, I11] = np.nan
        ROWS += run("D10 luaran 2011 formulir nagari dikosongkan", "4 pengukuran", d, Y=Ym)[0]

    # ── exposure by wave for the V band (D11a, D12, D13) ────────────────────────────────────────────────────────
    SE = pd.read_parquet(CLEAN / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "mmi"])
    EP = pd.read_parquet(CLEAN / "d01_episode_v3.parquet", columns=["ep", "main_date"])
    EPI = pd.read_parquet(CLEAN / "c11_episode_CAS26.parquet", columns=["ep", "start", "end"])
    EP = EP.merge(EPI, on="ep", how="left", validate="1:1")
    en = K.ENUM_START.to_numpy()
    EP["g"] = np.searchsorted(en, EP.main_date.to_numpy(), side="right")
    g_s = np.searchsorted(en, EP.start.to_numpy(), side="right")
    g_e = np.searchsorted(en, EP.end.to_numpy(), side="right")
    amb = pd.Timedelta(days=61).to_timedelta64()
    dist = np.minimum.reduce([np.abs(EP[c].to_numpy()[:, None] - en[None, :]).min(1) for c in ("start", "end", "main_date")])
    EP["ambig"] = (dist <= amb) | (EP.g != g_e) | (EP.g != g_s)
    gi = EP.g.clip(upper=K.NW - 1)
    EP["straddle"] = (EP.g < K.NW) & (EP.end.to_numpy() >= K.WIN_START.to_numpy()[gi])
    EP["inpanel"] = (EP.start > K.ENUM_START[2005]) & (EP.g < K.NW)
    SE = SE[SE.unit_id.isin(set(unit))].merge(EP, on="ep", how="left", validate="many_to_one")
    assert SE.g.notna().all()
    SE["i"] = upos.reindex(SE.unit_id).to_numpy()

    def band_matrix(lo, hi):
        m = np.zeros((n, T), bool)
        s = SE[(SE.mmi >= lo) & (SE.mmi < hi) & SE.inpanel]
        m[s.i.to_numpy(), s.g.to_numpy(int)] = True
        return m

    V56 = band_matrix(5.0, 6.0)
    V556 = band_matrix(5.5, 6.0)
    log.info(f"unit-waves with V-band shaking (5.0-<6.0) seen by that wave: {int(V56.sum()):,}; 5.5-<6.0: {int(V556.sum()):,}")

    # ── D11 spillover donuts ────────────────────────────────────────────────────────────────────────────────────
    AT = pd.read_parquet(CLEAN / "d01_satuan_atribut_v3.parquet", columns=["unit_id", "lon", "lat"]).set_index("unit_id")
    AT = AT.reindex(unit)
    assert AT.lon.notna().all() and AT.lat.notna().all()
    lam, phi = np.radians(AT.lon.to_numpy()), np.radians(AT.lat.to_numpy())
    xyz = np.column_stack([np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)])
    tree = cKDTree(xyz)
    RE = 6371.0088

    def dist_matrix(d, km):
        m = np.zeros((n, T), bool)
        G = ARR[d]["G"]
        chord = 2 * np.sin(km / RE / 2)
        for g in np.unique(G[G >= 2]):
            src = np.where(G == g)[0]
            near = tree.query_ball_point(xyz[src], chord)
            idx = np.unique(np.concatenate([np.asarray(a, int) for a in near])) if len(near) else np.array([], int)
            m[idx, g - 1] = True
        return m

    cm = (U1.adm1.to_numpy() == "ID13") & (ARR["fe"]["G"] == 0) & np.isfinite(ARR["fe"]["Y"][:, I11]) \
        & np.isfinite(ARR["fe"]["Y"][:, I11 - 1])
    m84 = SE[SE.ep == 84].set_index("i").mmi.reindex(np.where(cm)[0])
    log.info(f"D11 West Sumatra cohort-2011 comparators (l = 0 sample): {int(cm.sum())}; felt 5.0-<6.0 from an earthquake "
             f"seen by the 2011 wave: {int(V56[cm, I11].sum())}; their MMI in the Sept 2009 earthquake (ep 84): min "
             f"{m84.min():.2f}, median {m84.median():.2f}, max {m84.max():.2f}; within 25 km of a cohort-2011 switcher: "
             f"{int(dist_matrix('fe', 25)[cm, I11].sum())}, within 50 km: {int(dist_matrix('fe', 50)[cm, I11].sum())}")
    for d in ("fe", "ab"):
        ROWS += run("D11a donat: pembanding pita V (5,0-<6,0) dibuang", "6 limpahan", d, cexcl=V56)[0]
        for km in (25, 50):
            DM = dist_matrix(d, km)
            notsw = ARR[d]["G"] == 0
            log.info(f"D11 {d} {km} km: never-shaken units within the band of some cohort {int((DM.any(1) & notsw).sum()):,} "
                     f"of {int(notsw.sum()):,}")
            ROWS += run(f"D11{'b' if km == 25 else 'c'} donat: pembanding < {km} km dibuang", "6 limpahan", d, cexcl=DM)[0]

    # ── D12 MMI classification donut ────────────────────────────────────────────────────────────────────────────
    SH = pd.read_parquet(CLEAN / "d01_guncangan_v3.parquet", columns=["unit_id", "ep", "mmi"])
    for d in ("fe", "ab"):
        key = pd.MultiIndex.from_arrays([unit, ARR[d]["ep"]])
        mdef = SH.set_index(["unit_id", "ep"]).mmi.reindex(key).to_numpy()
        tr = ARR[d]["G"] > 0
        assert np.isfinite(mdef[tr]).all() and (mdef[tr] >= 6).all()
        near = tr & (mdef < 6.5)
        log.info(f"D12 {d}: treated units {int(tr.sum()):,}; defining MMI 6.0-<6.5 (dropped) {int(near.sum()):,}; "
                 f"median defining MMI {np.median(mdef[tr]):.2f}")
        Ym = ARR[d]["Y"].copy()
        Ym[near] = np.nan
        ROWS += run("D12 donat ambang: >= 6,5 vs < 5,5", "8 galat klasifikasi MMI", d, Y=Ym, cexcl=V556)[0]

    # ── D13 placebo threshold: V band among units never shaken >= VI ───────────────────────────────────────────
    ever6 = pd.Series(unit).isin(set(SH.unit_id)).to_numpy()
    s5 = SE[(SE.mmi >= 5.0) & (SE.mmi < 6.0) & SE.inpanel].sort_values(["i", "main_date"])
    f5 = s5.groupby("i").first()
    G5 = np.zeros(n, int)
    ep5 = np.zeros(n, int)
    drop5 = ever6.copy()
    bad = f5.index[(f5.straddle | f5.ambig).to_numpy()]
    drop5[bad] = True
    good = f5.index[~(f5.straddle | f5.ambig).to_numpy()]
    G5[good] = f5.loc[good, "g"].to_numpy(int) + 1
    ep5[good] = f5.loc[good, "ep"].to_numpy(int)
    G5[drop5] = 0
    ep5[drop5] = 0
    Y5 = Yraw.copy()
    Y5[drop5] = np.nan
    D5 = ((G5[:, None] > 0) & (np.arange(1, T + 1)[None, :] >= G5[:, None])).astype(int)
    el5 = sorted(int(e) for e in np.unique(ep5[ep5 > 0]))
    coh = pd.Series(G5[(G5 > 0)]).map(lambda g: W[g - 1]).value_counts().sort_index()
    pd.DataFrame({"kohort": coh.index, "n_satuan": coh.values}).to_csv(TAB / "d31_plasebo_ambang_kohort_v3.csv", index=False)
    log.info(f"D13: units ever shaken >= VI (out) {int(ever6.sum()):,}; first V-band shock ambiguous or straddling (out) "
             f"{len(bad):,}; pseudo-treated {int((G5 > 0).sum()):,} over {len(el5)} earthquakes; never >= V "
             f"{int(((G5 == 0) & ~drop5).sum()):,}; cohorts {coh.to_dict()}")
    ROWS += run("D13 plasebo ambang: pita V (5,0-<6,0) vs belum >= V", "1 seleksi lokasi; 4 pelaporan", "fe", Y=Y5, D=D5,
                G=G5, ep=ep5, eplist=el5)[0]

    # ── D14 falsification outcomes on the A1 sample ────────────────────────────────────────────────────────────
    FV = {"coastal": ("D14 falsifikasi: berbatasan laut", "7 komposisi; 4 pelaporan"),
          "st_kel": ("D14 falsifikasi: status kelurahan", "7 komposisi; 4 pelaporan"),
          "crime_theft": ("D14 blok keamanan: pencurian", "4 pelaporan (bukan falsifikasi bersih)"),
          "crime_assault": ("D14 blok keamanan: penganiayaan", "4 pelaporan (bukan falsifikasi bersih)"),
          "crime_robbery": ("D14 blok keamanan: perampokan", "4 pelaporan (bukan falsifikasi bersih)"),
          "eq_rep_any": ("D14 cek manipulasi: desa melaporkan gempa", "tahap pertama")}
    P = pd.read_parquet(CLEAN / "d01_panel_satuan_v3.parquet", columns=["wave", "unit_id"] + list(FV))
    P = P[P.unit_id.isin(set(unit))]
    P["t"] = P.wave.map({w: i + 1 for i, w in enumerate(W)})
    for v, (lab, anc) in FV.items():
        Xv = P.pivot(index="unit_id", columns="t", values=v).reindex(index=unit, columns=range(1, T + 1)).to_numpy(float)
        log.info(f"D14 {v}: missing unit-waves {np.isnan(Xv).mean():.3%}; mean by wave "
                 + ", ".join(f"{w}: {np.nanmean(Xv[:, i]):.3f}" for i, w in enumerate(W)))
        for d in ("fe", "ab"):
            Xm = np.where(np.isfinite(ARR[d]["Y"]), Xv, np.nan)
            ROWS += run(lab, anc, d, Y=Xm)[0]

    # ── D15 regression to the mean: province x pre-period outcome status ───────────────────────────────────────
    for d in ("fe", "ab"):
        Y = ARR[d]["Y"]
        c2 = np.where(np.isfinite(Y), prov[:, None] * 2 + (Y > 0), -1).astype(int)
        ROWS += run("D15 pembanding provinsi x status luaran pra", "2 regresi ke rata-rata", d, cell=c2)[0]

    # ── D16 COVID ─────────────────────────────────────────────────────────────────────────────────────────────
    for d in ("fe", "ab"):
        ROWS += run("D16a tanpa kohort 2021 sebagai satuan berpindah", "3 guncangan bersamaan (COVID)", d, skipF=(I21,))[0]
        Ym = ARR[d]["Y"].copy()
        Ym[:, I21] = np.nan
        ROWS += run("D16b luaran gelombang 2021 dikosongkan", "3 guncangan bersamaan (COVID)", d, Y=Ym)[0]

    R = pd.DataFrame(ROWS)
    R.to_csv(TAB / "d31_hasil_v3.csv", index=False)
    pd.set_option("display.width", 250)
    log.info("all variants (pp; CV3 leave-one-earthquake-out, t(E*-1)):\n"
             + R.drop(columns=["ancaman"]).round(3).to_string(index=False))
    log.info("# done")


if __name__ == "__main__":
    main()
