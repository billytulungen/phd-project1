"""
q25_mekanisme_twfe.py  (v2_fable; deviation D145, logged BEFORE this code; EXPLORATORY)
---------------------
Plain TWFE of mechanism and social-capital items on earthquake exposure, same specification as q24 (D144a):
  m_it = b * G_it / SD + a_i + l_{g(i)t} + e_it, waves 2011-2024 (or 2014-2024 for four-wave items),
  indices [9] PGA_SM, [10] MMI_SM, [3] PGA_R; FE F1 unit + wave, F3 unit + island x wave, F2 unit + province x wave;
  populations KRB / PU040 / PU025 / SEMUA (units of the q06 / q15 / q17 parquets); SD = SD of G over the population panel.
Outcome at the unit-wave = MEAN over member villages that answered (x100 for binary items; per-village mean for counts),
so that village splits do not raise the outcome mechanically; no answering member -> missing. Unbalanced FE by
alternating projections. Inference: district-clustered SE (CR1), p from t with G - 1 df (as q06/q24); BH q within
(population, index, FE) over all outcomes.
Gate C1: the same demeaner on the main outcome y reproduces q24 b and SE in every cell.
Inputs (read only): raw PODES 2011-2024 through 02a_bersih_podes.load(); ../4. cleandata/podes_desa_gelombang.parquet,
  podes_desa_tambahan.parquet (conflict types, crime, gotong royong); 4. cleandata/q01_crosswalk_2011.parquet,
  q01_satuan_2011.parquet, population parquets; 5. output/tables/q24/q24_twfe.csv.
Output: 4. cleandata/q25_mekanisme_satuan.parquet (restricted; unit ids); 5. output/tables/q25/q25_{hasil,cakupan,kode,cek}.csv;
  2. log/q25_mekanisme_twfe.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q25_mekanisme_twfe.py"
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
OUT = TAB / ("q25_v2" if V2SET else "q25")
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q25_mekanisme_twfe")
log.info("# q25 started (D145)")

spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)                                   # main() guarded by __name__; only load() and helpers used

W5 = [2011, 2014, 2018, 2021, 2024]
CEK, KODE = [], []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def odd_yes(s):
    """Security items: odd code = yes (1/3/5; 2024 uses 1), even = no; other values missing."""
    s = pd.to_numeric(s, errors="coerce")
    return pd.Series(np.where(s.isin([1, 3, 5, 7]), 1.0, np.where(s.isin([2, 4, 6, 8]), 0.0, np.nan)), index=s.index)


def yes12(s):
    s = pd.to_numeric(s, errors="coerce")
    return pd.Series(np.where(s == 1, 1.0, np.where(s == 2, 0.0, np.nan)), index=s.index)


def cnt(d, cols):
    """Sum of count columns; missing if any column missing or absent."""
    if any(c not in d.columns for c in cols):
        return pd.Series(np.nan, index=d.index)
    X = d[cols].apply(pd.to_numeric, errors="coerce")
    return X.sum(axis=1, min_count=len(cols)).where(X.notna().all(axis=1))


L10 = list("abcdefghij")
RAW = {
    2011: dict(pos="r1308a", regu="r1308b", linmas_tambah="r1308c", linmas="r1310", polisi="r1309bk2",
               olahraga=[f"r903{c}k3" for c in L10], kop=["r1213b", "r1213c", "r1213d"], kospin=["r1213c"],
               ibadah=[f"r803{c}" for c in "abcdefgh"], tki=["r402a", "r402b"], sktm="r712"),
    2014: dict(pos="r1304a", regu="r1304b", linmas_tambah="r1304c", inisiatif="r1304e", linmas="r1305", polisi="r1306a",
               olahraga=[f"r903{c}_k3" for c in L10], kop=["r1212b", "r1212c", "r1212d"], kospin=["r1212c"],
               ibadah=[f"r803{c}" for c in "abcdefgh"], tki_gate="r403a", sktm="r711b", publik="r901"),
    2018: dict(pos="r1304a", regu="r1304b", linmas_tambah="r1304c", inisiatif="r1304e", linmas="r1305", polisi="r1306a",
               olahraga=[f"r901{c}k3" for c in L10], kop=["r1205a1", "r1205a2", "r1205a3"], kospin=["r1205a2"],
               ibadah=[f"r803{c}" for c in "abcdefgh"], tki_gate="r402a", sktm="r711b", publik="r808"),
    2021: dict(pos="r1304a", regu="r1304b", linmas_tambah="r1304c", inisiatif="r1304e", linmas="r1305", polisi="r1306a",
               olahraga=[f"r901{c}k3" for c in L10], kop=["r1206a2", "r1206a3", "r1206a4"], kospin=["r1206a3"],
               ibadah=[f"r803{c}" for c in "abcdefgh"], tki_gate="r402a", sktm="r711", publik="r807a"),
    2024: dict(pos="r1304a", regu="r1304b", linmas_tambah="r1304c", inisiatif="r1304e", linmas="r1305", polisi="r1306a",
               olahraga=[f"r901{c}k3" for c in L10], kop=["r1206a2", "r1206a3", "r1206a4"], kospin=["r1206a3"],
               ibadah=[f"r803{c}" for c in "abcdefgh"], tki_gate="r402a", sktm="r710", publik="r807a"),
}

# ═════ (1) village items ══════════════════════════════════════════════════════════════════════════════════════
V = []
for w, m in RAW.items():
    want = []
    for v in m.values():
        want += v if isinstance(v, list) else [v]
    d = A2.load(w, want)
    miss = sorted({c for c in want if c not in d.columns})
    cek(f"C0 {w} all raw columns present", miss or "none", not miss)
    for c in want:                                             # C2: code frequencies to the log and a table
        s = pd.to_numeric(d[c], errors="coerce")
        top = s.value_counts(dropna=False).head(6).to_dict() if s.nunique() <= 8 else \
            {"n": int(s.notna().sum()), "kosong": int(s.isna().sum()), "p50": float(s.median()), "maks": float(s.max())}
        KODE.append(dict(gelombang=w, kolom=c, ringkas=str(top)))
    o = pd.DataFrame(index=d.index)
    o["kam_pos"], o["kam_regu"], o["kam_linmas_tambah"] = odd_yes(d[m["pos"]]), odd_yes(d[m["regu"]]), odd_yes(d[m["linmas_tambah"]])
    if "inisiatif" in m:
        o["kam_inisiatif_warga"] = odd_yes(d[m["inisiatif"]])
    o["linmas_n"] = pd.to_numeric(d[m["linmas"]], errors="coerce").clip(upper=99)
    o["polisi_pos"] = yes12(d[m["polisi"]])
    sp_ = pd.concat([yes12(d[c]) for c in m["olahraga"]], axis=1)
    o["olahraga_jenis_n"] = sp_.sum(axis=1).where(sp_.notna().all(axis=1))
    o["koperasi_n"] = cnt(d, m["kop"])
    o["kospin_n"] = cnt(d, m["kospin"])
    o["ibadah_n"] = cnt(d, m["ibadah"])
    if w == 2011:
        t = cnt(d, m["tki"])
        o["tki_ada"] = (t > 0).astype(float).where(t.notna())
    else:
        g = pd.to_numeric(d[m["tki_gate"]], errors="coerce")
        o["tki_ada"] = np.where(g == 1, 1.0, np.where(g == 2, 0.0, np.nan))   # 3 = tidak tahu -> missing
    s = pd.to_numeric(d[m["sktm"]], errors="coerce")
    o["sktm_asinh"] = np.arcsinh(s.where(s < 99999))
    if "publik" in m:
        p = pd.to_numeric(d[m["publik"]], errors="coerce")
        o["ruang_publik"] = yes12(p) if w == 2014 else pd.Series(np.where(p.isin([1, 2]), 1.0, np.where(p == 3, 0.0, np.nan)), index=p.index)
    o["wave"] = w
    V.append(o.reset_index())
V = pd.concat(V, ignore_index=True)
assert not V.duplicated(["wave", "code"]).any()

G0 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_gelombang.parquet")
T0 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_tambahan.parquet")
G0, T0 = G0[G0.wave.isin(W5)].copy(), T0[T0.wave.isin(W5)].copy()
for t in ["grp", "vil", "sec", "gov", "stu", "eth"]:
    G0[f"konflik_{t}"] = (G0[f"conf_n_{t}"] > 0).astype(float).where(G0[f"conf_n_{t}"].notna())
G0["gotong_kebiasaan"] = np.where(G0.wave == 2014, G0.gr_habit,
                                  np.where(G0.gr_public.isin([1, 2]), 1.0, np.where(G0.gr_public == 3, 0.0, np.nan)))
G0.loc[G0.wave == 2011, "gotong_kebiasaan"] = np.nan
CR = ["theft", "robbery", "fraud", "assault", "arson", "rape", "drugs", "gambling", "murder"]
for c in CR:
    assert T0[f"crime_{c}"].dropna().isin([0, 1]).all(), c
T0 = T0.rename(columns={f"crime_{c}": f"kej_{c}" for c in CR})
VV = (G0[["wave", "code"] + [f"konflik_{t}" for t in ["grp", "vil", "sec", "gov", "stu", "eth"]] + ["gotong_kebiasaan"]]
      .merge(T0[["wave", "code"] + [f"kej_{c}" for c in CR]], on=["wave", "code"], how="outer", validate="1:1")
      .merge(V, on=["wave", "code"], how="outer", validate="1:1"))

BIN = ([f"konflik_{t}" for t in ["grp", "vil", "sec", "gov", "stu", "eth"]] + [f"kej_{c}" for c in CR]
       + ["kam_pos", "kam_regu", "kam_linmas_tambah", "kam_inisiatif_warga", "polisi_pos", "tki_ada", "gotong_kebiasaan", "ruang_publik"])
CNT = ["linmas_n", "olahraga_jenis_n", "koperasi_n", "kospin_n", "ibadah_n", "sktm_asinh"]
for c in BIN:
    VV[c] = 100 * VV[c]
OUTC = BIN + CNT

# ═════ (2) unit-wave means over answering members ═════════════════════════════════════════════════════════════
C = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
C = C[C.has_podes & C.wave.isin(W5)]
C["code"] = C.code.astype(str).str.zfill(10)
VV["code"] = VV.code.astype(str).str.zfill(10)
M = C.merge(VV, on=["wave", "code"], how="left", validate="1:1")
UW = M.groupby(["unit11_id", "wave"])[OUTC].mean().reset_index()       # pandas mean skips missing members
UW.to_parquet(CLEAN / "q25_mekanisme_satuan.parquet", index=False, compression="zstd")
cov = M.groupby("wave")[OUTC].apply(lambda x: x.notna().mean()).T.round(3)
cov.to_csv(OUT / "q25_cakupan_desa.csv")
log.info("village coverage (share of our records with a value), by wave:\n" + cov.to_string())
pd.DataFrame(KODE).to_csv(OUT / "q25_kode.csv", index=False)

# ═════ (3) TWFE ═══════════════════════════════════════════════════════════════════════════════════════════════
POPS = {"KRB": "q06_indeks_2011.parquet", "PU040": "q15_indeks_pu2010_ge040.parquet",
        "PU025": "q15_indeks_pu2010_ge025.parquet", "SEMUA": "q17_indeks_semua.parquet"}
if V2SET:
    POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet", "SEMUA": "q17_indeks_semua.parquet"}
IDX = {"PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. Intensitas ShakeMap > V", "PGA_R": "3. PGA GMPE batuan (pembanding)"}
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab"]).set_index("unit11_id")
Q24 = pd.read_csv(TAB / ("q30/q30_twfe.csv" if V2SET else "q24/q24_twfe.csv"))


def demean(cols, ui, gi, tol=1e-11, it=5000):
    """Alternating projections: unit FE and group FE (group = wave, island x wave or province x wave)."""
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
    assert S.prov.notna().all() and S.kab.notna().all()
    Q["prov"], Q["kab"] = S.prov.astype(str).to_numpy(), S.kab.astype(str).to_numpy()
    Q["pulau"] = [PULAU[p_[0]] for p_ in Q.prov]
    SD = {k: Q[f"G_{k}"].std(ddof=1) for k in IDX}             # population panel SD (as q24)
    Q = Q.merge(UW, on=["unit11_id", "wave"], how="left", validate="1:1")
    log.info(f"{pop}: {Q.unit11_id.nunique():,} units, {Q.kab.nunique()} districts")
    for oc in ["y"] + OUTC:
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
                                n_satuan=d.unit11_id.nunique(), n_kab=NG, rata=float(d[oc].mean()), indeks=k, nama_indeks=IDX[k],
                                spek=sp, efek_tetap=SPECS[sp], b=b, se_kab=se, p_t_kab=p, ci_bawah=lo, ci_atas=hi))
                if oc == "y":                                   # C1 gate against q24
                    r = Q24[(Q24.populasi == pop) & (Q24.indeks == k) & (Q24.spek == sp)].iloc[0]
                    cek(f"C1 {pop} {k} spek {sp} y = q24", f"b {b:.8f} vs {r.b:.8f}; se {se:.8f} vs {r.se_kab:.8f}",
                        abs(b - r.b) < 1e-8 and abs(se - r.se_kab) < 1e-7)

D = pd.DataFrame(RES)
D = D[D.luaran != "y"].copy()
D["pct_rata"] = 100 * D.b / D.rata
D["q_bh"] = np.nan
for _, g in D.groupby(["populasi", "indeks", "spek"]):
    p = g.p_t_kab.to_numpy()
    o = np.argsort(p)
    q = np.minimum.accumulate((p[o] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]
    D.loc[g.index[o], "q_bh"] = np.minimum(q, 1)
D["bintang"] = np.where(D.p_t_kab < 0.01, "***", np.where(D.p_t_kab < 0.05, "**", np.where(D.p_t_kab < 0.10, "*", "")))
D.to_csv(OUT / "q25_hasil.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "q25_cek.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 400):
    sel = D[(D.indeks == "PGA_SM") & (D.spek == 2)]
    log.info("LOCKED SUMMARY (index 9, F2):\n" + sel[["populasi", "luaran", "gelombang", "rata", "b", "bintang", "se_kab",
                                                       "p_t_kab", "q_bh", "pct_rata"]].round(4).to_string(index=False))
log.info(f"checks: {len(CEK)} passed; rows {len(D):,}")
for f in ("hasil", "cek", "cakupan_desa", "kode"):
    log.info(f"output q25_{f}.csv sha256 {K.sha256(OUT / f'q25_{f}.csv')}")
log.info("# done (D145)")
