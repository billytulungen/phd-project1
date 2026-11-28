"""
p86_d118.py  (v2_fable; deviation D118, logged BEFORE this code; EXPLORATORY)
-----------
Sensitivity package after the external review on measurement exogeneity versus identifying variation. Measure P (D115).
  (a) M3 (N, L, H~) with P; H = (N - mu_N)(L - mu_L), recentred with E[H] = mu_NL - mu_N mu_L (p76_umum.harap)
  (b) Borusyak-Hull IV: G/SD instrumented by (G - mu_G)/SD; first stage pi and clustered F; RI p of the sharp null = M1
  (c) reference rock: P kernel rebuilt with Vs30 = 760 m/s at every unit (same quakes, ruptures, GMPEs, Worden, 700 km)
  (d) half-life 3 and 12 years on the P kernel (age weights, decay of L between waves and K follow h)
  Models M1, M2, M3, M4a, specs 1 and 2; mu 2,000 S3 draws on the Mw catalogue (seed 20261210); RI one S3 stream on the
  Mw catalogue (seed 20261212), 5,000 draws, each draw used by every variant; without 2021: the first 1,000 draws.
  GATE: P M1, M2, M4a here = p83_1_utama.csv and p83_2_tanpa_2021.csv rows of P (same stream): b, SE, p RI identical.
Output: 5. output/tables/p86_{1_hasil,2_iv,skala,catatan,cek}.csv (aggregates only); 2. log/p86_d118.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p86_d118.py"   (smoke: P86_SMOKE=1 P86_OUT=dir)
"""
import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p76_umum as E  # noqa: E402
import p77_umum as E7  # noqa: E402

K, N, NW5, B11, SPECS = E.K, E.N, E.NW5, E.B11, E.SPECS
SMOKE = os.environ.get("P86_SMOKE", "0") == "1"
log = K.get_log("p86_d118" + ("_smoke" if SMOKE else ""))
NRI, NRI3, NMU = (30, 20, 2000) if SMOKE else (5000, 1000, 2000)
SEED_MU, SEED_RI = 20261210, 20261212
OUT = Path(os.environ["P86_OUT"]) if SMOKE else K.TAB
KEEP = ("G", "N", "L", "K")
VAR = {"P": "P (dasar: Vs30 USGS, half-life 6)", "P760": "P, Vs30 760 m/s semua satuan", "Ph3": "P, half-life 3 tahun", "Ph12": "P, half-life 12 tahun"}
HV = {"P": 6.0, "P760": 6.0, "Ph3": 3.0, "Ph12": 12.0}
CEK, NOTE = [], []
T_START = time.time()


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "p86_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=str(nilai), keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")
    pd.DataFrame(NOTE).to_csv(OUT / "p86_catatan.csv", index=False)


log.info(f"EXPLORATORY (D118): {N:,} units, mean y {E.Y.mean():.4f}; RI {NRI} (without 2021: first {NRI3}); mu {NMU}; smoke={SMOKE}")
KOR = E7.koreksi_provinsi()
cek("C0 province correction of D109", KOR, KOR["n_dikoreksi"] == 9 and (E.PROV != 0).all())
assert not np.isnan(E.Y).any()

# ── the p82 source executed up to its check against p74 (as p83) ────────────────────────────────────────────
P82 = (HERE / "p82_ukuran_pusgen.py").read_text()
REPL = {'SMOKE = os.environ.get("P82_SMOKE", "0") == "1"': "SMOKE = False",
        'log = K.get_log("p82_ukuran_pusgen" + ("_smoke" if SMOKE else ""))': "log = LOG86",
        'OUT_TAB = Path(os.environ["P82_OUT"]) if SMOKE else K.TAB': "OUT_TAB = SCR82",
        'OUT_CLEAN = Path(os.environ["P82_OUT"]) if SMOKE else K.CLEAN': "OUT_CLEAN = SCR82"}
END = "# check against p74 (candidate A)"
assert P82.count(END) == 1 and all(P82.count(a) == 1 for a in REPL)
src = P82[:P82.index(END)]
for a, b in REPL.items():
    src = src.replace(a, b)
TD = tempfile.TemporaryDirectory()
g = {"__name__": "p82_exec", "__file__": str(HERE / "p82_ukuran_pusgen.py"), "LOG86": log, "SCR82": Path(TD.name)}
log.info("executing p82 source (top to its mu segment), p82 outputs redirected to a temporary folder")
exec(compile(src, "p82_ukuran_pusgen_segment", "exec"), g)
assert np.array_equal(g["S"]["uid"], E.S["uid"])
ME, EM, RP, KP, THR = g["ME"]["P"], g["EM"], g["RP"], g["KER"]["P"], g["THR"]
cB, cP, EN = g["cB"], g["cP"], g["EN"]
piv = lambda df, c: df.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=B11).to_numpy()   # noqa: E731
Q82 = pd.read_parquet(K.CLEAN / "p82_indeks_pusgen.parquet")

