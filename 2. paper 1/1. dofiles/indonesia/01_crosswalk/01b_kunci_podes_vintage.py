# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01b_kunci_podes_vintage.py, diubah: path saja
"""
01b_kunci_podes_vintage.py
--------------------------
Stage 1b: village keys of every PODES wave, built from the raw data files, and the BPS code vintage each wave uses
(the vintage whose code set contains the most PODES codes with matching names).

Input:  2. paper 1/00. input/PODES/PODES <wave>/ (raw .dta and MFD .dbf, read in place), 3. temp/cw/nodes.parquet
Output: 4. cleandata/podes_keys.parquet (wave, field_year, code, name, kec_code),
        3. temp/cw/wave_vintage_match.csv, quality_reports/qa/01b_kunci_qa.md

Notes:
  - Key construction per wave follows the raw layouts: 2005 "id"; 2008 prop+kab+kec+desa; 2011 iddesa;
    2014-2024 r101+r102+r103+r104 (zero-padded 2+2+3+3); 2000/2003 from the MFD/key columns listed in KEYS.
  - Names: raw name columns where the data file has them, otherwise the wave's MFD file.
"""
import glob
import logging
import re
import sys
from datetime import date
from pathlib import Path

import dbfread
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
P = Path("/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES")
TMP = PROJECT_ROOT / "3. temp" / "cw"
OUT = PROJECT_ROOT / "4. cleandata" / "podes_keys.parquet"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01b_kunci_qa.md"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "01b_kunci_podes_vintage.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
FIELD = {2000: 1999, 2003: 2002, 2005: 2005, 2008: 2008, 2011: 2011, 2014: 2014, 2018: 2018, 2021: 2021, 2024: 2024}


def z(s, n):
    return s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(n)


def norm(s: pd.Series) -> pd.Series:
    s = s.fillna("").astype(str).str.upper().str.replace(r"[^A-Z0-9 ]", " ", regex=True)
    return s.str.replace(r"\s+", " ", regex=True).str.strip()


def read_cols(f, cols):
    with pd.io.stata.StataReader(f) as r:
        h = {c.lower(): c for c in r.variable_labels()}
    use = [h[c] for c in cols if c in h]
    d = pd.read_stata(f, columns=use, convert_categoricals=False)
    d.columns = [c.lower() for c in d.columns]
    return d


def mfd_names(path: Path, spec: list, namecol: str) -> pd.DataFrame:
    d = pd.DataFrame(iter(dbfread.DBF(path, encoding="latin1")))
    d.columns = [c.lower() for c in d.columns]
    code = "".join([])  # placeholder for readability
    code = z(d[spec[0]], 2) + z(d[spec[1]], 2) + z(d[spec[2]], 3) + z(d[spec[3]], 3)
    return pd.DataFrame({"code": code, "name": d[namecol]})


rows = []
# 2000 (podes99.dta) and 2003 (podes03.dta): the data files carry the wave's own code (prop kab kec desa) and the
# previous vintage's code (*98 / *2002); both are kept, the own code as `code`, the previous one as `code_prev`
for w, f, pv in [(2000, "PODES 2000/podes99.dta", "98"), (2003, "PODES 2003/podes03.dta", "2002")]:
    d = read_cols(P / f, ["prop", "kab", "kec", "desa", "nama", f"prop{pv}", f"kab{pv}", f"kec{pv}", f"desa{pv}"])
    rows.append(pd.DataFrame({"code": z(d.prop, 2) + z(d.kab, 2) + z(d.kec, 3) + z(d.desa, 3), "name": d.nama,
                              "code_prev": z(d[f"prop{pv}"], 2) + z(d[f"kab{pv}"], 2) + z(d[f"kec{pv}"], 3)
                              + z(d[f"desa{pv}"], 3)}).assign(wave=w))
