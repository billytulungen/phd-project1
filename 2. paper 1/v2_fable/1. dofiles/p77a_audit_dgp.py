"""
p77a_audit_dgp.py  (v2_fable; deviations D108 and D108a, logged BEFORE this code; EXPLORATORY)
-----------------
PART 0 of D108: audit of the data-generating process and of the specification, run as a GATE before parts 1-6.
  0a outcome: raw item r1301a per wave (values, missing, label in the layout files), the cleaned village file
     (1 / 0 / missing), the unit rule; whether a missing ever becomes 0.
  0b unit aggregation: member villages per unit-wave, changes, the "any member reports" rule; member count as an
     OUTCOME of M1 (G~) and M2 (N~, L~); variant outcome = share of members reporting; variant with member-count class
     x wave effects. RI 5,000 draws (S3, seed 20261212), method A, stars from the RI p-value.
  0c province and district used for the fixed effects: constant within unit? source; units with province code 0;
     province of the member villages' PODES codes against the FE province by wave; smallest province x wave cells.
  0d balanced panel: KRB-high units outside the sample, why, and their exposure against the sample (Palu, Lombok).
  0e timing: share of N and F inside the 12-month recall window per wave; largest sequences of N with their lag.
  0f independent replication of M1: a temporary file for reghdfe (p77a_reghdfe.do), compared in p77a_reghdfe_banding.py.
PODES 2005/2008 are read only for presence / missingness of a record (structure), never for estimation.
Output: 5. output/tables/p77_0{a_luaran,b_anggota,b_varian,c_provinsi,d_seimbang,e_waktu}.csv, p77_0_cek.csv
        (aggregates only); 3. temp/p77_m1.dta (temporary, deleted by the caller); 2. log/p77a_audit_dgp.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p77a_audit_dgp.py"   (smoke: P77_SMOKE=1 P77_OUT=dir)
"""
import glob
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p76_umum as E  # noqa: E402
import p77_umum as E7  # noqa: E402

K, U, N, NW5, B11, SPECS, EN, cB, cP = E.K, E.U, E.N, E.NW5, E.B11, E.SPECS, E.EN, E.cB, E.cP
SMOKE = os.environ.get("P77_SMOKE", "0") == "1"
log = K.get_log("p77a_audit_dgp" + ("_smoke" if SMOKE else ""))
NRI, SEED_RI = (30 if SMOKE else 5000), 20261212
OUT = Path(os.environ["P77_OUT"]) if SMOKE else K.TAB
CEK = []


def cek(nama, nilai, lolos, ket="", wajib=True):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    if wajib:
        assert lolos, nama


def save(name: str, df: pd.DataFrame) -> None:
    df.to_csv(OUT / f"p77_{name}.csv", index=False)
    with pd.option_context("display.width", 330, "display.max_columns", 50, "display.max_colwidth", 110, "display.max_rows", 500):
        log.info(f"table p77_{name}.csv:\n" + df.round(4).to_string(index=False))


RAWDIR = K.INPUT / "PODES"
# ═══ 0a: outcome ════════════════════════════════════════════════════════════════════════════════════════════
A0 = []
FILES = {2011: "PODES 2011/podes11.dta", 2014: "PODES 2014/podes14.dta", 2018: "PODES 2018/podes18.dta", 2021: "PODES 2021/podes21_desa_*.dta",
         2024: "PODES 2024/podes2024_desa_*.dta"}
LAY = {2011: "PODES 2011/Layout Podes 2011 Desa.xlsx", 2014: "PODES 2014/Layout Data Podes 2014.xlsx", 2018: "PODES 2018/Layout Podes 2018.xlsx",
       2021: "PODES 2021/Layout_PODES 2021_Desa_final.xlsx", 2024: "PODES 2024/Layout_PODES2024_desa.xlsx"}
