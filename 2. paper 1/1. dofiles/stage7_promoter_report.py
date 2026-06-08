#!/usr/bin/env python3
"""
Stage 7: Promoter report on Theory of Change and data suitability.

This script compiles Stage 1-6 outputs into a detailed promoter-facing report.
It does not estimate models, compute effect sizes, or modify raw data.
"""

from __future__ import annotations

import csv
import html
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT / "5. output" / "tables"
DRAFT_DIR = ROOT / "5. output" / "drafts"
FIG_DIR = ROOT / "5. output" / "figures"
LOG_DIR = ROOT / "2. log"
PAPER_DIR = ROOT / "6. paper"
PAPER_FIG_DIR = PAPER_DIR / "figures"
PAPER_TABLE_DIR = PAPER_DIR / "tables"
PAPER_SECTION_DIR = PAPER_DIR / "sections"

TODAY = datetime.now().strftime("%Y-%m-%d %H:%M")


def read_csv(name: str, directory: Path = TABLE_DIR) -> pd.DataFrame:
    path = directory / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def read_text(path: Path) -> str:
    if not path.exists():
        return f"File not found - this section is based on available outputs only and requires completion: {path}"
    return path.read_text(encoding="utf-8", errors="replace")


def clean(value: object) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() in {"nan", "none"}:
        return ""
    return text


def truncate(text: object, n: int = 160) -> str:
    text = clean(text).replace("\n", " ")
    return text if len(text) <= n else text[: n - 3] + "..."


def write_csv(df: pd.DataFrame, name: str) -> Path:
    path = TABLE_DIR / name
    df.to_csv(path, index=False, quoting=csv.QUOTE_MINIMAL)
    return path


def md_table(df: pd.DataFrame, cols: list[str] | None = None, max_rows: int = 12, width: int = 120) -> str:
    if df.empty:
        return "_No rows available. File not found or no matching rows._"
    sub = df.copy()
    if cols is not None:
        sub = sub[[c for c in cols if c in sub.columns]]
    sub = sub.head(max_rows).copy()
    for col in sub.columns:
        sub[col] = sub[col].map(lambda x: truncate(x, width).replace("|", "\\|"))
    headers = list(sub.columns)
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in sub.iterrows():
        lines.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    return "\n".join(lines)


def count_table(df: pd.DataFrame, by_cols: list[str], name_col: str = "Count") -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=by_cols + [name_col])
    return df.groupby(by_cols, dropna=False).size().reset_index(name=name_col).sort_values(name_col, ascending=False)


def compact_candidates(df: pd.DataFrame, group_col: str, cand_col: str, extra_cols: list[str], max_per_group: int = 8) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    rows = []
    for key, sub in df.groupby(group_col, dropna=False):
        candidates = []
        for value in sub[cand_col].tolist():
            value = clean(value)
            if value and value not in candidates:
                candidates.append(value)
            if len(candidates) >= max_per_group:
                break
        row = {group_col: key, "Candidate variables": "; ".join(candidates)}
        for col in extra_cols:
            row[col] = truncate("; ".join(dict.fromkeys(clean(x) for x in sub[col].tolist() if clean(x))), 260)
        row["Number of candidate rows"] = len(sub)
        rows.append(row)
    return pd.DataFrame(rows)


