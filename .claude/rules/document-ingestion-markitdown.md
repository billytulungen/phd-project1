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

1. **Stage 2: Source registry**
2. **Stage 3: Raw item extraction**

Call this step **Stage 2.5: Source text extraction**.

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

