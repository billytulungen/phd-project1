# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01f_uji_induk_kemendagri.py, diubah: path saja (berkas pembanding lama OLD dibaca dari arsip a3, hanya untuk QA)
"""
01f_uji_induk_kemendagri.py
---------------------------
Stage 1f: independent test of both crosswalks against the parent villages named in the Kemendagri annex
(Kepmendagri 050-145/2022, Lampiran B per province, from github.com/cahyadsn/wilayah_ref, MIT licence).
For every village whose note reads "Pemekaran (dari) (sebagian wil.) Desa/Kel./Nagari/... <parent>", the parent is
looked up by name inside the same kecamatan (Kemendagri code), both are mapped to BPS 2024 codes through the
BPS-Kemendagri relation (period 2024_1, Kemendagri 2022), and the test asks whether child and parent sit in the same
unit of the new crosswalk (01c) and of the old one (crosswalk_trace2005_a3).

Input:  00. input/wilayah_ref/repo/docs/lamp/kepmendagri.050-145.th2022/*.pdf (via pdftotext, 3. temp/wref/*.txt),
        00. input/billy/Kode Relasi BPS Kemendagri/Kode Relasi Desa BPS Kemendagri 2019 - 2025.dta,
        4. cleandata/crosswalk_unit.parquet, old crosswalk_trace2005_a3.csv
Output: 3. temp/wref/induk_kemendagri_2022.parquet, quality_reports/qa/01f_uji_induk_qa.md
"""
import difflib
import glob
import re
from datetime import date
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
TXT = PROJECT_ROOT / "3. temp" / "wref"
REL = PROJECT_ROOT / "00. input/Kode Relasi BPS Kemendagri/Kode Relasi Desa BPS Kemendagri 2019 - 2025.dta"
OLD = Path("/Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/2. paper 1/4. cleandata/crosswalk_trace2005_a3.csv")
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01f_uji_induk_qa.md"
PAT = re.compile(r"[Pp]emekaran\s+(?:dari\s+)?(?:sebagian\s+)?(?:wil(?:ayah)?\.?\s+)?(?:dari\s+)?"
                 r"(?:Desa|Kel(?:urahan)?\.?|Nagari|Kampung|Kampong|Gampong|Pekon|Lembang|Negeri|Kalurahan)\s+"
                 r"([A-Z][A-Za-z'\- ]{2,40}?)(?=\s+(?:Perda|Kec\.|Kecamatan|Qanun|Qonun|Peraturan|Perbup|SK)|[,.;]|$)")


def norm(s: str) -> str:
    s = re.sub(r"[^A-Z0-9 ]", " ", str(s).upper())
    return re.sub(r"\s+", " ", s).strip()


rows = []
for f in sorted(glob.glob(str(TXT / "lamp.kepmendagri.050-145.th.2022.lamp.b.*.txt"))):
    for line in open(f, errors="ignore"):
        m = re.match(r"^\s*(\d{2}\.\d{2}\.\d{2}\.\d{4})\s+(\d+)?\s*(.*)$", line)
        if not m:
            continue
        rest = re.sub(r"\s{2,}", "  ", m.group(3)).strip()
        name = rest.split("  ")[0]
        p = PAT.search(rest)
        rows.append((m.group(1).replace(".", ""), norm(name), norm(p.group(1)) if p else None, rest[:200]))
D = pd.DataFrame(rows, columns=["dagri", "name", "parent_name", "note"]).drop_duplicates("dagri")
D["kec"] = D.dagri.str[:6]
kids = D[D.parent_name.notna()].copy()

# parent: same Kemendagri kecamatan, name equal or very similar, unique
byk = {k: g for k, g in D.groupby("kec")}


def find_parent(r):
    g = byk[r.kec]
    g = g[g.dagri != r.dagri]
    hit = g[g.name == r.parent_name]
    if len(hit) != 1:
        sc = g.name.map(lambda x: difflib.SequenceMatcher(None, x, r.parent_name).ratio())
        hit = g[sc >= 0.9]
    return hit.dagri.iat[0] if len(hit) == 1 else None


kids["parent_dagri"] = kids.apply(find_parent, axis=1)
R = pd.read_stata(REL, columns=["kode_bps", "kode_dagri", "periode_merge", "level"])
R = R[(R.level == "desa") & (R.periode_merge == "2024_1.2022")]
R["dagri"] = R.kode_dagri.astype(str).str.replace(".", "", regex=False)
R = R[R.dagri.str.fullmatch(r"\d{10}")].drop_duplicates("dagri")
d2b = dict(zip(R.dagri, R.kode_bps))
kids["child_bps"] = kids.dagri.map(d2b)
kids["parent_bps"] = kids.parent_dagri.map(d2b)
T = kids.dropna(subset=["child_bps", "parent_bps"]).copy()

A = pd.read_parquet(PROJECT_ROOT / "4. cleandata" / "crosswalk_unit.parquet")
A = A[(A.wave == 2024) & A.in_2005_unit].set_index("code").unit_id.to_dict()
O = pd.read_csv(OLD, dtype=str)
O = O[O.wave == "2024"].set_index("id_raw").unit_id2005.to_dict()
for tag, mp in (("new", A), ("old", O)):
    T[f"{tag}_child"] = T.child_bps.map(mp)
    T[f"{tag}_parent"] = T.parent_bps.map(mp)
    T[f"{tag}_same"] = (T[f"{tag}_child"] == T[f"{tag}_parent"]).where(T[f"{tag}_child"].notna()
                                                                      & T[f"{tag}_parent"].notna())
T.to_parquet(TXT / "induk_kemendagri_2022.parquet", index=False)
both = T.dropna(subset=["new_same", "old_same"])
xt = pd.crosstab(both.new_same, both.old_same, margins=True)
lines = ["# QA Tahap 1f: uji independen dengan desa induk menurut Kepmendagri 050-145/2022", "",
         f"Dibuat {date.today()}. Sumber: lampiran B per provinsi (github.com/cahyadsn/wilayah_ref).", "",
         f"Baris desa di lampiran: {len(D):,}. Keterangan menyebut nama desa induk (terbaca otomatis): "
         f"{len(kids):,}. Induk ditemukan unik di kecamatan yang sama: {int(kids.parent_dagri.notna().sum()):,}. "
         f"Anak dan induk punya kode BPS 2024: {len(T):,}.", "",
         f"Crosswalk baru: anak dan induk di satuan yang sama pada {T.new_same.mean():.1%} pasangan "
         f"(n = {int(T.new_same.notna().sum()):,}).",
         f"Crosswalk lama: {T.old_same.mean():.1%} (n = {int(T.old_same.notna().sum()):,}).", "",
         "Silang pada pasangan yang tercakup keduanya (baris = baru, kolom = lama):", "", "```", xt.to_string(),
         "```"]
QA.write_text("\n".join(lines))
print("\n".join(lines))
