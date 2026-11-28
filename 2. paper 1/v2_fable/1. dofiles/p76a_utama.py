"""
p76a_utama.py  (v2_fable; deviations D107 and D107a, logged BEFORE this code; EXPLORATORY: PAP v6 is not frozen)
-------------
Step 4 of plans/2026-11-23_perbaikan_katalog_indeks.md, main models on the wide catalogue (candidate A), 17,505
balanced KRB 4 units, waves 2011-2024, y = 100 x perkelahian massal, schedule v2, no controls, PODES 2005/2008 not used.
Spec (1) unit + wave effects; spec (2) unit + province x wave effects. Regressors recentred with mu and divided by SD.
  M1  y ~ G~                                  (main)
  M2  y ~ N~ + L~, and d = gamma_N/SD(N) - gamma_L/SD(L) (equality per raw unit; RI with the common beta imposed)
  M3  y ~ N~ + L~ + H~, H = (N - mu_N)(L - mu_L) recentred
  M4  y ~ K~ ; y ~ G~ + K~                    (frequency of distinct sequences against dose)
  M5  y ~ F~ + S~ + H~(F,S centred) ; y ~ F12~ + Fawal~ + S~      (the earlier form, for comparison)
Inference: RI 5,000 catalogues (seed 20261212), scheme S3 main, method A (B reported), sets by test inversion rounded
outwards by one grid step; scheme S4 alongside for M1-M3 (its own mu and draws); district-clustered SE as a complement;
MDE = 2.8 x SD of the D87 null; stars from the RI p-value (* < 0.10, ** < 0.05, *** < 0.01).
Placebo: P = N of the next wave (quakes in [E_t, E_{t+1})), recentred, added to M1, M2, M3, wave 2024 dropped.
Gate (S3, method A): pass iff placebo RI p >= 0.10 AND the placebo RI set lies inside (-0.35, +0.35) pp.
Old catalogue: M1 and M5 rows are READ from p71_s1_model.csv and p70_twfe_f_s.csv (not recomputed).
Output: 5. output/tables/p76_{utama,plasebo_gerbang,banding_katalog,skala,cek}.csv (aggregates only); 2. log/p76a_utama.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p76a_utama.py"   (smoke: P76_SMOKE=1 P76_OUT=dir)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p76_umum as E  # noqa: E402

K, N, NW5, B11, SPECS = E.K, E.N, E.NW5, E.B11, E.SPECS
SMOKE = os.environ.get("P76_SMOKE", "0") == "1"
log = K.get_log("p76a_utama" + ("_smoke" if SMOKE else ""))
NMU, NRI = (20, 30) if SMOKE else (2000, 5000)
SEED_MU, SEED_RI = 20261210, 20261212
OUT = Path(os.environ["P76_OUT"]) if SMOKE else K.TAB
CEK = []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


def save(name: str, df: pd.DataFrame, cols=None) -> None:
    df.to_csv(OUT / f"p76_{name}.csv", index=False)
    with pd.option_context("display.width", 330, "display.max_columns", 50, "display.max_colwidth", 60, "display.max_rows", 500):
        log.info(f"table p76_{name}.csv:\n" + (df if cols is None else df[cols]).round(4).to_string(index=False))


log.info(f"EXPLORATORY (D107): wide catalogue {E.NQ:,} quakes, {N:,} units, mean y {E.Y.mean():.4f}; schedule v2")
PAP = E.Paparan(E.KA, lengkap=True)
OBS = PAP.ukur(E.tq)
P74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "G", "N", "L", "K", "mu_G", "mu_N", "mu_L", "mu_NL", "mu_K"])
piv = lambda df, c: df.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=B11).to_numpy()   # noqa: E731
e_ = max(np.abs(OBS[k] - piv(P74, k)).max() for k in ("G", "N", "L", "K"))
cek("U0 observed G, N, L, K = p74_indeks_lebar.parquet (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
MU = {sch: E.mu_loop(PAP, E.DRAW[sch], SEED_MU, NMU, log, sch) for sch in ("S3", "S4")}
if not SMOKE:
    e3 = max(np.abs(MU["S3"][k] - piv(P74, "mu_" + k)).max() for k in ("G", "N", "L", "NL", "K"))
    P75 = pd.read_parquet(K.CLEAN / "p75_mu_skema.parquet")
    e4 = max(np.abs(MU["S4"][k] - piv(P75, f"mu_{k}_S4")).max() for k in ("G", "N", "L", "NL", "K"))
    cek("U1 mu S3 = p74 and mu S4 = p75 (max |diff|)", f"{e3:.1e}; {e4:.1e}", max(e3, e4) < 1e-9)
SD = E.skala(OBS)
SK = pd.DataFrame([dict(suku=k, sd=v, rata_teramati=OBS[k].mean() if k in OBS else np.nan, rata_mu_S3=MU["S3"][k].mean() if k in MU["S3"] else np.nan,
                        rata_mu_S4=MU["S4"][k].mean() if k in MU["S4"] else np.nan) for k, v in SD.items()])
save("skala", SK)
ALL = E.Sampel("semua")
W4 = E.Sampel("tanpa gelombang 2024 (plasebo)", cols=[0, 1, 2, 3])
ASAMA = E.a_sama(SD)
MODELS = {"M1 G": (["G"], None), "M2 N, L": (["N", "L"], None), "M2 kesamaan per satuan mentah": (["N", "L"], ASAMA),
          "M3 N, L, H": (["N", "L", "H"], None), "M4a K": (["K"], None), "M4b G, K": (["G", "K"], None),
          "M5a F, S, H(F,S)": (["F", "S", "HFS"], None), "M5b F12, Fawal, S": (["F12", "Fa", "S"], None)}
PLAC = {"M1 G + plasebo": ["G", "P"], "M2 N, L + plasebo": ["N", "L", "P"], "M3 N, L, H + plasebo": ["N", "L", "H", "P"]}
S4MOD = ["M1 G", "M2 N, L", "M2 kesamaan per satuan mentah", "M3 N, L, H"]
KEYS_ALL = sorted({k for ks, _ in MODELS.values() for k in ks})
KEYS_PL = sorted({k for ks in PLAC.values() for k in ks})


def fit(sch: str, models: dict, plac: dict) -> dict:
    To, Eo = E.suku(OBS, MU[sch], SD), E.harap(MU[sch], SD)
    out = {}
    for sp, fe in SPECS.items():
        t_, e_ = ALL.dms(To, fe, KEYS_ALL), ALL.dms(Eo, fe, KEYS_ALL)
        for nm, (keys, A) in models.items():
            out[sp, nm] = ALL.Est(nm, sp, keys, t_, e_, ALL.yt[fe], A)
        if plac:
            t4, e4 = W4.dms(To, fe, KEYS_PL), W4.dms(Eo, fe, KEYS_PL)
            for nm, keys in plac.items():
                out[sp, nm] = W4.Est(nm, sp, keys, t4, e4, W4.yt[fe])
    return out


def ri(EST: dict, sch: str, plac: bool) -> None:
    rng = np.random.default_rng(SEED_RI)
    for b in range(NRI):
        T = E.suku(PAP.ukur(E.DRAW[sch](rng)), MU[sch], SD)
        for sp, fe in SPECS.items():
            t_ = ALL.dms(T, fe, KEYS_ALL)
            t4 = W4.dms(T, fe, KEYS_PL) if plac else None
            for (sp2, nm), est in EST.items():
                if sp2 == sp:
                    est.add(t4 if nm in PLAC else t_)
        if (b + 1) % 250 == 0:
            log.info(f"  RI {sch}: {b + 1}/{NRI} draws")


def tabel(EST: dict, sch: str) -> list:
    R = []
    for (sp, nm), est in EST.items():
        rows = est.rows(E.LAB, E.UNI)
        if "kesamaan" in nm:
            rows[0].update(koef="d = gamma_N/SD(N) - gamma_L/SD(L)", satuan="pp per satuan dosis mentah")
            rows[1].update(koef="beta bersama (di bawah kesamaan)", satuan="pp per satuan dosis mentah")
            rows = E.rapikan(rows[:1], "B") + E.rapikan(rows[1:], "A")
        else:
            rows = E.rapikan(rows, "A")
        for r in rows:
            r["skema"] = sch
            r["pct_rata"] = 100 * r["b"] / (W4.ybar if nm in PLAC else ALL.ybar)
        R += rows
    return R


E3 = fit("S3", MODELS, PLAC)
ri(E3, "S3", True)
E4 = fit("S4", {k: MODELS[k] for k in S4MOD}, {})
ri(E4, "S4", False)
UT = pd.DataFrame(tabel(E3, "S3") + tabel(E4, "S4"))
COLS = ["skema", "model", "spek", "koef", "satuan", "b", "bintang", "pct_rata", "p_ri", "p_ri_A", "lo_ri_A", "hi_ri_A", "p_ri_B", "lo_ri_B", "hi_ri_B",
        "se_kab", "lo_kab", "hi_kab", "p_t_kab", "sd_nol_d87", "mde_pp", "mde_pct", "ri_tepi_grid_A", "ri_tepi_grid_B", "n_satuan", "n_kab", "n_tarikan"]
UT = UT[COLS]
main = UT[~UT.model.str.contains("plasebo")]
save("utama", main, ["skema", "model", "spek", "koef", "b", "bintang", "pct_rata", "p_ri_A", "lo_ri_A", "hi_ri_A", "p_ri_B", "se_kab", "mde_pct"])

# ── placebo and the equivalence gate ─────────────────────────────────────────────────────────────────────────
PL = UT[UT.model.str.contains("plasebo")].copy()
g = PL[PL.koef.str.startswith("plasebo")].copy()
g["gerbang_p"] = g.p_ri_A >= 0.10
g["gerbang_ekuivalensi"] = (g.lo_ri_A > -0.35) & (g.hi_ri_A < 0.35)
g["gerbang"] = np.where(g.gerbang_p & g.gerbang_ekuivalensi, "LOLOS", "GAGAL")
PL = PL.merge(g[["model", "spek", "gerbang_p", "gerbang_ekuivalensi", "gerbang"]], on=["model", "spek"], how="left")
save("plasebo_gerbang", PL, ["model", "spek", "koef", "b", "bintang", "p_ri_A", "lo_ri_A", "hi_ri_A", "se_kab", "gerbang_p", "gerbang_ekuivalensi", "gerbang"])
log.info("GATE (placebo RI p >= 0.10 AND placebo RI set inside (-0.35, 0.35) pp), scheme S3, method A: "
         + "; ".join(f"{r.model} {r.spek}: {r.gerbang} (p {r.p_ri_A:.3f}, set [{r.lo_ri_A:.3f}, {r.hi_ri_A:.3f}])" for r in g.itertuples()))

# ── old catalogue alongside (read, not recomputed) ───────────────────────────────────────────────────────────
if not SMOKE:
    O71 = pd.read_csv(K.TAB / "p71_s1_model.csv")
    O70 = pd.read_csv(K.TAB / "p70_twfe_f_s.csv")
    old = []
    for src, df, mdl, new, pc, lo, hi in (("p71_s1_model.csv", O71, "cek_stok_total", "M1 G", "p_ri_A", "lo_ri_A", "hi_ri_A"),
                                          ("p71_s1_model.csv", O71, "a1_F_S_H", "M5a F, S, H(F,S)", "p_ri_A", "lo_ri_A", "hi_ri_A"),
                                          ("p70_twfe_f_s.csv", O70, "c1_F12_Fold_S", "M5b F12, Fawal, S", "p_ri", "lo_ri", "hi_ri")):
        d = df[df.model == mdl]
        nw = main[(main.model == new) & (main.skema == "S3")]
        assert len(d) == len(nw), (mdl, len(d), len(nw))
        for (_, a), (_, b) in zip(d.sort_values("spek", kind="stable").iterrows(), nw.sort_values("spek", kind="stable").iterrows()):
            old.append(dict(model=new, spek=b.spek, koef=b.koef, b_katalog_lama=a.b, p_ri_katalog_lama=a[pc], bintang_katalog_lama=E.bintang(a[pc]),
                            lo_ri_katalog_lama=a[lo], hi_ri_katalog_lama=a[hi], b_katalog_lebar=b.b, p_ri_katalog_lebar=b.p_ri_A, bintang_katalog_lebar=b.bintang,
                            lo_ri_katalog_lebar=b.lo_ri_A, hi_ri_katalog_lebar=b.hi_ri_A, selisih_b=b.b - a.b, sumber_katalog_lama=f"{src}: {mdl} / {a.koef}"))
    save("banding_katalog", pd.DataFrame(old), ["model", "spek", "koef", "b_katalog_lama", "bintang_katalog_lama", "p_ri_katalog_lama", "b_katalog_lebar",
                                                 "bintang_katalog_lebar", "p_ri_katalog_lebar", "selisih_b"])
    log.info("old-catalogue rows: SDs differ slightly between catalogues, and the old-catalogue RI sets are not rounded outwards")
pd.DataFrame(CEK).to_csv(OUT / "p76_cek.csv", index=False)
for f in ("utama", "plasebo_gerbang", "banding_katalog", "skala", "cek"):
    if (OUT / f"p76_{f}.csv").exists():
        log.info(f"output p76_{f}.csv  sha256 {K.sha256(OUT / f'p76_{f}.csv')}")
log.info("# done (EXPLORATORY)")