# ── (c) P kernel at Vs30 = 760 m/s ──────────────────────────────────────────────────────────────────────────
ulon, ulat = np.degrees(g["S"]["lon_r"]), np.degrees(g["S"]["lat_r"])
SC760 = g["uniq_sites"](ulon, ulat, np.full(N, 760.0))
pi_, pj_, pm_ = [], [], []
t0 = time.time()
for j in range(len(EM)):
    sids, rr_, lp = g["gmpe_all"](RP.loc[EM.id.iloc[j]], SC760)
    if len(sids):
        mmi = g["worden"](lp.mean(0))
        ok = mmi > THR
        if ok.any():
            pi_.append(sids[ok]), pj_.append(np.full(ok.sum(), j)), pm_.append(mmi[ok])
K760 = sparse.csr_matrix((np.concatenate(pm_) - THR, (np.concatenate(pi_), np.concatenate(pj_))), shape=(N, len(EM)))
log.info(f"P760 kernel in {time.time() - t0:.0f} s: {K760.nnz:,} pairs MMI > 5 (P with USGS Vs30: {KP.nnz:,})")
note("kernel", f"P {KP.nnz:,} pasangan MMI > 5; P760 {K760.nnz:,}", f"median Vs30 USGS satuan {np.median(g['UV']):.0f} m/s; "
     f"pangsa satuan dengan Vs30 USGS < 760: {(g['UV'] < 760).mean():.4f}")
P74 = (HERE / "p74_indeks_lebar.py").read_text()
SRC_GNL = P74[P74.index("def gnl(KK"):P74.index("OLD = gnl(")]
SRC_FREK = P74[P74.index("def frek(Wg"):P74.index("def ukur(t")]


def mesin_varian(KK, h):
    dec = 2.0 ** (-(EN[cB] - EN[cP]) / 365.25 / h)
    ns = dict(np=np, DEC=dec, cB=cB)
    exec(compile(SRC_GNL, "p74_gnl", "exec"), ns)
    coo = KK.tocoo()
    kern = ME["Kern"](coo.row.astype(np.int64), coo.col.astype(np.int64), coo.data, N)
    nf = dict(np=np, N=N, NW5=NW5, cB=cB, kern=kern, GST=np.flatnonzero(np.r_[True, np.diff(kern.gid) > 0]))
    exec(compile(SRC_FREK, "p74_frek", "exec"), nf)
    gnl, frek = ns["gnl"], nf["frek"]

    def ukur(t):
        Wg, Wn = ME["w_gmpe"](t, h), ME["w_new"](t)
        d = gnl(KK, Wg, Wn)
        d["NL"], d["K"] = d["N"] * d["L"], frek(Wg)
        return d
    return ukur


