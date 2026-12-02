"""
q62_waktu_paruh.py  (v2_fable; deviation D222, logged BEFORE this code; robustness)
------------------
Half-life sensitivity of the main estimate. The q50a front (q31 matching, stock function, GATE: 72-month PODES-date unit
stocks = q17) is executed verbatim; unit stocks at the PODES enumeration dates are then rebuilt with half-lives of 36 and
144 months (same w_gmpe function, only the half-life argument changes; 6.0 years = the main 72 months).
Main specification (as q40/q58): SP2010-matched units of PU040 / PU025, unit + province x wave FE, ln pop 2010 x wave by
FWL, stock per SD of its own estimation panel; CR1 SE by district and subdistrict, t(G-1). Indices 10 and 9.
GATE: half-life 72 months reproduces q40 b and district SE exactly.
Output: 5. output/tables/q62/q62_{hasil,cek}.csv (aggregates only); 2. log/q62_waktu_paruh.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q62_waktu_paruh.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

V2 = HERE.parent
ROOT = V2.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
OUT = TAB / "q62"
OUT.mkdir(parents=True, exist_ok=True)

src = (HERE / "q50a_stok_susenas.py").read_text()
body = src[src.index("import sys"):src.index("# ── Susenas reference dates")]
body = body.replace('K.get_log("q50a_stok_susenas")', 'K.get_log("q62_waktu_paruh")').replace(
    'log.info("# q50a started (D186)")', 'log.info("# q62 started (D222); q50a front follows")')
ns = {"__name__": "q50a_front", "__file__": str(HERE / "q50a_stok_susenas.py")}
exec(compile(body, "q50a_front", "exec"), ns)
log, ME, tq, unit_stocks, U = ns["log"], ns["ME"], ns["tq"], ns["unit_stocks"], ns["U"]
log.info("q17 gate of the q50a front passed (CHECK G0 lines above)")

W5 = [2011, 2014, 2018, 2021, 2024]
IDX = ["MMI_SM", "PGA_SM"]
HL = {36: 3.0, 72: 6.0, 144: 12.0}               # months -> years argument of w_gmpe
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q62_cek.csv", index=False)
    assert lolos, nama


def demean(A, groups, tol=1e-12, it=20000):
    R = A.copy()
    ns_ = [np.bincount(g) for g in groups]
    for _ in range(it):
        prev = R.copy()
        for g, n in zip(groups, ns_):
            R = R - np.vstack([np.bincount(g, R[:, j], minlength=len(n)) / n for j in range(R.shape[1])]).T[g]
        if np.abs(R - prev).max() < tol:
            break
    return R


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


# ── unit stocks at the PODES dates for each half-life ───────────────────────────────────────────────────────────
STK = {}
for m, y in HL.items():
    G = unit_stocks(ME["w_gmpe"](tq, y))
    for k in IDX:
        L = G[k].copy()
        L.columns = U.WAVES
        STK[(m, k)] = L[W5].stack().rename("G").reset_index().rename(columns={"level_1": "wave"})
    log.info(f"half-life {m} months: stocks built")

# ── sample and controls (q58 setup) ─────────────────────────────────────────────────────────────────────────────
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

R = []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates()
    units = units[units.isin(LENGKAP)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)].copy()
    S = SAT.reindex(units).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    Q = Q.join(S[["prov", "kab", "kec"]], on="unit11_id")
    Q["prov"], Q["kab"] = Q.prov.astype(str), Q.kab.astype(str)
    Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    ui = np.unique(Q.unit11_id, return_inverse=True)[1]
    pw = np.unique(Q.prov + "|" + Q.wave.astype(str), return_inverse=True)[1]
    Zc = np.column_stack([(Q.wave == w).to_numpy(float) * Q.lnpop.to_numpy(float) for w in W5[1:]])
    for k in IDX:
        for m in HL:
            g0 = Q[["unit11_id", "wave"]].merge(STK[(m, k)], on=["unit11_id", "wave"], how="left")["G"].fillna(0.0).to_numpy(float)
            if m == 72:
                cek(f"C0 {pop} {k} 72-month stock = q30 panel", f"max |diff| {np.abs(g0 - Q[f'G_{k}'].to_numpy(float)).max():.1e}",
                    np.abs(g0 - Q[f"G_{k}"].to_numpy(float)).max() < 1e-9)
            sd = g0.std(ddof=1)
            A = demean(np.column_stack([Q.y.to_numpy(float), g0 / sd, Zc]), [ui, pw])
            P = np.linalg.lstsq(A[:, 2:], A[:, :2], rcond=None)[0]
            Rr = A[:, :2] - A[:, 2:] @ P
            y_, x_ = Rr[:, 0], Rr[:, 1]
            b = float(x_ @ y_ / (x_ @ x_))
            e = y_ - b * x_
            row = dict(populasi=pop, indeks=k, waktu_paruh_bln=m, n_satuan=len(units), n_obs=len(Q), rata_y=float(Q.y.mean()),
                       sd_g=sd, b=b, pct_rata=100 * b / float(Q.y.mean()))
            for nm in ("kab", "kec"):
                se, G_ = cr1(x_, e, Q[nm].to_numpy())
                t = stats.t.ppf(0.975, G_ - 1)
                row.update({f"se_{nm}": se, f"p_{nm}": float(2 * stats.t.sf(abs(b / se), G_ - 1)), f"G_{nm}": G_,
                            f"ci_lo_{nm}": b - t * se, f"ci_hi_{nm}": b + t * se})
            R.append(row)
            if m == 72:
                r40 = Q40[(Q40.populasi == pop) & (Q40.indeks == k)].iloc[0]
                cek(f"C1 {pop} {k} 72 months = q40", f"{b:.8f} vs {r40.b:.8f}", abs(b - r40.b) < 1e-7 and abs(row["se_kab"] - r40.se_kab) < 1e-6)

D = pd.DataFrame(R)
D.to_csv(OUT / "q62_hasil.csv", index=False)
with pd.option_context("display.width", 220):
    log.info("results:\n" + D[["populasi", "indeks", "waktu_paruh_bln", "sd_g", "b", "se_kab", "p_kab", "ci_lo_kab", "ci_hi_kab",
                               "se_kec", "p_kec", "pct_rata"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed\n# done (D222)")
