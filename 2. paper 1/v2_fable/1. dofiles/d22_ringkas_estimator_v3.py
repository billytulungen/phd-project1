"""
d22_ringkas_estimator_v3.py  (v2_fable; deviation D8, exploratory)
---------------------------
Collects the d21 runs (full sample + leave-one-earthquake-out replicates), harmonises coefficient names to one
event-time convention, computes CV3 standard errors over contributing replicates with t(E* - 1), checks the
algebraic equivalences between estimators, and applies the D4 reading rule (fixed before the run in
log_deviasi_v3.md, D8).

Event-time convention (all rows): l = t - G (0 = first wave that sees the >= VII shock); leads k = -2, -3 are
(Y_k - Y_-1) treated minus comparison, i.e. the standard event-study sign:
  TWFE ES / Sun-Abraham: F2, F3 (ref -1); dCdH Placebo_1, Placebo_2 (backward from F-1, same sign);
  csdid long2 Tm2, Tm3; LP-DiD pre2, pre3; stacked Rm2, Rm3.
  BJS pre1, pre2 use another reference (all earlier untreated periods) and are kept under their own label.
Input : 5. output/tables/d21/d21_<des>_<ep>.dta
Output: 5. output/tables/d22_estimator_lengkap_v3.csv (all horizons), d22_aturan_baca_v3.csv (l = 0, 1 cells),
        d22_diagnostik_v3.csv (TWFE weights, Bacon), d22_kesetaraan_v3.csv (equivalence checks),
        5. output/figures/d22_studi_peristiwa_estimator_v3.pdf; log 2. log/d22_ringkas_estimator_v3.log
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

# D8b: D8_SMP=krb summarises the KRB medium/high population runs (files with suffix _krb); default = all Indonesia
SMP = os.environ.get("D8_SMP", "all")
# D8c: D8_THR=6 summarises the runs with treatment = shaking >= VI (panel d10_panel_paparan_v3_vi, suffix _vi)
THR = os.environ.get("D8_THR", "7")
VSFX = "_vi" if THR == "6" else ""
SFX = ("_krb" if SMP == "krb" else "") + VSFX
PANEL = K.CLEAN / f"d10_panel_paparan_v3{VSFX}.dta"
log = K.get_log(f"d22_ringkas_estimator_v3{SFX}")
log.info(f"sample: {SMP}; treatment threshold MMI >= {THR}")
KRB = (pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").query("krb_sedang_tinggi == 1").uid
       if SMP == "krb" else None)


def in_smp(df: pd.DataFrame) -> pd.DataFrame:
    """restrict a d10 panel extract to the analysis population"""
    return df[df.uid.isin(KRB)] if KRB is not None else df
TOL = 1e-8          # replicate = full estimate -> earthquake does not contribute (Stata noise ~2e-9)
from d21c_daftar_episode import episodes  # noqa: E402
EPS = {d: episodes(d, SMP, THR) for d in ("fe", "ab")}   # defining episodes with treated units in the sample
log.info(f"replicates per design: { {d: len(v) for d, v in EPS.items()} }")
DIR = K.TAB / "d21"

frames = []
for des, eps in EPS.items():
    for e in [0] + eps:
        f = DIR / f"d21_{des}_{e}{SFX}.dta"
        assert f.exists(), f"missing run {f.name}"
        frames.append(pd.read_stata(f))
R = pd.concat(frames, ignore_index=True)
fail = R[R.koef.str.startswith("GAGAL")]
if len(fail):
    log.warning("failed estimator runs (reported, not hidden):\n" + fail[["desain", "epout", "est", "spek", "koef"]]
                .to_string(index=False))
R = R[~R.koef.str.startswith("GAGAL")].copy()


def horizon(est: str, k: str) -> str | None:
    """map an estimator's coefficient name to l=<h>, k=<-h>, statis, or a labelled non-comparable lead"""
    if k == "statis" or k == "ATT" or k.lower().startswith("av_tot"):
        return "statis"
    m = re.fullmatch(r"([A-Za-z_]+?)_?(\d+)", k)
    if not m:
        return None
    nm, h = m.group(1), int(m.group(2))
    if est in ("TWFE ES", "Sun-Abraham"):
        return f"l={h}" if nm == "L" else (f"k=-{h}" if nm == "F" else None)
    if est in ("ETWFE Wooldridge", "Gardner 2S"):
        return f"l={h}" if nm == "l" else None
    if est == "BJS":
        return f"l={h}" if nm == "tau" else (f"BJS pre{h}" if nm == "pre" else None)
    if est.startswith("CS"):
        return f"l={h}" if nm == "Tp" else (f"k=-{h}" if nm == "Tm" else None)
    if est == "dCdH":
        return f"l={h - 1}" if nm == "Effect" else (f"k=-{h + 1}" if nm == "Placebo" else None)
    if est == "LP-DiD":
        return f"l={h}" if nm == "tau" else (f"k=-{h}" if nm == "pre" and h >= 2 else None)
    if est == "Stacked WFH":
        return f"l={h}" if nm == "R" else (f"k=-{h}" if nm == "Rm" else None)
    return None


