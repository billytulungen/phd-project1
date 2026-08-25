#!/usr/bin/env python3
"""
Stage 3: Preliminary variable mapping based on Theory of Change.

This script uses Stage 1/Stage 2 outputs and existing preliminary catalogs to
build candidate variable catalogs. It does not clean raw data and it does not
claim questionnaire wording/question numbers unless they are verified elsewhere.
"""

import os
from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

try:
    import pandas as pd
except Exception as exc:  # pragma: no cover
    raise SystemExit(f"pandas is required for Stage 3 catalog generation: {exc}")


ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
OUT_TABLES = ROOT / "5. output" / "tables"
OUT_DRAFTS = ROOT / "5. output" / "drafts"
LOG_DIR = ROOT / "2. log"

UNVERIFIED = "BELUM TERVERIFIKASI — perlu cek kuesioner/codebook/raw data/metadata"
NOT_APPLICABLE = "not applicable"

MASTER_COLUMNS = [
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
    "Questionnaire module/block",
    "Question number",
    "Original question text",
    "Original answer categories",
    "Raw variable name",
    "Raw variable label if available",
    "Generated variable name",
    "Generation rule",
    "Missing value rule",
    "Comparable across years/waves",
    "Harmonization note",
    "Panel feasibility status",
    "Panel construction level",
    "Wording change type",
    "Response category change",
    "Raw variable name change",
    "Recall period change",
    "Universe/respondent change",
    "Skip pattern change",
    "Geographic boundary issue",
    "Harmonization decision",
    "Harmonized variable name",
    "Years/waves available",
    "Years/waves usable for panel",
    "Years/waves excluded",
    "Panel-safe use",
    "Reason for comparability decision",
    "Risk of measurement error",
    "Causal inference caution",
    "Recommended robustness check",
    "Stata code draft",
    "Python code draft",
    "Verification status",
    "Source note",
    "Keep/drop recommendation",
    "Promoter discussion note",
]


def ensure_dirs() -> None:
    OUT_TABLES.mkdir(parents=True, exist_ok=True)
    OUT_DRAFTS.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig", errors="replace") as f:
        return list(csv.DictReader(f))


def safe_read_excel(path: Path, sheet: str | int = 0) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_excel(path, sheet_name=sheet)
    except Exception:
        return pd.DataFrame()


def write_csv(path: Path, rows: list[dict[str, str]], columns: list[str] | None = None) -> None:
    if columns is None:
        columns = list(rows[0].keys()) if rows else []
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def slug(text: str, max_len: int = 48) -> str:
    out = re.sub(r"[^a-z0-9]+", "_", str(text).lower()).strip("_")
    return (out[:max_len].strip("_") or "var")


def clean_text(x: object) -> str:
    if x is None:
        return ""
    if isinstance(x, float) and pd.isna(x):
        return ""
    return str(x).replace("\n", " ").strip()


def extract_years(text: str) -> str:
    years = sorted(set(re.findall(r"(?:19|20)\d{2}", str(text))))
    return ", ".join(years) if years else "not indicated"


def infer_group(name: str, desc: str, dataset: str = "") -> str:
    text = f"{name} {desc} {dataset}".lower()
    rules = [
        ("earthquake exposure", ["mmi", "pga", "pgv", "magnitude", "depth", "epicenter", "krb", "shake", "exposure"]),
        ("conflict outcome", ["conflict", "konflik", "fight", "perkelahian", "mass brawl", "brawl", "violence"]),
        ("social cohesion", ["gotong", "royong", "social", "cohesion", "civic", "trust", "arisan", "relig", "organization", "association", "communit"]),
        ("economic mechanism", ["income", "expenditure", "consumption", "poverty", "welfare", "asset", "credit", "business", "job", "work", "employment", "unemploy", "occupation", "agric"]),
        ("housing and basic services", ["housing", "house", "roof", "wall", "floor", "water", "sanitation", "electric", "garbage", "asset"]),
        ("public service disruption", ["school", "puskesmas", "health", "clinic", "hospital", "road", "bridge", "market", "transport", "internet", "mobile", "signal", "phone"]),
        ("aid and social protection", ["aid", "bantuan", "pkh", "bpnt", "blt", "raskin", "rice", "insurance", "program"]),
        ("migration and displacement", ["migration", "migrant", "move", "displacement", "pengungsi", "population change", "inflow", "outflow"]),
        ("governance and state capacity", ["village office", "apparatus", "budget", "government", "state", "desa office", "regulation", "admin"]),
        ("security and law enforcement", ["police", "security", "siskamling", "poskamling", "crime", "theft", "robbery", "assault"]),
        ("demographic controls", ["age", "gender", "sex", "household size", "education", "marital", "dependency", "population", "hh_size"]),
        ("geographic and spatial linkage", ["id_parent", "village_code", "province", "district", "kec", "desa", "coordinate", "latitude", "longitude", "coast", "distance"]),
        ("survey design", ["weight", "psu", "strata", "cluster", "sampling", "enumeration"]),
    ]
    for group, keys in rules:
        if any(k in text for k in keys):
            return group
    return "contextual variable"


def infer_position(group: str, name: str, desc: str) -> str:
    text = f"{name} {desc}".lower()
    if group == "earthquake exposure":
        if "krb" in text:
            return "moderator"
        return "exposure/treatment"
    if group == "conflict outcome":
        if "acled" in text or "alternative" in text:
            return "validation"
        return "outcome"
    if group in {
        "economic mechanism",
        "housing and basic services",
        "public service disruption",
        "aid and social protection",
        "migration and displacement",
        "social cohesion",
        "governance and state capacity",
        "security and law enforcement",
    }:
        return "mechanism"
    if group == "demographic controls":
        return "control"
    if group == "geographic and spatial linkage":
        return "geographic identifier"
    if group == "survey design":
        return "survey design"
    return "contextual variable"


def infer_priority(group: str, position: str, years: str, name: str) -> str:
    text = f"{name} {years}".lower()
    if position in {"exposure/treatment", "outcome"}:
        return "core"
    if position == "validation":
        return "validation"
    if position == "mechanism":
        return "mechanism"
    if "baseline" in text or "heterogeneity" in text:
        return "heterogeneity"
    if "placebo" in text:
        return "robustness"
    return "secondary"


