"""
d14_varian_pembanding_v3.py  (v2_fable, deviation D5, exploratory; variants logged before the run)
---------------------------
Comparison-group and control variants for the staggered / switching cells of d13 (FE, AB, NA x thresholds VI, VII,
VIII x horizons 0, 1), same dCdH estimator, leave-one-earthquake-out CV3 inference and reading rule as d13:
  C3 same kabupaten 2005                       C4 province x conflict status 2005
  C5 province x outcome at F-1 (0 vs > 0)      C6 ever-treated units only (not-yet-treated comparisons)
  C7 seismic footprint: units felt at MMI >= IV by an in-panel earthquake, province cells
  C8 province x high-hazard zone (KRB)         C9 province x coastal x urban (2005)
  C10 units within 50 km of any treated unit, province cells
BH (q = 0.10) is computed over the union of the d13 grid and these cells.
Output: 5. output/tables/d14_varian_v3.csv, d14_gabungan_v3.csv; log 2. log/d14_varian_pembanding_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
import d13_kisi_spesifikasi_v3 as G13  # noqa: E402  (data and exposure builder; its grid runs only as __main__)

log = K.get_log("d14_varian_pembanding_v3")
units, prov, Y0, W = G13.units, G13.prov, G13.Y0, G13.W
n = len(units)

# ── unit attributes for the cells ──────────────────────────────────────────────────────────────────────────
A = pd.read_parquet(K.CLEAN / "d01_satuan_atribut_v3.parquet").set_index("unit_id").reindex(units)
CW = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id"])
CW = CW[CW.unit_id.isin(units)].assign(kab=lambda d: d.code.astype(str).str[:4])
kab = (CW.sort_values("wave").groupby(["unit_id", "wave"]).kab.agg(lambda s: s.mode().iloc[0]).reset_index()
       .drop_duplicates("unit_id", keep="first").set_index("unit_id").kab.reindex(units))
assert kab.notna().all()
kab_c = pd.factorize(kab)[0]
P = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet", columns=["unit_id", "wave", "coastal", "urban"])
P05 = P[P.wave == 2005].set_index("unit_id").reindex(units)
c05 = np.where(np.isnan(Y0[:, 0]), 2, (Y0[:, 0] > 0).astype(int))            # 2 = not observed in 2005
krb = A.krb_high.fillna(-1).to_numpy()
coast = P05.coastal.fillna(-1).to_numpy()
urban = P05.urban.fillna(-1).to_numpy()
log.info(f"attributes: kabupaten {len(np.unique(kab_c))}; conflict 2005 counts {np.bincount(c05).tolist()}; "
         f"krb_high missing {int((krb == -1).sum())}; coastal missing {int((coast == -1).sum())}")


def combo(*arrs) -> np.ndarray:
    return pd.factorize(pd.Series(list(zip(*arrs))))[0]


SE_ = pd.read_parquet(K.CLEAN / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "mmi"])
EPI = pd.read_parquet(K.CLEAN / "c11_episode_CAS26.parquet", columns=["ep", "start"])
SE_ = SE_.merge(EPI, on="ep", how="left")
inp = SE_[(SE_.start > K.ENUM_START[2005]) & (SE_.start < K.ENUM_START[2024]) & (SE_.mmi >= 4.0)]
felt = pd.Index(units).isin(set(inp.unit_id))
log.info(f"units felt at MMI >= IV by an in-panel earthquake: {int(felt.sum())} of {n}")
xy = np.c_[A.lat.to_numpy() * 111.0, A.lon.to_numpy() * 111.0 * np.cos(np.deg2rad(A.lat.to_numpy()))]
has_xy = np.isfinite(xy).all(1)


def near_treated(ep_def: np.ndarray, km: float = 50.0) -> np.ndarray:
    tr = (ep_def > 0) & has_xy
    tree = cKDTree(xy[tr])
    d = np.full(n, np.inf)
    d[has_xy] = tree.query(xy[has_xy], k=1)[0]
    return d <= km


def variants(ep_def: np.ndarray, Y: np.ndarray):
    """yield (label, cell array, keep mask)"""
    yield "C3 kabupaten", kab_c, None
    yield "C4 provinsi x konflik 2005", combo(prov, c05), None
    yc = np.where(np.isnan(Y), -1, (Y > 0).astype(int))
    yield "C5 provinsi x luaran F-1", np.stack([combo(prov, yc[:, t]) for t in range(Y.shape[1])], 1), None
    yield "C6 hanya yang suatu saat diperlakukan", prov, ep_def > 0
    yield "C7 jejak gempa (MMI >= IV)", prov, felt | (ep_def > 0)
    yield "C8 provinsi x KRB tinggi", combo(prov, krb), None
    yield "C9 provinsi x pesisir x perkotaan", combo(prov, coast, urban), None
    yield "C10 dalam 50 km dari satuan diperlakukan", prov, near_treated(ep_def)


def ringkas(design, tn, comp, Y, D, cell, ep_def) -> list[dict]:
    full, reps, E_star, cnt = G13.jackknife(Y, D, cell, ep_def)
    return G13.ringkas_sel(full, reps, E_star, cnt, dict(kisi="pembanding", definisi=design, ambang=tn,
                                                         pembanding=comp, bobot="satuan"))


def main() -> None:
    rows = []
    for design in ("FE", "AB", "NA"):
        for tn, thr in G13.THRESHOLDS.items():
            Y, D, ep_def = G13.build(design, thr)
            for lab, cell, keep in variants(ep_def, Y):
                Yv = Y.copy()
                if keep is not None:
                    Yv[~keep] = np.nan                       # outside the variant's sample
                r = ringkas(design, tn, lab, Yv, D, cell, ep_def)
                rows += r
                log.info(f"{design} {tn} {lab}: l0 {r[0]['efek_pp']:.2f} [{r[0]['ci_lo']:.2f}; {r[0]['ci_hi']:.2f}] "
                         f"l1 {r[1]['efek_pp']:.2f}; plasebo1 {r[0]['plasebo1_pp']:.2f} p_pre {r[0]['p_pratren']:.2f}; "
                         f"N {r[0]['n_switcher']}; E* {r[0]['E_star']}")
    V = pd.DataFrame(rows)
    V.to_csv(K.TAB / "d14_varian_v3.csv", index=False)
    B = pd.read_csv(K.TAB / "d13_kisi_v3.csv", keep_default_na=False, na_values=[""])   # "NA" is a label
    Gm = pd.concat([B.drop(columns=[c for c in B.columns if c.startswith(("p_bh", "lolos_", "bukti_"))]), V],
                   ignore_index=True)
    pv = Gm.p_efek.to_numpy(); m = np.isfinite(pv).sum()
    order = np.argsort(np.where(np.isfinite(pv), pv, np.inf))
    adj = np.full(len(pv), np.nan)
    rk = pv[order][:m] * m / np.arange(1, m + 1)
    adj[order[:m]] = np.minimum(np.minimum.accumulate(rk[::-1])[::-1], 1)
    Gm["p_bh"] = adj
    Gm["lolos_i_pratren"] = Gm.p_pratren > 0.10
    Gm["lolos_ii_daya"] = Gm.mde_pratren_pp <= Gm.efek_pp.abs()
    Gm["lolos_iii_bh"] = Gm.p_bh < 0.10
    Gm["lolos_iv_tanda"] = Gm.tanda_stabil.astype(bool)
    Gm["bukti_kausal"] = Gm[["lolos_i_pratren", "lolos_ii_daya", "lolos_iii_bh", "lolos_iv_tanda"]].all(1)
    Gm.to_csv(K.TAB / "d14_gabungan_v3.csv", index=False)
    pd.set_option("display.width", 260)
    show = ["definisi", "ambang", "pembanding", "horizon", "efek_pp", "ci_lo", "ci_hi", "p_efek", "p_bh", "plasebo1_pp",
            "p_pratren", "mde_pratren_pp", "tanda_stabil", "E_star", "n_switcher"]
    log.info("cells with nominal p < 0.10:\n" + Gm[Gm.p_efek < 0.10][show].round(3).to_string(index=False))
    log.info(f"total cells {len(Gm)}; nominal p < 0.05: {(Gm.p_efek < 0.05).sum()} (expected by chance ~"
             f"{0.05 * m:.1f}); p < 0.10: {(Gm.p_efek < 0.10).sum()}; BH q < 0.10: {(Gm.p_bh < 0.10).sum()}; "
             f"pre-trend p > 0.10: {Gm.lolos_i_pratren.sum()}; pre-trend MDE <= |effect|: {Gm.lolos_ii_daya.sum()}; "
             f"all four: {Gm.bukti_kausal.sum()}")
    log.info("# done")


if __name__ == "__main__":
    main()