RAWN = {}
for w, pat in FILES.items():
    for f in sorted(glob.glob(str(RAWDIR / pat))):
        col = [c for c in pd.read_stata(f, iterator=True).variable_labels() if c.lower() == "r1301a"]
        if col:
            s = pd.to_numeric(pd.read_stata(f, columns=col, convert_categoricals=False)[col[0]], errors="coerce")
            RAWN[w] = dict(n=len(s), ya=int((s == 1).sum()), tidak=int((s == 2).sum()), lain=int((s.notna() & ~s.isin([1, 2])).sum()), kosong=int(s.isna().sum()))
            A0.append(dict(tingkat="mentah (berkas PODES)", gelombang=w, sumber=Path(f).name + ":" + col[0], **RAWN[w], pct_ya=100 * RAWN[w]["ya"] / len(s)))
    lab = "BELUM TERVERIFIKASI (butir tidak ditemukan di berkas layout)"
    try:
        for sh, d in pd.read_excel(RAWDIR / LAY[w], sheet_name=None, header=None, dtype=str).items():
            hit = d[d.apply(lambda r: r.astype(str).str.fullmatch(r"(?i)\s*r1301a\s*").any(), axis=1)]
            if len(hit):
                lab = " | ".join(x for x in hit.iloc[0].dropna().astype(str).tolist())[:230]
                break
    except Exception as ex:  # noqa: BLE001
        lab = f"BELUM TERVERIFIKASI (layout tidak terbaca: {type(ex).__name__})"
    A0.append(dict(tingkat="layout", gelombang=w, sumber=Path(LAY[w]).name, keterangan=lab))
V = pd.read_parquet(K.P / "4. cleandata/podes_desa_gelombang.parquet", columns=["code", "wave", "conf_any"])
V = V[V.wave.isin(B11)]
V["code"] = V.code.astype(str).str.zfill(10)
CWA = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet")
CW = CWA[CWA.wave.isin(B11) & CWA.unit_id.isin(set(E.ID))]
Mv = CW.merge(V, on=["wave", "code"], how="left", validate="1:1")
for w in B11:
    for nm, d in (("bersih desa, nasional", V[V.wave == w]), ("bersih desa, anggota satuan sampel", Mv[Mv.wave == w])):
        A0.append(dict(tingkat=nm, gelombang=w, sumber="podes_desa_gelombang.parquet: conf_any", n=len(d), ya=int((d.conf_any == 1).sum()),
                       tidak=int((d.conf_any == 0).sum()), lain=int((d.conf_any.notna() & ~d.conf_any.isin([0, 1])).sum()), kosong=int(d.conf_any.isna().sum()),
                       pct_ya=100 * float((d.conf_any == 1).mean())))
gv = Mv.groupby(["unit_id", "wave"])
nn, one, cnt = gv.size(), gv.conf_any.max(), gv.conf_any.count()
Yrep = (100 * one.where((one == 1) | (cnt == nn))).unstack().reindex(index=E.ID.to_numpy(), columns=B11).to_numpy(float)
NVIL = nn.unstack().reindex(index=E.ID.to_numpy(), columns=B11).to_numpy(float)
YSH = (100 * gv.conf_any.mean().where(cnt == nn)).unstack().reindex(index=E.ID.to_numpy(), columns=B11).to_numpy(float)
for j, w in enumerate(B11):
    A0.append(dict(tingkat="satuan sampel (y p04)", gelombang=w, sumber="p04_ide3_krb_B11.dta: y", n=N, ya=int((E.Y[:, j] == 100).sum()), tidak=int((E.Y[:, j] == 0).sum()),
                   lain=int((~np.isin(E.Y[:, j], [0, 100])).sum()), kosong=int(np.isnan(E.Y[:, j]).sum()), pct_ya=float(E.Y[:, j].mean()),
                   keterangan=f"satuan dengan anggota tak menjawab {int((cnt != nn).unstack().reindex(index=E.ID.to_numpy(), columns=B11).to_numpy()[:, j].sum())}; "
                              f"anggota tanpa rekaman PODES {int((~CW[CW.wave == w].has_podes).sum())}"))