UK = {"P": mesin_varian(KP, 6.0), "P760": mesin_varian(K760, 6.0), "Ph3": mesin_varian(KP, 3.0), "Ph12": mesin_varian(KP, 12.0)}
OBS = {v: UK[v](ME["tq"]) for v in VAR}
e_ = max(float(np.abs(OBS["P"][k] - g["OBS"]["P"][k]).max()) for k in ("G", "N", "L", "NL", "K"))
cek("C1 P rebuilt here (h = 6, own gnl/frek) = p82 chain observed P (max |diff|)", f"{e_:.1e}", e_ < 1e-12)
e_ = max(float(np.abs(OBS["P"][k] - piv(Q82, f"{k}_P")).max()) for k in KEEP)
cek("C2 observed G, N, L, K of P = p82_indeks_pusgen.parquet (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
dG = {v: float(np.abs(OBS[v]["G"] - OBS[v]["N"] - OBS[v]["L"]).max()) for v in VAR}
cek("C3 G = N + L for every variant (max |diff|)", {v: f"{x:.1e}" for v, x in dG.items()}, max(dG.values()) < 1e-12)

# ── mu: P from the p82 chain; variants from the same S3 stream (seed 20261210) ──────────────────────────────
MS = ("G", "N", "L", "NL", "K")
MU = {"P": {k: g["MU"]["P"][k] for k in MS}}
e_ = max(float(np.abs(MU["P"][k] - piv(Q82, f"mu_{k}_P")).max()) for k in MS)
cek("C4 mu G, N, L, NL, K of P from the p82 chain = p82 parquet (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
VV = ("P760", "Ph3", "Ph12")
for v in VV:
    MU[v] = {k: np.zeros((N, NW5)) for k in MS}
rng, accP = np.random.default_rng(SEED_MU), {k: np.zeros((N, NW5)) for k in MS}
for b in range(NMU):
    t = ME["draw"](rng)
    for v in ("P",) + VV:
        D = UK[v](t)
        tgt = accP if v == "P" else MU[v]
        for k in MS:
            tgt[k] += D[k]
    if (b + 1) % 250 == 0:
        log.info(f"  mu: {b + 1}/{NMU}, {time.time() - T_START:.0f} s")
for v in VV:
    for k in MS:
        MU[v][k] /= NMU
e_ = max(float(np.abs(accP[k] / NMU - MU["P"][k]).max()) for k in MS)
cek("C5 mu of P recomputed here from the same stream = p82 chain mu (max |diff|; proves the stream is the p82 one)", f"{e_:.1e}", e_ < 1e-10)

SD, TO, EO, SK = {}, {}, {}, []
for v in VAR:
    SD[v] = E.skala({k: OBS[v][k] for k in KEEP})
    TO[v], EO[v] = E.suku({k: OBS[v][k] for k in KEEP}, MU[v], SD[v]), E.harap(MU[v], SD[v])
    for k in KEEP:
        SK.append(dict(varian=v, suku=k, sd=SD[v][k], rata_teramati=OBS[v][k].mean(), rata_mu=MU[v][k].mean(), pangsa_positif=(OBS[v][k] > 0).mean(),
                       kor_G_dengan_P=np.corrcoef(OBS[v][k].ravel(), OBS["P"][k].ravel())[0, 1]))
    SK.append(dict(varian=v, suku="H (harapan, rata-rata)", sd=SD[v]["H"], rata_mu=float((MU[v]["NL"] - MU[v]["N"] * MU[v]["L"]).mean())))
pd.DataFrame(SK).to_csv(OUT / "p86_skala.csv", index=False)
log.info("scales:\n" + pd.DataFrame(SK).round(4).to_string(index=False))
P83S = pd.read_csv(K.TAB / "p83_skala.csv")
e_ = max(abs(SD["P"][k] - P83S[(P83S.kandidat == "P") & (P83S.suku == k)].sd.iloc[0]) for k in KEEP)
cek("C6 SD of P here = p83_skala.csv (max |diff|)", f"{e_:.1e}", e_ < 1e-12)

ALL = E.Sampel("semua")
NO21 = E.Sampel("tanpa gelombang 2021", cols=[0, 1, 2, 4])
SMP = {"2011-2024": ALL, "tanpa gelombang 2021": NO21}
MODELS = {"M1 G": ["G"], "M2 N, L": ["N", "L"], "M3 N, L, H": ["N", "L", "H"], "M4a K": ["K"]}
KEYS = ["G", "N", "L", "H", "K"]
EST = {}
for v in VAR:
    for sn, s_ in SMP.items():
        for sp, fe in SPECS.items():
            t_, e_ = s_.dms(TO[v], fe, KEYS), s_.dms(EO[v], fe, KEYS)
            for mn, ks in MODELS.items():
                EST[v, sn, sp, mn] = s_.Est(mn, sp, ks, t_, e_, s_.yt[fe])

# ── (b) Borusyak-Hull IV on P (observed fit; inference: clustered SE and the RI p of the sharp null = M1) ─────
IV = []
for sn, s_ in SMP.items():
    GI = np.repeat(np.unique(E.KAB[s_.rows], return_inverse=True)[1], s_.w)
    NG = int(GI.max()) + 1
    for sp, fe in SPECS.items():
        gt = s_.dm(TO["P"]["G"], fe)                                # endogenous: G / SD, demeaned
        z = gt - s_.dm(EO["P"]["G"], fe)                            # instrument: (G - mu) / SD, demeaned
        y = s_.yt[fe]
        assert len(GI) == len(y)
        zz, zg, zy = z @ z, z @ gt, z @ y
        pi, biv, brf = zg / zz, zy / zg, zy / zz
        v_ = gt - pi * z
        se_pi = np.sqrt((np.bincount(GI, z * v_) ** 2).sum() / zz ** 2 * NG / (NG - 1))
        u = y - biv * gt
        se_iv = np.sqrt((np.bincount(GI, z * u) ** 2).sum() / zg ** 2 * NG / (NG - 1))
        tq = stats.t.ppf(0.975, NG - 1)
        IV.append(dict(sampel=sn, spek=sp, b_iv=biv, se_iv_kab=se_iv, lo_iv_kab=biv - tq * se_iv, hi_iv_kab=biv + tq * se_iv,
                       p_t_iv_kab=float(2 * stats.t.sf(abs(biv / se_iv), NG - 1)), pi_tahap_pertama=pi, se_pi_kab=se_pi, F_kab=(pi / se_pi) ** 2,
                       b_bentuk_tereduksi=brf, n_kab=NG, rata_y=s_.ybar, satuan="pp per SD(G) P"))
        e1 = abs(brf - EST["P", sn, sp, "M1 G"].bh[0])
        cek(f"C7 IV reduced form = M1 b ({sn}, {sp})", f"{e1:.1e}", e1 < 1e-10)

COLS = ["varian", "sampel", "model", "spek", "koef", "satuan", "b", "bintang", "pct_rata", "p_ri", "lo_ri_A", "hi_ri_A", "p_ri_B", "se_kab", "lo_kab",
        "hi_kab", "p_t_kab", "mde_pct", "ri_tepi_grid_A", "rata_y", "n_satuan", "n_kab", "n_tarikan"]


def tabel(sn: str) -> list:
    R = []
    for (v, s2, sp, mn), est in EST.items():
        if s2 == sn:
            for r in E.rapikan(est.rows(E.LAB, E.UNI), "A"):
                R.append(dict(varian=v, sampel=sn, rata_y=SMP[sn].ybar, **r))
    return R


def gate(df: pd.DataFrame, ref: pd.DataFrame, tag: str) -> None:
    ref = ref[(ref.kandidat == "P")]
    dmax, n_ = 0.0, 0
    for _, r in ref.iterrows():
        m = df[(df.varian == "P") & (df.model == r.model) & (df.spek == r.spek) & (df.koef == r.koef)]
        if r.model not in MODELS:
            continue
        assert len(m) == 1, (r.model, r.spek, r.koef)
        dmax = max(dmax, abs(m.b.iloc[0] - r.b), abs(m.se_kab.iloc[0] - r.se_kab), abs(m.p_ri.iloc[0] - r.p_ri))
        n_ += 1
    cek(f"C8 GATE {tag}: P M1, M2, M4a here = p83 (b, SE, p RI; max |diff|)", f"{dmax:.1e} over {n_} coefficients", dmax < 1e-12 and n_ == 8,
        "smoke: p RI compared on few draws" if SMOKE else "")


def progress(b: int, n: int) -> None:
    if (b + 1) % 250 == 0 or b + 1 == n:
        log.info(f"  RI: {b + 1}/{n} draws, {time.time() - T_START:.0f} s since start")


rng = np.random.default_rng(SEED_RI)
for b in range(NRI):
    t = ME["draw"](rng)
    for v in VAR:
        T = E.suku({k: v_ for k, v_ in UK[v](t).items() if k in KEEP}, MU[v], SD[v])
        for sp, fe in SPECS.items():
            t_ = ALL.dms(T, fe, KEYS)
            for mn in MODELS:
                EST[v, "2011-2024", sp, mn].add(t_)
            if b < NRI3:
                t4 = NO21.dms(T, fe, KEYS)
                for mn in MODELS:
                    EST[v, "tanpa gelombang 2021", sp, mn].add(t4)
    if b + 1 == NRI3:
        T3 = pd.DataFrame(tabel("tanpa gelombang 2021"))
        if not SMOKE:
            gate(T3, pd.read_csv(K.TAB / "p83_2_tanpa_2021.csv"), "without 2021")
    progress(b, NRI)

HS = pd.concat([pd.DataFrame(tabel("2011-2024")), T3], ignore_index=True)
if not SMOKE:
    gate(HS[HS.sampel == "2011-2024"], pd.read_csv(K.TAB / "p83_1_utama.csv"), "2011-2024")
HS = HS[COLS]
HS.to_csv(OUT / "p86_1_hasil.csv", index=False)
IVD = pd.DataFrame(IV)
for sn in SMP:                                                      # RI p of the sharp null beta = 0 is the M1 (reduced-form) RI p
    for sp in SPECS:
        r = HS[(HS.varian == "P") & (HS.sampel == sn) & (HS.spek == sp) & (HS.model == "M1 G")].iloc[0]
        IVD.loc[(IVD.sampel == sn) & (IVD.spek == sp), ["p_ri_nol", "bintang", "n_tarikan"]] = [r.p_ri, r.bintang, r.n_tarikan]
IVD.to_csv(OUT / "p86_2_iv.csv", index=False)
with pd.option_context("display.width", 300, "display.max_columns", 30, "display.max_rows", 300):
    log.info("p86_1_hasil.csv:\n" + HS[["varian", "sampel", "model", "spek", "koef", "b", "bintang", "p_ri", "lo_ri_A", "hi_ri_A", "se_kab", "mde_pct"]].round(4).to_string(index=False))
    log.info("p86_2_iv.csv:\n" + IVD.round(4).to_string(index=False))
TD.cleanup()
for f in ("1_hasil", "2_iv", "skala", "catatan", "cek"):
    log.info(f"output p86_{f}.csv  sha256 {K.sha256(OUT / f'p86_{f}.csv')}")
log.info(f"# done (D118) in {time.time() - T_START:.0f} s")