# 2005: podes05_gab.dta (5 Nov 2026) = podes05.dta + PODES 2005 SILASTIK order 52400; 69,957 villages = BPS master.
# Its `id` equals podes05.dta `id` on the old rows (the two defective Paberiwai codes keep their old ids), and the
# 1,320 villages that were missing from podes05.dta now have keys. Before 5 Nov this read podes05.dta (68,637 rows);
# outputs of that version: 4. cleandata/arsip_crosswalk_pra_gab_2026-11-05/
d = read_cols(P / "PODES 2005" / "podes05_gab.dta", ["id"])
k05 = z(d["id"], 10)
mf = pd.DataFrame(iter(dbfread.DBF(P / "PODES 2005" / "MFD_PODES06-FIN.dbf", encoding="latin1")))
mf.columns = [c.lower() for c in mf.columns]
nm05 = pd.DataFrame({"code": z(mf.prop, 2) + z(mf.kabu, 2) + z(mf.keca, 3) + z(mf.desa, 3), "name": mf.nama})
rows.append(pd.DataFrame({"code": k05}).merge(nm05.drop_duplicates("code"), on="code", how="left").assign(wave=2005))
# 2005 Nias: PODES 2005 did not enumerate Nias and Nias Selatan; the folder "PODES 2005 Nias" holds only their MFD
# lists (fixed width: 10-digit code, 1-digit urban/rural, name). They become 2005 base villages without 2005 data.
nias = []
for f in sorted((P / "PODES 2005 Nias").glob("mfd_*.txt")):
    for line in open(f, encoding="latin1"):
        if len(line) > 11 and line[:10].isdigit():
            nias.append((line[:10], line[11:].strip()))
rows.append(pd.DataFrame(nias, columns=["code", "name"]).assign(wave=2005, no_data=1))
# 2008
d = read_cols(P / "PODES 2008" / "podes08.dta", ["prop", "kab", "kec", "desa"])
k08 = z(d.prop, 2) + z(d.kab, 2) + z(d.kec, 3) + z(d.desa, 3)
# + PODES 2008 SILASTIK order 52400 (39 villages of kab 9411; 7 already in podes08.dta). Only d1/d2 are usable
# (d3 holds rows of kab 9414: silastik_52400/CATATAN_VERIFIKASI.md); the key comes from d1, names from the MFD.
s8 = pd.DataFrame(iter(dbfread.DBF(P / "PODES 2008" / "silastik_52400" / "52400_pds2008_d1.dbf", encoding="latin1")))
s8.columns = [c.lower() for c in s8.columns]
ks8 = z(s8.prop, 2) + z(s8.kab, 2) + z(s8.kec, 3) + z(s8.desa, 3)
new08 = ks8[~ks8.isin(set(k08))]
log.info(f"2008 SILASTIK: {len(ks8)} villages, {len(new08)} not in podes08.dta (added)")
k08 = pd.concat([k08, new08], ignore_index=True)
mf =pd.DataFrame(iter(dbfread.DBF(P / "PODES 2008" / "mfd_podes08.dbf", encoding="latin1")))
mf.columns = [c.lower() for c in mf.columns]
nm08 = pd.DataFrame({"code": z(mf.prop, 2) + z(mf.kab, 2) + z(mf.kec, 3) + z(mf.desa, 3), "name": mf.namadesa})
rows.append(pd.DataFrame({"code": k08}).merge(nm08.drop_duplicates("code"), on="code", how="left").assign(wave=2008))
# 2011
d = read_cols(P / "PODES 2011" / "podes11.dta", ["iddesa"])
mf = pd.DataFrame(iter(dbfread.DBF(P / "PODES 2011" / "mfd_podes_desa2011.dbf", encoding="latin1")))
mf.columns = [c.lower() for c in mf.columns]
nm11 = pd.DataFrame({"code": z(mf.kode_prov, 2) + z(mf.kode_kab, 2) + z(mf.kode_kec, 3) + z(mf.kode_desa, 3),
                     "name": mf.nama_desa})
rows.append(pd.DataFrame({"code": z(d.iddesa, 10)}).merge(nm11.drop_duplicates("code"), on="code", how="left")
            .assign(wave=2011))
# 2011 nagari: in 11 kabupaten of West Sumatra (1302-1312) PODES 2011 used a separate nagari form; the 648 nagari
# are not in podes11.dta (which holds only Mentawai and the cities of Sumbar) but in PODES 2011 Nagari/DATA, with
# the sub-nagari jorong records in PODES 2011 Jorong/DATA (CATATAN/"PODES NAGARI-JORONG.txt")
ng = pd.DataFrame(iter(dbfread.DBF(P / "PODES 2011" / "PODES 2011 Nagari" / "DATA" / "podes_nagari_2011_d1.dbf",
                                   encoding="latin1")))