save("0a_luaran", pd.DataFrame(A0))
cek("0a-1 raw r1301a has only codes 1 and 2 and no missing in every wave 2011-2024", str({w: (r["lain"], r["kosong"]) for w, r in RAWN.items()}),
    all(r["lain"] == 0 and r["kosong"] == 0 for r in RAWN.values()), wajib=False)
cek("0a-2 unit y of p04 = strict any-member rule on the cleaned village item (max |diff|; missing)", f"{np.nanmax(np.abs(Yrep - E.Y)):.1e}; {int(np.isnan(Yrep).sum())}",
    np.nanmax(np.abs(Yrep - E.Y)) == 0 and not np.isnan(Yrep).any(), wajib=False)
nat = {w: V[V.wave == w] for w in B11}
cek("0a-3 cleaned village file: yes-count equals the raw yes-count per wave (2011: raw file without the West Sumatra nagari form)",
    str({w: (int((nat[w].conf_any == 1).sum()), RAWN[w]["ya"]) for w in B11}),
    all(int((nat[w].conf_any == 1).sum()) == RAWN[w]["ya"] for w in B11 if w != 2011), wajib=False,
    ket=f"missing conf_any in the cleaned file by wave {dict((w, int(nat[w].conf_any.isna().sum())) for w in B11)}")

# ═══ 0b: unit aggregation (descriptive part) ════════════════════════════════════════════════════════════════
B0 = []
for j, w in enumerate(B11):
    n_ = NVIL[:, j]
    B0.append(dict(butir=f"desa anggota per satuan, {w}", rata=n_.mean(), median=np.median(n_), p90=np.quantile(n_, .9), maks=n_.max(), pangsa_lebih_dari_1=(n_ > 1).mean(),
                   rata_y_bila_1_anggota=E.Y[n_ == 1, j].mean(), rata_y_bila_2=E.Y[n_ == 2, j].mean() if (n_ == 2).any() else np.nan,
                   rata_y_bila_3_4=E.Y[(n_ >= 3) & (n_ <= 4), j].mean() if ((n_ >= 3) & (n_ <= 4)).any() else np.nan,
                   rata_y_bila_5_lebih=E.Y[n_ >= 5, j].mean() if (n_ >= 5).any() else np.nan))
    if j:
        dlt = NVIL[:, j] - NVIL[:, j - 1]
        B0.append(dict(butir=f"perubahan jumlah anggota {B11[j - 1]} -> {w}", rata=dlt.mean(), pangsa_naik=(dlt > 0).mean(), pangsa_turun=(dlt < 0).mean()))
B0.append(dict(butir="satuan yang jumlah anggotanya pernah berubah 2011-2024", pangsa_naik=float((NVIL.max(1) != NVIL.min(1)).mean()),
               rata=float((NVIL.max(1) - NVIL.min(1)).mean())))
B0.append(dict(butir="korelasi y (0/100) dengan jumlah anggota, gabungan", rata=float(np.corrcoef(E.Y.ravel(), NVIL.ravel())[0, 1]),
               median=float(np.corrcoef(E.Y.ravel(), np.log(NVIL.ravel()))[0, 1])))
save("0b_anggota", pd.DataFrame(B0))
KLS = np.digitize(NVIL, [1.5, 2.5, 4.5])                           # classes 1, 2, 3-4, >= 5
CODES = KLS * NW5 + np.arange(NW5)[None, :]

