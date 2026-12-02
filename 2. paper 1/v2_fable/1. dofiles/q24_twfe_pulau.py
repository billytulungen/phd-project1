"""
q24_twfe_pulau.py  (v2_fable; deviations D144a and D144b (subdistrict clusters), logged BEFORE this code)
-----------------
Plain TWFE (no recentring, no IV): y_it = b * G_it / SD + a_i + l_{g(i)t} + e_it, waves 2011-2024, model M1.
Indices: [9] PGA_SM (ShakeMap PGA), [10] MMI_SM (max(0, ShakeMap MMI - 5)); [3] PGA_R as comparison.
Fixed effects: F1 unit + wave; F3 unit + island x wave (island = first digit of the 2011 BPS province code, as q23);
F2 unit + province x wave. Populations KRB / PU040 / PU025 / SEMUA = the units of the q06 / q15 / q17 parquets.
Inference: district-clustered SE (CR1, as q06/q23), p from t with G - 1 df, 95% CI from the same t; and (D144b)
subdistrict-clustered SE (CR1; kecamatan = first 7 digits of the member 2011 village codes; a unit spanning several
kecamatan takes the one with most members inside the unit's kabupaten, ties -> smallest code).
Reads only the population parquets and q01_satuan_2011.parquet (prov, kab).
Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q24_twfe_pulau.py"
Output: 5. output/tables/q24/q24_{twfe,cek}.csv; 2. log/q24_twfe_pulau.log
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
OUT = TAB / "q24"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q24_twfe_pulau")
log.info("# q24 started (D144a)")

WAVES = [2011, 2014, 2018, 2021, 2024]
POPS = {"KRB": ("q06_indeks_2011.parquet", TAB), "PU040": ("q15_indeks_pu2010_ge040.parquet", TAB / "q15_pu2010_ge040"),
        "PU025": ("q15_indeks_pu2010_ge025.parquet", TAB / "q15_pu2010_ge025"), "SEMUA": ("q17_indeks_semua.parquet", TAB / "q17_semua")}
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V", "PGA_R": "3. PGA GMPE batuan (pembanding)"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011"])


def kec_of(codes, kab):
    """Kecamatan of a unit: most member villages inside its kabupaten, ties -> smallest code (D144b)."""
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None  # units without 2011 codes (none in the four populations; asserted below)
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


SAT["kec"] = [kec_of(c, k) for c, k in zip(SAT.codes2011, SAT.kab)]
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")


def gw(A, gi):
    n_ = np.bincount(gi)
    return np.vstack([np.bincount(gi, A[:, j], minlength=len(n_)) / n_ for j in range(A.shape[1])]).T[gi]


def cr1(x_, e, gi):
    """CR1 clustered SE of a one-regressor within regression (as q23 cl_se with k = 1)."""
    G_ = gi.max() + 1
    sc = np.bincount(gi, x_ * e, minlength=G_)
    return float(np.sqrt((sc @ sc) / (x_ @ x_) ** 2 * G_ / (G_ - 1)))


def fe(A, gi):
    """Exact within transformation for a balanced panel: unit FE, then group x wave FE (gi None = wave FE)."""
    r = A - A.mean(1, keepdims=True)
    return r - r.mean(0, keepdims=True) if gi is None else r - gw(r, gi)


R = []
for pop, (fn, rd) in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates().to_numpy()
    piv = lambda c: Q.pivot(index="unit11_id", columns="wave", values=c).reindex(index=units, columns=WAVES).to_numpy(float)  # noqa: E731
    Y = piv("y")
    S = SAT.set_index("unit11_id").reindex(units)
    assert S.prov.notna().all() and S.kab.notna().all() and S.kec.notna().all() and not np.isnan(Y).any()
    prov = S.prov.astype(str).to_numpy()
    gidx = {1: None, 2: np.unique(prov, return_inverse=True)[1],
            3: np.unique([PULAU[p_[0]] for p_ in prov], return_inverse=True)[1]}
    kab = np.repeat(np.unique(S.kab.astype(str).to_numpy(), return_inverse=True)[1], len(WAVES))
    NG = kab.max() + 1
    kec = np.repeat(np.unique(S.kec.astype(str).to_numpy(), return_inverse=True)[1], len(WAVES))
    NK = kec.max() + 1
    cek(f"C0 {pop} kecamatan nested in kabupaten", f"{NK:,} kecamatan; kab of kec unique: "
        f"{bool((S.groupby(S.kec.astype(str)).kab.nunique() == 1).all())}", bool((S.groupby(S.kec.astype(str)).kab.nunique() == 1).all()))
    log.info(f"{pop}: {len(units):,} units, {NG} districts, {len(np.unique(gidx[2]))} provinces, "
             f"{len(np.unique(gidx[3]))} islands, {NK:,} subdistricts, mean y {Y.mean():.4f}")
    for k, nm in IDX.items():
        G = piv(f"G_{k}")
        SD = G.std(ddof=1)
        for sp, lab in SPECS.items():
            y_, x_ = fe(Y, gidx[sp]).ravel(), fe(G / SD, gidx[sp]).ravel()
            b = float(x_ @ y_ / (x_ @ x_))
            e = y_ - b * x_
            sc = np.bincount(kab, x_ * e, minlength=NG)
            n = len(y_)
            se = float(np.sqrt((sc @ sc) / (x_ @ x_) ** 2 * NG / (NG - 1) * (n - 1) / (n - 1)))
            tcrit = stats.t.ppf(0.975, NG - 1)
            p = float(2 * stats.t.sf(abs(b / se), NG - 1))
            sek = cr1(x_, e, kec)
            tck = stats.t.ppf(0.975, NK - 1)
            pk = float(2 * stats.t.sf(abs(b / sek), NK - 1))
            R.append(dict(populasi=pop, n_satuan=len(units), n_kab=NG, rata_y=Y.mean(), indeks=k, nama_indeks=nm, sd_g=SD,
                          spek=sp, efek_tetap=lab, b=b, se_kab=se, p_t_kab=p, ci_bawah=b - tcrit * se, ci_atas=b + tcrit * se,
                          pct_rata=100 * b / Y.mean(),
                          bintang="***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else "",
                          n_kec=NK, se_kec=sek, p_t_kec=pk, ci_bawah_kec=b - tck * sek, ci_atas_kec=b + tck * sek,
                          bintang_kec="***" if pk < 0.01 else "**" if pk < 0.05 else "*" if pk < 0.10 else ""))
    # checks against the producers
    M6 = pd.read_csv(rd / "q06_1_model.csv")
    for k in IDX:
        for sp in (1, 2):
            r6 = M6[(M6.sampel == "2011-2024") & (M6.spek == sp) & (M6.kode == k) & (M6.model == "M1") & (M6.koef == "G")
                    & (M6.bentuk == "biasa")].iloc[0]
            a = [r for r in R if r["populasi"] == pop and r["indeks"] == k and r["spek"] == sp][0]
            cek(f"C1 {pop} {k} spek {sp} = q06/q15/q17 biasa", f"b {a['b']:.6f} vs {r6.b:.6f}; se {a['se_kab']:.6f} vs {r6.se_kab:.6f}",
                abs(a["b"] - r6.b) < 1e-9 and abs(a["se_kab"] - r6.se_kab) < 1e-6)
    for k, suf in (("PGA_R", ""), ("PGA_SM", "_PGA_SM")):
        f23 = TAB / f"q23_{pop}{suf}" / "q23_1_hasil.csv"
        if not f23.exists():
            continue
        q23 = pd.read_csv(f23)
        for sp in SPECS:
            r23 = q23[(q23.spek == sp) & (q23.estimator == "E0")].iloc[0]
            a = [r for r in R if r["populasi"] == pop and r["indeks"] == k and r["spek"] == sp][0]
            cek(f"C2 {pop} {k} spek {sp} = q23 E0", f"b {a['b']:.6f} vs {r23.b:.6f}; se {a['se_kab']:.6f} vs {r23.se_kab:.6f}",
                abs(a["b"] - r23.b) < 1e-9 and abs(a["se_kab"] - r23.se_kab) < 1e-6)

D = pd.DataFrame(R)
OLD = pd.read_csv(OUT / "q24_twfe_d144a.csv")
mm = D.merge(OLD, on=["populasi", "indeks", "spek"], suffixes=("", "_old"))
cek("C3 b and district SE unchanged from D144a", f"{len(mm)} rows; max |db| {np.abs(mm.b - mm.b_old).max():.1e}; "
    f"max |dse| {np.abs(mm.se_kab - mm.se_kab_old).max():.1e}",
    len(mm) == len(OLD) and np.abs(mm.b - mm.b_old).max() < 1e-12 and np.abs(mm.se_kab - mm.se_kab_old).max() < 1e-12)
D.to_csv(OUT / "q24_twfe.csv", index=False)
C = pd.DataFrame(CEK)
C.to_csv(OUT / "q24_cek.csv", index=False)
with pd.option_context("display.width", 220, "display.max_rows", 100):
    log.info("results:\n" + D[["populasi", "indeks", "efek_tetap", "b", "bintang", "se_kab", "p_t_kab", "ci_bawah", "ci_atas",
                                "pct_rata", "se_kec", "bintang_kec", "p_t_kec"]].round(4).to_string(index=False))
log.info(f"checks: {int(C.lolos.sum())}/{len(C)} passed")
for f in ("twfe", "cek"):
    log.info(f"output q24_{f}.csv sha256 {K.sha256(OUT / f'q24_{f}.csv')}")
log.info("# done (D144a/D144b)")
