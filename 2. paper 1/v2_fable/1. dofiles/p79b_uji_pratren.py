"""
p79b_uji_pratren.py  (v2_fable; deviations D110, D110a and D110b, logged BEFORE this code; EXPLORATORY)
-------------------
Pre-trend tests with PODES 2005 and 2008 (the main estimation stays 2011-2024; nothing here is a main estimate).
Wide catalogue, candidate A, schedule v2, province code corrected (D109). Exposure on seven waves:
   G_t = Allen stock at E_t (2005-05-01, 2008-04-24, 2011, ..., 2024), quakes since 2000;
   N_t = shaking of quakes in [E_{t-1}, E_t), decayed to E_t (t >= 2008); N_2005 := G_2005 (no earlier date; flagged);
   mu from 2,000 catalogues (S3, seed 20261210), checked against p74 on 2011-2024; scales = the main SDs (2011-2024).
RI: 5,000 catalogues (seed 20261212), method A, sets rounded outwards, stars from the RI p-value.
  TEST 1  balance of the pre-panel outcomes (y2008, y2005, y2008 - y2005; in pp) on G~_t, N~_t, L~_t (one regressor
          each) and on (N~_t, L~_t) jointly, for every wave t in 2011..2024 and pooled, with and without province
          effects; joint test over waves = sum of the per-wave partial R2.
  TEST 2  future-shock placebo on the 2005-2021 panel: y_it on P_it = N_{i,t+1} with G~_it controlled; specs 1 and 2;
          also with stock-class x wave effects (zero, then deciles of positive G_it within the wave); the same model
          on 2011-2021 for comparison (must equal the M1 placebo of p78).
  TEST 3  rolling-dose event study, spec 2: (A) leads and lags jointly on the waves that have all five terms
          (2011, 2014, 2018); (B) leads only, 2005-2018, G~_t controlled; (C) current and lags, 2011-2024.
Units with a missing 2008 outcome (97) are left out of everything that uses the 2008 wave (D110b); nothing is filled.
Output: 5. output/tables/p79_{1_keseimbangan,2_plasebo,3_dinamis,catatan,cek}.csv (aggregates only); 2. log/p79b_uji_pratren.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p79b_uji_pratren.py"   (smoke: P79_SMOKE=1 P79_OUT=dir)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p76_umum as E  # noqa: E402
import p77_umum as E7  # noqa: E402

K, U, N, EN, HALF, T_MULAI, SPECS = E.K, E.U, E.N, E.EN, E.HALF, E.T_MULAI, E.SPECS
SMOKE = os.environ.get("P79_SMOKE", "0") == "1"
log = K.get_log("p79b_uji_pratren" + ("_smoke" if SMOKE else ""))
NMU, NRI = (20, 30) if SMOKE else (2000, 5000)
SEED_MU, SEED_RI = 20261210, 20261212
OUT = Path(os.environ["P79_OUT"]) if SMOKE else K.TAB
W7 = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
NW7 = 7
CEK, NOTE = [], []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=nilai, keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")


KOR = E7.koreksi_provinsi()
cek("T0 province correction of D109", str(KOR), KOR["n_dikoreksi"] == 9 and (E.PROV != 0).all())
KA, tq, w_gmpe = E.KA, E.tq, E.w_gmpe
DEC7 = np.r_[np.nan, 2.0 ** (-(EN[1:] - EN[:-1]) / 365.25 / HALF)]
assert [str((U.T0 + pd.Timedelta(days=float(e))).date()) for e in EN[:2]] == ["2005-05-01", "2008-04-24"]


def ukur7(t: np.ndarray) -> dict:
    """G, N, L on the seven waves (N x 7); N_2005 := G_2005, L_2005 = 0 by that definition."""
    Wg = w_gmpe(t, HALF)
    ind = np.column_stack([((t >= EN[c - 1]) & (t < EN[c]) & (t >= T_MULAI)).astype(float) for c in range(1, NW7)])
    A = np.asarray(KA @ np.hstack([Wg, Wg[:, 1:] * ind]))
    G = A[:, :NW7]
    return dict(G=G, N=np.column_stack([G[:, 0], A[:, NW7:]]), L=np.column_stack([np.zeros(N), G[:, :-1] * DEC7[None, 1:]]))


OBS = ukur7(tq)
P74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "G", "N", "L", "mu_G", "mu_N", "mu_L"])
piv = lambda c: P74.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=E.B11).to_numpy()   # noqa: E731
e_ = max(np.abs(OBS[k][:, 2:] - piv(k)).max() for k in "GNL")
cek("T1 seven-wave G, N, L on 2011-2024 = p74 (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
rng, MU = np.random.default_rng(SEED_MU), {k: np.zeros((N, NW7)) for k in "GNL"}
for b in range(NMU):
    D = ukur7(E.DRAW["S3"](rng))
    for k in "GNL":
        MU[k] += D[k]
    if (b + 1) % 500 == 0:
        log.info(f"  mu (seven waves): {b + 1}/{NMU}")
for k in "GNL":
    MU[k] /= NMU
if not SMOKE:
    e_ = max(np.abs(MU[k][:, 2:] - piv("mu_" + k)).max() for k in "GNL")
    cek("T2 mu on 2011-2024 = p74 (max |diff|)", f"{e_:.1e}", e_ < 1e-9)
sd = {k: OBS[k][:, 2:].std(ddof=1) for k in "GNL"}                 # the main scales (2011-2024)
note("paparan tujuh gelombang: rata-rata teramati / mu", "; ".join(f"{w}: G {OBS['G'][:, j].mean():.3f}/{MU['G'][:, j].mean():.3f}, N {OBS['N'][:, j].mean():.3f}/{MU['N'][:, j].mean():.3f}"
                                                                   for j, w in enumerate(W7)), "N 2005 := G 2005 (semua guncangan sejak 2000)")
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
Y7 = B05.pivot(index="uid", columns="wave", values="y").reindex(index=E.S["uid"], columns=W7).to_numpy(float)
OK8 = ~np.isnan(Y7[:, 1])
cek("T3 y of the B05 file on 2011-2024 = the main outcome; missing only in 2008", f"{int(np.isnan(Y7).sum())} missing, all in 2008: {int((~OK8).sum())}",
    np.abs(Y7[:, 2:] - E.Y).max() == 0 and np.isnan(Y7).sum() == (~OK8).sum())
Y7f = np.where(np.isnan(Y7), 0.0, Y7)                               # placeholder ONLY for array shape; those units are never in a sample that uses 2008


def shift(A: np.ndarray, k: int) -> np.ndarray:
    """Column c holds the value of wave c + k; NaN where that wave does not exist."""
    out = np.full_like(A, np.nan)
    if k > 0:
        out[:, :-k] = A[:, k:]
    elif k < 0:
        out[:, -k:] = A[:, :k]
    else:
        out[:] = A
    return out


sdP = shift(OBS["N"], 1)[:, 2:6].std(ddof=1)                        # as p78: SD of the placebo on 2011-2021
SC = dict(G=sd["G"], N=sd["N"], L=sd["L"], P=sdP, Np1=sd["N"], Np2=sd["N"], N0=sd["N"], Nm1=sd["N"], Nm2=sd["N"])


def suku7(D: dict) -> dict:
    T = dict(G=D["G"], N=D["N"], L=D["L"], P=shift(D["N"], 1), Np1=shift(D["N"], 1), Np2=shift(D["N"], 2), N0=D["N"], Nm1=shift(D["N"], -1), Nm2=shift(D["N"], -2))
    return {k: v / SC[k] for k, v in T.items()}


To, Eo = suku7(OBS), suku7(MU)

# ═══ TEST 1: balance of pre-panel outcomes ══════════════════════════════════════════════════════════════════
CHR = {"y2008": (Y7[:, 1], OK8), "y2005": (Y7[:, 0], np.ones(N, bool)), "dy = y2008 - y2005": (Y7[:, 1] - Y7[:, 0], OK8)}
CW = [2, 3, 4, 5, 6]                                               # columns of the waves 2011..2024
B1 = []
for cn, (v, m) in CHR.items():
    for fe in ("provinsi", "tanpa FE"):
        g = np.unique(E.PROV[m], return_inverse=True)[1] if fe == "provinsi" else np.zeros(int(m.sum()), int)
        gn = np.bincount(g).astype(float)
        c = v[m] - (np.bincount(g, v[m]) / gn)[g]
        B1.append(dict(ciri=cn, fe=fe, m=m, g=g, gn=gn, c=c, tss=float(c @ c)))


def stat1(T: dict, Ex: dict) -> dict:
    out = {}
    for B_ in B1:
        X = {}
        for k in "GNL":
            x = (T[k][:, CW] - Ex[k][:, CW])[B_["m"]]
            X[k] = x - np.column_stack([(np.bincount(B_["g"], x[:, j]) / B_["gn"])[B_["g"]] for j in range(5)])
        xc = {k: X[k].T @ B_["c"] for k in X}
        xx = {k: (X[k] ** 2).sum(0) for k in X}
        nl = (X["N"] * X["L"]).sum(0)
        det = xx["N"] * xx["L"] - nl ** 2
        key = (B_["ciri"], B_["fe"])
        for k in "GNL":
            out[key, k, "wave"] = xc[k] / xx[k]
            out[key, k, "pool"] = xc[k].sum() / xx[k].sum()
            out[key, k, "R2"] = float(((xc[k] ** 2) / xx[k]).sum() / (5 * B_["tss"]))
        bn, bl = (xx["L"] * xc["N"] - nl * xc["L"]) / det, (xx["N"] * xc["L"] - nl * xc["N"]) / det
        out[key, "N|L", "wave"], out[key, "L|N", "wave"] = bn, bl
        a11, a22, a12, b1, b2 = xx["N"].sum(), xx["L"].sum(), nl.sum(), xc["N"].sum(), xc["L"].sum()
        dt = a11 * a22 - a12 ** 2
        out[key, "N|L", "pool"], out[key, "L|N", "pool"] = (a22 * b1 - a12 * b2) / dt, (a11 * b2 - a12 * b1) / dt
        out[key, "NL", "R2"] = float((bn * xc["N"] + bl * xc["L"]).sum() / (5 * B_["tss"]))
    return out


O1 = stat1(To, Eo)

# ═══ TEST 2 and TEST 3: samples and models ══════════════════════════════════════════════════════════════════
Gc = np.zeros((N, NW7), int)
for j in range(NW7):
    pos = OBS["G"][:, j] > 0
    Gc[pos, j] = 1 + pd.qcut(OBS["G"][pos, j], 10, labels=False, duplicates="drop")
kodeG = Gc * NW7 + np.arange(NW7)[None, :]
C0521, C1121 = [0, 1, 2, 3, 4, 5], [2, 3, 4, 5]
SMP = {("2 plasebo", "2005-2021"): E.Sampel("2005-2021", rows=OK8, cols=C0521, y=Y7f),
       ("2 plasebo", "2005-2021, FE kelas stok G x gelombang"): E7.SampelFE("2005-2021 kelas G", kodeG, rows=OK8, cols=C0521, y=Y7f),
       ("2 plasebo", "2011-2021 (pembanding, = plasebo M1 D109)"): E.Sampel("2011-2021", cols=C1121, y=Y7f),
       ("2 plasebo", "2011-2021, FE kelas stok G x gelombang"): E7.SampelFE("2011-2021 kelas G", kodeG, cols=C1121, y=Y7f),
       ("3 dinamis", "A lead dan lag bersama, 2011-2018"): E.Sampel("2011-2018", cols=[2, 3, 4], y=Y7f),
       ("3 dinamis", "B lead saja, 2005-2018, G dikendalikan"): E.Sampel("2005-2018", rows=OK8, cols=[0, 1, 2, 3, 4], y=Y7f),
       ("3 dinamis", "C saat ini dan lag, 2011-2024"): E.Sampel("2011-2024", cols=[2, 3, 4, 5, 6], y=Y7f)}
KEYS = {"2 plasebo": ["G", "P"], "A": ["Np2", "Np1", "N0", "Nm1", "Nm2"], "B": ["G", "Np1", "Np2"], "C": ["N0", "Nm1", "Nm2"]}
kunci = lambda bag, var: KEYS["2 plasebo"] if bag.startswith("2") else KEYS[var[0]]   # noqa: E731
SPK = {"2 plasebo": SPECS, "3 dinamis": {"2_ProvGel": "P"}}
LAB = dict(G="beta_G (stok pada sensus t, kontrol)", P="plasebo: guncangan baru sesudah sensus t", Np2="lead t+2", Np1="lead t+1", N0="selang saat ini t", Nm1="lag t-1", Nm2="lag t-2")
UNI = dict(G="per SD(G)", P="per SD(plasebo 2011-2021)", Np2="per SD(N)", Np1="per SD(N)", N0="per SD(N)", Nm1="per SD(N)", Nm2="per SD(N)")
for (bag, var), s_ in SMP.items():
    note(f"sampel {bag} / {var}", s_.nobs, f"satuan {s_.n:,}, gelombang {[W7[c] for c in s_.cols]}, kabupaten {s_.NG}, rata-rata y {s_.ybar:.4f}")
EST = {}
for (bag, var), s_ in SMP.items():
    for sp, fe in SPK[bag].items():
        ks = kunci(bag, var)
        EST[bag, var, sp] = s_.Est(var, sp, ks, s_.dms(To, fe, ks), s_.dms(Eo, fe, ks), s_.yt[fe])

rng, R1 = np.random.default_rng(SEED_RI), []
for b in range(NRI):
    T = suku7(ukur7(E.DRAW["S3"](rng)))
    R1.append(stat1(T, Eo))
    for (bag, var), s_ in SMP.items():
        for sp, fe in SPK[bag].items():
            EST[bag, var, sp].add(s_.dms(T, fe, kunci(bag, var)))
    if (b + 1) % 250 == 0:
        log.info(f"  RI tests 1-3: {b + 1}/{NRI} draws")

# ── tables are written before anything else ──────────────────────────────────────────────────────────────────
T1 = []
RLAB = {"G": "G~ (sendiri)", "N": "N~ (sendiri)", "L": "L~ (sendiri)", "N|L": "N~ (bersama L~)", "L|N": "L~ (bersama N~)"}
for B_ in B1:
    key = (B_["ciri"], B_["fe"])
    for k, lab_ in RLAB.items():
        ob, dr = O1[key, k, "pool"], np.array([r[key, k, "pool"] for r in R1])
        p = float((np.abs(dr) >= abs(ob) - 1e-15).mean())
        T1.append(dict(ciri=B_["ciri"], fe=B_["fe"], regresor=lab_, lingkup="gabungan 2011-2024", koef_pp_per_sd=ob, bintang=E.bintang(p), p_ri=p, sd_nol=dr.std(ddof=1),
                       q025_nol=np.quantile(dr, .025), q975_nol=np.quantile(dr, .975), n_satuan=int(B_["m"].sum()), n_tarikan=NRI))
        obw, drw = O1[key, k, "wave"], np.array([r[key, k, "wave"] for r in R1])
        for j, c in enumerate(CW):
            p = float((np.abs(drw[:, j]) >= abs(obw[j]) - 1e-15).mean())
            T1.append(dict(ciri=B_["ciri"], fe=B_["fe"], regresor=lab_, lingkup=f"gelombang {W7[c]}", koef_pp_per_sd=obw[j], bintang=E.bintang(p), p_ri=p, sd_nol=drw[:, j].std(ddof=1),
                           q025_nol=np.quantile(drw[:, j], .025), q975_nol=np.quantile(drw[:, j], .975), n_satuan=int(B_["m"].sum()), n_tarikan=NRI))
    for k, lab_ in (("G", "G~"), ("N", "N~"), ("L", "L~"), ("NL", "(N~, L~)")):
        ob, dr = O1[key, k, "R2"], np.array([r[key, k, "R2"] for r in R1])
        p = float((dr >= ob - 1e-15).mean())
        T1.append(dict(ciri=B_["ciri"], fe=B_["fe"], regresor=f"UJI GABUNGAN atas gelombang: jumlah R2 parsial pada {lab_}", lingkup="lima gelombang", koef_pp_per_sd=ob, bintang=E.bintang(p),
                       p_ri=p, sd_nol=dr.std(ddof=1), q025_nol=np.quantile(dr, .025), q975_nol=np.quantile(dr, .975), n_satuan=int(B_["m"].sum()), n_tarikan=NRI))
T1 = pd.DataFrame(T1)
T1.to_csv(OUT / "p79_1_keseimbangan.csv", index=False)
R = []
for (bag, var, sp), est in EST.items():
    for r in E.rapikan(est.rows(LAB, UNI), "A"):
        r["pct_rata"] = 100 * r["b"] / SMP[bag, var].ybar
        R.append(dict(bagian=bag, varian=var, **r, rata_y=SMP[bag, var].ybar, setengah_lebar_ri=(r["hi_ri_A"] - r["lo_ri_A"]) / 2,
                      efek_terkecil_yang_tersingkir=max(abs(r["lo_ri_A"]), abs(r["hi_ri_A"]))))
RV = pd.DataFrame(R)[["bagian", "varian", "spek", "koef", "satuan", "b", "bintang", "pct_rata", "p_ri", "lo_ri_A", "hi_ri_A", "setengah_lebar_ri", "efek_terkecil_yang_tersingkir",
                      "p_ri_B", "se_kab", "p_t_kab", "sd_nol_d87", "rata_y", "n_satuan", "n_kab", "n_tarikan"]]
RV[RV.bagian == "2 plasebo"].to_csv(OUT / "p79_2_plasebo.csv", index=False)
RV[RV.bagian == "3 dinamis"].to_csv(OUT / "p79_3_dinamis.csv", index=False)
pd.DataFrame(NOTE).to_csv(OUT / "p79_catatan.csv", index=False)
log.info("result tables written: p79_1_keseimbangan.csv, p79_2_plasebo.csv, p79_3_dinamis.csv")
with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 600, "display.max_colwidth", 60):
    log.info("TEST 1, pooled rows and joint tests (pp per SD of the recentred exposure; RI p):\n"
             + T1[~T1.lingkup.str.startswith("gelombang")].drop(columns=["n_tarikan"]).round(4).to_string(index=False))
    pw = T1[T1.lingkup.str.startswith("gelombang")]
    log.info(f"TEST 1, per-wave rows: {len(pw)} tests; share with RI p < 0.05: {float((pw.p_ri < .05).mean()):.3f}, p < 0.10: {float((pw.p_ri < .10).mean()):.3f}; by characteristic p < 0.05 "
             f"{pw.groupby('ciri').p_ri.apply(lambda s_: round(float((s_ < .05).mean()), 3)).to_dict()}\n" + pw[pw.p_ri < 0.10].drop(columns=["n_tarikan"]).round(4).to_string(index=False))
    log.info("TEST 2 and TEST 3 (EXPLORATORY):\n" + RV[["bagian", "varian", "spek", "koef", "b", "bintang", "p_ri", "lo_ri_A", "hi_ri_A", "setengah_lebar_ri",
                                                        "efek_terkecil_yang_tersingkir", "se_kab", "n_satuan"]].round(3).to_string(index=False))
if not SMOKE:
    P78 = pd.read_csv(K.TAB / "p78_plasebo_gerbang.csv")
    a_ = P78[(P78.model == "M1 G + plasebo")].sort_values(["spek", "koef"])[["b", "se_kab", "p_ri_A"]].to_numpy(float)
    b_ = RV[RV.varian.str.startswith("2011-2021 (pembanding")].sort_values(["spek", "koef"])[["b", "se_kab", "p_ri"]].to_numpy(float)
    d_ = float(np.abs(np.sort(a_, axis=0) - np.sort(b_, axis=0)).max())
    cek("T4 the 2011-2021 comparison model reproduces the M1 placebo of p78 (max |diff| b, SE, RI p)", f"{d_:.1e}", d_ < 1e-9)
pd.DataFrame(CEK).to_csv(OUT / "p79_cek.csv", index=False)
for f in ("1_keseimbangan", "2_plasebo", "3_dinamis", "catatan", "cek"):
    log.info(f"output p79_{f}.csv  sha256 {K.sha256(OUT / f'p79_{f}.csv')}")
log.info("# done (D110 tests 1-3)")
