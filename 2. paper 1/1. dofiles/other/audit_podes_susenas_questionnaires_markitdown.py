#!/usr/bin/env python3
"""
Audit PODES and SUSENAS questionnaires/layouts for Paper 1 mechanism variables.

The script converts selected PDF questionnaires with MarkItDown and reads
spreadsheet layouts with openpyxl/pandas where possible. It then searches for
mechanism-relevant keywords and writes traceability evidence.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

import pandas as pd
from markitdown import MarkItDown


ROOT = Path("/Users/billytulungen/PhD Project")
QROOT = ROOT / "0. dataset/kuesioner"
OUT = ROOT / "2. paper 1/5. output/drafts/questionnaire_audit_markitdown"
OUT.mkdir(parents=True, exist_ok=True)

PODES = QROOT / "Pendataan Potensi Desa (PODES)"
SUSENAS = QROOT / "Susenas Kor (Individu & RT) + Modul Konsumsi"

TARGET_DOCS = [
    # PODES core waves.
    ("PODES", "2003", PODES / "2003/Kuesioner Podes 2003.pdf"),
    ("PODES", "2003", PODES / "2003/Layout_podes_2003.xls"),
    ("PODES", "2005/SE2005", PODES / "2006/Kuesioner Podes 2006 Ind.pdf"),
    ("PODES", "2005/SE2005", PODES / "2006/Layout_Podes_SE_2005.xls"),
    ("PODES", "2008", PODES / "2008/Q-PODES-DESA-2008.pdf"),
    ("PODES", "2008", PODES / "2008/Layout Podes 2008.xlsx"),
    ("PODES", "2011", PODES / "2011/Podes 2011-Desa.pdf"),
    ("PODES", "2011", PODES / "2011/Layout Podes 2011 Desa.xlsx"),
    ("PODES", "2014", PODES / "2014/01. Kuesioner Podes 2014-Desa.pdf"),
    ("PODES", "2014", PODES / "2014/Layout Data Podes 2014.xlsx"),
    ("PODES", "2018", PODES / "2018/01. Kuesioner Podes Desa 2018.pdf"),
    ("PODES", "2018", PODES / "2018/Layout Podes 2018.xlsx"),
    ("PODES", "2021", PODES / "2021/Kuesioner PODES2021_desa_final.pdf"),
    ("PODES", "2021", PODES / "2021/Layout_PODES 2021_Desa_final.xlsx"),
    ("PODES", "2024", PODES / "2024/Kuesioner Podes 2024 - Desa.pdf"),
    ("PODES", "2024", PODES / "2024/Layout_PODES2024_desa.xlsx"),
    ("PODES", "2024", PODES / "2024/master_variabel_pendataan_potensi_desa_2024__desa_2025-02-11_15_11_11.xls"),
    # SUSENAS waves around PODES waves.
    ("SUSENAS", "2003", SUSENAS / "_sebelum 2010/Questionnaire KOR-2003.PDF"),
    ("SUSENAS", "2003", SUSENAS / "_sebelum 2010/Kuesioner Susenas Modul Konsumsi 2002.pdf"),
    ("SUSENAS", "2003", SUSENAS / "_sebelum 2010/layout buatan/2003_all.xlsx"),
    ("SUSENAS", "2005", SUSENAS / "_sebelum 2010/Questionnaire KOR-2005.PDF"),
    ("SUSENAS", "2005", SUSENAS / "_sebelum 2010/Kuesioner Susenas Modul Konsumsi 2005.pdf"),
    ("SUSENAS", "2005", SUSENAS / "_sebelum 2010/layout buatan/2005_all.xlsx"),
    ("SUSENAS", "2008", SUSENAS / "_sebelum 2010/Questionnaire KOR-2008.pdf"),
    ("SUSENAS", "2008", SUSENAS / "_sebelum 2010/Kuesioner Susenas Modul Konsumsi 2008.pdf"),
    ("SUSENAS", "2008", SUSENAS / "_sebelum 2010/layout buatan/2008_all.xlsx"),
    ("SUSENAS", "2011", SUSENAS / "2011/Questionnaire KOR-2011.pdf"),
    ("SUSENAS", "2011", SUSENAS / "2011/Kuesioner Susenas Modul Konsumsi 2011.pdf"),
    ("SUSENAS", "2014", SUSENAS / "2014/VSEN14_K.pdf"),
    ("SUSENAS", "2014", SUSENAS / "2014/VSEN14-M.pdf"),
    ("SUSENAS", "2014", SUSENAS / "2014/Layout Susenas Kor Modul Tahun 2014.xlsx"),
    ("SUSENAS", "2018", SUSENAS / "2018/VSEN18.K.pdf"),
    ("SUSENAS", "2018", SUSENAS / "2018/VSEN18.KP.pdf"),
    ("SUSENAS", "2018", SUSENAS / "2018/metadata KOR 1803.xls"),
    ("SUSENAS", "2018", SUSENAS / "2018/metadata KP 1803.xls"),
    ("SUSENAS", "2021", SUSENAS / "2021/4.14 VSEN21.K Black.pdf"),
    ("SUSENAS", "2021", SUSENAS / "2021/VSEN21.KP.pdf"),
    ("SUSENAS", "2021", SUSENAS / "2021/Metadata Susenas 202103 Kor.xlsx"),
    ("SUSENAS", "2021", SUSENAS / "2021/Metadata Susenas 202103 KP.xls"),
    ("SUSENAS", "2022", SUSENAS / "2022/VSEN22.K.pdf"),
    ("SUSENAS", "2022", SUSENAS / "2022/VSEN22.KP.pdf"),
    ("SUSENAS", "2022", SUSENAS / "2022/Metadata Susenas 202203 Kor.xls"),
    ("SUSENAS", "2022", SUSENAS / "2022/Metadata Susenas 202203 KP.xls"),
    ("SUSENAS", "2023", SUSENAS / "2023/VSEN23.K_MARET.pdf"),
    ("SUSENAS", "2023", SUSENAS / "2023/VSEN23.KP_MARET.pdf"),
    ("SUSENAS", "2023", SUSENAS / "2023/Layout_data_Susenas_202303_Kor.xlsx"),
    ("SUSENAS", "2023", SUSENAS / "2023/Layout_data_Susenas_202303_KP.xlsx"),
]

KEYWORDS = {
    "conflict": ["konflik", "perkelahian", "tawuran", "kerusuhan", "antar kelompok", "antar warga", "massal"],
    "disaster": ["bencana", "gempa", "gempa bumi", "korban", "rusak", "kerusakan", "mitigasi", "evakuasi"],
    "social_capital": ["gotong royong", "kerja bakti", "siskamling", "arisan", "zakat", "infak", "sedekah", "musyawarah", "lembaga kemasyarakatan"],
    "security_state": ["keamanan", "linmas", "hansip", "pos keamanan", "bpd", "lmk", "permusyawaratan", "polisi"],
    "access_infrastructure": ["jalan", "transportasi", "angkutan", "pasar", "listrik", "internet", "sinyal", "telepon", "air minum", "sanitasi", "jamban"],
    "susenas_welfare": ["pengeluaran", "konsumsi", "makanan", "bukan makanan", "pendapatan", "beras", "raskin", "rastra", "bantuan", "pkh"],
    "susenas_labor": ["bekerja", "pekerjaan", "lapangan usaha", "konstruksi", "upah", "gaji", "seminggu terakhir", "kegiatan"],
    "housing": ["atap", "dinding", "lantai", "luas lantai", "sumber air", "penerangan", "listrik", "jamban"],
}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\x00", " ")).strip()


def slug(path: Path) -> str:
    s = str(path.relative_to(QROOT)).lower()
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s[:150] or "doc"


def convert_doc(md: MarkItDown, path: Path) -> tuple[str, str]:
    if not path.exists():
        return "", "missing"
    out_md = OUT / f"{slug(path)}.md"
    if out_md.exists() and out_md.stat().st_size > 0:
        return out_md.read_text(encoding="utf-8", errors="replace"), ""
    if path.suffix.lower() in {".xls", ".xlsx"}:
        try:
            pieces = []
            sheets = pd.read_excel(path, sheet_name=None, dtype=str, header=None)
            for sheet_name, df in sheets.items():
                df = df.dropna(how="all").dropna(axis=1, how="all")
                if df.empty:
                    continue
                pieces.append(f"# Sheet: {sheet_name}")
                pieces.append(df.fillna("").to_csv(index=False, header=False))
            text = "\n\n".join(pieces)
            out_md.write_text(text, encoding="utf-8")
            return text, ""
        except Exception as exc:  # noqa: BLE001
            # Fall back to MarkItDown below; some legacy workbooks need a different engine.
            excel_error = repr(exc)
        else:
            excel_error = ""
    else:
        excel_error = ""
    try:
        result = md.convert(str(path))
        text = result.text_content or ""
        out_md.write_text(text, encoding="utf-8")
        return text, ""
    except Exception as exc:  # noqa: BLE001
        return "", excel_error or repr(exc)


def snippets(text: str, words: list[str], n: int = 5) -> list[str]:
    clean = norm(text)
    low = clean.lower()
    hits: list[str] = []
    for word in words:
        start = 0
        while len(hits) < n:
            i = low.find(word.lower(), start)
            if i < 0:
                break
            left = max(0, i - 220)
            right = min(len(clean), i + 420)
            snip = clean[left:right]
            if snip not in hits:
                hits.append(snip)
            start = i + len(word)
        if len(hits) >= n:
            break
    return hits


def main() -> None:
    md = MarkItDown()
    rows = []
    audit = ["# Audit Kuesioner/Layout PODES dan SUSENAS dengan MarkItDown", ""]

    for dataset, year, path in TARGET_DOCS:
        text, error = convert_doc(md, path)
        rel = str(path.relative_to(ROOT))
        row_base = {
            "dataset": dataset,
            "year": year,
            "source_file": rel,
            "converted": int(bool(text.strip())),
            "error": error,
        }
        audit.extend([f"## {dataset} {year}: `{rel}`", ""])
        if error:
            audit.extend([f"- Error: `{error}`", ""])
        for cat, words in KEYWORDS.items():
            snips = snippets(text, words)
            rows.append({**row_base, "category": cat, "n_hits": len(snips)})
            if snips:
                audit.append(f"### {cat}")
                for s in snips:
                    audit.append(f"- {s}")
                audit.append("")

    with (OUT / "questionnaire_keyword_hits.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["dataset", "year", "source_file", "converted", "error", "category", "n_hits"],
        )
        writer.writeheader()
        writer.writerows(rows)

    audit.append("## Catatan")
    audit.append("")
    audit.append("- `n_hits` adalah indikator audit awal, bukan bukti final comparability.")
    audit.append("- Potongan teks perlu dicek lagi terhadap PDF/layout asli sebelum dipakai sebagai kutipan atau crosswalk final.")
    audit.append("- Untuk file Excel lama `.xls`, MarkItDown dapat gagal tergantung engine. Jika gagal, perlu konversi manual atau baca dengan Stata/LibreOffice.")
    (OUT / "questionnaire_markitdown_audit.md").write_text("\n".join(audit), encoding="utf-8")

    print(f"Documents targeted: {len(TARGET_DOCS)}")
    print(f"Rows written: {len(rows)}")
    print(f"Output: {OUT}")


if __name__ == "__main__":
    main()