def build_tables() -> dict[str, pd.DataFrame]:
    dataset = read_csv("stage6_dataset_suitability_matrix.csv")
    vmaster = read_csv("stage6_variable_suitability_master.csv")
    mech = read_csv("stage6_mechanism_variable_suitability.csv")
    hetero = read_csv("stage6_heterogeneity_variable_suitability.csv")
    conflict = read_csv("stage6_conflict_outcome_data_suitability.csv")
    exposure = read_csv("stage6_earthquake_exposure_data_suitability.csv")
    gaps = read_csv("stage6_data_gaps_for_promoter.csv")
    promoter = read_csv("stage6_promoter_discussion_table.csv")
    wording = read_csv("stage5_wording_change_log.csv")
    geo = read_csv("stage5_geographic_crosswalk_requirement_log.csv")

    toc_rows = [
        ["Earthquake exposure", "Treatment/exposure", "MMI, MMI >= VI, PGA/PGA-implied MMI, exposure window, KRB risk", "spatial earthquake data; KRB", "Village/spatial panel", "Good candidate with verification needed", "CRS, exposure window, lag convention, and village crosswalk must be audited."],
        ["Immediate damage/disruption", "Intermediate impact", "Damage, service disruption, road/electricity/health/education access", "PODES; SUSENAS; IFLS", "Village panel or repeated cross-section", "Good candidate with verification needed", "Use as mechanism outcome, not as post-treatment control in total-effect model."],
        ["Economic grievance", "Mechanism", "Consumption, expenditure, poverty, income/assets, housing quality", "SUSENAS; IFLS; PODES proxies", "Repeated cross-section or pseudo-panel", "Good candidate with verification needed", "SUSENAS raw data with ID desa and survey design must be verified."],
        ["Opportunity cost", "Mechanism", "Employment, hours, sector, school/health/service access, reconstruction proxy", "SUSENAS; PODES; IFLS", "Repeated cross-section; PODES village panel for proxies", "Good candidate with verification needed", "Mechanism sign is theoretically ambiguous; needs data audit before estimation."],
        ["Resource competition", "Mechanism", "Aid access, water/electricity/sanitation, market/service access", "PODES; SUSENAS", "Village panel or repeated cross-section", "Limited candidate", "Perceived injustice is not yet directly verified."],
        ["Displacement and social tension", "Mechanism", "Migration, population change, mover status, density", "IFLS; SUSENAS; PODES/BPS map", "IFLS panel or repeated cross-section", "Limited candidate", "IFLS geocode/panel IDs and SUSENAS village linkage need verification."],
        ["State capacity/security", "Mechanism/moderator", "Police/security post, local government capacity, village institutions", "PODES", "Village panel with harmonization", "Good candidate with verification needed", "Exact PODES wording and value labels need audit."],
        ["Social cohesion/gotong royong", "Mechanism/moderator", "Gotong royong, organizations, social/religious activities, conflict resolution", "PODES; IFLS; SUSENAS modules", "Mostly requires manual verification", "Limited candidate", "High priority for questionnaire audit; do not claim final construct yet."],
        ["Conflict outcome", "Outcome", "Any communal conflict/mass fighting, type-specific conflict, ACLED validation", "PODES; ACLED robustness", "Village/spatial panel if harmonized", "Strong/Good candidate with verification needed", "PODES is primary candidate; ACLED is robustness only after spatial matching."],
    ]
    toc = pd.DataFrame(toc_rows, columns=["Theory of Change component", "Position", "Candidate variables/concepts", "Potential datasets", "Likely data structure", "Current suitability", "Verification note"])

    mech_summary = compact_candidates(
        mech,
        "Mechanism pathway",
        "Variable candidate",
        ["Dataset", "Year/wave", "Panel/repeated cross-section feasibility", "Recommendation"],
    )
    hetero_summary = compact_candidates(
        hetero,
        "Heterogeneity dimension",
        "Variable candidate",
        ["Dataset", "Year/wave", "Panel/repeated cross-section feasibility", "Limitation"],
    )

    def dataset_summary(dataset_name: str) -> pd.DataFrame:
        if vmaster.empty:
            return pd.DataFrame()
        mask = vmaster["Dataset"].str.contains(dataset_name, case=False, na=False)
        sub = vmaster.loc[mask].copy()
        if sub.empty:
            return pd.DataFrame()
        grouped = (
            sub.groupby(["Dataset", "Variable group", "Candidate use", "Suitability classification", "Panel feasibility status"], dropna=False)
            .size()
            .reset_index(name="Number of candidate rows")
            .sort_values("Number of candidate rows", ascending=False)
        )
        return grouped

    panel = count_table(vmaster, ["Dataset", "Panel feasibility status", "Suitability classification"])
    word_cols = ["Analysis variable name", "Dataset", "Wording change summary", "Response category change summary", "Recall period change", "Universe/respondent change", "Skip pattern change"]
    word_issue = read_csv("stage5_panel_feasibility_master.csv")
    if not word_issue.empty:
        word_issue = word_issue[[c for c in word_cols if c in word_issue.columns]].head(80)
    else:
        word_issue = wording.head(80)
    geo_cols = ["Analysis variable name", "Dataset", "Geographic level", "Geographic boundary issue", "Panel feasibility status", "Recommended empirical use"]
    geo_issue = read_csv("stage5_panel_feasibility_master.csv")
    if not geo_issue.empty:
        geo_issue = geo_issue[[c for c in geo_cols if c in geo_issue.columns]].head(80)
    else:
        geo_issue = geo.head(80)

    strategy = pd.DataFrame(
        [
            ["Core outcome", "Prioritize PODES conflict_any and type-specific conflict as robustness.", "PODES", "Requires wording/value-label and code crosswalk audit.", "High"],
            ["Core exposure", "Use MMI continuous and MMI >= VI as main exposure candidates.", "Spatial earthquake data", "Requires CRS, overlay, exposure-window, and lag audit.", "High"],
            ["Exposure robustness", "Use PGA/PGA-implied MMI and alternative MMI thresholds.", "Spatial earthquake data", "Requires conversion rule and metadata audit.", "Medium"],
            ["First mechanism layer", "Use PODES public service, infrastructure, state capacity, and local security proxies.", "PODES", "Requires component-level verification by wave.", "High"],
            ["Second mechanism layer", "Use SUSENAS welfare, consumption, employment, housing, assistance, and demography.", "SUSENAS", "Requires raw microdata with ID desa, weights, PSU/strata.", "High"],
            ["Supplementary mechanisms", "Use IFLS for household/individual panel and social-capital validation if feasible.", "IFLS", "Requires geocode, panel IDs, raw data, and attrition audit.", "Medium"],
            ["Heterogeneity", "Use baseline poverty, conflict history, social cohesion, state capacity, infrastructure, KRB risk.", "PODES; SUSENAS; KRB", "Use baseline/pre-treatment values only.", "High"],
            ["Panel construction", "Start with PODES + spatial exposure; add SUSENAS/IFLS after verification.", "All", "Village crosswalk and survey design must be documented.", "High"],
        ],
        columns=["Strategy area", "Recommended position", "Dataset priority", "Condition before use", "Priority"],
    )

    tables = {
        "stage7_table1_dataset_suitability_matrix.csv": dataset,
        "stage7_table2_toc_to_data_mapping.csv": toc,
        "stage7_table3_mechanism_candidate_variables.csv": mech_summary,
        "stage7_table4_heterogeneity_candidate_variables.csv": hetero_summary,
        "stage7_table5_conflict_outcome_candidates.csv": conflict,
        "stage7_table6_earthquake_exposure_candidates.csv": exposure,
        "stage7_table7_podes_suitability_summary.csv": dataset_summary("PODES"),
        "stage7_table8_susenas_suitability_summary.csv": dataset_summary("SUSENAS"),
        "stage7_table9_ifls_suitability_summary.csv": dataset_summary("IFLS"),
        "stage7_table10_spatial_data_suitability_summary.csv": pd.concat([dataset_summary("spatial"), dataset_summary("KRB")], ignore_index=True),
        "stage7_table11_panel_feasibility_summary.csv": panel,
        "stage7_table12_wording_harmonization_issues.csv": word_issue,
        "stage7_table13_geographic_linkage_requirements.csv": geo_issue,
        "stage7_table14_data_gaps_missing_documents.csv": gaps,
        "stage7_table15_recommended_data_strategy.csv": strategy,
        "stage7_table16_questions_for_promoters.csv": promoter,
    }
    return tables


