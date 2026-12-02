"""
q30_populasi_pu_v2.py  (v2_fable; deviation D150, logged BEFORE this code)
---------------------
Builds the PU 2010 populations on the v2 digitisation (D142: q12b hz2_ge040 / hz2_ge025) as subsets of the all-unit
panel q17_indeks_semua (unit-level exposure stocks are identical across population files; verified for D150), and
re-runs the main plain TWFE exactly as q24 (D144a): y_it = b * G_it / SD + a_i + l_{g(i)t} + e_it; indices [9] PGA_SM,
[10] MMI_SM, [3] PGA_R; FE F1 / F3 / F2; district-clustered SE (CR1), p from t with G - 1 df.
Checks: v2 unit counts = D142 (7,545 and 31,125); SEMUA reproduces q24 exactly.
Output: 4. cleandata/q30_pop_pu{040,025}_v2.parquet; 5. output/tables/q30/q30_{twfe,cek}.csv; 2. log/q30_populasi_pu_v2.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q30_populasi_pu_v2.py"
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
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
OUT = TAB / "q30"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q30_populasi_pu_v2")
log.info("# q30 started (D150)")
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


COLS = ["unit11_id", "wave", "y", "G_PGA_SM", "G_MMI_SM", "G_PGA_R"]
ALL = pd.read_parquet(CLEAN / "q17_indeks_semua.parquet", columns=COLS)
H = pd.read_parquet(CLEAN / "q12b_hazard_pu2010_satuan.parquet", columns=["unit11_id", "hz2_ge040", "hz2_ge025"]).set_index("unit11_id")
for nm, col, n_d142 in (("PU040", "hz2_ge040", 7545), ("PU025", "hz2_ge025", 31125)):
    ids = H.index[H[col] == 1]
    P = ALL[ALL.unit11_id.isin(ids)].sort_values(["unit11_id", "wave"]).reset_index(drop=True)
    nu = P.unit11_id.nunique()
    cek(f"C0 {nm} v2 units = D142", f"{nu:,} vs {n_d142:,}", nu == n_d142)
    cek(f"C0b {nm} v2 panel balanced 5 waves", f"rows {len(P):,}", len(P) == 5 * nu)
    P.to_parquet(CLEAN / f"q30_pop_pu{col[-3:]}_v2.parquet", index=False, compression="zstd")
    log.info(f"written q30_pop_pu{col[-3:]}_v2.parquet: {nu:,} units, mean y {P.y.mean():.4f}")

WAVES = [2011, 2014, 2018, 2021, 2024]
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet", "SEMUA": "q17_indeks_semua.parquet"}
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V", "PGA_R": "3. PGA GMPE batuan (pembanding)"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab"])
Q24 = pd.read_csv(TAB / "q24/q24_twfe.csv")


def gw(A, gi):
    n_ = np.bincount(gi)
    return np.vstack([np.bincount(gi, A[:, j], minlength=len(n_)) / n_ for j in range(A.shape[1])]).T[gi]


def fe(A, gi):
    r = A - A.mean(1, keepdims=True)
    return r - r.mean(0, keepdims=True) if gi is None else r - gw(r, gi)


R = []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates().to_numpy()
    piv = lambda c: Q.pivot(index="unit11_id", columns="wave", values=c).reindex(index=units, columns=WAVES).to_numpy(float)  # noqa: E731
    Y = piv("y")
    S = SAT.set_index("unit11_id").reindex(units)
    assert S.prov.notna().all() and not np.isnan(Y).any()
    prov = S.prov.astype(str).to_numpy()
    gidx = {1: None, 2: np.unique(prov, return_inverse=True)[1], 3: np.unique([PULAU[p_[0]] for p_ in prov], return_inverse=True)[1]}
    kab = np.repeat(np.unique(S.kab.astype(str).to_numpy(), return_inverse=True)[1], len(WAVES))
    NG = kab.max() + 1
    log.info(f"{pop}: {len(units):,} units, {NG} districts, mean y {Y.mean():.4f}")
    for k, nm in IDX.items():
        G = piv(f"G_{k}")
        SD = G.std(ddof=1)
        for sp, lab in SPECS.items():
            y_, x_ = fe(Y, gidx[sp]).ravel(), fe(G / SD, gidx[sp]).ravel()
            b = float(x_ @ y_ / (x_ @ x_))
            e = y_ - b * x_
            sc = np.bincount(kab, x_ * e, minlength=NG)
            se = float(np.sqrt((sc @ sc) / (x_ @ x_) ** 2 * NG / (NG - 1)))
            tcrit = stats.t.ppf(0.975, NG - 1)
            p = float(2 * stats.t.sf(abs(b / se), NG - 1))
            R.append(dict(populasi=pop, digitasi="v2" if pop != "SEMUA" else "-", n_satuan=len(units), n_kab=NG, rata_y=Y.mean(),
                          indeks=k, nama_indeks=nm, sd_g=SD, spek=sp, efek_tetap=lab, b=b, se_kab=se, p_t_kab=p,
                          ci_bawah=b - tcrit * se, ci_atas=b + tcrit * se, pct_rata=100 * b / Y.mean(),
                          bintang="***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""))
            if pop == "SEMUA":
                r = Q24[(Q24.populasi == "SEMUA") & (Q24.indeks == k) & (Q24.spek == sp)].iloc[0]
                cek(f"C1 SEMUA {k} spek {sp} = q24", f"b {b:.8f} vs {r.b:.8f}", abs(b - r.b) < 1e-9 and abs(se - r.se_kab) < 1e-7)

D = pd.DataFrame(R)
D.to_csv(OUT / "q30_twfe.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "q30_cek.csv", index=False)
cmp = D.merge(Q24[["populasi", "indeks", "spek", "b", "se_kab", "p_t_kab", "n_satuan"]], on=["populasi", "indeks", "spek"],
              suffixes=("_v2", "_q12"))
with pd.option_context("display.width", 250, "display.max_rows", 100):
    log.info("v2 vs q12 populations:\n" + cmp[["populasi", "indeks", "spek", "n_satuan_v2", "n_satuan_q12", "b_v2", "se_kab_v2",
                                                "p_t_kab_v2", "b_q12", "se_kab_q12", "p_t_kab_q12"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed")
for f in ("twfe", "cek"):
    log.info(f"output q30_{f}.csv sha256 {K.sha256(OUT / f'q30_{f}.csv')}")
log.info("# done (D150)")
