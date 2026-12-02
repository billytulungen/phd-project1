"""
q38_ringkas_mekanisme.py  (v2_fable; deviation D154, logged BEFORE this code; EXPLORATORY)
------------------------
Summary of the full mechanism battery: every item estimated by q34 (q33 items), q34_lain (q35) and q34_semua (q37).
  Locked cell (D154): PU040, index 10 (MMI_SM), unit + province x wave (F2), NATIVE base of the item (first wave
  >= 2011 in which it exists), SE clustered by kecamatan (district p alongside).
  Units: coefficient per 1 SD of the stock in the COMMON panel (base 2011, same population, waves 2011-2024),
  b_common = b / sd_g(row) * SD_common, because q34's per-SD scaling is not comparable across bases (D153).
  Consistency: sign in the 12 cells (PU040/PU025 x index 9/10 x F1/F3/F2) at the native base.
  Multiple testing: Benjamini-Hochberg q within family, separately for kecamatan and district p.
  Survivors (q_kec < 0.10): (i) COVID controls V2 (village COVID outbreak) and V3 (district x wave FE) as q36;
  (ii) step two, descriptive: TWFE of the main outcome y on the item (per SD of the item), unit + province x wave,
  same units; sign(G->M) x sign(M->Y) < 0 is "consistent with" M carrying part of the decline. Not mediation.
Output: 5. output/tables/q38/q38_{ringkas,penyintas,cek}.csv, q38_ringkas.tex; 2. log/q38_ringkas_mekanisme.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q38_ringkas_mekanisme.py"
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
OUT = TAB / "q38"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q38_ringkas_mekanisme")
log.info("# q38 started (D154)")
CEK = []
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def bh(p):
    """Benjamini-Hochberg q-values."""
    p = np.asarray(p, float)
    n = len(p)
    o = np.argsort(p)
    q = p[o] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(n)
    out[o] = np.minimum(q, 1)
    return out


# ═════ 1. results of all items ════════════════════════════════════════════════════════════════════════════════
SRC = [("q34", "q33"), ("q34_lain", "q35"), ("q34_semua", "q37")]
R = []
for fo, src in SRC:
    d = pd.read_csv(TAB / fo / "q34_hasil.csv").assign(sumber=src)
    R.append(d)
R = pd.concat(R, ignore_index=True)
first = R.drop_duplicates("luaran")[["luaran", "sumber"]].set_index("luaran").sumber     # earlier source wins
R = R[R.sumber == R.luaran.map(first)]
dup = sorted(set(pd.read_csv(TAB / "q34_semua/q34_hasil.csv").luaran) & set(pd.read_csv(TAB / "q34/q34_hasil.csv").luaran) - {"y"})
log.info(f"items present in more than one source (earlier source kept): {dup}")
cek("C0 y identical across sources (q34 vs q34_semua, base 2011 PU040 MMI F2)",
    "", abs(pd.read_csv(TAB / "q34_semua/q34_hasil.csv").query("basis==2011 & populasi=='PU040' & indeks=='MMI_SM' & spek==2 & luaran=='y'").b.iloc[0]
            - R.query("basis==2011 & populasi=='PU040' & indeks=='MMI_SM' & spek==2 & luaran=='y'").b.iloc[0]) < 1e-10)

FAM = {}
for k in ["konflik_vil", "konflik_grp", "konflik_sec", "konflik_gov", "konflik_stu", "konflik_eth"]:
    FAM[k] = "D Penguraian luaran"
for k in ["kej_theft", "kej_robbery", "kej_assault", "kej_arson", "kej_murder", "kej_drugs", "kej_fraud", "kej_rape", "kej_gambling"]:
    FAM[k] = "P Pembeda: kejahatan individu"
for k in ["gotong_kebiasaan", "gotong_musibah_ada", "gotong_musibah_mayoritas", "gotong_umum_mayoritas", "kerjabakti_sejak_jan",
          "musy_n", "lembaga_adat", "lembaga_air", "lembaga_pokmas", "lembaga_tani", "lembaga_taruna", "olahraga_jenis_n",
          "koperasi_n", "kospin_n", "ibadah_n", "ruang_publik", "kam_inisiatif_warga", "lapangan_n", "pub_karaoke"]:
    FAM[k] = "K8 Modal sosial dan sarana berkumpul"
for k in ["kam_pos", "kam_regu", "kam_linmas_tambah", "linmas_n", "polisi_pos"]:
    FAM[k] = "K9 Keamanan dan aparat"
for k in ["sinyal_ada", "sinyal_kuat", "internet_4g", "bts_ada", "hp_mayoritas"]:
    FAM[k] = "K4 Informasi dan komunikasi"
for k in ["jalan_aspal", "jalan_r4_tahun", "penerangan_jalan", "lapangan_rusak_n"]:
    FAM[k] = "K1 Barang publik: layanan dan infrastruktur"
for k in ["pasar_bangunan", "sktm_asinh"]:
    FAM[k] = "K3 Ekonomi lokal"
for k in ["jalur_evakuasi", "peringatan_dini"]:
    FAM[k] = "K5 Respons bencana"
for k in ["tki_ada", "keluarga_ln"]:
    FAM[k] = "K6 Lingkungan, permukiman, migrasi"
KAT = pd.read_csv(TAB / "q37/q37_katalog.csv").drop_duplicates("butir").set_index("butir")
for k, f in KAT.keluarga.items():
    FAM.setdefault(k, {"K1 pendidikan": "K1 Barang publik: pendidikan", "K1 kesehatan": "K1 Barang publik: kesehatan",
                       "K1 sanitasi": "K1 Barang publik: air, sanitasi, energi", "K1 energi": "K1 Barang publik: air, sanitasi, energi",
                       "K1 layanan": "K1 Barang publik: layanan dan infrastruktur", "K2 tata kelola": "K2 Tata kelola",
                       "K3 ekonomi": "K3 Ekonomi lokal", "K4 informasi": "K4 Informasi dan komunikasi",
                       "K5 respons bencana": "K5 Respons bencana", "K6 lingkungan": "K6 Lingkungan, permukiman, migrasi",
                       "K7 tahap pertama/plasebo": "K7 Tahap pertama dan plasebo"}[f])
R = R[R.luaran != "y"].copy()
missing_fam = sorted(set(R.luaran) - set(FAM))
cek("C1 every item has a family", missing_fam or "none", not missing_fam)
R["keluarga"] = R.luaran.map(FAM)

# native base and common SD
b11 = R[R.basis == 2011]
first_wave = b11.drop_duplicates("luaran").set_index("luaran").gelombang.str[:4].astype(int)
R["basis_asli"] = R.luaran.map(first_wave.clip(lower=2011))
Q = pd.read_csv(TAB / "q34/q34_hasil.csv")
SDC = Q[(Q.basis == 2011) & (Q.luaran == "y")].groupby(["populasi", "indeks"]).sd_g.first()      # 2011-2024 panel
log.info(f"common SD (base 2011, waves 2011-2024): {SDC.round(4).to_dict()}")
R["sd_bersama"] = [SDC[(p, i)] for p, i in zip(R.populasi, R.indeks)]
for c in ["b", "se_kec", "se_kab", "ci_bawah", "ci_atas"]:
    R[c + "_sb"] = R[c] / R.sd_g * R.sd_bersama
N = R[R.basis == R.basis_asli]
cons = (N[N.populasi.isin(["PU040", "PU025"])].groupby("luaran")
        .apply(lambda g: pd.Series({"sel": len(g), "neg": int((g.b < 0).sum()), "neg_sig": int(((g.b < 0) & (g.p_kec < .1)).sum()),
                                    "pos_sig": int(((g.b > 0) & (g.p_kec < .1)).sum())})))
L0 = N[(N.populasi == "PU040") & (N.indeks == "MMI_SM") & (N.spek == 2)].set_index("luaran")
cek("C2 one locked cell per item", int(L0.index.duplicated().sum()), not L0.index.duplicated().any())
L0 = L0.join(cons)
L0["q_kec"] = L0.groupby("keluarga").p_kec.transform(bh)
L0["q_kab"] = L0.groupby("keluarga").p_kab.transform(bh)
L0["sumber"] = L0.sumber
cols = ["keluarga", "sumber", "basis_asli", "gelombang", "n_satuan", "n_kec", "n_kab", "rata", "b_sb", "se_kec_sb", "p_kec", "q_kec",
        "se_kab_sb", "p_kab", "q_kab", "sel", "neg", "neg_sig", "pos_sig"]
L0 = L0[cols].sort_values(["keluarga", "p_kec"])
L0.to_csv(OUT / "q38_ringkas.csv")
with pd.option_context("display.width", 250, "display.max_rows", 300, "display.max_colwidth", 30):
    log.info("LOCKED SUMMARY (PU040, index 10, F2, native base; b per common SD; q = BH within family):\n"
             + L0.assign(b=L0.b_sb.round(3), se=L0.se_kec_sb.round(3), pk=L0.p_kec.round(3), qk=L0.q_kec.round(3),
                         pK=L0.p_kab.round(3), qK=L0.q_kab.round(3), mean=L0.rata.round(2),
                         tanda=L0.neg.astype(str) + "/" + L0.sel.astype(str) + " (" + L0.neg_sig.astype(str) + ";" + L0.pos_sig.astype(str) + ")")
             [["keluarga", "basis_asli", "n_satuan", "mean", "b", "se", "pk", "qk", "pK", "qK", "tanda"]].to_string())
cek("C3 cross-check gotong_umum_mayoritas b_common (base 2018) = raw b x SD_common",
    f"{L0.loc['gotong_umum_mayoritas', 'b_sb']:.4f}", abs(L0.loc["gotong_umum_mayoritas", "b_sb"] - (-2.5497 / 0.5921 * 0.8319)) < 2e-3)

# ═════ 2. survivors: COVID controls and step two ══════════════════════════════════════════════════════════════
S = L0[L0.q_kec < 0.10]
S = S[~S.keluarga.str.startswith(("D ", "K7"))]
log.info(f"survivors (q_kec < 0.10, excluding outcome decomposition and K7): {len(S)}: {S.index.tolist()}")
spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)
C = []
for w, (klb, kas) in {2021: ("r709hk2", "r709hk3"), 2024: ("r711hk2", "r711hk3")}.items():
    d = A2.load(w, [klb, kas])
    k, n = pd.to_numeric(d[klb], errors="coerce"), pd.to_numeric(d[kas], errors="coerce")
    o = pd.DataFrame(index=d.index)
    o["cov_klb"] = np.where(k == 1, 1.0, np.where(k == 2, 0.0, np.nan))
    o["cov_kasus"] = np.where(k == 1, np.arcsinh(n.where(n < 9999)), np.where(k == 2, 0.0, np.nan))
    o["wave"] = w
    C.append(o.reset_index())
C = pd.concat(C, ignore_index=True)
C["code"] = C.code.astype(str).str.zfill(10)


def demean(cols, ui, gi, tol=1e-11, it=5000):
    nu, ng = np.bincount(ui), np.bincount(gi)
    Rr = cols.copy()
    for _ in range(it):
        prev = Rr.copy()
        Rr = Rr - np.vstack([np.bincount(ui, Rr[:, j], minlength=len(nu)) / nu for j in range(Rr.shape[1])]).T[ui]
        Rr = Rr - np.vstack([np.bincount(gi, Rr[:, j], minlength=len(ng)) / ng for j in range(Rr.shape[1])]).T[gi]
        if np.abs(Rr - prev).max() < tol:
            break
    return Rr


def ols_cl(y, X, cl):
    X = X.reshape(len(y), -1)
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    kk = np.unique(cl, return_inverse=True)[1]
    NG = kk.max() + 1
    Sc = np.vstack([np.bincount(kk, X[:, j] * e, minlength=NG) for j in range(X.shape[1])]).T
    V = XtXi @ (Sc.T @ Sc) @ XtXi * NG / (NG - 1)
    se = float(np.sqrt(V[0, 0]))
    return float(b[0]), se, float(2 * stats.t.sf(abs(b[0] / se), NG - 1))


SV = []
if len(S):
    XW = pd.read_parquet(CLEAN / "q32_crosswalk_basis.parquet")
    SATB = pd.read_parquet(CLEAN / "q32_satuan_basis.parquet")
    PAP = pd.read_parquet(CLEAN / "q32_paparan_basis.parquet")
    need = S.index.tolist()
    VI = pd.read_parquet(CLEAN / "q33_butir_desa.parquet")
    VI = VI[["wave", "code", "conf_any"] + [c for c in need if c in VI.columns]]
    for f in ("q35_butir_lain", "q37_butir_semua"):
        X = pd.read_parquet(CLEAN / f"{f}.parquet")
        X = X[["wave", "code"] + [c for c in need if c in X.columns and c not in VI.columns]]
        VI = VI.merge(X, on=["wave", "code"], how="outer", validate="1:1")
    VI = VI.merge(C, on=["wave", "code"], how="left", validate="1:1")
    for c in ("cov_klb", "cov_kasus"):
        VI.loc[VI.wave <= 2018, c] = 0.0
    IT = [c for c in VI.columns if c not in ("wave", "code", "conf_any")]
    for b in sorted(S.basis_asli.unique()):
        Wb = [w for w in U.WAVES if w >= b]
        Sb = SATB[(SATB.basis == b) & SATB.balanced & SATB.located & SATB.pu040.astype(bool)].set_index("unit_id")
        x = XW[(XW.basis == b) & XW.wave.isin(Wb) & XW.unit_id.isin(Sb.index)].merge(VI, on=["wave", "code"], how="left", validate="1:1")
        g = x.groupby(["unit_id", "wave"])
        nn, one, cnt = g.size(), g.conf_any.max(), g.conf_any.count()
        UW = g[IT].mean()
        UW["y"] = 100 * one.where((one == 1) | (cnt == nn))
        UW = UW.reset_index().merge(PAP[PAP.basis == b].drop(columns="basis"), on=["unit_id", "wave"], how="left", validate="1:1")
        UW = UW.join(Sb[["prov", "kab", "kec"]], on="unit_id")
        SDb = UW.G_MMI_SM.std(ddof=1)
        for it in S[S.basis_asli == b].index:
            for var in ("V0", "V2", "V3"):
                d = UW[UW[it].notna()]
                if var == "V2":
                    d = d[d[["cov_klb", "cov_kasus"]].notna().all(axis=1)]
                ui = np.unique(d.unit_id, return_inverse=True)[1]
                gi = np.unique((d.kab if var == "V3" else d.prov) + "_" + d.wave.astype(str), return_inverse=True)[1]
                ctrl = [d.cov_klb.to_numpy(float), d.cov_kasus.to_numpy(float)] if var == "V2" else []
                A = demean(np.column_stack([d[it].to_numpy(float), d.G_MMI_SM.to_numpy(float) / SDb] + ctrl), ui, gi)
                bk, sk, pk = ols_cl(A[:, 0], A[:, 1:], d.kec.to_numpy())
                _, sb_, pb = ols_cl(A[:, 0], A[:, 1:], d.kab.to_numpy())
                SV.append(dict(luaran=it, basis=b, uji=f"G->M {var}", b=bk / SDb * SDC[("PU040", "MMI_SM")],
                               se_kec=sk / SDb * SDC[("PU040", "MMI_SM")], p_kec=pk, p_kab=pb, n=len(d)))
            # step two: y on M (per SD of M), unit + province x wave
            d = UW[UW[it].notna() & UW.y.notna()]
            sdm = d[it].std(ddof=1)
            ui = np.unique(d.unit_id, return_inverse=True)[1]
            gi = np.unique(d.prov + "_" + d.wave.astype(str), return_inverse=True)[1]
            A = demean(np.column_stack([d.y.to_numpy(float), d[it].to_numpy(float) / sdm]), ui, gi)
            bk, sk, pk = ols_cl(A[:, 0], A[:, 1:], d.kec.to_numpy())
            _, _, pb = ols_cl(A[:, 0], A[:, 1:], d.kab.to_numpy())
            SV.append(dict(luaran=it, basis=b, uji="M->Y (deskriptif)", b=bk, se_kec=sk, p_kec=pk, p_kab=pb, n=len(d)))
    SV = pd.DataFrame(SV)
    # gate: V0 must equal the locked q34 coefficient (rescaled to the common SD)
    for it in S.index:
        v0 = SV[(SV.luaran == it) & (SV.uji == "G->M V0")].b.iloc[0]
        cek(f"G1 {it} V0 = q34 locked cell", f"{v0:.6f} vs {S.loc[it, 'b_sb']:.6f}", abs(v0 - S.loc[it, "b_sb"]) < 1e-6)
    piv = SV.pivot_table(index="luaran", columns="uji", values=["b", "p_kec"], aggfunc="first")
    piv.columns = [f"{a}|{b_}" for a, b_ in piv.columns]
    piv["konsisten_dengan_penurunan_y"] = np.sign(piv["b|G->M V0"]) * np.sign(piv["b|M->Y (deskriptif)"]) < 0
    SV.to_csv(OUT / "q38_penyintas.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        log.info("SURVIVORS (b per common SD for G->M; y per SD of M for M->Y):\n" + piv.round(3).to_string())

# ═════ 3. LaTeX table (locked cells; stars from kecamatan p) ═════════════════════════════════════════════════
f = lambda v, d=2: f"{v:.{d}f}".replace("-", "$-$").replace(".", ",")  # noqa: E731
st = lambda p: "$^{***}$" if p < 0.01 else "$^{**}$" if p < 0.05 else "$^{*}$" if p < 0.10 else ""  # noqa: E731
T = ["\\begin{longtable}{lrrrrl}", "\\toprule", "Butir & Basis & Rata-rata & Efek per SD (SE kec) & q BH (kec; kab) & Tanda 12 sel \\\\",
     "\\midrule", "\\endhead"]
for fam_, g in L0.groupby("keluarga", sort=True):
    T.append(f"\\multicolumn{{6}}{{l}}{{\\textit{{{fam_}}}}} \\\\")
    for it, r in g.iterrows():
        T.append(f"{it.replace('_', chr(92) + '_')} & {int(r.basis_asli)} & {f(r.rata)} & {f(r.b_sb)}{st(r.p_kec)} ({f(r.se_kec_sb)}) & "
                 f"{f(r.q_kec)}; {f(r.q_kab)} & {int(r.neg)}/{int(r.sel)} ({int(r.neg_sig)}; {int(r.pos_sig)}) \\\\")
T += ["\\bottomrule", "\\end{longtable}"]
(OUT / "q38_ringkas.tex").write_text("\n".join(T) + "\n", encoding="utf-8")
pd.DataFrame(CEK).to_csv(OUT / "q38_cek.csv", index=False)
log.info(f"checks: {len(CEK)} passed; items {len(L0)}; families {L0.keluarga.nunique()}\n# done (D154)")
