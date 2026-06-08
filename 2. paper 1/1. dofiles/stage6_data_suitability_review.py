#!/usr/bin/env python3
"""
Stage 6: Data Suitability Review for Promoter Discussion.

This script synthesizes Stage 1-5 outputs into a conservative data-readiness
review. It does not estimate treatment effects, compute effect sizes, or modify
raw data.
"""

from __future__ import annotations

import csv
import textwrap
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT / "5. output" / "tables"
DRAFT_DIR = ROOT / "5. output" / "drafts"
LOG_DIR = ROOT / "2. log"

TODAY = datetime.now().strftime("%Y-%m-%d %H:%M")


def read_csv_required(name: str) -> pd.DataFrame:
    path = TABLE_DIR / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def read_text_optional(path: Path) -> str:
    if not path.exists():
        return f"File not found - data suitability review for this component is incomplete: {path}"
    return path.read_text(encoding="utf-8", errors="replace")


def clean_text(value: object) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    return "" if text.lower() in {"nan", "none"} else text


def compact_list(values, limit=12) -> str:
    out = []
    for value in values:
        value = clean_text(value)
        if value and value not in out:
            out.append(value)
    if len(out) > limit:
        return "; ".join(out[:limit]) + f"; plus {len(out) - limit} more"
    return "; ".join(out)


def source_status(row: pd.Series) -> str:
    parts = []
    manual = clean_text(row.get("Manual verification needed?", ""))
    if manual:
        parts.append(manual)
    decision = clean_text(row.get("Harmonization decision", ""))
    if decision:
        parts.append(decision)
    wording = clean_text(row.get("Wording change summary", ""))
    if wording:
        parts.append(wording)
    if not parts:
        parts.append("BELUM TERVERIFIKASI - perlu cek kuesioner/codebook/raw data")
    return " | ".join(parts)


def candidate_use(row: pd.Series) -> str:
    position = clean_text(row.get("Position in Theory of Change", "")).lower()
    group = clean_text(row.get("Variable group", "")).lower()
    empirical_use = clean_text(row.get("Recommended empirical use", ""))
    if "conflict" in group or "outcome" in position:
        return "outcome candidate"
    if "exposure" in group or "treatment" in position:
        return "treatment/exposure candidate"
    if "heterogeneity" in empirical_use.lower() or "moderator" in position:
        return "moderator/heterogeneity candidate"
    if "mechanism" in empirical_use.lower() or "mechanism" in position or "mediator" in position:
        return "mechanism/mediator candidate"
    if "control" in group or "contextual" in group:
        return "control/contextual candidate"
    return "descriptive/contextual candidate"


def mechanism_pathway(row: pd.Series) -> str:
    text = " ".join(
        clean_text(row.get(col, "")).lower()
        for col in [
            "Variable group",
            "Conceptual construct",
            "Analysis variable name",
            "Promoter discussion note",
            "Final recommendation",
        ]
    )
    if any(k in text for k in ["conflict", "fight", "perkelahian"]):
        return "conflict outcome, not mechanism"
    if any(k in text for k in ["mmi", "pga", "earthquake", "exposure", "krb"]):
        return "earthquake exposure/context"
    if any(k in text for k in ["aid", "bantuan", "protection"]):
        return "aid and reconstruction / state response"
    if any(k in text for k in ["police", "security", "state", "governance", "capacity"]):
        return "state capacity and security presence"
    if any(k in text for k in ["puskesmas", "health", "school", "education", "service"]):
        return "public service disruption/access"
    if any(k in text for k in ["road", "transport", "electric", "water", "sanitation", "housing", "infrastructure"]):
        return "infrastructure and basic services"
    if any(k in text for k in ["poverty", "consumption", "expenditure", "income", "employment", "work", "labor"]):
        return "economic welfare / opportunity cost"
    if any(k in text for k in ["social", "cohesion", "capital", "gotong", "organization"]):
        return "social capital / cohesion"
    if any(k in text for k in ["population", "density", "urban", "rural", "demographic"]):
        return "demographic pressure/context"
    return "general mechanism/context - needs manual Theory of Change assignment"


def heterogeneity_dimension(row: pd.Series) -> str:
    text = " ".join(
        clean_text(row.get(col, "")).lower()
        for col in ["Analysis variable name", "Conceptual construct", "Variable group", "Promoter discussion note"]
    )
    if any(k in text for k in ["poverty", "consumption", "income", "welfare"]):
        return "baseline poverty/welfare"
    if any(k in text for k in ["conflict"]):
        return "baseline conflict history"
    if any(k in text for k in ["social", "cohesion", "capital", "gotong"]):
        return "baseline social cohesion"
    if any(k in text for k in ["police", "state", "governance", "capacity"]):
        return "baseline state capacity"
    if any(k in text for k in ["road", "infrastructure", "electric", "service"]):
        return "baseline infrastructure/service access"
    if any(k in text for k in ["krb", "mmi", "pga", "hazard"]):
        return "earthquake hazard/intensity"
    if any(k in text for k in ["urban", "rural", "density", "population"]):
        return "settlement structure"
    return "not primarily a heterogeneity variable"


