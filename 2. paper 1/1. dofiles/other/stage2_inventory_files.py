#!/usr/bin/env python3
"""
Stage 2 inventory for Paper 1.

This script inventories project documents/data without modifying raw data.
It classifies files by likely dataset and role using file names, paths, and
lightweight metadata only. It does not perform variable mapping.
"""

from __future__ import annotations

import csv
import datetime as dt
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path("/Users/billytulungen/PhD Project")
PAPER = ROOT / "2. paper 1"
OUT = PAPER / "5. output" / "drafts"
LOG = PAPER / "2. log" / "stage2_inventory_log.txt"

SCAN_GROUPS = [
    ("Literature", PAPER / "0. literature"),
    ("Raw Data", PAPER / "00. rawdata"),
    ("Do Files", PAPER / "1. dofiles"),
    ("Log Files", PAPER / "2. log"),
    ("Temporary Files", PAPER / "3. temp"),
    ("Clean Data", PAPER / "4. cleandata"),
    ("Output", PAPER / "5. output"),
    ("Tables", PAPER / "5. output" / "tables"),
    ("Figures", PAPER / "5. output" / "figures"),
    ("Drafts", PAPER / "5. output" / "drafts"),
    ("LaTeX Paper", PAPER / "6. paper"),
    ("LaTeX Sections", PAPER / "6. paper" / "sections"),
    ("LaTeX Tables", PAPER / "6. paper" / "tables"),
    ("LaTeX Figures", PAPER / "6. paper" / "figures"),
    ("Bibliography", PAPER / "6. paper" / "references.bib"),
    ("Map Desa BPS", PAPER / "00. rawdata" / "Map Indonesia (village)" / "Admin_Desa_Indonesia_BPS_2011"),
    ("Earthquake Exposure", ROOT / "0. dataset" / "gis" / "gempa bumi" / "gempa bumi exposure"),
    ("KRB Raster", ROOT / "0. dataset" / "gis" / "gempa bumi" / "kawasan rawan gempa" / "raster"),
    ("KRB Vector", ROOT / "0. dataset" / "gis" / "gempa bumi" / "kawasan rawan gempa" / "vector"),
    ("PODES Questionnaires", ROOT / "0. dataset" / "kuesioner" / "Pendataan Potensi Desa (PODES)"),
    ("SUSENAS Questionnaires", ROOT / "0. dataset" / "kuesioner" / "Susenas Kor (Individu & RT) + Modul Konsumsi"),
    ("SUSENAS Modules", ROOT / "0. dataset" / "kuesioner"),
    ("Earthquake GIS Broad", ROOT / "0. dataset" / "gis" / "gempa bumi"),
]

QUESTIONNAIRE_TERMS = [
    "kuesioner", "questionnaire", "quest", "vsen", "q-podes", "q_podes",
    "podes 2011-desa", "podes 2011", "podes2021", "podes 2024",
]
CODEBOOK_TERMS = [
    "layout", "codebook", "kode book", "metadata", "meta data", "master_variabel",
    "variabel", "dictionary", "data yang tidak", "tidak didiseminasikan",
]
RAW_TERMS = ["raw", "podes", "susenas", "ifls", "sakerti", "acled", "mmi", "krb"]
SPATIAL_EXTS = {".shp", ".shx", ".dbf", ".prj", ".cpg", ".gpkg", ".geojson", ".json"}
RASTER_EXTS = {".tif", ".tiff", ".flt", ".asc", ".grd", ".img"}
DATA_EXTS = {".dta", ".csv", ".xlsx", ".xls", ".sav", ".sas7bdat", ".parquet", ".zip", ".rar"}
DOC_EXTS = {".pdf", ".doc", ".docx", ".txt", ".md", ".tex", ".bib", ".rtf"}
SCRIPT_EXTS = {".do", ".py", ".r", ".ado", ".sh"}
FIG_EXTS = {".png", ".jpg", ".jpeg", ".svg", ".eps", ".pdf"}


