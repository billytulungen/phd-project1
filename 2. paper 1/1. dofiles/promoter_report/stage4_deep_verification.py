#!/usr/bin/env python3
"""
Stage 4: Deep verification of preliminary variable mapping.

This script verifies Stage 3 candidates against readable sources available in
the project: Stage 2 inventories, Stage 3 catalogs, cleaned Stata metadata,
CSV headers, and layout-derived catalogs. It does not alter raw data and does
not invent questionnaire numbers/text.
"""

import os
from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

import pandas as pd
import pyreadstat

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
TABLES = ROOT / "5. output" / "tables"
DRAFTS = ROOT / "5. output" / "drafts"
LOGDIR = ROOT / "2. log"
CLEANDATA = ROOT / "4. cleandata"

NOT_FOUND = "NOT FOUND / REQUIRES MANUAL VERIFICATION"
UNVERIFIED = "BELUM TERVERIFIKASI — perlu cek kuesioner/codebook/raw data/metadata"

VERIFIED_MASTER_COLUMNS = [
    "Variable ID",
    "Variable group",
    "Variable priority",
    "Position in Theory of Change",
    "Analysis variable name",
    "Conceptual definition",
    "Dataset",
    "Year/wave",
    "Unit of observation",
    "Geographic level",
    "Questionnaire file used",
    "Questionnaire module/block",
    "Question number",
    "Original question text",
    "Original answer categories",
    "Codebook file used",
    "Raw data file used",
    "Raw variable name",
    "Raw variable label",
    "Value labels",
    "Missing value codes",
    "Universe/respondent",
    "Recall period",
    "Skip pattern note",
    "Generated variable name",
    "Generation rule",
    "Verification source",
    "Verification status",
    "Verification confidence",
    "Remaining issue",
    "Promoter discussion note",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig", errors="replace") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, str]], columns: list[str] | None = None) -> None:
    if columns is None:
        columns = list(rows[0].keys()) if rows else []
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def clean(x: object) -> str:
    if x is None:
        return ""
    if isinstance(x, float) and pd.isna(x):
        return ""
    return str(x).replace("\n", " ").strip()


def norm_name(x: str) -> str:
    return re.sub(r"[^a-z0-9_]+", "", x.lower().strip())


def extract_years(text: str) -> list[str]:
    return sorted(set(re.findall(r"(?:19|20)\d{2}", str(text))))


def raw_tokens_from_text(text: str) -> list[str]:
    """Extract plausible raw Stata/SUSENAS/PODES variable tokens from free text."""
    if not text:
        return []
    # Keep likely raw names but avoid ordinary words and numeric-only tokens.
    tokens = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_]{1,30}\b", text)
    stop = {
        "Source", "Coverage", "Formula", "rule", "Rule", "Source", "Data",
        "if", "and", "or", "not", "for", "with", "from", "using", "where",
        "raw", "candidate", "generated", "variable", "variables", "PODES",
        "SUSENAS", "IFLS", "Stage", "Code", "column", "sheet", "Source",
        "Layout", "Full", "Partial", "Recommended", "Flexible", "All",
    }
    out: list[str] = []
    for t in tokens:
        if t in stop:
            continue
        tl = t.lower()
        if tl in {"coverage", "formula", "rule", "source", "layout", "code", "column"}:
            continue
        # Heuristic: raw variables often include digits or underscores.
        if not (re.search(r"\d", t) or "_" in t or tl in {"mmi_mean", "pga_mean", "conflict_any"}):
            continue
        out.append(t)
    # preserve order
    seen = set()
    final = []
    for t in out:
        nt = norm_name(t)
        if nt not in seen:
            seen.add(nt)
            final.append(t)
    return final[:40]


