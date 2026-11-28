"""
d29_studi_peristiwa_estimator_v3.py  (v2_fable; A1 main specification, display of D8c/D9 results)
-----------------------------------
Event studies of five estimators on the A1 main specification (KRB class 3-4, treatment = first wave seeing
MMI >= VI, comparison within province x wave, first-exposure design FE; AB written to the CSV as well):
  TWFE fully dynamic event study and Sun-Abraham IW : from d21 (Stata, reghdfe / eventstudyinteract), CV3 from d22
  BJS imputation                                    : effects l = 0..2 by hand (stage 1 unit + province x wave FE on
                                                      untreated obs; validated against did_imputation in d21) and
                                                      pre-trend coefficients pre1, pre2 from did_imputation (d21)
  Callaway-Sant'Anna                                : by hand within province (csdid has no province x wave option);
                                                      never-treated and not-yet-treated comparisons, long differences
                                                      from G-1 (long2); validated against csdid on the national
                                                      comparison (d21)
  dCdH                                              : d24 loop (validated against did_multiplegt_dyn), placebos 1-3
For CS, dCdH and BJS a second series drops province x cohort groups with fewer than 30 observed comparators
(overlap rule of A1/D9; only Sumatera Barat cohort 2011 is dropped). Inference: leave-one-earthquake-out jackknife,
t(E*-1), E* = 17 (as d22/d24).
Output: 5. output/tables/d29_studi_peristiwa_v3.csv, 5. output/figures/d29_studi_peristiwa_estimator_v3.pdf;
        log 2. log/d29_studi_peristiwa_estimator_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d21c_daftar_episode import episodes  # noqa: E402

log = K.get_log("d29_studi_peristiwa_estimator_v3")
TOL, MINC, ESTAR = 1e-8, 30, 17
DF = ESTAR - 1
TQ = stats.t.ppf(0.975, DF)
T = 7

L0 = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta")


def arrays(Lx: pd.DataFrame, d: str):
    uids = np.sort(Lx.uid.unique())
    w = lambda c: Lx.pivot(index="uid", columns="t", values=c).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)
    U1 = Lx[Lx.t == 1].set_index("uid").reindex(uids)
    return dict(Y=w(f"y_{d}"), D=w(f"d_{d}").astype(int), prov=U1.prov.to_numpy(int), ep=U1[f"ep_{d}"].to_numpy(),
                G=U1[f"G_{d}"].to_numpy(int))


def groups_excl(Y, D, cell, minc):
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T + 99)
    sw = (D1 == 0) & (F < T) & (F >= 1)
    ex = set()
    if minc > 0:
        for f in np.unique(F[sw]):
            ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1])
            for c in np.unique(cell[sw & (F == f) & ok]):
                if ((D1 == 0) & (F > f) & ok & (cell == c)).sum() < minc:
                    ex.add((int(c), int(f)))
    return F, sw, ex


def did_long(Y, D, cell, ctrl: str, minc=0, L_=3, P_=3):
    """dCdH DID_l (ctrl='notyet') or CS long2 with never-treated controls (ctrl='never'), within cell.
    Effect l (event time l-1): (Y_{F-1+l} - Y_{F-1}); placebo l (event time -1-l): (Y_{F-1-l} - Y_{F-1}).
    Switcher-weighted average over (cell, cohort) groups with at least one control."""
    F, sw, ex = groups_excl(Y, D, cell, minc)
    base0 = D[:, 0] == 0
    out = {}
    for kind, rng in (("E", range(1, L_ + 1)), ("P", range(1, P_ + 1))):
        for l in rng:
            num = den = 0.0
            for f in np.unique(F[sw]):
                a = f - 1
                b = f - 1 + l if kind == "E" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T or (ctrl == "notyet" and lim >= T):   # dCdH: placebo l needs effect l observable
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy)
                if kind == "P" and ctrl == "notyet":
                    ok &= np.isfinite(Y[:, lim])
                s_i = sw & (F == f) & ok
                c_i = base0 & ok & ((F > lim) if ctrl == "notyet" else (F > T))
                for c in np.unique(cell[s_i]):
                    if (int(c), int(f)) in ex:
                        continue
                    s, cc = s_i & (cell == c), c_i & (cell == c)
                    if cc.any():
                        num += s.sum() * (dy[s].mean() - dy[cc].mean())
                        den += s.sum()
            e = l - 1 if kind == "E" else -1 - l
            out[e] = num / den if den else np.nan
    return out


def bjs(Y, D, prov, G, minc=0, H=3):
    """BJS imputation with unit and province x wave FE; equal weights over treated obs at each horizon; treated obs
    whose province x wave effect is not identified from untreated obs are dropped (autosample)."""
    n = Y.shape[0]
    ii, tt = np.meshgrid(np.arange(n), np.arange(T), indexing="ij")
    pt = prov[:, None] * 10 + tt
    obs = np.isfinite(Y)
    unt = obs & (D == 0)
    df = pd.DataFrame({"i": ii[unt], "pt": pt[unt], "y": Y[unt]})
    a = np.zeros(n)
    lam = pd.Series(0.0, index=np.unique(df.pt))
    for it in range(2000):
        r = df.y - lam.reindex(df.pt).to_numpy()
        a_new = pd.Series(r).groupby(df.i.to_numpy()).mean()
        a = np.zeros(n)
        a[a_new.index.to_numpy()] = a_new.to_numpy()
        lam_new = (df.y - a[df.i]).groupby(df.pt).mean()
        if np.abs(lam_new - lam).max() < 1e-13:
            lam = lam_new
            break
        lam = lam_new
    _, _, ex = groups_excl(Y, D, prov, minc)
    out = {}
    tr = obs & (D == 1)
    for h in range(H):
        sel = tr & (tt - (G[:, None] - 1) == h)
        ptv = pt[sel]
        ok = np.isin(ptv, lam.index.to_numpy())
        keep = np.array([(int(p), int(g) - 1) not in ex for p, g in zip(prov[ii[sel]], G[ii[sel]])])
        y1 = Y[sel][ok & keep]
        y0 = a[ii[sel][ok & keep]] + lam.reindex(ptv[ok & keep]).to_numpy()
        out[h] = float((y1 - y0).mean()) if len(y1) else np.nan
    return out


def jackknife(fun, Lx, d):
    full = fun(Lx)
    reps = {e: fun(Lx[Lx[f"ep_{d}"] != e]) for e in episodes(d, "krb", "6")}
    R = pd.DataFrame(reps).T
    rows = []
    for k, b in full.items():
        v = R[k].to_numpy(float)
        v = v[np.isfinite(v)]
        c = v[np.abs(v - b) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
        rows.append(dict(e=k, b=100 * b, se=100 * se, lo=100 * (b - TQ * se), hi=100 * (b + TQ * se),
                         p=float(2 * stats.t.sf(abs(b / se), DF)) if se and se > 0 else np.nan, E=E))
    return pd.DataFrame(rows)


# ── validation ─────────────────────────────────────────────────────────────────────────────────────────────────
Lk = L0[L0.uid.isin(KRB.uid[KRB.krb_sedang_tinggi == 1])].copy()
for d in ("fe", "ab"):
    A = arrays(Lk, d)
    R = pd.read_stata(K.TAB / "d21" / f"d21_{d}_0_krb_vi.dta").groupby(["est", "spek", "koef"]).b.first()
    cs_n = did_long(A["Y"], A["D"], np.zeros(len(A["prov"]), int), "never")
    for e, kk in ((0, "Tp0"), (1, "Tp1"), (2, "Tp2"), (-2, "Tm2"), (-3, "Tm3"), (-4, "Tm4")):
        log.info(f"check {d} CS never N e={e}: hand {100 * cs_n[e]:.6f} vs csdid {100 * R[('CS never', 'N', kk)]:.6f}")
    dc = did_long(A["Y"], A["D"], A["prov"], "notyet")
    for e, kk in ((0, "Effect_1"), (1, "Effect_2"), (2, "Effect_3"), (-2, "Placebo_1"), (-3, "Placebo_2")):
        assert abs(dc[e] - R[("dCdH", "P", kk)]) < 1e-7, (d, e)
    bj = bjs(A["Y"], A["D"], A["prov"], A["G"])
    for h in range(3):
        log.info(f"check {d} BJS P l={h}: hand {100 * bj[h]:.6f} vs did_imputation {100 * R[('BJS', 'P', f'tau{h}')]:.6f}")
log.info("check: dCdH hand = did_multiplegt_dyn (P) to 1e-7")

# ── estimates ──────────────────────────────────────────────────────────────────────────────────────────────────
rows = []
for d in ("fe", "ab"):
    for minc, nm in ((0, "semua sel"), (MINC, "overlap >= 30")):
        for est, fun in (("dCdH", lambda X, m=minc, d=d: did_long(*[arrays(X, d)[k] for k in ("Y", "D", "prov")],
                                                                    "notyet", m)),
                         ("CS never", lambda X, m=minc, d=d: did_long(*[arrays(X, d)[k] for k in ("Y", "D", "prov")],
                                                                        "never", m)),
                         ("BJS", lambda X, m=minc, d=d: bjs(*[arrays(X, d)[k] for k in ("Y", "D", "prov", "G")], m))):
            J = jackknife(fun, Lk, d)
            rows.append(J.assign(desain=d, est=est, sel=nm, sumber="Python, CV3"))
            log.info(f"{d} {est} {nm}:\n" + J.round(3).to_string(index=False))
# TWFE ES, Sun-Abraham, BJS pre-trends: d21/d22 (Stata), CV3
S = pd.read_csv(K.TAB / "d22_estimator_lengkap_v3_krb_vi.csv")
S = S[(S.spek == "P") & S.est.isin(["TWFE ES", "Sun-Abraham", "BJS"])]
S = S[S.horizon.str.match(r"k=-[2-4]$|l=[0-2]$|BJS pre[12]$")]


def e_of(h: str) -> int:
    if h.startswith("BJS pre"):
        return -int(h[-1])
    return int(h.split("=")[1])


S = S.assign(e=S.horizon.map(e_of), b=S.b_pp, se=S.se_cv3_pp, lo=S.ci_lo_cv3, hi=S.ci_hi_cv3, p=S.p_cv3,
             E=S.E_kontribusi, sel="semua sel", sumber="Stata d21, CV3")
S.loc[S.est == "BJS", "est"] = np.where(S.loc[S.est == "BJS"].horizon.str.startswith("BJS pre"), "BJS pra", "BJS Stata")
OUT = pd.concat([pd.concat(rows), S[["desain", "est", "sel", "e", "b", "se", "lo", "hi", "p", "E", "sumber"]]],
                ignore_index=True)
OUT.to_csv(K.TAB / "d29_studi_peristiwa_v3.csv", index=False)

# ── figure (design FE) ────────────────────────────────────────────────────────────────────────────────────────
C1, C2 = "#3f6680", "#9cb8a0"
panels = [("TWFE studi peristiwa", [("TWFE ES", "semua sel", C1, "o", 0.0)]),
          ("Sun–Abraham", [("Sun-Abraham", "semua sel", C1, "o", 0.0)]),
          ("Borusyak–Jaravel–Spiess", [("BJS pra", "semua sel", "#8a8a8a", "D", 0.0),
                                         ("BJS", "semua sel", C1, "o", -0.1), ("BJS", "overlap >= 30", C2, "s", 0.1)]),
          ("Callaway–Sant'Anna (pembanding tidak pernah)", [("CS never", "semua sel", C1, "o", -0.1),
                                                              ("CS never", "overlap >= 30", C2, "s", 0.1)]),
          ("de Chaisemartin–D'Haultfœuille (= CS belum)", [("dCdH", "semua sel", C1, "o", -0.1),
                                                                  ("dCdH", "overlap >= 30", C2, "s", 0.1)])]
fig, axs = plt.subplots(2, 3, figsize=(11, 6.4), sharey=True)
F_ = OUT[OUT.desain == "fe"]
for ax, (title, series) in zip(axs.flat, panels):
    for est, sel, col, mk, dx in series:
        s = F_[(F_.est == est) & (F_.sel == sel) & F_.e.between(-4, 2)].sort_values("e")
        lab = {"semua sel": "semua sel", "overlap >= 30": "tanpa sel < 30 pembanding"}[sel]
        if est == "BJS pra":
            lab = "pra-tren BJS (patokan: periode lebih awal)"
        ax.errorbar(s.e + dx, s.b, yerr=[s.b - s.lo, s.hi - s.b], fmt=mk, color=col, ms=4, capsize=2, lw=1,
                    label=lab)
    if not title.startswith("Borusyak"):
        ax.scatter([-1], [0], color="black", s=10, zorder=5)
    ax.axhline(0, color="grey", lw=0.6)
    ax.axvline(-0.5, color="grey", lw=0.6, ls=":")
    ax.set_title(title, fontsize=9)
    ax.set_xticks(range(-4, 3))
    ax.set_xlim(-4.5, 2.5)
    ax.spines[["top", "right"]].set_visible(False)
    if len(series) > 1:
        ax.legend(frameon=False, fontsize=6.5, loc="upper left")
for ax in axs[:, 0]:
    ax.set_ylabel("Perkelahian massal (pp)")
for ax in axs[1, :2]:
    ax.set_xlabel("Gelombang relatif terhadap guncangan $\\geq$ VI")
axs[1, 2].axis("off")
axs[1, 2].text(0.0, 0.95, "KRB 3–4, guncangan MMI $\\geq$ VI, paparan pertama.\n"
               "Pembanding: satuan provinsi yang sama,\n"
               "gelombang yang sama.\n\n"
               "Selang 95%: jackknife buang-satu-gempa, t(16).\n"
               "Titik hitam: patokan e = $-$1.\n\n"
               "Sel < 30 pembanding = Sumatera Barat\n"
               "kohort 2011 (gempa 2009): 599 satuan\n"
               "terguncang, 11 pembanding.", va="top", fontsize=8, transform=axs[1, 2].transAxes)
fig.tight_layout()
out = K.FIG / "d29_studi_peristiwa_estimator_v3.pdf"
fig.savefig(out)
fig.savefig(out.with_suffix(".png"), dpi=150)
log.info(f"figure: {out}")
log.info("# done")
