"""
z_audit_02_ri.py  (v2_fable, independent estimator audit, 13 Nov 2026)
---------------
Tasks 3 and 4: the placebo-in-time randomization inference and the ANCOVA bracket.
  A. exact enumeration, p-value variants (centred / uncentred / actual included), Monte Carlo error of 2,000 draws;
  B. structure of the reference set (pre- vs post-quake cells, cells sharing a wave with the actual pair, T-set size);
  C. cross-episode dependence of cells that share a calendar pair;
  D. coverage: (D1) real data, every placebo cell in turn as pseudo-actual with a planted effect;
               (D2) calibrated parametric simulations of the whole procedure (Fisher RI, normal, CV3 t(6));
  E. ANCOVA: identity tauA = (y1T - y1C) - (pT - pC) rho_C, placebo means, proper per-episode bracket.

Input:  z_audit_00_inti (lowest-level inputs)
Output: 5. output/tables/z_audit_02_*.csv; log 2. log/z_audit_02_ri_{CW}.log
"""
from __future__ import annotations

import itertools
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import z_audit_00_inti as Z  # noqa: E402

WHICH = sys.argv[1] if len(sys.argv) > 1 else "CAS26"
log = Z.get_log(f"z_audit_02_ri_{WHICH}")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 300)
SEED = 20261113
PLANT = 0.02


def outer_mean(vals: list[np.ndarray]) -> np.ndarray:
    """All sums of one element per array, divided by the number of arrays."""
    s = vals[0]
    for v in vals[1:]:
        s = np.add.outer(s, v).ravel()
    return s / len(vals)


def ci_fisher(est: float, dist: np.ndarray):
    mu = dist.mean()
    dev = np.abs(dist - mu)
    q = np.quantile(dev, 0.95)
    return est - mu - q, est - mu + q, float(np.mean(dev >= abs(est - mu) - 1e-12))


def cv3_ci(v: np.ndarray):
    E = len(v)
    loo = (v.sum() - v) / (E - 1)
    se = np.sqrt((E - 1) / E * ((loo - loo.mean()) ** 2).sum())
    t = stats.t.ppf(0.975, E - 1)
    return v.mean() - t * se, v.mean() + t * se


D = Z.Desain(WHICH, log)
U = D.utama()
eps = U[U.utama].ep.tolist()
cells = D.sel_plasebo(eps)
cells["label"] = cells.ep.map(Z.MAIN_LABEL)
act = cells[cells.aktual].set_index("ep")
pl = cells[~cells.aktual & cells.layak].copy()
tau, tauA = act.tau.mean(), act.tauA.mean()
nE = len(eps)

# ── A. exact enumeration and p-value variants ─────────────────────────────────────────────────────────────────
rows = []
for col, est in (("tau", tau), ("tauA", tauA)):
    dist, n_el = Z.enumerate_ri(cells, col)
    for nm, kw in (("PAP: centred on placebo mean", dict()), ("uncentred", dict(centre=False)),
                   ("centred, actual counted in the reference set", dict(include_actual=True))):
        p, lo, hi, mu, sd, q = Z.fisher(est, dist, **kw)
        rows.append(dict(estimand=col, varian=nm, estimasi_pp=100 * est, rata_plasebo_pp=100 * mu, sd_pp=100 * sd, p=p,
                         lo_pp=100 * lo, hi_pp=100 * hi, q95_pp=100 * q, n_kombinasi=len(dist),
                         n_nilai_unik=len(np.unique(np.round(dist, 12)))))
    # Monte Carlo error of 2,000 independent draws from the exact distribution
    rng = np.random.default_rng(SEED)
    sim = np.array([ci_fisher(est, rng.choice(dist, 2000)) for _ in range(2000)])
    rows.append(dict(estimand=col, varian="MC spread of 2,000-draw version (sd of lo, hi, p over 2,000 repeats)",
                     lo_pp=100 * sim[:, 0].std(), hi_pp=100 * sim[:, 1].std(), p=sim[:, 2].std()))