diag_est = ("TWFE bobot", "Bacon")
D = R[R.est.isin(diag_est)].copy()
R = R[~R.est.isin(diag_est)].copy()
R["horizon"] = [horizon(a, b) for a, b in zip(R.est, R.koef)]
unmapped = R[R.horizon.isna()][["est", "koef"]].drop_duplicates()
log.info("coefficients not mapped (not used):\n" + unmapped.to_string(index=False))
R = R[R.horizon.notna()]

# E* = earthquakes contributing >= 20 treated units observed at the first treated wave and the wave before (D4 rule)
Estar = {}
for d in ("fe", "ab"):
    U = in_smp(pd.read_stata(PANEL, columns=["uid", "t", f"y_{d}", f"G_{d}", f"ep_{d}"]))
    Yd = U.pivot(index="uid", columns="t", values=f"y_{d}")
    g = U.groupby("uid")[[f"G_{d}", f"ep_{d}"]].first()
    g = g[g[f"G_{d}"] > 1]
    ok = [np.isfinite(Yd.at[u, G]) and np.isfinite(Yd.at[u, G - 1]) for u, G in zip(g.index, g[f"G_{d}"])]
    cnt = g[ok][f"ep_{d}"].value_counts()
    Estar[d] = max(int((cnt >= 20).sum()), 2)
log.info(f"E*: {Estar}")

key = ["desain", "est", "spek", "horizon"]
full = R[R.epout == 0].drop_duplicates(key).set_index(key)
reps = R[R.epout > 0].pivot_table(index=key, columns="epout", values="b", aggfunc="first")
rows = []
for idx, f in full.iterrows():
    des = idx[0]
    v = reps.loc[idx].to_numpy(float) if idx in reps.index else np.array([])
    v = v[np.isfinite(v)]
    contrib = v[np.abs(v - f.b) > TOL]
    E = len(contrib)
    se = float(np.sqrt((E - 1) / E * ((contrib - contrib.mean()) ** 2).sum())) if E >= 2 else np.nan
    df = Estar[des] - 1
    tq = stats.t.ppf(0.975, df)
    rows.append(dict(zip(key, idx), b_pp=100 * f.b, se_klaster_pp=100 * f.se if np.isfinite(f.se) else np.nan,
                     se_cv3_pp=100 * se, ci_lo_cv3=100 * (f.b - tq * se), ci_hi_cv3=100 * (f.b + tq * se),
                     p_cv3=float(2 * stats.t.sf(abs(f.b / se), df)) if se > 0 else np.nan,
                     loo_min_pp=100 * contrib.min() if E else np.nan, loo_max_pp=100 * contrib.max() if E else np.nan,
                     tanda_stabil=bool(E > 0 and np.all(np.sign(contrib) == np.sign(f.b))),
                     E_kontribusi=E, E_star=Estar[des], N=f.N))
OUT = pd.DataFrame(rows)

# treated baseline (outcome at G - 1 among treated units)
L = in_smp(pd.read_stata(PANEL, columns=["uid", "t", "y_fe", "G_fe", "y_ab", "G_ab"]))
dasar = {d: 100 * L[(L[f"G_{d}"] > 1) & (L.t == L[f"G_{d}"] - 1)][f"y_{d}"].mean() for d in ("fe", "ab")}
OUT["dasar_T_pp"] = OUT.desain.map(dasar)
order_est = ["TWFE statis", "TWFE ES", "Sun-Abraham", "ETWFE Wooldridge", "Gardner 2S", "BJS", "CS notyet", "CS never",
             "dCdH", "Stacked WFH", "LP-DiD"]
