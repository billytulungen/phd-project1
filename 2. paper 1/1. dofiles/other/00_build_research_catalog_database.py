#!/usr/bin/env python3
"""
00_build_research_catalog_database.py
-------------------------------------
Build a queryable source/variable catalog database for Paper 1.

This adapts the text-as-data pattern:

    ingest documents -> parse/cache text -> structure into database -> audit/query

The database is a reusable research asset for questionnaire/layout/literature
audits. It is not an econometric analysis dataset and it must not contain
confidential raw microdata or confidential BPS village-ID files.

Outputs:
  - 2. paper 1/3. temp/research_database/paper1_research_catalog.sqlite
  - 2. paper 1/5. output/tables/research_catalog_database_qa.csv

Design principle:
  - The database should be self-documenting. Future sessions should be able to
    query table/column metadata without rereading this script or the raw files.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path("/Users/billytulungen/PhD Project")
PAPER1 = PROJECT_ROOT / "2. paper 1"
TABLES = PAPER1 / "5. output" / "tables"
MARKITDOWN_ROOT = PAPER1 / "3. temp" / "markitdown"
DB_PATH = PAPER1 / "3. temp" / "research_database" / "paper1_research_catalog.sqlite"
QA_PATH = TABLES / "research_catalog_database_qa.csv"

MANIFEST = TABLES / "markitdown_source_manifest.csv"

CATALOG_FILES = [
    TABLES / "toc_mechanism_variables_podes_susenas_id.csv",
    TABLES / "mechanism_variable_inventory.csv",
    TABLES / "mechanism_time_variation_audit.csv",
    TABLES / "stage3_master_variable_catalog.csv",
    TABLES / "stage3_mechanism_variable_catalog.csv",
    TABLES / "stage4_verified_master_variable_catalog.csv",
    TABLES / "stage4_verified_mechanism_variable_catalog.csv",
    TABLES / "stage6_mechanism_variable_suitability.csv",
    TABLES / "stage7_table3_mechanism_candidate_variables.csv",
    TABLES / "susenas_mechanism_candidate_periods.csv",
    TABLES / "susenas_mechanism_layout_candidates.csv",
]

KEYWORDS = {
    "conflict": ["konflik", "perkelahian", "bentrok", "kerusuhan", "tawuran"],
    "earthquake": ["gempa", "gempa bumi", "bencana"],
    "social_capital": ["gotong royong", "kerja bakti", "tolong", "organisasi", "arisan"],
    "opportunity_cost": ["bekerja", "pekerjaan", "pengangguran", "pendapatan", "pengeluaran"],
    "aid_state": ["bantuan", "program", "pos keamanan", "polisi", "babinsa"],
    "public_goods": ["jalan", "listrik", "air", "sekolah", "puskesmas", "pasar"],
}

CORE_TABLE_METADATA = {
    "source_documents": {
        "description": "Manifest of non-confidential source documents considered for text extraction.",
        "source": str(MANIFEST),
        "unit": "one row per source document",
    },
    "source_text": {
        "description": "Markdown text cache extracted from non-confidential source documents.",
        "source": str(MARKITDOWN_ROOT),
        "unit": "one row per Markdown cache file",
    },
    "source_keyword_counts": {
        "description": "Keyword counts by document for fast audit searches.",
        "source": "derived from source_text",
        "unit": "one row per document-keyword pair with positive count",
    },
}

CORE_COLUMN_DESCRIPTIONS = {
    "document_id": "Stable hash identifier for the source document or Markdown cache file.",
    "source_group": "Document group, e.g. PODES, SUSENAS, literature, or IFLS.",
    "source_file": "Original source file path.",
    "source_suffix": "Original source file extension.",
    "output_md": "Markdown cache path produced by MarkItDown.",
    "status": "Conversion/discovery status from the ingestion manifest.",
    "note": "Diagnostic note from ingestion or conversion.",
    "output_exists": "Indicator that the Markdown cache file exists on disk.",
    "char_count": "Number of characters in extracted Markdown text.",
    "word_count": "Number of whitespace-delimited tokens in extracted Markdown text.",
    "text": "Extracted Markdown text; an audit aid, not authoritative evidence.",
    "keyword_group": "Keyword dictionary family, e.g. conflict or social_capital.",
    "keyword": "Keyword searched in extracted Markdown text.",
    "count": "Number of literal keyword occurrences in extracted Markdown text.",
}


def file_id(path: Path) -> str:
    return hashlib.sha1(str(path).encode("utf-8", errors="ignore")).hexdigest()[:16]


def clean_column_name(name: str, idx: int) -> str:
    name = name.strip().lower()
    name = re.sub(r"[^a-z0-9_]+", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")
    return name or f"col_{idx}"


def read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return [], []
        raw_fields = reader.fieldnames
        fields = [clean_column_name(name, i) for i, name in enumerate(raw_fields)]
        rows: list[dict[str, str]] = []
        for raw_row in reader:
            row: dict[str, str] = {}
            for raw, clean in zip(raw_fields, fields):
                row[clean] = (raw_row.get(raw) or "").strip()
            rows.append(row)
        return fields, rows


def create_table(conn: sqlite3.Connection, table: str, fields: list[str]) -> None:
    quoted = ", ".join(f'"{field}" TEXT' for field in fields)
    conn.execute(f'DROP TABLE IF EXISTS "{table}"')
    conn.execute(f'CREATE TABLE "{table}" ({quoted})')


def insert_rows(conn: sqlite3.Connection, table: str, fields: list[str], rows: list[dict[str, str]]) -> None:
    if not fields or not rows:
        return
    placeholders = ", ".join("?" for _ in fields)
    quoted = ", ".join(f'"{field}"' for field in fields)
    sql = f'INSERT INTO "{table}" ({quoted}) VALUES ({placeholders})'
    conn.executemany(sql, [[row.get(field, "") for field in fields] for row in rows])


def init_metadata(conn: sqlite3.Connection) -> None:
    conn.execute("DROP TABLE IF EXISTS database_metadata")
    conn.execute(
        """
        CREATE TABLE database_metadata (
            table_name TEXT,
            column_name TEXT,
            description TEXT,
            source_file TEXT,
            unit TEXT,
            value_notes TEXT,
            confidentiality TEXT
        )
        """
    )


def add_table_metadata(
    conn: sqlite3.Connection,
    table: str,
    fields: list[str],
    description: str,
    source_file: str,
    unit: str,
    value_notes: str = "",
    confidentiality: str = "non-confidential audit metadata only",
) -> None:
    for field in fields:
        conn.execute(
            "INSERT INTO database_metadata VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                table,
                field,
                CORE_COLUMN_DESCRIPTIONS.get(field, f"Column `{field}` loaded from source table `{table}`."),
                source_file,
                unit,
                value_notes or description,
                confidentiality,
            ),
        )


def load_manifest(conn: sqlite3.Connection) -> int:
    conn.execute("DROP TABLE IF EXISTS source_documents")
    conn.execute(
        """
        CREATE TABLE source_documents (
            document_id TEXT PRIMARY KEY,
            source_group TEXT,
            source_file TEXT,
            source_suffix TEXT,
            output_md TEXT,
            status TEXT,
            note TEXT,
            output_exists INTEGER
        )
        """
    )
    add_table_metadata(
        conn,
        "source_documents",
        ["document_id", "source_group", "source_file", "source_suffix", "output_md", "status", "note", "output_exists"],
        CORE_TABLE_METADATA["source_documents"]["description"],
        CORE_TABLE_METADATA["source_documents"]["source"],
        CORE_TABLE_METADATA["source_documents"]["unit"],
    )
    if not MANIFEST.exists():
        return 0
    fields, rows = read_csv_rows(MANIFEST)
    count = 0
    for row in rows:
        source_file = row.get("source_file", "")
        output_md = row.get("output_md", "")
        doc_id = file_id(Path(source_file)) if source_file else file_id(Path(output_md))
        conn.execute(
            """
            INSERT OR REPLACE INTO source_documents
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                doc_id,
                row.get("group", ""),
                source_file,
                row.get("source_suffix", ""),
                output_md,
                row.get("status", ""),
                row.get("note", ""),
                int(bool(output_md and Path(output_md).exists())),
            ),
        )
        count += 1
    return count


