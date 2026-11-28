"""
p76b_sensitivitas.py  (v2_fable; deviations D107 and D107a, logged BEFORE this code; EXPLORATORY: PAP v6 not frozen)
--------------------
Step 4, second part: leave-one-sequence-out and the locked sensitivity list, for M1 (y ~ G~) and M2 (y ~ N~ + L~, with
the equality contrast d), on the wide catalogue, 17,505 units, schedule v2. Every row uses the FIRST 1,000 catalogues
of the seed-20261212 stream (scheme S3); mu of every changed exposure is recomputed with 2,000 catalogues (seed 20261210).
All rows are reported whatever the result; nothing is selected by its result.
  LOSO (spec 2): every Gardner-Knopoff sequence with >= 1% of the identifying variation of G~ (M1) or of N~ | L~ or
       L~ | N~ (M2); its quakes get weight zero in the observed and counterfactual catalogues; RI p only.
  Exposure variants (own SD): C (ShakeMap where a map exists), D (expected exceedance, pairs >= 0.05), B (M capped at
       7.9, R <= 300 km), threshold VI, half-life 2, 3, 9, 12 years, Mw-type quakes only, exposure dated at the END of
       the enumeration (2011 and 2014: start + 30 days, an ASSUMPTION; the index catalogue ends on 2 May 2024).
  Sample variants (main exposure and SD): without Aceh, without Sumatra, without wave 2021, outcome without villages
       that report ONLY student fights, without unit-waves shaken (predicted MMI > 5) during their enumeration window.
Output: 5. output/tables/p76_{sensitivitas,loso,loso_rangkaian,sensitivitas_catatan,cek_sensitivitas}.csv;
        2. log/p76b_sensitivitas.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p76b_sensitivitas.py"   (smoke: P76_SMOKE=1 P76_OUT=dir)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p76_umum as E  # noqa: E402

K, U, N, NW5, B11, SPECS, EN, cB, cP = E.K, E.U, E.N, E.NW5, E.B11, E.SPECS, E.EN, E.cB, E.cP
SMOKE = os.environ.get("P76_SMOKE", "0") == "1"
log = K.get_log("p76b_sensitivitas" + ("_smoke" if SMOKE else ""))
NMU, NRI = (20, 30) if SMOKE else (2000, 1000)
SEED_MU, SEED_RI = 20261210, 20261212
OUT = Path(os.environ["P76_OUT"]) if SMOKE else K.TAB
CEK, NOTE = [], []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=nilai, keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")


EL, KA, tq, NQ = E.EL, E.KA, E.tq, E.NQ
i00 = tq >= E.T_MULAI
PAP = E.Paparan(KA)
OBS = PAP.ukur(tq)
P74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "G", "N", "L", "mu_G", "mu_N", "mu_L", "mu_NL"])
piv = lambda c: P74.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=B11).to_numpy()   # noqa: E731
MU0 = {k: piv("mu_" + k) for k in ("G", "N", "L", "NL")}
SD0 = E.skala(OBS)
e_ = max(np.abs(OBS[k] - piv(k)).max() for k in ("G", "N", "L"))
cek("V0 observed G, N, L = p74_indeks_lebar.parquet (max |diff|)", f"{e_:.1e}", e_ < 1e-10)

# ── exposure variants ────────────────────────────────────────────────────────────────────────────────────────
G74 = dict(K=K, pd=pd, np=np, sparse=sparse, S=E.S, N=N, NQ=NQ, EL=EL, KA=KA, U=U, i00=i00, log=log, w_gmpe=E.w_gmpe, w_new=PAP.w_new,
           tq=tq, HALF=E.HALF, cB=cB, NW5=NW5, ipe=E.ipe)
exec(compile(E.P74[E.P74.index("# C: ShakeMap unit value where the quake has a map"):E.P74.index('KS = {"": KA, "_C": KC, "_D": KD}')], "p74_CD", "exec"), G74)
isMw = EL.magType.astype(str).str.lower().str.startswith("mw").to_numpy()
JD = pd.read_csv(K.CLEAN / "jadwal_pencacahan_v2.csv").set_index("wave")
EN_END = EN.copy()
asum = []
for c, w in enumerate(U.WAVES):
    if isinstance(JD.enum_end.get(w), str):
        EN_END[c] = float((pd.Timestamp(JD.enum_end[w]) - U.T0).days)
    else:
        EN_END[c] = EN[c] + 30.0
        asum.append(w)
note("tanggal akhir pencacahan yang dipakai", str({int(w): str((U.T0 + pd.Timedelta(days=float(EN_END[c]))).date()) for c, w in enumerate(U.WAVES)}),
     f"ASUMSI awal + 30 hari untuk gelombang {asum} (tidak ada tanggal akhir di jadwal_pencacahan_v2.csv)")
RAW = U.katalog(K.INPUT / "usgs_comcat_m45_lebar")
late = RAW[(RAW.mag >= 5) & (RAW.time >= U.T0 + pd.Timedelta(days=float(EN[-1]))) & (RAW.time <= U.T0 + pd.Timedelta(days=float(EN_END[-1]) + 1))].reset_index(drop=True)
nl_pairs = int(U.kernel_allen(E.S["lat_r"], E.S["lon_r"], late, E.ipe).nnz) if len(late) else 0
note("gempa M >= 5 antara awal dan akhir pencacahan 2024 yang tidak ada di katalog indeks", len(late),
     f"pasangan satuan sampel ber-MMI prediksi > 5 yang hilang dari varian akhir-pencacahan dan dari saringan bulan pencacahan: {nl_pairs}")
VAR = {"C: ShakeMap bila ada peta": E.Paparan(G74["KC"]), "D: expected exceedance (potong 0,05)": E.Paparan(G74["KD"]),
       "B: M dipotong 7,9 dan R <= 300 km": E.Paparan(U.kernel_allen(E.S["lat_r"], E.S["lon_r"], EL, E.ipe, mcap=7.9, rmax=300.0)),
       "ambang VI": E.Paparan(KA.multiply(KA >= 1.0).tocsr()),
       "half-life 2 tahun": E.Paparan(KA, h=2.0), "half-life 3 tahun": E.Paparan(KA, h=3.0), "half-life 9 tahun": E.Paparan(KA, h=9.0),
       "half-life 12 tahun": E.Paparan(KA, h=12.0), "hanya gempa Mw": E.Paparan((KA @ sparse.diags(isMw.astype(float))).tocsr()),
       "batas waktu akhir pencacahan": E.Paparan(KA, en=EN_END)}
note("pangsa gempa indeks sejak 2000 bermagnitudo Mw*", float(isMw[i00].mean()))
VOBS = {v: p.ukur(tq) for v, p in VAR.items()}

# ── sample variants ──────────────────────────────────────────────────────────────────────────────────────────
V = pd.read_parquet(K.P / "4. cleandata/podes_desa_gelombang.parquet",
                    columns=["code", "wave", "conf_any", "conf_n_grp", "conf_n_vil", "conf_n_sec", "conf_n_gov", "conf_n_stu", "conf_n_eth", "conf_n_oth"])
V = V[V.wave.isin(B11)]
V["code"] = V.code.astype(str).str.zfill(10)
CW = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id"])
CW = CW[CW.wave.isin(B11) & CW.unit_id.isin(set(E.ID))]
Mv = CW.merge(V, on=["wave", "code"], how="left", validate="1:1")
oth = (Mv[["conf_n_grp", "conf_n_vil", "conf_n_sec", "conf_n_gov", "conf_n_eth", "conf_n_oth"]].fillna(0) > 0).sum(axis=1)
so = (Mv.conf_any == 1) & (Mv.conf_n_stu.fillna(0) > 0) & (oth == 0)
Mv["alt"] = Mv.conf_any.where(~so, 0.0)
gv = Mv.groupby(["unit_id", "wave"])
nn = gv.size()


def ketat(c: str) -> np.ndarray:
    one, cnt = gv[c].max(), gv[c].count()
    return (100 * one.where((one == 1) | (cnt == nn))).unstack().reindex(index=E.ID.to_numpy(), columns=B11).to_numpy(float)


e_ = np.nanmax(np.abs(ketat("conf_any") - E.Y))
cek("V1 strict any-member rule on village conf_any reproduces y of p04 (max |diff|; missing cells)", f"{e_:.1e}; {int(np.isnan(ketat('conf_any')).sum())}",
    e_ == 0 and not np.isnan(ketat("conf_any")).any())
Y_ALT = ketat("alt")
assert not np.isnan(Y_ALT).any()
note("luaran tanpa hanya-pelajar: desa-gelombang hanya-pelajar di satuan sampel", int(so.sum()),
     f"dari {int((Mv.conf_any == 1).sum())} desa-gelombang yang melapor; rata-rata y {E.Y.mean():.4f} -> {Y_ALT.mean():.4f}; satuan-gelombang berubah {int((Y_ALT != E.Y).sum())}")
Wwin = np.column_stack([((tq >= EN[c]) & (tq <= EN_END[c])).astype(float) for c in cB])
SHK = np.asarray(KA @ Wwin) > 0
note("satuan-gelombang dengan gempa ber-MMI prediksi > 5 selama jendela pencacahan (dibuang)", int(SHK.sum()),
     f"per gelombang {dict(zip(B11, SHK.sum(0).tolist()))}; satuan yang kehilangan semua gelombang {int((SHK.all(1)).sum())}")
SUM_ = (E.PROV >= 1) & (E.PROV <= 10)
SMP = {"utama (acuan, 1.000 tarikan)": E.Sampel("semua"), "tanpa Aceh": E.Sampel("tanpa Aceh", rows=E.PROV != 1),
       "tanpa Sumatra": E.Sampel("tanpa Sumatra", rows=~SUM_), "tanpa gelombang 2021": E.Sampel("tanpa 2021", cols=[0, 1, 2, 4]),
       "luaran tanpa desa hanya-pelajar": E.Sampel("luaran alternatif", y=Y_ALT),
       "tanpa satuan-gelombang terguncang saat pencacahan": E.Sampel("tanpa terguncang", rows=~SHK.all(1), obs=~SHK)}
ALL = SMP["utama (acuan, 1.000 tarikan)"]
for nm, s_ in SMP.items():
    note(f"sampel: {nm}", s_.nobs, f"satuan {s_.n:,}, gelombang {s_.w}, kabupaten {s_.NG}, rata-rata y {s_.ybar:.4f}")

# ── LOSO: sequences with >= 1% of the identifying variation (spec 2) ─────────────────────────────────────────
kern, NS_, SIDX, lab = E.kern, len(E.ML["sq_codes"]), E.ML["SIDX"], E.ML["label"]
Wg_o, Wn_o = PAP.bobot(tq)
WM_O = np.hstack([Wg_o[:, 1:], Wg_o[:, cB] * Wn_o])
X = {k: ALL.dm((OBS[k] - MU0[k]) / SD0[k], "P") for k in ("G", "N", "L")}
RR = {"G": X["G"], "N": X["N"] - X["L"] * (X["L"] @ X["N"]) / (X["L"] @ X["L"]), "L": X["L"] - X["N"] * (X["N"] @ X["L"]) / (X["N"] @ X["N"])}
NUM = {k: np.zeros(NS_) for k in RR}
for j in range(NW5):
    zs = {"G": kern.comp(WM_O[:, 1 + j])[2], "N": kern.comp(WM_O[:, 6 + j])[2], "L": kern.comp(WM_O[:, j])[2] * PAP.dec[j]}
    for k in RR:
        NUM[k] += np.bincount(kern.gs, zs[k] / SD0[k] * RR[k].reshape(N, NW5)[kern.gu, j], minlength=NS_)
SH = {k: v / v.sum() for k, v in NUM.items()}
SEL = np.flatnonzero((SH["G"] >= 0.01) | (SH["N"] >= 0.01) | (SH["L"] >= 0.01))
if SMOKE:
    SEL = SEL[:3]
SQ = pd.DataFrame({"rangkaian": lab[SEL], "n_gempa": [int((SIDX == s).sum()) for s in SEL], "pangsa_G_M1": SH["G"][SEL], "pangsa_N_M2": SH["N"][SEL],
                   "pangsa_L_M2": SH["L"][SEL]}).sort_values("pangsa_G_M1", ascending=False)
SQ.to_csv(OUT / "p76_loso_rangkaian.csv", index=False)
log.info(f"LOSO: {len(SEL)} sequences with >= 1% of the identifying variation (spec 2) of G~, N~ | L~ or L~ | N~; effective numbers "
         + str({k: round(float(1 / (v ** 2).sum()), 2) for k, v in SH.items()}) + "\n" + SQ.round(4).to_string(index=False))
KAc = KA.tocsc()
QS = {s: np.flatnonzero(SIDX == s) for s in SEL}
KS = {s: KAc[:, q].tocsr() for s, q in QS.items()}


def minus(D: dict, Wm: np.ndarray, s: int) -> dict:
    c = np.asarray(KS[s] @ Wm[QS[s]])
    return {"G": D["G"] - c[:, 1:6], "L": D["L"] - c[:, 0:5] * PAP.dec[None, :], "N": D["N"] - c[:, 6:11]}


def semua(t: np.ndarray) -> tuple:
    """Main G, N, L, the exposure variants and the leave-one-out catalogues for one vector of quake dates."""
    Wg, Wn = PAP.bobot(t)
    D = PAP.gnl(KA, Wg, Wn)
    Wm = np.hstack([Wg[:, 1:], Wg[:, cB] * Wn])
    return D, {v: p.ukur(t) for v, p in VAR.items()}, {s: minus(D, Wm, s) for s in SEL}


D0, _, LOBS = semua(tq)
assert max(np.abs(D0[k] - OBS[k]).max() for k in "GNL") == 0
rng, acc = np.random.default_rng(SEED_MU), {}
for b in range(NMU):
    D, DV, DL = semua(E.DRAW["S3"](rng))
    for key, d in [(("main",), D)] + [(("var", v), d_) for v, d_ in DV.items()] + [(("loso", s), d_) for s, d_ in DL.items()]:
        a_ = acc.setdefault(key, {k: 0.0 for k in ("G", "N", "L", "NL")})
        for k in "GNL":
            a_[k] = a_[k] + d[k]
        a_["NL"] = a_["NL"] + d["N"] * d["L"]
    if (b + 1) % 250 == 0:
        log.info(f"  mu (variants and leave-one-out): {b + 1}/{NMU}")
MUV = {key: {k: v / NMU for k, v in a_.items()} for key, a_ in acc.items()}
if not SMOKE:
    e_ = max(np.abs(MUV["main",][k] - MU0[k]).max() for k in ("G", "N", "L", "NL"))
    cek("V2 mu of the main exposure recomputed in this stream = p74 (max |diff|)", f"{e_:.1e}", e_ < 1e-9)
SDV = {v: E.skala(VOBS[v]) for v in VAR}
MODS = {"M1 G": (["G"], None), "M2 N, L": (["N", "L"], None), "M2 kesamaan per satuan mentah": (["N", "L"], "sama")}
GNL = ["G", "N", "L"]
EST = {}                                                           # (jenis, varian, spek, model) -> (Est, sampel, sumber suku)


def pasang(jenis, varian, smp, To, Eo, specs, sd, mods):
    for sp in specs:
        fe = SPECS[sp]
        t_, e_ = smp.dms(To, fe, GNL), smp.dms(Eo, fe, GNL)
        for nm in mods:
            keys, A = MODS[nm]
            EST[jenis, varian, sp, nm] = smp.Est(nm, sp, keys, t_, e_, smp.yt[fe], E.a_sama(sd) if A == "sama" else None)


T0m, E0m = E.suku(OBS, MU0, SD0), E.harap(MU0, SD0)
for nm, smp in SMP.items():
    pasang("sampel", nm, smp, T0m, E0m, SPECS, SD0, MODS)
for v in VAR:
    pasang("paparan", v, ALL, E.suku(VOBS[v], MUV["var", v], SDV[v]), E.harap(MUV["var", v], SDV[v]), SPECS, SDV[v], MODS)
for s in SEL:
    pasang("loso", s, ALL, E.suku(LOBS[s], MUV["loso", s], SD0), E.harap(MUV["loso", s], SD0), ["2_ProvGel"], SD0, ["M1 G", "M2 N, L"])
log.info(f"models set up: {len(EST)} fits ({len(SMP)} sample variants, {len(VAR)} exposure variants, {len(SEL)} leave-one-out catalogues)")
rng = np.random.default_rng(SEED_RI)
for b in range(NRI):
    D, DV, DL = semua(E.DRAW["S3"](rng))
    cache = {}
    for (jenis, varian, sp, nm), est in EST.items():
        ck = (jenis, varian, sp)
        if ck not in cache:
            if jenis == "sampel":
                cache[ck] = SMP[varian].dms(E.suku(D, MU0, SD0), SPECS[sp], GNL)
            elif jenis == "paparan":
                cache[ck] = ALL.dms(E.suku(DV[varian], MUV["var", varian], SDV[varian]), SPECS[sp], GNL)
            else:
                cache[ck] = ALL.dms(E.suku(DL[varian], MUV["loso", varian], SD0), SPECS[sp], GNL)
        est.add(cache[ck])
    if (b + 1) % 100 == 0:
        log.info(f"  RI (sensitivity and leave-one-out): {b + 1}/{NRI} draws")

R, RL = [], []
for (jenis, varian, sp, nm), est in EST.items():
    rows = est.rows(E.LAB, E.UNI, sets=jenis != "loso")
    if "kesamaan" in nm:
        rows[0].update(koef="d = gamma_N/SD(N) - gamma_L/SD(L)", satuan="pp per satuan dosis mentah")
        rows = E.rapikan(rows[:1], "B")
    else:
        rows = E.rapikan(rows, "A")
    for r in rows:
        if jenis == "loso":
            RL.append(dict(rangkaian_dibuang=lab[varian], n_gempa=len(QS[varian]), pangsa_G_M1=SH["G"][varian], pangsa_N_M2=SH["N"][varian],
                           pangsa_L_M2=SH["L"][varian], model=nm, koef=r["koef"], b=r["b"], bintang=r["bintang"], pct_rata=r["pct_rata"],
                           p_ri_A=r["p_ri_A"], p_ri_B=r["p_ri_B"], se_kab=r["se_kab"], n_tarikan=r["n_tarikan"]))
        else:
            R.append(dict(jenis=jenis, varian=varian, **r))
SE_ = pd.DataFrame(R)
COLS = ["jenis", "varian", "model", "spek", "koef", "satuan", "b", "bintang", "pct_rata", "p_ri", "p_ri_A", "lo_ri_A", "hi_ri_A", "p_ri_B", "lo_ri_B", "hi_ri_B",
        "se_kab", "p_t_kab", "mde_pct", "n_satuan", "n_kab", "n_tarikan"]
SE_ = SE_[COLS]
SE_.to_csv(OUT / "p76_sensitivitas.csv", index=False)
with pd.option_context("display.width", 330, "display.max_columns", 50, "display.max_colwidth", 52, "display.max_rows", 600):
    log.info("SENSITIVITY (EXPLORATORY; 1,000 RI draws; exposure variants per own SD):\n"
             + SE_[["varian", "model", "spek", "koef", "b", "bintang", "pct_rata", "p_ri", "lo_ri_A", "hi_ri_A", "n_satuan"]].round(3).to_string(index=False))
LO = pd.DataFrame(RL)
LO.to_csv(OUT / "p76_loso.csv", index=False)
with pd.option_context("display.width", 330, "display.max_columns", 50, "display.max_rows", 600):
    log.info("LEAVE-ONE-SEQUENCE-OUT, spec 2 (1,000 RI draws):\n" + LO[["rangkaian_dibuang", "model", "koef", "b", "bintang", "p_ri_A", "p_ri_B"]].round(3).to_string(index=False))
ref = SE_[(SE_.varian.str.startswith("utama")) & (SE_.spek == "2_ProvGel")].set_index("koef")
for kf, g_ in LO.groupby("koef"):
    log.info(f"LOSO range {kf}: full {ref.b[kf]:.4f} (p {ref.p_ri_A[kf]:.3f}); min {g_.b.min():.4f} (without {g_.rangkaian_dibuang[g_.b.idxmin()]}), max "
             f"{g_.b.max():.4f} (without {g_.rangkaian_dibuang[g_.b.idxmax()]}); RI p min {g_.p_ri_A.min():.3f}, max {g_.p_ri_A.max():.3f}; "
             f"share of leave-one-out fits with p < 0.10: {float((g_.p_ri_A < .10).mean()):.3f}, p < 0.05: {float((g_.p_ri_A < .05).mean()):.3f}")
pd.DataFrame(NOTE).to_csv(OUT / "p76_sensitivitas_catatan.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "p76_cek_sensitivitas.csv", index=False)
for f in ("sensitivitas", "loso", "loso_rangkaian", "sensitivitas_catatan", "cek_sensitivitas"):
    log.info(f"output p76_{f}.csv  sha256 {K.sha256(OUT / f'p76_{f}.csv')}")
log.info("# done (EXPLORATORY)")
