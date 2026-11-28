"""
c09_dekomposisi_v1.py  (v2_fable, Stage C2; logged in log_deviasi_v2.md as descriptive)
----------------------------------------------------------------------------------------
Descriptive decomposition of the per-episode contrasts tau_e into their four group means (T pre, T post, C pre,
C post) under the PAP v2 sample (same-province C, mean-of-members outcome, 36-month contamination), and the
same under the v1 specification sample (all-footprint C, max-of-members outcome, v1 contamination days) as read
from c02_per_episode.csv. Purpose: explain the difference between tau (v2) and the v1 specification. No inference.

Input:  v2_fable/4. cleandata/c01_episode.parquet, c01_satuan_episode.parquet, c01_guncangan.parquet,
        c01_panel_satuan.parquet; v2_fable/5. output/tables/c02_per_episode.csv, c02_estimasi.csv
Output: v2_fable/5. output/tables/c09_dekomposisi_v1.csv; log v2_fable/2. log/c09_dekomposisi_v1.log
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
                    handlers=[logging.FileHandler(LOG / "c09_dekomposisi_v1.log", mode="w"),
                              logging.StreamHandler(sys.stdout)], force=True)
log = logging.getLogger("c09")
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM = {w: pd.Timestamp(d) for w, d in {2005: "2005-04-01", 2008: "2008-04-24", 2011: "2011-04-01", 2014: "2014-04-01",
                                        2018: "2018-05-01", 2021: "2021-06-01", 2024: "2024-05-02"}.items()}
WIN = {w: t - pd.DateOffset(months=12) for w, t in ENUM.items()}
LO36 = {w: WIN[w] - pd.DateOffset(months=36) for w in WAVES}


def main() -> None:
    EP = pd.read_parquet(CLEAN / "c01_episode.parquet")
    EP = EP[EP.utama].sort_values("ep")
    R = pd.read_parquet(CLEAN / "c01_satuan_episode.parquet", columns=["unit_id", "ep", "mmi", "adm1", "band", "samep"])
    SH = pd.read_parquet(CLEAN / "c01_guncangan.parquet")
    P = pd.read_parquet(CLEAN / "c01_panel_satuan.parquet", columns=["wave", "unit_id", "conf_any"])
    Y = P.pivot(index="unit_id", columns="wave", values="conf_any")
    PE = pd.read_csv(TAB / "c02_per_episode.csv").set_index("ep")
    rows = []
    for r in EP.itertuples():
        pre, post = WAVES[r.j_act], WAVES[r.j_act + 1]
        d = R[(R.ep == r.ep) & (R.adm1 != "ID31")].copy()
        bad = SH[(SH.ep != r.ep) & (SH.date >= LO36[pre]) & (SH.date <= ENUM[post])].unit_id.unique()
        d = d[~d.unit_id.isin(bad)]
        d["ypre"], d["ypost"] = d.unit_id.map(Y[pre]), d.unit_id.map(Y[post])
        d = d.dropna(subset=["ypre", "ypost"])
        T = d[d.band == "T"]; Cs = d[(d.band == "C") & d.samep]; Ca = d[d.band == "C"]
        rows.append(dict(ep=r.ep, label=r.label, pra=pre, sesudah=post, n_T=len(T), n_C_prov=len(Cs), n_C_jejak=len(Ca),
                         T_pra_pp=100 * T.ypre.mean(), T_sesudah_pp=100 * T.ypost.mean(),
                         C_prov_pra_pp=100 * Cs.ypre.mean(), C_prov_sesudah_pp=100 * Cs.ypost.mean(),
                         C_jejak_pra_pp=100 * Ca.ypre.mean(), C_jejak_sesudah_pp=100 * Ca.ypost.mean(),
                         tau_e_prov_pp=100 * ((T.ypost - T.ypre).mean() - (Cs.ypost - Cs.ypre).mean()),
                         tau_e_jejak_pp=100 * ((T.ypost - T.ypre).mean() - (Ca.ypost - Ca.ypre).mean()),
                         tau_e_c02_pp=PE.loc[r.ep, "tau_pp"], tau_v1_cw2_c02_pp=PE.loc[r.ep, "tau_v1_cw2_pp"]))
    X = pd.DataFrame(rows)
    pd.set_option("display.width", 300)
    log.info("decomposition of tau_e (PAP v2 sample; C_prov = same-province C, C_jejak = all-footprint C):\n"
             + X.round(3).to_string(index=False))
    assert np.allclose(X.tau_e_prov_pp, X.tau_e_c02_pp, atol=1e-6)
    E = pd.read_csv(TAB / "c02_estimasi.csv").set_index("estimand")
    log.info(f"equal-weight means: tau (same-province C) {X.tau_e_prov_pp.mean():.3f}; all-footprint C "
             f"{X.tau_e_jejak_pp.mean():.3f} (c02 R8_C_seluruh_jejak {E.loc['R8_C_seluruh_jejak', 'estimasi_pp']:.3f}); "
             f"v1 spec on the same 7 episodes {X.tau_v1_cw2_c02_pp.mean():.3f}; v1 spec 8 episodes "
             f"{E.loc['tau_v1_cw2', 'estimasi_pp']:.3f}; R7 max-of-members {E.loc['R7_maks_anggota', 'estimasi_pp']:.3f}")
    X.to_csv(TAB / "c09_dekomposisi_v1.csv", index=False)

    # v1 specification (PAP §5.4) recomputed independently: v1 episode set (8), all-footprint C, max-of-members
    # outcome, contamination window of 36 x 30 days, no DKI; gives the estimation N that c02 does not export
    EPv = pd.read_parquet(CLEAN / "c01_episode.parquet")
    EPv = EPv[EPv.v1_utama].sort_values("ep")
    Pm = pd.read_parquet(CLEAN / "c01_panel_satuan.parquet", columns=["wave", "unit_id", "conf_any_max"])
    Ym = Pm.pivot(index="unit_id", columns="wave", values="conf_any_max")
    rows = []
    for r in EPv.itertuples():
        pre, post = WAVES[r.j_act], WAVES[r.j_act + 1]
        d = R[(R.ep == r.ep) & (R.adm1 != "ID31")].copy()
        lo = WIN[pre] - pd.Timedelta(days=36 * 30)
        bad = SH[(SH.ep != r.ep) & (SH.date >= lo) & (SH.date <= ENUM[post])].unit_id.unique()
        d = d[~d.unit_id.isin(bad)]
        d["dY"] = d.unit_id.map(Ym[post]) - d.unit_id.map(Ym[pre])
        d = d.dropna(subset=["dY"])
        T = d[d.band == "T"]; C = d[d.band == "C"]
        rows.append(dict(ep=r.ep, label=r.label, n_T_v1=len(T), n_C_v1=len(C),
                         tau_v1_e_pp=100 * (T.dY.mean() - C.dY.mean()), tau_v1_c02_pp=PE.loc[r.ep, "tau_v1_cw2_pp"]))
    V = pd.DataFrame(rows)
    log.info("v1 specification per episode (independent vs c02):\n" + V.round(4).to_string(index=False))
    assert np.allclose(V.tau_v1_e_pp, V.tau_v1_c02_pp, atol=1e-6), "v1 spec per-episode mismatch"
    log.info(f"v1 spec: tau {V.tau_v1_e_pp.mean():.4f} pp (c02 {E.loc['tau_v1_cw2', 'estimasi_pp']:.4f}); "
             f"N T {int(V.n_T_v1.sum())}, N C {int(V.n_C_v1.sum())} over {len(V)} episodes")
    V.to_csv(TAB / "c09_v1_per_episode.csv", index=False)


if __name__ == "__main__":
    main()
