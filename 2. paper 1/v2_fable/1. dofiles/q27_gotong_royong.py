"""
q27_gotong_royong.py  (v2_fable; deviation D147, logged BEFORE this code; EXPLORATORY except musyawarah = Prediction D)
--------------------
Plain TWFE (q24/q25 specification) of cooperation and community-institution items on ShakeMap exposure:
  m_it = b * G_it / SD + a_i + l_{g(i)t} + e_it; indices [9] PGA_SM and [10] MMI_SM; FE F1/F3/F2; populations
  KRB / PU040 / PU025 / SEMUA; SD = SD of G over the population panel (as q24); unit-wave outcome = mean over answering
  member villages (x100 for binary items); unbalanced FE by alternating projections; district-clustered SE (CR1),
  p from t with G - 1 df; BH q within (population, index, FE).
Outcomes 2018-2024: gotong royong for public needs with MOST residents involved (gr_public = 1), helping residents hit by
  misfortune with most involved (gr_help = 1) and any (1-2), number of village deliberations (musy_n), lembaga adat exists,
  karang taruna / kelompok tani / water-management body / pokmas exist (count > 0).
Outcomes 2011-2014: any kerja bakti / gotong royong activity since January (gr_kerjabakti 2011, gr_activity 2014).
Comparison: the main outcome y on the same wave subsets.
Output: 5. output/tables/q27/q27_{hasil,cek}.csv; 2. log/q27_gotong_royong.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q27_gotong_royong.py"
"""
import importlib.util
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
V2SET = __import__("os").environ.get("POP_SET") == "v2"          # D150: PU v2 populations, KRB dropped
OUT = TAB / ("q27_v2" if V2SET else "q27")
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q27_gotong_royong")
log.info("# q27 started (D147)")
spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


# ═════ village items ══════════════════════════════════════════════════════════════════════════════════════════
G0 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_gelombang.parquet",
                     columns=["wave", "code", "gr_kerjabakti", "gr_activity", "gr_public", "gr_help"])
T0 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_tambahan.parquet", columns=["wave", "code", "adat_inst", "musy_n"])
G0 = G0[G0.wave.isin([2011, 2014, 2018, 2021, 2024])].copy()
T0 = T0[T0.wave.isin([2018, 2021, 2024])].copy()
o = pd.DataFrame({"wave": G0.wave, "code": G0.code})
o["gotong_umum_mayoritas"] = np.where(G0.gr_public.isin([1, 2, 3]), (G0.gr_public == 1).astype(float), np.nan)
o["gotong_musibah_mayoritas"] = np.where(G0.gr_help.isin([1, 2, 3]), (G0.gr_help == 1).astype(float), np.nan)
o["gotong_musibah_ada"] = np.where(G0.gr_help.isin([1, 2, 3]), G0.gr_help.isin([1, 2]).astype(float), np.nan)
o["kerjabakti_sejak_jan"] = np.where(G0.wave == 2011, G0.gr_kerjabakti, np.where(G0.wave == 2014, G0.gr_activity, np.nan))
L = {2018: dict(taruna="r811b", tani="r811d", air="r811e", pokmas="r811f"),
     2021: dict(taruna="r809b", tani="r809d", air="r809e", pokmas="r809f"),
     2024: dict(taruna="r809b", tani="r809d", air="r809e", pokmas="r809f")}
LL = []
for w, m in L.items():
    d = A2.load(w, list(m.values()))
    miss = [c for c in m.values() if c not in d.columns]
    cek(f"C0 {w} lembaga columns present", miss or "none", not miss)
    x = pd.DataFrame(index=d.index)
    for k, c in m.items():
        v = pd.to_numeric(d[c], errors="coerce")
        log.info(f"{w} {c}: n {int(v.notna().sum())}, kosong {int(v.isna().sum())}, >0 {float((v > 0).mean()):.3f}, maks {v.max()}")
        x[f"lembaga_{k}"] = (v > 0).astype(float).where(v.notna())
    x["wave"] = w
    LL.append(x.reset_index())
LL = pd.concat(LL, ignore_index=True)
for D_ in (o, T0, LL):
    D_["code"] = D_.code.astype(str).str.zfill(10)
VV = (o.merge(T0.rename(columns={"adat_inst": "lembaga_adat"}), on=["wave", "code"], how="outer", validate="1:1")
      .merge(LL, on=["wave", "code"], how="outer", validate="1:1"))
BIN = ["gotong_umum_mayoritas", "gotong_musibah_mayoritas", "gotong_musibah_ada", "kerjabakti_sejak_jan", "lembaga_adat",
       "lembaga_taruna", "lembaga_tani", "lembaga_air", "lembaga_pokmas"]
for c in BIN:
    VV[c] = 100 * VV[c]
OUTC = BIN + ["musy_n"]

C = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
C = C[C.has_podes].copy()
C["code"] = C.code.astype(str).str.zfill(10)
M = C.merge(VV, on=["wave", "code"], how="left", validate="1:1")
cov = M.groupby("wave")[OUTC].apply(lambda x: x.notna().mean()).T.round(3)
log.info("village coverage by wave:\n" + cov.to_string())
UW = M.groupby(["unit11_id", "wave"])[OUTC].mean().reset_index()