A = pd.DataFrame(rows)
A.to_csv(Z.TAB / f"z_audit_02_ri_eksak_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] A. exact RI and variants:\n" + A.round(4).to_string(index=False))
log.info(f"[{WHICH}] number of placebo cells {len(pl)}; per episode {pl.groupby('label').size().to_dict()}")

# ── B. structure of the reference set ─────────────────────────────────────────────────────────────────────────
pl["j_act"] = pl.ep.map(D.E.j_act)
pl["sesudah_gempa"] = pl.j > pl.j_act
pl["berbagi_gelombang_dgn_aktual"] = (pl.j == pl.j_act - 1)
pl["nT_aktual"] = pl.ep.map(act.nT)
pl["rasio_nT"] = pl.nT / pl.nT_aktual
B = pl[["label", "pra", "sesudah", "sesudah_gempa", "berbagi_gelombang_dgn_aktual", "nT", "nT_aktual", "rasio_nT", "nC", "tau", "tauA"]]
B.assign(tau=100 * B.tau, tauA=100 * B.tauA).to_csv(Z.TAB / f"z_audit_02_sel_plasebo_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] B. reference set: {len(pl)} cells; after the quake {int(pl.sesudah_gempa.sum())}; sharing the pre wave "
         f"of the actual pair {int(pl.berbagi_gelombang_dgn_aktual.sum())}; cells whose T set is < 50% of the actual T set "
         f"{int((pl.rasio_nT < 0.5).sum())} ({pl[pl.rasio_nT < 0.5].label.value_counts().to_dict()})")
sd_e = pl.groupby("label").tau.agg(["mean", "std", "min", "max", "size"]) * [100, 100, 100, 100, 1]
sd_e["aktual"] = 100 * act.set_index("label").tau
sd_e["z_aktual"] = (sd_e.aktual - sd_e["mean"]) / sd_e["std"]
log.info(f"[{WHICH}] per-episode placebo tau cells (pp) and the actual contrast:\n" + sd_e.round(2).to_string())
share_var = (pl.groupby("label").tau.var(ddof=0) / (pl.groupby("label").tau.var(ddof=0).sum()))
log.info(f"[{WHICH}] share of RI variance by episode: {share_var.round(3).to_dict()}")
# pre-quake-only reference set
pre_cells = cells[(cells.aktual) | (~cells.aktual & cells.layak & (cells.j < cells.ep.map(D.E.j_act)))]
ep_pre = pre_cells[~pre_cells.aktual].ep.unique()
if len(ep_pre):
    vals = [g.tau.to_numpy() for _, g in pre_cells[~pre_cells.aktual].groupby("ep")]
    dpre = outer_mean(vals)
    est_pre = act.loc[ep_pre].tau.mean()
    lo, hi, p = ci_fisher(est_pre, dpre)
    log.info(f"[{WHICH}] pre-quake-only reference: {len(ep_pre)} episodes, {len(dpre):,} combos, tau {100 * est_pre:.3f}, placebo mean "
             f"{100 * dpre.mean():.3f}, sd {100 * dpre.std(ddof=1):.3f}, centred CI [{100 * lo:.3f}; {100 * hi:.3f}], p {p:.3f}")

# ── C. dependence across episodes that share a calendar pair ──────────────────────────────────────────────────
M = pl.pivot(index="j", columns="label", values="tau")
cm = M.corr(min_periods=3)
iu = np.triu_indices_from(cm, 1)
off = cm.to_numpy()[iu]
pm = M.mean(axis=1)
exp_var = np.nanmean([(M.loc[j].dropna().map(lambda x: 0).size and
                       (pl.groupby("label").tau.var(ddof=1).reindex(M.loc[j].dropna().index).sum() / M.loc[j].notna().sum() ** 2))
                      for j in M.index])
log.info(f"[{WHICH}] C. cells by calendar pair (pp):\n" + (100 * M).round(2).to_string())
log.info(f"[{WHICH}] pairwise correlations of episode series across calendar pairs (>=3 common pairs): n {np.isfinite(off).sum()}, "
         f"mean {np.nanmean(off):.3f}, median {np.nanmedian(off):.3f}; variance of calendar-pair means {1e4 * pm.var(ddof=1):.3f} pp^2 vs "
         f"expected under independence {1e4 * exp_var:.3f} pp^2")

