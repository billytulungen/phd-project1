"""
c08_cek_independen.py  (v2_fable, Stage C2)
-------------------------------------------
Independent recomputation of the PAP v2 main estimands from the c01 outputs ONLY (no import of c02, no use of the
keep_act flag): tau (eq. 2), tau^A (eq. 5), per-episode tau_e and tau_e^A, lead -2, and the stacked-file check
against the Stata boottest point estimate (c04). Dates are re-typed here from PAP v2 §3.2 rather than imported.

Input:  v2_fable/4. cleandata/c01_episode.parquet, c01_satuan_episode.parquet, c01_guncangan.parquet,
        c01_panel_satuan.parquet; v2_fable/5. output/tables/c02_estimasi.csv, c02_per_episode.csv, c04_boottest.csv
Output: v2_fable/5. output/tables/c08_cek_independen.csv; log v2_fable/2. log/c08_cek_independen.log
Exit code 1 if any comparison differs by 0.00005 pp or more (equality to 4 decimals in percentage points).
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CLEAN, TAB, LOG = V2 / "4. cleandata", V2 / "5. output/tables", V2 / "2. log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG / "c08_cek_independen.log", mode="w"),
                              logging.StreamHandler(sys.stdout)], force=True)
log = logging.getLogger("c08")

# PAP v2 §3.2, re-typed (first enumeration day; recall window = 12 months before)
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM = {2005: "2005-04-01", 2008: "2008-04-24", 2011: "2011-04-01", 2014: "2014-04-01", 2018: "2018-05-01",
        2021: "2021-06-01", 2024: "2024-05-02"}
ENUM = {w: pd.Timestamp(d) for w, d in ENUM.items()}
WIN = {w: t - pd.DateOffset(months=12) for w, t in ENUM.items()}
CONTAM_LO = {w: WIN[w] - pd.DateOffset(months=36) for w in WAVES}      # PAP §4 rule 6
MMI_T, MMI_C_LO, MMI_C_HI, MMI_CONTAM = 7.0, 4.0, 6.0, 6.0
DKI = "ID31"
TOL_PP = 0.00005       # equality to 4 decimals in percentage points


def main() -> None:
    EP = pd.read_parquet(CLEAN / "c01_episode.parquet")
    EP = EP[EP.utama].sort_values("ep").reset_index(drop=True)
    assert len(EP) == 7, len(EP)
    R = pd.read_parquet(CLEAN / "c01_satuan_episode.parquet",
                        columns=["unit_id", "ep", "mmi", "adm1", "band"])
    R = R[R.ep.isin(EP.ep)].copy()
    SH = pd.read_parquet(CLEAN / "c01_guncangan.parquet")          # unit x episode exposures >= VI, dated
    P = pd.read_parquet(CLEAN / "c01_panel_satuan.parquet", columns=["wave", "unit_id", "conf_any"])
    Y = P.pivot(index="unit_id", columns="wave", values="conf_any")
    rows = []
    stack = []
    for r in EP.itertuples():
        pre, post = WAVES[r.j_act], WAVES[r.j_act + 1]
        d = R[R.ep == r.ep].copy()
        d = d[d.adm1 != DKI]                                              # rule 5
        # same-province comparison: provinces holding >= 1 raw T unit (non-DKI) of this episode
        provT = set(d.loc[d.mmi >= MMI_T, "adm1"])
        # contamination (rule 6): any other episode's >= VI shock on the unit inside [WIN[pre]-36m, ENUM[post]]
        lo, hi = CONTAM_LO[pre], ENUM[post]
        bad = SH[(SH.ep != r.ep) & (SH.date >= lo) & (SH.date <= hi) & SH.unit_id.isin(d.unit_id)].unit_id.unique()
        d = d[~d.unit_id.isin(bad)]
        d["ypre"] = d.unit_id.map(Y[pre]); d["ypost"] = d.unit_id.map(Y[post])
        d["dY"] = d.ypost - d.ypre
        T = d[(d.mmi >= MMI_T)]
        C = d[(d.mmi >= MMI_C_LO) & (d.mmi < MMI_C_HI) & d.adm1.isin(provT)]
        Td, Cd = T.dropna(subset=["dY"]), C.dropna(subset=["dY"])
        tau_e = Td.dY.mean() - Cd.dY.mean()
        # ANCOVA bracket, eq. (5): post-level T-C within strata 1[Y_pre > 0], weights = T share per stratum
        Ta, Ca = Td.assign(s=(Td.ypre > 0).astype(int)), Cd.assign(s=(Cd.ypre > 0).astype(int))
        num = den = 0.0
        for s in (0, 1):
            ts, cs = Ta[Ta.s == s], Ca[Ca.s == s]
            if len(ts) and len(cs):
                num += len(ts) * (ts.ypost.mean() - cs.ypost.mean()); den += len(ts)
        tau_A_e = num / den if den else np.nan
        # lead -2: Y[pre-1] - Y[pre], single-wave contamination of the lead wave (other episodes only), no crossing
        lead2 = np.nan
        if r.j_act >= 1:
            wl = WAVES[r.j_act - 1]
            badl = SH[(SH.ep != r.ep) & (SH.date >= CONTAM_LO[wl]) & (SH.date <= ENUM[wl])].unit_id.unique()
            dl = d[~d.unit_id.isin(badl)].copy()
            dl["L"] = dl.unit_id.map(Y[wl]) - dl.ypre
            Tl = dl[(dl.mmi >= MMI_T)].L.dropna()
            Cl = dl[(dl.mmi >= MMI_C_LO) & (dl.mmi < MMI_C_HI) & dl.adm1.isin(provT)].L.dropna()
            lead2 = Tl.mean() - Cl.mean()
        base_T = Td.ypre.mean()
        rows.append(dict(ep=r.ep, label=r.label, pra=pre, sesudah=post, n_T=len(Td), n_C=len(Cd),
                         tau_e_pp=100 * tau_e, tau_A_e_pp=100 * tau_A_e, lead_m2_pp=100 * lead2,
                         dasar_T_pra_pp=100 * base_T))
        stack.append(pd.DataFrame({"ep": r.ep, "D": np.r_[np.ones(len(Td)), np.zeros(len(Cd))],
                                   "dY": np.r_[Td.dY.to_numpy(), Cd.dY.to_numpy()]}))
    X = pd.DataFrame(rows)
    tau = X.tau_e_pp.mean(); tau_A = X.tau_A_e_pp.mean(); lead2 = X.lead_m2_pp.mean()
    base = X.dasar_T_pra_pp.mean()
    log.info("independent per-episode contrasts:\n" + X.round(4).to_string(index=False))
    log.info(f"independent: tau = {tau:.4f} pp over {len(X)} episodes; tau_A = {tau_A:.4f} pp; "
             f"lead -2 = {lead2:.4f} pp over {X.lead_m2_pp.notna().sum()} episodes; T pre base {base:.4f} pp")

    # compare with c02 and c04
    E = pd.read_csv(TAB / "c02_estimasi.csv").set_index("estimand")
    PE = pd.read_csv(TAB / "c02_per_episode.csv").set_index("ep")
    B = pd.read_csv(TAB / "c04_boottest.csv")
    cmp = [("tau", tau, E.loc["tau", "estimasi_pp"]), ("tau_A", tau_A, E.loc["tau_A", "estimasi_pp"]),
           ("lead_m2", lead2, E.loc["lead_m2", "estimasi_pp"]), ("dasar_T_pra", base, E.loc["tau", "dasar_pra_pp"]),
           ("tau_stata_c04", tau, float(B.tau_pp.iloc[0]))]
    for r in X.itertuples():
        cmp.append((f"tau_e[{r.label}]", r.tau_e_pp, PE.loc[r.ep, "tau_pp"]))
        cmp.append((f"tau_A_e[{r.label}]", r.tau_A_e_pp, PE.loc[r.ep, "tau_A_pp"]))
        cmp.append((f"n_T[{r.label}]", r.n_T, PE.loc[r.ep, "n_T_bersih"]))
        cmp.append((f"n_C[{r.label}]", r.n_C, PE.loc[r.ep, "n_C_bersih"]))
    out = pd.DataFrame(cmp, columns=["besaran", "independen", "c02_c04"])
    out["selisih"] = out.independen - out.c02_c04
    out["sama_4_desimal"] = out.selisih.abs() < TOL_PP
    log.info("comparison (pp):\n" + out.round(6).to_string(index=False))
    out.to_csv(TAB / "c08_cek_independen.csv", index=False)
    # stacked weighted regression = equal-weight mean (c04 construction), closed form
    S = pd.concat(stack)
    nT = S[S.D == 1].groupby("ep").size(); nC = S[S.D == 0].groupby("ep").size()
    S["w"] = np.where(S.D == 1, 1 / (2 * S.ep.map(nT)), 1 / (2 * S.ep.map(nC)))
    # WLS with episode dummies: coefficient on D equals mean_e of (T mean - C mean) with these weights
    tau_wls = sum(((S[(S.ep == e) & (S.D == 1)].dY * S[(S.ep == e) & (S.D == 1)].w).sum()
                   - (S[(S.ep == e) & (S.D == 0)].dY * S[(S.ep == e) & (S.D == 0)].w).sum()) for e in nT.index) / len(nT) * 2
    log.info(f"closed-form weighted stack: {100 * tau_wls:.4f} pp vs independent tau {tau:.4f} pp")
    ok = bool(out.sama_4_desimal.all())
    log.info("ALL COMPARISONS EQUAL TO 4 DECIMALS (pp)" if ok else "MISMATCH FOUND")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