def infer_panel_status(years: str, dataset: str, desc: str, verified: str) -> tuple[str, str, str]:
    year_list = sorted(set(re.findall(r"(?:19|20)\d{2}", str(years))))
    text = f"{dataset} {desc}".lower()
    if "ifls" in dataset.lower() and "not found" in verified.lower():
        return ("requires manual verification", "not suitable for panel", "IFLS questionnaire/raw/geocode files were not clearly visible in Stage 2.")
    if len(year_list) >= 5 and "podes" in dataset.lower():
        return ("panel-comparable with harmonization", "village panel", "Repeated PODES waves exist, but raw coding/wording and village-code harmonization must be audited.")
    if len(year_list) >= 3 and "susenas" in dataset.lower():
        return ("partially comparable", "repeated cross-section", "SUSENAS layouts recur, but raw microdata, weights, and village IDs remain unverified.")
    if "earthquake" in dataset.lower() or "krb" in dataset.lower() or "map" in dataset.lower():
        return ("panel-comparable with harmonization", "spatial panel", "Spatial exposure can be repeated by village-year if IDs/CRS/crosswalk are verified.")
    if len(year_list) == 1:
        return ("not comparable", "descriptive only", "Only one wave/year is visible in the current inventory.")
    return ("requires manual verification", "requires manual verification", "Comparability cannot be decided from file names/layout candidates alone.")


def stata_code(var: str, group: str, raw: str = "") -> str:
    v = slug(var, 30)
    if group == "earthquake exposure":
        return f"gen {v} = {raw or '.'} // verify source and lag before use"
    if group == "conflict outcome":
        return f"gen {v} = . // recode from verified PODES conflict item/value labels"
    return f"gen {v} = . // fill after verifying raw variables, labels, missing codes"


def python_code(var: str, group: str, raw: str = "") -> str:
    v = slug(var, 30)
    if group == "earthquake exposure":
        return f'df["{v}"] = df.get("{raw}", np.nan)  # verify source and lag before use'
    return f'df["{v}"] = np.nan  # fill after verification'


def make_row(
    *,
    idx: int,
    group: str,
    priority: str,
    position: str,
    analysis_name: str,
    definition: str,
    dataset: str,
    years: str,
    unit: str,
    geo: str,
    module: str = UNVERIFIED,
    question_number: str = UNVERIFIED,
    question_text: str = UNVERIFIED,
    categories: str = UNVERIFIED,
    raw_name: str = UNVERIFIED,
    raw_label: str = UNVERIFIED,
    generated_name: str = "",
    generation_rule: str = UNVERIFIED,
    missing_rule: str = UNVERIFIED,
    comparable: str = "requires manual verification",
    harmonization_note: str = "",
    panel_status: str = "",
    panel_level: str = "",
    wording_change: str = "requires manual verification",
    response_change: str = "requires manual verification",
    raw_name_change: str = "requires manual verification",
    recall_change: str = "requires manual verification",
    universe_change: str = "requires manual verification",
    skip_change: str = "requires manual verification",
    geo_issue: str = "requires manual verification",
    harmonization_decision: str = "",
    years_usable: str = "",
    years_excluded: str = "",
    panel_safe_use: str = "",
    reason: str = "",
    measurement_error: str = "requires manual verification",
    causal_caution: str = "requires identification justification",
    robustness: str = "",
    verification: str = "requires manual verification",
    source_note: str = "",
    keep_drop: str = "keep as candidate",
    discussion: str = "",
) -> dict[str, str]:
    if not generated_name:
        generated_name = analysis_name
    if not panel_status or not panel_level or not reason:
        ps, pl, pr = infer_panel_status(years, dataset, definition, verification)
        panel_status = panel_status or ps
        panel_level = panel_level or pl
        reason = reason or pr
    if not harmonization_note:
        harmonization_note = "Preliminary mapping; verify questionnaire wording, raw coding, value labels, recall period, universe, and geographic IDs before analysis."
    if not harmonization_decision:
        harmonization_decision = "retain as preliminary candidate; do not use as final analysis variable until verified"
    if not years_usable:
        years_usable = years if panel_status in {"panel-comparable with harmonization", "strongly panel-comparable", "partially comparable"} else UNVERIFIED
    if not panel_safe_use:
        panel_safe_use = "yes after harmonization" if "panel" in panel_level or "repeated" in panel_level else "no / not yet"
    return {
        "Variable ID": f"ST3_{idx:05d}_{slug(dataset, 10).upper()}_{slug(analysis_name, 28).upper()}",
        "Variable group": group,
        "Variable priority": priority,
        "Position in Theory of Change": position,
        "Analysis variable name": analysis_name,
        "Conceptual definition": definition,
        "Dataset": dataset,
        "Year/wave": years,
        "Unit of observation": unit,
        "Geographic level": geo,
        "Questionnaire module/block": module,
        "Question number": question_number,
        "Original question text": question_text,
        "Original answer categories": categories,
        "Raw variable name": raw_name,
        "Raw variable label if available": raw_label,
        "Generated variable name": generated_name,
        "Generation rule": generation_rule,
        "Missing value rule": missing_rule,
        "Comparable across years/waves": comparable,
        "Harmonization note": harmonization_note,
        "Panel feasibility status": panel_status,
        "Panel construction level": panel_level,
        "Wording change type": wording_change,
        "Response category change": response_change,
        "Raw variable name change": raw_name_change,
        "Recall period change": recall_change,
        "Universe/respondent change": universe_change,
        "Skip pattern change": skip_change,
        "Geographic boundary issue": geo_issue,
        "Harmonization decision": harmonization_decision,
        "Harmonized variable name": generated_name,
        "Years/waves available": years,
        "Years/waves usable for panel": years_usable,
        "Years/waves excluded": years_excluded,
        "Panel-safe use": panel_safe_use,
        "Reason for comparability decision": reason,
        "Risk of measurement error": measurement_error,
        "Causal inference caution": causal_caution,
        "Recommended robustness check": robustness,
        "Stata code draft": stata_code(generated_name, group, raw_name if raw_name != UNVERIFIED else ""),
        "Python code draft": python_code(generated_name, group, raw_name if raw_name != UNVERIFIED else ""),
        "Verification status": verification,
        "Source note": source_note,
        "Keep/drop recommendation": keep_drop,
        "Promoter discussion note": discussion,
    }