# ── D1. real-data pseudo-actual coverage ──────────────────────────────────────────────────────────────────────
# For every joint choice of one eligible placebo cell per episode as the pseudo-actual pair: reference set = the
# episode's other eligible placebo cells, minus the cell that starts at the pseudo post wave (in the real design the
# pair right after the actual one is always removed by the own-quake contamination rule). Planted effect: +2 pp added
# to T units in the pseudo post wave (transitory or permanent: both only move the pseudo cell once the next cell is
# out). By linearity coverage of the planted value equals coverage of zero without planting; a Bernoulli version on
# unit-level data is run below as a check.
by_ep = {ep: g.sort_values("j") for ep, g in pl.groupby("ep")}
combos = list(itertools.product(*[range(len(by_ep[ep])) for ep in eps]))
rng = np.random.default_rng(SEED)
take = combos if len(combos) <= 30000 else [combos[i] for i in rng.choice(len(combos), 30000, replace=False)]
def run_d1(excl_next: bool) -> dict:
    """Pseudo-actual coverage over `take`; excl_next drops the cell that starts at the pseudo post wave."""
    res = []
    for c in take:
        est_v, est_a, refs, refsA, ok = [], [], [], [], True
        for ep, i in zip(eps, c):
            g = by_ep[ep]
            jj = g.j.iloc[i]
            ref = g[(g.j != jj) & ((g.j != jj + 1) | (not excl_next))]
            if len(ref) < 2:
                ok = False
                break
            est_v.append(g.tau.iloc[i]); refs.append(ref.tau.to_numpy())
            est_a.append(g.tauA.iloc[i]); refsA.append(ref.tauA.to_numpy())
        if not ok:
            continue
        est_v, est_a = np.array(est_v), np.array(est_a)
        e0, a0 = est_v.mean() + PLANT, est_a.mean() + PLANT
        dist, distA = outer_mean(refs), outer_mean(refsA)
        lo, hi, p = ci_fisher(e0, dist)
        loA, hiA, _ = ci_fisher(a0, distA)
        sdn = dist.std(ddof=1)
        l3, h3 = cv3_ci(est_v + PLANT)
        l3A, h3A = cv3_ci(est_a + PLANT)
        res.append(dict(est=e0, lo=lo, hi=hi, cover=lo <= PLANT <= hi, reject0=not (lo <= 0 <= hi), width=hi - lo,
                        cover_normal=abs(e0 - PLANT) <= 1.959964 * sdn, cover_unc=abs(e0 - PLANT) <= np.quantile(np.abs(dist), 0.95),
                        cover_cv3=l3 <= PLANT <= h3, width_cv3=h3 - l3, n_ref=min(map(len, refs)),
                        coverA=loA <= PLANT <= hiA, widthA=hiA - loA, coverA_cv3=l3A <= PLANT <= h3A, widthA_cv3=h3A - l3A))
    R = pd.DataFrame(res)
    return R, dict(crosswalk=WHICH, buang_sel_berikutnya=excl_next, n_pseudo=len(R), sel_acuan_min=int(R.n_ref.min()),
                   tanam_pp=100 * PLANT, rata_estimasi_pp=100 * R.est.mean(),
                   cakupan_fisher=R.cover.mean(), tolak_nol=R.reject0.mean(), lebar_fisher_pp=100 * R.width.mean(),
                   cakupan_normal=R.cover_normal.mean(), cakupan_tak_terpusat=R.cover_unc.mean(), cakupan_cv3=R.cover_cv3.mean(),
                   lebar_cv3_pp=100 * R.width_cv3.mean(), cakupan_fisher_tauA=R.coverA.mean(), lebar_fisher_tauA_pp=100 * R.widthA.mean(),
                   cakupan_cv3_tauA=R.coverA_cv3.mean(), lebar_cv3_tauA_pp=100 * R.widthA_cv3.mean())


R1, d1 = run_d1(True)
_, d1b = run_d1(False)
log.info(f"[{WHICH}] D1. real-data pseudo-actual coverage (nominal 0.95), planted +{100 * PLANT:.0f} pp:\n"
         + pd.DataFrame([d1, d1b]).T.to_string())