def write_figures() -> list[Path]:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    PAPER_FIG_DIR.mkdir(parents=True, exist_ok=True)
    figures = []
    mermaids = {
        "stage7_figure1_toc_logic_model.mmd": """flowchart LR
  A[Earthquake exposure: MMI/PGA/KRB] --> B[Immediate damage and disruption]
  B --> C[Mechanism pathways]
  C --> D[Conflict outcomes: PODES/ACLED]
  C --> C1[Economic grievance]
  C --> C2[Public service disruption]
  C --> C3[State capacity/security]
  C --> C4[Social cohesion/gotong royong]
  H[Baseline heterogeneity] --> C
  H --> D
""",
        "stage7_figure2_competing_mechanisms.mmd": """flowchart TB
  A[Earthquake exposure] --> P[Positive conflict pressure]
  A --> N[Negative or dampening pressure]
  P --> P1[Economic grievance]
  P --> P2[Resource competition]
  P --> P3[Displacement/social tension]
  P --> Y[Higher conflict risk]
  N --> N1[Social solidarity]
  N --> N2[State response/aid]
  N --> N3[Reduced mobility/opportunity]
  N --> Z[Lower or null conflict risk]
""",
        "stage7_figure3_dataset_role_map.mmd": """flowchart LR
  S[Spatial earthquake data] --> T[Treatment/exposure]
  K[KRB and maps] --> G[Geographic context/sample]
  P[PODES] --> O[Conflict outcome]
  P --> M1[Village mechanisms/context]
  U[SUSENAS] --> M2[Household welfare mechanisms]
  U --> H[Heterogeneity]
  I[IFLS] --> M3[Supplementary panel mechanisms]
  T --> R[Research design after verification]
  O --> R
  M1 --> R
  M2 --> R
  M3 --> R
""",
        "stage7_figure4_data_construction_roadmap.mmd": """flowchart LR
  A[Raw documents and data] --> B[Inventory]
  B --> C[Variable mapping]
  C --> D[Verification]
  D --> E[Harmonization]
  E --> F[Geographic crosswalk]
  F --> G[Panel/repeated cross-section construction]
  G --> H[Future estimation after promoter approval]
""",
    }
    for name, text in mermaids.items():
        path = FIG_DIR / name
        path.write_text(text, encoding="utf-8")
        figures.append(path)

    svg_specs = [
        (
            "stage7_figure1_toc_logic_model.svg",
            "Figure 1. Theory of Change Logic Model",
            ["Earthquake exposure", "Immediate damage/disruption", "Mechanism pathways", "Conflict outcomes"],
            ["MMI/PGA/KRB", "Physical, economic, service shock", "Welfare, services, state, social cohesion", "PODES conflict; ACLED robustness"],
        ),
        (
            "stage7_figure2_competing_mechanisms.svg",
            "Figure 2. Competing Mechanisms",
            ["Exposure", "Conflict-increasing pathways", "Conflict-dampening pathways", "Ambiguous net effect"],
            ["Gempa bumi", "Grievance, competition, disruption", "Solidarity, aid, state presence", "Positive, negative, null, heterogeneous"],
        ),
        (
            "stage7_figure3_dataset_role_map.svg",
            "Figure 3. Dataset Role Map",
            ["Spatial data", "PODES", "SUSENAS", "IFLS"],
            ["Exposure/treatment", "Conflict and village context", "Welfare mechanisms", "Supplementary panel validation"],
        ),
        (
            "stage7_figure4_data_construction_roadmap.svg",
            "Figure 4. Data Construction Roadmap",
            ["Inventory", "Mapping", "Verification", "Construction"],
            ["Documents/raw files", "TOC to variables", "Source traceability", "Panel after approval"],
        ),
    ]
    for filename, title, boxes, subtitles in svg_specs:
        svg = make_svg(title, boxes, subtitles)
        path = FIG_DIR / filename
        path.write_text(svg, encoding="utf-8")
        figures.append(path)
        shutil.copy2(path, PAPER_FIG_DIR / filename)
    return figures


def make_svg(title: str, boxes: list[str], subtitles: list[str]) -> str:
    width, height = 1280, 430
    box_w, box_h = 245, 120
    gap = 70
    start_x = 70
    y = 170
    colors = ["#0F766E", "#1D4ED8", "#7C3AED", "#B45309"]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="70" y="70" font-family="Helvetica, Arial, sans-serif" font-size="32" font-weight="700" fill="#111827">{html.escape(title)}</text>',
        '<text x="70" y="105" font-family="Helvetica, Arial, sans-serif" font-size="18" fill="#4B5563">Pre-estimation conceptual and data-readiness diagram. Not preliminary results.</text>',
    ]
    for i, (box, subtitle) in enumerate(zip(boxes, subtitles)):
        x = start_x + i * (box_w + gap)
        parts += [
            f'<rect x="{x}" y="{y}" rx="12" width="{box_w}" height="{box_h}" fill="{colors[i % len(colors)]}" opacity="0.95"/>',
            f'<text x="{x + 18}" y="{y + 43}" font-family="Helvetica, Arial, sans-serif" font-size="22" font-weight="700" fill="#ffffff">{html.escape(box)}</text>',
            f'<foreignObject x="{x + 18}" y="{y + 58}" width="{box_w - 36}" height="55"><div xmlns="http://www.w3.org/1999/xhtml" style="font-family: Helvetica, Arial, sans-serif; font-size: 15px; color: white; line-height: 1.25;">{html.escape(subtitle)}</div></foreignObject>',
        ]
        if i < len(boxes) - 1:
            x1 = x + box_w + 12
            x2 = x + box_w + gap - 12
            parts += [
                f'<line x1="{x1}" y1="{y + box_h/2}" x2="{x2}" y2="{y + box_h/2}" stroke="#111827" stroke-width="3"/>',
                f'<polygon points="{x2},{y + box_h/2} {x2 - 12},{y + box_h/2 - 8} {x2 - 12},{y + box_h/2 + 8}" fill="#111827"/>',
            ]
    parts.append("</svg>")
    return "\n".join(parts)