def build_manual_core_rows(start_idx: int) -> tuple[list[dict[str, str]], int]:
    rows: list[dict[str, str]] = []
    idx = start_idx
    waves = "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024"
    exposure_rows = [
        ("mmi_mean", "Annual max village-level ShakeMap MMI exposure.", "spatial earthquake data", "id_parent_2003, year, mmi_mean", "Verified from 4. cleandata/mmi_annual_raster_only.csv header and 04_mmi_merge.do comments.", "verified from metadata"),
        ("D_mmi6", "Indicator for MMI >= VI strong shaking.", "spatial earthquake data", "D_mmi6 = 1(mmi_mean >= 6)", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("D_mmi5", "Alternative lower earthquake exposure threshold MMI >= V.", "spatial earthquake data", "D_mmi5 = 1(mmi_mean >= 5)", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("D_mmi7", "Alternative stricter earthquake exposure threshold MMI >= VII.", "spatial earthquake data", "D_mmi7 = 1(mmi_mean >= 7)", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("L1_mmi_mean", "Short-term lagged MMI exposure: max MMI in field_year - 1.", "spatial earthquake data", "L1_mmi_mean = mmi_mean[field_year - 1]", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("L2_mmi_mean", "Medium-term lagged MMI exposure: max MMI in field_year - 2.", "spatial earthquake data", "L2_mmi_mean = mmi_mean[field_year - 2]", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("L3_mmi_mean", "Longer-term lagged MMI exposure: max MMI in field_year - 3.", "spatial earthquake data", "L3_mmi_mean = mmi_mean[field_year - 3]", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("L_D_mmi6", "Primary treatment dummy alias: MMI >= VI in field_year - 1.", "spatial earthquake data", "L_D_mmi6 = L1_D_mmi6", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("D_exposure_interval", "Interval exposure indicator: any MMI >= VI during exposure window.", "spatial earthquake data", "max(D_mmi6) across interval", "Derived in 04_mmi_merge.do; exact interval must be confirmed.", "partially verified"),
        ("n_exposed_years", "Number of exposed years with MMI >= VI in the interval.", "spatial earthquake data", "sum(D_mmi6) across interval", "Derived in 04_mmi_merge.do.", "partially verified"),
        ("pga_mean", "Annual max village-level PGA exposure.", "spatial earthquake data", "pga_mean = max PGA across events in year", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("pga_mmi_wald", "MMI-equivalent exposure converted from PGA using Wald et al. (1999).", "spatial earthquake data", "3.66*log10(pga_mean*9.80665)-1.66", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("D_pga_mmi6", "Alternative exposure dummy based on PGA-implied MMI >= VI.", "spatial earthquake data", "D_pga_mmi6 = 1(pga_mmi_wald >= 6)", "Verified from 04_mmi_merge.do comments.", "verified from metadata"),
        ("in_sample", "KRB medium/high seismic hazard zone sample restriction.", "KRB", "in_sample = 1 in KRB medium/high zones", "KRB data visible; class coding requires manual verification.", "partially verified"),
    ]
    for name, definition, dataset, rule, source, verification in exposure_rows:
        group = infer_group(name, definition, dataset)
        position = infer_position(group, name, definition)
        idx += 1
        rows.append(make_row(
            idx=idx, group=group, priority=infer_priority(group, position, waves, name), position=position,
            analysis_name=name, definition=definition, dataset=dataset, years="2000-2024 annual exposure; mapped to PODES waves 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024",
            unit="village-year", geo="village/desa", module=NOT_APPLICABLE, question_number=NOT_APPLICABLE,
            question_text=NOT_APPLICABLE, categories=NOT_APPLICABLE, raw_name=name, raw_label=definition,
            generation_rule=rule, missing_rule="No matched event within coverage treated as 0 for dummy/intensity where documented; pre-2000 lookup remains missing.",
            comparable="yes after spatial harmonization", panel_status="panel-comparable with harmonization",
            panel_level="spatial panel", wording_change="not applicable", response_change="not applicable",
            raw_name_change="no change in cleaned exposure file", recall_change="not applicable", universe_change="not applicable",
            skip_change="not applicable", geo_issue="requires village-code crosswalk and CRS audit",
            causal_caution="valid exposure/treatment if lagged and spatial assignment is verified",
            robustness="Compare continuous MMI, MMI thresholds V/VI/VII, PGA-implied MMI, and interval definitions.",
            verification=verification, source_note=source, keep_drop="keep",
            discussion="Core treatment/exposure family for Paper 1.",
        ))

    conflict_rows = [
        ("conflict_any", "Any communal conflict / mass fighting outcome from PODES.", "PODES", "max verified conflict-type indicators after wave-specific recode", "Outcome constructed in analysis do-files; raw question/wording still needs kuesioner crosswalk."),
        ("conflict_intergroup", "Intergroup conflict outcome from PODES where available.", "PODES", "wave-specific recode from conflict items", "Used in 06_analysis_main.do as alternative outcome."),
        ("conflict_warga", "Conflict among residents/citizens from PODES where available.", "PODES", "wave-specific recode from conflict items", "Present in mechanism do-file variable list."),
        ("conflict_desa", "Inter-village conflict from PODES where available.", "PODES", "wave-specific recode from conflict items", "Present in mechanism do-file variable list."),
        ("conflict_suku", "Ethnic/tribal conflict from PODES where available.", "PODES", "wave-specific recode from conflict items", "Present in mechanism do-file variable list."),
        ("fight_sec", "Fight against security apparatus, if reported in PODES.", "PODES", "wave-specific recode; examples r1203a/r1202a, r1201bc_2, r1101bck2, r1301b3k2, r1301b3_k2 in clean_podes.do", "Partially verified from clean_podes.do."),
        ("fight_state", "Fight against state apparatus, if reported in PODES.", "PODES", "wave-specific recode; examples r1201bd_2, r1101bdk2, r1301b4k2, r1301b4_k2 in clean_podes.do", "Partially verified from clean_podes.do."),
        ("conflict_acled", "Any ACLED communal/conflict event assigned to village-year.", "ACLED", "indicator for at least one relevant ACLED event in village-year", "ACLED raw files visible; robustness/validation only."),
    ]
    for name, definition, dataset, rule, source in conflict_rows:
        group = infer_group(name, definition, dataset)
        position = infer_position(group, name, definition)
        years = waves if dataset == "PODES" else "2015-2024; usable with PODES overlap 2018, 2021, 2024"
        idx += 1
        rows.append(make_row(
            idx=idx, group=group, priority=infer_priority(group, position, years, name), position=position,
            analysis_name=name, definition=definition, dataset=dataset, years=years,
            unit="village-year", geo="village/desa", raw_name=UNVERIFIED, raw_label=UNVERIFIED,
            generation_rule=rule, missing_rule="Recode only after verifying value labels, skip patterns, and conflict recall period by wave.",
            comparable="requires manual verification" if dataset == "PODES" else "partially",
            panel_status="panel-comparable with harmonization" if dataset == "PODES" else "partially comparable",
            panel_level="village panel" if dataset == "PODES" else "spatial panel",
            causal_caution="outcome variable; avoid controlling for post-treatment mechanisms in main total-effect specification",
            robustness="Validate with alternative conflict types and ACLED where years overlap.",
            verification="partially verified" if dataset == "PODES" else "requires manual verification",
            source_note=source, keep_drop="keep",
            discussion="Conflict outcome family; exact raw source must be checked in Stage 4.",
        ))

    heterogeneity_rows = [
        ("baseline_poverty", "Baseline poverty/welfare status before earthquake exposure.", "SUSENAS/PODES", "Construct from pre-treatment SUSENAS poverty/expenditure or PODES welfare proxies."),
        ("baseline_infrastructure_index", "Baseline village infrastructure and service access.", "PODES", "Standardize and aggregate pre-treatment road, electricity, school, health, market/access variables."),
        ("baseline_social_capital_index", "Baseline social cohesion/gotong royong/association index.", "PODES/IFLS", "Use pre-treatment social capital components only; avoid post-treatment bad-control use."),
        ("baseline_state_capacity_index", "Baseline local administrative/security capacity.", "PODES", "Standardize village government, police/security, disaster institution, and service proxies."),
        ("baseline_conflict_history", "Pre-earthquake conflict history.", "PODES/ACLED", "Lagged or pre-period conflict indicator; avoid conditioning on post-treatment conflict."),
        ("urban_rural_status", "Urban/rural classification.", "PODES/SUSENAS/BPS map", "Use verified BPS/PODES urban-rural code; harmonize across waves."),
        ("population_density", "Population density or village population scale.", "PODES/BPS map", "population divided by area if area verified; otherwise log population as scale proxy."),
        ("agricultural_dependence", "Share/dependence on agricultural livelihood.", "SUSENAS/PODES", "Use employment sector or village livelihood items after raw verification."),
        ("remoteness_accessibility", "Distance/access to district capital, roads, market, coast/city.", "PODES/spatial data", "Use distance/access variables after harmonizing units and censoring codes."),
        ("krb_risk_zone", "Earthquake hazard context and sample restriction.", "KRB", "Use KRB class coding after CRS/class verification."),
        ("coastal_status", "Coastal vs inland geography.", "PODES/BPS map", "Use verified coastal/topography/geography item or spatial overlay."),
        ("aid_access_baseline", "Baseline access to social protection or assistance.", "SUSENAS/PODES", "Use only pre-treatment or lagged aid access for heterogeneity; post-disaster aid is mechanism."),
        ("education_baseline", "Baseline education/human capital.", "SUSENAS/PODES", "Aggregate schooling/education variable to village/district baseline if raw microdata verified."),
        ("female_headed_household_share", "Share of female-headed households or vulnerable household composition.", "SUSENAS/IFLS", "Aggregate household-level head gender if raw data and weights verified."),
        ("high_mmi_exposure_history", "Historical exposure to earthquakes before the analysis window.", "spatial earthquake data", "Use pre-period MMI/PGA event history if available."),
    ]
    for name, definition, dataset, rule in heterogeneity_rows:
        group = infer_group(name, definition, dataset)
        idx += 1
        rows.append(make_row(
            idx=idx, group=group, priority="heterogeneity", position="heterogeneity",
            analysis_name=name, definition=definition, dataset=dataset, years=waves,
            unit="village-year or baseline village", geo="village/desa; some SUSENAS variables may aggregate from household/individual",
            generated_name=name, generation_rule=rule, missing_rule="Use pre-treatment baseline only for heterogeneity; verify missing codes and weights.",
            comparable="requires manual verification", panel_status="requires manual verification",
            panel_level="village panel or baseline moderator",
            causal_caution="moderator/heterogeneity variable; avoid using post-treatment realization as a control",
            robustness="Interact with exposure and report split-sample robustness; use baseline-only measurement.",
            verification="requires manual verification", source_note="Theory-of-Change heterogeneity candidate generated in Stage 3.",
            keep_drop="keep as heterogeneity candidate",
        ))
    return rows, idx


def add_podes_generated_rows(start_idx: int) -> tuple[list[dict[str, str]], int]:
    rows: list[dict[str, str]] = []
    idx = start_idx
    path = OUT_TABLES / "podes_generated_variables_flexible_period_4col.xlsx"
    frames = []
    for sheet in ["Recommended Flexible", "Full 2003-2024", "Partial Nonbalanced"]:
        dfi = safe_read_excel(path, sheet)
        if not dfi.empty:
            dfi = dfi.copy()
            dfi["__source_sheet"] = sheet
            frames.append(dfi)
    if not frames:
        return rows, idx
    df = pd.concat(frames, ignore_index=True).fillna("")
    seen_names: set[str] = set()
    for _, r in df.iterrows():
        name = clean_text(r.get("Variabel"))
        if not name or name == "all_generated_flexible":
            continue
        if name in seen_names:
            continue
        seen_names.add(name)
        desc = clean_text(r.get("Deskripsi"))
        code = clean_text(r.get("Code"))
        years = clean_text(r.get("Periode")) or extract_years(desc + " " + code)
        group = infer_group(name, desc, "PODES")
        position = infer_position(group, name, desc)
        priority = infer_priority(group, position, years, name)
        if position == "mechanism":
            caution = "mechanism variable; do not include as control in total-effect specification unless explicitly estimating controlled direct effects"
        elif position == "control":
            caution = "possible pre-treatment control only if measured before exposure"
        else:
            caution = "requires identification justification"
        comparable = "partially" if any(y in years for y in ["2003", "2005", "2008"]) else "requires manual verification"
        idx += 1
        rows.append(make_row(
            idx=idx, group=group, priority=priority, position=position, analysis_name=name,
            definition=desc[:900] or name, dataset="PODES", years=years,
            unit="village-year", geo="village/desa", raw_name=UNVERIFIED,
            raw_label=UNVERIFIED, generated_name=name, generation_rule=desc if "Formula" in desc or "rule" in desc.lower() else UNVERIFIED,
            missing_rule="Apply wave-specific missing code/value label audit before generating.",
            comparable=comparable, verification="partially verified from prior layout-derived catalog",
            source_note=f"Source: {path.name}, sheet {clean_text(r.get('__source_sheet'))}. Source variable mapping/code column: {code}",
            causal_caution=caution, robustness="Compare with raw component-specific versions and balanced-wave subset.",
            keep_drop="keep as preliminary candidate",
        ))
    return rows, idx


def add_podes_social_rows(start_idx: int) -> tuple[list[dict[str, str]], int]:
    rows: list[dict[str, str]] = []
    idx = start_idx
    path = OUT_TABLES / "podes_variable_ifls_style_dictionary.xlsx"
    for sheet in ["IFLS Style Dictionary", "Social Capital"]:
        df = safe_read_excel(path, sheet)
        if df.empty:
            continue
        df = df.fillna("")
        for _, r in df.iterrows():
            name = clean_text(r.get("Variabel"))
            desc = clean_text(r.get("Deskripsi"))
            code = clean_text(r.get("Code"))
            years = clean_text(r.get("Periode")) or extract_years(desc + " " + code)
            if not name or name.lower().startswith("ifls-style"):
                continue
            group = "social cohesion"
            position = "mechanism" if "candidate" not in name.lower() else "mediator"
            idx += 1
            rows.append(make_row(
                idx=idx, group=group, priority="mechanism", position=position,
                analysis_name=name, definition=desc[:900], dataset="PODES", years=years,
                unit="village-year", geo="village/desa", module=UNVERIFIED, raw_name=UNVERIFIED,
                raw_label=UNVERIFIED, generated_name=name,
                generation_rule=desc if "formula" in desc.lower() or "transformasi" in desc.lower() else UNVERIFIED,
                missing_rule="Treat don't know/skip/not applicable only after value-label audit.",
                comparable="requires manual verification", panel_status="requires manual verification",
                panel_level="village panel", causal_caution="mechanism variable or baseline moderator; avoid post-treatment control in total-effect model",
                robustness="Use both component-specific variables and social-capital index; compare baseline-only vs time-varying specifications.",
                verification="partially verified from prior PODES social-capital catalog",
                source_note=f"Source: {path.name}, sheet {sheet}. Code/source column: {code}",
                keep_drop="keep as social-capital candidate",
                discussion="Useful for social cohesion/gotong royong channel, but exact questionnaire wording/value labels still require audit.",
            ))
    return rows, idx


def add_mechanism_inventory_rows(start_idx: int) -> tuple[list[dict[str, str]], int]:
    rows: list[dict[str, str]] = []
    idx = start_idx
    path = OUT_TABLES / "mechanism_variable_inventory.csv"
    for r in read_csv(path):
        name = clean_text(r.get("variable"))
        if not name:
            continue
        desc = clean_text(r.get("description"))
        domain = clean_text(r.get("domain"))
        years = clean_text(r.get("years_available") or r.get("period_summary"))
        group = infer_group(name, f"{domain} {desc}", "PODES")
        position = "mechanism"
        source = clean_text(r.get("source")) or "PODES"
        if source.lower().startswith("susenas"):
            source = "SUSENAS"
        idx += 1
        rows.append(make_row(
            idx=idx, group=group, priority="mechanism", position=position,
            analysis_name=name, definition=f"{domain}: {desc}", dataset=source,
            years=years, unit="village-year", geo="village/desa", generated_name=name,
            generation_rule=clean_text(r.get("generation_rule")) or UNVERIFIED,
            missing_rule="Generated by 09_generate_mechanism_variables.do; verify source components and missing rules before final analysis.",
            comparable="partially", verification="partially verified from generated mechanism inventory",
            source_note=f"Source: {path.name}; base={clean_text(r.get('base'))}; period_summary={clean_text(r.get('period_summary'))}",
            causal_caution="mechanism variable; estimate earthquake -> mechanism separately and avoid bad-control use in total-effect model",
            robustness="Run by base 2003 and base 2005; compare balanced and nonbalanced wave sets.",
            keep_drop="keep as mechanism candidate",
        ))
    return rows, idx


def add_susenas_rows(start_idx: int) -> tuple[list[dict[str, str]], int]:
    rows: list[dict[str, str]] = []
    idx = start_idx
    path = OUT_TABLES / "susenas_mechanism_candidate_periods.csv"
    for r in read_csv(path):
        name = clean_text(r.get("variable"))
        label = clean_text(r.get("label"))
        if not name:
            continue
        domain = clean_text(r.get("mechanism_domain"))
        years = clean_text(r.get("years_available"))
        group = infer_group(name, f"{domain} {label}", "SUSENAS")
        position = infer_position(group, name, f"{domain} {label}")
        if position not in {"mechanism", "control", "survey design"}:
            position = "mechanism"
        idx += 1
        rows.append(make_row(
            idx=idx, group=group, priority="mechanism" if position == "mechanism" else "secondary",
            position=position, analysis_name=f"susenas_{slug(name, 32)}",
            definition=f"{domain}: {label}", dataset="SUSENAS", years=years,
            unit="individual/household; aggregate to village-year if ID desa and weights verified",
            geo="household/individual with village ID claimed by user; requires raw-data verification",
            module=clean_text(r.get("sheets")) or UNVERIFIED, raw_name=name, raw_label=label,
            generated_name=f"susenas_{slug(name, 32)}",
            generation_rule="Use raw item after value-label audit; aggregate to village-year/district-year using survey weights if raw microdata, ID desa, PSU/strata, and weights are available.",
            missing_rule="Use SUSENAS missing/out-of-universe rules from metadata; not yet verified here.",
            comparable="requires manual verification",
            panel_status="partially comparable", panel_level="repeated cross-section",
            causal_caution="mechanism outcome if measured after exposure; baseline moderator/control only if measured pre-treatment",
            robustness="Compare individual/household aggregation level, weighted vs unweighted aggregation, and PODES-wave matched years.",
            verification="partially verified from SUSENAS layout candidate file",
            source_note=f"Source files: {clean_text(r.get('source_files'))}; period_summary={clean_text(r.get('period_summary'))}",
            keep_drop="keep if raw SUSENAS with village ID and weights is verified",
            discussion="Strong mechanism source only after raw-data location and survey design variables are confirmed.",
        ))
    return rows, idx


def add_ifls_rows(start_idx: int) -> tuple[list[dict[str, str]], int]:
    concepts = [
        ("ifls_trust_index", "Trust/social trust proxy from IFLS if questionnaire/codebook/geocode are uploaded.", "social cohesion"),
        ("ifls_community_participation", "Participation in community/religious/social organizations from IFLS.", "social cohesion"),
        ("ifls_gotong_royong_proxy", "Mutual aid/gotong royong/community cooperation proxy from IFLS if available.", "social cohesion"),
        ("ifls_household_consumption_pc", "Household per-capita consumption/income proxy from IFLS.", "economic mechanism"),
        ("ifls_employment_status", "Individual employment/labor supply proxy from IFLS.", "economic mechanism"),
        ("ifls_geocoded_exposure", "Household/community coordinate-based earthquake exposure assignment.", "earthquake exposure"),
    ]
    rows: list[dict[str, str]] = []
    idx = start_idx
    for name, definition, group in concepts:
        position = infer_position(group, name, definition)
        idx += 1
        rows.append(make_row(
            idx=idx, group=group, priority="exploratory", position=position,
            analysis_name=name, definition=definition, dataset="IFLS", years=UNVERIFIED,
            unit="individual/household/community", geo="coordinates/geocode if available",
            generated_name=name, generation_rule=UNVERIFIED,
            comparable="requires manual verification", panel_status="requires manual verification",
            panel_level="individual panel/household panel if IFLS IDs and waves verified",
            verification="not yet verified",
            source_note="Stage 2 did not clearly find IFLS questionnaire/raw/geocode files.",
            causal_caution="exploratory mechanism/validation only until IFLS wave, geocode, and sampling design are verified",
            keep_drop="hold until IFLS files are uploaded/located",
            discussion="Potentially useful because IFLS has panel structure and coordinates, but current project inventory is insufficient.",
        ))
    return rows, idx


def build_catalog() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    idx = 0
    for builder in [
        build_manual_core_rows,
        add_mechanism_inventory_rows,
        add_podes_generated_rows,
        add_podes_social_rows,
        add_susenas_rows,
        add_ifls_rows,
    ]:
        new_rows, idx = builder(idx)
        rows.extend(new_rows)

    # Deduplicate by dataset/name/source where the same candidate appears in multiple prior catalogs.
    seen: set[tuple[str, str, str]] = set()
    deduped: list[dict[str, str]] = []
    for row in rows:
        key = (row["Dataset"], row["Analysis variable name"], row["Source note"][:120])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(row)
    # Re-ID after dedupe.
    for i, row in enumerate(deduped, start=1):
        row["Variable ID"] = f"ST3_{i:05d}_{slug(row['Dataset'], 10).upper()}_{slug(row['Analysis variable name'], 28).upper()}"
    return deduped


def subset(rows: list[dict[str, str]], predicate) -> list[dict[str, str]]:
    return [r for r in rows if predicate(r)]


def simple_subset_columns(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    cols = [
        "Variable ID", "Variable group", "Variable priority", "Position in Theory of Change",
        "Analysis variable name", "Conceptual definition", "Dataset", "Year/wave",
        "Raw variable name", "Generated variable name", "Generation rule",
        "Comparable across years/waves", "Panel feasibility status", "Panel construction level",
        "Verification status", "Source note", "Causal inference caution", "Keep/drop recommendation",
    ]
    return [{c: r.get(c, "") for c in cols} for r in rows]


def write_reports(rows: list[dict[str, str]]) -> None:
    dataset_counts = Counter(r["Dataset"] for r in rows)
    group_counts = Counter(r["Variable group"] for r in rows)
    pos_counts = Counter(r["Position in Theory of Change"] for r in rows)
    verify_counts = Counter(r["Verification status"] for r in rows)
    panel_counts = Counter(r["Panel feasibility status"] for r in rows)

    ready = subset(rows, lambda r: r["Panel feasibility status"] in {"strongly panel-comparable", "panel-comparable with harmonization"})
    not_rec = subset(rows, lambda r: r["Panel feasibility status"] == "not comparable" or "drop" in r["Keep/drop recommendation"].lower())
    req = subset(rows, lambda r: "verification" in r["Verification status"].lower() or UNVERIFIED in str(r.values()))

    report = OUT_DRAFTS / "stage3_variable_mapping_report.md"
    lines = [
        "# Stage 3 Variable Mapping Awal Berbasis Theory of Change",
        "",
        f"Tanggal: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "Status: preliminary variable mapping. Dokumen ini bukan final variable dictionary dan belum melakukan Stage 4 extraction/audit kuesioner penuh.",
        "",
        "Prinsip anti-halusinasi: nomor pertanyaan, teks pertanyaan, kode jawaban, dan raw variable hanya dianggap final bila sudah diverifikasi dari kuesioner/codebook/raw data. Jika belum, kolom diberi status BELUM TERVERIFIKASI.",
        "",
        "## 1. Executive Summary",
        "",
        f"- Total kandidat variabel Stage 3: **{len(rows)}**.",
        f"- Kandidat per dataset: {dict(dataset_counts)}.",
        f"- Kelompok variabel terbesar: {dict(group_counts.most_common(12))}.",
        f"- Posisi TOC: {dict(pos_counts)}.",
        f"- Status verifikasi: {dict(verify_counts)}.",
        f"- Status panel feasibility: {dict(panel_counts)}.",
        "",
        "Kelompok paling siap: exposure gempa berbasis MMI/PGA, KRB/in_sample, dan sebagian variabel PODES generated dari katalog layout-derived sebelumnya. Kelompok yang paling membutuhkan verifikasi: raw SUSENAS, IFLS, wording PODES per wave, dan semua variabel yang memerlukan value-label/skip-pattern audit.",
        "",
        "## 2. Objective of Stage 3",
        "",
        "Stage 3 menyusun master catalog awal untuk menghubungkan Theory of Change efek gempa terhadap konflik dengan kandidat variabel dari PODES, SUSENAS, IFLS, data spasial gempa, peta administrasi desa, dan KRB.",
        "",
        "## 3. Data Sources Used",
        "",
        "- Stage 1 TOC draft: `5. output/drafts/paper1_toc_variable_catalog_stage1.md`.",
        "- Stage 2 inventory CSV/MD: `5. output/drafts/stage2_*`.",
        "- Existing PODES generated variable catalogs in `5. output/tables/`.",
        "- Existing SUSENAS layout-derived candidate catalogs in `5. output/tables/`.",
        "- Existing do-files documenting MMI/PGA construction and PODES mechanism generation.",
        "",
        "## 4. Theory of Change Reference",
        "",
        "Gempa bumi mempengaruhi konflik melalui jalur economic grievance, resource competition, displacement/social tension, public service disruption, state capacity, aid allocation/perceived injustice, social cohesion, opportunity cost, dan security/law enforcement.",
        "",
        "## 5. Variable Mapping Strategy",
        "",
        "Satu baris katalog merepresentasikan konsep variabel analisis atau kandidat generated variable. Untuk PODES dan SUSENAS, raw question text/number belum difinalkan kecuali sudah jelas dari source; sebagian besar masih perlu Stage 4 manual source extraction.",
        "",
        "## 6. Earthquake Exposure Variables",
        "",
        f"- Kandidat exposure: {sum(1 for r in rows if r['Variable group']=='earthquake exposure')}.",
        "- Paling potensial: `L_mmi_mean`, `L_D_mmi6`, `L1/L2/L3_mmi_mean`, `D_mmi5/D_mmi6/D_mmi7`, `L_D_pga_mmi6`, `pga_mmi_wald`, `in_sample`.",
        "",
        "## 7. Conflict Outcome Variables",
        "",
        f"- Kandidat outcome/validation konflik: {sum(1 for r in rows if r['Variable group']=='conflict outcome')}.",
        "- Outcome utama tetap `conflict_any` dari PODES. Alternatif: jenis konflik PODES dan ACLED untuk validasi/robustness.",
        "",
        "## 8. Mechanism Variables",
        "",
        "### Economic grievance and opportunity cost",
        "Kandidat utama berasal dari SUSENAS konsumsi/pekerjaan dan PODES proxy fasilitas/akses. Raw SUSENAS perlu diverifikasi sebelum dipakai empiris.",
        "",
        "### Public service disruption",
        "Kandidat paling siap dari PODES: sekolah, puskesmas, listrik, jalan, sinyal, internet, pasar/transportasi jika tersedia dalam generated catalog.",
        "",
        "### Social cohesion",
        "Kandidat PODES termasuk gotong royong, civic associations, kegiatan sosial/keagamaan, dan komponen indeks social capital. Semua perlu audit wording/value labels per wave.",
        "",
        "### Security/law enforcement",
        "Kandidat PODES: police/security post, siskamling/poskamling jika tersedia, fight against state/security apparatus sebagai outcome/security-related variable.",
        "",
        "## 9. Heterogeneity Variables",
        "",
        "Heterogeneity potensial: baseline poverty/welfare, baseline infrastructure, urban/rural, state capacity, social cohesion, aid access, population density, conflict history, KRB risk, remoteness/accessibility, agricultural livelihood.",
        "",
        "## 10. Controls and Confounders",
        "",
        "Controls harus pre-treatment atau time-varying confounders yang tidak berada pada jalur mekanisme. Post-earthquake aid, damage, employment, consumption, migration, social cohesion, and security response should not be included as controls in the main total-effect model.",
        "",
        "## 11. Geographic and Spatial Linkage Variables",
        "",
        "Kandidat linkage: `id_parent_2003`, province/district/subdistrict/village codes, shapefile desa BPS 2011, crosswalks, KRB flags, and exposure-year files. Boundary changes remain a major risk.",
        "",
        "## 12. Survey Design Variables",
        "",
        "SUSENAS/IFLS weights, PSU, strata, cluster, household ID, individual ID, and panel IDs remain to be verified. PODES is census-like but village-code harmonization remains essential.",
        "",
        "## 13. Panel Feasibility Assessment",
        "",
        f"- Panel-ready or panel-comparable with harmonization: **{len(ready)}** candidates.",
        f"- Not recommended/not comparable: **{len(not_rec)}** candidates.",
        f"- Requires manual verification: **{len(req)}** candidates.",
        "",
        "## 14. Wording Change and Harmonization Issues",
        "",
        "Stage 3 cannot decide final wording changes. Every candidate with cross-wave use must be checked for wording, response category, recall period, universe/respondent, skip pattern, raw variable name, and geographic boundary changes.",
        "",
        "## 15. Variables Requiring Manual Verification",
        "",
        "Most PODES/SUSENAS/IFLS candidates require manual verification. See `stage3_requires_manual_verification.csv`.",
        "",
        "## 16. Data Gaps and Missing Documents",
        "",
        "- SUSENAS raw microdata with village ID, weights, PSU, strata need to be located/verified.",
        "- IFLS questionnaire/raw/codebook/geocode files need to be uploaded or located.",
        "- PODES raw variable labels and exact questionnaire wording per wave need extraction.",
        "- Spatial metadata, CRS, and crosswalk assumptions need audit.",
        "",
        "## 17. Risks for Causal Inference",
        "",
        "- Bad controls: do not control for post-treatment mechanisms in total-effect specifications.",
        "- Measurement error: PODES conflict self-report and MMI calendar-year approximation may attenuate or shift timing.",
        "- Spatial linkage: village boundary changes and crosswalk quality are core threats.",
        "- Survey aggregation: SUSENAS village-level aggregation requires correct weights and enough observations by village-year.",
        "",
        "## 18. Recommendations for Stage 4",
        "",
        "1. Start with PODES conflict and top PODES mechanism candidates because PODES documents are most visible.",
        "2. Extract exact question number, wording, response categories, raw names, and value labels wave-by-wave.",
        "3. Verify SUSENAS raw files with ID desa and survey design variables before claiming empirical mechanism feasibility.",
        "4. Locate IFLS files/geocodes before using IFLS in the main mechanism catalog.",
        "5. Audit spatial CRS/crosswalk and exposure-window rules.",
        "",
        "## 19. Appendix: Variable Catalog Summary",
        "",
        "Full catalogs are saved as CSV under `5. output/tables/`.",
    ]
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")

    log = LOG_DIR / "stage3_variable_mapping_log.txt"
    log.write_text(
        "\n".join([
            f"Stage 3 variable mapping started/finished: {datetime.now().isoformat(timespec='seconds')}",
            f"Total rows: {len(rows)}",
            f"Dataset counts: {dict(dataset_counts)}",
            f"Group counts: {dict(group_counts)}",
            f"Position counts: {dict(pos_counts)}",
            f"Verification counts: {dict(verify_counts)}",
            f"Panel counts: {dict(panel_counts)}",
            "No raw data were modified.",
        ]) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    ensure_dirs()
    rows = build_catalog()
    write_csv(OUT_TABLES / "stage3_master_variable_catalog.csv", rows, MASTER_COLUMNS)

    write_csv(OUT_TABLES / "stage3_mechanism_variable_catalog.csv",
              simple_subset_columns(subset(rows, lambda r: r["Position in Theory of Change"] in {"mechanism", "mediator"})))
    write_csv(OUT_TABLES / "stage3_heterogeneity_variable_catalog.csv",
              simple_subset_columns(subset(rows, lambda r: r["Position in Theory of Change"] in {"moderator", "heterogeneity"} or "baseline" in r["Analysis variable name"].lower())))
    write_csv(OUT_TABLES / "stage3_conflict_outcome_catalog.csv",
              simple_subset_columns(subset(rows, lambda r: r["Variable group"] == "conflict outcome")))
    write_csv(OUT_TABLES / "stage3_earthquake_exposure_catalog.csv",
              simple_subset_columns(subset(rows, lambda r: r["Variable group"] == "earthquake exposure")))
    write_csv(OUT_TABLES / "stage3_control_confounder_catalog.csv",
              simple_subset_columns(subset(rows, lambda r: r["Position in Theory of Change"] in {"control", "confounder", "contextual variable", "geographic identifier", "fixed effect", "survey design"})))
    write_csv(OUT_TABLES / "stage3_panel_ready_variable_list.csv",
              simple_subset_columns(subset(rows, lambda r: r["Panel feasibility status"] in {"strongly panel-comparable", "panel-comparable with harmonization"})))
    write_csv(OUT_TABLES / "stage3_not_recommended_for_panel.csv",
              simple_subset_columns(subset(rows, lambda r: r["Panel feasibility status"] == "not comparable" or "drop" in r["Keep/drop recommendation"].lower())))
    write_csv(OUT_TABLES / "stage3_requires_manual_verification.csv",
              simple_subset_columns(subset(rows, lambda r: "verification" in r["Verification status"].lower() or UNVERIFIED in " ".join(map(str, r.values())))))

    wording_rows = [{
        "Variable ID": r["Variable ID"],
        "Analysis variable name": r["Analysis variable name"],
        "Dataset": r["Dataset"],
        "Year/wave": r["Year/wave"],
        "Wording change type": r["Wording change type"],
        "Response category change": r["Response category change"],
        "Recall period change": r["Recall period change"],
        "Universe/respondent change": r["Universe/respondent change"],
        "Skip pattern change": r["Skip pattern change"],
        "Required action": "Stage 4 must compare questionnaire wording and codebook labels wave-by-wave.",
    } for r in rows if r["Wording change type"] == "requires manual verification"]
    write_csv(OUT_TABLES / "stage3_wording_change_log.csv", wording_rows)

    harm_rows = [{
        "Variable ID": r["Variable ID"],
        "Analysis variable name": r["Analysis variable name"],
        "Dataset": r["Dataset"],
        "Comparable across years/waves": r["Comparable across years/waves"],
        "Panel feasibility status": r["Panel feasibility status"],
        "Harmonization decision": r["Harmonization decision"],
        "Reason for comparability decision": r["Reason for comparability decision"],
        "Geographic boundary issue": r["Geographic boundary issue"],
    } for r in rows]
    write_csv(OUT_TABLES / "stage3_harmonization_decision_log.csv", harm_rows)

    write_reports(rows)
    print(f"Stage 3 rows written: {len(rows)}")
    print(f"Master catalog: {OUT_TABLES / 'stage3_master_variable_catalog.csv'}")
    print(f"Report: {OUT_DRAFTS / 'stage3_variable_mapping_report.md'}")


if __name__ == "__main__":
    main()
