---
paths:
  - "**/1. dofiles/**"
  - "**/00. rawdata/**"
  - "**/4. cleandata/**"
  - "**/3. temp/**"
  - "**/5. output/tables/**"
---

# Structured Data Engineering for Paper 1

Use professional data-pipeline patterns for large or source-heavy research
datasets. The aim is to avoid fragile flat-file sprawl and make data assets
self-documenting across sessions, coauthors, and replication checks.

## Core Pattern

Use this sequence for large structured datasets or document-derived catalogs:

```text
source files -> cache/convert -> harmonize -> structured database -> metadata -> QA report -> analysis outputs
```

For questionnaire/layout/literature audits:

```text
PDF/XLS/DOCX -> MarkItDown cache -> SQLite audit database -> variable catalog/PDF
```

For large microdata or administrative panels:

```text
raw confidential data -> restricted clean/parquet/dta -> harmonized analysis panel -> QA tables
```

Do not mix confidential raw microdata into the public/non-confidential audit
database.

## Database and Metadata Rules

- Every structured database must include a metadata table.
- Metadata should document table name, column name, description, source file,
  unit of observation, valid values or value-label notes, years/waves available,
  and confidentiality status.
- Future agents should query metadata before guessing column meanings.
- The database is a research asset; raw files and text caches are intermediate
  products.

## Format Rules

- For small audit assets, SQLite is acceptable because it is built into Python.
- For large tabular files that do not fit comfortably in RAM, prefer
  Parquet + DuckDB when available.
- Do not force large CSVs into pandas or Stata for full-file scans.
- Use Stata for econometric estimation and project do-files, but use Python,
  SQL, Parquet, or DuckDB/SQLite for source inventory, metadata, and large
  extraction tasks when appropriate.

## Feasibility First

Before building a complex classification or mechanism variable, answer:

- What source data are required?
- Which identifiers are needed to merge across datasets?
- Which years/waves are available?
- What coding or format breaks exist?
- What cannot be verified yet?
- Is the variable main, appendix, validation, moderator/context, or
  literature-only?

If any required input is missing, write `BELUM TERVERIFIKASI` rather than
inventing a variable.

## QA Requirements

Every ingestion/conversion/database build should produce a QA report with:

- source files considered;
- rows/tables loaded;
- failed or missing files;
- suspiciously empty outputs;
- years/waves covered;
- variables with unverified source wording/raw names;
- confidentiality warnings.

## Sub-Agent Scope Rule

When using sub-agents, pass scope constraints explicitly into each sub-agent
prompt. Do not assume sub-agents inherit folder restrictions or confidentiality
rules from the main request.

Minimum constraints:

- Stay inside `/Users/billytulungen/PhD Project/2. paper 1` unless a listed
  external data path is required.
- Do not inspect unrelated parent folders.
- Do not process confidential raw SUSENAS/PODES/IFLS microdata into
  non-restricted outputs.
- Do not assert questionnaire wording, raw variable names, or answer codes
  unless verified from source.