def norm(s: str) -> str:
    return s.lower().replace("_", " ").replace("-", " ")


def safe_rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def detect_dataset(path: Path) -> str:
    s = norm(str(path))
    hits = []
    if "susenas" in s or "vsen" in s:
        hits.append("SUSENAS")
    if "podes" in s or "potensi desa" in s:
        hits.append("PODES")
    if "ifls" in s or "sakerti" in s:
        hits.append("IFLS")
    if "gempa" in s or "earthquake" in s or "mmi" in s or "pga" in s or "pgv" in s or "shakemap" in s:
        hits.append("Earthquake spatial data")
    if "krb" in s or "rawan gempa" in s:
        hits.append("KRB")
    if "map indonesia" in s or "batas desa" in s or "admin desa" in s or "shapefile" in s:
        hits.append("Map Desa BPS")
    if "acled" in s:
        hits.append("ACLED")
    if not hits:
        return "unknown"
    return "; ".join(sorted(set(hits)))


def detect_years(path: Path) -> str:
    text = str(path)
    years = sorted(set(re.findall(r"(?<!\d)(19[0-9]{2}|20[0-9]{2})(?!\d)", text)))
    # Catch compact survey names like VSEN22, KOR19, MKP19.
    compact = re.findall(r"(?:VSEN|KOR|KP|MKP|MH|MSBP|HANSOS|PODES|Podes)[ _.-]?([0-9]{2})(?![0-9])", text, flags=re.I)
    for yy in compact:
        n = int(yy)
        if n <= 30:
            years.append(f"20{yy}")
        elif n >= 90:
            years.append(f"19{yy}")
    years = sorted(set(years))
    return "; ".join(years) if years else "not indicated"


def classify_role(path: Path) -> str:
    s = norm(str(path))
    ext = path.suffix.lower()
    if ext == ".do" or ext == ".ado":
        return "Stata do-file"
    if ext == ".py":
        return "Python script"
    if ext == ".r":
        return "R script"
    if ext == ".tex":
        return "LaTeX file"
    if ext == ".bib":
        return "bibliography file"
    if "log" in s or ext == ".log":
        return "log file"
    if ext in RASTER_EXTS:
        return "spatial raster"
    if ext in SPATIAL_EXTS:
        if "crosswalk" in s or "mfd" in s or "histori" in s:
            return "geographic crosswalk"
        if "map" in s or "admin" in s or "batas" in s or "desa" in s:
            return "administrative boundary"
        return "spatial vector"
    if ext in {".png", ".jpg", ".jpeg", ".svg", ".eps"}:
        return "output figure"
    if any(t in s for t in QUESTIONNAIRE_TERMS) and ext in {".pdf", ".doc", ".docx"}:
        return "questionnaire"
    if any(t in s for t in CODEBOOK_TERMS):
        return "codebook" if ext in {".xls", ".xlsx", ".pdf", ".txt", ".doc", ".docx"} else "metadata"
    if ext in {".dta", ".sav", ".sas7bdat", ".parquet"}:
        if "crosswalk" in s or "mfd" in s or "histori" in s:
            return "geographic crosswalk"
        if "mmi" in s or "pga" in s or "gempa" in s or "earthquake" in s or "krb" in s:
            return "earthquake exposure data"
        return "raw data"
    if ext in {".csv", ".xlsx", ".xls"}:
        if "mmi" in s or "pga" in s or "gempa" in s or "earthquake" in s or "krb" in s:
            return "earthquake exposure data"
        if "crosswalk" in s or "mfd" in s or "kode" in s or "histori" in s:
            return "geographic crosswalk"
        if "table" in s or "output" in s or "result" in s:
            return "output table"
        return "raw data" if any(t in s for t in RAW_TERMS) else "metadata"
    if ext in {".pdf", ".doc", ".docx"} and ("literature" in s or "paper" in s or "journal" in s):
        return "literature"
    if ext in {".pdf", ".doc", ".docx", ".md", ".txt"}:
        if "draft" in s or "report" in s or "toc" in s:
            return "draft document"
        return "literature" if "literature" in s else "metadata"
    return "unknown — requires manual verification"