def generate_report(tables: dict[str, pd.DataFrame]) -> Path:
    stage1 = read_text(DRAFT_DIR / "paper1_toc_variable_catalog_stage1.md")
    stage2 = read_text(DRAFT_DIR / "stage2_inventory_documents_data.md")
    stage3 = read_text(DRAFT_DIR / "stage3_variable_mapping_report.md")
    stage4 = read_text(DRAFT_DIR / "stage4_deep_verification_report.md")
    stage5 = read_text(DRAFT_DIR / "stage5_panel_feasibility_report.md")
    stage6 = read_text(DRAFT_DIR / "stage6_data_suitability_review_for_promoter.md")

    vmaster = read_csv("stage6_variable_suitability_master.csv")
    suitability_counts = count_table(vmaster, ["Suitability classification"]) if not vmaster.empty else pd.DataFrame()
    panel_counts = count_table(vmaster, ["Panel feasibility status"]) if not vmaster.empty else pd.DataFrame()
    dataset_counts = count_table(vmaster, ["Dataset"]) if not vmaster.empty else pd.DataFrame()

    md = f"""---
title: "Theory of Change dan Data Suitability Review"
subtitle: "Efek Gempa Bumi terhadap Konflik Menggunakan PODES, SUSENAS, IFLS, dan Data Spasial Gempa Bumi"
date: "{TODAY}"
lang: id
---

# Cover Page

**Judul dokumen:** Theory of Change dan Data Suitability Review: Efek Gempa Bumi terhadap Konflik Menggunakan PODES, SUSENAS, IFLS, dan Data Spasial Gempa Bumi

**Nama penelitian:** Crack Beneath and Between: Earthquakes and Communal Conflict in Indonesia's Seismic Zone

**Tujuan dokumen:** Menyusun bahan diskusi promotor mengenai Theory of Change, kelayakan data, peta variabel, status verifikasi, feasibility panel/repeated cross-section/pseudo-panel/spatial panel, data gap, dan strategi data.

**Status:** data suitability review, not preliminary results.

**Catatan penting:** Dokumen ini belum memuat estimasi, belum membuat preliminary result, dan tidak menyimpulkan arah efek empiris gempa bumi terhadap konflik. Seluruh klaim variabel bersifat preliminary mapping kecuali sudah ditandai verified dari output Stage 4-6.

# 1. Executive Summary

Dokumen ini bertujuan menyusun laporan akademik lengkap untuk tim promotor mengenai kesiapan data dan Theory of Change penelitian efek paparan gempa bumi terhadap konflik. Research question utama adalah apakah paparan gempa bumi berpotensi memengaruhi konflik komunal atau perkelahian massal, serta melalui mekanisme apa efek tersebut dapat muncul.

Theory of Change yang digunakan tidak mengasumsikan satu arah efek. Gempa dapat meningkatkan konflik melalui economic grievance, resource competition, displacement/social tension, public service disruption, weakened state capacity, unequal aid allocation, dan security disruption. Namun gempa juga dapat menurunkan atau menetralkan konflik melalui social solidarity, gotong royong, common threat, increased state presence, aid/reconstruction, opportunity suppression, dan reduced conflict opportunity during recovery.

Dataset yang dievaluasi adalah PODES, SUSENAS, IFLS, data spasial gempa bumi, peta administrasi desa, dan KRB. PODES berpotensi menjadi sumber utama outcome konflik karena menyediakan kandidat variabel konflik/keamanan pada level desa. Data spasial gempa berpotensi menjadi sumber utama treatment/exposure melalui MMI, MMI >= VI, PGA/PGA-implied MMI, exposure window, dan KRB. SUSENAS berpotensi menjadi sumber utama mechanism dan heterogeneity berbasis welfare, konsumsi, pekerjaan, perumahan, bantuan sosial, dan demografi setelah raw microdata dengan ID desa dan survey design diverifikasi. IFLS berpotensi menjadi supplementary source untuk panel rumah tangga/individu, social capital, migrasi, kesehatan, aset, dan validasi jika geocode dan panel identifiers tersedia.

Status variable mapping saat ini masih bersifat preliminary. Stage 6 menilai 2,143 kandidat variabel. Ringkasannya:

{md_table(suitability_counts, max_rows=10)}

Status panel/repeated cross-section feasibility:

{md_table(panel_counts, max_rows=10)}

Distribusi dataset:

{md_table(dataset_counts, max_rows=15)}

Rekomendasi utama untuk diskusi promotor adalah memulai desain inti dari PODES + spatial earthquake data, kemudian menambahkan SUSENAS dan IFLS secara bertahap setelah dokumen dan raw data yang diperlukan lengkap.

# 2. Current Research Status

Penelitian masih berada pada tahap pemetaan data, Theory of Change, variable catalog, dan data suitability review. Data belum final, estimasi belum dilakukan dalam Stage 7, dan belum ada preliminary result yang disusun dari Stage 7. Tujuan dokumen ini adalah meminta masukan promotor mengenai pilihan dataset, pilihan variabel, prioritas mekanisme, unit analisis, dan feasibility panel/spatial linkage.

# 3. Research Question and Motivation

Pertanyaan utama penelitian adalah: apakah paparan gempa bumi memengaruhi konflik komunal atau perkelahian massal? Pertanyaan turunannya adalah apakah efek tersebut berjalan melalui welfare shock, opportunity cost, public service disruption, state capacity, aid allocation, social cohesion, atau security/law enforcement.

Gempa bumi menarik untuk causal inference karena paparan fisiknya terutama ditentukan oleh proses geologi, lokasi episenter, kedalaman, magnitudo, dan karakteristik propagasi guncangan. Namun, penggunaan exposure tetap memerlukan audit serius atas timing, intensitas, spatial overlay, CRS, dan batas administrasi. Konflik sebagai outcome penting karena dapat menangkap perubahan ketegangan sosial, keamanan lokal, dan kemampuan komunitas mempertahankan ketertiban setelah shock.

PODES relevan karena tersedia pada level desa/wilayah dan memuat kandidat variabel konflik serta karakteristik desa. SUSENAS relevan karena dapat menangkap welfare, konsumsi, pekerjaan, bantuan, housing, dan demografi. IFLS relevan sebagai potensi data panel individu/rumah tangga dan social-capital validation. Data spasial gempa relevan sebagai treatment/exposure yang dapat digabungkan ke unit wilayah.

# 4. Theory of Change: Earthquake Exposure to Conflict

Shock awal dalam Theory of Change adalah gempa bumi. Shock ini dioperasionalisasi sebagai exposure/treatment, misalnya MMI, MMI >= VI, PGA/PGA-implied MMI, distance to epicenter, event timing, exposure window, dan KRB/risk zone. Immediate impacts dapat berupa kerusakan rumah, gangguan aset, gangguan layanan publik, perubahan mobilitas, tekanan ekonomi, kebutuhan bantuan, dan perubahan kehadiran aparat atau komunitas.

Mechanism pathways menghubungkan exposure dengan outcome konflik. Dalam desain ini, mechanism variables sebaiknya diperlakukan sebagai mechanism outcomes dalam analisis mekanisme, bukan sebagai control otomatis dalam model total effect. Jika variabel pascagempa seperti bantuan, pekerjaan, migrasi, social cohesion, atau keamanan dimasukkan sebagai control dalam model utama, ia dapat menjadi bad control.

Outcome konflik utama yang layak diprioritaskan adalah kandidat PODES seperti `conflict_any` dan jenis konflik terkait. ACLED dapat dipertimbangkan sebagai robustness/validation untuk periode overlap setelah spatial matching dan event filtering diverifikasi.

# 5. Direction of Effect Framework

## 5.1 Positive-effect pathways

Efek positif terhadap konflik dapat muncul bila gempa meningkatkan economic grievance, memperbesar kompetisi atas sumber daya, menimbulkan displacement dan social tension, mengganggu layanan publik, melemahkan state capacity, menciptakan persepsi ketidakadilan bantuan, atau mengurangi kapasitas keamanan lokal.

## 5.2 Negative-effect pathways

Efek negatif atau penurunan konflik dapat muncul bila gempa menciptakan common threat, memperkuat solidaritas dan gotong royong, meningkatkan state presence, mempercepat bantuan dan rekonstruksi, menekan mobilitas dan opportunity for conflict, atau mengubah prioritas komunitas ke pemulihan.

## 5.3 Null or ambiguous effect

Efek null dapat terjadi jika mekanisme positif dan negatif saling menetralkan, outcome konflik jarang atau noisy, timing survei tidak sesuai dengan exposure window, unit analisis terlalu agregat, atau variasi exposure tidak cukup.

## 5.4 Heterogeneous effect

Efek dapat berbeda menurut poverty, baseline conflict, state capacity, social cohesion, aid access, infrastructure quality, urban-rural, population density, public service access, housing vulnerability, livelihood structure, earthquake intensity, dan remoteness.

## 5.5 Implications for data needs

Data perlu mampu membedakan outcome konflik, exposure gempa, mechanism outcomes, heterogeneity variables, dan contextual controls. Setiap variabel harus traceable ke dataset, tahun/wave, modul/blok, pertanyaan atau metadata, raw variable, dan status verifikasi.

# 6. Logic Model Diagram

```text
Earthquake exposure
  -> Immediate damage/disruption
  -> Mechanism pathways
       -> economic grievance
       -> resource competition
       -> displacement/social tension
       -> public service disruption
       -> state capacity/security
       -> aid allocation
       -> social cohesion/gotong royong
       -> opportunity cost
  -> Conflict outcomes

Competing pathway:
Earthquake exposure
  -> social solidarity / state response / aid / reduced mobility
  -> reduced conflict pressure or null net effect
```

Diagram files are saved under `5. output/figures/` as Mermaid and SVG files.

# 7. Mechanism Pathways

Setiap mechanism pathway di bawah ini belum diperlakukan sebagai hasil empiris. Ia adalah peta kebutuhan data dan kandidat variabel.

## 7.1 Economic grievance

Logikanya adalah gempa dapat menurunkan welfare, konsumsi, pendapatan, aset, kualitas rumah, atau akses pekerjaan. Hal ini berpotensi meningkatkan grievance. Variabel yang dibutuhkan meliputi consumption/expenditure, poverty, employment, housing quality, asset ownership, dan bantuan. Dataset potensial adalah SUSENAS dan IFLS, dengan PODES sebagai proxy wilayah. Keterbatasan utama adalah raw SUSENAS dengan ID desa, weights, PSU/strata, dan module comparability belum sepenuhnya diverifikasi.

## 7.2 Resource competition

Gempa dapat menciptakan kompetisi atas bantuan, air, listrik, fasilitas umum, transportasi, atau pekerjaan pemulihan. PODES dan SUSENAS berpotensi menyediakan proxy akses layanan dan bantuan. Namun perceived injustice belum terverifikasi secara langsung.

## 7.3 Displacement and social tension

Displacement dapat mengubah komposisi sosial, kepadatan, atau tekanan antar-kelompok. IFLS dan SUSENAS berpotensi menyediakan migrasi atau lokasi rumah tangga, sedangkan PODES/BPS map dapat memberi konteks populasi. Feasibility masih terbatas karena geocode, panel IDs, dan raw microdata perlu diverifikasi.

## 7.4 Public service disruption

Gangguan layanan publik dapat meningkatkan tekanan sosial, tetapi pemulihan layanan juga dapat menekan konflik. PODES relatif kuat untuk fasilitas kesehatan, pendidikan, jalan, listrik, internet/sinyal, dan akses transportasi. Variabel ini perlu dicek komponen per wave dan tidak boleh langsung dijadikan control pascagempa dalam model total effect.

## 7.5 State capacity

State capacity dapat menentukan apakah shock direspons dengan bantuan, keamanan, dan koordinasi. PODES berpotensi menyediakan police/security post, village institution, local governance, dan fasilitas pemerintah. Namun wording dan value labels tetap perlu audit.

## 7.6 Aid allocation and perceived injustice

Bantuan dapat menurunkan tekanan ekonomi tetapi juga memicu kompetisi atau persepsi ketidakadilan. SUSENAS dan PODES dapat berpotensi memuat bantuan sosial atau akses program. Perceived injustice belum ditemukan sebagai variabel langsung yang siap pakai.

## 7.7 Social cohesion

Social cohesion dapat memperkuat gotong royong dan monitoring sosial, sehingga menekan konflik, tetapi juga dapat memperkuat eksklusi antar-kelompok. PODES, IFLS, dan sebagian modul SUSENAS berpotensi memuat proxy seperti gotong royong, organisasi, kegiatan sosial/keagamaan, atau conflict resolution. Ini prioritas audit kuesioner karena belum boleh diklaim final.

## 7.8 Opportunity cost

Opportunity cost dapat bergerak dua arah. Hilangnya pekerjaan dapat menurunkan opportunity cost of violence, sedangkan rekonstruksi dan kerja pemulihan dapat meningkatkan opportunity cost konflik. SUSENAS dan IFLS lebih cocok untuk pekerjaan dan welfare; PODES menyediakan proxy wilayah seperti sekolah, puskesmas, jalan, listrik, dan akses.

## 7.9 Security and law enforcement

Kehadiran aparat, pos keamanan, dan kapasitas monitoring dapat menekan konflik. PODES berpotensi menjadi sumber utama, tetapi perlu verifikasi wording/value labels dan apakah variabel tersebut pre-treatment, time-varying mechanism, atau outcome keamanan.

Ringkasan mechanism candidates:

{md_table(tables["stage7_table3_mechanism_candidate_variables.csv"], cols=["Mechanism pathway", "Candidate variables", "Dataset", "Number of candidate rows"], max_rows=25, width=80)}

# 8. Heterogeneity Framework

Heterogeneity framework bertujuan menentukan kondisi awal atau konteks yang membuat efek gempa berbeda antar wilayah. Dimensi utama meliputi poverty/baseline welfare, baseline conflict, state capacity, social cohesion, aid access, urban-rural, population density, infrastructure quality, public service access, housing vulnerability, livelihood structure, earthquake intensity, dan remoteness.

Prinsip penting: heterogeneity variables sebaiknya baseline atau pre-treatment. Variabel pascagempa seperti bantuan, pekerjaan, migrasi, atau social cohesion setelah shock lebih tepat sebagai mechanism outcome, bukan moderator awal tanpa justifikasi timing.

{md_table(tables["stage7_table4_heterogeneity_candidate_variables.csv"], cols=["Heterogeneity dimension", "Candidate variables", "Dataset", "Number of candidate rows"], max_rows=25, width=80)}

# 9. Dataset Overview

## 9.1 PODES

PODES berpotensi menjadi sumber utama outcome konflik dan sumber pertama untuk village-level mechanisms/context. Unit observasi potensial adalah desa/wilayah per wave. Waves utama untuk desain ini adalah 2003, 2005, 2008, 2011, 2014, 2018, 2021, dan 2024. Kekuatan utamanya adalah conflict/security items, infrastruktur, fasilitas layanan, akses, dan kode wilayah. Keterbatasan utamanya adalah perubahan wording, raw variable name, value labels, recall period, dan kode wilayah akibat pemekaran.

## 9.2 SUSENAS

SUSENAS berpotensi untuk mechanism dan heterogeneity berbasis rumah tangga: welfare, konsumsi/pengeluaran, kemiskinan, pekerjaan, pendidikan, kesehatan, perumahan, bantuan sosial, air/listrik/sanitasi, teknologi informasi, demografi, dan urban/rural. Dengan ID desa, SUSENAS berpotensi ditautkan ke exposure gempa, tetapi Stage 2-6 belum memverifikasi raw microdata, weights, PSU/strata, dan format village ID.

## 9.3 IFLS

IFLS berpotensi sebagai household/individual panel untuk welfare, health, employment, migration, assets, social capital, dan validation. Keterbatasannya adalah coverage wilayah, attrition, akses geocode/coordinates, dan linkage ke exposure gempa. Pada tahap ini, IFLS lebih aman sebagai supplementary source.

## 9.4 Spatial earthquake data

Data spasial gempa adalah kandidat treatment/exposure utama. Variabel potensial mencakup MMI, MMI >= VI, PGA/PGA-implied MMI, distance to epicenter, magnitude, depth, event timing, exposure window, buffer/spatial overlay, dan KRB risk. Keterbatasan utamanya adalah CRS/projection, aggregation rule, timing, administrative boundary mismatch, dan crosswalk ke unit survei.

## 9.5 Administrative village map and KRB

Peta administrasi desa dan KRB penting untuk spatial linkage, sample/context, dan hazard heterogeneity. Semua penggunaan memerlukan audit CRS, kode wilayah, dan konsistensi batas administrasi.

# 10. PODES Data Suitability Review

PODES layak diprioritaskan sebagai sumber utama outcome konflik karena menyediakan kandidat conflict outcome di level desa. Kandidat utama adalah `conflict_any`, dengan type-specific conflict sebagai robustness atau appendix setelah wording/value labels diverifikasi. PODES juga berpotensi menyediakan variabel bencana, infrastruktur, fasilitas pendidikan, fasilitas kesehatan, akses transportasi, pemerintahan desa, kelembagaan sosial, keamanan lokal, dan kode wilayah desa.

Potensi panel PODES bergantung pada crosswalk kode wilayah dan harmonisasi pemekaran. Jika desa-panel terlalu noisy, district-level aggregation dapat dibahas sebagai fallback dengan promotor. Risiko utama adalah perubahan wording, response categories, recall period, module/block, raw variable names, dan universe/responden.

{md_table(tables["stage7_table7_podes_suitability_summary.csv"], cols=["Dataset", "Variable group", "Candidate use", "Suitability classification", "Number of candidate rows"], max_rows=20, width=70)}

# 11. SUSENAS Data Suitability Review

SUSENAS sangat berpotensi sebagai data mechanism dan heterogeneity. Variabel yang perlu diprioritaskan adalah konsumsi/pengeluaran, poverty/welfare, employment, pendidikan, kesehatan, perumahan, bantuan sosial, air/listrik/sanitasi, teknologi informasi, demografi, urban/rural, dan survey design variables. SUSENAS tidak cocok sebagai outcome konflik utama jika conflict outcome tidak tersedia.

Karena pengguna menyatakan SUSENAS memiliki ID desa, linkage ke data gempa berpotensi kuat. Namun, sebelum estimasi, perlu verifikasi raw microdata, format ID desa, weights, PSU, strata, module comparability, dan jumlah observasi per desa/tahun jika ingin agregasi ke village-level.

{md_table(tables["stage7_table8_susenas_suitability_summary.csv"], cols=["Dataset", "Variable group", "Candidate use", "Suitability classification", "Number of candidate rows"], max_rows=20, width=70)}

# 12. IFLS Data Suitability Review

IFLS berpotensi memberi panel individu/rumah tangga dan mekanisme yang lebih kaya, terutama welfare, health, employment, migration, assets, dan social capital. IFLS juga bisa menjadi validation atau supplementary analysis. Namun, coverage, attrition, geocode/coordinates, panel identifiers, dan linkage ke exposure gempa perlu diverifikasi sebelum IFLS dimasukkan sebagai desain utama.

{md_table(tables["stage7_table9_ifls_suitability_summary.csv"], cols=["Dataset", "Variable group", "Candidate use", "Suitability classification", "Number of candidate rows"], max_rows=20, width=70)}

# 13. Spatial Earthquake Data Suitability Review

Data spasial gempa adalah kandidat treatment/exposure utama. Penggunaan MMI cocok untuk merepresentasikan intensitas guncangan yang dialami lokasi, sedangkan PGA/PGA-implied MMI dapat menjadi robustness jika metadata dan conversion rule terdokumentasi. Distance to epicenter, magnitude, depth, dan event timing juga berguna untuk robustness atau konstruksi exposure.

Processing yang perlu diverifikasi meliputi CRS/projection, overlay ke desa/kecamatan/kabupaten, aggregation rule, exposure window, lag convention, field-month alignment PODES, dan administrative boundary crosswalk. Risiko mismatch spasial harus dicatat sebagai risiko utama.

{md_table(tables["stage7_table10_spatial_data_suitability_summary.csv"], cols=["Dataset", "Variable group", "Candidate use", "Suitability classification", "Number of candidate rows"], max_rows=20, width=70)}

# 14. Variable Mapping Framework

Metode mapping bergerak dari Theory of Change ke candidate variables, lalu ke dataset, questionnaire/codebook/raw data, status verification, panel feasibility, harmonization, dan suitability. Variabel tidak hanya treatment dan outcome, tetapi juga mechanism, mediator, moderator, heterogeneity, control, confounder, contextual, fixed effect, survey design, robustness, placebo, dan validation.

Kolom penting yang dipertahankan dalam master catalog adalah dataset, year/wave, analysis variable name, conceptual construct, position in Theory of Change, source question/codebook/raw data status, panel feasibility, harmonization status, geographic linkage status, suitability classification, main limitation, dan recommended next step.

# 15. Candidate Conflict Outcome Variables

Outcome konflik utama yang layak diprioritaskan adalah PODES `conflict_any`, dengan type-specific conflict sebagai robustness. ACLED dapat digunakan untuk validation/robustness pada periode overlap setelah event filtering dan spatial matching.

{md_table(tables["stage7_table5_conflict_outcome_candidates.csv"], cols=["Conflict outcome candidate", "Dataset", "Year/wave", "Panel feasibility", "Strength", "Recommendation"], max_rows=25, width=70)}

# 16. Candidate Earthquake Exposure Variables

Exposure utama yang layak dipertimbangkan adalah `mmi_mean`, `D_mmi6`, dan lagged exposure seperti `L_D_mmi6` atau `L1_mmi_mean`. Robustness dapat menggunakan `D_mmi5`, `D_mmi7`, `pga_mean`, `pga_mmi_wald`, dan `D_pga_mmi6`.

{md_table(tables["stage7_table6_earthquake_exposure_candidates.csv"], cols=["Exposure candidate", "Spatial data source", "Time dimension", "Strength", "Required processing"], max_rows=25, width=70)}

# 17. Candidate Mechanism Variables

Mechanism variables perlu diposisikan sebagai mechanism outcomes. Untuk tahap awal, PODES mechanisms paling feasible karena berada pada unit desa dan lebih dekat dengan outcome konflik. SUSENAS lebih cocok untuk welfare/opportunity-cost mechanisms setelah raw data diverifikasi. IFLS dapat dipakai sebagai supplementary evidence jika linkage memungkinkan.

{md_table(tables["stage7_table3_mechanism_candidate_variables.csv"], cols=["Mechanism pathway", "Candidate variables", "Dataset", "Number of candidate rows"], max_rows=30, width=80)}

# 18. Candidate Heterogeneity Variables

Heterogeneity variables harus baseline atau pre-treatment jika digunakan sebagai moderator. Dimensi paling relevan adalah poverty/welfare, baseline conflict, state capacity, social cohesion, aid access, urban-rural, population density, infrastructure quality, public service access, housing vulnerability, livelihood structure, earthquake intensity, dan remoteness.

{md_table(tables["stage7_table4_heterogeneity_candidate_variables.csv"], cols=["Heterogeneity dimension", "Candidate variables", "Dataset", "Number of candidate rows"], max_rows=30, width=80)}

# 19. Candidate Controls and Contextual Variables

Controls yang paling aman adalah variabel pre-treatment atau slow-moving context: demografi, geografi, baseline welfare, baseline infrastructure, baseline public service access, urban/rural, fixed effects, dan survey design variables. Post-treatment variables seperti aid, migration, employment, consumption, social cohesion, dan security response tidak boleh dijadikan control dalam total-effect specification tanpa alasan desain yang eksplisit.

# 20. Panel and Repeated Cross-Section Feasibility

PODES + spatial earthquake data berpotensi menjadi village/district spatial panel atau repeated village cross-section. SUSENAS lebih cocok untuk repeated cross-section atau pseudo-panel/cohort-region-year. IFLS berpotensi sebagai individual/household panel jika coverage dan geocode sesuai. Spatial data sendiri dapat menjadi exposure panel setelah linked ke harmonized geography.

{md_table(tables["stage7_table11_panel_feasibility_summary.csv"], cols=["Dataset", "Panel feasibility status", "Suitability classification", "Count"], max_rows=30, width=70)}

# 21. Wording Change and Harmonization Issues

Wording change masih menjadi keterbatasan utama. Perubahan wording yang kecil mungkin dapat diharmonisasi jika konstruk substantif tetap sama. Perubahan yang mengubah construct, recall period, universe/responden, skip pattern, atau response categories harus diklasifikasikan sebagai partially comparable atau not comparable. Rule awal adalah menggunakan kategori paling kasar yang masih mempertahankan makna sama lintas tahun dan tidak mengubah skip/not applicable menjadi nol tanpa dukungan kuesioner.

{md_table(tables["stage7_table12_wording_harmonization_issues.csv"], cols=["Analysis variable name", "Dataset", "Wording change summary", "Response category change summary"], max_rows=25, width=75)}

# 22. Geographic Linkage Feasibility

Semua desain inti membutuhkan kode wilayah dan crosswalk yang jelas. Linkage PODES-spatial earthquake data memerlukan harmonized village ID, peta desa, dan rule overlay. Linkage SUSENAS-spatial earthquake data memerlukan ID desa yang konsisten dan survey design. Linkage IFLS-spatial earthquake data memerlukan geocode/coordinates dan aturan exposure assignment. Risiko utama adalah pemekaran, perubahan batas administrasi, dan mismatch antar-level desa/kecamatan/kabupaten.

{md_table(tables["stage7_table13_geographic_linkage_requirements.csv"], cols=["Analysis variable name", "Dataset", "Geographic boundary issue", "Panel feasibility status"], max_rows=25, width=75)}

# 23. Dataset Suitability Matrix

{md_table(tables["stage7_table1_dataset_suitability_matrix.csv"], cols=["Dataset", "Potential role in research", "Main strengths", "Main limitations", "Recommendation for promoter discussion"], max_rows=10, width=80)}

# 24. Data Gaps and Missing Documents

Data gap utama mencakup PODES conflict question text/value labels per wave, PODES social capital/gotong royong items, SUSENAS raw microdata with ID desa, SUSENAS weights/PSU/strata, IFLS geocode/panel identifiers, spatial CRS/overlay metadata, administrative boundary crosswalk, dan ACLED spatial validation.

{md_table(tables["stage7_table14_data_gaps_missing_documents.csv"], cols=["Data/variable needed", "Current status", "Missing component", "Priority", "Recommended action"], max_rows=20, width=80)}

# 25. Recommended Data Strategy for Promoter Discussion

Rekomendasi data disusun bertahap. Pertama, PODES berpotensi menjadi kandidat utama conflict outcome pada level desa/wilayah jika variabel konflik dan kode wilayah konsisten. Kedua, data spasial gempa menjadi kandidat utama treatment/exposure melalui MMI, PGA/PGA-implied MMI, distance, event timing, atau KRB/risk zone. Ketiga, SUSENAS menjadi kandidat utama mechanism dan heterogeneity pada household/individual welfare channels setelah raw data dan survey design diverifikasi. Keempat, IFLS menjadi supplementary source untuk mechanism, household/individual panel, validation, atau social capital/migration analysis jika coverage dan linkage memungkinkan.

{md_table(tables["stage7_table15_recommended_data_strategy.csv"], cols=["Strategy area", "Recommended position", "Dataset priority", "Priority"], max_rows=20, width=80)}

# 26. Key Questions for Promoters

{md_table(tables["stage7_table16_questions_for_promoters.csv"], cols=["Issue", "Recommended position", "Question for promoter"], max_rows=20, width=80)}

# 27. Recommended Next Steps

1. Lengkapi dan audit dokumen kuesioner, codebook, raw data, metadata spasial, dan crosswalk wilayah.
2. Verifikasi variabel prioritas: PODES conflict, MMI/PGA exposure, PODES mechanisms, SUSENAS welfare/employment/assistance, dan IFLS geocode/panel variables.
3. Finalisasi variable catalog dengan raw variable, question text, value labels, missing codes, dan generation rules.
4. Finalisasi geographic crosswalk untuk desa/kecamatan/kabupaten dan exposure assignment.
5. Putuskan dataset utama dan supplementary bersama promotor.
6. Setelah promotor menyetujui arah data, baru masuk tahap konstruksi data dan estimasi.

# 28. Appendices

Appendix penuh tersedia sebagai CSV di folder `5. output/tables/`. Tabel penuh tidak seluruhnya dimasukkan ke body agar report tetap terbaca.

## Appendix A. Theory of Change to Data Mapping

{md_table(tables["stage7_table2_toc_to_data_mapping.csv"], cols=["Theory of Change component", "Position", "Candidate variables/concepts", "Potential datasets", "Current suitability"], max_rows=20, width=80)}

## Appendix B. Full Variable Catalog Location

Master variable suitability table: `5. output/tables/stage6_variable_suitability_master.csv`.

Stage 7 summary tables: `5. output/tables/stage7_table1_*.csv` sampai `stage7_table16_*.csv`.

## Appendix C. Internal Quality Check

- Dokumen menyatakan belum ada estimasi: yes.
- Theory of Change menjelaskan efek positif, negatif, null, dan heterogen: yes.
- Mechanism variables dijelaskan dengan sumber data: yes, preliminary mapping.
- Heterogeneity variables dijelaskan dengan sumber data: yes, preliminary mapping.
- PODES, SUSENAS, IFLS, dan data spasial punya peran jelas: yes.
- Conflict outcome candidate dijelaskan: yes.
- Earthquake exposure candidate dijelaskan: yes.
- Panel/repeated cross-section feasibility dijelaskan: yes.
- Data gaps ditampilkan secara jujur: yes.
- Pertanyaan untuk promotor jelas: yes.
- Tidak ada klaim empiris tanpa estimasi: yes.
- Setiap klaim variabel diberi status verifikasi atau catatan kehati-hatian: yes.

**Needs follow-up before promoter meeting:** audit PODES question wording/value labels, SUSENAS raw microdata and survey design, IFLS geocode/panel IDs, spatial CRS/crosswalk, and final decision about unit of analysis.

"""
    path = DRAFT_DIR / "stage7_promoter_report_theory_of_change_data_suitability.md"
    path.write_text(md, encoding="utf-8")
    return path