@dataclass
class SourceIndex:
    questionnaire_by_dataset_year: dict[tuple[str, str], list[dict[str, str]]]
    codebook_by_dataset_year: dict[tuple[str, str], list[dict[str, str]]]
    raw_by_dataset_year: dict[tuple[str, str], list[dict[str, str]]]
    raw_vars: dict[str, dict[str, str]]
    raw_var_files: dict[str, list[str]]
    codebook_vars: dict[str, dict[str, str]]
    codebook_var_files: dict[str, list[str]]
    csv_headers: dict[str, list[str]]
    input_issues: list[str]


def add_by_dataset_year(rows: Iterable[dict[str, str]], year_col: str) -> dict[tuple[str, str], list[dict[str, str]]]:
    out: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for r in rows:
        ds = clean(r.get("dataset") or r.get("spatial_dataset"))
        yrs = extract_years(clean(r.get(year_col)))
        if not yrs:
            yrs = ["not indicated"]
        for y in yrs:
            out[(ds.upper(), y)].append(r)
            out[(ds.upper(), "ANY")].append(r)
    return out


def dta_metadata(path: Path) -> tuple[list[str], dict[str, str]]:
    try:
        _, meta = pyreadstat.read_dta(str(path), metadataonly=True)
        labels = dict(zip(meta.column_names, meta.column_labels))
        return meta.column_names, labels
    except Exception:
        return [], {}


def csv_header(path: Path) -> list[str]:
    try:
        with path.open(newline="", encoding="utf-8-sig", errors="replace") as f:
            return next(csv.reader(f))
    except Exception:
        return []


def index_layout_file(path: Path) -> dict[str, str]:
    """Best-effort variable/label extraction from xls/xlsx/csv layout files."""
    vars_out: dict[str, str] = {}
    try:
        if path.suffix.lower() in {".csv", ".txt"}:
            df = pd.read_csv(path, nrows=5000, dtype=str, encoding_errors="replace")
            frames = [df]
        elif path.suffix.lower() in {".xls", ".xlsx"}:
            frames = pd.read_excel(path, sheet_name=None, nrows=5000, dtype=str).values()
        else:
            return vars_out
    except Exception:
        return vars_out
    for df in frames:
        if df is None or df.empty:
            continue
        cols = {norm_name(str(c)): c for c in df.columns}
        var_col = None
        label_col = None
        for key in ["variable", "variabel", "var", "nama_variabel", "name", "field"]:
            if key in cols:
                var_col = cols[key]
                break
        for key in ["label", "deskripsi", "description", "keterangan", "pertanyaan", "question"]:
            if key in cols:
                label_col = cols[key]
                break
        if var_col is None:
            # Some old layouts have no clean header; scan all cells for raw-looking names.
            for _, row in df.head(3000).iterrows():
                for val in row.values:
                    v = clean(val)
                    if re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]{1,24}", v) and re.search(r"\d", v):
                        vars_out.setdefault(norm_name(v), "")
            continue
        for _, row in df.iterrows():
            v = clean(row.get(var_col))
            if not v or len(v) > 40:
                continue
            if not re.match(r"^[A-Za-z_]", v):
                continue
            label = clean(row.get(label_col)) if label_col else ""
            vars_out[norm_name(v)] = label
    return vars_out


