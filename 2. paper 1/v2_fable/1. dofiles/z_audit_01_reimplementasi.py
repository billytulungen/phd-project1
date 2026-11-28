"""
z_audit_01_reimplementasi.py  (v2_fable, independent estimator audit, 13 Nov 2026)
---------------------------
Task 1 of the audit: episode set, T/C sets, strict mean-of-members outcome, tau_e, tau, tau^A, leads and the
exact RI distribution, rebuilt with z_audit_00_inti (no c0x/c11 import), compared with the pipeline to 4 decimals
(percentage points). Also prices the readings of ambiguous PAP wording (switches in z_audit_00_inti).

Input:  see z_audit_00_inti; pipeline tables c02_*{suf}.csv, C1_tabel_episode{suf}.csv, c02_ri_undian{suf}.parquet
Output: 5. output/tables/z_audit_01_banding_{CW}.csv, z_audit_01_sel_{CW}.csv, z_audit_01_varian_{CW}.csv,
        z_audit_01_lead_{CW}.csv; log 2. log/z_audit_01_reimplementasi.log
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import z_audit_00_inti as Z  # noqa: E402

log = Z.get_log("z_audit_01_reimplementasi")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 200)
TOL = 5e-5          # pp


def satu(which: str) -> None:
    D = Z.Desain(which, log)
    suf = Z.SRC[which]["suf"]
    # 1. episodes: event sets against the pipeline's episode file
    Epipe = pd.read_parquet((Z.NEW / "c11_episode_CAS26.parquet") if which == "CAS26" else (Z.OLD / "episode.parquet"))
    a = {tuple(sorted(x.split(";"))) for x in Epipe.events}
    b = set(D.E.events)
    log.info(f"[{which}] episode event sets: mine {len(b)}, pipeline {len(a)}, identical sets {len(a & b)}")
    mine2pipe = {ep: int(Epipe.ep[[tuple(sorted(x.split(';'))) == r.events for x in Epipe.events]].iloc[0])
                 for ep, r in D.E.iterrows() if r.events in a}
    U = D.utama()
    U["ep_pipe"] = U.ep.map(mine2pipe)
    main = U[U.utama]
    log.info(f"[{which}] main episodes under rules 1-6 (mine):\n" + main.to_string(index=False))
    C1 = pd.read_csv(Z.TAB / f"C1_tabel_episode{suf}.csv")
    C1m = C1[C1.utama].set_index("ep")
    cmp = []
    assert set(main.ep_pipe) == set(C1m.index), f"main episode set differs: {set(main.ep_pipe) ^ set(C1m.index)}"
    for r in main.itertuples():
        cmp += [(f"n_T_aturan[{r.ep_pipe}]", r.n_T, C1m.loc[r.ep_pipe, "n_T"]),
                (f"n_C_aturan[{r.ep_pipe}]", r.n_C, C1m.loc[r.ep_pipe, "n_C"])]
    # 2. cells: actual and placebo
    eps = main.ep.tolist()
    cells = D.sel_plasebo(eps)
    cells["ep_pipe"] = cells.ep.map(mine2pipe)
    cells["label"] = cells.ep_pipe.map(Z.MAIN_LABEL)
    act = cells[cells.aktual].set_index("ep_pipe")
    PE = pd.read_csv(Z.TAB / f"c02_per_episode{suf}.csv").set_index("ep")
    ES = pd.read_csv(Z.TAB / f"c02_estimasi{suf}.csv").set_index("estimand")
    for ep in act.index:
        cmp += [(f"n_T[{ep}]", act.loc[ep, "nT"], PE.loc[ep, "n_T_bersih"]), (f"n_C[{ep}]", act.loc[ep, "nC"], PE.loc[ep, "n_C_bersih"]),
                (f"tau_e[{ep}]", 100 * act.loc[ep, "tau"], PE.loc[ep, "tau_pp"]),
                (f"tauA_e[{ep}]", 100 * act.loc[ep, "tauA"], PE.loc[ep, "tau_A_pp"])]
    tau, tauA = act.tau.mean(), act.tauA.mean()
    cmp += [("tau", 100 * tau, ES.loc["tau", "estimasi_pp"]), ("tau_A", 100 * tauA, ES.loc["tau_A", "estimasi_pp"]),
            ("dasar_pra_T", 100 * act.y0T.mean(), ES.loc["tau", "dasar_pra_pp"])]
    # eligible placebo pairs
    PP = pd.read_csv(Z.TAB / f"c02_pasangan_plasebo{suf}.csv").set_index("ep")
    for ep, g in cells[~cells.aktual & cells.layak].groupby("ep_pipe"):
        mine = ",".join(f"{r.pra}-{r.sesudah}" for r in g.itertuples())
        cmp.append((f"pasangan_layak[{ep}]", mine, PP.loc[ep, "pasangan_plasebo"]))
    # 3. leads (pipeline reading)
    L = []
    for ep in eps:
        ja = int(D.E.j_act[ep])
        for k in (-2, -3, -4, -5):
            r = D.lead(ep, ja, k); r2 = D.lead(ep, ja, k, strict_between=True); r3 = D.lead(ep, ja, k, balanced_post=True)
            L.append(dict(ep_pipe=mine2pipe[ep], k=k, lead=r["lead"], nT=r["nT"], nC=r["nC"],
                          lead_ketat=r2["lead"], nT_ketat=r2["nT"], nC_ketat=r2["nC"],
                          lead_seimbang=r3["lead"], nT_seimbang=r3["nT"], nC_seimbang=r3["nC"]))
    L = pd.DataFrame(L)
    for r in L.itertuples():
        pv = PE.loc[r.ep_pipe, f"lead_m{-r.k}_pp"]
        if not (np.isnan(r.lead) and np.isnan(pv)):
            cmp.append((f"lead{r.k}[{r.ep_pipe}]", 100 * r.lead, pv))
    for k in (-2, -3, -4, -5):
        cmp.append((f"lead{k}_rata", 100 * L[L.k == k].lead.mean(), ES.loc[f"lead_m{-k}", "estimasi_pp"]))
    act6 = act[act.j >= 1]
    cmp.append(("tau_lead7", 100 * act6.tau.mean(), ES.loc["tau_lead7", "estimasi_pp"]))
    # 4. exact RI
    dist, n_el = Z.enumerate_ri(cells, "tau")
    distA, _ = Z.enumerate_ri(cells, "tauA")
    p, lo, hi, mu, sd, q = Z.fisher(tau, dist)
    pA, loA, hiA, muA, sdA, qA = Z.fisher(tauA, distA)
    Dr = pd.read_parquet(Z.NEW / f"c02_ri_undian{suf}.parquet", columns=["tau", "tau_A"])
    inset = np.isin(np.round(Dr.tau.to_numpy(), 10), np.round(dist, 10)).mean()
    insetA = np.isin(np.round(Dr.tau_A.to_numpy(), 10), np.round(distA, 10)).mean()
    log.info(f"[{which}] RI enumeration: eligible pairs per episode {n_el}, combinations {len(dist):,}, distinct tau values "
             f"{len(np.unique(np.round(dist, 10))):,}; share of the pipeline's 2,000 draws that are one of my enumerated "
             f"values: tau {inset:.4f}, tau_A {insetA:.4f}")
    log.info(f"[{which}] exact RI tau: mean {100 * mu:.4f} sd {100 * sd:.4f} p {p:.4f} CI [{100 * lo:.4f}; {100 * hi:.4f}] | pipeline draws: "
             f"mean {ES.loc['tau', 'rata_plasebo_pp']:.4f} sd {ES.loc['tau', 'sd_ri_pp']:.4f} p {ES.loc['tau', 'p_ri']:.4f} "
             f"CI [{ES.loc['tau', 'ci95_fisher_lo_pp']:.4f}; {ES.loc['tau', 'ci95_fisher_hi_pp']:.4f}]")
    log.info(f"[{which}] exact RI tau_A: mean {100 * muA:.4f} sd {100 * sdA:.4f} p {pA:.4f} CI [{100 * loA:.4f}; {100 * hiA:.4f}] | pipeline: "
             f"mean {ES.loc['tau_A', 'rata_plasebo_pp']:.4f} sd {ES.loc['tau_A', 'sd_ri_pp']:.4f} p {ES.loc['tau_A', 'p_ri']:.4f} "
             f"CI [{ES.loc['tau_A', 'ci95_fisher_lo_pp']:.4f}; {ES.loc['tau_A', 'ci95_fisher_hi_pp']:.4f}]")
    out = pd.DataFrame(cmp, columns=["besaran", "audit", "pipeline"])
    num = pd.to_numeric(out.audit, errors="coerce").notna() & pd.to_numeric(out.pipeline, errors="coerce").notna()
    out["selisih"] = np.where(num, pd.to_numeric(out.audit, errors="coerce") - pd.to_numeric(out.pipeline, errors="coerce"), np.nan)
    out["sama"] = np.where(num, out.selisih.abs() < TOL, out.audit.astype(str) == out.pipeline.astype(str))
    out.to_csv(Z.TAB / f"z_audit_01_banding_{which}.csv", index=False)
    log.info(f"[{which}] comparison with the pipeline (pp): {int(out.sama.sum())}/{len(out)} equal to 4 decimals\n"
             + out.to_string(index=False))
    cells.drop(columns=["ep"]).to_csv(Z.TAB / f"z_audit_01_sel_{which}.csv", index=False)
    L.to_csv(Z.TAB / f"z_audit_01_lead_{which}.csv", index=False)
    log.info(f"[{which}] cells (actual and placebo):\n" + (cells.assign(tau=100 * cells.tau, tauA=100 * cells.tauA)[
        ["label", "pra", "sesudah", "aktual", "layak", "nT_raw", "nC_raw", "nT", "nC", "tau", "tauA"]].round(3).to_string(index=False)))
    log.info(f"[{which}] leads: pipeline reading vs PAP section-7 wording (no shock between lead and pre) vs balanced on post\n"
             + L.assign(lead=100 * L.lead, lead_ketat=100 * L.lead_ketat, lead_seimbang=100 * L.lead_seimbang).round(3).to_string(index=False))
    log.info(f"[{which}] lead means (pp): " + "; ".join(
        f"k={k}: pipeline-reading {100 * L[L.k == k].lead.mean():.3f}, strict-between {100 * L[L.k == k].lead_ketat.mean():.3f}, "
        f"balanced-post {100 * L[L.k == k].lead_seimbang.mean():.3f}" for k in (-2, -3, -4, -5)))

    # 5. price of ambiguous wording and of each construction choice (tau, tau_A on actual pairs)
    def est(Y=None, **kw):
        c = pd.DataFrame([D.cell(ep, int(D.E.j_act[ep]), Y=Y, **kw) for ep in eps])
        return 100 * c.tau.mean(), 100 * c.tauA.mean(), int(c.nT.sum()), int(c.nC.sum()), (100 * c.tau).round(2).tolist()
    var = [("pipeline reading", est()),
           ("contamination dated by each member EVENT, not the episode main shock", est(shocks="event")),
           ("same-province flag from T units AFTER contamination", est(samep_after=True)),
           ("own-episode aftershocks... own quake never a contaminant (same as actual)", est(own_counts=False)),
           ("outcome: lenient mean (members that answered)", est(Y=D.Ylen)),
           ("outcome: max over members", est(Y=D.Ymax)),
           ("outcome: strict over ALL crosswalk rows (row without record/outcome -> unit missing)", est(Y=D.Ystrict_allrows)),
           ("contamination 24 months", est(months=24)), ("contamination 48 months", est(months=48))]
    Vv = pd.DataFrame([(n, *v) for n, v in var], columns=["varian", "tau_pp", "tauA_pp", "n_T", "n_C", "tau_e_pp"])
    Vv.to_csv(Z.TAB / f"z_audit_01_varian_{which}.csv", index=False)
    log.info(f"[{which}] readings and construction variants:\n" + Vv.round(4).to_string(index=False))
    # membership diagnostics for the strict rule
    multi = (D.nvil > 1)
    part = (D.nans < D.nvil) & (D.nans > 0)
    log.info(f"[{which}] unit-waves: multi-member {int(multi.sum().sum()):,}; partially answered (strict -> missing) "
             f"{int(part.sum().sum()):,} by wave {part.sum().to_dict()}; all-missing {int(((D.nans == 0) & D.nvil.notna()).sum().sum()):,}")
    d_all = (D.Ystrict.notna() & D.Ystrict_allrows.isna()).sum().to_dict()
    log.info(f"[{which}] unit-waves non-missing under the membership used but missing if every crosswalk row must answer: {d_all}")


for w in ("CAS26", "CW2"):
    satu(w)
log.info("done")
