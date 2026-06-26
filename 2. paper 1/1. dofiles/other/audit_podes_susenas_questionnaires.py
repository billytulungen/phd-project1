#!/usr/bin/env python3
"""
Audit PODES and SUSENAS questionnaires/layouts for Paper 1 mechanism variables.

This script reads local questionnaire PDFs and layout/metadata spreadsheets,
searches for mechanism/outcome keywords, and exports traceable snippets.
It does not edit raw data and does not infer final question numbers unless
they appear in the extracted text/snippet.
"""

from __future__ import annotations

import csv
import re
import subprocess
import tempfile
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
PODES_ROOT = ROOT / "0. dataset" / "kuesioner" / "Pendataan Potensi Desa (PODES)"
SUSENAS_ROOT = ROOT / "0. dataset" / "kuesioner" / "Susenas Kor (Individu & RT) + Modul Konsumsi"
PAPER1 = ROOT / "2. paper 1"
OUT = PAPER1 / "5. output" / "tables"
DRAFTS = PAPER1 / "5. output" / "drafts"

TARGET_PODES_WAVES = {"2003", "2006", "2008", "2011", "2014", "2018", "2021", "2024"}
TARGET_SUSENAS_YEARS = {
    "2003",
    "2005",
    "2008",
    "2011",
    "2014",
    "2018",
    "2021",
    "2022",
    "2023",
}

KEYWORDS = {
    "conflict_outcome": [
        "konflik",
        "perkelahian",
        "tawuran",
        "bentrokan",
        "kerusuhan",
        "keamanan",
        "massal",
        "antar kelompok",
        "antar warga",
        "suku",
    ],
    "social_capital": [
        "gotong royong",
        "kerja bakti",
        "ronda",
        "siskamling",
        "pos keamanan",
        "poskamling",
        "karang taruna",
        "kelompok",
        "lembaga",
        "musyawarah",
        "koperasi",
    ],
    "state_capacity_security": [
        "polisi",
        "bhabinkamtibmas",
        "babinsa",
        "hansip",
        "linmas",
        "kantor desa",
        "kepala desa",
        "keamanan",
    ],
    "infrastructure_services": [
        "jalan",
        "aspal",
        "listrik",
        "internet",
        "sinyal",
        "telepon",
        "sekolah",
        "puskesmas",
        "posyandu",
        "pasar",
        "transportasi",
    ],
    "disaster_damage_aid": [
        "bencana",
        "gempa",
        "kerusakan",
        "rusak",
        "korban",
        "bantuan",
        "rekonstruksi",
        "rehabilitasi",
    ],
    "susenas_welfare_consumption": [
        "pengeluaran",
        "konsumsi",
        "makanan",
        "bukan makanan",
        "pendapatan",
        "penerimaan",
        "kemiskinan",
    ],
    "susenas_labor": [
        "bekerja",
        "pekerjaan",
        "lapangan usaha",
        "pengangguran",
        "mencari pekerjaan",
        "jam kerja",
        "buruh",
        "usaha",
    ],
    "susenas_social_assistance": [
        "bantuan",
        "perlindungan sosial",
        "pkh",
        "raskin",
        "rastra",
        "bpnt",
        "kis",
        "kks",
        "pip",
        "blt",
    ],
    "susenas_housing_basic_services": [
        "rumah",
        "bangunan",
        "lantai",
        "dinding",
        "atap",
        "listrik",
        "air minum",
        "sanitasi",
        "jamban",
    ],
}


def norm(text: object) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def year_from_path(path: Path) -> str:
    for part in path.parts:
        m = re.fullmatch(r"(19|20)\d{2}", part)
        if m:
            return part
    m = re.search(r"(19|20)\d{2}", path.name)
    return m.group(0) if m else ""


def dataset_from_path(path: Path) -> str:
    s = str(path)
    if "Pendataan Potensi Desa" in s:
        return "PODES"
    if "Susenas" in s:
        return "SUSENAS"
    return "UNKNOWN"