def classify_suitability(row: pd.Series) -> str:
    dataset = clean_text(row.get("Dataset", "")).lower()
    panel = clean_text(row.get("Panel feasibility status", "")).lower()
    use = clean_text(row.get("Recommended empirical use", "")).lower()
    manual = clean_text(row.get("Manual verification needed?", "")).lower()
    harm = clean_text(row.get("Harmonization decision", "")).lower()
    if "not comparable" in panel:
        return "Not recommended for now"
    if "descriptive only" in use:
        return "Descriptive only"
    if "susenas" in dataset or "ifls" in dataset:
        if "partially comparable" in panel:
            return "Good candidate with verification needed"
        return "Limited candidate"
    if "panel-comparable" in panel and ("spatial earthquake" in dataset or "podes" in dataset or dataset == "krb"):
        if "manual" in manual or "audit" in harm or "verify" in harm:
            return "Good candidate with verification needed"
        return "Strong candidate"
    if "requires manual" in panel or "manual" in manual:
        return "Limited candidate"
    return "Good candidate with verification needed"


def limitation(row: pd.Series) -> str:
    bits = []
    for col in [
        "Measurement error risk",
        "Wording change summary",
        "Response category change summary",
        "Geographic boundary issue",
        "Causal inference caution",
    ]:
        val = clean_text(row.get(col, ""))
        if val:
            bits.append(val)
    return " | ".join(bits[:3]) if bits else "BELUM TERVERIFIKASI - perlu cek sumber."


def next_step(row: pd.Series) -> str:
    dataset = clean_text(row.get("Dataset", "")).lower()
    group = clean_text(row.get("Variable group", "")).lower()
    if "spatial earthquake" in dataset:
        return "Audit CRS, village crosswalk, exposure window, and lag convention before estimation."
    if "podes" in dataset and "conflict" in group:
        return "Extract exact question wording, recall period, answer codes, and raw names for all PODES waves."
    if "podes" in dataset:
        return "Verify component items by wave, value labels, and whether variable is pre/post-treatment."
    if "susenas" in dataset:
        return "Locate raw microdata with ID desa, weights, PSU/strata, and confirm comparable modules by year."
    if "ifls" in dataset:
        return "Locate IFLS raw files, panel IDs, geocode/coordinates, and wave-specific questionnaires."
    return "Confirm source documentation and geographic linkage."


def build_dataset_matrix(master: pd.DataFrame) -> pd.DataFrame:
    rows = [
        {
            "Dataset": "PODES",
            "Potential role in research": "Primary conflict outcome; village-level mechanisms/context; state capacity, services, infrastructure, social cohesion proxies.",
            "Suitable for outcome?": "Yes - strongest candidate for conflict outcome after wording/value-label audit.",
            "Suitable for exposure?": "No direct earthquake intensity; can host merged spatial exposure.",
            "Suitable for mechanism?": "Yes - good candidate with verification needed.",
            "Suitable for heterogeneity?": "Yes - baseline village characteristics if measured pre-treatment.",
            "Suitable for controls?": "Yes, cautiously; avoid post-treatment bad controls.",
            "Suitable for panel/repeated cross-section?": "Potential village/district panel after code-boundary crosswalk.",
            "Geographic linkage potential": "High, but pemekaran and base-geography harmonization are first-order issues.",
            "Main strengths": "Conflict/security items and village infrastructure/services across PODES waves.",
            "Main limitations": "Question wording, response categories, recall periods, and raw names change across waves.",
            "Readiness status": "Good candidate with verification needed.",
            "Recommendation for promoter discussion": "Prioritize PODES as primary outcome source and first mechanism/context source.",
        },
        {
            "Dataset": "SUSENAS",
            "Potential role in research": "Household welfare, consumption, employment, poverty, housing, basic services, education, health, assistance.",
            "Suitable for outcome?": "No for conflict outcome unless conflict modules are found; not primary conflict source.",
            "Suitable for exposure?": "No direct exposure; can be linked to spatial exposure via ID desa if verified.",
            "Suitable for mechanism?": "Yes - promising for welfare/opportunity-cost mechanisms.",
            "Suitable for heterogeneity?": "Yes - baseline welfare/demographic/service heterogeneity if geography and weights verified.",
            "Suitable for controls?": "Yes for pre-treatment/contextual aggregates; use survey design correctly.",
            "Suitable for panel/repeated cross-section?": "Repeated cross-section or pseudo-panel; not household panel.",
            "Geographic linkage potential": "Potentially high because user has ID desa, but raw microdata and survey design are not yet verified in Stage 2-5.",
            "Main strengths": "Rich household welfare and demographic measures.",
            "Main limitations": "Raw microdata with village ID, weights, PSU/strata, and comparable module/year coverage still need verification.",
            "Readiness status": "Good candidate with verification needed.",
            "Recommendation for promoter discussion": "Use as mechanism/heterogeneity source after raw-data verification, not as initial conflict outcome source.",
        },
        {
            "Dataset": "IFLS",
            "Potential role in research": "Supplementary household/individual panel mechanisms, health, work, migration, assets, social capital, validation.",
            "Suitable for outcome?": "Limited for main conflict outcome; potentially supplementary outcomes if modules/geocode verified.",
            "Suitable for exposure?": "No direct exposure; can be linked with coordinates/geocode if available.",
            "Suitable for mechanism?": "Potentially yes, but currently exploratory.",
            "Suitable for heterogeneity?": "Potentially yes; limited by coverage and attrition.",
            "Suitable for controls?": "Supplementary only at this stage.",
            "Suitable for panel/repeated cross-section?": "Household/individual panel if IDs, tracking, and geocode are available.",
            "Geographic linkage potential": "Potential through coordinates, but files must be located and access conditions verified.",
            "Main strengths": "Longitudinal household/individual data and richer social-capital style measures.",
            "Main limitations": "Coverage, attrition, geocode availability, and linkage to earthquake exposure are not yet verified.",
            "Readiness status": "Limited candidate.",
            "Recommendation for promoter discussion": "Hold as supplementary mechanism/validation source, not core design at this stage.",
        },
        {
            "Dataset": "Spatial earthquake data",
            "Potential role in research": "Primary earthquake exposure/treatment: MMI, PGA/PGV if available, distance, event timing, KRB risk.",
            "Suitable for outcome?": "No.",
            "Suitable for exposure?": "Yes - strongest exposure family.",
            "Suitable for mechanism?": "No, except exposure intensity/context.",
            "Suitable for heterogeneity?": "Yes for hazard/intensity categories and exposure history.",
            "Suitable for controls?": "Contextual hazard variables only; avoid conditioning on post-treatment damage.",
            "Suitable for panel/repeated cross-section?": "Spatial panel once linked to harmonized geography.",
            "Geographic linkage potential": "High if CRS, overlay rule, and village crosswalk are documented.",
            "Main strengths": "Physical exposure plausibly exogenous conditional on geography and timing.",
            "Main limitations": "CRS/projection, exposure-window timing, aggregation rule, and boundary mismatch must be audited.",
            "Readiness status": "Strong candidate after spatial metadata/crosswalk audit.",
            "Recommendation for promoter discussion": "Use MMI as main exposure; PGA-implied MMI/PGA as robustness if available and documented.",
        },
    ]
    return pd.DataFrame(rows)


