#!/usr/bin/env python3
"""
Build a PODES variable inventory workbook for Paper 1.

The workbook audits raw PODES variables for the eight main waves and documents
concept-level harmonisation candidates, including generated variables whose
components are traceable to raw PODES questionnaire/layout variables.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
import pyreadstat
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
PODES = ROOT / "00. rawdata" / "PODES"
OUT = ROOT / "5. output" / "tables" / "podes_variable_inventory_2003_2024.xlsx"

WAVES = [2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024]
BASE2003 = WAVES
BASE2005 = [2005, 2008, 2011, 2014, 2018, 2021, 2024]

DTA_FILES: dict[int, list[str]] = {
    2003: ["PODES 2003/podes03.dta"],
    2005: ["PODES 2005/podes05.dta"],
    2008: ["PODES 2008/podes08.dta"],
    2011: ["PODES 2011/podes11.dta"],
    2014: ["PODES 2014/podes14.dta"],
    2018: ["PODES 2018/podes18.dta"],
    2021: [
        "PODES 2021/podes21_desa_1.dta",
        "PODES 2021/podes21_desa_2.dta",
        "PODES 2021/podes21_desa_3.dta",
        "PODES 2021/podes21_desa_4.dta",
    ],
    2024: [
        "PODES 2024/podes2024_desa_01.dta",
        "PODES 2024/podes2024_desa_02.dta",
        "PODES 2024/podes2024_desa_03.dta",
        "PODES 2024/podes2024_desa_04.dta",
    ],
}

LAYOUT_FILES: dict[int, list[str]] = {
    2003: ["PODES 2003/Layout_podes_2003.xls"],
    2005: ["PODES 2005/Layout_Podes_SE_2005.xls"],
    2008: ["PODES 2008/Layout Podes 2008.xlsx"],
    2011: ["PODES 2011/Layout Podes 2011 Desa.xlsx", "PODES 2011/Layout_Podes_2011.xls"],
    2014: ["PODES 2014/Layout Data Podes 2014.xlsx"],
    2018: ["PODES 2018/Layout Podes 2018.xlsx"],
    2021: ["PODES 2021/Layout_PODES 2021_Desa_final.xlsx"],
    2024: ["PODES 2024/Layout_PODES2024_desa.xlsx"],
}


def norm_var(value: Any) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    text = str(value).strip()
    if text.endswith(".0") and re.fullmatch(r"\d+\.0", text):
        text = text[:-2]
    return text.lower()


def norm_label(value: Any) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    text = str(value).lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^0-9a-zA-Z ]+", "", text)
    text = re.sub(r"\b(jika|jk|ada|tdk|tidak|adakah|apakah|jumlah|jml)\b", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def clean_cell(value: Any) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def read_dta_inventory() -> tuple[pd.DataFrame, dict[int, set[str]]]:
    rows: list[dict[str, Any]] = []
    vars_by_wave: dict[int, set[str]] = defaultdict(set)

    for wave, rels in DTA_FILES.items():
        for rel in rels:
            path = PODES / rel
            _, meta = pyreadstat.read_dta(str(path), metadataonly=True)
            labels = meta.column_labels or [""] * len(meta.column_names)
            readstat_types = getattr(meta, "readstat_variable_types", {}) or {}
            storage_width = getattr(meta, "variable_storage_width", {}) or {}

            for pos, (name, label) in enumerate(zip(meta.column_names, labels), start=1):
                nv = norm_var(name)
                vars_by_wave[wave].add(nv)
                rows.append(
                    {
                        "wave": wave,
                        "source_kind": "dta_metadata",
                        "source_file": rel,
                        "sheet": "",
                        "position": pos,
                        "raw_name": name,
                        "raw_name_norm": nv,
                        "label": label or "",
                        "type": readstat_types.get(name, ""),
                        "width": storage_width.get(name, ""),
                        "in_raw_dta": True,
                        "in_layout": False,
                        "label_norm": norm_label(label),
                    }
                )
    return pd.DataFrame(rows), vars_by_wave


HEADER_CANDIDATES = {
    "var": [
        "nama var",
        "variabel",
        "kode variabel",
        "nama variabel",
        "variabel desa",
        "name",
    ],
    "label": [
        "keterangan",
        "deskripsi",
        "discription",
        "description",
        "label",
        "nama variabel",
    ],
    "type": ["tipe", "tipe data", "tipe variabel", "type"],
    "width": ["panjang variabel", "width", "range"],
}


def find_header(df: pd.DataFrame) -> tuple[int, dict[str, int]] | None:
    max_scan = min(len(df), 20)
    for i in range(max_scan):
        row = [clean_cell(x).lower().replace("\n", " ") for x in df.iloc[i].tolist()]
        mapping: dict[str, int] = {}
        for role, candidates in HEADER_CANDIDATES.items():
            for j, cell in enumerate(row):
                if cell in candidates:
                    mapping[role] = j
                    break
        if "var" in mapping:
            if "label" not in mapping:
                mapping["label"] = min(mapping["var"] + 1, len(row) - 1)
            return i, mapping
    return None


def parse_layout_table(df: pd.DataFrame, wave: int, rel: str, sheet: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    header = find_header(df)

    if header:
        header_row, mapping = header
        for idx in range(header_row + 1, len(df)):
            row = df.iloc[idx]
            raw_name = clean_cell(row.iloc[mapping["var"]])
            if not raw_name or raw_name.lower() in {"nan", "-2", "(2)", "variabel"}:
                continue
            if raw_name.lower().replace("\n", " ") in {"nama variabel", "kode variabel"}:
                continue
            # Skip serial numbers accidentally picked as variable names.
            if re.fullmatch(r"-?\d+(\.\d+)?", raw_name):
                continue
            label = clean_cell(row.iloc[mapping.get("label", mapping["var"])])
            typ = clean_cell(row.iloc[mapping["type"]]) if "type" in mapping else ""
            width = clean_cell(row.iloc[mapping["width"]]) if "width" in mapping else ""
            rows.append(
                {
                    "wave": wave,
                    "source_kind": "layout",
                    "source_file": rel,
                    "sheet": sheet,
                    "position": idx + 1,
                    "raw_name": raw_name,
                    "raw_name_norm": norm_var(raw_name),
                    "label": label,
                    "type": typ,
                    "width": width,
                    "in_raw_dta": False,
                    "in_layout": True,
                    "label_norm": norm_label(label),
                }
            )
        if len(rows) > 10 and pd.Series([r["raw_name_norm"] for r in rows]).nunique() > 3:
            return rows

    # Some 2014 layout pages are PDF-like text dumped into the first column.
    for idx in range(len(df)):
        line = " ".join(clean_cell(x) for x in df.iloc[idx].tolist()[:6] if clean_cell(x))
        m = re.match(r"^\s*\d+\.\s+([A-Za-z_][A-Za-z0-9_]*)\s+(.+)$", line)
        if not m:
            continue
        raw_name, tail = m.groups()
        tail = re.sub(r"^(string|numeric|character|double|float|byte|long|int)\s+", "", tail, flags=re.I)
        rows.append(
            {
                "wave": wave,
                "source_kind": "layout",
                "source_file": rel,
                "sheet": sheet,
                "position": idx + 1,
                "raw_name": raw_name,
                "raw_name_norm": norm_var(raw_name),
                "label": tail.strip(),
                "type": "",
                "width": "",
                "in_raw_dta": False,
                "in_layout": True,
                "label_norm": norm_label(tail),
            }
        )
    return rows


def read_layout_inventory() -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    issues: list[dict[str, Any]] = []

    for wave, rels in LAYOUT_FILES.items():
        for rel in rels:
            path = PODES / rel
            if not path.exists() or path.name.startswith("~$"):
                continue
            try:
                xl = pd.ExcelFile(path)
                for sheet in xl.sheet_names:
                    df = xl.parse(sheet, header=None, dtype=object)
                    parsed = parse_layout_table(df, wave, rel, sheet)
                    rows.extend(parsed)
                    if not parsed:
                        issues.append(
                            {
                                "issue_type": "layout_parse_empty",
                                "wave": wave,
                                "source_file": rel,
                                "sheet": sheet,
                                "detail": "No variable rows parsed from this sheet.",
                            }
                        )
            except Exception as exc:
                issues.append(
                    {
                        "issue_type": "layout_parse_error",
                        "wave": wave,
                        "source_file": rel,
                        "sheet": "",
                        "detail": f"{type(exc).__name__}: {exc}",
                    }
                )
    return pd.DataFrame(rows), issues


def merge_raw_inventory(dta_df: pd.DataFrame, layout_df: pd.DataFrame) -> pd.DataFrame:
    if layout_df.empty:
        return dta_df.copy()

    # Prefer layout labels where available, but keep DTA-only variables too.
    dta_keyed = dta_df.copy()
    layout_keyed = layout_df.copy()
    layout_best = (
        layout_keyed.sort_values(["wave", "raw_name_norm", "source_file", "sheet", "position"])
        .drop_duplicates(["wave", "raw_name_norm"], keep="first")
        .rename(
            columns={
                "label": "layout_label",
                "type": "layout_type",
                "width": "layout_width",
                "source_file": "layout_source_file",
                "sheet": "layout_sheet",
            }
        )
    )

    dta_best = (
        dta_keyed.sort_values(["wave", "raw_name_norm", "source_file", "position"])
        .drop_duplicates(["wave", "raw_name_norm"], keep="first")
        .rename(
            columns={
                "label": "dta_label",
                "type": "dta_type",
                "width": "dta_width",
                "source_file": "dta_source_file",
            }
        )
    )

    merged = pd.merge(
        dta_best[
            [
                "wave",
                "raw_name_norm",
                "raw_name",
                "dta_label",
                "dta_type",
                "dta_width",
                "dta_source_file",
                "in_raw_dta",
            ]
        ],
        layout_best[
            [
                "wave",
                "raw_name_norm",
                "layout_label",
                "layout_type",
                "layout_width",
                "layout_source_file",
                "layout_sheet",
                "in_layout",
            ]
        ],
        on=["wave", "raw_name_norm"],
        how="outer",
    )
    merged["raw_name"] = merged["raw_name"].fillna(merged["raw_name_norm"])
    merged["label"] = merged["layout_label"].fillna("").where(
        merged["layout_label"].fillna("") != "", merged["dta_label"].fillna("")
    )
    merged["type"] = merged["layout_type"].fillna("").where(
        merged["layout_type"].fillna("") != "", merged["dta_type"].fillna("")
    )
    merged["width"] = merged["layout_width"].fillna("").where(
        merged["layout_width"].fillna("") != "", merged["dta_width"].fillna("")
    )
    merged["in_raw_dta"] = merged["in_raw_dta"].fillna(False)
    merged["in_layout"] = merged["in_layout"].fillna(False)
    merged["label_norm"] = merged["label"].map(norm_label)

    cols = [
        "wave",
        "raw_name",
        "raw_name_norm",
        "label",
        "type",
        "width",
        "in_raw_dta",
        "in_layout",
        "dta_source_file",
        "layout_source_file",
        "layout_sheet",
        "label_norm",
    ]
    return merged[cols].sort_values(["wave", "raw_name_norm"]).reset_index(drop=True)


def source_json(source_by_wave: dict[int, list[str]]) -> str:
    return json.dumps({str(k): v for k, v in source_by_wave.items()}, ensure_ascii=False, sort_keys=True)


def concept(
    name: str,
    label: str,
    domain: str,
    source_type: str,
    rule: str,
    source_by_wave: dict[int, list[str]],
    recommended: str = "yes",
    notes: str = "",
) -> dict[str, Any]:
    return {
        "harmonized_name": name,
        "concept_label": label,
        "paper1_domain": domain,
        "source_type": source_type,
        "generation_rule": rule,
        "source_by_wave": source_by_wave,
        "recommended_for_analysis": recommended,
        "notes": notes,
    }


def curated_concepts() -> list[dict[str, Any]]:
    return [
        concept(
            "conflict_intergroup",
            "Any communal/mass conflict in the prior reporting window",
            "conflict",
            "generated",
            "Wave-specific gate or max over comparable conflict type counts; see clean_podes_0024.do.",
            {
                2003: ["v1703"],
                2005: ["r1202a"],
                2008: ["r1201a", "r1201ba_", "r1201bb_", "r1201bf_"],
                2011: ["r1301a", "r1301b1*", "r1301b2*", "r1301b6*"],
                2014: ["r1301a", "r1301b1*", "r1301b2*", "r1301b6*"],
                2018: ["r1301a", "r1301b1*", "r1301b2*", "r1301b6*"],
                2021: ["r1301a", "r1301b1k2", "r1301b2k2", "r1301b6k2"],
                2024: ["r1301a", "r1301b1k2", "r1301b2k2", "r1301b6k2"],
            },
        ),
        concept(
            "conflict_any",
            "Union of all available conflict subtypes",
            "conflict",
            "generated",
            "max(conflict_intergroup, conflict_warga, conflict_desa, conflict_suku); missing if conflict_intergroup missing.",
            {
                y: ["conflict_intergroup", "conflict_warga", "conflict_desa", "conflict_suku"]
                for y in WAVES
            },
            notes="Generated after harmonising subtype variables; components trace back to conflict questionnaire blocks.",
        ),
        concept(
            "conflict_warga",
            "Conflict among residents/community groups",
            "conflict",
            "generated",
            "Indicator from resident/community conflict subtype or count > 0.",
            {
                2003: ["v1703", "v1704a"],
                2005: ["r1202a", "r1203a"],
                2008: ["r1201ba_"],
                2011: ["r1301b1*"],
                2014: ["r1301b1*"],
                2018: ["r1301b1*"],
                2021: ["r1301b1k2"],
                2024: ["r1301b1k2"],
            },
        ),
        concept(
            "conflict_desa",
            "Conflict between villages/kelurahan",
            "conflict",
            "generated",
            "Indicator from between-village conflict subtype or count > 0.",
            {
                2003: [],
                2005: [],
                2008: ["r1201bb_"],
                2011: ["r1301b2*"],
                2014: ["r1301b2*"],
                2018: ["r1301b2*"],
                2021: ["r1301b2k2"],
                2024: ["r1301b2k2"],
            },
            recommended="partial",
            notes="Not available in 2003/2005 as a distinct subtype.",
        ),
        concept(
            "conflict_suku",
            "Conflict between ethnic groups",
            "conflict",
            "generated",
            "Indicator from ethnic conflict subtype or count > 0.",
            {
                2003: ["v1703", "v1704a"],
                2005: ["r1202a", "r1203a"],
                2008: ["r1201bf_"],
                2011: ["r1301b6*"],
                2014: ["r1301b6*"],
                2018: ["r1301b6*"],
                2021: ["r1301b6k2"],
                2024: ["r1301b6k2"],
            },
        ),
        concept(
            "pop",
            "Total village population",
            "demography",
            "generated",
            "Male population + female population, or raw total when questionnaire already supplies total.",
            {
                2003: ["v402a", "v402b"],
                2005: ["r401a", "r401b"],
                2008: ["r401a", "r401b"],
                2011: ["r401a", "r401b"],
                2014: ["r401a", "r401b"],
                2018: ["r401a", "r401b"],
                2021: ["r401a", "r401b"],
                2024: ["r201"],
            },
        ),
        concept(
            "n_hh",
            "Number of households/families",
            "demography",
            "renamed",
            "Direct rename from household/family count item.",
            {
                2003: ["v402c"],
                2005: ["r401c"],
                2008: ["r401c"],
                2011: ["r401c"],
                2014: ["r401c"],
                2018: ["r401c"],
                2021: ["r401c"],
                2024: ["r202"],
            },
        ),
        concept(
            "n_puskesmas",
            "Number of puskesmas/pustu/polyclinic-style public health centers",
            "health",
            "generated",
            "Sum comparable puskesmas components available in each wave.",
            {
                2003: ["v701d2", "v701e2"],
                2005: ["r603dk2", "r603ek2"],
                2008: ["r601dk2", "r601ek2"],
                2011: ["r701dk2", "r701ek2"],
                2014: ["r701d_k2", "r701e_k2", "r701f_k2"],
                2018: ["r701dk2", "r701ek2", "r701fk2"],
                2021: ["r701dk2", "r701ek2", "r701fk2"],
                2024: ["r701a", "r701b"],
            },
            notes="Labels and component boundaries should be manually reviewed before adding new health outcomes beyond current pipeline.",
        ),
        concept(
            "n_heal_cntr",
            "Number of health centers including puskesmas and polyclinic",
            "health",
            "generated",
            "n_puskesmas + n_poliklinik.",
            {
                2003: ["v701c2", "v701d2", "v701e2"],
                2005: ["r603ck2", "r603dk2", "r603ek2"],
                2008: ["r601ck2", "r601dk2", "r601ek2"],
                2011: ["r701ck2", "r701dk2", "r701ek2"],
                2014: ["r701c_k2", "r701d_k2", "r701e_k2", "r701f_k2"],
                2018: ["r701ck2", "r701dk2", "r701ek2", "r701fk2"],
                2021: ["r701ck2", "r701dk2", "r701ek2", "r701fk2"],
                2024: ["r701a", "r701b"],
            },
            recommended="review",
        ),
        concept(
            "heal_cntr_avail",
            "Any health center available",
            "health",
            "generated",
            "pusk_avail | poly_avail, where components are derived from counts > 0.",
            {
                y: ["n_puskesmas", "n_poliklinik"]
                for y in WAVES
            },
            recommended="review",
        ),
        concept(
            "n_schl_sec",
            "Number of junior + senior secondary schools",
            "education",
            "generated",
            "n_schl_jrsec + n_schl_srsec, including public and private components where separated.",
            {
                2003: ["v601c2", "v601c3", "v601d2", "v601d3"],
                2005: ["r605ck2", "r605ck3", "r605ck4", "r605ck5", "r605dk2", "r605dk3", "r605dk4", "r605dk5"],
                2008: ["r704ck2", "r704ck3", "r704ck4", "r704ck5", "r704dk2", "r704dk3", "r704dk4", "r704dk5"],
                2011: ["r803ck2", "r803ck3", "r803ck4", "r803ck5", "r803dk2", "r803dk3", "r803dk4", "r803dk5"],
                2014: ["r801c2", "r801c3", "r801d2", "r801d3"],
                2018: ["r801c2", "r801c3", "r801d2", "r801d3"],
                2021: ["r802a", "r802b"],
                2024: ["r802a", "r802b"],
            },
        ),
        concept(
            "n_schl_prm",
            "Number of primary schools",
            "education",
            "generated",
            "Sum public and private primary school counts where separated.",
            {
                2003: ["v601b2", "v601b3"],
                2005: ["r605bk2", "r605bk3", "r605bk4", "r605bk5"],
                2008: ["r704bk2", "r704bk3", "r704bk4", "r704bk5"],
                2011: ["r803bk2", "r803bk3", "r803bk4", "r803bk5"],
                2014: ["r801b2", "r801b3"],
                2018: ["r801b2", "r801b3"],
                2021: ["r801"],
                2024: ["r801"],
            },
            recommended="review",
        ),
        concept(
            "rd_asph",
            "Main road surface is asphalt/paved",
            "infrastructure",
            "generated",
            "Indicator equal to 1 when main road surface category is asphalt/paved.",
            {
                2003: ["v1001b1"],
                2005: ["r901b1"],
                2008: ["r901b1"],
                2011: ["r1001b1"],
                2014: ["r1001b1"],
                2018: ["r1001b1"],
                2021: ["r1001b1"],
                2024: ["r901a"],
            },
        ),
        concept(
            "rd_pass",
            "Main road passable by four-wheel vehicle year-round",
            "infrastructure",
            "generated",
            "Indicator from road passability item.",
            {
                2003: ["v1001b2"],
                2005: ["r901b2"],
                2008: ["r901b2"],
                2011: ["r1001b2"],
                2014: ["r1001b2"],
                2018: ["r1001b2"],
                2021: ["r1001b2"],
                2024: ["r901b"],
            },
            recommended="review",
        ),
        concept(
            "any_hh_elec",
            "Any household uses electricity",
            "infrastructure",
            "generated",
            "(n_hh_elec_pln > 0) | (n_hh_elec_nonpln > 0), or direct electricity-use gate when present.",
            {
                2003: ["v501a", "v501b1", "v501b2"],
                2005: ["r501a", "r501b1", "r501b2"],
                2008: ["r501a", "r501b1", "r501b2"],
                2011: ["r501a", "r501b"],
                2014: ["r501a1", "r501a2"],
                2018: ["r501a1", "r501a2"],
                2021: ["r501a1", "r501a2"],
                2024: ["r501a1", "r501a2"],
            },
        ),
        concept(
            "share_hh_elec",
            "Share of households using electricity",
            "infrastructure",
            "generated",
            "(n_hh_elec_pln + n_hh_elec_nonpln) / n_hh.",
            {
                2003: ["v501b1", "v501b2", "v402c"],
                2005: ["r501b1", "r501b2", "r401c"],
                2008: ["r501b1", "r501b2", "r401c"],
                2011: ["r501b", "r401c"],
                2014: ["r501a1", "r501a2", "r401c"],
                2018: ["r501a1", "r501a2", "r401c"],
                2021: ["r501a1", "r501a2", "r401c"],
                2024: ["r501a1", "r501a2", "r202"],
            },
        ),
        concept(
            "internet",
            "Internet facility/access indicator",
            "communications",
            "generated",
            "Indicator from internet cafe/access/facility item, using the closest comparable item in each wave.",
            {
                2003: ["v1104"],
                2005: ["r907"],
                2008: ["r906"],
                2011: ["r1009"],
                2014: ["r1007b", "r1007a"],
                2018: ["r1004"],
                2021: ["r1004"],
                2024: ["r1004"],
            },
            recommended="review",
            notes="Concept changes from internet cafe/facility to broader access in later waves; audit before causal use.",
        ),
        concept(
            "mblphn",
            "Mobile phone signal/reception available",
            "communications",
            "generated",
            "Indicator from mobile-phone signal category item.",
            {
                2003: [],
                2005: ["r911"],
                2008: ["r910"],
                2011: ["r1007b"],
                2014: ["r1005b"],
                2018: ["r1005c"],
                2021: ["r1005c"],
                2024: ["r1005c"],
            },
            recommended="partial",
            notes="Not available in current 2003 harmonisation; consistent for base 2005.",
        ),
        concept(
            "police",
            "Police station/post exists",
            "state_capacity",
            "generated",
            "Indicator equal to 1 if police facility item reports presence.",
            {
                2003: ["v1708b2"],
                2005: ["r1204a"],
                2008: ["r1204a"],
                2011: ["r1204a"],
                2014: ["r1204a"],
                2018: ["r1204a"],
                2021: ["r1306a"],
                2024: ["r1306a"],
            },
            recommended="review",
        ),
        concept(
            "dist_district_cap",
            "Distance to district capital",
            "access",
            "renamed",
            "Direct comparable distance item after cleaning invalid special codes.",
            {
                2003: ["v314"],
                2005: ["r307a"],
                2008: ["r304a"],
                2011: ["r304a"],
                2014: ["r304a"],
                2018: ["r304a"],
                2021: ["r304a"],
                2024: ["r304a"],
            },
            recommended="review",
        ),
    ]


def var_exists(pattern: str, vars_for_wave: set[str]) -> bool:
    p = norm_var(pattern)
    if not p:
        return False
    if p in vars_for_wave:
        return True
    if "*" in p:
        regex = "^" + re.escape(p).replace("\\*", ".*") + "$"
        return any(re.match(regex, v) for v in vars_for_wave)
    return False


def status_for(source_by_wave: dict[int, list[str]], waves: list[int], vars_by_wave: dict[int, set[str]]) -> str:
    missing_waves = []
    partial_waves = []
    for wave in waves:
        sources = source_by_wave.get(wave, [])
        if not sources:
            missing_waves.append(wave)
            continue
        present = [var_exists(src, vars_by_wave[wave]) for src in sources if not src.startswith("conflict_")]
        # Generated components such as conflict_intergroup are checked by concept rows elsewhere.
        if present and not all(present):
            partial_waves.append(wave)
    if missing_waves:
        return "partial" if len(missing_waves) < len(waves) else "not_available"
    if partial_waves:
        return "needs_manual_review"
    return "strict_consistent"


def source_validation(source_by_wave: dict[int, list[str]], vars_by_wave: dict[int, set[str]]) -> tuple[str, str]:
    missing: list[str] = []
    checked = 0
    for wave, sources in source_by_wave.items():
        for src in sources:
            # These are generated intermediate names documented elsewhere in the same workbook.
            if src.startswith("conflict_") or src in {"n_puskesmas", "n_poliklinik"}:
                continue
            checked += 1
            if not var_exists(src, vars_by_wave[wave]):
                missing.append(f"{wave}:{src}")
    if missing:
        return "needs_manual_review", "; ".join(missing)
    if checked == 0:
        return "not_checked_intermediate_components", ""
    return "all_listed_raw_sources_found", ""


def slugify(text: str, max_len: int = 60) -> str:
    text = norm_label(text)
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    return text[:max_len].strip("_") or "unnamed"


def transform_kind(label: str, raw_names: list[str]) -> tuple[str, str, str] | None:
    """Infer a conservative generated-variable transform from label/code text."""
    t = (" ".join(raw_names) + " " + label).lower()
    if not label.strip():
        return None
    if any(k in t for k in ["nama ", "kode ", "nomor ", "id ", "identitas"]):
        return None
    if any(k in t for k in ["jumlah", "jml", "banyak", "berapa", "count", "#"]):
        return (
            "count",
            "Clean special missing codes where documented; keep as count/stock variable.",
            "review_auto_count",
        )
    if any(k in t for k in ["adakah", "ada/tidak", "ada tdk", "keberadaan", "pernah", "tersedia"]):
        return (
            "any",
            "Generate binary indicator from yes/no item, usually ==1 for present/yes.",
            "review_auto_indicator",
        )
    if any(k in t for k in ["jarak", "distance"]):
        return (
            "distance",
            "Clean special missing codes where documented; keep as continuous distance.",
            "review_auto_distance",
        )
    if any(k in t for k in ["luas", "area"]):
        return (
            "area",
            "Clean special missing codes where documented; keep as area/size variable.",
            "review_auto_area",
        )
    if any(k in t for k in ["jenis", "sumber", "status", "tipe", "kategori", "klasifikasi"]):
        return (
            "categorical",
            "Keep categorical code and optionally expand to dummies after auditing category labels.",
            "review_auto_categorical",
        )
    if any(k in t for k in ["korban", "meninggal", "luka", "kerugian"]):
        return (
            "count",
            "Clean special missing codes where documented; keep as count/severity variable.",
            "review_auto_count",
        )
    return None


def auto_generated_concepts(raw: pd.DataFrame, vars_by_wave: dict[int, set[str]]) -> list[dict[str, Any]]:
    """Generate many traceable candidate variables from repeated labels/codes.

    These are deliberately marked review_auto_* because the workbook is an
    inventory, not a final econometric harmonisation decision.
    """
    rows: list[dict[str, Any]] = []
    seen_names: set[str] = set()

    # Candidate groups by normalized label: strongest signal that codes changed
    # but the questionnaire concept is similar.
    usable = raw[(raw["label_norm"] != "") & (raw["in_raw_dta"] | raw["in_layout"])].copy()
    for label_norm, grp in usable.groupby("label_norm"):
        waves = sorted(grp["wave"].unique().tolist())
        if len(waves) < 2:
            continue
        labels = [x for x in grp["label"].dropna().astype(str).tolist() if x]
        label = labels[0] if labels else label_norm
        by_wave = {
            wave: sorted(set(grp.loc[grp["wave"] == wave, "raw_name_norm"].dropna().tolist()))[:8]
            for wave in WAVES
        }
        raw_names = sorted(set(grp["raw_name_norm"].dropna().tolist()))
        kind = transform_kind(label, raw_names)
        if kind is None:
            continue
        prefix, rule, rec = kind
        name = f"auto_{prefix}_{slugify(label_norm)}"
        if name in seen_names:
            continue
        seen_names.add(name)
        rows.append(
            concept(
                name,
                label,
                infer_domain(label),
                "generated",
                f"Auto candidate: {rule}",
                by_wave,
                recommended=rec,
                notes=f"Auto-generated from repeated normalized label across {len(waves)} waves; manual review required.",
            )
        )

    # Candidate groups by exact code across waves. This catches DTA variables
    # with sparse labels and stable code names.
    for raw_name, grp in raw[raw["in_raw_dta"]].groupby("raw_name_norm"):
        waves = sorted(grp["wave"].unique().tolist())
        if len(waves) < 3:
            continue
        label = next((x for x in grp["label"].dropna().astype(str).tolist() if x), f"Raw variable {raw_name}")
        kind = transform_kind(label, [raw_name])
        if kind is None:
            continue
        prefix, rule, rec = kind
        src = {wave: [raw_name] if wave in waves else [] for wave in WAVES}
        name = f"auto_{prefix}_raw_{raw_name}"
        if name in seen_names:
            continue
        seen_names.add(name)
        rows.append(
            concept(
                name,
                label,
                infer_domain(raw_name + " " + label),
                "generated",
                f"Auto exact-code candidate: {rule}",
                src,
                recommended=rec,
                notes=f"Exact raw variable code appears in {len(waves)} waves; manual review required.",
            )
        )

    # Within-wave source variables can also generate useful wave-specific audit
    # features. Keep only variables with labels and generated transform signals.
    # They are not cross-wave consistent by themselves, but help ensure we do not
    # miss potentially useful questionnaire items.
    for _, row in raw[raw["in_raw_dta"]].iterrows():
        label = str(row["label"] or "")
        raw_name = str(row["raw_name_norm"] or "")
        kind = transform_kind(label, [raw_name])
        if kind is None:
            continue
        prefix, rule, rec = kind
        wave = int(row["wave"])
        src = {w: ([raw_name] if w == wave else []) for w in WAVES}
        name = f"auto_{prefix}_{wave}_{raw_name}"
        if name in seen_names:
            continue
        seen_names.add(name)
        rows.append(
            concept(
                name,
                label or f"Raw variable {raw_name}",
                infer_domain(raw_name + " " + label),
                "generated",
                f"Wave-specific generated audit candidate: {rule}",
                src,
                recommended=rec,
                notes="Wave-specific candidate; not cross-wave consistent unless matched to other rows.",
            )
        )

    return rows


def build_concept_crosswalk(raw: pd.DataFrame, vars_by_wave: dict[int, set[str]]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []

    for c in curated_concepts():
        src = c["source_by_wave"]
        base2003 = status_for(src, BASE2003, vars_by_wave)
        base2005 = status_for(src, BASE2005, vars_by_wave)
        if c["source_type"] == "generated" and base2003 == "strict_consistent":
            base2003 = "generated_consistent"
        if c["source_type"] == "generated" and base2005 == "strict_consistent":
            base2005 = "generated_consistent"
        validation, missing_sources = source_validation(src, vars_by_wave)
        rows.append(
            {
                "harmonized_name": c["harmonized_name"],
                "concept_label": c["concept_label"],
                "paper1_domain": c["paper1_domain"],
                "source_type": c["source_type"],
                "generation_rule": c["generation_rule"],
                "base2003_status": base2003,
                "base2005_status": base2005,
                "recommended_for_analysis": c["recommended_for_analysis"],
                "source_validation": validation,
                "missing_source_variables": missing_sources,
                "source_variables_by_wave": source_json(src),
                "notes": c["notes"],
                **{f"wave_{wave}": ", ".join(src.get(wave, [])) for wave in WAVES},
            }
        )

    # Exact-code concepts from the raw inventory; useful for "all variables" discovery.
    code_groups = raw[raw["in_raw_dta"]].groupby("raw_name_norm")
    for raw_name, grp in code_groups:
        waves = sorted(grp["wave"].unique().tolist())
        if len(waves) < 4 or any(r["harmonized_name"] == raw_name for r in rows):
            continue
        src = {wave: [raw_name] if wave in waves else [] for wave in WAVES}
        sample_label = next((x for x in grp["label"].dropna().astype(str).tolist() if x), "")
        b2003 = status_for(src, BASE2003, vars_by_wave)
        b2005 = status_for(src, BASE2005, vars_by_wave)
        rows.append(
            {
                "harmonized_name": f"raw_{raw_name}",
                "concept_label": sample_label or f"Raw variable {raw_name}",
                "paper1_domain": infer_domain(raw_name + " " + sample_label),
                "source_type": "raw",
                "generation_rule": "Exact raw variable code appears across multiple waves; no transformation applied.",
                "base2003_status": b2003,
                "base2005_status": b2005,
                "recommended_for_analysis": "review",
                "source_validation": "all_listed_raw_sources_found",
                "missing_source_variables": "",
                "source_variables_by_wave": source_json(src),
                "notes": "Auto-detected exact-code candidate; verify questionnaire meaning before use.",
                **{f"wave_{wave}": ", ".join(src.get(wave, [])) for wave in WAVES},
            }
        )

    # Label groups catch concepts where code changes but label is stable enough.
    label_groups = raw[(raw["label_norm"] != "") & (raw["in_layout"] | raw["in_raw_dta"])].groupby("label_norm")
    for label_norm, grp in label_groups:
        waves = sorted(grp["wave"].unique().tolist())
        if len(waves) < 5:
            continue
        by_wave = {
            wave: sorted(set(grp.loc[grp["wave"] == wave, "raw_name_norm"].dropna().tolist()))[:6]
            for wave in WAVES
        }
        label = next((x for x in grp["label"].dropna().astype(str).tolist() if x), label_norm)
        name = "label_" + re.sub(r"[^a-z0-9]+", "_", label_norm)[:50].strip("_")
        if any(r["harmonized_name"] == name for r in rows):
            continue
        b2003 = status_for(by_wave, BASE2003, vars_by_wave)
        b2005 = status_for(by_wave, BASE2005, vars_by_wave)
        rows.append(
            {
                "harmonized_name": name,
                "concept_label": label,
                "paper1_domain": infer_domain(label),
                "source_type": "renamed",
                "generation_rule": "Auto-detected by normalized label similarity across waves; no transformation specified.",
                "base2003_status": b2003,
                "base2005_status": b2005,
                "recommended_for_analysis": "review",
                "source_validation": "all_listed_raw_sources_found",
                "missing_source_variables": "",
                "source_variables_by_wave": source_json(by_wave),
                "notes": "Auto label-group candidate; manual review required before analysis.",
                **{f"wave_{wave}": ", ".join(by_wave.get(wave, [])) for wave in WAVES},
            }
        )

    existing = {r["harmonized_name"] for r in rows}
    for c in auto_generated_concepts(raw, vars_by_wave):
        if c["harmonized_name"] in existing:
            continue
        existing.add(c["harmonized_name"])
        src = c["source_by_wave"]
        base2003 = status_for(src, BASE2003, vars_by_wave)
        base2005 = status_for(src, BASE2005, vars_by_wave)
        if base2003 == "strict_consistent":
            base2003 = "generated_consistent"
        if base2005 == "strict_consistent":
            base2005 = "generated_consistent"
        validation, missing_sources = source_validation(src, vars_by_wave)
        rows.append(
            {
                "harmonized_name": c["harmonized_name"],
                "concept_label": c["concept_label"],
                "paper1_domain": c["paper1_domain"],
                "source_type": c["source_type"],
                "generation_rule": c["generation_rule"],
                "base2003_status": base2003,
                "base2005_status": base2005,
                "recommended_for_analysis": c["recommended_for_analysis"],
                "source_validation": validation,
                "missing_source_variables": missing_sources,
                "source_variables_by_wave": source_json(src),
                "notes": c["notes"],
                **{f"wave_{wave}": ", ".join(src.get(wave, [])) for wave in WAVES},
            }
        )

    return pd.DataFrame(rows).sort_values(
        ["paper1_domain", "source_type", "harmonized_name"]
    ).reset_index(drop=True)


def infer_domain(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ["konflik", "perkelahian", "conflict"]):
        return "conflict"
    if any(k in t for k in ["penduduk", "household", "keluarga", "rumah tangga", "population"]):
        return "demography"
    if any(k in t for k in ["sekolah", "school", "pendidikan"]):
        return "education"
    if any(k in t for k in ["puskesmas", "kesehatan", "health", "rumah sakit"]):
        return "health"
    if any(k in t for k in ["jalan", "listrik", "road", "electric"]):
        return "infrastructure"
    if any(k in t for k in ["internet", "telepon", "sinyal", "phone"]):
        return "communications"
    if any(k in t for k in ["polisi", "police"]):
        return "state_capacity"
    if any(k in t for k in ["jarak", "distance"]):
        return "access"
    return "other"


def build_summary(raw: pd.DataFrame, concepts: pd.DataFrame, layout_issues: list[dict[str, Any]]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for wave in WAVES:
        rows.append(
            {
                "metric": f"raw_variables_wave_{wave}",
                "value": int(raw.loc[(raw["wave"] == wave) & (raw["in_raw_dta"]), "raw_name_norm"].nunique()),
                "notes": "Unique raw variable names in .dta metadata.",
            }
        )
        rows.append(
            {
                "metric": f"layout_variables_wave_{wave}",
                "value": int(raw.loc[(raw["wave"] == wave) & (raw["in_layout"]), "raw_name_norm"].nunique()),
                "notes": "Unique variables parsed from layout workbooks.",
            }
        )
    rows.extend(
        [
            {
                "metric": "concept_rows_total",
                "value": len(concepts),
                "notes": "Curated Paper 1 concepts plus auto-detected raw/label groups.",
            },
            {
                "metric": "base2003_consistent_or_generated",
                "value": int(concepts["base2003_status"].isin(["strict_consistent", "generated_consistent"]).sum()),
                "notes": "Concepts available for all 8 waves.",
            },
            {
                "metric": "base2005_consistent_or_generated",
                "value": int(concepts["base2005_status"].isin(["strict_consistent", "generated_consistent"]).sum()),
                "notes": "Concepts available for 2005-2024 waves.",
            },
            {
                "metric": "generated_variables",
                "value": int((concepts["source_type"] == "generated").sum()),
                "notes": "Generated variables with explicit component/rule documentation.",
            },
            {
                "metric": "layout_parse_issues",
                "value": len(layout_issues),
                "notes": "Non-fatal parse issues listed in Issues sheet.",
            },
        ]
    )
    return pd.DataFrame(rows)


def issues_df(layout_issues: list[dict[str, Any]], concepts: pd.DataFrame) -> pd.DataFrame:
    rows = list(layout_issues)
    problematic = concepts[
        concepts["base2003_status"].isin(["partial", "needs_manual_review", "not_available"])
        | concepts["base2005_status"].isin(["partial", "needs_manual_review", "not_available"])
    ]
    for _, row in problematic.iterrows():
        rows.append(
            {
                "issue_type": "concept_coverage",
                "wave": "",
                "source_file": "",
                "sheet": "",
                "detail": (
                    f"{row['harmonized_name']}: base2003={row['base2003_status']}; "
                    f"base2005={row['base2005_status']}; notes={row['notes']}"
                ),
            }
        )
    return pd.DataFrame(rows)


def source_files_df() -> pd.DataFrame:
    rows = []
    for wave in WAVES:
        for rel in DTA_FILES[wave]:
            rows.append({"wave": wave, "source_type": "raw_dta", "source_file": rel})
        for rel in LAYOUT_FILES[wave]:
            rows.append({"wave": wave, "source_type": "layout", "source_file": rel})
    return pd.DataFrame(rows)


SOCIAL_CAPITAL_PATTERNS = [
    (
        "collective_action",
        "high",
        r"gotong|royong|swadaya|inisiatif warga|pemberdayaan masyarakat",
        "Direct proxy for collective action / civic cooperation.",
    ),
    (
        "civic_association",
        "high",
        r"karang taruna|pkk|pramuka|majelis|taklim|pengajian|kebaktian|organisasi|institusi sosial|kegiatan kemasyarakatan",
        "Direct proxy for civic associations and associational life.",
    ),
    (
        "local_governance_participation",
        "high",
        r"badan permusyawaratan|lembaga musyawarah|musyawarah desa|musyawarah kelurahan|lkmd|lpmd|bpd",
        "Proxy for participatory local governance and village deliberation.",
    ),
    (
        "collective_security",
        "high",
        r"pos keamanan|pos kamling|poskamling|hansip|linmas|siskamling|regu keamanan|keamanan lingkungan|ronda|memeriksa orang asing",
        "Proxy for collective monitoring / informal community enforcement.",
    ),
    (
        "economic_association",
        "medium",
        r"koperasi|kud|kelompok tani|kelompok usaha|kube|bum desa|badan usaha milik desa|kelompok pertokoan|simpan pinjam|bmt|ldkp",
        "Proxy for economic networks and cooperative organization.",
    ),
    (
        "religious_community",
        "medium",
        r"masjid|mushola|gereja|pura|vihara|klenteng|tempat ibadah|pondok pesantren|agama|kepercayaan",
        "Proxy for religious/community meeting infrastructure; also captures composition.",
    ),
    (
        "conflict_resolution",
        "medium",
        r"diselesaikan secara damai|didamaikan|penyelesaian perkelahian|penengah|upaya penyelesaian",
        "Proxy for dispute-resolution capacity; only observed conditional on conflict.",
    ),
    (
        "negative_social_cohesion",
        "caution",
        r"konflik|perkelahian|kejahatan|pencurian|narkoba|kriminal|korban|kerusuhan|penganiayaan",
        "Negative proxy for social cohesion / social order; avoid using conflict outcomes as controls in main conflict regressions.",
    ),
    (
        "political_organization",
        "caution",
        r"partai|politik|pemilu|kepengurusan partai",
        "Proxy for political organization; may capture polarization or electoral competition rather than social capital.",
    ),
    (
        "social_services_network",
        "low",
        r"posyandu|panti asuhan|panti wreda|panti jompo|panti cacat|stunting",
        "Proxy for social service networks; weaker as pure social capital.",
    ),
    (
        "ethnic_religious_diversity",
        "caution",
        r"suku|etnis|mayoritas agama|agama/kepercayaan|kelompok kepercayaan",
        "Better interpreted as diversity/composition control, not social capital itself.",
    ),
]


def classify_social_capital(text: str) -> tuple[str, str, str] | None:
    t = text.lower()
    for dimension, priority, pattern, rationale in SOCIAL_CAPITAL_PATTERNS:
        if re.search(pattern, t):
            return dimension, priority, rationale
    return None


def suggested_social_transform(label: str, raw_name: str) -> str:
    kind = transform_kind(label, [raw_name])
    if kind is None:
        return "review raw/categorical coding before constructing proxy"
    prefix, rule, _ = kind
    if prefix == "any":
        return "binary indicator: 1 if present/yes"
    if prefix == "count":
        return "count variable; optionally convert to any/count per 1,000 population"
    if prefix == "distance":
        return "distance/access variable; lower distance can proxy easier access to institution"
    if prefix == "categorical":
        return "categorical item; create dummies only after auditing categories"
    if prefix == "area":
        return "area/scale variable; weak social-capital proxy unless tied to shared/community asset"
    return rule


def social_capital_candidates_df(raw: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    seen: set[tuple[int, str]] = set()
    for _, r in raw.iterrows():
        wave = int(r["wave"])
        raw_name = str(r["raw_name_norm"] or "")
        label = str(r["label"] or "")
        text = f"{raw_name} {label}"
        cls = classify_social_capital(text)
        if cls is None or (wave, raw_name) in seen:
            continue
        seen.add((wave, raw_name))
        dimension, priority, rationale = cls
        rows.append(
            {
                "priority": priority,
                "social_capital_dimension": dimension,
                "wave": wave,
                "raw_variable": raw_name,
                "label": label,
                "suggested_transform": suggested_social_transform(label, raw_name),
                "rationale": rationale,
                "main_use": social_capital_use(dimension),
                "source_trace": (
                    str(r.get("layout_source_file") or "")
                    if bool(r.get("in_layout"))
                    else str(r.get("dta_source_file") or "")
                ),
                "in_raw_dta": bool(r.get("in_raw_dta")),
                "in_layout": bool(r.get("in_layout")),
            }
        )
    if not rows:
        return pd.DataFrame()
    priority_order = {"high": 1, "medium": 2, "low": 3, "caution": 4}
    df = pd.DataFrame(rows)
    df["_priority_order"] = df["priority"].map(priority_order).fillna(9)
    return (
        df.sort_values(["_priority_order", "social_capital_dimension", "wave", "raw_variable"])
        .drop(columns=["_priority_order"])
        .reset_index(drop=True)
    )


def social_capital_use(dimension: str) -> str:
    if dimension in {
        "collective_action",
        "civic_association",
        "local_governance_participation",
        "collective_security",
    }:
        return "best candidate for social-capital proxy"
    if dimension in {"economic_association", "religious_community", "conflict_resolution"}:
        return "usable proxy with interpretation caveat"
    if dimension in {"negative_social_cohesion", "political_organization", "ethnic_religious_diversity"}:
        return "use as robustness/control or negative proxy, not primary social capital"
    return "weak/secondary proxy"


def sc_source_json(src: dict[int, list[str]]) -> str:
    return source_json(src)


def social_capital_generated_variables_df(vars_by_wave: dict[int, set[str]]) -> pd.DataFrame:
    """Recommended harmonized social-capital variables to generate from PODES."""
    specs = [
        {
            "generated_name": "sc_gotong_royong",
            "component": "collective_action",
            "priority": "primary",
            "definition": "Indicator/score for village-level gotong royong or tradition of mutual help.",
            "formula": "Use the wave-specific gotong royong item; code higher social capital when present/strong/frequent. For categorical items, create binary high/strong after auditing value labels.",
            "source_by_wave": {
                2003: ["b8r802b2"],
                2005: ["r707"],
                2008: ["r515a3"],
                2011: ["603a3"],
                2014: [],
                2018: [],
                2021: ["r808a", "r808b"],
                2024: ["r808a", "r808b"],
            },
            "notes": "Best substantive proxy, but not available in 2014/2018 based on current inventory.",
        },
        {
            "generated_name": "sc_civic_assoc",
            "component": "civic_association",
            "priority": "primary",
            "definition": "Associational life: youth/women/religious/community organizations.",
            "formula": "Sum standardized indicators/counts for civic associations; also keep binary any_civic_assoc = (sum > 0).",
            "source_by_wave": {
                2003: ["b8r802a1", "b8r802a2", "b8r802a3", "b8r802a4", "b9r908"],
                2005: ["r704b1k2", "r704b3k2"],
                2008: ["r7041_2", "r7042_2", "r7044_2"],
                2011: ["804ak2", "804bk2", "804dk2", "804ek2", "804fk2", "804gk2"],
                2014: [],
                2018: [],
                2021: ["r809a", "r809b"],
                2024: ["r809a", "r809b"],
            },
            "notes": "Good proxy, but concept changes from presence in early waves to counts/types in later waves.",
        },
        {
            "generated_name": "sc_collective_security",
            "component": "collective_security",
            "priority": "primary",
            "definition": "Community-led informal monitoring/enforcement: poskamling, regu keamanan, hansip/linmas, citizen initiative.",
            "formula": "Sum indicators for community security efforts plus scaled hansip/linmas counts; keep subcomponents separately.",
            "source_by_wave": {
                2003: ["b17r1707a", "b17r1707b", "b17r1707c", "b17r1708a2", "b17r1709"],
                2005: ["r1206a", "r1206b", "r1206c", "r1207ak2", "r1208"],
                2008: ["r1206a", "r1206b", "r1206c", "r1207a", "r1208a"],
                2011: [],
                2014: [],
                2018: [],
                2021: ["r1304a", "r1304b", "r1304c", "r1304e", "r1305"],
                2024: ["r1304a", "r1304b", "r1304c", "r1304e", "r1305"],
            },
            "notes": "Strong proxy for informal collective action; may respond to crime/conflict, so prefer lagged values.",
        },
        {
            "generated_name": "sc_local_governance",
            "component": "local_governance_participation",
            "priority": "secondary",
            "definition": "Participatory village governance: LPMD/LKMD/BPD and musyawarah desa.",
            "formula": "Indicator/count for local deliberative institutions and musyawarah activity.",
            "source_by_wave": {
                2003: ["b3r305"],
                2005: ["r1301ck2", "r1301dk2"],
                2008: [],
                2011: [],
                2014: [],
                2018: [],
                2021: ["r1603a", "r1603c"],
                2024: ["r1603a", "r1603c"],
            },
            "notes": "Good conceptually but sparse across waves; use in partial-wave analysis or as robustness.",
        },
        {
            "generated_name": "sc_economic_assoc",
            "component": "economic_association",
            "priority": "secondary",
            "definition": "Economic networks: cooperatives, KUD, farmer groups, KUBE, BUMDes-related facilities.",
            "formula": "Sum counts/indicators for cooperatives and producer/economic groups; optionally standardize by population.",
            "source_by_wave": {
                2003: ["b15r1516a", "b15r1516b", "b8r802c2"],
                2005: ["r1121", "r1121a", "r1121b", "r1121c", "r1121d"],
                2008: ["r1112", "r1112a", "r1112b", "r1112c", "r1112d"],
                2011: ["1701a", "1701b1", "1701b2", "1701b3", "1701b4", "1701b5", "1701b6", "1701b7"],
                2014: [],
                2018: [],
                2021: ["r1206a2", "r1206a3", "r1206a4", "r1208d", "r809d"],
                2024: ["r1206a1", "r1206a2", "r1206a3", "r1206a4", "r1207d", "r809d"],
            },
            "notes": "More economic organization than trust; useful mechanism/control candidate.",
        },
        {
            "generated_name": "sc_religious_infra",
            "component": "religious_community",
            "priority": "secondary",
            "definition": "Religious/community meeting infrastructure.",
            "formula": "Sum places of worship and/or religious association indicators; optionally per 1,000 population.",
            "source_by_wave": {
                2003: ["b8r801a", "b8r801c", "b8r801d", "b8r801e", "b8r801f", "b8r801g", "b8r802a4"],
                2005: ["r702a", "r702b", "r704b1k2"],
                2008: ["r701", "r7041_2", "r7042_2"],
                2011: [],
                2014: [],
                2018: [],
                2021: [],
                2024: [],
            },
            "notes": "Interpret carefully: may capture diversity/urbanization as much as social capital.",
        },
        {
            "generated_name": "sc_conflict_resolution",
            "component": "conflict_resolution",
            "priority": "caution",
            "definition": "Capacity to resolve/damper mass conflict peacefully.",
            "formula": "Indicator that conflict was resolved peacefully or by community/institutional mediators, conditional on conflict occurrence.",
            "source_by_wave": {
                2003: [],
                2005: ["r1203c", "r1203d"],
                2008: ["r1202b"],
                2011: [],
                2014: [],
                2018: [],
                2021: ["r1302a", "r1302b"],
                2024: ["r1302a", "r1302b"],
            },
            "notes": "Conditioned on having conflict; do not use as ordinary control in main outcome regression.",
        },
        {
            "generated_name": "sc_negative_cohesion",
            "component": "negative_social_cohesion",
            "priority": "caution",
            "definition": "Negative proxy: crime, mass conflict, or social disorder.",
            "formula": "Construct separately from crime/conflict items; higher values mean weaker cohesion/social order.",
            "source_by_wave": {
                2003: ["b17r1703", "b17r170512", "b17r170572"],
                2005: ["r1202a", "r1204ak2", "r1204gk2", "r1204hk2"],
                2008: ["r1201a", "r1203a01", "r1203a12", "r1203a14"],
                2011: ["r1301a", "r1201a"],
                2014: ["r1301a", "r1201a"],
                2018: ["r1301a", "r1201a"],
                2021: ["r1301a", "r1303a1k3", "r1303a7k3"],
                2024: ["r1301a", "r1303a1k3", "r1303a7k3"],
            },
            "notes": "Do not use conflict-derived versions as controls when conflict is the outcome.",
        },
        {
            "generated_name": "sc_index_primary",
            "component": "composite_index",
            "priority": "primary_index",
            "definition": "Composite z-score/PCA index using primary social-capital components.",
            "formula": "For each wave, standardize available primary components (gotong_royong, civic_assoc, collective_security), average non-missing standardized components; also report components separately.",
            "source_by_wave": {y: ["sc_gotong_royong", "sc_civic_assoc", "sc_collective_security"] for y in WAVES},
            "notes": "Best as exploratory mechanism; use lagged value and show component-level robustness.",
        },
        {
            "generated_name": "sc_index_broad",
            "component": "composite_index",
            "priority": "broad_index",
            "definition": "Broad social-capital index adding secondary components.",
            "formula": "Average z-scores of primary components plus local_governance and economic_assoc when available; keep missingness indicators.",
            "source_by_wave": {y: ["sc_index_primary", "sc_local_governance", "sc_economic_assoc"] for y in WAVES},
            "notes": "More coverage but less conceptually pure; report as robustness.",
        },
    ]

    rows = []
    for spec in specs:
        src = spec["source_by_wave"]
        validation, missing = source_validation(src, vars_by_wave)
        b2003 = status_for(src, BASE2003, vars_by_wave)
        b2005 = status_for(src, BASE2005, vars_by_wave)
        if validation == "not_checked_intermediate_components":
            b2003 = "generated_from_components"
            b2005 = "generated_from_components"
        rows.append(
            {
                "generated_name": spec["generated_name"],
                "component": spec["component"],
                "priority": spec["priority"],
                "definition": spec["definition"],
                "formula": spec["formula"],
                "base2003_status": b2003,
                "base2005_status": b2005,
                "source_validation": validation,
                "missing_source_variables": missing,
                "source_variables_by_wave": sc_source_json(src),
                "notes": spec["notes"],
                **{f"wave_{wave}": ", ".join(src.get(wave, [])) for wave in WAVES},
            }
        )
    return pd.DataFrame(rows)


def write_workbook(sheets: dict[str, pd.DataFrame]) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(OUT, engine="openpyxl") as writer:
        for name, df in sheets.items():
            safe = name[:31]
            df.to_excel(writer, sheet_name=safe, index=False)

    wb = load_workbook(OUT)
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for col_idx, column_cells in enumerate(ws.columns, start=1):
            values = [clean_cell(c.value) for c in column_cells[:200]]
            width = min(max(max((len(v) for v in values), default=8) + 2, 10), 70)
            ws.column_dimensions[get_column_letter(col_idx)].width = width
    wb.save(OUT)


def main() -> None:
    dta_df, vars_by_wave = read_dta_inventory()
    layout_df, layout_issues = read_layout_inventory()
    raw = merge_raw_inventory(dta_df, layout_df)
    concepts = build_concept_crosswalk(raw, vars_by_wave)

    base2003 = concepts[
        concepts["base2003_status"].isin(["strict_consistent", "generated_consistent"])
    ].copy()
    base2005 = concepts[
        concepts["base2005_status"].isin(["strict_consistent", "generated_consistent"])
    ].copy()
    generated = concepts[concepts["source_type"] == "generated"].copy()
    auto_generated = generated[
        generated["recommended_for_analysis"].astype(str).str.startswith("review_auto")
    ].copy()
    issues = issues_df(layout_issues, concepts)
    summary = build_summary(raw, concepts, layout_issues)
    social_capital = social_capital_candidates_df(raw)
    social_capital_generated = social_capital_generated_variables_df(vars_by_wave)

    sheets = {
        "Summary": summary,
        "Raw Inventory": raw,
        "Concept Crosswalk": concepts,
        "Base2003 Consistent": base2003,
        "Base2005 Consistent": base2005,
        "Generated Variables": generated,
        "Auto Generated Candidates": auto_generated,
        "Social Capital Candidates": social_capital,
        "SC Generated Variables": social_capital_generated,
        "Issues": issues,
        "Source Files": source_files_df(),
    }
    write_workbook(sheets)
    print(f"wrote {OUT}")
    print(f"raw rows: {len(raw):,}")
    print(f"concept rows: {len(concepts):,}")
    print(f"base2003 consistent/generated: {len(base2003):,}")
    print(f"base2005 consistent/generated: {len(base2005):,}")
    print(f"generated rows: {len(generated):,}")
    print(f"issues rows: {len(issues):,}")


if __name__ == "__main__":
    main()
