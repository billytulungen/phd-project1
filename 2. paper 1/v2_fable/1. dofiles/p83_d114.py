"""
p83_d114.py  (v2_fable; deviations D114 and D114a, logged BEFORE this code; EXPLORATORY; the main measure stays A, D113)
-----------
Sensitivity of the main models to the exposure measure: candidates P (PuSGeN GMPE ensemble + Worden 2012) and A-Mw
(Allen with PuSGeN Mw conversion) of D113, against candidate A (p78).
  Indices: the source of p82_ukuran_pusgen.py is executed from the top to the observed index and its mu segment
           (2,000 S3 draws, seed 20261210), unchanged except the log and its output folders, which are redirected to a
           temporary folder (no p82 file is overwritten). Observed G, N, L, K and mu must equal p82_indeks_pusgen.parquet.
  Models : M1 (G), M2 (N, L), M4a (K), M4b (G, K); spec 1 unit + wave, spec 2 unit + province x wave (province
           corrected, D109); regressors (X - mu) / SD, SD of the observed 2011-2024 term of that candidate.
  Gate   : candidate A recomputed here (p76 Paparan, mu of p74) must give b and district-clustered SE = p78_utama.csv
           (S3) before any RI.
  RI     : A-Mw and P share one S3 stream on the Mw catalogue (seed 20261212), each with its own kernel; 5,000 draws for
           2011-2024, the first 1,000 for the models without the 2021 wave. A without 2021 (comparison only): first
           1,000 draws of the S3 stream on the wide catalogue (seed 20261212). Method A, sets inverted and rounded
           outwards one grid step, stars from the RI p-value, MDE = 2.8 x SD of the D87 null.
Output: 5. output/tables/p83_{1_utama,2_tanpa_2021,skala,catatan,cek}.csv (aggregates only, no unit identifiers);
        2. log/p83_d114.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p83_d114.py"   (smoke: P83_SMOKE=1 P83_OUT=dir)
"""
import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p76_umum as E  # noqa: E402
import p77_umum as E7  # noqa: E402

K, N, NW5, B11, SPECS = E.K, E.N, E.NW5, E.B11, E.SPECS
SMOKE = os.environ.get("P83_SMOKE", "0") == "1"
log = K.get_log("p83_d114" + ("_smoke" if SMOKE else ""))
NRI, NRI3 = (30, 20) if SMOKE else (5000, 1000)
SEED_MU, SEED_RI = 20261210, 20261212
OUT = Path(os.environ["P83_OUT"]) if SMOKE else K.TAB
KEEP = ("G", "N", "L", "K")
CAND = ("AMw", "P")
NAMA = {"A": "A", "AMw": "A-Mw", "P": "P"}
CEK, NOTE = [], []
T_START = time.time()


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "p83_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=str(nilai), keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")
    pd.DataFrame(NOTE).to_csv(OUT / "p83_catatan.csv", index=False)


log.info(f"EXPLORATORY (D114/D114a): {N:,} units, mean y {E.Y.mean():.4f}; RI {NRI} (without 2021: first {NRI3}); smoke={SMOKE}")
KOR = E7.koreksi_provinsi()
cek("C0 province correction of D109", KOR, KOR["n_dikoreksi"] == 9 and (E.PROV != 0).all())
assert not np.isnan(E.Y).any()