def wanted_file(path: Path) -> bool:
    if path.name.startswith("~$") or path.name == ".DS_Store":
        return False
    ds = dataset_from_path(path)
    y = year_from_path(path)
    if ds == "PODES":
        return y in TARGET_PODES_WAVES
    if ds == "SUSENAS":
        return y in TARGET_SUSENAS_YEARS
    return False


def matching_domains(text: str, dataset: str) -> list[tuple[str, list[str]]]:
    low = text.lower()
    hits = []
    for domain, kws in KEYWORDS.items():
        if dataset == "PODES" and domain.startswith("susenas_"):
            continue
        if dataset == "SUSENAS" and domain in {
            "conflict_outcome",
            "state_capacity_security",
            "social_capital",
        }:
            # SUSENAS KOR/KP is usually weaker for these; keep PODES as primary.
            continue
        matched = [kw for kw in kws if kw in low]
        if matched:
            hits.append((domain, matched))
    return hits


def question_number_guess(text: str) -> str:
    patterns = [
        r"\bR\.?\s*\d{3,4}[A-Za-z0-9]*\b",
        r"\b[rR]\d{3,4}[A-Za-z0-9]*\b",
        r"\bBlok\s+[IVX0-9A-Z.]+\b",
        r"\bBLOK\s+[IVX0-9A-Z.]+\b",
    ]
    found = []
    for pat in patterns:
        found.extend(re.findall(pat, text))
    return "; ".join(dict.fromkeys(found[:8]))


def pdf_pages(path: Path) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out.txt"
        cmd = ["pdftotext", "-layout", str(path), str(out)]
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            text = out.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return []
    return text.split("\f")


def audit_pdf(path: Path) -> list[dict[str, str]]:
    rows = []
    ds = dataset_from_path(path)
    year = year_from_path(path)
    for page_no, page in enumerate(pdf_pages(path), start=1):
        lines = [norm(line) for line in page.splitlines()]
        lines = [line for line in lines if line]
        for i, line in enumerate(lines):
            matches = matching_domains(line, ds)
            if not matches:
                continue
            context = " | ".join(lines[max(0, i - 2) : min(len(lines), i + 3)])
            for domain, kws in matches:
                rows.append(
                    {
                        "dataset": ds,
                        "year": year,
                        "source_type": "questionnaire_pdf",
                        "source_file": str(path.relative_to(ROOT)),
                        "sheet_or_page": str(page_no),
                        "domain": domain,
                        "matched_keywords": "; ".join(kws),
                        "question_number_guess": question_number_guess(context),
                        "text_snippet": context[:1200],
                        "verification_status": "text extracted from PDF; manual confirmation of exact item boundaries still required",
                    }
                )
    return rows


def audit_excel(path: Path) -> list[dict[str, str]]:
    rows = []
    ds = dataset_from_path(path)
    year = year_from_path(path)
    try:
        sheets = pd.read_excel(path, sheet_name=None, dtype=str, header=None)
    except Exception as exc:
        return [
            {
                "dataset": ds,
                "year": year,
                "source_type": "layout_excel_error",
                "source_file": str(path.relative_to(ROOT)),
                "sheet_or_page": "",
                "domain": "",
                "matched_keywords": "",
                "question_number_guess": "",
                "text_snippet": f"Could not read workbook: {exc}",
                "verification_status": "read error",
            }
        ]
    for sheet, df in sheets.items():
        for idx, row in df.iterrows():
            cells = [norm(x) for x in row.tolist() if norm(x) and norm(x).lower() != "nan"]
            if not cells:
                continue
            text = " | ".join(cells)
            matches = matching_domains(text, ds)
            if not matches:
                continue
            for domain, kws in matches:
                rows.append(
                    {
                        "dataset": ds,
                        "year": year,
                        "source_type": "layout_or_metadata_excel",
                        "source_file": str(path.relative_to(ROOT)),
                        "sheet_or_page": f"{sheet}: row {idx + 1}",
                        "domain": domain,
                        "matched_keywords": "; ".join(kws),
                        "question_number_guess": question_number_guess(text),
                        "text_snippet": text[:1200],
                        "verification_status": "layout/metadata row matched; verify against questionnaire wording/value labels",
                    }
                )
    return rows