# leave-one-episode view: which episodes drive non-coverage
miss = R1[~R1.cover]
log.info(f"[{WHICH}] D1 non-covering pseudo assignments {len(miss):,} of {len(R1):,}; sign of error: estimate above truth "
         f"{(miss.est > PLANT).mean():.2f}")

# Bernoulli planting on unit-level data (tau and tau_A), 400 random pseudo assignments
Y = D.Ystrict
unit = {}
for ep in eps:
    for r in by_ep[ep].itertuples():
        d = D.sel(ep, r.j)
        d = d.assign(y0=d.unit_id.map(Y[D.waves[r.j]]), y1=d.unit_id.map(Y[D.waves[r.j + 1]])).dropna(subset=["y0", "y1"])
        unit[(ep, r.j)] = (d[d["T"]][["y0", "y1"]].copy(), d[d["C"]][["y0", "y1"]].copy())
sel = [combos[i] for i in rng.choice(len(combos), min(400, len(combos)), replace=False)]
bern = []
for c in sel:
    ev, eA, ev0, eA0, refs, refsA, ok = [], [], [], [], [], [], True
    for ep, i in zip(eps, c):
        g = by_ep[ep]
        jj = g.j.iloc[i]
        ref = g[(g.j != jj) & (g.j != jj + 1)]
        if len(ref) < 2:
            ok = False
            break
        t, cc = unit[(ep, jj)]
        t2 = t.copy()
        # raise P(Y1 = 1) of T by PLANT: flip zeros with probability PLANT / share of zeros
        z = (t2.y1 == 0).to_numpy()
        pr = min(1.0, PLANT / max(z.mean(), 1e-9))
        t2.loc[z & (rng.random(len(t2)) < pr), "y1"] = 1.0
        ev.append((t2.y1 - t2.y0).mean() - (cc.y1 - cc.y0).mean()); eA.append(Z.Desain.ancova(t2, cc))
        ev0.append(g.tau.iloc[i]); eA0.append(g.tauA.iloc[i])
        refs.append(ref.tau.to_numpy()); refsA.append(ref.tauA.to_numpy())
    if not ok:
        continue
    lo, hi, _ = ci_fisher(np.mean(ev), outer_mean(refs)); loA, hiA, _ = ci_fisher(np.mean(eA), outer_mean(refsA))
    bern.append(dict(d_tau=np.mean(ev) - np.mean(ev0), d_tauA=np.mean(eA) - np.mean(eA0), cover=lo <= PLANT <= hi,
                     coverA=loA <= PLANT <= hiA, reject0=not (lo <= 0 <= hi), reject0A=not (loA <= 0 <= hiA),
                     wA=hiA - loA))
Bn = pd.DataFrame(bern)
log.info(f"[{WHICH}] D1 Bernoulli planting (+{100 * PLANT:.0f} pp, {len(Bn)} pseudo assignments): realised shift tau "
         f"{100 * Bn.d_tau.mean():.3f} pp, tau_A {100 * Bn.d_tauA.mean():.3f} pp; coverage tau {Bn.cover.mean():.3f}, tau_A "
         f"{Bn.coverA.mean():.3f}; rejection of zero tau {Bn.reject0.mean():.3f}, tau_A {Bn.reject0A.mean():.3f}; mean width "
         f"tau_A {100 * Bn.wA.mean():.2f} pp")
d1.update(bern_geser_tau_pp=100 * Bn.d_tau.mean(), bern_geser_tauA_pp=100 * Bn.d_tauA.mean(), bern_cakupan_tau=Bn.cover.mean(),
          bern_cakupan_tauA=Bn.coverA.mean(), bern_tolak_nol_tau=Bn.reject0.mean(), bern_tolak_nol_tauA=Bn.reject0A.mean())
pd.DataFrame([d1, d1b]).to_csv(Z.TAB / f"z_audit_02_cakupan_data_{WHICH}.csv", index=False)