# ═══ 0c: province and district of the fixed effects ═════════════════════════════════════════════════════════
PD_ = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn"])
PD_ = PD_[PD_.uid.isin(set(E.S["uid"]))]
nu_ = PD_.groupby("uid")[["prov", "kabn"]].nunique()
D10 = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "prov", "adm1"]).drop_duplicates("uid").set_index("uid").reindex(E.S["uid"])
C0 = [dict(butir="satuan dengan lebih dari satu kode provinsi sepanjang gelombang (p04)", nilai=int((nu_.prov > 1).sum())),
      dict(butir="satuan dengan lebih dari satu kode kabupaten sepanjang gelombang (p04)", nilai=int((nu_.kabn > 1).sum())),
      dict(butir="asal kode provinsi", nilai="d10_paparan_alternatif_v3.py baris 215: prov = pd.factorize(adm1)[0] + 1",
           keterangan="adm1 = provinsi poligon HDX (batas 2020, 34 provinsi) dari c11_units_titik; satu nilai per satuan, tidak berubah waktu; adm1 kosong -> factorize -1 -> kode 0"),
      dict(butir="satuan sampel dengan kode provinsi 0 (adm1 kosong, digabung dalam SATU sel FE)", nilai=int((E.PROV == 0).sum()),
           keterangan=f"adm1 kosong pada satuan itu: {int(D10.adm1[E.PROV == 0].isna().sum())}")]
Mv["prov_kode"] = Mv.code.str[:2]
modal = Mv.groupby(["unit_id", "wave"]).prov_kode.agg(lambda s: s.value_counts().index[0]).unstack().reindex(index=E.ID.to_numpy(), columns=B11)
z0 = modal[E.PROV == 0]
C0.append(dict(butir="provinsi menurut kode PODES desa anggota untuk satuan berkode 0 (kode: jumlah satuan, gelombang 2024)", nilai=str(z0[2024].value_counts().to_dict()),
               keterangan=f"gelombang 2011: {z0[2011].value_counts().to_dict()}"))
adm = D10.adm1.astype(str).str[-2:].to_numpy()
for j, w in enumerate(B11):
    mm = (modal[w].to_numpy() != adm) & (E.PROV != 0)
    pr = pd.Series(list(zip(adm[mm], modal[w].to_numpy()[mm]))).value_counts().head(6).to_dict()
    C0.append(dict(butir=f"satuan yang kode provinsi PODES desa anggotanya berbeda dari provinsi FE, {w}", nilai=int(mm.sum()),
                   keterangan="(provinsi FE, kode PODES): jumlah " + str(pr)))
cell = pd.Series(E.PROV).value_counts()
C0.append(dict(butir="provinsi FE: jumlah, satuan terkecil per provinsi", nilai=int(cell.size), keterangan=f"provinsi dengan < 30 satuan: {cell[cell < 30].to_dict()}"))
# outcome-free weight of the province-0 units in the identifying variation of G~ under spec 2
PAP = E.Paparan(E.KA)
OBS = PAP.ukur(E.tq)
P74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "mu_G", "mu_N", "mu_L", "mu_NL"])
MU = {k: P74.pivot(index="uid", columns="wave", values="mu_" + k).reindex(index=E.S["uid"], columns=B11).to_numpy() for k in ("G", "N", "L", "NL")}
SD = E.skala(OBS)
ALL = E.Sampel("semua")
xg = ALL.dm((OBS["G"] - MU["G"]) / SD["G"], "P").reshape(N, NW5)
C0.append(dict(butir="pangsa variasi pengidentifikasi G~ spek 2 dari satuan berkode provinsi 0 (tanpa luaran)", nilai=float((xg[E.PROV == 0] ** 2).sum() / (xg ** 2).sum())))
save("0c_provinsi", pd.DataFrame(C0))
cek("0c-1 province and district codes are constant within unit", f"{int((nu_.prov > 1).sum())}; {int((nu_.kabn > 1).sum())}", (nu_.prov.max() == 1) and (nu_.kabn.max() == 1), wajib=False)
cek("0c-2 no unit has a missing province pooled into a pseudo-province", int((E.PROV == 0).sum()), (E.PROV == 0).sum() == 0, wajib=False,
    ket="FINDING if > 0: adm1 missing -> province code 0 -> one province x wave cell for units of different provinces")