OUT["urut"] = OUT.est.map({e: i for i, e in enumerate(order_est)})
OUT = OUT.sort_values(["desain", "spek", "urut", "horizon"]).drop(columns="urut")
OUT.to_csv(K.TAB / f"d22_estimator_lengkap_v3{SFX}.csv", index=False)

# ── equivalence checks (full sample) ─────────────────────────────────────────────────────────────────────────────
def gb(des, est, spek, hz):
    try:
        return float(full.loc[(des, est, spek, hz), "b"])
    except KeyError:
        return np.nan


chk = []
for des in ("fe", "ab"):
    for spek in ("N", "P"):
        for hz in ("l=0", "l=1", "l=2"):
            a, b_, c = gb(des, "BJS", spek, hz), gb(des, "Gardner 2S", spek, hz), gb(des, "ETWFE Wooldridge", spek, hz)
            chk.append(dict(desain=des, spek=spek, horizon=hz, uji="BJS = Gardner", a=a, b=b_, selisih=abs(a - b_)))
            chk.append(dict(desain=des, spek=spek, horizon=hz, uji="BJS vs ETWFE (sel g×t)", a=a, b=c, selisih=abs(a - c)))
            d1 = gb(des, "dCdH", spek, hz)
            if spek == "N":
                cs = gb(des, "CS notyet", spek, hz)
                chk.append(dict(desain=des, spek=spek, horizon=hz, uji="CS notyet = dCdH", a=cs, b=d1,
                                selisih=abs(cs - d1)))
            lp = gb(des, "LP-DiD", spek, hz)
            chk.append(dict(desain=des, spek=spek, horizon=hz, uji="LP-DiD rw vs dCdH", a=lp, b=d1,
                            selisih=abs(lp - d1)))
        for hz in ("k=-2", "k=-3"):
            d1 = gb(des, "dCdH", spek, hz)
            if spek == "N":
                cs = gb(des, "CS notyet", spek, hz)
                chk.append(dict(desain=des, spek=spek, horizon=hz, uji="CS notyet = dCdH", a=cs, b=d1,
                                selisih=abs(cs - d1)))
C = pd.DataFrame(chk)
C.to_csv(K.TAB / f"d22_kesetaraan_v3{SFX}.csv", index=False)
log.info("equivalence checks (absolute difference, outcome units):\n" + C.to_string(index=False))
# reproduction of D3 (d11) numbers
D3 = pd.read_csv(K.TAB / "d12_ringkasan_paparan_v3.csv")
for des, sp_old, sp in (("ab", "dCdH prov", "P"), ("ab", "dCdH nasional", "N"), ("fe", "dCdH prov", "P"),
                        ("fe", "dCdH nasional", "N")):
    if SMP != "all" or THR != "7":   # D3 was run on all Indonesia, threshold VII, only
        break
    old = D3[(D3.desain == des) & (D3.spek == sp_old) & (D3.horizon == "l=0")].b_pp.iloc[0]
    new = 100 * gb(des, "dCdH", sp, "l=0")
    log.info(f"reproduce D3 {des} {sp_old} l=0: D3 {old:.4f} vs D8 {new:.4f}")
    assert abs(old - new) < 1e-4, "D8 does not reproduce D3"