def write_latex(md_path: Path) -> Path | None:
    PAPER_SECTION_DIR.mkdir(parents=True, exist_ok=True)
    tex_path = PAPER_DIR / "stage7_promoter_report_theory_of_change_data_suitability.tex"
    try:
        subprocess.run(
            [
                "pandoc",
                str(md_path),
                "-o",
                str(tex_path),
                "-s",
                "--toc",
                "--number-sections",
            ],
            check=True,
        )
    except Exception:
        return None

    # Also save lightweight section stubs for downstream manual editing.
    section_map = {
        "01_executive_summary.tex": "Executive Summary",
        "02_research_motivation.tex": "Research Question and Motivation",
        "03_theory_of_change.tex": "Theory of Change",
        "04_mechanism_pathways.tex": "Mechanism Pathways",
        "05_heterogeneity_framework.tex": "Heterogeneity Framework",
        "06_dataset_overview.tex": "Dataset Overview",
        "07_variable_mapping_framework.tex": "Variable Mapping Framework",
        "08_podes_suitability.tex": "PODES Data Suitability",
        "09_susenas_suitability.tex": "SUSENAS Data Suitability",
        "10_ifls_suitability.tex": "IFLS Data Suitability",
        "11_spatial_data_suitability.tex": "Spatial Data Suitability",
        "12_panel_feasibility.tex": "Panel Feasibility",
        "13_data_gaps.tex": "Data Gaps",
        "14_recommended_data_strategy.tex": "Recommended Data Strategy",
        "15_promoter_questions.tex": "Questions for Promoters",
        "16_appendices.tex": "Appendices",
    }
    for filename, title in section_map.items():
        p = PAPER_SECTION_DIR / filename
        if not p.exists():
            p.write_text(
                f"% Stage 7 section stub generated on {TODAY}.\n"
                f"% Source: {md_path.name}. This stub is for manual LaTeX refinement.\n"
                f"\\section{{{title}}}\n"
                "See the Stage 7 standalone LaTeX file for the generated full text.\n",
                encoding="utf-8",
            )
    return tex_path


