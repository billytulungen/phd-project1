"""
q64c_twfe_satelit.py  (v2_fable; deviations D226/D226a, logged BEFORE this code)
--------------------
Village x year TWFE of granular satellite outcomes on the shaking stock (D226). No PODES outcome is used.
  y_vt = a_v + l_{prov,t} + b G_vt / SD(G) + e_vt ;  G = stock on 1 January of year t (q64a), SD over the full q64a
  village-year panel (fixed across outcomes). Indices [10] MMI_SM (main) and [9] PGA_SM.
  Inference: CR1 clustered by subdistrict (kec, 7-digit code) and by district (kab, 4-digit), t(G-1) p-values.
  Variants: full PU040 village sample; without province 72; lead placebo adds F_vt / SD(G) (shaking from quakes
  dated 1 Jan t+1 .. 31 Dec t+2), years t <= 2022 so that F is complete under the 1990-2024 catalogue.
Outcomes (D226/D226a):
  ob_lcnt  asinh(building count), 2016-2023      ob_hgt  count-weighted mean building height (m), 2016-2023
  glc_imp / glc_crop / glc_for  class share (%), 2012-2022
  gfc_loss tree-cover loss in year t (% of land), 2012-2025
  vnl_lrad asinh(mean radiance), 2013-2021
Coverage rule (set BEFORE estimation): a village-year is missing when its valid-pixel measure is below 90% of that
  village's maximum over years (ob: 10 m valid pixels; glc, vnl: valid share); villages never covered are dropped.
Input : Google Drive (local sync) My Drive/paper1_satelit_d226/q64b_*.csv; 4. cleandata/q64a_*.parquet
Output: 5. output/tables/q64/q64c_twfe.csv, q64c_cek.csv; 4. cleandata/q64c_panel_satelit.parquet (restricted);
        2. log/q64c_twfe_satelit.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q64c_twfe_satelit.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, OUT = V2 / "4. cleandata", V2 / "5. output/tables/q64"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q64c_twfe_satelit")
log.info("# q64c started (D226/D226a)")
DRIVE = sorted(Path.home().glob("Library/CloudStorage/GoogleDrive-*/My Drive/paper1_satelit_d226"))
assert DRIVE, "Drive folder paper1_satelit_d226 not synced"
DRIVE = DRIVE[0]
COVER = 0.90
DOMINANT = "72"
LEAD_MAX_YEAR = 2022
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q64c_cek.csv", index=False)
    assert lolos, nama


def demean(A, groups, tol=1e-10, it=20000):
    """Alternating projections over a list of integer group codes (as q58)."""
    R = A.copy()
    ns = [np.bincount(g) for g in groups]
    for _ in range(it):
        prev = R.copy()
        for g, n in zip(groups, ns):
            R = R - np.vstack([np.bincount(g, R[:, j], minlength=len(n)) / n for j in range(R.shape[1])]).T[g]
        if np.abs(R - prev).max() < tol:
            break
    return R


def cr1(X, e, cl):
    """CR1 covariance for demeaned regressors X (n x k)."""
    kk = np.unique(cl, return_inverse=True)[1]
    G_ = int(kk.max() + 1)
    S = np.vstack([np.bincount(kk, X[:, j] * e, minlength=G_) for j in range(X.shape[1])]).T
    B = np.linalg.inv(X.T @ X)
    n, k = X.shape
    adj = G_ / (G_ - 1)
    return B @ (S.T @ S) @ B * adj, G_


def read_product(p: str) -> pd.DataFrame:
    """Concatenate the Drive CSV chunks of one product, wide -> long (rid, year, variable columns)."""
    fs = sorted(DRIVE.glob(f"q64b_{p}_k*.csv"))
    cek(f"D0 {p} chunks on Drive", len(fs), len(fs) == 6)
    W = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
    cek(f"D1 {p} one row per polygon", f"{len(W):,} rows, {W.rid.nunique():,} rid", W.rid.is_unique and len(W) == 7188)
    L = W.melt(id_vars="rid")
    sp = L.variable.str.rsplit("_", n=1, expand=True)
    L["var"], L["year"] = sp[0], pd.to_numeric(sp[1], errors="coerce")
    tinv = L[L.year.isna()].pivot(index="rid", columns="variable", values="value")   # time-invariant bands
    L = L.dropna(subset=["year"]).astype({"year": int}).pivot_table(index=["rid", "year"], columns="var",
                                                                       values="value").reset_index()
    if len(tinv):
        L = L.merge(tinv.reset_index(), on="rid", how="left")
    return L


# ── outcomes ────────────────────────────────────────────────────────────────────────────────────────────────────
ob = read_product("ob")
ob["mx"] = ob.groupby("rid").ob_n.transform("max")
ok = (ob.ob_n >= COVER * ob.mx) & (ob.mx > 0)
ob["ob_lcnt"] = np.where(ok, np.arcsinh(ob.ob_cnt), np.nan)
ob["ob_hgt"] = np.where(ok & (ob.ob_cnt > 0), ob.ob_hcnt / ob.ob_cnt.where(ob.ob_cnt > 0), np.nan)
log.info(f"ob: village-years {len(ob):,}; covered {ok.mean():.3f}; villages never covered {(ob.groupby('rid').mx.max() == 0).sum():,}")

glc = read_product("glc")
glc["mx"] = glc.groupby("rid").glc_n.transform("max")
ok = (glc.glc_n >= COVER * glc.mx) & (glc.mx > 0)
for v in ("imp", "crop", "for"):
    glc[f"glc_{v}"] = glc[f"glc_{v}"].where(ok)
log.info(f"glc: village-years {len(glc):,}; covered {ok.mean():.3f}")

gfc = read_product("gfc")
okg = gfc.gfc_n > 0
gfc["gfc_loss"] = gfc.gfc_loss.where(okg)
log.info(f"gfc: village-years {len(gfc):,}; with land {okg.mean():.3f}")

vnl = read_product("vnl")
vnl["mx"] = vnl.groupby("rid").vnl_n.transform("max")
ok = (vnl.vnl_n >= COVER * vnl.mx) & (vnl.mx > 0)
vnl["vnl_lrad"] = np.where(ok, np.arcsinh(vnl.vnl_rad), np.nan)
log.info(f"vnl: village-years {len(vnl):,}; covered {ok.mean():.3f}")

Y = {"ob_lcnt": ob, "ob_hgt": ob, "glc_imp": glc, "glc_crop": glc, "glc_for": glc, "gfc_loss": gfc, "vnl_lrad": vnl}

# ── exposure ────────────────────────────────────────────────────────────────────────────────────────────────────
E = pd.read_parquet(CLEAN / "q64a_stok_desa_tahun.parquet")
SD = {k: float(E[f"G_{k}"].std()) for k in ("MMI_SM", "PGA_SM")}
log.info(f"SD(G) over the q64a panel: {SD}")
P = E[["rid", "year", "prov", "kab", "kec"] + [c for c in E.columns if c.startswith(("G_", "F_"))]]
for k, d in [("ob", ob), ("glc", glc), ("gfc", gfc), ("vnl", vnl)]:
    cols = [c for c in Y if c.startswith(k)]
    P = P.merge(d[["rid", "year"] + cols], on=["rid", "year"], how="left")
cek("E0 every exported rid is in the exposure panel", f"{P.rid.nunique():,}", P.rid.nunique() == 7188)
P.to_parquet(CLEAN / "q64c_panel_satelit.parquet", index=False, compression="zstd")

# ── estimation ──────────────────────────────────────────────────────────────────────────────────────────────────
R = []
for yv in Y:
    for k in ("MMI_SM", "PGA_SM"):
        for samp in ("all", "no72"):
            for lead in (False, True):
                D = P.dropna(subset=[yv]).copy()
                if samp == "no72":
                    D = D[D.prov != DOMINANT]
                if lead:
                    D = D[D.year <= LEAD_MAX_YEAR]
                D = D[D.groupby("rid").year.transform("size") > 1]         # singletons carry no within variation
                xs = [f"G_{k}"] + ([f"F_{k}"] if lead else [])
                A = np.column_stack([D[yv].to_numpy(float)] + [D[x].to_numpy(float) / SD[k] for x in xs])
                vi = np.unique(D.rid, return_inverse=True)[1]
                pt = np.unique(D.prov + "|" + D.year.astype(str), return_inverse=True)[1]
                Rr = demean(A, [vi, pt])
                yd, X = Rr[:, 0], Rr[:, 1:]
                b = np.linalg.lstsq(X, yd, rcond=None)[0]
                e = yd - X @ b
                row = dict(y=yv, idx=k, sampel=samp, lead=lead, N=len(D), n_desa=D.rid.nunique(),
                           tahun=f"{D.year.min()}-{D.year.max()}", mean_y=float(D[yv].mean()), sd_y=float(D[yv].std()),
                           b=float(b[0]), var_share=float((X[:, 0] ** 2).sum() / ((A[:, 1] - A[:, 1].mean()) ** 2).sum()))
                for cn, cl in (("kec", D.kec.to_numpy()), ("kab", D.kab.to_numpy())):
                    V, G_ = cr1(X, e, cl)
                    se = np.sqrt(np.diag(V))
                    row[f"se_{cn}"], row[f"G_{cn}"] = float(se[0]), G_
                    row[f"p_{cn}"] = float(2 * stats.t.sf(abs(b[0] / se[0]), G_ - 1))
                    if lead:
                        row["theta"], row[f"se_theta_{cn}"] = float(b[1]), float(se[1])
                        row[f"p_theta_{cn}"] = float(2 * stats.t.sf(abs(b[1] / se[1]), G_ - 1))
                R.append(row)
                log.info(f"{yv:9s} {k} {samp:4s} lead={int(lead)}: b {b[0]: .4f} (kec {row['se_kec']:.4f}, kab "
                         f"{row['se_kab']:.4f}; p_kab {row['p_kab']:.3f}) mean {row['mean_y']:.3f} N {len(D):,} "
                         f"desa {row['n_desa']:,} kab {row['G_kab']}"
                         + (f"; theta {row['theta']: .4f} p_kab {row['p_theta_kab']:.3f}" if lead else ""))
pd.DataFrame(R).to_csv(OUT / "q64c_twfe.csv", index=False)
log.info(f"output q64c_twfe.csv ({len(R)} rows)")
log.info("# done (D226)")