def readability(path: Path) -> str:
    if not path.exists():
        return "access issue"
    if path.is_dir():
        return "readable"
    ext = path.suffix.lower()
    try:
        size = path.stat().st_size
    except OSError:
        return "access issue"
    if size == 0:
        return "corrupted/possibly problematic"
    if ext in {".pdf", ".txt", ".md", ".csv", ".tex", ".bib", ".do", ".py", ".r", ".log", ".xlsx", ".xls", ".dta", ".shp", ".gpkg", ".dbf", ".prj", ".tif", ".flt"}:
        return "readable"
    if ext in {".rar", ".zip", ".7z"}:
        return "requires conversion"
    return "requires manual check"


def relevance(path: Path, dataset: str, role: str) -> str:
    if dataset != "unknown":
        if role in {"questionnaire", "codebook", "raw data", "metadata"}:
            return "relevant for variable catalog"
        if role in {"earthquake exposure data", "spatial vector", "spatial raster", "administrative boundary", "geographic crosswalk"}:
            return "relevant for spatial linkage"
    if role in {"Stata do-file", "Python script", "log file"}:
        return "relevant for reproducibility"
    if role in {"literature", "draft document"}:
        return "relevant for research design/literature"
    return "requires manual verification"


def note_for(path: Path, dataset: str, role: str) -> str:
    notes = []
    if "IFLS" in dataset:
        notes.append("IFLS item; raw/questionnaire/geocode availability must be verified.")
    if "SUSENAS" in dataset and role == "raw data":
        notes.append("Check survey weights, PSU/strata, and village/geographic IDs before use.")
    if "PODES" in dataset:
        notes.append("Check exact wave, field year, labels, and raw coding before variable mapping.")
    if role in {"spatial vector", "spatial raster", "administrative boundary", "earthquake exposure data"}:
        notes.append("Check CRS, geographic IDs, and spatial join rule.")
    if role == "unknown — requires manual verification":
        notes.append("File role not clear from name/path.")
    return " ".join(notes) if notes else "Initial inventory only; no content-level claims."


def iter_files_for_group(path: Path):
    if path.is_file():
        yield path
    elif path.is_dir():
        for root, dirs, files in os.walk(path):
            # Avoid macOS and hidden caches where possible but keep dotfiles if explicit.
            dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", ".ipynb_checkpoints"}]
            for name in files:
                yield Path(root) / name


def folder_summary(group: str, path: Path) -> dict:
    if path.is_file():
        files = [path]
        subfolders = 0
    elif path.is_dir():
        files = []
        subfolders_set = set()
        for root, dirs, names in os.walk(path):
            for d in dirs:
                if d not in {".git", "__pycache__", ".ipynb_checkpoints"}:
                    subfolders_set.add(str(Path(root) / d))
            for name in names:
                files.append(Path(root) / name)
        subfolders = len(subfolders_set)
    else:
        files = []
        subfolders = 0
    exts = Counter(p.suffix.lower() or "[no ext]" for p in files)
    datasets = Counter(detect_dataset(p) for p in files)
    roles = Counter(classify_role(p) for p in files)
    return {
        "folder_group": group,
        "full_path": str(path),
        "exists": str(path.exists()),
        "number_of_files": len(files),
        "number_of_subfolders": subfolders,
        "main_file_types": "; ".join(f"{k}:{v}" for k, v in exts.most_common(8)),
        "dataset_indicated": "; ".join(k for k, _ in datasets.most_common(6)) if files else "none",
        "main_roles": "; ".join(f"{k}:{v}" for k, v in roles.most_common(6)),
        "relevance_to_project": "relevant" if files else "path missing/no files",
        "notes": "Inventory by file name/path; content not fully audited.",
    }