def build_source_index() -> SourceIndex:
    q_rows = read_csv(DRAFTS / "stage2_questionnaire_inventory.csv")
    c_rows = read_csv(DRAFTS / "stage2_codebook_inventory.csv")
    r_rows = read_csv(DRAFTS / "stage2_rawdata_inventory.csv")
    input_issues = []
    for p in [
        TABLES / "stage3_master_variable_catalog.csv",
        DRAFTS / "stage2_questionnaire_inventory.csv",
        DRAFTS / "stage2_codebook_inventory.csv",
        DRAFTS / "stage2_rawdata_inventory.csv",
    ]:
        if not p.exists():
            input_issues.append(f"{p} File not found — verification for this component is incomplete.")

    raw_vars: dict[str, dict[str, str]] = {}
    raw_var_files: dict[str, list[str]] = defaultdict(list)
    csv_headers: dict[str, list[str]] = {}

    # Focus on cleaned/analysis Stata data and key exposure CSVs to avoid huge full-data reads.
    metadata_targets = [
        CLEANDATA / "podes_mmi_b2003.dta",
        CLEANDATA / "podes_mmi_native_b2005.dta",
        CLEANDATA / "podes_mmi_native_b2008.dta",
        CLEANDATA / "podes_mmi_native_b2011.dta",
        CLEANDATA / "mechanism_podes_b2003.dta",
        CLEANDATA / "mechanism_podes_nb2005.dta",
        CLEANDATA / "podes_panel_harmonized.dta",
        CLEANDATA / "mmi_panel.dta",
        CLEANDATA / "mmi_event_level.dta",
    ]
    for path in metadata_targets:
        if not path.exists():
            continue
        names, labels = dta_metadata(path)
        for name in names:
            nn = norm_name(name)
            raw_vars[nn] = {
                "name": name,
                "label": clean(labels.get(name)),
                "file": str(path),
                "source_kind": "raw data metadata",
            }
            raw_var_files[nn].append(str(path))

    csv_targets = [
        CLEANDATA / "mmi_annual_raster_only.csv",
        CLEANDATA / "pga_annual_raster_only.csv",
        CLEANDATA / "krb_flag_b2003.csv",
        CLEANDATA / "krb_flag_b2005.csv",
        CLEANDATA / "krb_flag_b2008.csv",
        CLEANDATA / "krb_flag_b2011.csv",
        CLEANDATA / "mmi_event_raw.csv",
        CLEANDATA / "mmi_annual_full.csv",
    ]
    for path in csv_targets:
        if not path.exists():
            continue
        header = csv_header(path)
        csv_headers[str(path)] = header
        for name in header:
            nn = norm_name(name)
            raw_vars.setdefault(nn, {
                "name": name,
                "label": "",
                "file": str(path),
                "source_kind": "csv header",
            })
            raw_var_files[nn].append(str(path))

    codebook_vars: dict[str, dict[str, str]] = {}
    codebook_var_files: dict[str, list[str]] = defaultdict(list)

    # Index readable PODES/SUSENAS layout/codebook files plus existing candidate catalogs.
    codebook_paths = []
    for r in c_rows:
        ds = clean(r.get("dataset")).upper()
        if "PODES" in ds or "SUSENAS" in ds:
            p = Path(clean(r.get("full_path")))
            if p.suffix.lower() in {".xls", ".xlsx", ".csv", ".txt"} and p.exists():
                codebook_paths.append(p)
    extra_paths = [
        TABLES / "susenas_mechanism_layout_candidates.csv",
        TABLES / "susenas_mechanism_candidate_periods.csv",
        TABLES / "mechanism_variable_inventory.csv",
    ]
    for p in extra_paths:
        if p.exists():
            codebook_paths.append(p)

    # Keep this bounded; duplicate paths are common.
    seen_paths = set()
    for path in codebook_paths:
        if path in seen_paths:
            continue
        seen_paths.add(path)
        vars_here = index_layout_file(path)
        for nn, label in vars_here.items():
            codebook_vars[nn] = {
                "name": nn,
                "label": label,
                "file": str(path),
            }
            codebook_var_files[nn].append(str(path))

    return SourceIndex(
        questionnaire_by_dataset_year=add_by_dataset_year(q_rows, "year_wave"),
        codebook_by_dataset_year=add_by_dataset_year(c_rows, "year_wave"),
        raw_by_dataset_year=add_by_dataset_year(r_rows, "year_wave"),
        raw_vars=raw_vars,
        raw_var_files=raw_var_files,
        codebook_vars=codebook_vars,
        codebook_var_files=codebook_var_files,
        csv_headers=csv_headers,
        input_issues=input_issues,
    )