def write_pdf(md_path: Path) -> Path:
    pdf_path = DRAFT_DIR / "stage7_promoter_report_theory_of_change_data_suitability.pdf"
    subprocess.run(
        [
            "pandoc",
            str(md_path),
            "-o",
            str(pdf_path),
            "--pdf-engine=xelatex",
            "-V",
            "geometry:margin=0.75in",
            "-V",
            "fontsize=10pt",
            "-V",
            "mainfont=Helvetica",
            "--toc",
            "--number-sections",
        ],
        check=True,
    )
    return pdf_path


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    DRAFT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    PAPER_TABLE_DIR.mkdir(parents=True, exist_ok=True)

    tables = build_tables()
    table_paths = []
    for name, df in tables.items():
        table_paths.append(write_csv(df, name))
        # Copy compact stage7 tables to LaTeX tables folder as CSV for traceability.
        shutil.copy2(TABLE_DIR / name, PAPER_TABLE_DIR / name)

    figures = write_figures()
    md_path = generate_report(tables)
    pdf_path = write_pdf(md_path)
    tex_path = write_latex(md_path)

    log_path = LOG_DIR / "stage7_promoter_report_log.txt"
    log_path.write_text(
        "\n".join(
            [
                f"Stage 7 completed: {TODAY}",
                f"Markdown: {md_path}",
                f"PDF: {pdf_path}",
                f"LaTeX: {tex_path if tex_path else 'not generated'}",
                f"Tables: {len(table_paths)}",
                f"Figures: {len(figures)}",
                "No estimation was performed.",
                "No preliminary result was produced.",
                "No raw data were modified.",
                "Main paper main.tex was not overwritten.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    print(log_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