# ═════ TWFE ═══════════════════════════════════════════════════════════════════════════════════════════════════
POPS = {"KRB": "q06_indeks_2011.parquet", "PU040": "q15_indeks_pu2010_ge040.parquet",
        "PU025": "q15_indeks_pu2010_ge025.parquet", "SEMUA": "q17_indeks_semua.parquet"}
if V2SET:
    POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet", "SEMUA": "q17_indeks_semua.parquet"}
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab"]).set_index("unit11_id")
Q24 = pd.read_csv(TAB / ("q30/q30_twfe.csv" if V2SET else "q24/q24_twfe.csv"))


def demean(cols, ui, gi, tol=1e-11, it=5000):
    nu, ng = np.bincount(ui), np.bincount(gi)
    R = cols.copy()
    for _ in range(it):
        prev = R.copy()
        R = R - np.vstack([np.bincount(ui, R[:, j], minlength=len(nu)) / nu for j in range(R.shape[1])]).T[ui]
        R = R - np.vstack([np.bincount(gi, R[:, j], minlength=len(ng)) / ng for j in range(R.shape[1])]).T[gi]
        if np.abs(R - prev).max() < tol:
            break
    return R


def ols_cl(y, x, kab):
    b = float(x @ y / (x @ x))
    e = y - b * x
    kk = np.unique(kab, return_inverse=True)[1]
    NG = kk.max() + 1
    sc = np.bincount(kk, x * e, minlength=NG)
    se = float(np.sqrt((sc @ sc) / (x @ x) ** 2 * NG / (NG - 1)))
    p = float(2 * stats.t.sf(abs(b / se), NG - 1))
    tc = stats.t.ppf(0.975, NG - 1)
    return b, se, p, NG, b - tc * se, b + tc * se


RES = []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    S = SAT.reindex(Q.unit11_id)
    Q["prov"], Q["kab"] = S.prov.astype(str).to_numpy(), S.kab.astype(str).to_numpy()
    Q["pulau"] = [PULAU[p_[0]] for p_ in Q.prov]
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}
    Q = Q.merge(UW, on=["unit11_id", "wave"], how="left", validate="1:1")
    Q["y_2018_2024"] = Q.y.where(Q.wave >= 2018)
    Q["y_2011_2014"] = Q.y.where(Q.wave <= 2014)
    log.info(f"{pop}: {Q.unit11_id.nunique():,} units")
    for oc in ["y"] + OUTC + ["y_2018_2024", "y_2011_2014"]:
        d = Q[Q[oc].notna()]
        ui = np.unique(d.unit11_id, return_inverse=True)[1]
        grp = {1: d.wave.astype(str), 3: d.pulau + "_" + d.wave.astype(str), 2: d.prov + "_" + d.wave.astype(str)}
        waves = sorted(d.wave.unique())
        for sp in SPECS:
            gi = np.unique(grp[sp], return_inverse=True)[1]
            A = demean(np.column_stack([d[oc].to_numpy(float)] + [d[f"G_{k}"].to_numpy(float) / SD[k] for k in IDX]), ui, gi)
            for j, k in enumerate(IDX, start=1):
                b, se, p, NG, lo, hi = ols_cl(A[:, 0], A[:, j], d.kab.to_numpy())
                RES.append(dict(populasi=pop, luaran=oc, gelombang=f"{waves[0]}-{waves[-1]}", n_gel=len(waves), n_obs=len(d),
                                n_satuan=d.unit11_id.nunique(), n_kab=NG, rata=float(d[oc].mean()), indeks=k, spek=sp,
                                efek_tetap=SPECS[sp], b=b, se_kab=se, p_t_kab=p, ci_bawah=lo, ci_atas=hi))
                if oc == "y":
                    r = Q24[(Q24.populasi == pop) & (Q24.indeks == k) & (Q24.spek == sp)].iloc[0]
                    cek(f"C1 {pop} {k} spek {sp} y = q24", f"b {b:.8f} vs {r.b:.8f}", abs(b - r.b) < 1e-8 and abs(se - r.se_kab) < 1e-7)

D = pd.DataFrame(RES)
D = D[D.luaran != "y"].copy()
D["pct_rata"] = 100 * D.b / D.rata
D["q_bh"] = np.nan
mech = ~D.luaran.str.startswith("y_")
for _, g in D[mech].groupby(["populasi", "indeks", "spek"]):
    p = g.p_t_kab.to_numpy()
    o_ = np.argsort(p)
    q = np.minimum.accumulate((p[o_] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]
    D.loc[g.index[o_], "q_bh"] = np.minimum(q, 1)
D.to_csv(OUT / "q27_hasil.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "q27_cek.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 300):
    sel = D[D.spek == 2]
    log.info("LOCKED SUMMARY (indices 9 and 10, F2):\n" + sel[["populasi", "indeks", "luaran", "gelombang", "rata", "b", "se_kab",
                                                               "p_t_kab", "q_bh"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed; rows {len(D):,}")
for f in ("hasil", "cek"):
    log.info(f"output q27_{f}.csv sha256 {K.sha256(OUT / f'q27_{f}.csv')}")
log.info("# done (D147)")