# ── D2. calibrated parametric simulation of the whole procedure ───────────────────────────────────────────────
# Episode e, wave w: level gap g_ew (T minus C). Cell contrast c_ej = g_e,j+1 - g_ej. Eligible sets and actual
# positions as in the data. Scale per episode from the data: sd of the episode's cells.
jact = {ep: int(D.E.j_act[ep]) for ep in eps}
elig = {ep: by_ep[ep].j.to_numpy() for ep in eps}
sdc = {ep: float(np.std(np.r_[by_ep[ep].tau.to_numpy(), act.loc[ep, "tau"]], ddof=1)) for ep in eps}
NREP = 20000


def simulate(model: str, rng, effect: float = 0.0) -> dict:
    cov = dict(fisher=0, normal=0, cv3=0, unc=0); wid = dict(fisher=0.0, cv3=0.0)
    for _ in range(NREP):
        ev, refs = [], []
        for ep in eps:
            s = sdc[ep]
            if model == "iid_level":            # iid level gaps: contrasts MA(1), corr -0.5 between adjacent cells
                g = rng.normal(0, s / np.sqrt(2), 7); c = np.diff(g)
            elif model == "random_walk":        # contrasts iid
                c = rng.normal(0, s, 6)
            elif model == "ar1_level":          # level gap AR(1) rho 0.5
                g = np.empty(7); g[0] = rng.normal(0, 1)
                for w in range(1, 7):
                    g[w] = 0.5 * g[w - 1] + rng.normal(0, np.sqrt(0.75))
                c = np.diff(g) * s
            elif model == "t3":                 # heavy tails, iid levels
                g = rng.standard_t(3, 7) / np.sqrt(3) * s / np.sqrt(2); c = np.diff(g)
            elif model == "het_wave":           # one wave in seven has a level-gap outlier (variance x9), iid levels
                sc = np.ones(7); sc[rng.integers(7)] = 3.0
                g = rng.normal(0, 1, 7) * sc * s / np.sqrt(2) / np.sqrt((sc ** 2).mean()); c = np.diff(g)
            elif model == "common_wave":        # half of the level-gap variance is a wave shock common to all episodes
                c = None
            if model != "common_wave":
                ev.append(c[jact[ep]] + effect); refs.append(c[elig[ep]])
        if model == "common_wave":
            com = rng.normal(0, 1, 7)
            for ep in eps:
                s = sdc[ep]
                g = (np.sqrt(0.5) * com + np.sqrt(0.5) * rng.normal(0, 1, 7)) * s / np.sqrt(2); c = np.diff(g)
                ev.append(c[jact[ep]] + effect); refs.append(c[elig[ep]])
        ev = np.array(ev); est = ev.mean()
        dist = outer_mean(refs)
        lo, hi, _ = ci_fisher(est, dist)
        cov["fisher"] += lo <= effect <= hi; wid["fisher"] += hi - lo
        cov["normal"] += abs(est - effect) <= 1.959964 * dist.std(ddof=1)
        cov["unc"] += abs(est - effect) <= np.quantile(np.abs(dist), 0.95)
        l3, h3 = cv3_ci(ev)
        cov["cv3"] += l3 <= effect <= h3; wid["cv3"] += h3 - l3
    return dict(model=model, cakupan_fisher=cov["fisher"] / NREP, cakupan_normal=cov["normal"] / NREP,
                cakupan_tak_terpusat=cov["unc"] / NREP, cakupan_cv3_t6=cov["cv3"] / NREP,
                lebar_fisher_pp=100 * wid["fisher"] / NREP, lebar_cv3_pp=100 * wid["cv3"] / NREP)


rng = np.random.default_rng(SEED)
S2 = pd.DataFrame([simulate(m, rng) for m in ("iid_level", "random_walk", "ar1_level", "t3", "het_wave", "common_wave")])
S2.insert(0, "crosswalk", WHICH)
S2.to_csv(Z.TAB / f"z_audit_02_cakupan_simulasi_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] D2. parametric coverage (nominal 0.95; {NREP:,} replications; MC se about {np.sqrt(0.05 * 0.95 / NREP):.4f}); "
         f"episode scales (pp) {{{', '.join(f'{Z.MAIN_LABEL[e]}: {100 * s:.1f}' for e, s in sdc.items())}}}:\n"
         + S2.round(4).to_string(index=False))

