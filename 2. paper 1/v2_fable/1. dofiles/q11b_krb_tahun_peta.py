"""
q11b_krb_tahun_peta.py  (v2_fable; deviation D127b; DESCRIPTIVE transcription, no conflict outcome used)
----------------------
Compilation year of each PVMBG provincial earthquake-hazard (KRB) map sheet, read from the sheet images
0. dataset/gis/gempa bumi/kawasan rawan gempa/vector/<kode>. pvmbg-ggb-krb-raster-<kode>.jpg (title / author block),
and the latest dated earthquake printed on the sheet when no compilation year is printed. Reading method per sheet:
"visual" = read by eye from a crop of the author block (24-25 Nov 2026); "ocr" = tesseract 5 reading of a standalone
year line in the author block, not yet checked by eye. Joined to the 18,819 sample units by province.
Output: 5. output/tables/q11b_krb_tahun_peta.csv, q11b_krb_tahun_ringkas.csv
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
log = K.get_log("q11b_krb_tahun_peta")

# kode BPS provinsi: (tahun kompilasi or None, cara baca, catatan)
T = {
    "11": (2014, "visual", "Aceh; metode: sumber gempa, amplifikasi, kegempaan (katalog, periode ulang); daftar gempa merusak sampai 2 Juli 2013"),
    "12": (2012, "visual", "Sumatera Utara"),
    "13": (None, "visual", "Sumatera Barat; tahun tidak tercetak di blok penyusun; peta memuat gempa 30 September 2009"),
    "14": (2013, "visual", "Riau"),
    "15": (2012, "visual", "Jambi"),
    "16": (2013, "visual", "Sumatera Selatan"),
    "17": (2013, "visual", "Bengkulu; daftar gempa merusak sampai 12 September 2007"),
    "18": (None, "visual", "Lampung; tahun tidak tercetak di blok penyusun; daftar gempa merusak sampai 12 Mei 2006"),
    "19": (2013, "visual", "Kepulauan Bangka Belitung"),
    "21": (2013, "visual", "Kepulauan Riau"),
    "32": (2014, "visual", "Jawa Barat; katalog Mw>=5 dari ISC Bulletin (2014); sejarah gempa merusak sampai 2013"),
    "33": (2010, "visual", "Jawa Tengah"),
    "34": (2009, "visual", "DI Yogyakarta"),
    "35": (2010, "visual", "Jawa Timur"),
    "36": (None, "tidak ada lembar", "Banten; tidak ada citra peta di folder"),
    "51": (2009, "visual", "Bali"),
    "52": (2012, "visual", "Nusa Tenggara Barat"),
    "53": (2013, "visual", "Nusa Tenggara Timur"),
    "61": (2014, "ocr", "Kalimantan Barat"),
    "62": (2014, "ocr", "Kalimantan Tengah"),
    "63": (2014, "ocr", "Kalimantan Selatan"),
    "64": (2014, "ocr", "Kalimantan Timur"),
    "65": (2014, "ocr", "Kalimantan Utara"),
    "71": (2010, "visual", "Sulawesi Utara"),
    "72": (2012, "visual", "Sulawesi Tengah; PSHA periode ulang 500 tahun (Badan Geologi dan AIFDR); sebelum gempa Palu 2018"),
    "73": (2012, "visual", "Sulawesi Selatan; PSHA periode ulang 500 tahun"),
    "74": (2012, "visual", "Sulawesi Tenggara; memuat gempa 25 April 2011"),
    "75": (None, "visual", "Gorontalo; tahun tidak tercetak di bagian yang terbaca"),
    "76": (None, "tidak ada lembar", "Sulawesi Barat; tidak ada citra peta di folder"),
    "81": (2013, "visual", "Maluku; sejarah gempa merusak sampai 14 Maret 2006"),
    "82": (None, "visual", "Maluku Utara; tahun tidak tercetak di bagian yang terbaca"),
    "91": (None, "tidak ada lembar", "Papua Barat; tidak ada citra peta di folder"),
    "94": (2012, "visual", "Papua; PSHA periode ulang 500 tahun"),
}
D = pd.DataFrame([dict(prov=k, tahun_kompilasi=v[0], cara_baca=v[1], catatan=v[2]) for k, v in T.items()])
Q = pd.read_parquet(CLEAN / "q06_indeks_2011.parquet", columns=["unit11_id"]).drop_duplicates()
S = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov"])
U = Q.merge(S, on="unit11_id", how="left", validate="1:1")
assert len(U) == 18819 and U.prov.notna().all()
n = U.prov.value_counts().rename("satuan_sampel").reset_index()
D = D.merge(n, on="prov", how="left").fillna({"satuan_sampel": 0})
assert set(U.prov) <= set(D.prov), set(U.prov) - set(D.prov)
D["pangsa_sampel"] = D.satuan_sampel / len(U)
D.to_csv(TAB / "q11b_krb_tahun_peta.csv", index=False)
log.info("per province:\n" + D.to_string(index=False))
R = (D.assign(tahun=D.tahun_kompilasi.map(lambda x: "tidak diketahui" if pd.isna(x) else str(int(x))))
     .groupby("tahun").agg(provinsi=("prov", "size"), satuan=("satuan_sampel", "sum"), pangsa=("pangsa_sampel", "sum")).reset_index())
R.to_csv(TAB / "q11b_krb_tahun_ringkas.csv", index=False)
log.info("by year:\n" + R.to_string(index=False))
log.info("# done (D127b)")