# ── reading rule (D4, fixed before the run) on l = 0, 1 ─────────────────────────────────────────────────────────
lead_of = {"TWFE statis": "TWFE ES", "ETWFE Wooldridge": "BJS", "Gardner 2S": "BJS"}
rr = []
for (des, est, spek), g in OUT.groupby(["desain", "est", "spek"]):
    src = lead_of.get(est, est)
    lk = ["BJS pre1", "BJS pre2"] if src == "BJS" else ["k=-2", "k=-3"]   # first = lead nearest the shock
    lk = [k for k in lk if (des, src, spek, k) in full.index and (des, src, spek, k) in reps.index]
    p_pre, se_l2, b_l2 = np.nan, np.nan, np.nan
    if lk:
        bvec = np.array([full.loc[(des, src, spek, k), "b"] for k in lk])
        Rm = pd.DataFrame({k: reps.loc[(des, src, spek, k)] for k in lk})
        for k in lk:
            Rm.loc[(Rm[k] - full.loc[(des, src, spek, k), "b"]).abs() <= TOL, k] = np.nan
        if len(lk) == 2 and len(Rm.dropna()) < 3:      # as in D4: too few joint replicates -> nearest lead only
            lk, bvec, Rm = lk[:1], bvec[:1], Rm[lk[:1]]
        Rm = Rm.dropna()
        if len(Rm) >= 3:
            dev = Rm.to_numpy(float) - Rm.to_numpy(float).mean(0)
            V = (len(Rm) - 1) / len(Rm) * dev.T @ dev
            W = float(bvec @ np.linalg.pinv(V) @ bvec)
            p_pre = float(1 - stats.f.cdf(W / len(lk), len(lk), Estar[des] - 1))
        r2 = OUT[(OUT.desain == des) & (OUT.est == src) & (OUT.spek == spek) & (OUT.horizon == lk[0])]
        se_l2, b_l2 = r2.se_cv3_pp.iloc[0], r2.b_pp.iloc[0]
    df = Estar[des] - 1
    mde = (stats.t.ppf(0.975, df) + stats.t.ppf(0.80, df)) * se_l2
    for hz in ("l=0", "l=1"):
        r = g[g.horizon == hz]
        if r.empty:
            continue
        r = r.iloc[0]
        rr.append(dict(desain=des, est=est, spek=spek, horizon=hz, efek_pp=r.b_pp, se_cv3_pp=r.se_cv3_pp,
                       ci_lo=r.ci_lo_cv3, ci_hi=r.ci_hi_cv3, p_efek=r.p_cv3, lead_dari=src, lead_dipakai="+".join(lk),
                       lead2_pp=b_l2, p_pratren=p_pre, mde_pratren_pp=mde, tanda_stabil=r.tanda_stabil,
                       loo_min_pp=r.loo_min_pp, loo_max_pp=r.loo_max_pp, E_kontribusi=r.E_kontribusi,
                       E_star=r.E_star))
RR = pd.DataFrame(rr)
pv = RR.p_efek.to_numpy(float)
fin = np.isfinite(pv)
m = int(fin.sum())
bh = np.full(len(pv), np.nan)
idx = np.where(fin)[0][np.argsort(pv[fin])]
adj = np.minimum.accumulate((pv[idx] * m / np.arange(1, m + 1))[::-1])[::-1]
bh[idx] = np.minimum(adj, 1)
RR["p_bh"] = bh
RR["lolos_i_pratren"] = RR.p_pratren > 0.10
RR["lolos_ii_daya"] = RR.mde_pratren_pp <= RR.efek_pp.abs()
RR["lolos_iii_bh"] = RR.p_bh < 0.10
RR["lolos_iv_tanda"] = RR.tanda_stabil
RR["bukti_kausal"] = RR[["lolos_i_pratren", "lolos_ii_daya", "lolos_iii_bh", "lolos_iv_tanda"]].all(1)
RR.to_csv(K.TAB / f"d22_aturan_baca_v3{SFX}.csv", index=False)

# diagnostics: TWFE weights as posted; Bacon rows come in (beta, weight) pairs per timing comparison -> summary by type
D = D[D.epout == 0].copy()
bac = []
for des, g in D[D.est == "Bacon"].groupby("desain", sort=False):
    g = g[g.koef != "dd_total"].reset_index(drop=True)
    for i in range(0, len(g), 2):
        tp = g.koef[i].rsplit("_", 1)[0]
        assert g.koef[i].endswith("_beta") and g.koef[i + 1] == f"{tp}_bobot"
        bac.append(dict(desain=des, jenis=tp, beta=g.b[i], bobot=g.b[i + 1]))
BAC = pd.DataFrame(bac)
BS = (BAC.assign(bw=BAC.beta * BAC.bobot).groupby(["desain", "jenis"])
      .agg(bobot=("bobot", "sum"), bw=("bw", "sum"), n_pasangan=("beta", "size")).reset_index())
BS["beta_rata_pp"] = 100 * BS.bw / BS.bobot
BS = BS.drop(columns="bw")
tot = D[(D.est == "Bacon") & (D.koef == "dd_total")][["desain", "b", "se"]]
for r in tot.itertuples():
    chk_tot = 100 * float((BAC[BAC.desain == r.desain].beta * BAC[BAC.desain == r.desain].bobot).sum())
    log.info(f"Bacon {r.desain}: TWFE on balanced panel {100 * r.b:.4f} pp; sum of weighted 2x2 = {chk_tot:.4f}")
