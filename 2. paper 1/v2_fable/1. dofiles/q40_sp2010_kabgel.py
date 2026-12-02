"""
q40_sp2010_kabgel.py  (v2_fable; deviation D160, logged BEFORE this code; EXPLORATORY)
--------------------
Plain TWFE (q24) on the 2011 basis (SP2010 village frame) with ShakeMap indices [9] PGA_SM and [10] MMI_SM, adding
  (i)  district x wave fixed effects (F4), next to F1 wave, F3 island x wave, F2 province x wave;
  (ii) ln(population, Population Census 2010) x wave dummies (2011 = reference), partialled out by FWL after the
       fixed-effect transformation.
y_it = b * G_it / SD + a_i + l_{g(i)t} + sum_{w>2011} d_w 1{t=w} ln(pop2010_i) + e_it
Population of a unit = sum of SP2010 pop_2010 over its 2011 member villages (code = id_sp2010); units with any member
unmatched are dropped from EVERY column (same estimation sample); counts reported. Populations PU040v2 / PU025v2 (q30)
and SEMUA (q17). District- and subdistrict-clustered SE (CR1, t with G - 1 df), as q24.
Diagnostic: share of exposure variance left = var(G~ | spec) / var(G~ | F1), same sample.
Gates: no-control F1/F3/F2 on the full population = q30; one cell (PU040, index 9, F4 + pop) re-estimated by sparse
LSQR with explicit dummies.
Input : 4. cleandata/q30_pop_pu{040,025}_v2.parquet, q17_indeks_semua.parquet, q01_crosswalk_2011.parquet,
        q01_satuan_2011.parquet; 00. input/cassidy/extracted/census/pop_village_2010.dta (Cassidy, SP2010)
Output: 5. output/tables/q40/q40_{twfe,cek,cocok}.csv (aggregates only); 2. log/q40_sp2010_kabgel.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q40_sp2010_kabgel.py"
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats
from scipy.sparse.linalg import lsqr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
SP2010 = V2.parent / "00. input/cassidy/extracted/census/pop_village_2010.dta"
OUT = TAB / "q40"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q40_sp2010_kabgel")
B11 = [2011, 2014, 2018, 2021, 2024]
NW = len(B11)
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang",
         4: "desa + kabupaten x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet", "SEMUA": "q17_indeks_semua.parquet"}
CEK = []
T0 = time.time()
log.info("# q40 started (D160)")


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q40_cek.csv", index=False)
    assert lolos, nama


def gw(A, gi):
    n_ = np.bincount(gi)
    return np.vstack([np.bincount(gi, A[:, j], minlength=len(n_)) / n_ for j in range(A.shape[1])]).T[gi]


def fe(A, gi):
    """Exact within transformation, balanced panel: unit FE, then group x wave FE (gi None = wave FE)."""
    r = A - A.mean(1, keepdims=True)
    return r - r.mean(0, keepdims=True) if gi is None else r - gw(r, gi)


def cr1(x_, e, gi):
    G_ = gi.max() + 1
    sc = np.bincount(gi, x_ * e, minlength=G_)
    return float(np.sqrt((sc @ sc) / (x_ @ x_) ** 2 * G_ / (G_ - 1)))


def star(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def kec_of(codes, kab):
    """q24 rule."""
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


# ── SP2010 population per unit ─────────────────────────────────────────────────────────────────────────────────
SP = pd.read_stata(SP2010, columns=["id_sp2010", "pop_2010"])
SP["code2011"] = SP.id_sp2010.astype("int64").astype(str)
cek("C0 SP2010 file: unique 10-digit ids, positive population",
    f"{len(SP):,} villages; dup {int(SP.code2011.duplicated().sum())}; pop<=0 {int((SP.pop_2010 <= 0).sum())}",
    not SP.code2011.duplicated().any() and (SP.pop_2010 > 0).all() and (SP.code2011.str.len() == 10).all())
XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet")
MEM = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
MEM = MEM.merge(SP[["code2011", "pop_2010"]], on="code2011", how="left")
UP = MEM.groupby("unit11_id").agg(n_desa=("code2011", "size"), n_cocok=("pop_2010", "count"), pop=("pop_2010", "sum"))
UP["lengkap"] = UP.n_desa == UP.n_cocok
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011"]).set_index("unit11_id")

R, COC = [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units_all = Q.unit11_id.drop_duplicates().to_numpy()
    up = UP.reindex(units_all)
    assert up.n_desa.notna().all()
    keep = up.lengkap.to_numpy(bool)
    m_ = MEM[MEM.unit11_id.isin(units_all)]
    dropped_prov = SAT.reindex(units_all[~keep]).prov.astype(str).value_counts()
    COC.append(dict(populasi=pop, n_satuan=len(units_all), n_satuan_lengkap=int(keep.sum()), pangsa_lengkap=keep.mean(),
                    n_desa=len(m_), n_desa_cocok=int(m_.pop_2010.notna().sum()),
                    prov_keluar_terbanyak="; ".join(f"{k}: {v}" for k, v in dropped_prov.head(6).items())))
    log.info(f"{pop}: {len(units_all):,} units, {int(keep.sum()):,} with every member in SP2010 ({keep.mean():.4f})")
    for samp, sel in (("penuh", np.ones(len(units_all), bool)), ("sp2010", keep)):
        units = units_all[sel]
        piv = lambda c: Q.pivot(index="unit11_id", columns="wave", values=c).reindex(index=units, columns=B11).to_numpy(float)  # noqa: E731
        Y = piv("y")
        S = SAT.reindex(units)
        S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
        assert S.prov.notna().all() and S.kab.notna().all() and S.kec.notna().all() and not np.isnan(Y).any()
        prov, kabs = S.prov.astype(str).to_numpy(), S.kab.astype(str).to_numpy()
        gidx = {1: None, 2: np.unique(prov, return_inverse=True)[1], 3: np.unique([PULAU[p_[0]] for p_ in prov], return_inverse=True)[1],
                4: np.unique(kabs, return_inverse=True)[1]}
        kab = np.repeat(gidx[4], NW)
        kec = np.repeat(np.unique(S.kec.astype(str).to_numpy(), return_inverse=True)[1], NW)
        NG, NK = kab.max() + 1, kec.max() + 1
        lp = np.log(up["pop"].to_numpy(float)[sel]) if samp == "sp2010" else None
        for k, nm in IDX.items():
            G = piv(f"G_{k}")
            SD = G.std(ddof=1)
            vref = None
            for sp, lab in SPECS.items():
                for kontrol in ((False, True) if samp == "sp2010" else (False,)):
                    if samp == "penuh" and sp == 4:
                        continue
                    y_, x_ = fe(Y, gidx[sp]).ravel(), fe(G / SD, gidx[sp]).ravel()
                    if kontrol:
                        Z = np.column_stack([fe(np.outer(lp, np.eye(NW)[j]), gidx[sp]).ravel() for j in range(1, NW)])
                        y_ = y_ - Z @ np.linalg.lstsq(Z, y_, rcond=None)[0]
                        x_ = x_ - Z @ np.linalg.lstsq(Z, x_, rcond=None)[0]
                    if sp == 1 and not kontrol:
                        vref = float(x_ @ x_)
                    b = float(x_ @ y_ / (x_ @ x_))
                    e = y_ - b * x_
                    se, sek = cr1(x_, e, kab), cr1(x_, e, kec)
                    p, pk = float(2 * stats.t.sf(abs(b / se), NG - 1)), float(2 * stats.t.sf(abs(b / sek), NK - 1))
                    tc = stats.t.ppf(0.975, NG - 1)
                    R.append(dict(sampel=samp, populasi=pop, n_satuan=len(units), n_kab=NG, n_kec=NK, rata_y=Y.mean(), indeks=k,
                                  nama_indeks=nm, sd_g=SD, spek=sp, efek_tetap=lab, kontrol_pend2010=kontrol, b=b, se_kab=se,
                                  p_t_kab=p, ci_bawah=b - tc * se, ci_atas=b + tc * se, bintang=star(p), se_kec=sek, p_t_kec=pk,
                                  bintang_kec=star(pk), pct_rata=100 * b / Y.mean(), pangsa_var_sisa=float(x_ @ x_) / vref))
        # sparse LSQR gate on one cell
        if pop == "PU040" and samp == "sp2010":
            n, G = len(units), piv("G_PGA_SM")
            SD = G.std(ddof=1)
            rows = np.arange(n * NW)
            ui, ti = rows // NW, rows % NW
            D_u = sparse.csr_matrix((np.ones(n * NW), (rows, ui)), shape=(n * NW, n))
            D_kw = sparse.csr_matrix((np.ones(n * NW), (rows, gidx[4][ui] * NW + ti)), shape=(n * NW, (gidx[4].max() + 1) * NW))
            Zr = sparse.csr_matrix(np.column_stack([lp[ui] * (ti == j) for j in range(1, NW)]))
            X = sparse.hstack([sparse.csr_matrix((G / SD).ravel()[:, None]), Zr, D_u, D_kw]).tocsr()
            sol = lsqr(X, Y.ravel(), atol=1e-14, btol=1e-14, iter_lim=200000)
            a = [r for r in R if r["populasi"] == "PU040" and r["sampel"] == "sp2010" and r["indeks"] == "PGA_SM" and r["spek"] == 4
                 and r["kontrol_pend2010"]][0]
            cek("C2 PU040 index 9 F4 + pop: FWL = sparse LSQR with dummies", f"b {a['b']:.8f} vs {sol[0][0]:.8f} (lsqr istop {sol[1]}, it {sol[2]})",
                abs(a["b"] - sol[0][0]) < 1e-6)
D = pd.DataFrame(R)
Q30 = pd.read_csv(TAB / "q30/q30_twfe.csv")
mm = D[D.sampel == "penuh"].merge(Q30, on=["populasi", "indeks", "spek"], suffixes=("", "_q30"))
cek("C1 full sample, no controls, F1/F3/F2 = q30", f"{len(mm)} cells; max |db| {np.abs(mm.b - mm.b_q30).max():.1e}; "
    f"max |dse| {np.abs(mm.se_kab - mm.se_kab_q30).max():.1e}",
    len(mm) == 18 and np.abs(mm.b - mm.b_q30).max() < 1e-9 and np.abs(mm.se_kab - mm.se_kab_q30).max() < 1e-9)
D.to_csv(OUT / "q40_twfe.csv", index=False)
C = pd.DataFrame(COC)
C.to_csv(OUT / "q40_cocok.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 200):
    log.info("match:\n" + C.to_string(index=False))
    log.info("results:\n" + D[["sampel", "populasi", "n_satuan", "indeks", "spek", "kontrol_pend2010", "b", "se_kab", "bintang", "p_t_kab",
                                "se_kec", "bintang_kec", "pct_rata", "pangsa_var_sisa"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)}/{len(CEK)} passed")
for f in ("twfe", "cek", "cocok"):
    log.info(f"output q40_{f}.csv sha256 {K.sha256(OUT / f'q40_{f}.csv')}")
log.info(f"# done (D160), {time.time() - T0:.0f} s")