rows.append(pd.DataFrame({"code": z(ng.KODE_PROV, 2) + z(ng.KODE_KAB, 2) + z(ng.KODE_KEC, 3) + z(ng.KODE_DESA, 3),
                          "name": ng.NAMA_DESA}).assign(wave=2011, nagari11=1))
# 2014-2024: r101..r104 and name column r104n where present
for w, pat in [(2014, "podes14.dta"), (2018, "podes18.dta"), (2021, "podes21_desa_*.dta"),
               (2024, "podes2024_desa_*.dta")]:
    parts = []
    for f in sorted(glob.glob(str(P / f"PODES {w}" / pat))):
        dd = read_cols(f, ["r101", "r102", "r103", "r104", "r104n", "nama_desa"])
        if not {"r101", "r102", "r103", "r104"}.issubset(dd.columns):
            continue
        nmc = "r104n" if "r104n" in dd.columns else ("nama_desa" if "nama_desa" in dd.columns else None)
        parts.append(pd.DataFrame({"code": z(dd.r101, 2) + z(dd.r102, 2) + z(dd.r103, 3) + z(dd.r104, 3),
                                   "name": dd[nmc] if nmc else ""}))
    k = pd.concat(parts).drop_duplicates("code")
    rows.append(k.assign(wave=w))

K = pd.concat(rows, ignore_index=True)
K["no_data"] = K.get("no_data", 0)
K["no_data"] = K.no_data.fillna(0).astype(int)
K["nagari11"] = K.nagari11.fillna(0).astype(int)
K["code"] = K.code.where(K.code.str.fullmatch(r"\d{10}"))
K = K.dropna(subset=["code"])
K["name"] = norm(K.name)
K["field_year"] = K.wave.map(FIELD)
K["kec_code"] = K.code.str[:7]
dup = K.duplicated(["wave", "code"], keep=False)
if dup.any():
    log.warning("duplicated wave-code keys dropped (all copies): " + K[dup].groupby("wave").size().to_string())
K = K[~dup]
K.to_parquet(OUT, index=False)
for w, s in K.groupby("wave"):
    log.info(f"{w}: {len(s):,} villages; name filled {(s.name != '').mean():.1%}")

# best vintage per wave: share of PODES codes present in the vintage, and name agreement among matches
Nn = pd.read_parquet(TMP / "nodes.parquet", columns=["vintage", "code", "name"])
Nn["name"] = norm(Nn.name)
res = []
for w, s in K.groupby("wave"):
    for v, g in Nn.groupby("vintage"):
        m = s.merge(g, on="code", suffixes=("", "_v"))
        if len(m) < 0.3 * len(s):
            continue
        both = (m.name != "") & (m.name_v != "")
        res.append((w, v, len(m) / len(s), (m.name[both] == m.name_v[both]).mean() if both.any() else float("nan"),
                    len(g)))
R = pd.DataFrame(res, columns=["wave", "vintage", "code_match", "name_agree", "n_vintage"])
R["score"] = R.code_match * R.name_agree.fillna(0.5)
R = R.sort_values(["wave", "score"], ascending=[True, False])
R.to_csv(TMP / "wave_vintage_match.csv", index=False)
best = R.groupby("wave").head(3)
lines = ["# QA Tahap 1b: kunci desa PODES dan vintage kode BPS", "", f"Dibuat {date.today()}.", "",
         "| Gelombang | Desa | Nama terisi |", "|---|---|---|"]
lines += [f"| {w} | {len(s):,} | {(s.name != '').mean():.1%} |" for w, s in K.groupby("wave")]
lines += ["", "## Tiga vintage terbaik per gelombang", "",
          "| Gelombang | Vintage | Kode cocok | Nama sama (di antara yang cocok) |", "|---|---|---|---|"]
lines += [f"| {r.wave} | {r.vintage} | {r.code_match:.1%} | {r.name_agree:.1%} |" for r in best.itertuples()]
QA.write_text("\n".join(lines))
log.info("best vintages:\n" + best.to_string(index=False))