def load_markdown_text(conn: sqlite3.Connection, max_chars: int | None) -> int:
    conn.execute("DROP TABLE IF EXISTS source_text")
    conn.execute(
        """
        CREATE TABLE source_text (
            document_id TEXT PRIMARY KEY,
            source_group TEXT,
            output_md TEXT,
            char_count INTEGER,
            word_count INTEGER,
            text TEXT
        )
        """
    )
    add_table_metadata(
        conn,
        "source_text",
        ["document_id", "source_group", "output_md", "char_count", "word_count", "text"],
        CORE_TABLE_METADATA["source_text"]["description"],
        CORE_TABLE_METADATA["source_text"]["source"],
        CORE_TABLE_METADATA["source_text"]["unit"],
        confidentiality="non-confidential extracted source text only",
    )
    conn.execute("DROP TABLE IF EXISTS source_keyword_counts")
    conn.execute(
        """
        CREATE TABLE source_keyword_counts (
            document_id TEXT,
            keyword_group TEXT,
            keyword TEXT,
            count INTEGER
        )
        """
    )
    add_table_metadata(
        conn,
        "source_keyword_counts",
        ["document_id", "keyword_group", "keyword", "count"],
        CORE_TABLE_METADATA["source_keyword_counts"]["description"],
        CORE_TABLE_METADATA["source_keyword_counts"]["source"],
        CORE_TABLE_METADATA["source_keyword_counts"]["unit"],
    )

    count = 0
    if not MARKITDOWN_ROOT.exists():
        return count
    for md_path in sorted(MARKITDOWN_ROOT.rglob("*.md")):
        group = md_path.relative_to(MARKITDOWN_ROOT).parts[0] if md_path.relative_to(MARKITDOWN_ROOT).parts else ""
        text = md_path.read_text(encoding="utf-8", errors="ignore")
        stored = text[:max_chars] if max_chars else text
        doc_id = file_id(md_path)
        conn.execute(
            "INSERT OR REPLACE INTO source_text VALUES (?, ?, ?, ?, ?, ?)",
            (doc_id, group, str(md_path), len(text), len(text.split()), stored),
        )
        low = text.lower()
        for key_group, keywords in KEYWORDS.items():
            for keyword in keywords:
                n = low.count(keyword.lower())
                if n:
                    conn.execute(
                        "INSERT INTO source_keyword_counts VALUES (?, ?, ?, ?)",
                        (doc_id, key_group, keyword, n),
                    )
        count += 1
    return count