# ═══ 0d: balanced panel ═════════════════════════════════════════════════════════════════════════════════════
Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
FL = pd.read_parquet(K.CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "krb_high", "seimbang"]).query("wave == 2011").set_index("uid").reindex(Z["uid"])
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta")
outm = (FL.krb_high.to_numpy() == 1) & (FL.seimbang.to_numpy() == 0)
D0 = [dict(butir="satuan di d21b (semua satuan crosswalk)", nilai=len(KRB), keterangan=f"kelas KRB kosong {int(KRB.krb_kelas_maks.isna().sum())}; KRB tinggi {int((KRB.krb_high == 1).sum())}"),
      dict(butir="satuan KRB tinggi di semesta p17", nilai=int((FL.krb_high == 1).sum())),
      dict(butir="satuan KRB tinggi di sampel seimbang", nilai=int(((FL.krb_high == 1) & (FL.seimbang == 1)).sum())),
      dict(butir="satuan KRB tinggi di LUAR sampel", nilai=int(outm.sum()))]
ID_all = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid").set_index("uid").unit_id
uo = ID_all.reindex(Z["uid"][outm])
W7 = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
hp = CWA[CWA.unit_id.isin(set(uo.dropna()))].groupby(["unit_id", "wave"]).has_podes.any().unstack().reindex(index=uo.to_numpy(), columns=W7)
D01 = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet", columns=["unit_id", "wave", "conf_any"])
ya_ = D01[D01.unit_id.isin(set(uo.dropna()))].assign(ada=lambda d: d.conf_any.notna()).pivot(index="unit_id", columns="wave", values="ada").reindex(index=uo.to_numpy(), columns=W7)
D0.append(dict(butir="satuan luar: tanpa rekaman PODES kita per gelombang (has_podes salah atau tak ada baris)", nilai=str({w: int((hp[w] != True).sum()) for w in W7})))   # noqa: E712
D0.append(dict(butir="satuan luar: y ketat kosong atau tak ada baris per gelombang", nilai=str({w: int((ya_[w] != True).sum()) for w in W7})))   # noqa: E712
only0508 = ((ya_[[2011, 2014, 2018, 2021, 2024]] == True).all(axis=1))   # noqa: E712
D0.append(dict(butir="satuan luar yang lengkap 2011-2024 (keluar hanya karena 2005/2008)", nilai=int(only0508.sum())))
D0.append(dict(butir="satuan luar yang kosong pada 2021 atau 2024", nilai=int(((ya_[2021] != True) | (ya_[2024] != True)).sum())))   # noqa: E712
lat_o, lon_o = np.radians(Z["ulat"][outm]), np.radians(Z["ulon"][outm])
KO = U.kernel_allen(lat_o, lon_o, E.EL, E.ipe)
Wg, Wn = PAP.bobot(E.tq)
Go, No = np.asarray(KO @ Wg[:, cB]), np.asarray(KO @ (Wg[:, cB] * Wn))
lab, SIDX, hd = E.ML["label"], E.ML["SIDX"], E.tq[E.ML["sq_codes"]]
hq = E.EL.iloc[E.ML["sq_codes"]]
palu = np.flatnonzero(lab == "M7.5 2018-09 luar_slab")
lomb = np.flatnonzero((hq.time.dt.strftime("%Y-%m").isin(["2018-07", "2018-08"]).to_numpy()) & hq.latitude.between(-9.5, -7.5).to_numpy()
                      & hq.longitude.between(115.5, 118.0).to_numpy() & (hq.mag.to_numpy() >= 6.0))