# ── candidate A with the p76 engine (the machinery gate) ────────────────────────────────────────────────────
PAP = E.Paparan(E.KA, lengkap=True)
sub = lambda D: {k: D[k] for k in KEEP}                             # noqa: E731
OBS = {"A": sub(PAP.ukur(E.tq))}
P74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "G", "N", "L", "K", "mu_G", "mu_N", "mu_L", "mu_NL", "mu_K"])
piv = lambda df, c: df.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=B11).to_numpy()   # noqa: E731
e_ = max(np.abs(OBS["A"][k] - piv(P74, k)).max() for k in KEEP)
cek("C1 A observed G, N, L, K (p76 Paparan) = p74_indeks_lebar.parquet (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
MU = {"A": {k: piv(P74, "mu_" + k) for k in ("G", "N", "L", "NL", "K")}}

# ── A-Mw and P: the p82 source executed up to the observed index and its mu segment ────────────────────────
P82 = (HERE / "p82_ukuran_pusgen.py").read_text()
REPL = {'SMOKE = os.environ.get("P82_SMOKE", "0") == "1"': "SMOKE = False",
        'log = K.get_log("p82_ukuran_pusgen" + ("_smoke" if SMOKE else ""))': "log = LOG83",
        'OUT_TAB = Path(os.environ["P82_OUT"]) if SMOKE else K.TAB': "OUT_TAB = SCR82",
        'OUT_CLEAN = Path(os.environ["P82_OUT"]) if SMOKE else K.CLEAN': "OUT_CLEAN = SCR82"}
END = "# check against p74 (candidate A)"
assert P82.count(END) == 1 and all(P82.count(a) == 1 for a in REPL)
src = P82[:P82.index(END)]
for a, b in REPL.items():
    src = src.replace(a, b)
TD = tempfile.TemporaryDirectory()
g82 = {"__name__": "p82_exec", "__file__": str(HERE / "p82_ukuran_pusgen.py"), "LOG83": log, "SCR82": Path(TD.name)}
log.info(f"executing p82 source (top to its mu segment), p82 outputs redirected to a temporary folder")
exec(compile(src, "p82_ukuran_pusgen_segment", "exec"), g82)
assert np.array_equal(g82["S"]["uid"], E.S["uid"])
ukur82, ME82 = g82["ukur"], g82["ME"]
for c in CAND:
    OBS[c] = sub(g82["OBS"][c])
    MU[c] = {k: g82["MU"][c][k] for k in ("G", "N", "L", "NL", "K")}
Q82 = pd.read_parquet(K.CLEAN / "p82_indeks_pusgen.parquet")
dO = {c: max(float(np.abs(OBS[c][k] - piv(Q82, f"{k}_{c}")).max()) for k in KEEP) for c in CAND}
cek("C2 observed G, N, L, K of A-Mw and P = p82_indeks_pusgen.parquet (max |diff|)", {NAMA[c]: f"{v:.1e}" for c, v in dO.items()}, max(dO.values()) < 1e-10)
dM = {c: max(float(np.abs(g82["MU"][c][k] - piv(Q82, f"mu_{k}_{c}")).max()) for k in ("G", "N", "L", "NL", "K")) for c in ("A",) + CAND}
dMA = max(float(np.abs(g82["MU"]["A"][k] - MU["A"][k]).max()) for k in ("G", "N", "L", "NL", "K"))
cek("C3 mu G, N, L, NL, K recomputed here (2,000 S3, seed 20261210) = p82 parquet mu for A, A-Mw, P; and A = p74 (max |diff|)",
    f"{ {NAMA[c]: f'{v:.1e}' for c, v in dM.items()} }; A vs p74 {dMA:.1e}", max(max(dM.values()), dMA) < 1e-10)
dA = max(float(np.abs(g82["OBS"]["A"][k] - OBS["A"][k]).max()) for k in KEEP)
cek("C4 A observed from the p82 chain = A from the p76 engine (max |diff|)", f"{dA:.1e}", dA < 1e-10)
dG = {c: float(np.abs(OBS[c]["G"] - OBS[c]["N"] - OBS[c]["L"]).max()) for c in OBS}
cek("C5 G = N + L (max |diff|)", {NAMA[c]: f"{v:.1e}" for c, v in dG.items()}, max(dG.values()) < 1e-12)
assert all(not np.isnan(v).any() for c in OBS for v in list(OBS[c].values()) + list(MU[c].values()))
note("katalog", f"lebar (A) {E.NQ:,} gempa; Mw (A-Mw, P) {len(g82['EM']):,} gempa",
     f"rangkaian katalog Mw {np.unique(g82['EM'].seq).size:,}; pasangan kernel MMI > 5: A {g82['KER']['A'].nnz:,}, A-Mw {g82['KER']['AMw'].nnz:,}, P {g82['KER']['P'].nnz:,}")

# ── scales, terms, samples ──────────────────────────────────────────────────────────────────────────────────
SD, TO, EO = {}, {}, {}
SK = []
for c in ("A",) + CAND:
    SD[c] = E.skala(OBS[c])
    TO[c], EO[c] = E.suku(OBS[c], MU[c], SD[c]), E.harap(MU[c], SD[c])
    for k in KEEP:
        SK.append(dict(kandidat=NAMA[c], suku=k, sd=SD[c][k], rata_teramati=OBS[c][k].mean(), rata_mu=MU[c][k].mean(),
                       pangsa_positif=(OBS[c][k] > 0).mean(), rata_teramati_tanpa_2021=OBS[c][k][:, [0, 1, 2, 4]].mean()))
SKdf = pd.DataFrame(SK)
SKdf.to_csv(OUT / "p83_skala.csv", index=False)
log.info("scales:\n" + SKdf.round(4).to_string(index=False))
P78S = pd.read_csv(K.TAB / "p78_skala.csv").set_index("suku").sd
e_ = max(abs(SD["A"][k] - P78S[k]) for k in KEEP)
cek("C6 SD of A here = p78_skala.csv (max |diff|)", f"{e_:.1e}", e_ < 1e-12)

ALL = E.Sampel("semua")
NO21 = E.Sampel("tanpa gelombang 2021", cols=[0, 1, 2, 4])
for s_ in (ALL, NO21):
    note(f"sampel {s_.nama}", s_.nobs, f"satuan {s_.n:,}, gelombang {[B11[c] for c in s_.cols]}, kabupaten {s_.NG}, rata-rata y {s_.ybar:.4f}")
MODELS = {"M1 G": ["G"], "M2 N, L": ["N", "L"], "M4a K": ["K"], "M4b G, K": ["G", "K"]}
KEYS = sorted({k for ks in MODELS.values() for k in ks})
SMP = {"2011-2024": ALL, "tanpa gelombang 2021": NO21}
EST = {}
for c in ("A",) + CAND:
    for sn, s_ in SMP.items():
        for sp, fe in SPECS.items():
            t_, e_ = s_.dms(TO[c], fe, KEYS), s_.dms(EO[c], fe, KEYS)
            for mn, ks in MODELS.items():
                EST[c, sn, sp, mn] = s_.Est(mn, sp, ks, t_, e_, s_.yt[fe])

# gate: A on 2011-2024 = p78 (b and SE), A without 2021 = p77b (b and SE, M1, M2, M4a)
P78 = pd.read_csv(K.TAB / "p78_utama.csv")
P78 = P78[(P78.skema == "S3") & P78.model.isin(list(MODELS))].copy()
dmax, n_ = 0.0, 0
for (c, sn, sp, mn), est in EST.items():
    if c == "A" and sn == "2011-2024":
        for j, k in enumerate(est.keys):
            r = P78[(P78.model == mn) & (P78.spek == sp) & (P78.koef == E.LAB[k])]
            assert len(r) == 1, (mn, sp, k)
            dmax, n_ = max(dmax, abs(est.bh[j] - r.b.iloc[0]), abs(np.sqrt(est.V[j, j]) - r.se_kab.iloc[0])), n_ + 2
cek("C7 GATE: A recomputed here, M1, M2, M4a, M4b specs 1 and 2 = p78_utama.csv (S3): b and district-clustered SE (max |diff|)",
    f"{dmax:.1e} over {n_} values", dmax < 1e-12 and n_ == 2 * len(P78))
P77B = pd.read_csv(K.TAB / "p77_b_estimasi.csv")
P77B = P77B[(P77B.bagian == "1 leave-one-wave-out") & (P77B.varian == "tanpa gelombang 2021")]
dmax, n_ = 0.0, 0
for (c, sn, sp, mn), est in EST.items():
    if c == "A" and sn == "tanpa gelombang 2021" and mn != "M4b G, K":
        for j, k in enumerate(est.keys):
            r = P77B[(P77B.model == mn) & (P77B.spek == sp) & (P77B.koef == E.LAB[k])]
            assert len(r) == 1, (mn, sp, k)
            dmax, n_ = max(dmax, abs(est.bh[j] - r.b.iloc[0]), abs(np.sqrt(est.V[j, j]) - r.se_kab.iloc[0])), n_ + 2
cek("C8 A without 2021 here, M1, M2, M4a specs 1 and 2 = p77_b_estimasi.csv (leave-one-wave-out, without 2021): b and SE (max |diff|)",
    f"{dmax:.1e} over {n_} values", dmax < 1e-10 and n_ == 16)
for (c, sn, sp, mn), est in EST.items():
    if c != "A" or sn != "2011-2024":
        log.info(f"observed {NAMA[c]:4s} | {sn:20s} | {sp:9s} | {mn:9s} | b " + ", ".join(f"{k} {est.bh[j]:+.4f} (SE {np.sqrt(est.V[j, j]):.4f})" for j, k in enumerate(est.keys)))

COLS = ["kandidat", "sampel", "sumber", "model", "spek", "koef", "satuan", "b", "bintang", "pct_rata", "p_ri", "lo_ri_A", "hi_ri_A", "p_ri_B", "lo_ri_B",
        "hi_ri_B", "se_kab", "lo_kab", "hi_kab", "p_t_kab", "sd_nol_d87", "mde_pp", "mde_pct", "ri_tepi_grid_A", "ri_tepi_grid_B", "rata_y", "n_satuan",
        "n_kab", "n_tarikan"]


def tabel(cands: tuple, sn: str, sumber: str) -> list:
    R = []
    for (c, s2, sp, mn), est in EST.items():
        if c in cands and s2 == sn:
            for r in E.rapikan(est.rows(E.LAB, E.UNI), "A"):
                R.append(dict(kandidat=NAMA[c], sampel=sn, sumber=sumber, rata_y=SMP[sn].ybar, **r))
    return R


def simpan(df: pd.DataFrame, nama: str) -> None:
    df = df[COLS]
    df.to_csv(OUT / f"p83_{nama}.csv", index=False)
    with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 300, "display.max_colwidth", 50):
        log.info(f"table p83_{nama}.csv:\n" + df[["kandidat", "model", "spek", "koef", "b", "bintang", "pct_rata", "p_ri", "lo_ri_A", "hi_ri_A", "se_kab",
                                                 "mde_pct", "n_tarikan"]].round(4).to_string(index=False))