def load_catalogs(conn: sqlite3.Connection) -> list[tuple[str, int]]:
    loaded: list[tuple[str, int]] = []
    for path in CATALOG_FILES:
        if not path.exists():
            continue
        table = "catalog_" + clean_column_name(path.stem, 0)
        fields, rows = read_csv_rows(path)
        fields = ["catalog_source_file", *fields]
        rows = [{"catalog_source_file": str(path), **row} for row in rows]
        create_table(conn, table, fields)
        insert_rows(conn, table, fields, rows)
        add_table_metadata(
            conn,
            table,
            fields,
            "Variable/mechanism catalog loaded from project CSV output.",
            str(path),
            "one row per catalog variable/concept/source row",
            value_notes="Column meanings follow the source CSV header; verify questionnaire claims against original source files.",
        )
        loaded.append((table, len(rows)))
    return loaded


def write_qa(
    manifest_rows: int,
    markdown_rows: int,
    metadata_rows: int,
    loaded_catalogs: list[tuple[str, int]],
) -> None:
    QA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with QA_PATH.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["asset", "rows", "note"])
        writer.writeheader()
        writer.writerow({"asset": "source_documents", "rows": manifest_rows, "note": str(MANIFEST)})
        writer.writerow({"asset": "source_text", "rows": markdown_rows, "note": str(MARKITDOWN_ROOT)})
        writer.writerow({"asset": "database_metadata", "rows": metadata_rows, "note": "self-documenting table/column metadata"})
        for table, rows in loaded_catalogs:
            writer.writerow({"asset": table, "rows": rows, "note": "variable/mechanism catalog CSV"})
        writer.writerow({"asset": "database", "rows": "", "note": str(DB_PATH)})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--max-text-chars",
        type=int,
        default=0,
        help="Store only first N chars of each Markdown text. Default 0 stores full text.",
    )
    args = parser.parse_args()

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        init_metadata(conn)
        manifest_rows = load_manifest(conn)
        markdown_rows = load_markdown_text(conn, args.max_text_chars or None)
        loaded_catalogs = load_catalogs(conn)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_source_group ON source_documents(source_group)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_keyword_group ON source_keyword_counts(keyword_group)")
        metadata_rows = conn.execute("SELECT COUNT(*) FROM database_metadata").fetchone()[0]
        conn.commit()
    finally:
        conn.close()

    write_qa(manifest_rows, markdown_rows, metadata_rows, loaded_catalogs)
    print(f"Database: {DB_PATH}")
    print(f"QA report: {QA_PATH}")
    print(f"source_documents: {manifest_rows}")
    print(f"source_text: {markdown_rows}")
    print(f"database_metadata: {metadata_rows}")
    for table, rows in loaded_catalogs:
        print(f"{table}: {rows}")


if __name__ == "__main__":
    main()