def build_master_suitability(master: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame()
    out["Variable ID"] = master.get("Variable ID", "")
    out["Variable group"] = master.get("Variable group", "")
    out["Dataset"] = master.get("Dataset", "")
    out["Year/wave"] = master.get("Years/waves available", master.get("Year/wave", ""))
    out["Analysis variable name"] = master.get("Analysis variable name", "")
    out["Conceptual construct"] = master.get("Conceptual construct", "")
    out["Position in Theory of Change"] = master.get("Position in Theory of Change", "")
    out["Candidate use"] = master.apply(candidate_use, axis=1)
    out["Mechanism pathway"] = master.apply(mechanism_pathway, axis=1)
    out["Heterogeneity dimension"] = master.apply(heterogeneity_dimension, axis=1)
    out["Source question/codebook/raw data status"] = master.apply(source_status, axis=1)
    out["Panel feasibility status"] = master.get("Panel feasibility status", "")
    out["Harmonization status"] = master.get("Harmonization decision", "")
    out["Geographic linkage status"] = master.get("Geographic boundary issue", "")
    out["Suitability classification"] = master.apply(classify_suitability, axis=1)
    out["Main limitation"] = master.apply(limitation, axis=1)
    out["Recommended next step"] = master.apply(next_step, axis=1)
    out["Promoter discussion note"] = master.get("Promoter discussion note", "")
    return out


def filter_contains(df: pd.DataFrame, col: str, needles: list[str]) -> pd.Series:
    text = df.get(col, pd.Series([""] * len(df))).astype(str).str.lower()
    mask = pd.Series(False, index=df.index)
    for needle in needles:
        mask = mask | text.str.contains(needle, regex=False, na=False)
    return mask


def build_mechanism_table(vmaster: pd.DataFrame) -> pd.DataFrame:
    mask = (
        filter_contains(vmaster, "Candidate use", ["mechanism", "mediator"])
        | filter_contains(vmaster, "Position in Theory of Change", ["mechanism", "mediator"])
        | filter_contains(vmaster, "Mechanism pathway", ["welfare", "service", "infrastructure", "social", "state", "aid", "demographic"])
    )
    cols = {
        "Mechanism pathway": "Mechanism pathway",
        "Variable candidate": "Analysis variable name",
        "Dataset": "Dataset",
        "Year/wave": "Year/wave",
        "Source status": "Source question/codebook/raw data status",
        "Panel/repeated cross-section feasibility": "Panel feasibility status",
        "Why relevant": "Conceptual construct",
        "Limitation": "Main limitation",
        "Recommendation": "Recommended next step",
    }
    return vmaster.loc[mask, list(cols.values())].rename(columns={v: k for k, v in cols.items()})


def build_heterogeneity_table(vmaster: pd.DataFrame) -> pd.DataFrame:
    mask = (
        filter_contains(vmaster, "Candidate use", ["heterogeneity", "moderator"])
        | filter_contains(vmaster, "Heterogeneity dimension", ["baseline", "hazard", "settlement"])
    )
    df = vmaster.loc[mask].copy()
    return pd.DataFrame(
        {
            "Heterogeneity dimension": df["Heterogeneity dimension"],
            "Variable candidate": df["Analysis variable name"],
            "Dataset": df["Dataset"],
            "Year/wave": df["Year/wave"],
            "Source status": df["Source question/codebook/raw data status"],
            "Baseline/pre-treatment possibility": df["Position in Theory of Change"].apply(
                lambda x: "Use only if measured before exposure or as baseline." if "baseline" not in str(x).lower() else "Baseline candidate."
            ),
            "Panel/repeated cross-section feasibility": df["Panel feasibility status"],
            "Why relevant": df["Conceptual construct"],
            "Limitation": df["Main limitation"],
            "Recommendation": df["Recommended next step"],
        }
    )


def build_conflict_table(vmaster: pd.DataFrame) -> pd.DataFrame:
    mask = filter_contains(vmaster, "Variable group", ["conflict"]) | filter_contains(vmaster, "Analysis variable name", ["conflict", "fight"])
    df = vmaster.loc[mask].copy()
    return pd.DataFrame(
        {
            "Conflict outcome candidate": df["Analysis variable name"],
            "Dataset": df["Dataset"],
            "Year/wave": df["Year/wave"],
            "Source question status": df["Source question/codebook/raw data status"],
            "Unit of observation": "village-year / event-year where applicable",
            "Recall period": df["Main limitation"].apply(lambda x: "Requires wave-specific recall-period audit." if "recall" in str(x).lower() or x else "BELUM TERVERIFIKASI"),
            "Panel feasibility": df["Panel feasibility status"],
            "Strength": df["Suitability classification"],
            "Limitation": df["Main limitation"],
            "Recommendation": df["Recommended next step"],
        }
    )


def build_exposure_table(vmaster: pd.DataFrame) -> pd.DataFrame:
    mask = filter_contains(vmaster, "Variable group", ["earthquake exposure"]) | filter_contains(vmaster, "Candidate use", ["exposure"])
    df = vmaster.loc[mask].copy()
    return pd.DataFrame(
        {
            "Exposure candidate": df["Analysis variable name"],
            "Spatial data source": df["Dataset"],
            "Unit": df["Conceptual construct"].apply(lambda x: "village-year exposure / hazard context"),
            "Time dimension": df["Year/wave"],
            "Geographic linkage": df["Geographic linkage status"],
            "Required processing": df["Recommended next step"],
            "Strength": df["Suitability classification"],
            "Limitation": df["Main limitation"],
            "Recommendation": df["Promoter discussion note"],
        }
    )


def build_data_gaps() -> pd.DataFrame:
    rows = [
        ["PODES conflict question text/value labels by wave", "Needed to justify conflict outcome comparability.", "Partially verified from metadata/layout only.", "Exact question numbers, wording, response categories, recall period.", "High", "Manual extraction from questionnaires/layouts for 2003-2024."],
        ["PODES social capital/gotong royong items", "Needed for social-cohesion mechanism or moderator.", "Promising but not fully verified.", "Question wording, raw names, value labels, wave coverage.", "High", "Audit PODES questionnaires/layouts before using as mechanism."],
        ["SUSENAS raw microdata with ID desa", "Needed to aggregate welfare/mechanism variables and link exposure.", "User reports ID desa exists; Stage 2 did not locate raw files.", "Raw files, weights, PSU/strata, village ID format.", "High", "Locate files and run source-level inventory."],
        ["SUSENAS module comparability by year", "Needed for repeated cross-section or pseudo-panel mechanisms.", "Layout candidates visible; raw coverage not verified.", "Question wording, module changes, weights and geography.", "High", "Build SUSENAS-specific crosswalk after raw files are located."],
        ["IFLS raw/geocode/panel identifiers", "Needed for supplementary panel and social-capital mechanisms.", "Not ready in Stage 4-5.", "Raw files, panel IDs, coordinates/geocodes, wave questionnaires.", "Medium", "Use IFLS only after geocode access and coverage audit."],
        ["Spatial CRS and overlay rule", "Needed for credible exposure assignment.", "Exposure files visible and partly verified.", "CRS/projection metadata, overlay method, village base map crosswalk.", "High", "Document mean-then-max rule and match to PODES field dates."],
        ["Administrative boundary crosswalk", "Needed for all village-panel work.", "Recognized as first-order issue.", "BPS master file / 2011 base harmonization and pemekaran treatment.", "High", "Finalize base geography and many-to-one/one-to-many rules."],
        ["ACLED spatial validation", "Needed for robustness outcome after 2015.", "Exploratory only.", "Event filtering, actor coding, spatial join to desa, timing.", "Medium", "Use only as robustness once linkage is audited."],
    ]
    return pd.DataFrame(rows, columns=["Data/variable needed", "Why needed", "Current status", "Missing component", "Priority", "Recommended action"])


def build_promoter_table() -> pd.DataFrame:
    rows = [
        ["Primary outcome source", "Conflict must be observed consistently.", "PODES main; ACLED robustness only.", "Use PODES conflict as primary candidate after wording audit.", "Apakah promotor setuju PODES menjadi outcome utama meski berbasis laporan desa?"],
        ["Exposure metric", "Treatment definition drives identification.", "MMI continuous; MMI>=VI; PGA-implied MMI robustness.", "Use MMI and D_mmi6 main; PGA/PGA-implied MMI as robustness.", "Apakah MMI lebih diterima sebagai exposure utama, dengan PGA sebagai robustness?"],
        ["Mechanism data source", "Mechanisms need richer welfare/service/social-capital variables.", "PODES first; SUSENAS after raw verification; IFLS supplementary.", "Prioritize PODES mechanisms, then add SUSENAS if ID desa and weights verified.", "Apakah mechanism utama cukup PODES dulu atau langsung gabung SUSENAS?"],
        ["Social capital channel", "Can explain negative or dampening conflict effect through solidarity/common threat.", "Potential PODES/IFLS/SUSENAS proxies but not fully verified.", "Treat as candidate mechanism/moderator requiring source audit.", "Apakah social capital diposisikan sebagai mechanism, moderator, atau paper terpisah?"],
        ["Panel construction level", "Village IDs change across waves.", "Village panel possible but crosswalk risk high.", "Use harmonized village or aggregate to district if village match is weak.", "Apakah promotor menerima district-level fallback jika desa-panel terlalu noisy?"],
        ["SUSENAS use", "Useful for welfare/opportunity-cost mechanisms.", "Raw microdata not verified in inventory.", "Do not estimate until raw files, ID desa, and survey design are checked.", "Apakah promotor ingin SUSENAS sebagai core mechanism or supplementary evidence?"],
        ["IFLS use", "Panel mechanisms and geocoded exposure possible.", "Exploratory; coverage/attrition/geocode uncertain.", "Keep as supplementary validation, not core design.", "Apakah IFLS perlu masuk Paper 1 atau disimpan untuk appendix/paper lain?"],
        ["Timing and lags", "Earthquake timing must precede survey outcomes/mechanisms.", "Rulebook notes lag convention but field-date audit remains.", "Use lagged exposure and PODES field months; avoid contemporaneous bad controls.", "Apakah promotor setuju semua treatment utama dilag sesuai field-date survey?"],
    ]
    return pd.DataFrame(rows, columns=["Issue", "Why it matters", "Options", "Recommended position", "Question for promoter"])


def write_csv(df: pd.DataFrame, name: str) -> Path:
    path = TABLE_DIR / name
    df.to_csv(path, index=False, quoting=csv.QUOTE_MINIMAL)
    return path


def markdown_table(df: pd.DataFrame, cols: list[str], max_rows: int = 12) -> str:
    if df.empty:
        return "_No rows available._"
    sub = df.loc[:, [c for c in cols if c in df.columns]].head(max_rows).copy()
    for c in sub.columns:
        sub[c] = sub[c].astype(str).str.replace("\n", " ", regex=False).str.slice(0, 110)
    headers = list(sub.columns)
    rows = sub.astype(str).values.tolist()

    def esc(cell: str) -> str:
        return cell.replace("|", "\\|")

    lines = []
    lines.append("| " + " | ".join(esc(h) for h in headers) + " |")
    lines.append("| " + " | ".join("---" for _ in headers) + " |")
    for row in rows:
        lines.append("| " + " | ".join(esc(cell) for cell in row) + " |")
    return "\n".join(lines)


def write_report(
    dataset_matrix: pd.DataFrame,
    vmaster: pd.DataFrame,
    mech: pd.DataFrame,
    hetero: pd.DataFrame,
    conflict: pd.DataFrame,
    exposure: pd.DataFrame,
    gaps: pd.DataFrame,
    promoter: pd.DataFrame,
) -> Path:
    counts = vmaster["Suitability classification"].value_counts().to_dict()
    panel_counts = vmaster["Panel feasibility status"].value_counts().to_dict()
    dataset_counts = vmaster["Dataset"].value_counts().to_dict()
    ready = vmaster[vmaster["Suitability classification"].isin(["Strong candidate", "Good candidate with verification needed"])]
    most_ready = ready[
        ready["Analysis variable name"].isin(
            [
                "conflict_any",
                "conflict_intergroup",
                "conflict_warga",
                "conflict_desa",
                "conflict_suku",
                "mmi_mean",
                "D_mmi6",
                "L_D_mmi6",
                "L1_mmi_mean",
                "pga_mmi_wald",
                "D_pga_mmi6",
                "in_sample",
                "krb_risk_zone",
                "mech_ln_pop",
                "mech_ln_hh",
                "any_hh_elec",
                "heal_cntr_avail",
                "dist_district_cap",
                "mech_has_police",
            ]
        )
    ]

    md = f"""# Data Suitability Review for Research on Earthquake Exposure and Conflict

Tanggal: {TODAY}

Judul kerja: **Data Suitability Review for Research on Earthquake Exposure and Conflict: SUSENAS, PODES, IFLS, and Spatial Earthquake Data**

Status: **Stage 6 data-readiness review for promoter discussion**. Dokumen ini tidak melakukan estimasi, tidak membuat preliminary result, dan tidak menyimpulkan arah efek empiris gempa terhadap konflik. Semua rekomendasi bersifat suitability, availability, traceability, dan feasibility.

## 1. Executive Summary

- Dataset paling potensial untuk **outcome konflik** adalah **PODES**, karena memiliki kandidat variabel konflik/perkelahian/keamanan pada level desa dan dapat dikaitkan dengan exposure spasial jika crosswalk wilayah beres.
- Dataset paling potensial untuk **exposure gempa** adalah **spatial earthquake data**: MMI sebagai kandidat utama, MMI >= VI sebagai binary treatment, dan PGA/PGA-implied MMI sebagai robustness jika metadata lengkap.
- Dataset paling potensial untuk **mechanism variables** adalah **PODES** untuk tahap awal dan **SUSENAS** setelah raw microdata dengan ID desa, weights, PSU/strata, dan module comparability diverifikasi. **IFLS** masih paling aman sebagai supplementary/validation source.
- Tidak ada variabel yang boleh dianggap final sepenuhnya sebelum wording pertanyaan, kategori jawaban, raw-name mapping, missing value, dan geographic crosswalk diverifikasi.
- Stage 6 merekomendasikan strategi bertahap: mulai dari PODES + spatial exposure sebagai core design, lalu tambahkan SUSENAS/IFLS hanya setelah audit sumber data selesai.

## 2. Purpose of the Data Suitability Review

Review ini menjawab pertanyaan promotor: data apa yang tersedia atau berpotensi tersedia, variabel apa yang cocok dengan Theory of Change, dan desain data apa yang feasible sebelum estimasi dilakukan. Fokusnya adalah data readiness, bukan hasil empiris.

## 3. Current Research Status

Penelitian masih pada tahap pemetaan data dan konstruksi katalog variabel. Belum ada estimasi yang dilakukan dalam Stage 6. Beberapa file hasil estimasi lama mungkin ada di folder output, tetapi Stage 6 tidak menggunakan file tersebut untuk membuat klaim hasil.

## 4. Theory of Change Summary

Gempa bumi dapat memengaruhi konflik melalui beberapa jalur. Arah efek tidak harus selalu positif; ia dapat positif, negatif, null, atau heterogen.

Positive-effect pathways: economic grievance, resource competition, displacement and social tension, public service disruption, weakened state capacity, unequal aid allocation, and security disruption.

Negative-effect pathways: social solidarity, gotong royong, common threat, increased state presence, aid and reconstruction, opportunity suppression, and reduced conflict opportunity during recovery.

Null or ambiguous effect may occur if positive and negative mechanisms offset each other, conflict is rare/noisy, survey timing is mismatched, unit of analysis is too aggregate, or exposure variation is insufficient.

Heterogeneous effect may differ by poverty, baseline conflict, state capacity, social cohesion, aid access, infrastructure quality, urban-rural status, population density, public service access, and earthquake intensity.

## 5. Direction of Effect: Positive, Negative, Null, or Heterogeneous

Stage 6 does not infer the sign of the earthquake-conflict relationship. It only identifies the data needed to test whether the sign is positive, negative, null, or heterogeneous. Mechanism variables should therefore be framed as candidate transmission outcomes, not as confirmed explanations.

## 6. Dataset Overview

{markdown_table(dataset_matrix, dataset_matrix.columns.tolist(), max_rows=10)}

## 7. PODES Suitability Review

PODES is the leading candidate for the conflict outcome and a strong candidate for village-level mechanisms and context. It is suitable for conflict/social conflict/mass brawl, local security, public services, infrastructure, state capacity, and some social cohesion proxies. Its main risks are wording changes, response-category changes, recall-period changes, and village-code changes from pemekaran.

Recommended role: **primary outcome source and first mechanism/context source**, after manual questionnaire and raw-data verification.

## 8. SUSENAS Suitability Review

SUSENAS is best positioned as a mechanism and heterogeneity source: welfare, consumption/expenditure, poverty, employment, education, health, housing, water/electricity/sanitation, social assistance, demography, and household-level context. It is not the primary conflict outcome source. Because user reports ID desa exists, SUSENAS may be linkable to earthquake exposure, but Stage 2-5 did not yet verify raw microdata, weights, PSU/strata, and village-ID format.

Recommended role: **welfare/opportunity-cost mechanism and heterogeneity source**, not ready for estimation until source audit is complete.

## 9. IFLS Suitability Review

IFLS can be useful for household/individual panel mechanisms, migration, health, work, assets, and possibly social-capital validation if geocode/coordinates and panel IDs are available. At this stage IFLS is not ready for the core design because coverage, attrition, and geographic linkage are not yet verified.

Recommended role: **supplementary mechanism/validation source**, not core Paper 1 data yet.

## 10. Spatial Earthquake Data Suitability Review

Spatial earthquake data are the strongest candidate for exposure/treatment: continuous MMI, binary MMI >= VI, alternative thresholds, PGA/PGA-implied MMI, event timing, exposure windows, and KRB hazard context. The key requirement is a documented overlay and timing protocol: CRS, base geography, mean-then-max aggregation, lag convention, and PODES field-date alignment.

Recommended role: **primary treatment/exposure source**.

## 11. Candidate Conflict Outcome Variables

{markdown_table(conflict, ["Conflict outcome candidate", "Dataset", "Year/wave", "Panel feasibility", "Strength", "Limitation", "Recommendation"], max_rows=20)}

## 12. Candidate Earthquake Exposure Variables

{markdown_table(exposure, ["Exposure candidate", "Spatial data source", "Time dimension", "Geographic linkage", "Strength", "Required processing"], max_rows=20)}

## 13. Candidate Mechanism Variables

{markdown_table(mech, ["Mechanism pathway", "Variable candidate", "Dataset", "Year/wave", "Panel/repeated cross-section feasibility", "Why relevant", "Limitation"], max_rows=30)}

## 14. Candidate Heterogeneity Variables

{markdown_table(hetero, ["Heterogeneity dimension", "Variable candidate", "Dataset", "Year/wave", "Baseline/pre-treatment possibility", "Why relevant", "Limitation"], max_rows=25)}

## 15. Candidate Controls and Contextual Variables

Controls should be pre-treatment or slow-moving contextual variables. Do not condition on post-earthquake mechanisms such as aid, migration, employment, service disruption, or social cohesion when estimating a total effect. Candidate controls/contextual variables include baseline population, household counts, remoteness, KRB risk, pre-treatment infrastructure, pre-treatment public services, baseline poverty/welfare, and administrative geography.

## 16. Panel and Repeated Cross-Section Feasibility

Panel feasibility counts:

{panel_counts}

Suitability classification counts:

{counts}

Dataset counts:

{dataset_counts}

The strongest panel family is spatial exposure plus PODES conflict, conditional on village-code crosswalk and PODES wording/value-label verification. SUSENAS is more suitable for repeated cross-section or pseudo-panel. IFLS is potentially a household/individual panel but remains supplementary until geocode and coverage are verified.

## 17. Geographic Linkage Feasibility

All core designs require geographic harmonization. PODES villages, spatial exposure, KRB, ACLED validation, SUSENAS aggregates, and IFLS geocodes must be linked to a consistent base geography. Pemekaran and boundary changes are first-order risks.

## 18. Data Gaps and Documents Still Needed

{markdown_table(gaps, gaps.columns.tolist(), max_rows=20)}

## 19. Recommended Data Strategy for Promoter Discussion

1. Use **PODES** as the primary candidate source for conflict outcome.
2. Use **spatial earthquake data** as the primary candidate source for treatment/exposure.
3. Use **PODES mechanisms first** because they are closest to the village-panel unit.
4. Add **SUSENAS mechanisms** after raw microdata, ID desa, and survey design variables are verified.
5. Treat **IFLS** as supplementary mechanism/validation evidence until coverage, attrition, and geocode are verified.
6. Keep mechanism variables as outcomes in mechanism regressions, not as controls in the main total-effect specification.
7. Prefer baseline heterogeneity variables for moderation.

## 20. Key Questions for Promoters

{markdown_table(promoter, promoter.columns.tolist(), max_rows=20)}

## 21. Recommended Next Steps

1. Manual audit of PODES conflict questions for all target waves.
2. Audit PODES social-capital/gotong-royong and public-service mechanism items.
3. Locate and inventory SUSENAS raw files with ID desa, weights, PSU, and strata.
4. Decide whether IFLS is core, supplementary, or deferred.
5. Finalize spatial exposure metadata and geographic crosswalk.
6. After promoter feedback, proceed to Stage 7 only if requested.

## Appendix A. Most Ready Variables for Discussion

{markdown_table(most_ready, ["Analysis variable name", "Dataset", "Variable group", "Candidate use", "Suitability classification", "Panel feasibility status", "Recommended next step"], max_rows=40)}

## Appendix B. Output Tables Produced

- `stage6_dataset_suitability_matrix.csv`
- `stage6_variable_suitability_master.csv`
- `stage6_mechanism_variable_suitability.csv`
- `stage6_heterogeneity_variable_suitability.csv`
- `stage6_conflict_outcome_data_suitability.csv`
- `stage6_earthquake_exposure_data_suitability.csv`
- `stage6_data_gaps_for_promoter.csv`
- `stage6_promoter_discussion_table.csv`

"""
    path = DRAFT_DIR / "stage6_data_suitability_review_for_promoter.md"
    path.write_text(md, encoding="utf-8")
    return path


def paragraph_pdf(pdf_path: Path, markdown_path: Path) -> None:
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    except ModuleNotFoundError:
        import subprocess

        cmd = [
            "pandoc",
            str(markdown_path),
            "-o",
            str(pdf_path),
            "--pdf-engine=xelatex",
            "-V",
            "geometry:margin=0.7in",
            "-V",
            "fontsize=10pt",
            "-V",
            "mainfont=Helvetica",
            "--toc",
            "--number-sections",
        ]
        subprocess.run(cmd, check=True)
        return

    text = markdown_path.read_text(encoding="utf-8")
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=1.6 * cm,
        leftMargin=1.6 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title="Stage 6 Data Suitability Review",
    )
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="SmallBody",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=8.8,
            leading=11,
            spaceAfter=5,
            alignment=TA_LEFT,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SmallMono",
            parent=styles["Code"],
            fontName="Courier",
            fontSize=7,
            leading=8,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="HeadingOne",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=17,
            spaceBefore=8,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="HeadingTwo",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=14,
            spaceBefore=7,
            spaceAfter=5,
        )
    )

    story = []
    table_lines = []

    def flush_table():
        nonlocal table_lines
        if not table_lines:
            return
        rows = []
        for line in table_lines:
            if set(line.strip()) <= {"|", "-", ":", " "}:
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) > 1:
                rows.append([Paragraph(c[:180], styles["SmallBody"]) for c in cells])
        if rows:
            widths = [16.8 * cm / len(rows[0])] * len(rows[0])
            tbl = Table(rows, colWidths=widths, repeatRows=1)
            tbl.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF0F6")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
                        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 3),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                        ("TOPPADDING", (0, 0), (-1, -1), 3),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ]
                )
            )
            story.append(tbl)
            story.append(Spacer(1, 6))
        table_lines = []

    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("|"):
            table_lines.append(line)
            continue
        flush_table()
        if not line:
            story.append(Spacer(1, 4))
            continue
        if line.startswith("# "):
            story.append(Paragraph(line[2:], styles["Title"]))
            story.append(Spacer(1, 8))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["HeadingOne"]))
        elif line.startswith("### "):
            story.append(Paragraph(line[4:], styles["HeadingTwo"]))
        elif line.startswith("- "):
            story.append(Paragraph("&#8226; " + line[2:], styles["SmallBody"]))
        elif line[:2].isdigit() and ". " in line[:5]:
            story.append(Paragraph(line, styles["SmallBody"]))
        elif line.startswith("{") and line.endswith("}"):
            wrapped = "<br/>".join(textwrap.wrap(line, width=105))
            story.append(Paragraph(wrapped, styles["SmallMono"]))
        else:
            story.append(Paragraph(line.replace("**", ""), styles["SmallBody"]))
    flush_table()
    doc.build(story)


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    DRAFT_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    master = read_csv_required("stage5_panel_feasibility_master.csv")
    if master.empty:
        raise FileNotFoundError("stage5_panel_feasibility_master.csv is required for Stage 6.")

    dataset_matrix = build_dataset_matrix(master)
    vmaster = build_master_suitability(master)
    mech = build_mechanism_table(vmaster)
    hetero = build_heterogeneity_table(vmaster)
    conflict = build_conflict_table(vmaster)
    exposure = build_exposure_table(vmaster)
    gaps = build_data_gaps()
    promoter = build_promoter_table()

    outputs = {
        "stage6_dataset_suitability_matrix.csv": dataset_matrix,
        "stage6_variable_suitability_master.csv": vmaster,
        "stage6_mechanism_variable_suitability.csv": mech,
        "stage6_heterogeneity_variable_suitability.csv": hetero,
        "stage6_conflict_outcome_data_suitability.csv": conflict,
        "stage6_earthquake_exposure_data_suitability.csv": exposure,
        "stage6_data_gaps_for_promoter.csv": gaps,
        "stage6_promoter_discussion_table.csv": promoter,
    }
    for name, df in outputs.items():
        write_csv(df, name)

    md_path = write_report(dataset_matrix, vmaster, mech, hetero, conflict, exposure, gaps, promoter)
    pdf_path = DRAFT_DIR / "stage6_data_suitability_review_for_promoter.pdf"
    paragraph_pdf(pdf_path, md_path)

    log = LOG_DIR / "stage6_data_suitability_review_log.txt"
    log.write_text(
        "\n".join(
            [
                f"Stage 6 completed: {TODAY}",
                f"Rows in master suitability table: {len(vmaster)}",
                f"Mechanism rows: {len(mech)}",
                f"Heterogeneity rows: {len(hetero)}",
                f"Conflict rows: {len(conflict)}",
                f"Exposure rows: {len(exposure)}",
                f"PDF: {pdf_path}",
                "No estimation was performed.",
                "No raw data were modified.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    print(log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
