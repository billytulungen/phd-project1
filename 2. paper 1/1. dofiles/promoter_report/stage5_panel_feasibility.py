#!/usr/bin/env python3
"""
Stage 5: Panel feasibility, wording-change assessment, and harmonization strategy.

This script consumes Stage 4 verified catalogs and creates conservative panel
feasibility classifications. It does not clean data or impose final
harmonization.
"""

import os
from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
TABLES = ROOT / "5. output" / "tables"
DRAFTS = ROOT / "5. output" / "drafts"
LOGDIR = ROOT / "2. log"

NOT_FOUND = "NOT FOUND / REQUIRES MANUAL VERIFICATION"

MASTER_COLS = [
    "Variable ID",
    "Dataset",
    "Variable group",
    "Position in Theory of Change",
    "Analysis variable name",
    "Conceptual construct",
    "Raw variable names across years/waves",
    "Years/waves available",
    "Years/waves usable",
    "Years/waves excluded",
    "Unit of observation",
    "Geographic level",
    "Wording change summary",
    "Response category change summary",
    "Recall period change",
    "Universe/respondent change",
    "Skip pattern change",
    "Geographic boundary issue",
    "Panel feasibility status",
    "Recommended empirical use",
    "Harmonization decision",
    "Harmonization rule",
    "Harmonized variable name",
    "Measurement error risk",
    "Causal inference caution",
    "Manual verification needed?",
    "Final recommendation",
    "Promoter discussion note",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig", errors="replace") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, str]], cols: list[str] | None = None) -> None:
    if cols is None:
        cols = list(rows[0].keys()) if rows else []
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def clean(x: object) -> str:
    if x is None:
        return ""
    return str(x).replace("\n", " ").strip()


def slug(x: str) -> str:
    return re.sub(r"[^a-z0-9_]+", "_", x.lower()).strip("_")


def years_from(text: str) -> list[str]:
    return sorted(set(re.findall(r"(?:19|20)\d{2}", text)))


def contiguous_summary(years: list[str]) -> str:
    if not years:
        return "not verified"
    return ", ".join(years)


def has_raw(row: dict[str, str]) -> bool:
    return row.get("Verification status", "") in {
        "Verified from raw data only",
        "Verified from raw data and codebook only",
        "Verified from questionnaire, codebook, and raw data",
    }


def has_codebook(row: dict[str, str]) -> bool:
    return row.get("Verification status", "") in {
        "Verified from raw data and codebook only",
        "Verified from questionnaire and codebook only",
        "Verified from questionnaire, codebook, and raw data",
        "Partially verified",
    }


def classify(row: dict[str, str], stage3_lookup: dict[str, dict[str, str]], issues_by_var: dict[str, list[dict[str, str]]]) -> dict[str, str]:
    vid = row["Variable ID"]
    st3 = stage3_lookup.get(vid, {})
    dataset = row["Dataset"]
    group = row["Variable group"]
    pos = row["Position in Theory of Change"]
    name = row["Analysis variable name"]
    years = years_from(row.get("Year/wave", ""))
    verification = row.get("Verification status", "")
    confidence = row.get("Verification confidence", "")
    raw_names = row.get("Raw variable name", NOT_FOUND)
    manual_needed = "yes"

    status = "Requires manual verification"
    empirical_use = "Requires manual verification"
    usable = "requires manual verification"
    excluded = ""
    harmonization_decision = "defer until question wording/value labels/geographic IDs are verified"
    harmonization_rule = "No final harmonization rule at Stage 5; verify source first."
    measurement_error = "high if used before manual verification"
    causal = "requires identification justification"
    final_rec = "do not use as main variable before manual verification"

    ds_upper = dataset.upper()
    wave_text = row.get("Year/wave", "")
    n_years = len(years)

    # Exposure/spatial variables: best candidates for spatial panel, but still need CRS/crosswalk audit.
    if group == "earthquake exposure" and has_raw(row):
        if name in {"mmi_mean", "D_mmi6", "D_mmi5", "D_mmi7", "L1_mmi_mean", "L2_mmi_mean", "L3_mmi_mean", "L_D_mmi6", "pga_mean", "pga_mmi_wald", "D_pga_mmi6"}:
            status = "Panel-comparable with harmonization"
            empirical_use = "Main spatial panel variable" if name in {"mmi_mean", "D_mmi6", "L_D_mmi6", "L1_mmi_mean"} else "Robustness variable"
            usable = wave_text
            harmonization_decision = "use after explicit village-code crosswalk, CRS, and exposure-window audit"
            harmonization_rule = "Harmonize to village-year ID; use field-year lag convention; keep MMI/PGA threshold definitions documented."
            measurement_error = "medium: spatial overlay, calendar-year approximation, and boundary-crosswalk error"
            causal = "valid treatment/exposure if lagged and not conditioned on post-treatment variables"
            final_rec = "use in Stage 6 after spatial metadata/crosswalk audit"
            manual_needed = "yes - spatial metadata/crosswalk audit"
        elif "krb" in name.lower() or name == "in_sample":
            status = "Panel-comparable with harmonization"
            empirical_use = "Heterogeneity variable" if "risk" in name else "Fixed sample restriction/contextual variable"
            usable = wave_text
            harmonization_decision = "use as time-invariant or baseline hazard context after class-code audit"
            harmonization_rule = "Overlay/harmonize KRB class to analysis village base; document class thresholds."
            measurement_error = "medium: CRS/class coding and boundary mismatch"
            causal = "contextual moderator/sample restriction, not treatment timing"
            final_rec = "use after KRB class coding verification"
            manual_needed = "yes - KRB metadata/class coding"

    # PODES conflict and selected PODES generated variables with raw+codebook support.
    elif "PODES" in ds_upper and has_raw(row) and has_codebook(row):
        if group == "conflict outcome":
            status = "Panel-comparable with harmonization"
            empirical_use = "Main panel variable" if name == "conflict_any" else "Robustness variable"
            usable = wave_text
            harmonization_decision = "harmonize conflict items to binary any conflict and type-specific dummies"
            harmonization_rule = "For each wave, recode verified yes/no or type indicators to 0/1; align recall period to PODES one-year window; keep type-specific alternatives."
            measurement_error = "medium: self-reporting, recall-window timing, and wording/type changes"
            causal = "outcome variable; do not control for post-treatment mechanisms in main model"
            final_rec = "prioritize for Stage 6 after manual question wording/value-label audit"
            manual_needed = "yes - wording/value labels per wave"
        elif pos in {"mechanism", "mediator"}:
            status = "Panel-comparable with harmonization"
            empirical_use = "Mechanism variable"
            usable = wave_text
            harmonization_decision = "use as mechanism outcome, not as main total-effect control"
            harmonization_rule = "Generate harmonized binary/count/share/index using verified raw components; standardize by wave for indices."
            measurement_error = "medium: generated variables depend on component consistency and missing-code treatment"
            causal = "post-treatment mechanism; estimate earthquake -> mechanism separately"
            final_rec = "usable for mechanism regressions after component audit"
            manual_needed = "yes - component/source audit"
        else:
            status = "Panel-comparable with harmonization"
            empirical_use = "Control variable" if pos == "control" else "Descriptive or contextual variable"
            usable = wave_text
            harmonization_decision = "use only if pre-treatment/lagged and not on causal pathway"
            harmonization_rule = "Recode to common unit/category; lag if used as control."
            measurement_error = "medium"
            causal = "possible bad control if measured after treatment"
            final_rec = "use cautiously"
            manual_needed = "yes"

    # SUSENAS has many codebook/layout candidates but no raw microdata in Stage 4.
    elif "SUSENAS" in ds_upper:
        if n_years >= 2 or row.get("Verification status") == "Not found in raw data":
            status = "Partially comparable"
            empirical_use = "Main repeated cross-section variable" if has_raw(row) else "Requires manual verification"
            usable = "subset years after raw microdata, ID desa, weights, PSU/strata are verified"
            harmonization_decision = "candidate repeated cross-section/pseudo-panel source; not ready for panel until raw microdata verified"
            harmonization_rule = "Aggregate household/individual variables to village/district-year using survey weights; harmonize KOR/KP item definitions and deflators."
            measurement_error = "high until raw data/survey design verified"
            causal = "mechanism outcome if post-treatment; baseline moderator only if pre-treatment"
            final_rec = "do not use in Stage 6 main mechanism until raw files and survey design variables are located"
            manual_needed = "yes - raw microdata and survey design"
        else:
            status = "Requires manual verification"

    # IFLS was not found sufficiently in inventory.
    elif "IFLS" in ds_upper:
        status = "Requires manual verification"
        empirical_use = "Requires manual verification"
        usable = "none until IFLS questionnaire/raw/geocode are located"
        excluded = wave_text
        harmonization_decision = "hold as exploratory only"
        harmonization_rule = "After files are located, verify panel IDs, attrition, module comparability, and geocode precision."
        measurement_error = "unknown"
        causal = "exploratory validation/mechanism only until coverage/geocode verified"
        final_rec = "exclude for now from main Paper 1 panel"
        manual_needed = "yes - IFLS files missing"

    # Heterogeneity concepts not directly verified.
    elif pos == "heterogeneity":
        status = "Requires manual verification"
        empirical_use = "Heterogeneity variable"
        usable = "baseline-only after source verification"
        harmonization_decision = "use only if measured pre-treatment/baseline"
        harmonization_rule = "Construct baseline split/index using verified pre-treatment wave and keep fixed across post periods."
        measurement_error = "high until source verified"
        causal = "moderator only; avoid post-treatment realization"
        final_rec = "candidate for promoter discussion"
        manual_needed = "yes"

    # Single-wave/non-raw candidates.
    elif n_years <= 1 and confidence in {"Low", "Unknown"}:
        status = "Not comparable"
        empirical_use = "Descriptive only"
        usable = contiguous_summary(years)
        excluded = "all other waves"
        harmonization_decision = "do not use for panel"
        harmonization_rule = "Use only as single-wave descriptive/appendix item after verification."
        measurement_error = "high for panel use"
        causal = "not suitable for panel causal design"
        final_rec = "not recommended for panel"
        manual_needed = "yes"

    # Fall back to Stage 3 status where it was already conservative.
    else:
        st3_panel = st3.get("Panel feasibility status", "")
        if st3_panel in {"panel-comparable with harmonization", "strongly panel-comparable"} and confidence == "Medium":
            status = "Panel-comparable with harmonization"
            empirical_use = "Mechanism variable" if pos in {"mechanism", "mediator"} else "Robustness variable"
            usable = wave_text
            harmonization_decision = "use after source-specific harmonization"
            harmonization_rule = "Recode to common concept; document source components."
            measurement_error = "medium"
            final_rec = "usable after manual audit"
        elif st3_panel == "partially comparable":
            status = "Partially comparable"
            empirical_use = "Robustness variable"
            usable = "subset only"
        else:
            status = "Requires manual verification"

    if confidence == "Unknown" or row.get("Verification status") == "Requires manual verification":
        status = "Requires manual verification"
        empirical_use = "Requires manual verification"

    wording = "Requires manual verification; exact wording was not extracted in Stage 4."
    response = "Requires manual verification; value labels/categories not fully extracted."
    recall = "Requires manual verification."
    if group == "conflict outcome":
        recall = "PODES conflict recall is approximately last 12 months per project notes; exact wave wording still needs manual audit."
    universe = "Requires manual verification."
    skip = "Requires manual verification."
    geo_issue = "Village-code crosswalk required; pemekaran/boundary changes must be handled." if any(x in ds_upper for x in ["PODES", "SPATIAL", "KRB", "ACLED"]) else "Survey geographic IDs and aggregation level require verification."

    if status in {"Strongly panel-comparable", "Panel-comparable with harmonization"}:
        final_rec = final_rec if final_rec else "ready for Stage 6 after documented harmonization"
    elif status == "Partially comparable":
        final_rec = "use for subset/robustness only; not main panel unless raw/source audit improves status"

    return {
        "Variable ID": vid,
        "Dataset": dataset,
        "Variable group": group,
        "Position in Theory of Change": pos,
        "Analysis variable name": name,
        "Conceptual construct": row.get("Conceptual definition", ""),
        "Raw variable names across years/waves": raw_names,
        "Years/waves available": row.get("Year/wave", ""),
        "Years/waves usable": usable,
        "Years/waves excluded": excluded,
        "Unit of observation": row.get("Unit of observation", ""),
        "Geographic level": row.get("Geographic level", ""),
        "Wording change summary": wording,
        "Response category change summary": response,
        "Recall period change": recall,
        "Universe/respondent change": universe,
        "Skip pattern change": skip,
        "Geographic boundary issue": geo_issue,
        "Panel feasibility status": status,
        "Recommended empirical use": empirical_use,
        "Harmonization decision": harmonization_decision,
        "Harmonization rule": harmonization_rule,
        "Harmonized variable name": row.get("Generated variable name") or name,
        "Measurement error risk": measurement_error,
        "Causal inference caution": causal,
        "Manual verification needed?": manual_needed,
        "Final recommendation": final_rec,
        "Promoter discussion note": row.get("Promoter discussion note", ""),
    }


def make_rulebook(path: Path) -> None:
    text = """# Stage 5 Harmonization Rulebook

Status: preliminary rulebook. These rules guide Stage 6 but do not replace manual questionnaire/codebook/raw-data verification.

## 1. Binary Variables

Harmonize yes/no, available/not available, ever/never, and conflict occurrence variables to 0/1 only after verifying value labels. Preserve missing, not applicable, skipped, don't know, and refused codes separately before deciding whether to set them missing.

## 2. Categorical Variables

Use the coarsest common category that preserves the same conceptual construct across waves. If category changes alter the construct, classify the variable as partially comparable or not comparable.

## 3. Continuous Variables

Standardize units first. Use logs for scale variables when defensible, and document deflators for money variables. Do not winsorize or trim at Stage 5; flag as a possible Stage 6 cleaning decision.

## 4. Count Variables

Counts of facilities, events, organizations, schools, health centers, or security posts can be harmonized if the counted object is conceptually stable. Consider per-capita rates or binary availability as robustness.

## 5. Index Construction

Construct indices only from verified components. Standardize components within wave before summing/PCA if item availability differs. Always keep component-level variables for transparency.

## 6. Spatial Exposure Variables

Harmonize exposure to the analysis geography using a documented CRS, overlay rule, village-code crosswalk, and timing rule. Use MMI continuous and MMI>=VI as main candidates; PGA-implied MMI and alternative thresholds are robustness.

## 7. Missing Values

Separate true missing, not applicable, don't know, refused, skipped by design, zero, and not observed. Never convert skip/not applicable to zero without questionnaire support.

## 8. Changing Response Categories

Categories may be merged only when the merged category has the same substantive interpretation across waves. Otherwise use subset analysis.

## 9. Changing Recall Periods

Comparable panel variables need the same recall period. If recall differs, either rescale only when defensible or classify as partially comparable.

## 10. Changing Respondent Universe

If respondent universe changes, use the intersection universe where possible. If no valid intersection exists, do not use the variable as a panel variable.

## 11. Geographic Harmonization

All village-level PODES, exposure, ACLED, KRB, and map variables require a documented crosswalk to the chosen base geography. Flag pemekaran and boundary changes.

## 12. Pre-Treatment vs Post-Treatment Variables

Post-earthquake aid, damage, employment, consumption, migration, social cohesion, and security response are mechanisms/outcomes, not controls in the main total-effect model. Baseline versions can be moderators or controls if measured before exposure.
"""
    path.write_text(text, encoding="utf-8")


def make_report(rows: list[dict[str, str]], input_issues: list[str]) -> None:
    status_counts = Counter(r["Panel feasibility status"] for r in rows)
    use_counts = Counter(r["Recommended empirical use"] for r in rows)
    ds_counts = Counter(r["Dataset"] for r in rows)

    def names(pred, n=15):
        out = [r for r in rows if pred(r)]
        return [f"`{r['Analysis variable name']}` ({r['Dataset']}, {r['Panel feasibility status']}, {r['Recommended empirical use']})" for r in out[:n]]

    panel_ready = names(lambda r: r["Panel feasibility status"] in {"Strongly panel-comparable", "Panel-comparable with harmonization"}, 20)
    spatial_ready = names(lambda r: r["Recommended empirical use"] == "Main spatial panel variable", 20)
    partial = names(lambda r: r["Panel feasibility status"] == "Partially comparable", 20)
    manual = names(lambda r: r["Panel feasibility status"] == "Requires manual verification", 20)

    lines = [
        "# Stage 5 Panel Feasibility Report",
        "",
        f"Tanggal: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "Status: preliminary panel feasibility and harmonization strategy. Stage 5 does not perform final cleaning, final harmonization, or final empirical specification.",
        "",
        "## 1. Executive Summary",
        "",
        f"- Total variables assessed: **{len(rows)}**.",
        f"- Panel feasibility counts: {dict(status_counts)}.",
        f"- Recommended empirical use counts: {dict(use_counts)}.",
        f"- Dataset counts: {dict(ds_counts)}.",
        "",
        "Main conclusion: exposure variables and a subset of PODES conflict/mechanism variables are viable for panel/spatial-panel use after documented harmonization. SUSENAS remains mostly repeated-cross-section/pseudo-panel candidate because raw microdata, village ID, and survey design variables are not yet verified. IFLS remains manual-verification/exploratory.",
        "",
        "## 2. Objective of Stage 5",
        "",
        "Assess whether verified Stage 4 variables can be used as panel, repeated cross-section, pseudo-panel, spatial panel, descriptive-only, robustness-only, or not recommended variables.",
        "",
        "## 3. Input Files Used",
        "",
        "- Stage 4 verified catalogs and issue logs.",
        "- Stage 3 panel-ready, wording, and harmonization logs.",
        "- Stage 2 inventory where file availability matters.",
    ]
    if input_issues:
        lines += ["", "Input issues:"] + [f"- {x}" for x in input_issues]
    lines += [
        "",
        "## 4. Method for Panel Feasibility Assessment",
        "",
        "The classification uses Stage 4 verification confidence, dataset type, number of visible waves/years, unit of observation, raw/codebook support, and causal role. It is deliberately conservative when exact wording, response categories, recall period, universe, or raw microdata are missing.",
        "",
        "## 5. Criteria for Comparability",
        "",
        "The assessment considers conceptual construct, operational definition, unit, recall period, respondent universe, response categories, skip pattern, module, raw-name changes, geographic identifiers, administrative boundary changes, survey design, timing relative to earthquake, bad-control risk, and measurement error.",
        "",
        "## 6. Dataset-Specific Assessment",
        "",
        "### PODES",
        "PODES can support village-panel and repeated cross-section analysis for conflict, exposure-merged outcomes, and some generated mechanisms after wave-specific wording/value-label and village-code harmonization.",
        "",
        "### SUSENAS",
        "SUSENAS is currently best treated as repeated cross-section/pseudo-panel candidate. It should not enter main mechanism estimation until raw microdata with ID desa, weights, PSU, and strata are verified.",
        "",
        "### IFLS",
        "IFLS remains exploratory until questionnaire, raw files, panel IDs, tracking, and geocode are located.",
        "",
        "### Spatial Earthquake Data",
        "MMI/PGA exposure variables are the strongest panel-ready family, but require spatial metadata, CRS, crosswalk, and exposure-window audit.",
        "",
        "## 7. Panel-Ready Variables",
        "",
        *[f"- {x}" for x in panel_ready],
        "",
        "## 8. Repeated Cross-Section Ready Variables",
        "",
        "SUSENAS variables are candidates only after raw microdata and survey design are verified. See `stage5_repeated_cross_section_ready.csv`.",
        "",
        "## 9. Pseudo-Panel Candidate Variables",
        "",
        "Candidate pseudo-panel variables are mostly SUSENAS welfare, employment, education, housing, health, and assistance variables, conditional on raw data and survey design verification.",
        "",
        "## 10. Spatial Panel Ready Variables",
        "",
        *[f"- {x}" for x in spatial_ready],
        "",
        "## 11. Partially Comparable Variables",
        "",
        *[f"- {x}" for x in partial],
        "",
        "## 12. Variables Not Comparable",
        "",
        "See `stage5_not_comparable_variables.csv`; current not-comparable classification is rare because most uncertain cases are conservatively assigned to manual verification.",
        "",
        "## 13. Variables Requiring Manual Verification",
        "",
        *[f"- {x}" for x in manual],
        "",
        "## 14. Wording Change Assessment",
        "",
        "Exact wording changes cannot be finalized from Stage 4 because question text/number was not fully extracted. All PODES/SUSENAS/IFLS survey items need manual wording audit before final panel comparability.",
        "",
        "## 15. Response Category Harmonization",
        "",
        "Use coarsest common categories. Binary yes/no and count variables are the most promising. Value labels must be verified before recoding.",
        "",
        "## 16. Geographic Boundary and Crosswalk Issues",
        "",
        "PODES village panels, spatial exposure, KRB, ACLED validation, and map overlays all require a documented crosswalk to the chosen base geography. Pemekaran is a first-order risk.",
        "",
        "## 17. Harmonization Rulebook Summary",
        "",
        "See `stage5_harmonization_rulebook.md`.",
        "",
        "## 18. Implications for Mechanism Variables",
        "",
        "PODES mechanisms are feasible first. SUSENAS mechanisms are promising but not Stage-6-ready until raw data are located. IFLS mechanisms are not ready.",
        "",
        "## 19. Implications for Heterogeneity Variables",
        "",
        "Use baseline-only heterogeneity. Do not use post-treatment social cohesion, aid, employment, migration, or infrastructure as controls in the main total-effect model.",
        "",
        "## 20. Implications for Conflict Outcome Variables",
        "",
        "`conflict_any` is the safest main outcome candidate after wording/value-label audit. Type-specific conflict variables are robustness/appendix candidates.",
        "",
        "## 21. Implications for Earthquake Exposure Variables",
        "",
        "`L_D_mmi6`, `L_mmi_mean`, and distributed lags are the safest exposure variables. PGA-implied MMI and alternative MMI thresholds are robustness.",
        "",
        "## 22. Causal Inference Risks from Harmonization",
        "",
        "Key risks are bad controls, post-treatment conditioning, measurement error from recoding, village-boundary mismatch, calendar-year exposure timing, and survey aggregation error.",
        "",
        "## 23. Recommended Variables for Main Specification",
        "",
        "- Treatment: `L_D_mmi6` and `L_mmi_mean`.",
        "- Outcome: `conflict_any`.",
        "- Sample/context: `in_sample` / KRB hazard zone after class verification.",
        "- Fixed effects/geography: harmonized village ID and wave/year.",
        "",
        "## 24. Recommended Variables for Robustness",
        "",
        "- `D_mmi5`, `D_mmi7`, `pga_mmi_wald`, `D_pga_mmi6`, interval exposure, ACLED conflict validation.",
        "",
        "## 25. Recommended Variables for Heterogeneity Analysis",
        "",
        "- Baseline infrastructure, baseline social capital, baseline poverty/welfare, KRB risk, remoteness, conflict history. All require baseline/source verification before use.",
        "",
        "## 26. Variables to Discuss with Promoters",
        "",
        "- Whether to prioritize PODES-only mechanisms first.",
        "- Whether SUSENAS village-level aggregation is feasible with available ID desa and weights.",
        "- Whether IFLS should be held for a separate validation/mechanism appendix.",
        "",
        "## 27. Recommended Next Actions for Stage 6",
        "",
        "1. Manually extract PODES conflict wording/value labels for 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024.",
        "2. Finalize village-code crosswalk and exposure-window audit.",
        "3. Locate SUSENAS raw microdata and survey design variables.",
        "4. Decide whether Stage 6 empirical strategy starts with PODES-only panel, then adds SUSENAS mechanisms later.",
        "",
        "## 28. Appendix Summary Tables",
        "",
        "Detailed tables are saved under `5. output/tables/`.",
    ]
    (DRAFTS / "stage5_panel_feasibility_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    DRAFTS.mkdir(parents=True, exist_ok=True)
    LOGDIR.mkdir(parents=True, exist_ok=True)

    stage4 = read_csv(TABLES / "stage4_verified_master_variable_catalog.csv")
    stage3 = read_csv(TABLES / "stage3_master_variable_catalog.csv")
    issues = read_csv(TABLES / "stage4_verification_issue_log.csv")
    input_issues = []
    for p in [
        TABLES / "stage4_verified_master_variable_catalog.csv",
        TABLES / "stage4_verification_issue_log.csv",
        TABLES / "stage3_master_variable_catalog.csv",
    ]:
        if not p.exists():
            input_issues.append(f"{p}: File not found — panel feasibility assessment for this component is incomplete.")

    st3_lookup = {r["Variable ID"]: r for r in stage3}
    issues_by_var = defaultdict(list)
    for issue in issues:
        issues_by_var[issue.get("Variable ID", "")].append(issue)

    rows = [classify(r, st3_lookup, issues_by_var) for r in stage4]

    write_csv(TABLES / "stage5_panel_feasibility_master.csv", rows, MASTER_COLS)
    write_csv(TABLES / "stage5_panel_ready_variable_list.csv", [r for r in rows if r["Panel feasibility status"] in {"Strongly panel-comparable", "Panel-comparable with harmonization"}], MASTER_COLS)
    write_csv(TABLES / "stage5_repeated_cross_section_ready.csv", [r for r in rows if "repeated cross-section" in r["Recommended empirical use"].lower() or ("SUSENAS" in r["Dataset"].upper() and r["Panel feasibility status"] == "Partially comparable")], MASTER_COLS)
    write_csv(TABLES / "stage5_pseudo_panel_candidates.csv", [r for r in rows if "SUSENAS" in r["Dataset"].upper() and r["Panel feasibility status"] in {"Partially comparable", "Panel-comparable with harmonization"}], MASTER_COLS)
    write_csv(TABLES / "stage5_spatial_panel_ready.csv", [r for r in rows if "spatial panel" in r["Recommended empirical use"].lower() or r["Variable group"] == "earthquake exposure"], MASTER_COLS)
    write_csv(TABLES / "stage5_partially_comparable_variables.csv", [r for r in rows if r["Panel feasibility status"] == "Partially comparable"], MASTER_COLS)
    write_csv(TABLES / "stage5_not_comparable_variables.csv", [r for r in rows if r["Panel feasibility status"] == "Not comparable"], MASTER_COLS)
    write_csv(TABLES / "stage5_requires_manual_verification.csv", [r for r in rows if r["Panel feasibility status"] == "Requires manual verification"], MASTER_COLS)

    wording = [{
        "Variable ID": r["Variable ID"],
        "Dataset": r["Dataset"],
        "Variable name": r["Analysis variable name"],
        "Year/wave 1": "requires extraction",
        "Wording 1": "Requires manual verification",
        "Year/wave 2": "requires extraction",
        "Wording 2": "Requires manual verification",
        "Wording change type": "Requires manual verification",
        "Does wording change concept?": "Requires manual verification",
        "Decision": r["Panel feasibility status"],
        "Notes": r["Wording change summary"],
    } for r in rows if r["Manual verification needed?"].startswith("yes")]
    write_csv(TABLES / "stage5_wording_change_log.csv", wording)

    response_log = [{
        "Variable ID": r["Variable ID"],
        "Dataset": r["Dataset"],
        "Variable name": r["Analysis variable name"],
        "Response category change summary": r["Response category change summary"],
        "Harmonization decision": r["Harmonization decision"],
        "Harmonization rule": r["Harmonization rule"],
        "Measurement error risk": r["Measurement error risk"],
    } for r in rows]
    write_csv(TABLES / "stage5_response_category_harmonization_log.csv", response_log)

    geo_log = [{
        "Variable ID": r["Variable ID"],
        "Dataset": r["Dataset"],
        "Variable name": r["Analysis variable name"],
        "Geographic level": r["Geographic level"],
        "Geographic boundary issue": r["Geographic boundary issue"],
        "Crosswalk required?": "yes" if any(x in r["Dataset"].upper() for x in ["PODES", "SPATIAL", "KRB", "ACLED", "MAP"]) else "requires verification",
        "Suggested resolution": "Use documented base-geography crosswalk and audit pemekaran/boundary changes.",
    } for r in rows]
    write_csv(TABLES / "stage5_geographic_crosswalk_requirement_log.csv", geo_log)

    make_rulebook(DRAFTS / "stage5_harmonization_rulebook.md")
    make_report(rows, input_issues)

    log = [
        f"Stage 5 completed: {datetime.now().isoformat(timespec='seconds')}",
        f"Rows assessed: {len(rows)}",
        f"Panel status counts: {dict(Counter(r['Panel feasibility status'] for r in rows))}",
        f"Empirical use counts: {dict(Counter(r['Recommended empirical use'] for r in rows))}",
        "No raw data modified.",
    ]
    (LOGDIR / "stage5_panel_feasibility_log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    main()
