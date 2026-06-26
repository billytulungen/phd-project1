#!/usr/bin/env python3
"""
00_ingest_source_documents_markitdown.py
----------------------------------------
Convert non-confidential source documents for Paper 1 into Markdown cache files.

Inputs:
  - PODES questionnaires/layouts
  - SUSENAS questionnaires/layouts
  - Paper 1 literature PDFs/docs

Output:
  - 2. paper 1/3. temp/markitdown/**.md
  - 2. paper 1/5. output/tables/markitdown_source_manifest.csv

Notes:
  - This is a document-ingestion step, not an econometric analysis step.
  - Do not point it at confidential raw microdata.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
from pathlib import Path


PROJECT_ROOT = Path("/Users/billytulungen/PhD Project")
PAPER1 = PROJECT_ROOT / "2. paper 1"
MARKITDOWN = PROJECT_ROOT / ".venv" / "bin" / "markitdown"
OUT_ROOT = PAPER1 / "3. temp" / "markitdown"
MANIFEST = PAPER1 / "5. output" / "tables" / "markitdown_source_manifest.csv"

SOURCE_GROUPS = {
    "podes": PROJECT_ROOT / "0. dataset" / "kuesioner" / "Pendataan Potensi Desa (PODES)",
    "susenas": PROJECT_ROOT
    / "0. dataset"
    / "kuesioner"
    / "Susenas Kor (Individu & RT) + Modul Konsumsi",
    "literature": PAPER1 / "0. literature",
}

SUPPORTED_SUFFIXES = {
    ".pdf",
    ".docx",
    ".pptx",
    ".xlsx",
    ".xls",
    ".html",
    ".htm",
    ".txt",
    ".csv",
}

SKIP_NAMES = {".DS_Store"}
SKIP_PREFIXES = ("~$", ".")


def sha1_short(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8", errors="ignore")).hexdigest()[:10]


def safe_name(path: Path, root: Path) -> str:
    rel = path.relative_to(root)
    stem = "__".join(rel.with_suffix("").parts)
    stem = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in stem)
    return f"{stem}__{sha1_short(str(rel))}.md"


def should_skip(path: Path) -> bool:
    if path.name in SKIP_NAMES or path.name.startswith(SKIP_PREFIXES):
        return True
    if path.suffix.lower() not in SUPPORTED_SUFFIXES:
        return True
    # Guardrail: this script is for documentation, not raw confidential microdata.
    low = str(path).lower()
    blocked_terms = ["rawdata/susenas", "rawdata/ifls", "rawdata/podes", ".dta", ".sav"]
    return any(term in low for term in blocked_terms)


def convert_file(path: Path, source_root: Path, group: str, overwrite: bool, dry_run: bool) -> dict[str, str]:
    out_dir = OUT_ROOT / group
    out_path = out_dir / safe_name(path, source_root)
    row = {
        "group": group,
        "source_file": str(path),
        "source_suffix": path.suffix.lower(),
        "output_md": str(out_path),
        "status": "",
        "note": "",
    }
    if out_path.exists() and not overwrite:
        row["status"] = "exists"
        return row
    if dry_run:
        row["status"] = "dry_run"
        return row
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(
            [str(MARKITDOWN), str(path), "-o", str(out_path)],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        row["status"] = "converted"
    except subprocess.CalledProcessError as exc:
        row["status"] = "error"
        row["note"] = (exc.stderr or exc.stdout or str(exc))[:1000]
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--group", choices=[*SOURCE_GROUPS.keys(), "all"], default="all")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not MARKITDOWN.exists() and not args.dry_run:
        raise SystemExit(f"markitdown not found: {MARKITDOWN}")

    groups = SOURCE_GROUPS if args.group == "all" else {args.group: SOURCE_GROUPS[args.group]}
    rows: list[dict[str, str]] = []
    for group, root in groups.items():
        if not root.exists():
            rows.append(
                {
                    "group": group,
                    "source_file": str(root),
                    "source_suffix": "",
                    "output_md": "",
                    "status": "missing_root",
                    "note": "source folder not found",
                }
            )
            continue
        for path in sorted(p for p in root.rglob("*") if p.is_file()):
            if should_skip(path):
                continue
            rows.append(convert_file(path, root, group, args.overwrite, args.dry_run))

    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["group", "source_file", "source_suffix", "output_md", "status", "note"],
        )
        writer.writeheader()
        writer.writerows(rows)

    counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print(f"Manifest: {MANIFEST}")
    print(f"Files considered: {len(rows)}")
    for status, n in sorted(counts.items()):
        print(f"{status}: {n}")


if __name__ == "__main__":
    main()

