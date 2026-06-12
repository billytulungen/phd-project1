---
paths:
  - "**/kuesioner/**"
  - "**/0. literature/**"
  - "**/3. temp/markitdown/**"
  - "**/audit_*questionnaire*.py"
  - "**/ingest_*document*.py"
---

# Document Ingestion with MarkItDown

Use `markitdown` as a **source-document ingestion layer**, not as part of the
econometric/Stata analysis pipeline.

---

## Where It Belongs

MarkItDown belongs between:

1. **Source registry**
2. **Raw item extraction**

Call this step **source text extraction**.

Purpose:

- Convert readable PDF/DOCX/PPTX/XLS/XLSX/HTML/TXT files into Markdown.
- Cache extracted source text for `rg` search and agent review.
- Improve traceability from proposed variables to questionnaire/layout/literature
  source files.

It does **not** belong in:

- `00_master.do`;
- cleaning do-files;
- regression do-files;
- replication outputs that contain confidential raw microdata.

---

## Installed Location

Project virtual environment:

```bash
/Users/billytulungen/PhD Project/.venv/bin/markitdown
```

Run from project root:

```bash
cd "/Users/billytulungen/PhD Project"
.venv/bin/markitdown "input.pdf" -o "output.md"
```

---

## Output Location

Use:

```text
2. paper 1/3. temp/markitdown/
```

Suggested subfolders:

```text
2. paper 1/3. temp/markitdown/podes/
2. paper 1/3. temp/markitdown/susenas/
2. paper 1/3. temp/markitdown/literature/
2. paper 1/3. temp/markitdown/ifls/
```

Use generated Markdown only as cached extraction. The authoritative source remains
the original questionnaire/layout/PDF/raw metadata.

---

## Structured Research Database

After Markdown ingestion, build the queryable audit database:

```bash
cd "/Users/billytulungen/PhD Project"
python3 "2. paper 1/1. dofiles/00_build_research_catalog_database.py"
```

Output:

```text
2. paper 1/3. temp/research_database/paper1_research_catalog.sqlite
2. paper 1/5. output/tables/research_catalog_database_qa.csv
```

The database is the reusable research asset for source-document and variable
catalog audits. It stores:

- `source_documents`: MarkItDown manifest and conversion status;
- `source_text`: searchable Markdown text cache;
- `source_keyword_counts`: quick counts for conflict, earthquake, social
  capital, opportunity-cost, aid/state, and public-good terms;
- `catalog_*`: existing variable and mechanism catalog CSVs loaded as tables.

Use this database for fast queries, QA checks, and traceability review. Do not
store confidential raw microdata or confidential BPS ID-desa files in it.

If `source_text` has zero rows, the database was built from the manifest and
catalog CSVs but MarkItDown conversion has not yet been run beyond dry-run mode.
Do not use keyword counts or text-search conclusions until real Markdown cache
files exist.

---

## Confidential Data Rule

Do **not** run MarkItDown on confidential raw SUSENAS/PODES/IFLS microdata or any
file containing household/person/village identifiers unless the output folder is
explicitly protected and excluded from sharing.

Allowed by default:

- questionnaires;
- public or shareable layout/codebook/metadata files;
- literature PDFs;
- non-confidential documentation.

Restricted:

- raw microdata;
- confidential BPS ID-desa files;
- any file with household/person-level records.

---

## Verification Rules

MarkItDown extraction is not final evidence by itself.

For every questionnaire claim, still verify:

- exact question number;
- exact wording;
- answer options/value labels;
- skip pattern;
- respondent/universe;
- year/wave coverage;
- raw variable name in data or layout.

If extraction is weak or a PDF is scanned, mark:

`BELUM TERVERIFIKASI — perlu OCR/manual check.`

---

## Search Pattern After Conversion

Example:

```bash
rg -n -i "gotong|royong|perkelahian|konflik|gempa|bantuan|pengeluaran|bekerja" \
  "2. paper 1/3. temp/markitdown"
```