def audit_text(path: Path) -> list[dict[str, str]]:
    rows = []
    ds = dataset_from_path(path)
    year = year_from_path(path)
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except Exception:
        return rows
    lines = [norm(line) for line in lines if norm(line)]
    for i, line in enumerate(lines):
        matches = matching_domains(line, ds)
        if not matches:
            continue
        context = " | ".join(lines[max(0, i - 2) : min(len(lines), i + 3)])
        for domain, kws in matches:
            rows.append(
                {
                    "dataset": ds,
                    "year": year,
                    "source_type": "text_file",
                    "source_file": str(path.relative_to(ROOT)),
                    "sheet_or_page": "",
                    "domain": domain,
                    "matched_keywords": "; ".join(kws),
                    "question_number_guess": question_number_guess(context),
                    "text_snippet": context[:1200],
                    "verification_status": "text file matched; manual confirmation required",
                }
            )
    return rows


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    DRAFTS.mkdir(parents=True, exist_ok=True)
    files = [p for root in [PODES_ROOT, SUSENAS_ROOT] for p in root.rglob("*") if p.is_file() and wanted_file(p)]
    rows: list[dict[str, str]] = []
    for path in sorted(files):
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            rows.extend(audit_pdf(path))
        elif suffix in {".xls", ".xlsx"}:
            rows.extend(audit_excel(path))
        elif suffix in {".txt", ".csv"}:
            rows.extend(audit_text(path))

    cols = [
        "dataset",
        "year",
        "source_type",
        "source_file",
        "sheet_or_page",
        "domain",
        "matched_keywords",
        "question_number_guess",
        "text_snippet",
        "verification_status",
    ]
    out_csv = OUT / "questionnaire_content_audit_podes_susenas.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)

    df = pd.DataFrame(rows, columns=cols)
    if df.empty:
        summary = pd.DataFrame(columns=["dataset", "year", "domain", "n_hits", "n_sources"])
    else:
        summary = (
            df.groupby(["dataset", "year", "domain"], dropna=False)
            .agg(n_hits=("domain", "size"), n_sources=("source_file", "nunique"))
            .reset_index()
            .sort_values(["dataset", "year", "domain"])
        )
    summary_csv = OUT / "questionnaire_content_audit_summary_podes_susenas.csv"
    summary.to_csv(summary_csv, index=False)

    lines = [
        "# Questionnaire Content Audit: PODES and SUSENAS",
        "",
        "This audit searches local questionnaire PDFs and layout/metadata spreadsheets for Paper 1 mechanism/outcome keywords.",
        "It is a traceability aid, not a final variable dictionary. Exact item boundaries, value labels, skip patterns, and raw-data availability still require manual confirmation.",
        "",
        f"- Candidate snippets: `{out_csv}`",
        f"- Summary: `{summary_csv}`",
        "",
        "## Coverage by Dataset-Year-Domain",
        "",
    ]
    if summary.empty:
        lines.append("No keyword hits found.")
    else:
        for _, r in summary.iterrows():
            lines.append(
                f"- {r['dataset']} {r['year']} / {r['domain']}: {int(r['n_hits'])} hits in {int(r['n_sources'])} source file(s)"
            )
    lines.extend(
        [
            "",
            "## Interpretation Rules",
            "",
            "- Use PODES as the primary source for conflict, village services/infrastructure, state/security context, and village-level social-cohesion/gotong-royong proxies.",
            "- Use SUSENAS mainly for household welfare, consumption, labor, social assistance, housing, and basic services, conditional on village ID, weights, and survey design availability.",
            "- Do not treat a keyword hit as a final variable. A final variable requires raw variable name, question number, wording, answer categories, missing codes, and wave comparability.",
        ]
    )
    md_path = DRAFTS / "questionnaire_content_audit_podes_susenas.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Files audited: {len(files)}")
    print(f"Rows exported: {len(rows)}")
    print(f"CSV: {out_csv}")
    print(f"Summary CSV: {summary_csv}")
    print(f"Report: {md_path}")


if __name__ == "__main__":
    main()
