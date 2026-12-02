"""
q61_kota_gelombang.py  (v2_fable; deviation D221, logged BEFORE this code; robustness for the 2021 COVID-19 census)
---------------------
Urban-by-wave effects. A 2011 unit is urban when at least half of its 2011 member villages are kelurahan (st_kel = 1 in
../4. cleandata/podes_desa_tambahan.parquet, wave 2011; verified 8,083 of 78,609 villages). Engine as in the hazard-class
check (D217). Specifications, v8 main sample and controls (SP2010-matched units, ln pop 2010 x wave by FWL), indices 10, 9:
  F2  unit + province x wave                       (gate: = q40)
  Ka  unit + province x wave + urban x wave        (main specification of this check)
  Kb  unit + province x urban x wave
Fixed effects by alternating projections; CR1 SE by district and subdistrict, t(G-1).
Also: share of exposure variance left relative to unit + wave effects without controls (q40 definition).
Output: 5. output/tables/q61/q61_{hasil,kelas,cek}.csv (aggregates only); 2. log/q61_kota_gelombang.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q61_kota_gelombang.py"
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
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
OUT = TAB / "q61"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q61_kota_gelombang")
log.info("# q61 started (D221)")
W5 = [2011, 2014, 2018, 2021, 2024]
IDX = ["MMI_SM", "PGA_SM"]
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q61_cek.csv", index=False)
    assert lolos, nama


def demean(A, groups, tol=1e-12, it=20000):
    """Alternating projections over a list of integer group codes (unit FE first)."""
    R = A.copy()
    ns = [np.bincount(g) for g in groups]
    for _ in range(it):
        prev = R.copy()
        for g, n in zip(groups, ns):
            R = R - np.vstack([np.bincount(g, R[:, j], minlength=len(n)) / n for j in range(R.shape[1])]).T[g]
        if np.abs(R - prev).max() < tol:
            break
    return R


def code(*cols):
    return np.unique(pd.Series(["|".join(map(str, t)) for t in zip(*cols)]), return_inverse=True)[1]


def cr1(x, e, cl):
    kk = np.unique(cl, return_inverse=True)[1]
    G_ = int(kk.max() + 1)
    sc = np.bincount(kk, x * e, minlength=G_)
    return float(np.sqrt((sc @ sc) / (x @ x) ** 2 * G_ / (G_ - 1))), G_


def kec_of(codes, kab):
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


# ── data (q48 setup) ─────────────────────────────────────────────────────────────────────────────────────────────
SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
CW = CW[CW.has_podes & (CW.wave == 2011)][["code", "unit11_id"]].copy()
CW["code"] = CW.code.astype(str).str.zfill(10)
UP = CW.merge(SP[["code", "pop_2010"]], on="code", how="left").groupby("unit11_id").agg(
    n=("code", "size"), m=("pop_2010", "count"), pop=("pop_2010", "sum"))
LENGKAP = set(UP.index[UP.n == UP.m])
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011"]).set_index("unit11_id")
KL_ = pd.read_parquet(ROOT / "4. cleandata/podes_desa_tambahan.parquet", columns=["code", "wave", "st_kel"])
KL_ = KL_[KL_.wave == 2011].assign(code=lambda d: d.code.astype(str).str.zfill(10))
HZ = CW.merge(KL_[["code", "st_kel"]], on="code", how="left")
log.info(f"2011 member villages: {len(HZ):,}; st_kel missing {int(HZ.st_kel.isna().sum()):,}; kelurahan {int((HZ.st_kel == 1).sum()):,}")
Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010 & (Q40.spek == 2)]

R, KL = [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates()
    units = units[units.isin(LENGKAP)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)].copy()
    h = HZ[HZ.unit11_id.isin(units)].dropna(subset=["st_kel"])
    cls = (h.groupby("unit11_id").st_kel.mean() >= 0.5).astype(int)
    cek(f"C0 {pop} every unit has an urban status", f"{int(cls.reindex(units).isna().sum())} missing of {len(units):,}", cls.reindex(units).notna().all())
    vc = cls.reindex(units).value_counts().sort_index()
    for c, n in vc.items():
        KL.append(dict(populasi=pop, kota=int(c), n_satuan=int(n)))
    log.info(f"{pop}: units by urban status (1 = majority kelurahan): {vc.to_dict()}")
    S = SAT.reindex(units).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    S["hz"] = cls.reindex(units)
    Q = Q.join(S[["prov", "kab", "kec", "hz"]], on="unit11_id")
    Q["prov"], Q["kab"] = Q.prov.astype(str), Q.kab.astype(str)
    Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    ui = np.unique(Q.unit11_id, return_inverse=True)[1]
    pw = code(Q.prov, Q.wave)
    hw = code(Q.hz, Q.wave)
    phw = code(Q.prov, Q.hz, Q.wave)
    ww = code(Q.wave)
    SPEC = {"F2": [ui, pw], "Ka": [ui, pw, hw], "Kb": [ui, phw]}
    Zc = np.column_stack([(Q.wave == w).to_numpy(float) * Q.lnpop.to_numpy(float) for w in W5[1:]])
    for k in IDX:
        sd = Q[f"G_{k}"].std(ddof=1)
        g = Q[f"G_{k}"].to_numpy(float) / sd
        A0 = demean(g[:, None], [ui, ww])                # reference as q40: unit + wave effects, no controls
        vref = float((A0 ** 2).sum())
        for sp, grp in SPEC.items():
            A = demean(np.column_stack([Q.y.to_numpy(float), g, Zc]), grp)
            P = np.linalg.lstsq(A[:, 2:], A[:, :2], rcond=None)[0]
            Rr = A[:, :2] - A[:, 2:] @ P
            y_, x_ = Rr[:, 0], Rr[:, 1]
            b = float(x_ @ y_ / (x_ @ x_))
            e = y_ - b * x_
            row = dict(populasi=pop, indeks=k, spek=sp, n_satuan=len(units), n_obs=len(Q), rata_y=float(Q.y.mean()), b=b,
                       pangsa_var_sisa=float(x_ @ x_) / vref, pct_rata=100 * b / float(Q.y.mean()))
            for nm in ("kab", "kec"):
                se, G_ = cr1(x_, e, Q[nm].to_numpy())
                t = stats.t.ppf(0.975, G_ - 1)
                row.update({f"se_{nm}": se, f"p_{nm}": float(2 * stats.t.sf(abs(b / se), G_ - 1)), f"G_{nm}": G_,
                            f"ci_lo_{nm}": b - t * se, f"ci_hi_{nm}": b + t * se})
            R.append(row)
            if sp == "F2":
                r40 = Q40[(Q40.populasi == pop) & (Q40.indeks == k)].iloc[0]
                cek(f"C1 {pop} {k} F2 = q40", f"{b:.8f} vs {r40.b:.8f}", abs(b - r40.b) < 1e-7 and abs(row["se_kab"] - r40.se_kab) < 1e-6
                    and abs(row["pangsa_var_sisa"] - r40.pangsa_var_sisa) < 1e-6)

D = pd.DataFrame(R)
D.to_csv(OUT / "q61_hasil.csv", index=False)
pd.DataFrame(KL).to_csv(OUT / "q61_kelas.csv", index=False)
with pd.option_context("display.width", 220):
    log.info("results:\n" + D[["populasi", "indeks", "spek", "b", "se_kab", "p_kab", "ci_lo_kab", "ci_hi_kab", "se_kec", "p_kec",
                               "pangsa_var_sisa", "pct_rata"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed\n# done (D221)")
