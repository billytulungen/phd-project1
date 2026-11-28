"""
c11_cek_independen_cas26.py  (v2_fable, exploratory CAS26 robustness; log_deviasi_v2.md 13 Nov 04:36)
-----------------------------------------------------------------------------------------------------
Independent recomputation of tau (PAP v2 eq. 2) and the seven tau_e on the CAS26 partition with plain pandas.
Nothing is imported from c11_konfig/c11_sampel/c11_estimasi and no c01_*_CAS26 file is read: the unit panel is
rebuilt from the village items and the crosswalk, the unit x episode MMI from the unit x event file, and the
contamination rule from the event dates. Dates and thresholds are re-typed from PAP v2 (§2, §3.2, §4).

Input:  v2_fable/4. cleandata/A2_crosswalk_cas26.parquet, c11_mmi_satuan_gempa_CAS26.parquet,
        c11_units_titik_CAS26.parquet; 4. cleandata/podes_desa_gelombang.parquet, episode.parquet (event
        membership of episodes; c11_episode_cas26.log shows the CAS26 grouping is identical),
        mmi_gempa_ringkas.parquet (event times); v2_fable/5. output/tables/c02_estimasi_CAS26.csv,
        c02_per_episode_CAS26.csv
Output: v2_fable/5. output/tables/c11_cek_independen_CAS26.csv; log v2_fable/2. log/c11_cek_independen_cas26.log
Exit code 1 if any comparison differs by 0.00005 pp or more.
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

P1 = Path("/Users/billytulungen/PhD Project/2. paper 1")
V2 = P1 / "v2_fable"
OLD, CLEAN, TAB, LOG = P1 / "4. cleandata", V2 / "4. cleandata", V2 / "5. output/tables", V2 / "2. log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG / "c11_cek_independen_cas26.log", mode="w"),
                              logging.StreamHandler(sys.stdout)], force=True)
log = logging.getLogger("c11cek")

WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM = {2005: "2005-04-01", 2008: "2008-04-24", 2011: "2011-04-01", 2014: "2014-04-01", 2018: "2018-05-01",
        2021: "2021-06-01", 2024: "2024-05-02"}
ENUM = {w: pd.Timestamp(d) for w, d in ENUM.items()}
WIN = {w: t - pd.DateOffset(months=12) for w, t in ENUM.items()}
CONTAM_LO = {w: WIN[w] - pd.DateOffset(months=36) for w in WAVES}
MAIN = {64: (2005, 2008), 84: (2008, 2011), 121: (2014, 2018), 128: (2018, 2021), 129: (2018, 2021),
        148: (2021, 2024), 149: (2021, 2024)}                     # main episodes and their actual pairs
TOL_PP = 0.00005


def main() -> None:
    # 1. units in scope: any 2005 record in the unit; Papua rows need a 2005 record with data in the unit
    X = pd.read_parquet(CLEAN / "A2_crosswalk_cas26.parquet")
    has05 = X[X.wave == 2005].groupby("unit_id").has_podes.agg(["size", "sum"])
    X = X[X.unit_id.isin(has05.index)]
    papua_no_data = X.code.str[:2].ge("91") & X.unit_id.map(has05["sum"]).eq(0)
    X = X[~papua_no_data & X.has_podes]
    # 2. unit outcome: share of member villages reporting a mass fight, only when every member record answered
    V = pd.read_parquet(OLD / "podes_desa_gelombang.parquet", columns=["wave", "code", "conf_any"])
    M = X.merge(V, on=["wave", "code"], how="left")              # records without an outcome row stay missing
    log.info(f"member records {len(M):,}; without an outcome row {int(M.conf_any.isna().sum() - V.merge(X, on=['wave', 'code']).conf_any.isna().sum()):,}")
    g = M.groupby(["unit_id", "wave"]).conf_any
    Y = g.mean().where(g.count() == g.size()).unstack("wave")
    # 3. unit x episode MMI = max over the episode's events; shocks >= VI dated by the main shock (UTC date)
    E = pd.read_parquet(OLD / "episode.parquet", columns=["ep", "events", "main_event"])
    t = pd.read_parquet(OLD / "mmi_gempa_ringkas.parquet", columns=["event_id", "time_utc"]).set_index("event_id").time_utc
    E["date"] = pd.to_datetime(E.main_event.map(t), format="ISO8601").dt.tz_localize(None).dt.normalize()
    ev2ep = {x: r.ep for r in E.itertuples() for x in r.events.split(";")}
    A = pd.read_parquet(CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
    A["ep"] = A.event_id.map(ev2ep)
    UE = A.dropna(subset=["ep"]).groupby(["unit_id", "ep"]).mmi_mean.max().rename("mmi").reset_index()
    UE["ep"] = UE.ep.astype(int)
    SH = UE[UE.mmi >= 6.0].merge(E[["ep", "date"]], on="ep")
    G = pd.read_parquet(CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "adm1", "geo_src"])
    G = G[G.geo_src != "none"]
    rows = []
    for ep, (pre, post) in MAIN.items():
        d = UE[UE.ep == ep].merge(G, on="unit_id")
        d = d[d.adm1 != "ID31"]
        provT = set(d.loc[d.mmi >= 7.0, "adm1"])
        bad = SH[(SH.ep != ep) & (SH.date >= CONTAM_LO[pre]) & (SH.date <= ENUM[post])].unit_id.unique()
        d = d[~d.unit_id.isin(bad)]
        d["dY"] = d.unit_id.map(Y[post]) - d.unit_id.map(Y[pre])
        d = d.dropna(subset=["dY"])
        Tm = d[d.mmi >= 7.0]
        Cm = d[(d.mmi >= 4.0) & (d.mmi < 6.0) & d.adm1.isin(provT)]
        rows.append(dict(ep=ep, pra=pre, sesudah=post, n_T=len(Tm), n_C=len(Cm),
                         tau_e_pp=100 * (Tm.dY.mean() - Cm.dY.mean())))
    R = pd.DataFrame(rows)
    tau = R.tau_e_pp.mean()
    log.info("independent per-episode contrasts on CAS26:\n" + R.round(4).to_string(index=False))
    log.info(f"independent tau (CAS26) = {tau:.4f} pp over {len(R)} episodes")
    Es = pd.read_csv(TAB / "c02_estimasi_CAS26.csv").set_index("estimand")
    PE = pd.read_csv(TAB / "c02_per_episode_CAS26.csv").set_index("ep")
    cmp = [("tau", tau, Es.loc["tau", "estimasi_pp"])]
    for r in R.itertuples():
        cmp += [(f"tau_e[{r.ep}]", r.tau_e_pp, PE.loc[r.ep, "tau_pp"]), (f"n_T[{r.ep}]", r.n_T, PE.loc[r.ep, "n_T_bersih"]),
                (f"n_C[{r.ep}]", r.n_C, PE.loc[r.ep, "n_C_bersih"])]
    out = pd.DataFrame(cmp, columns=["besaran", "independen", "c11_estimasi"])
    out["selisih"] = out.independen - out.c11_estimasi
    out["sama_4_desimal"] = out.selisih.abs() < TOL_PP
    log.info("comparison (pp):\n" + out.round(6).to_string(index=False))
    out.to_csv(TAB / "c11_cek_independen_CAS26.csv", index=False)
    ok = bool(out.sama_4_desimal.all())
    log.info("ALL COMPARISONS EQUAL TO 4 DECIMALS (pp)" if ok else "MISMATCH FOUND")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
