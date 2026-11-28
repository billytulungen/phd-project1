"""
p79a_gerbang_data.py  (v2_fable; deviations D110 and D110a, logged BEFORE this code)
-------------------
STEP 0 of D110, a data gate before any pre-trend test: the 2005 and 2008 unit outcomes of the 17,505 sample units.
Checks: raw items (r1202a in podes05_gab.dta, r1201a in podes08.dta), their wording in the layout files, missing is
not zero, the cleaned village file against the raw counts, which 2008 file feeds y (the SILASTIK order 52400 "d3"
block has wrong rows and must not be the source), the unit rule against y of p04_ide3_krb_B05.dta, levels and
transitions. No exposure is used here. Aggregates only.
Output: 5. output/tables/p79_0_gerbang.csv, p79_0_cek.csv; 2. log/p79a_gerbang_data.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p79a_gerbang_data.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
import p73_umum as U  # noqa: E402

log = K.get_log("p79a_gerbang_data")
W7 = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ROWS, CEK = [], []


def baris(bagian, butir, nilai, ket=""):
    ROWS.append(dict(bagian=bagian, butir=butir, nilai=nilai, keterangan=ket))
    log.info(f"[{bagian}] {butir}: {nilai} {ket}")


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")


RAW = K.INPUT / "PODES"
S = U.satuan()
ID = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid").set_index("uid").unit_id.reindex(S["uid"])
N = len(ID)
# raw items and wording
RN = {}
for w, f, col, lay in ((2005, "PODES 2005/podes05_gab.dta", "r1202a", "PODES 2005/Layout_Podes_SE_2005.xls"), (2008, "PODES 2008/podes08.dta", "r1201a", "PODES 2008/Layout Podes 2008.xlsx")):
    cols = [c for c in pd.read_stata(RAW / f, iterator=True).variable_labels() if c.lower() == col]
    d = pd.read_stata(RAW / f, columns=cols + ([c for c in ("sumber05",) if w == 2005]), convert_categoricals=False)
    s = pd.to_numeric(d[cols[0]], errors="coerce")
    RN[w] = dict(n=len(s), ya=int((s == 1).sum()), tidak=int((s == 2).sum()), lain=int((s.notna() & ~s.isin([1, 2])).sum()), kosong=int(s.isna().sum()))
    baris("0a mentah", f"{w}: {Path(f).name}:{cols[0]}", str(RN[w]), f"pangsa ya {100 * RN[w]['ya'] / len(s):.3f}%")
    if w == 2005:
        baris("0a mentah", "2005: baris menurut sumber05 (1 lama, 2 SILASTIK baru, 3 SILASTIK ganti baris rusak, 4 lama dengan butir ditimpa)", str(d.sumber05.value_counts().sort_index().to_dict()),
              f"r1202a kosong menurut sumber05: {s.isna().groupby(d.sumber05).sum().to_dict()}")
    lab = "BELUM TERVERIFIKASI"
    try:
        for sh, L in pd.read_excel(RAW / lay, sheet_name=None, header=None, dtype=str).items():
            hit = L[L.apply(lambda r: r.astype(str).str.fullmatch(rf"(?i)\s*{col}\s*").any(), axis=1)]
            if len(hit):
                lab = " | ".join(hit.iloc[0].dropna().astype(str))[:230]
                break
    except Exception as ex:  # noqa: BLE001
        lab = f"BELUM TERVERIFIKASI ({type(ex).__name__})"
    baris("0b bunyi butir", f"{w}: {Path(lay).name}", lab, "jendela ingatan: 'selama setahun terakhir' (12 bulan sebelum pencacahan)")
baris("0b bunyi butir", "2011-2024 (D108 bagian 0)", "R1301A: Kejadian perkelahian massal di desa/kelurahan selama setahun terakhir",
      "2005 dan 2008 bertanya 'pernah terjadi perkelahian massal selama setahun terakhir' (ya/tidak): konsep dan jendela sama, kalimat berbeda")
# cleaned village file
V = pd.read_parquet(K.P / "4. cleandata/podes_desa_gelombang.parquet", columns=["code", "wave", "conf_any"])
V = V[V.wave.isin(W7)]
V["code"] = V.code.astype(str).str.zfill(10)
CW = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet")
CW = CW[CW.wave.isin(W7) & CW.unit_id.isin(set(ID))]
Mv = CW.merge(V, on=["wave", "code"], how="left", validate="1:1")
for w in (2005, 2008):
    v = V[V.wave == w]
    m = Mv[Mv.wave == w]
    baris("0c bersih", f"{w}: berkas bersih desa, nasional", f"n {len(v)}, ya {int((v.conf_any == 1).sum())}, tidak {int((v.conf_any == 0).sum())}, kosong {int(v.conf_any.isna().sum())}",
          f"mentah: n {RN[w]['n']}, ya {RN[w]['ya']}, tidak {RN[w]['tidak']}, kosong {RN[w]['kosong']}")
    baris("0c bersih", f"{w}: desa anggota satuan sampel", f"n {len(m)}, ya {int((m.conf_any == 1).sum())}, tidak {int((m.conf_any == 0).sum())}, kosong {int(m.conf_any.isna().sum())}",
          f"tanpa rekaman PODES (has_podes salah) {int((~m.has_podes).sum())}; tanpa baris luaran {int(m.conf_any.isna().sum())}")
    cek(f"G1-{w} cleaned village file: yes-count equals the raw file, a raw missing stays missing (never 0), rows differ by at most the 2 malformed 2005 codes",
        f"rows {len(v)} / {RN[w]['n']}; yes {int((v.conf_any == 1).sum())} / {RN[w]['ya']}; missing {int(v.conf_any.isna().sum())} / {RN[w]['kosong'] + RN[w]['lain']}",
        0 <= RN[w]["n"] - len(v) <= 2 and int((v.conf_any == 1).sum()) == RN[w]["ya"] and int(v.conf_any.isna().sum()) == RN[w]["kosong"] + RN[w]["lain"]
        and RN[w]["tidak"] - int((v.conf_any == 0).sum()) == RN[w]["n"] - len(v),
        "2005: two raw rows with malformed codes (kecamatan 5302030, answer 'tidak') are not in the cleaned file")
# which 2008 file: the SILASTIK d3 block (39 villages of kabupaten 9411) must not be the source
v8 = V[V.wave == 2008]
k11, k14 = v8[v8.code.str[:4] == "9411"], v8[v8.code.str[:4] == "9414"]
m8 = Mv[Mv.wave == 2008]
baris("0d sumber 2008", "pembersih 02a membaca", "PODES 2008/podes08.dta (FILES[2008]); berkas SILASTIK pesanan 52400 tidak dibaca",
      "silastik_52400/CATATAN_VERIFIKASI.md: blok d3 (bagian 12-14) salah baris, tidak dipakai")
baris("0d sumber 2008", "desa kab 9411 di berkas bersih 2008", len(k11), f"sama dengan podes08.dta; 32 desa yang hanya ada di SILASTIK tidak ditambahkan (jumlah baris bersih = mentah); kab 9414: {len(k14)} desa")
baris("0d sumber 2008", "desa anggota satuan sampel 2008 di kab 9411 / 9414", f"{int((m8.code.str[:4] == '9411').sum())} / {int((m8.code.str[:4] == '9414').sum())}")
cek("G2 the 2008 cleaned file has exactly the podes08.dta rows (no SILASTIK row added) and no sample member village lies in kabupaten 9411 or 9414",
    f"{len(v8)} / {RN[2008]['n']}", len(v8) == RN[2008]["n"] and int(m8.code.str[:4].isin(["9411", "9414"]).sum()) == 0)
# unit rule against p04 B05
gv = Mv.groupby(["unit_id", "wave"])
nn, one, cnt = gv.size(), gv.conf_any.max(), gv.conf_any.count()
Yrep = (100 * one.where((one == 1) | (cnt == nn))).unstack().reindex(index=ID.to_numpy(), columns=W7).to_numpy(float)
NV = nn.unstack().reindex(index=ID.to_numpy(), columns=W7).to_numpy(float)
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
Y7 = B05.pivot(index="uid", columns="wave", values="y").reindex(index=S["uid"], columns=W7).to_numpy(float)
cek("G3 unit y 2005-2024 of p04_ide3_krb_B05.dta = strict any-member rule on the cleaned village item (max |diff|; missing cells)",
    f"{np.nanmax(np.abs(Yrep - Y7)):.1e}; {int(np.isnan(Yrep).sum())} / {int(np.isnan(Y7).sum())}", np.nanmax(np.abs(Yrep - Y7)) == 0 and (np.isnan(Yrep) == np.isnan(Y7)).all())
miss = np.isnan(Y7)
baris("0c bersih", "satuan sampel dengan y kosong per gelombang (aturan ketat: ada anggota tak menjawab dan tak ada yang melapor)", str(dict(zip(W7, miss.sum(0).tolist()))),
      "kosong TIDAK diisi; 2008: butir mentah r1201a kosong pada 526 desa (211 di kab 3328)")
r8 = pd.read_stata(RAW / "PODES 2008/podes08.dta", columns=["prop", "kab", "r1201a"], convert_categoricals=False)
mk = pd.to_numeric(r8.r1201a, errors="coerce").isna()
baris("0c bersih", "2008: desa dengan r1201a kosong menurut provinsi (kode PODES), enam terbesar", str(r8[mk].prop.astype(str).str.zfill(2).value_counts().head(6).to_dict()),
      f"kabupaten terbesar: {(r8[mk].prop.astype(str).str.zfill(2) + r8[mk].kab.astype(str).str.zfill(2)).value_counts().head(4).to_dict()}")
cek("G5 a missing answer is never turned into 0: units with a member that did not answer and no member reporting have missing y", int(miss[:, 1].sum()),
    bool((np.isnan(Yrep[:, 1]) == ((cnt != nn) & (one != 1)).unstack().reindex(index=ID.to_numpy(), columns=W7).to_numpy()[:, 1]).all()))
B11f = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "y"]).pivot(index="uid", columns="wave", values="y").reindex(index=S["uid"], columns=W7[2:]).to_numpy(float)
cek("G4 y 2011-2024 of the B05 file = y of the B11 file used by the main estimation", f"{np.abs(Y7[:, 2:] - B11f).max():.1e}", np.abs(Y7[:, 2:] - B11f).max() == 0)
for j, w in enumerate(W7):
    baris("0e tingkat", f"rata-rata y satuan sampel, {w}", round(float(np.nanmean(Y7[:, j])), 4),
          f"satuan melapor {int((Y7[:, j] == 100).sum())}; desa anggota per satuan rata-rata {NV[:, j].mean():.3f}, maks {int(NV[:, j].max())}; pangsa desa nasional melapor "
          f"{100 * float((V[V.wave == w].conf_any == 1).mean()):.3f}%")
a, b, ok8 = Y7[:, 0] == 100, Y7[:, 1] == 100, ~np.isnan(Y7[:, 1])
baris("0e tingkat", "transisi y2005 -> y2008 (jumlah satuan)", f"0->0 {int((~a & ~b & ok8).sum())}; 0->1 {int((~a & b).sum())}; 1->0 {int((a & ~b & ok8).sum())}; 1->1 {int((a & b).sum())}; y2008 kosong {int((~ok8).sum())}",
      f"(satuan dengan y2008 kosong tidak dihitung) korelasi y2005-y2008 {np.corrcoef(Y7[~miss[:, 1], 0], Y7[~miss[:, 1], 1])[0, 1]:.3f}; y2008-y2011 "
      f"{np.corrcoef(Y7[~miss[:, 1], 1], Y7[~miss[:, 1], 2])[0, 1]:.3f}; y2011-y2014 {np.corrcoef(Y7[:, 2], Y7[:, 3])[0, 1]:.3f}")
baris("0e tingkat", "satuan yang jumlah anggotanya berubah 2005 -> 2008 / 2008 -> 2011", f"{float((NV[:, 1] != NV[:, 0]).mean()):.4f} / {float((NV[:, 2] != NV[:, 1]).mean()):.4f}")
baris("0f jendela ingatan", "2005: 2004-05-01 s.d. 2005-04-30 (pencacahan mulai 2005-05-01)", "memuat Aceh M9,1 (26 Des 2004) dan Nias M8,6 (28 Mar 2005)",
      "y2005 dapat sudah dipengaruhi kedua gempa itu; keduanya bagian dari stok L pada 2011-2024")
baris("0f jendela ingatan", "2008: 2007-04-24 s.d. 2008-04-23 (pencacahan mulai 2008-04-24)", "memuat Bengkulu M8,4 dan M7,9 (12 Sep 2007) dan M7,4 Simeulue (20 Feb 2008)")
pd.DataFrame(ROWS).to_csv(K.TAB / "p79_0_gerbang.csv", index=False)
pd.DataFrame(CEK).to_csv(K.TAB / "p79_0_cek.csv", index=False)
gagal = [c["cek"].split()[0] for c in CEK if not c["lolos"]]
log.info(f"GATE: {'PASSED, no data problem found' if not gagal else 'FAILED: ' + ', '.join(gagal)}")
for f in ("p79_0_gerbang.csv", "p79_0_cek.csv"):
    log.info(f"output {f}  sha256 {K.sha256(K.TAB / f)}")
log.info("# done (step 0)")