def progress(tag: str, b: int, n: int) -> None:
    if (b + 1) % 250 == 0 or b + 1 == n:
        log.info(f"  RI {tag}: {b + 1}/{n} draws, {time.time() - T_START:.0f} s since start")


# ═══ RI 1: A without 2021 (wide-catalogue S3 stream, first NRI3 draws) ═══════════════════════════════════════
rng = np.random.default_rng(SEED_RI)
for b in range(NRI3):
    T = E.suku(sub(PAP.ukur(E.DRAW["S3"](rng))), MU["A"], SD["A"])
    for sp, fe in SPECS.items():
        t4 = NO21.dms(T, fe, KEYS)
        for mn in MODELS:
            EST["A", "tanpa gelombang 2021", sp, mn].add(t4)
    progress("A, without 2021", b, NRI3)
TA21 = tabel(("A",), "tanpa gelombang 2021", f"dihitung di sini (aliran S3 katalog lebar, {NRI3} tarikan pertama)")

# ═══ RI 2: A-Mw and P (one S3 stream on the Mw catalogue) ════════════════════════════════════════════════════
draw_mw = ME82["AMw"]["draw"]
assert ME82["P"] is ME82["AMw"]
rng = np.random.default_rng(SEED_RI)
for b in range(NRI):
    t = draw_mw(rng)
    for c in CAND:
        T = E.suku(sub(ukur82(c, t)), MU[c], SD[c])
        for sp, fe in SPECS.items():
            t_ = ALL.dms(T, fe, KEYS)
            for mn in MODELS:
                EST[c, "2011-2024", sp, mn].add(t_)
            if b < NRI3:
                t4 = NO21.dms(T, fe, KEYS)
                for mn in MODELS:
                    EST[c, "tanpa gelombang 2021", sp, mn].add(t4)
    if b + 1 == NRI3:
        simpan(pd.DataFrame(TA21 + tabel(CAND, "tanpa gelombang 2021", f"dihitung di sini (aliran S3 katalog Mw, {NRI3} tarikan pertama)")), "2_tanpa_2021")
    progress("A-Mw and P", b, NRI)

# ── 2011-2024 table: A read from p78, A-Mw and P computed here ───────────────────────────────────────────────
RA = P78.assign(kandidat="A", sampel="2011-2024", sumber="dibaca dari p78_utama.csv (S3)", rata_y=ALL.ybar).drop(columns=["skema", "p_ri_A"])
RA["bintang"] = RA.bintang.fillna("")                               # empty star cells are read back as missing
UT = pd.concat([RA, pd.DataFrame(tabel(CAND, "2011-2024", f"dihitung di sini (aliran S3 katalog Mw, {NRI} tarikan)"))], ignore_index=True)
simpan(UT, "1_utama")
pd.DataFrame(CEK).to_csv(OUT / "p83_cek.csv", index=False)
pd.DataFrame(NOTE).to_csv(OUT / "p83_catatan.csv", index=False)
TD.cleanup()
for f in ("1_utama", "2_tanpa_2021", "skala", "catatan", "cek"):
    log.info(f"output p83_{f}.csv  sha256 {K.sha256(OUT / f'p83_{f}.csv')}")
log.info(f"# done (D114) in {time.time() - T_START:.0f} s")