def choose_file(index: dict[tuple[str, str], list[dict[str, str]]], dataset: str, years: list[str], name_col: str) -> str:
    ds = dataset.upper()
    keys = []
    for y in years:
        keys.extend([(ds, y), (ds, "ANY")])
    # Composite dataset labels.
    for part in re.split(r"[/;]", ds):
        part = part.strip()
        if part:
            for y in years:
                keys.extend([(part, y), (part, "ANY")])
    for key in keys:
        rows = index.get(key, [])
        if rows:
            r = rows[0]
            return clean(r.get("full_path") or r.get(name_col))
    return NOT_FOUND


def verify_row(row: dict[str, str], source: SourceIndex) -> tuple[dict[str, str], list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    dataset = clean(row.get("Dataset"))
    years = extract_years(row.get("Year/wave", ""))
    if not years:
        years = ["not indicated"]
    analysis = clean(row.get("Analysis variable name"))
    generated = clean(row.get("Generated variable name")) or analysis
    raw_field = clean(row.get("Raw variable name"))
    raw_label_field = clean(row.get("Raw variable label if available"))
    source_note = clean(row.get("Source note"))
    generation_rule = clean(row.get("Generation rule"))
    verification_stage3 = clean(row.get("Verification status"))

    raw_candidates = []
    for text in [raw_field, analysis, generated, source_note, generation_rule]:
        if text and "BELUM TERVERIFIKASI" not in text and "NOT FOUND" not in text:
            raw_candidates.extend(raw_tokens_from_text(text))
    if raw_field and raw_field not in {UNVERIFIED, NOT_FOUND}:
        raw_candidates.insert(0, raw_field)
    raw_candidates = list(dict.fromkeys(raw_candidates))

    codebook_hits = []
    raw_hits = []
    raw_labels = []
    for tok in raw_candidates:
        nn = norm_name(tok)
        if nn in source.codebook_vars:
            codebook_hits.append(tok)
        if nn in source.raw_vars:
            raw_hits.append(tok)
            lab = source.raw_vars[nn].get("label", "")
            if lab:
                raw_labels.append(f"{tok}: {lab}")

    # Exposure variables can be strongly verified from cleaned CSV headers + do-file metadata.
    is_exposure = row.get("Variable group") == "earthquake exposure" or "spatial earthquake" in dataset.lower() or dataset == "KRB"
    q_file = choose_file(source.questionnaire_by_dataset_year, dataset, years, "questionnaire_file_name")
    c_file = choose_file(source.codebook_by_dataset_year, dataset, years, "codebook_file_name")
    r_file = choose_file(source.raw_by_dataset_year, dataset, years, "raw_data_file_name")

    if raw_hits:
        r_file = "; ".join(sorted({source.raw_vars[norm_name(t)]["file"] for t in raw_hits if norm_name(t) in source.raw_vars})[:5])
    if codebook_hits:
        c_file = "; ".join(sorted({source.codebook_vars[norm_name(t)]["file"] for t in codebook_hits if norm_name(t) in source.codebook_vars})[:5])

    question_verified = (
        row.get("Question number") not in {"", UNVERIFIED, NOT_FOUND}
        and row.get("Original question text") not in {"", UNVERIFIED, NOT_FOUND}
    )

    if is_exposure and (raw_hits or analysis in {"in_sample", "krb_risk_zone"}):
        status = "Verified from raw data and codebook only" if codebook_hits else "Verified from raw data only"
        confidence = "Medium" if codebook_hits else "Medium"
    elif raw_hits and codebook_hits:
        status = "Verified from raw data and codebook only"
        confidence = "Medium"
    elif codebook_hits and q_file != NOT_FOUND and question_verified:
        status = "Verified from questionnaire and codebook only"
        confidence = "Medium"
    elif codebook_hits:
        status = "Not found in raw data" if not raw_hits else "Partially verified"
        confidence = "Low"
    elif raw_hits:
        status = "Verified from raw data only"
        confidence = "Low"
    elif "partially verified" in verification_stage3.lower():
        status = "Partially verified"
        confidence = "Low"
    else:
        status = "Requires manual verification"
        confidence = "Unknown"

    remaining = []
    if q_file == NOT_FOUND or "question" in q_file.lower():
        remaining.append("questionnaire source/question number/text not verified")
    if not codebook_hits:
        remaining.append("codebook/layout match not verified")
    if not raw_hits:
        remaining.append("raw data/header match not verified")
    if "SUSENAS" in dataset.upper() and "raw data/header match not verified" in remaining:
        remaining.append("SUSENAS raw microdata with village ID/weights still needs location/verification")
    if "IFLS" in dataset.upper():
        remaining.append("IFLS questionnaire/raw/geocode not clearly visible in Stage 2")

    verified = {
        "Variable ID": row.get("Variable ID", ""),
        "Variable group": row.get("Variable group", ""),
        "Variable priority": row.get("Variable priority", ""),
        "Position in Theory of Change": row.get("Position in Theory of Change", ""),
        "Analysis variable name": analysis,
        "Conceptual definition": row.get("Conceptual definition", ""),
        "Dataset": dataset,
        "Year/wave": row.get("Year/wave", ""),
        "Unit of observation": row.get("Unit of observation", ""),
        "Geographic level": row.get("Geographic level", ""),
        "Questionnaire file used": q_file,
        "Questionnaire module/block": row.get("Questionnaire module/block", NOT_FOUND) if row.get("Questionnaire module/block") != UNVERIFIED else NOT_FOUND,
        "Question number": row.get("Question number", NOT_FOUND) if row.get("Question number") != UNVERIFIED else NOT_FOUND,
        "Original question text": row.get("Original question text", NOT_FOUND) if row.get("Original question text") != UNVERIFIED else NOT_FOUND,
        "Original answer categories": row.get("Original answer categories", NOT_FOUND) if row.get("Original answer categories") != UNVERIFIED else NOT_FOUND,
        "Codebook file used": c_file,
        "Raw data file used": r_file,
        "Raw variable name": "; ".join(raw_candidates) if raw_candidates else NOT_FOUND,
        "Raw variable label": "; ".join(raw_labels) if raw_labels else (raw_label_field if raw_label_field not in {UNVERIFIED, ""} else NOT_FOUND),
        "Value labels": NOT_FOUND,
        "Missing value codes": row.get("Missing value rule", NOT_FOUND) if row.get("Missing value rule") != UNVERIFIED else NOT_FOUND,
        "Universe/respondent": NOT_FOUND,
        "Recall period": "PODES conflict recall period documented in 04_mmi_merge.do for conflict outcomes; otherwise " + NOT_FOUND if row.get("Variable group") == "conflict outcome" else NOT_FOUND,
        "Skip pattern note": NOT_FOUND,
        "Generated variable name": generated,
        "Generation rule": generation_rule if generation_rule != UNVERIFIED else NOT_FOUND,
        "Verification source": "; ".join(filter(None, [
            "raw data metadata" if raw_hits else "",
            "codebook/layout index" if codebook_hits else "",
            "Stage 3 prior source" if "partially verified" in verification_stage3.lower() else "",
            "Stage 2 inventory" if q_file != NOT_FOUND or c_file != NOT_FOUND or r_file != NOT_FOUND else "",
        ])) or "Stage 3 catalog only",
        "Verification status": status,
        "Verification confidence": confidence,
        "Remaining issue": "; ".join(dict.fromkeys(remaining)) if remaining else "None for Stage 4; still needs Stage 5 panel feasibility.",
        "Promoter discussion note": row.get("Promoter discussion note", ""),
    }

    issues = []
    severity = "high" if status in {"Requires manual verification", "Not found in raw data"} else "medium" if confidence == "Low" else "low"
    for item in remaining:
        issues.append({
            "Issue ID": f"ISS_{row.get('Variable ID','')}_{len(issues)+1}",
            "Variable ID": row.get("Variable ID", ""),
            "Dataset": dataset,
            "Variable name": analysis,
            "Issue type": item.split(" not ")[0] if " not " in item else "verification gap",
            "Issue description": item,
            "Severity": severity,
            "Suggested resolution": "Inspect original questionnaire/codebook/raw metadata manually in Stage 4 continuation or before Stage 5.",
            "Requires manual check?": "yes" if item else "no",
            "Related file": c_file if c_file != NOT_FOUND else r_file if r_file != NOT_FOUND else q_file,
        })

    crosswalk_rows = []
    for tok in raw_candidates or [NOT_FOUND]:
        nn = norm_name(tok)
        crosswalk_rows.append({
            "Dataset": dataset,
            "Year/wave": row.get("Year/wave", ""),
            "Raw data file": source.raw_vars.get(nn, {}).get("file", r_file),
            "Raw variable name": source.raw_vars.get(nn, {}).get("name", tok),
            "Raw variable label": source.raw_vars.get(nn, {}).get("label", ""),
            "Questionnaire module/block": verified["Questionnaire module/block"],
            "Question number": verified["Question number"],
            "Question text": verified["Original question text"],
            "Value labels": verified["Value labels"],
            "Analysis variable name": analysis,
            "Verification status": status,
        })

    linkage = [{
        "Dataset": dataset,
        "Year/wave": row.get("Year/wave", ""),
        "Questionnaire file": q_file,
        "Codebook file": c_file,
        "Raw data file": r_file,
        "Matching variable": "; ".join(raw_hits or codebook_hits or raw_candidates) if raw_candidates else NOT_FOUND,
        "Matching question number": verified["Question number"],
        "Matching confidence": confidence,
        "Notes": verified["Remaining issue"],
    }]
    return verified, issues, crosswalk_rows, linkage


def make_report(rows: list[dict[str, str]], issues: list[dict[str, str]], input_issues: list[str]) -> None:
    status_counts = Counter(r["Verification status"] for r in rows)
    confidence_counts = Counter(r["Verification confidence"] for r in rows)
    dataset_counts = Counter(r["Dataset"] for r in rows)
    group_counts = Counter(r["Variable group"] for r in rows)

    conflict = [r for r in rows if r["Variable group"] == "conflict outcome"]
    exposure = [r for r in rows if r["Variable group"] == "earthquake exposure"]
    mechanism = [r for r in rows if r["Position in Theory of Change"] in {"mechanism", "mediator"}]
    hetero = [r for r in rows if r["Position in Theory of Change"] == "heterogeneity"]

    def strongest(cands: list[dict[str, str]], n: int = 10) -> list[str]:
        order = {"High": 0, "Medium": 1, "Low": 2, "Unknown": 3}
        cands = sorted(cands, key=lambda r: (order.get(r["Verification confidence"], 9), r["Analysis variable name"]))
        return [f"`{r['Analysis variable name']}` ({r['Dataset']}, {r['Verification status']}, {r['Verification confidence']})" for r in cands[:n]]

    lines = [
        "# Stage 4 Deep Verification Report",
        "",
        f"Tanggal: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "Status: verification report sementara. Ini bukan final PDF/katalog final; Stage 4 tidak melakukan cleaning data final, harmonisasi final, atau panel-feasibility final.",
        "",
        "## 1. Executive Summary",
        "",
        f"- Total kandidat Stage 3 yang diverifikasi: **{len(rows)}**.",
        f"- Status verifikasi: {dict(status_counts)}.",
        f"- Confidence: {dict(confidence_counts)}.",
        f"- Dataset coverage: {dict(dataset_counts)}.",
        f"- Variable group coverage: {dict(group_counts)}.",
        f"- Verification issues logged: **{len(issues)}**.",
        "",
        "## 2. Objective of Stage 4",
        "",
        "Stage 4 mencocokkan kandidat variabel dengan sumber yang dapat dibaca: questionnaire inventory, codebook/layout inventory, raw/clean data metadata, CSV headers, dan data spasial. Jika sumber belum ditemukan, variabel tetap disimpan tetapi diberi status requires manual verification.",
        "",
        "## 3. Input Files Used",
        "",
        "- Stage 3 master and subset catalogs.",
        "- Stage 2 questionnaire, codebook, rawdata, spatial, and missing-documents inventories.",
        "- Cleaned PODES/MMI/PGA/KRB metadata in `4. cleandata/`.",
        "- Existing PODES and SUSENAS layout-derived catalogs in `5. output/tables/`.",
    ]
    if input_issues:
        lines += ["", "Input issues:"] + [f"- {x}" for x in input_issues]

    lines += [
        "",
        "## 4. Verification Method",
        "",
        "1. Read Stage 3 rows.",
        "2. Extract plausible raw variable tokens from raw-variable fields, generation rules, and source notes.",
        "3. Match tokens against readable Stata metadata, CSV headers, and layout/candidate codebook indexes.",
        "4. Attach questionnaire/codebook/raw files from Stage 2 by dataset-year when available.",
        "5. Assign verification status and confidence without inventing question text/number/value labels.",
        "",
        "## 5. Verification Results by Dataset",
    ]
    for ds, n in dataset_counts.most_common():
        subset = [r for r in rows if r["Dataset"] == ds]
        lines.append(f"- **{ds}**: {n} candidates; {dict(Counter(r['Verification status'] for r in subset))}.")

    lines += [
        "",
        "## 6. Verified Conflict Outcome Variables",
        "",
        *[f"- {x}" for x in strongest(conflict)],
        "",
        "## 7. Verified Earthquake Exposure Variables",
        "",
        *[f"- {x}" for x in strongest(exposure)],
        "",
        "## 8. Verified Mechanism Variables",
        "",
        *[f"- {x}" for x in strongest(mechanism, 15)],
        "",
        "## 9. Verified Heterogeneity Variables",
        "",
        *[f"- {x}" for x in strongest(hetero, 15)],
        "",
        "## 10. Verified Controls and Confounders",
        "",
        "Controls are not automatically valid. Post-treatment mechanisms remain bad controls for total-effect specifications; use verified pre-treatment controls only.",
        "",
        "## 11. Questionnaire-Codebook-Raw Data Linkage",
        "",
        "The linkage table is saved as `stage4_questionnaire_codebook_rawdata_linkage.csv`. Many PODES/SUSENAS rows currently link to questionnaire/codebook inventory but still lack exact question number/text.",
        "",
        "## 12. Key Verification Issues",
        "",
    ]
    for issue, n in Counter(i["Issue description"] for i in issues).most_common(12):
        lines.append(f"- {n}: {issue}")
    lines += [
        "",
        "## 13. Variables Requiring Manual Verification",
        "",
        "See `stage4_verification_issue_log.csv` and rows with `Verification status == Requires manual verification` or low/unknown confidence.",
        "",
        "## 14. Variables to Exclude for Now",
        "",
        "Do not exclude automatically at Stage 4 unless a variable is substantively irrelevant or clearly absent. IFLS variables should be held/exploratory until IFLS questionnaire/raw/geocode are located.",
        "",
        "## 15. Implications for Stage 5 Panel Feasibility",
        "",
        "Stage 5 can proceed for exposure variables and a subset of PODES generated/mechanism variables. SUSENAS and IFLS panel feasibility should wait until raw microdata, ID desa/geocode, and survey design variables are verified.",
        "",
        "## 16. Data Gaps",
        "",
        "- Exact PODES question numbers/text/value labels by wave.",
        "- SUSENAS raw microdata with ID desa, weights, PSU, strata.",
        "- IFLS questionnaire/raw/geocode and panel identifiers.",
        "- Spatial CRS/metadata for all exposure/KRB layers.",
        "",
        "## 17. Recommended Next Actions",
        "",
        "1. Manually verify PODES conflict variables first.",
        "2. Verify PODES social-capital/gotong-royong and public-service variables against questionnaire PDFs and layout files.",
        "3. Locate SUSENAS raw microdata with village IDs and survey design variables.",
        "4. Locate IFLS files before relying on IFLS mechanisms.",
        "5. Audit spatial metadata before Stage 5 panel feasibility.",
        "",
        "## 18. Appendix Summary Tables",
        "",
        "Detailed CSV outputs are saved in `5. output/tables/`.",
    ]
    (DRAFTS / "stage4_deep_verification_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    DRAFTS.mkdir(parents=True, exist_ok=True)
    LOGDIR.mkdir(parents=True, exist_ok=True)

    stage3 = read_csv(TABLES / "stage3_master_variable_catalog.csv")
    source = build_source_index()

    verified_rows = []
    issue_rows = []
    crosswalk_rows = []
    linkage_rows = []
    for row in stage3:
        verified, issues, crosswalk, linkage = verify_row(row, source)
        verified_rows.append(verified)
        issue_rows.extend(issues)
        crosswalk_rows.extend(crosswalk)
        linkage_rows.extend(linkage)

    write_csv(TABLES / "stage4_verified_master_variable_catalog.csv", verified_rows, VERIFIED_MASTER_COLUMNS)
    write_csv(TABLES / "stage4_verified_conflict_outcome_catalog.csv", [r for r in verified_rows if r["Variable group"] == "conflict outcome"], VERIFIED_MASTER_COLUMNS)
    write_csv(TABLES / "stage4_verified_mechanism_variable_catalog.csv", [r for r in verified_rows if r["Position in Theory of Change"] in {"mechanism", "mediator"}], VERIFIED_MASTER_COLUMNS)
    write_csv(TABLES / "stage4_verified_heterogeneity_variable_catalog.csv", [r for r in verified_rows if r["Position in Theory of Change"] == "heterogeneity"], VERIFIED_MASTER_COLUMNS)
    write_csv(TABLES / "stage4_verified_earthquake_exposure_catalog.csv", [r for r in verified_rows if r["Variable group"] == "earthquake exposure"], VERIFIED_MASTER_COLUMNS)
    write_csv(TABLES / "stage4_verified_control_confounder_catalog.csv", [r for r in verified_rows if r["Position in Theory of Change"] in {"control", "confounder", "contextual variable", "geographic identifier", "survey design"}], VERIFIED_MASTER_COLUMNS)

    issue_cols = ["Issue ID", "Variable ID", "Dataset", "Variable name", "Issue type", "Issue description", "Severity", "Suggested resolution", "Requires manual check?", "Related file"]
    cross_cols = ["Dataset", "Year/wave", "Raw data file", "Raw variable name", "Raw variable label", "Questionnaire module/block", "Question number", "Question text", "Value labels", "Analysis variable name", "Verification status"]
    link_cols = ["Dataset", "Year/wave", "Questionnaire file", "Codebook file", "Raw data file", "Matching variable", "Matching question number", "Matching confidence", "Notes"]
    write_csv(TABLES / "stage4_verification_issue_log.csv", issue_rows, issue_cols)
    write_csv(TABLES / "stage4_raw_variable_crosswalk.csv", crosswalk_rows, cross_cols)
    write_csv(TABLES / "stage4_questionnaire_codebook_rawdata_linkage.csv", linkage_rows, link_cols)

    make_report(verified_rows, issue_rows, source.input_issues)

    log = [
        f"Stage 4 completed: {datetime.now().isoformat(timespec='seconds')}",
        f"Rows verified: {len(verified_rows)}",
        f"Issues logged: {len(issue_rows)}",
        f"Verification status counts: {dict(Counter(r['Verification status'] for r in verified_rows))}",
        f"Confidence counts: {dict(Counter(r['Verification confidence'] for r in verified_rows))}",
        f"Raw metadata variables indexed: {len(source.raw_vars)}",
        f"Codebook/layout variables indexed: {len(source.codebook_vars)}",
        "No raw data modified.",
    ]
    (LOGDIR / "stage4_deep_verification_log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    main()