assert len(palu) == 1 and len(lomb) >= 1
log.info(f"Palu sequence: {lab[palu].tolist()}; Lombok sequences (heads Jul-Aug 2018, M >= 6, lat -9.5..-7.5, lon 115.5..118): {lab[lomb].tolist()}")
qP, qL = np.isin(SIDX, palu), np.isin(SIDX, lomb)
for nm, G_, N_, KK in (("di sampel", OBS["G"], OBS["N"], E.KA), ("di luar sampel", Go, No, KO)):
    row = dict(butir=f"paparan satuan KRB tinggi {nm}", nilai=G_.shape[0],
               keterangan=f"rata-rata G per gelombang {G_.mean(0).round(3).tolist()}; rata-rata N {N_.mean(0).round(3).tolist()}; N 2021 > 0 {float((N_[:, 3] > 0).mean()):.4f}; "
                          f"terkena rangkaian Palu {float((np.asarray(KK[:, qP].sum(1)).ravel() > 0).mean()):.4f}; terkena rangkaian Lombok "
                          f"{float((np.asarray(KK[:, qL].sum(1)).ravel() > 0).mean()):.4f}")
    D0.append(row)
for j, w in enumerate(B11):
    t_ = stats.ttest_ind(No[:, j], OBS["N"][:, j], equal_var=False)
    t2 = stats.ttest_ind(Go[:, j], OBS["G"][:, j], equal_var=False)
    D0.append(dict(butir=f"selisih rata-rata luar - sampel, {w}", nilai=float(No[:, j].mean() - OBS["N"][:, j].mean()),
                   keterangan=f"N: p Welch {t_.pvalue:.3f}; G: selisih {float(Go[:, j].mean() - OBS['G'][:, j].mean()):.3f}, p Welch {t2.pvalue:.3f} (deskriptif; {int(outm.sum())} satuan luar)"))
adm_o = pd.read_parquet(K.CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "adm1"]).set_index("unit_id").adm1.reindex(uo.to_numpy())
D0.append(dict(butir="satuan luar menurut provinsi (adm1)", nilai=str(adm_o.value_counts(dropna=False).to_dict())))
save("0d_seimbang", pd.DataFrame(D0))

# ═══ 0e: timing ═════════════════════════════════════════════════════════════════════════════════════════════
W12 = np.column_stack([((E.tq >= E.WIN[j]) & (E.tq < EN[c]) & (E.tq >= E.T_MULAI)).astype(float) for j, c in enumerate(cB)])
N12, F_, F12 = np.asarray(E.KA @ (Wg[:, cB] * Wn * W12)), np.asarray(E.KA @ Wn), np.asarray(E.KA @ (Wn * W12))
T0_ = []
kern = E.kern
for j, w in enumerate(B11):
    zs = kern.comp(Wg[:, cB[j]] * Wn[:, j])[2]
    tot = np.bincount(kern.gs, zs, minlength=len(lab))
    o = np.argsort(-tot)[:4]
    T0_.append(dict(gelombang=w, awal_pencacahan=str((U.T0 + pd.Timedelta(days=float(EN[cB[j]]))).date()), awal_jendela_ingatan=str((U.T0 + pd.Timedelta(days=float(E.WIN[j]))).date()),
                    pangsa_N_dalam_jendela_12_bulan=float(N12[:, j].sum() / OBS["N"][:, j].sum()), pangsa_F_dalam_jendela=float(F12[:, j].sum() / F_[:, j].sum()),
                    pangsa_satuan_N_pos=float((OBS["N"][:, j] > 0).mean()), pangsa_satuan_N_pos_yang_punya_gempa_di_jendela=float((N12[:, j][OBS["N"][:, j] > 0] > 0).mean()),
                    rangkaian_terbesar_N="; ".join(f"{lab[s]} {100 * tot[s] / tot.sum():.1f}% ({(EN[cB[j]] - hd[s]) / 30.4375:.0f} bln sebelum pencacahan)" for s in o)))
save("0e_waktu", pd.DataFrame(T0_))

