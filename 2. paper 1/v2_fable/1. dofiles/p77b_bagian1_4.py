"""
p77b_bagian1_4.py  (v2_fable; deviations D108, D108b and D109, logged BEFORE this code; EXPLORATORY)
-----------------
D108 parts 1, 2a, 2c, 2d and 3 (everything that needs no new mu), with the corrected province code of D109.
Wide catalogue, candidate A, 17,505 units, schedule v2; mu of p74 (S3); RI 5,000 catalogues (seed 20261212), method A
(B reported); stars from the RI p-value; RI sets rounded outwards.
  1   leave-one-wave-out for M1 (G), M2 (N, L), M4a (K), both specs; share of the identifying variation by wave.
  2a  what N of the 2021 wave is made of: Palu, Lombok, Mamuju, Malang, others (raw and FWL-weighted shares).
  2c  extra effects: GHS-POP 2005 density decile x wave; city status x wave (city = digits 3-4 of the 2011 PODES code
      of the member villages >= 71; from the crosswalk, no outcome file).
  2d  outcome without student-only villages, on the sample without the 2021 wave.
  3   history-conditional comparisons: L class x wave (zero, then deciles of positive L within the wave) and dominant
      Slab2 zone x wave; placebo inside the same models (wave 2024 dropped). The L classes come from the observed
      catalogue and are held fixed under the counterfactual catalogues: that RI is conditional on the realised history.
Output: 5. output/tables/p77_{b_estimasi,1_pangsa_gelombang,2a_anatomi_2021,b_catatan,b_cek}.csv; 2. log/p77b_bagian1_4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p77b_bagian1_4.py"   (smoke: P77_SMOKE=1 P77_OUT=dir)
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

K, U, N, NW5, B11, SPECS, EN, cB, cP = E.K, E.U, E.N, E.NW5, E.B11, E.SPECS, E.EN, E.cB, E.cP
SMOKE = os.environ.get("P77_SMOKE", "0") == "1"
log = K.get_log("p77b_bagian1_4" + ("_smoke" if SMOKE else ""))
NRI, SEED_RI = (30 if SMOKE else 5000), 20261212
OUT = Path(os.environ["P77_OUT"]) if SMOKE else K.TAB
CEK, NOTE = [], []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=nilai, keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")


KOR = E7.koreksi_provinsi()
cek("W0 province correction of D109: 9 units moved to the Papua cell, no code 0, cells 28 -> 27", str(KOR),
    KOR["n_dikoreksi"] == 9 and KOR["n_sel_baru"] == KOR["n_sel_lama"] - 1 and (E.PROV != 0).all())
KEEP = ("G", "N", "L", "K", "P")
slim = lambda D: {k: D[k] for k in KEEP}                           # noqa: E731
PAP = E.Paparan(E.KA, lengkap=True)
OBS = slim(PAP.ukur(E.tq))
P74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "G", "K", "mu_G", "mu_N", "mu_L", "mu_NL", "mu_K"])
piv = lambda c: P74.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=B11).to_numpy()   # noqa: E731
MU = {k: piv("mu_" + k) for k in ("G", "N", "L", "NL", "K")}
MU["P"] = np.column_stack([MU["N"][:, 1:], np.zeros(N)])           # placebo = N of the next wave
cek("W1 observed G and K = p74 (max |diff|)", f"{max(np.abs(OBS[k] - piv(k)).max() for k in ('G', 'K')):.1e}", max(np.abs(OBS[k] - piv(k)).max() for k in ("G", "K")) < 1e-10)
SD = E.skala(OBS)
To, Eo = E.suku(OBS, MU, SD), E.harap(MU, SD)

# ── non-outcome inputs of parts 2c, 2d, 3 ────────────────────────────────────────────────────────────────────
P75 = (HERE / "p75_audit_desain.py").read_text()
G75 = dict(K=K, S=E.S, N=N, np=np, pd=pd, Path=Path)
exec(compile(P75[P75.index("import geopandas as gpd  # noqa: E402"):P75.index("SRC = {")], "p75_ciri", "exec"), G75)
dens = G75["CH"]["log kepadatan GHS-POP 2005 (jiwa/km2)"].to_numpy()
ada = np.isfinite(dens)
dcl = np.full(N, -1)
dcl[ada] = pd.qcut(dens[ada], 10, labels=False)
note("2c kepadatan GHS-POP 2005: satuan tersedia (yang kosong tidak diisi, dikeluarkan dari varian itu)", int(ada.sum()), f"dari {N}")
CW = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id"])
CW = CW[CW.unit_id.isin(set(E.ID))]
c11 = CW[CW.wave == 2011].assign(k=lambda d: d.code.astype(str).str.zfill(10).str[2:4])
kota = (c11.groupby("unit_id").k.agg(lambda s: s.value_counts().index[0]).reindex(E.ID.to_numpy()) >= "71").to_numpy()
note("2c status kota (digit 3-4 kode PODES 2011 desa anggota >= 71)", int(kota.sum()), f"pangsa {kota.mean():.4f}; rata-rata y kota {E.Y[kota].mean():.3f}, bukan kota {E.Y[~kota].mean():.3f}")
V = pd.read_parquet(K.P / "4. cleandata/podes_desa_gelombang.parquet",
                    columns=["code", "wave", "conf_any", "conf_n_grp", "conf_n_vil", "conf_n_sec", "conf_n_gov", "conf_n_stu", "conf_n_eth", "conf_n_oth"])
V = V[V.wave.isin(B11)]
V["code"] = V.code.astype(str).str.zfill(10)
Mv = CW[CW.wave.isin(B11)].merge(V, on=["wave", "code"], how="left", validate="1:1")
oth = (Mv[["conf_n_grp", "conf_n_vil", "conf_n_sec", "conf_n_gov", "conf_n_eth", "conf_n_oth"]].fillna(0) > 0).sum(axis=1)
Mv["alt"] = Mv.conf_any.where(~((Mv.conf_any == 1) & (Mv.conf_n_stu.fillna(0) > 0) & (oth == 0)), 0.0)
gv = Mv.groupby(["unit_id", "wave"])
nn = gv.size()


def ketat(c: str) -> np.ndarray:
    one, cnt = gv[c].max(), gv[c].count()
    return (100 * one.where((one == 1) | (cnt == nn))).unstack().reindex(index=E.ID.to_numpy(), columns=B11).to_numpy(float)


cek("W2 strict any-member rule reproduces y (max |diff|)", f"{np.nanmax(np.abs(ketat('conf_any') - E.Y)):.1e}", np.nanmax(np.abs(ketat("conf_any") - E.Y)) == 0)
Y_ALT = ketat("alt")
Lc = np.zeros((N, NW5), int)
for j in range(NW5):
    pos = OBS["L"][:, j] > 0
    Lc[pos, j] = 1 + pd.qcut(OBS["L"][pos, j], 10, labels=False, duplicates="drop")
note("3 kelas L per gelombang (0 = L nol, lalu desil L positif)", str({w: int(Lc[:, j].max()) + 1 for j, w in enumerate(B11)}), f"pangsa L = 0 per gelombang {(Lc == 0).mean(0).round(3).tolist()}")
i00 = E.tq >= E.T_MULAI
zl = np.unique(E.zones)
ZT = np.column_stack([np.asarray(E.KA[:, np.flatnonzero(i00 & (E.zones == z_))].sum(1)).ravel() for z_ in zl])
zdom = np.where(ZT.sum(1) > 0, ZT.argmax(1), len(zl))
note("3 zona Slab2 dominan per satuan (jumlah dosis kernel sejak 2000)", str({(zl[k_] if k_ < len(zl) else "tanpa pasangan"): int((zdom == k_).sum()) for k_ in np.unique(zdom)}))
wv = np.arange(NW5)[None, :]
kode = lambda c: (c[:, None] if c.ndim == 1 else c) * NW5 + wv     # noqa: E731

# ── samples and models ───────────────────────────────────────────────────────────────────────────────────────
W4 = [0, 1, 2, 3]
SMP = {("0 acuan", "semua gelombang"): E.Sampel("semua")}
for j, w in enumerate(B11):
    SMP["1 leave-one-wave-out", f"tanpa gelombang {w}"] = E.Sampel(f"tanpa {w}", cols=[c for c in range(NW5) if c != j])
SMP["2c FE tambahan", "desil kepadatan GHS-POP 2005 x gelombang"] = E7.SampelFE("kepadatan", kode(dcl), rows=ada)
SMP["2c FE tambahan", "status kota x gelombang"] = E7.SampelFE("kota", kode(kota.astype(int)))
SMP["2d luaran tanpa hanya-pelajar", "tanpa gelombang 2021"] = E.Sampel("alt tanpa 2021", cols=[0, 1, 2, 4], y=Y_ALT)
SMP["3 FE riwayat", "kelas L x gelombang"] = E7.SampelFE("kelas L", kode(Lc))
SMP["3 FE riwayat", "zona Slab2 dominan x gelombang"] = E7.SampelFE("zona", kode(zdom))
SMP["3 FE riwayat + plasebo", "kelas L x gelombang"] = E7.SampelFE("kelas L, 4 gel", kode(Lc), cols=W4)
SMP["3 FE riwayat + plasebo", "zona Slab2 dominan x gelombang"] = E7.SampelFE("zona, 4 gel", kode(zdom), cols=W4)
MAIN = {"M1 G": ["G"], "M2 N, L": ["N", "L"]}
MODS = {"0 acuan": {**MAIN, "M4a K": ["K"]}, "1 leave-one-wave-out": {**MAIN, "M4a K": ["K"]}, "2c FE tambahan": MAIN, "2d luaran tanpa hanya-pelajar": MAIN,
        "3 FE riwayat": MAIN, "3 FE riwayat + plasebo": {"M1 G + plasebo": ["G", "P"], "M2 N, L + plasebo": ["N", "L", "P"]}}
for (bag, var), s_ in SMP.items():
    note(f"sampel {bag} / {var}", s_.nobs, f"satuan {s_.n:,}, gelombang {s_.w}, kabupaten {s_.NG}, rata-rata luaran {s_.ybar:.4f}")
EST = {}
for (bag, var), s_ in SMP.items():
    keys = sorted({k for ks in MODS[bag].values() for k in ks})
    for sp, fe in SPECS.items():
        t_, e_ = s_.dms(To, fe, keys), s_.dms(Eo, fe, keys)
        for mn, ks in MODS[bag].items():
            EST[bag, var, sp, mn] = s_.Est(mn, sp, ks, t_, e_, s_.yt[fe])
log.info(f"{len(EST)} fits set up on {len(SMP)} samples")

# ── part 1: share of the identifying variation by wave (exposure only) ───────────────────────────────────────
ALL = SMP["0 acuan", "semua gelombang"]
PG = []
for sp, fe in SPECS.items():
    X = {k: (ALL.dm(To[k], fe) - ALL.dm(Eo[k], fe)) for k in ("G", "N", "L", "K")}
    R = {"G~": X["G"], "K~": X["K"], "N~ | L~": X["N"] - X["L"] * (X["L"] @ X["N"]) / (X["L"] @ X["L"]),
         "L~ | N~": X["L"] - X["N"] * (X["N"] @ X["L"]) / (X["N"] @ X["N"])}
    for nm, r in R.items():
        s2 = (r.reshape(N, NW5) ** 2).sum(0)
        PG.append(dict(spek=sp, regresor=nm, **{f"pangsa_{w}": float(s2[j] / s2.sum()) for j, w in enumerate(B11)}))
    RN = R["N~ | L~"].reshape(N, NW5)
    # part 2a: N of 2021 by sequence group
    lab, hd, SIDX, kern = E.ML["label"], E.EL.iloc[E.ML["sq_codes"]], E.ML["SIDX"], E.kern
    ym = hd.time.dt.strftime("%Y-%m").to_numpy()
    box = lambda a, b, c, d: (hd.latitude.between(a, b) & hd.longitude.between(c, d)).to_numpy()   # noqa: E731
    GRP = {"Palu (M7,5 Sep 2018)": lab == "M7.5 2018-09 luar_slab",
           "Lombok (Jul-Agu 2018)": np.isin(ym, ["2018-07", "2018-08"]) & box(-9.5, -7.5, 115.5, 118.0) & (hd.mag.to_numpy() >= 6.0),
           "Mamuju (Jan 2021)": (ym == "2021-01") & box(-3.5, -2.3, 118.3, 119.5) & (hd.mag.to_numpy() >= 5.5),
           "Malang (Apr 2021)": (ym == "2021-04") & box(-9.3, -8.0, 112.0, 113.2) & (hd.mag.to_numpy() >= 5.5)}
    GRP["lainnya"] = ~np.any(list(GRP.values()), axis=0)
    if sp == "1_FE":
        A2 = []
        Wg, Wn = PAP.bobot(E.tq)
        zs = kern.comp(Wg[:, cB[3]] * Wn[:, 3])[2]
        raw = np.bincount(kern.gs, zs, minlength=len(lab))
        log.info("2a sequence groups: " + str({g_: lab[m_].tolist() for g_, m_ in GRP.items() if g_ != "lainnya"}))
    fw = np.bincount(kern.gs, zs / SD["N"] * RN[kern.gu, 3], minlength=len(lab))
    for g_, m_ in GRP.items():
        row = next((r for r in A2 if r["kelompok"] == g_), None)
        if row is None:
            row = dict(kelompok=g_, n_rangkaian=int(m_.sum()), pangsa_N_2021_mentah=float(raw[m_].sum() / raw.sum()),
                       n_satuan_terkena=int(len(np.unique(kern.gu[np.isin(kern.gs, np.flatnonzero(m_)) & (zs > 0)]))))
            A2.append(row)
        row[f"pangsa_variasi_N_2021_{sp}"] = float(fw[m_].sum() / fw.sum())
PGdf, A2df = pd.DataFrame(PG), pd.DataFrame(A2)
PGdf.to_csv(OUT / "p77_1_pangsa_gelombang.csv", index=False)
A2df.to_csv(OUT / "p77_2a_anatomi_2021.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("part 1: share of the identifying variation by wave (sum of squared FWL residuals):\n" + PGdf.round(4).to_string(index=False))
    log.info("part 2a: what N of the 2021 wave is made of:\n" + A2df.round(4).to_string(index=False))

# ── RI ───────────────────────────────────────────────────────────────────────────────────────────────────────
rng = np.random.default_rng(SEED_RI)
KEYS = {(bag, var): sorted({k for ks in MODS[bag].values() for k in ks}) for (bag, var) in SMP}
for b in range(NRI):
    T = E.suku(slim(PAP.ukur(E.DRAW["S3"](rng))), MU, SD)
    for (bag, var), s_ in SMP.items():
        for sp, fe in SPECS.items():
            t_ = s_.dms(T, fe, KEYS[bag, var])
            for mn in MODS[bag]:
                EST[bag, var, sp, mn].add(t_)
    if (b + 1) % 250 == 0:
        log.info(f"  RI parts 1-3: {b + 1}/{NRI} draws")
R = []
for (bag, var, sp, mn), est in EST.items():
    for r in E.rapikan(est.rows(E.LAB, E.UNI), "A"):
        R.append(dict(bagian=bag, varian=var, **r, rata_luaran=SMP[bag, var].ybar))
RV = pd.DataFrame(R)[["bagian", "varian", "model", "spek", "koef", "b", "bintang", "pct_rata", "p_ri", "lo_ri_A", "hi_ri_A", "p_ri_B", "se_kab", "mde_pct",
                      "rata_luaran", "n_satuan", "n_kab", "n_tarikan"]]
RV.to_csv(OUT / "p77_b_estimasi.csv", index=False)
with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 600, "display.max_colwidth", 44):
    log.info("PARTS 1-3 (EXPLORATORY; corrected province code; RI 5,000, S3):\n"
             + RV[["bagian", "varian", "model", "spek", "koef", "b", "bintang", "p_ri", "lo_ri_A", "hi_ri_A", "n_satuan"]].round(3).to_string(index=False))
pd.DataFrame(NOTE).to_csv(OUT / "p77_b_catatan.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "p77_b_cek.csv", index=False)
for f in ("b_estimasi", "1_pangsa_gelombang", "2a_anatomi_2021", "b_catatan", "b_cek"):
    log.info(f"output p77_{f}.csv  sha256 {K.sha256(OUT / f'p77_{f}.csv')}")
log.info("# done (parts 1, 2a, 2c, 2d, 3)")