DG = pd.concat([D[D.est == "TWFE bobot"][["desain", "est", "spek", "koef", "b"]],
                BS.assign(est="Bacon", spek="N").rename(columns={"jenis": "koef", "beta_rata_pp": "b"})],
               ignore_index=True)
DG.to_csv(K.TAB / f"d22_diagnostik_v3{SFX}.csv", index=False)

pd.set_option("display.width", 280)
pd.set_option("display.max_rows", 500)
show = OUT[OUT.horizon.isin(["statis", "k=-3", "k=-2", "l=0", "l=1", "l=2", "BJS pre1", "BJS pre2"])]
log.info("all estimators (pp; CV3 over earthquakes, t(E*-1)):\n" +
         show[["desain", "spek", "est", "horizon", "b_pp", "se_klaster_pp", "se_cv3_pp", "ci_lo_cv3", "ci_hi_cv3",
               "p_cv3", "loo_min_pp", "loo_max_pp", "E_kontribusi"]].round(3).to_string(index=False))
log.info("reading rule (l = 0, 1):\n" + RR[["desain", "spek", "est", "horizon", "efek_pp", "ci_lo", "ci_hi", "p_efek",
                                             "p_bh", "lead_dipakai", "p_pratren", "mde_pratren_pp", "tanda_stabil",
                                             "bukti_kausal"]].round(3).to_string(index=False))
log.info(f"cells {len(RR)}; p < 0.05: {(RR.p_efek < 0.05).sum()}; BH q < 0.10: {(RR.p_bh < 0.10).sum()}; "
         f"pre-trend p > 0.10: {RR.lolos_i_pratren.sum()}; MDE <= |effect|: {RR.lolos_ii_daya.sum()}; "
         f"sign stable: {RR.lolos_iv_tanda.sum()}; all four: {RR.bukti_kausal.sum()}")
log.info("diagnostics (TWFE weights: b in outcome units; Bacon: bobot = weight share, b = weighted mean pp):\n"
         + DG.round(5).to_string(index=False))

# ── figure: event study by estimator ─────────────────────────────────────────────────────────────────────────────
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ES = ["TWFE ES", "Sun-Abraham", "CS notyet", "dCdH", "Stacked WFH", "LP-DiD", "BJS"]
hz_x = {"k=-3": -3, "k=-2": -2, "l=0": 0, "l=1": 1, "l=2": 2}
fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharey=True)
cols = plt.get_cmap("tab10")
for i, des in enumerate(("fe", "ab")):
    for j, spek in enumerate(("N", "P")):
        ax = axes[i, j]
        ax.axhline(0, color="0.5", lw=0.8)
        ax.axvline(-0.5, color="0.7", lw=0.8, ls=":")
        ests = [e for e in ES if not (spek == "P" and e.startswith("CS"))]
        for n, e in enumerate(ests):
            s = OUT[(OUT.desain == des) & (OUT.spek == spek) & (OUT.est == e) & OUT.horizon.isin(hz_x)]
            if s.empty:
                continue
            x = s.horizon.map(hz_x).to_numpy(float) + (n - len(ests) / 2) * 0.09
            ax.errorbar(x, s.b_pp, yerr=[s.b_pp - s.ci_lo_cv3, s.ci_hi_cv3 - s.b_pp], fmt="o", ms=3.5, lw=0.9,
                        capsize=0, color=cols(n), label=e)
            if e in ("TWFE ES", "Sun-Abraham", "CS notyet", "dCdH", "Stacked WFH", "LP-DiD"):
                ax.plot([-1 + (n - len(ests) / 2) * 0.09], [0], "o", ms=3.5, mfc="white", color=cols(n))
        ax.set_title(f"{'Paparan pertama' if des == 'fe' else 'Menyerap'}, "
                     f"{'pembanding nasional' if spek == 'N' else 'provinsi × gelombang'}", fontsize=10)
        ax.set_xticks([-3, -2, -1, 0, 1, 2])
        ax.set_xlabel("gelombang relatif (0 = gelombang pertama yang melihat guncangan)", fontsize=8)
        ax.set_ylim(-14, 14)
        if j == 0:
            ax.set_ylabel("pp (selang 95% jackknife gempa)")
axes[0, 0].legend(fontsize=7, ncol=2, loc="lower left")
fig.tight_layout()
K.FIG.mkdir(parents=True, exist_ok=True)
fig.savefig(K.FIG / f"d22_studi_peristiwa_estimator_v3{SFX}.pdf")
log.info("# done")