# ── E. ANCOVA bracket ─────────────────────────────────────────────────────────────────────────────────────────
c2 = cells[cells.layak & cells.tau.notna()].copy()
c2["L1"] = c2.y1T - c2.y1C                  # post-wave level gap
c2["L0"] = c2.y0T - c2.y0C
c2["selisih_identitas"] = c2.tauA - c2.tauA_dekomp
E1 = c2[["label", "pra", "sesudah", "aktual", "tau", "tauA", "L0", "L1", "pT", "pC", "rho_C", "tauA_dekomp", "selisih_identitas"]]
E1.to_csv(Z.TAB / f"z_audit_02_ancova_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] E. ANCOVA cells: tauA = L1 - (pT - pC) rho_C; max |identity gap| {100 * c2.selisih_identitas.abs().max():.4f} pp "
         f"(non-zero only where a stratum is empty or shares are fractional)\n"
         + (E1.assign(**{k: 100 * E1[k] for k in ("tau", "tauA", "L0", "L1", "pT", "pC", "tauA_dekomp", "selisih_identitas")})
            .round(3).to_string(index=False)))
plc = c2[~c2.aktual]
g = plc.groupby("label")
summ = pd.DataFrame({"rata_tauA_plasebo": 100 * g.tauA.mean(), "rata_L1_plasebo": 100 * g.L1.mean(), "rata_L0_plasebo": 100 * g.L0.mean(),
                     "rata_rho_C": g.rho_C.mean(), "tauA_aktual": 100 * act.set_index("label").tauA,
                     "tau_aktual": 100 * act.set_index("label").tau})
summ["tauA_aktual_minus_plasebo"] = summ.tauA_aktual - summ.rata_tauA_plasebo
log.info(f"[{WHICH}] ANCOVA per episode (pp): placebo mean of tauA is close to the placebo mean post-wave level gap L1\n"
         + summ.round(3).to_string())
log.info(f"[{WHICH}] equal-weight means: placebo tauA {summ.rata_tauA_plasebo.mean():.3f}, placebo L1 {summ.rata_L1_plasebo.mean():.3f}, "
         f"rho_C {summ.rata_rho_C.mean():.3f}; (1 - rho) x mean L {(1 - summ.rata_rho_C.mean()) * summ.rata_L1_plasebo.mean():.3f}")
pre_only = plc[plc.j < plc.ep.map(D.E.j_act)].groupby("label").agg(tauA=("tauA", "mean"), L1=("L1", "mean"))
log.info(f"[{WHICH}] pre-quake cells only: mean tauA {100 * pre_only.tauA.mean():.3f} pp, mean L1 {100 * pre_only.L1.mean():.3f} pp over "
         f"{len(pre_only)} episodes")
a = act.set_index("label")
lo_b, hi_b = np.minimum(a.tau, a.tauA).mean(), np.maximum(a.tau, a.tauA).mean()
aa = a.assign(tauA_c=a.tauA - summ.rata_tauA_plasebo / 100, tau_c=a.tau - 100 * 0 - g.tau.mean())
log.info(f"[{WHICH}] bracket: mean tau {100 * a.tau.mean():.3f}, mean tauA {100 * a.tauA.mean():.3f}; per-episode ordering tau > tauA in "
         f"{int((a.tau > a.tauA).sum())}/{len(a)} episodes; mean of per-episode min {100 * lo_b:.3f}, of per-episode max {100 * hi_b:.3f}; "
         f"sign of (pT - pC) per episode {np.sign(a.pT - a.pC).astype(int).tolist()}; episode-centred (minus own placebo mean): "
         f"tau {100 * aa.tau_c.mean():.3f}, tauA {100 * aa.tauA_c.mean():.3f}")
log.info(f"[{WHICH}] strata sizes at the actual pair (T with Y_pre > 0): " + ", ".join(
    f"{l}: {int(round(r.pT * r.nT))}/{int(r.nT)}" for l, r in a.iterrows()))
log.info("done")