# ═══ 0b (estimation part) and 0f: variants with RI ══════════════════════════════════════════════════════════
SMP = {"acuan (y, FE biasa)": ALL, "luaran = jumlah desa anggota": E.Sampel("n anggota", y=NVIL),
       "luaran = 100 x pangsa anggota yang melapor": E.Sampel("pangsa", y=YSH), "FE tambahan: kelas jumlah anggota x gelombang": E7.SampelFE("fe anggota", CODES)}
MODS = {"M1 G": ["G"], "M2 N, L": ["N", "L"]}
To, Eo = E.suku(OBS, MU, SD), E.harap(MU, SD)
EST = {}
for nm, s_ in SMP.items():
    for sp, fe in SPECS.items():
        t_, e_ = s_.dms(To, fe, "GNL"), s_.dms(Eo, fe, "GNL")
        for mn, keys in MODS.items():
            EST[nm, sp, mn] = s_.Est(mn, sp, keys, t_, e_, s_.yt[fe])
rng = np.random.default_rng(SEED_RI)
for b in range(NRI):
    T = E.suku(PAP.ukur(E.DRAW["S3"](rng)), MU, SD)
    cache = {}
    for (nm, sp, mn), est in EST.items():
        if (nm, sp) not in cache:
            cache[nm, sp] = SMP[nm].dms(T, SPECS[sp], "GNL")
        est.add(cache[nm, sp])
    if (b + 1) % 250 == 0:
        log.info(f"  0b RI: {b + 1}/{NRI} draws")
R = []
for (nm, sp, mn), est in EST.items():
    for r in E.rapikan(est.rows(E.LAB, E.UNI), "A"):
        R.append(dict(varian=nm, **r, rata_luaran=SMP[nm].ybar))
RV = pd.DataFrame(R)[["varian", "model", "spek", "koef", "b", "bintang", "pct_rata", "p_ri", "lo_ri_A", "hi_ri_A", "p_ri_B", "se_kab", "rata_luaran", "n_tarikan"]]
save("0b_varian", RV)
if not SMOKE:
    P76 = pd.read_csv(K.TAB / "p76_utama.csv")
    a_ = P76[(P76.skema == "S3") & P76.model.isin(["M1 G", "M2 N, L"])].sort_values(["model", "spek", "koef"])[["b", "se_kab", "p_ri_A"]].to_numpy(float)
    b_ = pd.DataFrame([r for (nm, sp, mn), est in EST.items() if nm.startswith("acuan") for r in est.rows(E.LAB, E.UNI, sets=False)]
                      ).sort_values(["model", "spek", "koef"])[["b", "se_kab", "p_ri_A"]].to_numpy(float)
    cek("0f-0 reference M1 and M2 recomputed here = p76_utama.csv (max |diff| b, SE, RI p)", f"{np.abs(a_ - b_).max():.1e}", np.abs(a_ - b_).max() < 1e-9)
    fr = []
    for j, w in enumerate(B11):
        fr.append(pd.DataFrame({"uid": E.S["uid"], "wave": w, "prov": E.PROV, "kab": E.KAB, "y": E.Y[:, j], "xG": (OBS["G"][:, j] - MU["G"][:, j]) / SD["G"],
                                "xN": (OBS["N"][:, j] - MU["N"][:, j]) / SD["N"], "xL": (OBS["L"][:, j] - MU["L"][:, j]) / SD["L"]}))
    pd.concat(fr, ignore_index=True).to_stata(K.V2 / "3. temp" / "p77_m1.dta", write_index=False, version=118)
    log.info("temporary file for reghdfe written: 3. temp/p77_m1.dta")
pd.DataFrame(CEK).to_csv(OUT / "p77_0_cek.csv", index=False)
log.info("PART 0 checks: " + "; ".join(f"{c['cek'].split()[0]} {'OK' if c['lolos'] else 'FAILED'}" for c in CEK))
for f in sorted(OUT.glob("p77_0*.csv")):
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done (part 0)")