def make_file_rows() -> list[dict]:
    rows = []
    seen = set()
    n = 0
    for group, path in SCAN_GROUPS:
        for file in iter_files_for_group(path):
            if not file.is_file():
                continue
            resolved = str(file)
            if resolved in seen:
                continue
            seen.add(resolved)
            n += 1
            try:
                stat = file.stat()
                size = stat.st_size
                mtime = dt.datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds")
            except OSError:
                size = ""
                mtime = ""
            dataset = detect_dataset(file)
            role = classify_role(file)
            rows.append({
                "file_id": f"F{n:05d}",
                "file_name": file.name,
                "full_path": str(file),
                "relative_path": safe_rel(file),
                "folder_group": group,
                "folder": str(file.parent),
                "file_extension": file.suffix.lower() or "[no ext]",
                "file_size_bytes": size,
                "last_modified": mtime,
                "dataset_indicated": dataset,
                "year_wave_indicated": detect_years(file),
                "file_role_classification": role,
                "readability_status": readability(file),
                "relevance_category": relevance(file, dataset, role),
                "initial_notes": note_for(file, dataset, role),
            })
    return rows


def write_csv(path: Path, rows: list[dict], fieldnames: list[str] | None = None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def subset(rows: list[dict], roles: set[str] | None = None, datasets: set[str] | None = None) -> list[dict]:
    out = []
    for r in rows:
        if roles and r["file_role_classification"] not in roles:
            continue
        if datasets and not any(d in r["dataset_indicated"] for d in datasets):
            continue
        out.append(r)
    return out


def dataset_matrix(rows: list[dict]) -> list[dict]:
    datasets = [
        "SUSENAS", "PODES", "IFLS", "Earthquake spatial data",
        "Map Desa BPS", "KRB", "KRB Raster", "KRB Vector",
    ]
    matrix = []
    for ds in datasets:
        ds_rows = [r for r in rows if ds.replace(" Raster", "").replace(" Vector", "") in r["dataset_indicated"]]
        roles = {r["file_role_classification"] for r in ds_rows}
        years = sorted(set(y for r in ds_rows for y in r["year_wave_indicated"].split("; ") if y and y != "not indicated"))
        matrix.append({
            "dataset": ds,
            "questionnaire_available": yes_no(any(r == "questionnaire" for r in roles)),
            "codebook_available": yes_no(any(r in {"codebook", "metadata"} for r in roles)),
            "raw_data_available": yes_no(any(r == "raw data" for r in roles)),
            "metadata_available": yes_no(any(r in {"metadata", "codebook"} for r in roles)),
            "geographic_identifier_available": "requires manual verification",
            "year_wave_identified": "; ".join(years[:20]) if years else "not indicated",
            "survey_design_variables_available": "requires manual verification",
            "panel_id_available": "requires manual verification",
            "spatial_metadata_available": yes_no(any(r in {"spatial vector", "spatial raster", "administrative boundary", "earthquake exposure data"} for r in roles)),
            "status": readiness_status(ds, roles, ds_rows),
            "notes": readiness_notes(ds, roles, ds_rows),
        })
    return matrix


def yes_no(flag: bool) -> str:
    return "yes" if flag else "not found in inventory"


def readiness_status(ds: str, roles: set[str], rows: list[dict]) -> str:
    if not rows:
        return "not ready"
    if ds == "PODES" and {"questionnaire", "codebook", "raw data"} & roles and ("questionnaire" in roles and "codebook" in roles):
        return "partially ready"
    if ds == "SUSENAS":
        return "partially ready" if ("questionnaire" in roles or "codebook" in roles) else "not ready"
    if ds == "IFLS":
        return "not ready" if not rows else "requires manual upload/check"
    if ds in {"Earthquake spatial data", "KRB", "KRB Raster", "KRB Vector", "Map Desa BPS"}:
        return "partially ready" if roles else "requires manual upload/check"
    return "requires manual upload/check"


def readiness_notes(ds: str, roles: set[str], rows: list[dict]) -> str:
    if ds == "PODES":
        return "Questionnaires/layouts visible; raw data and value labels still need content-level verification."
    if ds == "SUSENAS":
        return "Questionnaires/metadata visible; raw microdata, weights, and village IDs require verification."
    if ds == "IFLS":
        return "IFLS/Sakerti files not clearly visible; requires upload/check before mapping."
    if ds == "Earthquake spatial data":
        return "Event/MMI/PGA files visible; verify metadata, CRS, event timing, exposure windows, and lags."
    if "KRB" in ds:
        return "KRB path scanned; verify raster/vector class coding and CRS."
    if ds == "Map Desa BPS":
        return "Administrative boundary availability depends on specific path; verify shapefile components and IDs."
    return "Initial inventory only."


def questionnaire_inventory(rows: list[dict]) -> list[dict]:
    out = []
    for r in subset(rows, roles={"questionnaire"}):
        out.append({
            "dataset": r["dataset_indicated"],
            "year_wave": r["year_wave_indicated"],
            "questionnaire_file_name": r["file_name"],
            "full_path": r["full_path"],
            "module_block_indicated": infer_module(r),
            "language": infer_language(r),
            "file_format": r["file_extension"],
            "readability_status": r["readability_status"],
            "notes": r["initial_notes"],
        })
    return out


def codebook_inventory(rows: list[dict]) -> list[dict]:
    out = []
    for r in subset(rows, roles={"codebook", "metadata"}):
        out.append({
            "dataset": r["dataset_indicated"],
            "year_wave": r["year_wave_indicated"],
            "codebook_file_name": r["file_name"],
            "full_path": r["full_path"],
            "variables_likely_documented": infer_module(r),
            "file_format": r["file_extension"],
            "readability_status": r["readability_status"],
            "notes": r["initial_notes"],
        })
    return out


def rawdata_inventory(rows: list[dict]) -> list[dict]:
    out = []
    for r in subset(rows, roles={"raw data", "earthquake exposure data", "geographic crosswalk"}):
        out.append({
            "dataset": r["dataset_indicated"],
            "year_wave": r["year_wave_indicated"],
            "raw_data_file_name": r["file_name"],
            "full_path": r["full_path"],
            "file_format": r["file_extension"],
            "unit_of_observation_indicated": infer_unit(r),
            "key_identifiers_indicated": "requires manual verification",
            "approx_number_of_variables": "not inspected",
            "approx_number_of_observations": "not inspected",
            "readability_status": r["readability_status"],
            "notes": r["initial_notes"],
        })
    return out


def spatial_inventory(rows: list[dict]) -> list[dict]:
    roles = {"spatial vector", "spatial raster", "administrative boundary", "earthquake exposure data"}
    out = []
    for r in subset(rows, roles=roles):
        out.append({
            "spatial_dataset": r["dataset_indicated"],
            "file_name": r["file_name"],
            "full_path": r["full_path"],
            "file_type": r["file_extension"],
            "geometry_type_if_vector": "requires manual verification" if r["file_extension"] in SPATIAL_EXTS else "not applicable",
            "raster_resolution_if_raster": "requires manual verification" if r["file_extension"] in RASTER_EXTS else "not applicable",
            "crs_projection_if_readable": "requires manual verification",
            "geographic_level": infer_unit(r),
            "key_identifiers": "requires manual verification",
            "relevance_to_earthquake_exposure": r["relevance_category"],
            "notes": r["initial_notes"],
        })
    return out


def infer_module(r: dict) -> str:
    s = norm(r["file_name"] + " " + r["full_path"])
    mods = []
    for token, label in [
        ("kp", "KP/consumption"),
        ("kor", "KOR/core"),
        ("mkp", "health and housing module"),
        ("msbp", "social/culture/education module"),
        ("hansos", "social resilience module"),
        ("desa", "village/desa"),
        ("kecamatan", "subdistrict/kecamatan"),
        ("kab", "district/kabupaten"),
        ("konsumsi", "consumption"),
    ]:
        if token in s:
            mods.append(label)
    return "; ".join(sorted(set(mods))) if mods else "not indicated from file name"


def infer_language(r: dict) -> str:
    s = norm(r["file_name"])
    if "eng" in s or "english" in s:
        return "English indicated"
    return "Indonesian/unknown"


def infer_unit(r: dict) -> str:
    s = norm(r["file_name"] + " " + r["full_path"])
    if "desa" in s or "village" in s:
        return "village/desa"
    if "kec" in s or "kecamatan" in s:
        return "subdistrict/kecamatan"
    if "kab" in s or "district" in s:
        return "district/kabupaten"
    if "ind" in s or "art" in s:
        return "individual"
    if "rt" in s or "household" in s:
        return "household"
    if "mmi" in s or "pga" in s or "gempa" in s or "earthquake" in s:
        return "event/spatial/village-year requires verification"
    return "not indicated"


def missing_docs(rows: list[dict]) -> list[dict]:
    matrix = {r["dataset"]: r for r in dataset_matrix(rows)}
    required = []
    for ds in ["SUSENAS", "PODES", "IFLS", "Earthquake spatial data", "Map Desa BPS", "KRB"]:
        m = matrix.get(ds, {})
        checks = [
            ("questionnaire", m.get("questionnaire_available")),
            ("codebook/metadata", m.get("codebook_available")),
            ("raw data", m.get("raw_data_available")),
            ("geographic identifiers", m.get("geographic_identifier_available")),
            ("survey design variables", m.get("survey_design_variables_available")),
            ("panel/geocode IDs", m.get("panel_id_available")),
            ("spatial metadata", m.get("spatial_metadata_available")),
        ]
        for item, status in checks:
            if status in {"not found in inventory", "requires manual verification", None, ""}:
                required.append({
                    "dataset": ds,
                    "missing_or_unverified_item": item,
                    "status": status or "not found in inventory",
                    "why_needed": why_needed(ds, item),
                    "recommended_action": "Upload/locate/verify before Stage 3 variable mapping.",
                })
    return required


def why_needed(ds: str, item: str) -> str:
    if item == "questionnaire":
        return "Needed for question number and exact wording."
    if item == "codebook/metadata":
        return "Needed for raw variables, labels, coding, and file structure."
    if item == "raw data":
        return "Needed to verify variables, labels, observations, and construct analysis data."
    if item == "geographic identifiers":
        return "Needed for PODES/SUSENAS/IFLS/spatial merge."
    if item == "survey design variables":
        return "Needed for weighted SUSENAS/IFLS aggregation."
    if item == "panel/geocode IDs":
        return "Needed for panel or spatial linkage."
    if item == "spatial metadata":
        return "Needed to verify CRS, exposure assignment, and spatial precision."
    return "Needed for reproducibility."


def write_markdown(folder_rows, file_rows, matrix_rows, q_rows, c_rows, raw_rows, sp_rows, miss_rows):
    md = []
    md.append("# Stage 2 Inventory Dokumen dan Data\n")
    md.append("Status: inventory file-level; bukan variable mapping final.  \n")
    md.append(f"Tanggal: {dt.datetime.now().isoformat(timespec='seconds')}  \n")
    md.append("Prinsip: tidak ada klaim final tentang nomor pertanyaan, wording, raw variable, atau panel comparability pada tahap ini.\n")
    md.append("\n## 1. Executive Summary Inventory\n")
    ds_counter = Counter()
    role_counter = Counter()
    years_by_ds = defaultdict(set)
    for r in file_rows:
        for ds in r["dataset_indicated"].split("; "):
            ds_counter[ds] += 1
            for y in r["year_wave_indicated"].split("; "):
                if y and y != "not indicated":
                    years_by_ds[ds].add(y)
        role_counter[r["file_role_classification"]] += 1
    md.append(f"- Total files inventoried: **{len(file_rows)}**.\n")
    md.append(f"- Total folder groups scanned: **{len(folder_rows)}**.\n")
    md.append("- Dataset terindikasi: " + ", ".join(f"{k} ({v})" for k, v in ds_counter.most_common(10)) + ".\n")
    md.append("- Role file terbesar: " + ", ".join(f"{k} ({v})" for k, v in role_counter.most_common(10)) + ".\n")
    md.append("- PODES: kuesioner/layout terlihat tersedia untuk banyak wave; raw/value labels tetap perlu verifikasi isi.\n")
    md.append("- SUSENAS: kuesioner/metadata terlihat tersedia untuk banyak tahun; raw microdata, weights, PSU/strata, dan ID desa perlu verifikasi.\n")
    md.append("- IFLS: belum terlihat jelas dari inventory; perlu upload/konfirmasi questionnaire, codebook, raw data, weights, dan geocode.\n")
    md.append("- Spatial earthquake/MMI/KRB: file exposure dan beberapa layer terlihat; CRS, metadata, event timing, dan exposure-window rules perlu dicek sebelum mapping.\n")
    md.append("- Risiko utama sebelum Stage 3: raw data tidak lengkap/terverifikasi, value labels belum dipastikan, geocode/crosswalk perlu audit, dan beberapa file besar/arsip memerlukan conversion/manual check.\n")
    md.append("\n## 2. Folder Inventory Table\n")
    md.append(markdown_table(folder_rows, ["folder_group", "full_path", "exists", "number_of_files", "number_of_subfolders", "main_file_types", "dataset_indicated", "relevance_to_project", "notes"], max_rows=80))
    md.append("\n## 3. Dataset Availability Matrix\n")
    md.append(markdown_table(matrix_rows, list(matrix_rows[0].keys()) if matrix_rows else [], max_rows=30))
    md.append("\n## 4. Questionnaire Inventory Table\n")
    md.append(markdown_table(q_rows, list(q_rows[0].keys()) if q_rows else [], max_rows=120))
    md.append("\n## 5. Codebook Inventory Table\n")
    md.append(markdown_table(c_rows, list(c_rows[0].keys()) if c_rows else [], max_rows=120))
    md.append("\n## 6. Raw Data Inventory Table\n")
    md.append(markdown_table(raw_rows, list(raw_rows[0].keys()) if raw_rows else [], max_rows=140))
    md.append("\n## 7. Spatial Data Inventory Table\n")
    md.append(markdown_table(sp_rows, list(sp_rows[0].keys()) if sp_rows else [], max_rows=160))
    md.append("\n## 8. Missing Documents/Data List\n")
    md.append(markdown_table(miss_rows, list(miss_rows[0].keys()) if miss_rows else [], max_rows=120))
    md.append("\n## 9. Readiness Assessment for Stage 3\n")
    readiness = []
    for r in matrix_rows:
        readiness.append({
            "dataset": r["dataset"],
            "stage3_readiness": r["status"],
            "reason": r["notes"],
        })
    md.append(markdown_table(readiness, ["dataset", "stage3_readiness", "reason"], max_rows=40))
    md.append("\n## 10. Recommended Next Actions\n")
    actions = [
        "Mulai Stage 3 dari PODES conflict outcome dan social-cohesion/gotong-royong karena dokumen PODES paling terlihat lengkap.",
        "Konfirmasi lokasi raw PODES final dan cek value labels/missing codes per wave sebelum raw variable mapping.",
        "Upload/konfirmasi raw SUSENAS microdata, household/person files, weights, PSU/strata, dan ID desa sebelum menggunakan SUSENAS untuk mechanism outcomes.",
        "Upload/konfirmasi IFLS questionnaire, codebook, raw files, weights, dan geocode/coordinates jika IFLS tetap akan dipakai untuk validasi social capital.",
        "Audit metadata spasial: CRS, event date, MMI/PGA/PGV construction, annual maximum rule, lag rule, KRB class coding, and village crosswalk.",
        "Jangan lanjut ke variable mapping final sampai source registry, file inventory, dan missing documents list disetujui.",
    ]
    for i, action in enumerate(actions, 1):
        md.append(f"{i}. {action}\n")
    md.append("\n## 11. Full File-Level Inventory\n")
    md.append("File-level inventory lengkap disimpan sebagai `stage2_file_inventory.csv` karena terlalu panjang untuk Markdown.\n")
    (OUT / "stage2_inventory_documents_data.md").write_text("\n".join(md), encoding="utf-8")


def markdown_table(rows: list[dict], cols: list[str], max_rows: int = 50) -> str:
    if not rows or not cols:
        return "_No rows found._\n"
    shown = rows[:max_rows]
    lines = []
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("| " + " | ".join("---" for _ in cols) + " |")
    for r in shown:
        vals = []
        for c in cols:
            val = str(r.get(c, ""))
            val = val.replace("|", "/").replace("\n", " ")
            if len(val) > 140:
                val = val[:137] + "..."
            vals.append(val)
        lines.append("| " + " | ".join(vals) + " |")
    if len(rows) > max_rows:
        lines.append(f"\n_Showing {max_rows} of {len(rows)} rows. Full table available in CSV output._\n")
    return "\n".join(lines) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    log_lines = []
    log_lines.append(f"Stage 2 inventory started: {dt.datetime.now().isoformat(timespec='seconds')}")
    folder_rows = [folder_summary(group, path) for group, path in SCAN_GROUPS]
    file_rows = make_file_rows()
    matrix_rows = dataset_matrix(file_rows)
    q_rows = questionnaire_inventory(file_rows)
    c_rows = codebook_inventory(file_rows)
    raw_rows = rawdata_inventory(file_rows)
    sp_rows = spatial_inventory(file_rows)
    miss_rows = missing_docs(file_rows)

    write_csv(OUT / "stage2_folder_inventory.csv", folder_rows)
    write_csv(OUT / "stage2_file_inventory.csv", file_rows)
    write_csv(OUT / "stage2_dataset_availability_matrix.csv", matrix_rows)
    write_csv(OUT / "stage2_questionnaire_inventory.csv", q_rows)
    write_csv(OUT / "stage2_codebook_inventory.csv", c_rows)
    write_csv(OUT / "stage2_rawdata_inventory.csv", raw_rows)
    write_csv(OUT / "stage2_spatial_inventory.csv", sp_rows)
    write_csv(OUT / "stage2_missing_documents_list.csv", miss_rows)
    write_markdown(folder_rows, file_rows, matrix_rows, q_rows, c_rows, raw_rows, sp_rows, miss_rows)

    log_lines.append(f"Files inventoried: {len(file_rows)}")
    log_lines.append(f"Questionnaires: {len(q_rows)}")
    log_lines.append(f"Codebook/metadata rows: {len(c_rows)}")
    log_lines.append(f"Raw/exposure/crosswalk rows: {len(raw_rows)}")
    log_lines.append(f"Spatial rows: {len(sp_rows)}")
    log_lines.append(f"Missing/unverified rows: {len(miss_rows)}")
    log_lines.append(f"Outputs written to: {OUT}")
    log_lines.append(f"Stage 2 inventory finished: {dt.datetime.now().isoformat(timespec='seconds')}")
    LOG.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    print("\n".join(log_lines))


if __name__ == "__main__":
    sys.exit(main())
