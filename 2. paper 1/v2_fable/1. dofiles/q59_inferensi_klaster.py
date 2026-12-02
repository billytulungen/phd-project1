"""
q59_inferensi_klaster.py  (v2_fable; deviation D219, logged BEFORE this code; inference with few effective shocks)
------------------------
Main specification (SP2010-matched units of PU040 / PU025, unit + province x wave FE, ln pop 2010 x wave by FWL, stock per
SD; indices 10 and 9), district clusters:
  (a) CV3 jackknife: exact refit with each district dropped (FE re-estimated), V = (G-1)/G * sum (b_-g - mean)^2,
      p from t(G-1) (MacKinnon, Nielsen and Webb 2023);
  (b) cluster leverage: share of the residualized exposure sum of squares (sum x~^2) by district; largest share, number
      of districts that together hold 50 / 90 percent, the share from province 72; districts with any positive stock;
  (c) effective number of clusters G* = G / (1 + gamma), gamma = (1/G) sum (l_g - mean)^2 / mean^2 with l_g = x~_g'x~_g
      (Carter, Schnepel and Steigerwald 2017, within-cluster independence case).
Writes 3. temp/q59_panel_<pop>.dta for q59b_boottest.do (WCR-C and WCR-S). Unit ids are internal sequence numbers.
GATE: b and CR1 district SE = q40.
Output: 5. output/tables/q59/q59_{hasil,leverage,cek}.csv (aggregates only); 2. log/q59_inferensi_klaster.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q59_inferensi_klaster.py"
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
ROOT = V2.parent
CLEAN, TAB, TEMP = V2 / "4. cleandata", V2 / "5. output/tables", V2 / "3. temp"
OUT = TAB / "q59"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q59_inferensi_klaster")
log.info("# q59 started (D219)")
W5 = [2011, 2014, 2018, 2021, 2024]
IDX = ["MMI_SM", "PGA_SM"]
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q59_cek.csv", index=False)
    assert lolos, nama


def demean(A, groups, tol=1e-12, it=20000):
    R = A.copy()
    ns = [np.bincount(g) for g in groups]
    for _ in range(it):
        prev = R.copy()
        for g, n in zip(groups, ns):
            R = R - np.vstack([np.bincount(g, R[:, j], minlength=len(n)) / n for j in range(R.shape[1])]).T[g]
        if np.abs(R - prev).max() < tol:
            break
    return R


def fit(y, g, Zc, groups):
    """FWL slope and residualized x, y."""
    A = demean(np.column_stack([y, g, Zc]), groups)
    P = np.linalg.lstsq(A[:, 2:], A[:, :2], rcond=None)[0]
    Rr = A[:, :2] - A[:, 2:] @ P
    y_, x_ = Rr[:, 0], Rr[:, 1]
    return float(x_ @ y_ / (x_ @ x_)), x_, y_


def codes(*cols):
    return np.unique(pd.Series(["|".join(map(str, t)) for t in zip(*cols)]), return_inverse=True)[1]


def kec_of(cs, kab):
    k7 = pd.Series([str(c)[:7] for c in cs if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
CW = CW[CW.has_podes & (CW.wave == 2011)][["code", "unit11_id"]].copy()
CW["code"] = CW.code.astype(str).str.zfill(10)
UP = CW.merge(SP[["code", "pop_2010"]], on="code", how="left").groupby("unit11_id").agg(
    n=("code", "size"), m=("pop_2010", "count"), pop=("pop_2010", "sum"))
LENGKAP = set(UP.index[UP.n == UP.m])
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011"]).set_index("unit11_id")
Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010 & (Q40.spek == 2)]

R, LV = [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates()
    units = units[units.isin(LENGKAP)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)].sort_values(["unit11_id", "wave"]).reset_index(drop=True)
    S = SAT.reindex(units).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    Q = Q.join(S[["prov", "kab", "kec"]], on="unit11_id")
    Q["prov"], Q["kab"] = Q.prov.astype(str), Q.kab.astype(str)
    Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    Zc = np.column_stack([(Q.wave == w).to_numpy(float) * Q.lnpop.to_numpy(float) for w in W5[1:]])
    y = Q.y.to_numpy(float)
    kab = Q.kab.to_numpy()
    KABS = np.unique(kab)
    G_ = len(KABS)
    out = Q[["wave", "y", "lnpop"]].copy()
    out["uid"] = codes(Q.unit11_id) + 1
    out["pw"] = codes(Q.prov, Q.wave) + 1
    out["kabn"] = codes(Q.kab) + 1
    out["kecn"] = codes(Q.kec) + 1
    for k in IDX:
        g = Q[f"G_{k}"].to_numpy(float) / Q[f"G_{k}"].std(ddof=1)
        out[f"g_{k.split('_')[0].lower()}"] = g
        b, x_, y_ = fit(y, g, Zc, [codes(Q.unit11_id), codes(Q.prov, Q.wave)])
        e = y_ - b * x_
        kk = np.unique(kab, return_inverse=True)[1]
        sc = np.bincount(kk, x_ * e, minlength=G_)
        se1 = float(np.sqrt((sc @ sc) / (x_ @ x_) ** 2 * G_ / (G_ - 1)))
        r40 = Q40[(Q40.populasi == pop) & (Q40.indeks == k)].iloc[0]
        cek(f"C1 {pop} {k} b and CR1 district SE = q40", f"{b:.8f} vs {r40.b:.8f}; {se1:.6f} vs {r40.se_kab:.6f}",
            abs(b - r40.b) < 1e-7 and abs(se1 - r40.se_kab) < 1e-6)
        # (a) CV3 jackknife by district: exact refit
        bj = np.empty(G_)
        for j, c in enumerate(KABS):
            m = kab != c
            d = Q[m]
            bj[j] = fit(y[m], g[m], Zc[m], [codes(d.unit11_id), codes(d.prov, d.wave)])[0]
        se3 = float(np.sqrt((G_ - 1) / G_ * ((bj - bj.mean()) ** 2).sum()))
        t3 = b / se3
        # (b) leverage by district, (c) effective clusters
        lg = np.bincount(kk, x_ ** 2, minlength=G_)
        sh = np.sort(lg / lg.sum())[::-1]
        prov_of = pd.Series(Q.prov.to_numpy(), index=kab).groupby(level=0).first().reindex(KABS).to_numpy()
        gamma = float(((lg - lg.mean()) ** 2).mean() / lg.mean() ** 2)
        pos = Q.assign(gp=Q[f"G_{k}"] > 0).groupby("kab").gp.any()
        row = dict(populasi=pop, indeks=k, n_satuan=len(units), n_obs=len(Q), G_kab=G_, b=b, se_cr1=se1,
                   p_cr1=float(2 * stats.t.sf(abs(b / se1), G_ - 1)), se_cv3=se3, p_cv3=float(2 * stats.t.sf(abs(t3), G_ - 1)),
                   ci_lo_cv3=b - stats.t.ppf(0.975, G_ - 1) * se3, ci_hi_cv3=b + stats.t.ppf(0.975, G_ - 1) * se3,
                   b_jk_min=float(bj.min()), b_jk_max=float(bj.max()), kab_b_jk_max_shift=str(KABS[np.argmax(np.abs(bj - b))]),
                   lev_max=float(sh[0]), n_kab_lev50=int(np.searchsorted(np.cumsum(sh), 0.5) + 1),
                   n_kab_lev90=int(np.searchsorted(np.cumsum(sh), 0.9) + 1),
                   lev_prov72=float(lg[prov_of == "72"].sum() / lg.sum()), n_kab_prov72=int((prov_of == "72").sum()),
                   n_kab_stok_pos=int(pos.sum()), G_star=G_ / (1 + gamma))
        R.append(row)
        for c, l_ in zip(KABS, lg / lg.sum()):
            LV.append(dict(populasi=pop, indeks=k, prov=str(c)[:2], pangsa=float(l_)))   # province prefix only
    dta = TEMP / f"q59_panel_{pop}.dta"
    out.to_stata(dta, write_index=False)
    log.info(f"{pop}: {len(units):,} units, {G_} districts; wrote {dta.name}")

D = pd.DataFrame(R)
D.to_csv(OUT / "q59_hasil.csv", index=False)
L = pd.DataFrame(LV).groupby(["populasi", "indeks", "prov"]).pangsa.sum().reset_index()
L.to_csv(OUT / "q59_leverage.csv", index=False)
with pd.option_context("display.width", 260, "display.max_columns", 40):
    log.info("results:\n" + D.drop(columns=["kab_b_jk_max_shift"]).round(4).to_string(index=False))
    log.info("leverage by province (top 5 per cell):\n" + L.sort_values("pangsa", ascending=False).groupby(["populasi", "indeks"]).head(5)
             .round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed\n# done (D219)")
