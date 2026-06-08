#!/usr/bin/env python3
"""
Stage 8: Final adversarial review and QA for the promoter report.

This script reviews Stage 7 outputs, creates QA tables, a revised executive
summary, and a revised copy of the promoter report. It does not estimate
models, compute preliminary results, or overwrite Stage 7 files.
"""

from __future__ import annotations

import csv
import re
import subprocess
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT / "5. output" / "tables"
DRAFT_DIR = ROOT / "5. output" / "drafts"
LOG_DIR = ROOT / "2. log"

TODAY = datetime.now().strftime("%Y-%m-%d %H:%M")


STAGE7_MD = DRAFT_DIR / "stage7_promoter_report_theory_of_change_data_suitability.md"
STAGE7_PDF = DRAFT_DIR / "stage7_promoter_report_theory_of_change_data_suitability.pdf"


def read_csv(name: str) -> pd.DataFrame:
    path = TABLE_DIR / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def write_csv(df: pd.DataFrame, name: str) -> Path:
    path = TABLE_DIR / name
    df.to_csv(path, index=False, quoting=csv.QUOTE_MINIMAL)
    return path


def read_text(path: Path) -> str:
    if not path.exists():
        return f"File not found - this review item is incomplete: {path}"
    return path.read_text(encoding="utf-8", errors="replace")


def md_table(df: pd.DataFrame, max_rows: int = 20, width: int = 110) -> str:
    if df.empty:
        return "_No rows available._"
    sub = df.head(max_rows).copy()
    for col in sub.columns:
        sub[col] = sub[col].astype(str).str.replace("\n", " ", regex=False)
        sub[col] = sub[col].map(lambda x: x if len(x) <= width else x[: width - 3] + "...")
        sub[col] = sub[col].str.replace("|", "\\|", regex=False)
    lines = ["| " + " | ".join(sub.columns) + " |", "| " + " | ".join(["---"] * len(sub.columns)) + " |"]
    for _, row in sub.iterrows():
        lines.append("| " + " | ".join(str(row[c]) for c in sub.columns) + " |")
    return "\n".join(lines)


def build_critical_issues(stage7: str) -> pd.DataFrame:
    rows = [
        [
            "QA-001",
            "Executive Summary / Panel Feasibility",
            "panel feasibility caution",
            "high",
            "Stage 7 is generally cautious, but the executive summary can still sound as if the core PODES-spatial panel is almost ready.",
            "Promoters may ask whether village-code harmonization, PODES wording, and spatial overlay have actually been completed.",
            "State more explicitly that the design is ready for discussion, not yet ready for estimation, until PODES wording/value labels, geographic crosswalk, and spatial metadata are audited.",
            "yes",
            "addressed in revised executive summary",
        ],
        [
            "QA-002",
            "Variable Mapping",
            "traceability",
            "high",
            "Many variable candidates still lack exact question number, original wording, value labels, and raw variable validation.",
            "A promoter can reasonably challenge whether mechanisms are real measured variables or only conceptual placeholders.",
            "Add a clear sentence that full source-level traceability remains the next required step, especially for PODES social capital and SUSENAS mechanisms.",
            "yes",
            "addressed in revised executive summary and checklist",
        ],
        [
            "QA-003",
            "SUSENAS Suitability",
            "survey design / raw data",
            "high",
            "The report notes user has SUSENAS ID desa, but Stage 2-6 did not verify raw microdata, survey weights, PSU/strata, or village-ID format.",
            "SUSENAS mechanisms are not defensible before survey design and raw-file linkage are documented.",
            "Keep SUSENAS as high-potential but not estimation-ready; require raw microdata, weights, PSU/strata, and enough observations per geography-year.",
            "yes",
            "addressed",
        ],
        [
            "QA-004",
            "IFLS Suitability",
            "coverage / geocode",
            "medium",
            "IFLS is correctly presented as supplementary, but the report should keep reminding readers that IFLS coverage and geocode access are unresolved.",
            "IFLS could distract from the core PODES-spatial design if it sounds equally ready.",
            "Frame IFLS as optional validation or appendix unless promoter specifically wants it included.",
            "no",
            "addressed",
        ],
        [
            "QA-005",
            "Mechanism Variables",
            "bad control risk",
            "high",
            "Mechanism variables are discussed extensively; readers may still ask whether they will be controls or outcomes.",
            "Post-treatment mechanisms as controls would bias a total-effect interpretation.",
            "Repeat that mechanisms should be separate mechanism outcomes, not controls in total-effect specifications.",
            "yes",
            "addressed",
        ],
        [
            "QA-006",
            "Geographic Linkage",
            "spatial linkage",
            "high",
            "Spatial exposure, KRB, PODES, SUSENAS, and IFLS all require consistent geography; this is a first-order bottleneck.",
            "Boundary mismatch and pemekaran can undermine the whole design.",
            "Make geographic crosswalk a must-fix item before estimation and a key promoter discussion point.",
            "yes",
            "addressed",
        ],
        [
            "QA-007",
            "Writing and Structure",
            "readability",
            "medium",
            "The report is systematic but dense; tables are useful, yet the promoter may prefer an even sharper first-page decision summary.",
            "A dense report can obscure the key ask for the meeting.",
            "Use the revised executive summary as the front-page memo before the full report.",
            "no",
            "addressed with revised executive summary",
        ],
        [
            "QA-008",
            "Dataset Role",
            "overbreadth",
            "medium",
            "The report covers many possible mechanisms; some may be too broad for one paper.",
            "Promoters may worry the paper is becoming a data catalog rather than a focused causal design.",
            "Ask promoters to prioritize core mechanisms: PODES public services/state capacity/social cohesion versus SUSENAS welfare/opportunity cost.",
            "no",
            "included in promoter stress test",
        ],
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "Issue ID",
            "Section",
            "Issue type",
            "Severity",
            "Problem",
            "Why it matters",
            "Recommended fix",
            "Must fix before promoter meeting?",
            "Status",
        ],
    )


def build_overclaim_table(stage7: str) -> pd.DataFrame:
    rows = [
        [
            "OC-001",
            "Executive Summary",
            "PODES + spatial exposure as core design",
            "Could sound too close to estimation-ready if read without the caveats.",
            "Stage 5-7 support discussion readiness, not final data readiness.",
            "PODES and spatial exposure are the most promising core data sources, but they are not estimation-ready until wording, value labels, geography, and exposure metadata are verified.",
            "high",
        ],
        [
            "OC-002",
            "PODES Suitability",
            "PODES layak diprioritaskan sebagai sumber utama outcome konflik",
            "Substantively reasonable, but should be explicitly conditional on wording/value labels and code harmonization.",
            "PODES conflict variables are verified from raw/codebook only for selected items; exact question text still missing.",
            "PODES berpotensi diprioritaskan sebagai sumber outcome konflik, sepanjang wording, value labels, recall period, dan kode wilayah dapat diverifikasi lintas wave.",
            "medium",
        ],
        [
            "OC-003",
            "SUSENAS Suitability",
            "SUSENAS sangat berpotensi sebagai data mechanism dan heterogeneity",
            "Potential is fine, but raw microdata and survey design are not yet verified.",
            "Stage 2-6 did not locate/verify raw SUSENAS microdata in the inventory.",
            "SUSENAS berpotensi kuat untuk mechanism dan heterogeneity, tetapi belum siap digunakan sebelum raw microdata, ID desa, weights, PSU/strata, dan module comparability diverifikasi.",
            "high",
        ],
        [
            "OC-004",
            "Spatial Earthquake Data",
            "Data spasial gempa adalah kandidat treatment/exposure utama",
            "This is defensible, but must remain conditional on CRS, overlay, aggregation, and lag timing.",
            "Spatial metadata and crosswalk audit still required.",
            "Data spasial gempa merupakan kandidat exposure utama, dengan syarat CRS, overlay, exposure window, aggregation rule, dan lag convention didokumentasikan.",
            "medium",
        ],
        [
            "OC-005",
            "Mechanism Pathways",
            "Specific mechanisms are listed as candidate channels",
            "Some mechanisms are only theoretically motivated and not yet measured.",
            "Variable mapping has many low/manual verification rows.",
            "Mechanisms should be described as theoretically plausible and data-dependent; empirical feasibility varies by dataset and verification status.",
            "medium",
        ],
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "Claim ID",
            "Section",
            "Original claim",
            "Problem",
            "Evidence status",
            "Recommended safer wording",
            "Severity",
        ],
    )


def build_traceability_table() -> pd.DataFrame:
    vmaster = read_csv("stage6_variable_suitability_master.csv")
    if vmaster.empty:
        return pd.DataFrame(
            [["UNKNOWN", "", "", "Stage 6 master variable suitability table not found.", "full variable catalog", "cannot audit traceability", "restore Stage 6 output"]],
            columns=["Variable ID", "Variable name", "Dataset", "Issue", "Missing source component", "Risk", "Recommended action"],
        )

    risky = vmaster[
        vmaster["Source question/codebook/raw data status"].str.contains("manual|BELUM|not found|not verified|Requires", case=False, na=False)
        | vmaster["Main limitation"].str.contains("manual|raw data|wording|value", case=False, na=False)
    ].copy()
    if risky.empty:
        risky = vmaster.head(0).copy()
    rows = []
    for _, r in risky.head(120).iterrows():
        rows.append(
            [
                r.get("Variable ID", ""),
                r.get("Analysis variable name", ""),
                r.get("Dataset", ""),
                "Source traceability incomplete or requires manual verification.",
                "question number, original wording, value labels, raw variable, missing-value rule, or metadata",
                "Measurement error, non-comparability, or non-defensible mechanism classification.",
                r.get("Recommended next step", "Verify questionnaire/codebook/raw data before use."),
            ]
        )
    return pd.DataFrame(
        rows,
        columns=["Variable ID", "Variable name", "Dataset", "Issue", "Missing source component", "Risk", "Recommended action"],
    )


def build_panel_risk_table() -> pd.DataFrame:
    panel = read_csv("stage7_table11_panel_feasibility_summary.csv")
    rows = [
        [
            "PODES conflict family",
            "PODES",
            "Village/district panel or repeated village cross-section",
            "Wording, recall period, response categories, and pemekaran may break comparability.",
            "Exact question wording and value labels not fully extracted.",
            "Use conditional wording; prioritize manual audit before estimation.",
        ],
        [
            "SUSENAS mechanisms",
            "SUSENAS",
            "Repeated cross-section or pseudo-panel",
            "Raw microdata, survey design, ID desa, and observations per geography-year not yet verified.",
            "Module wording and raw variable names need year-by-year audit.",
            "Do not call SUSENAS mechanism data panel-ready; use RCS/pseudo-panel language.",
        ],
        [
            "IFLS mechanisms",
            "IFLS",
            "Household/individual panel if geocode is available",
            "Geocode access, coverage, attrition, and sample representativeness unresolved.",
            "IFLS wave/question comparability not verified in current outputs.",
            "Keep IFLS supplementary unless promoter approves a separate validation design.",
        ],
        [
            "Spatial exposure variables",
            "Spatial earthquake data",
            "Spatial panel exposure",
            "CRS, overlay method, boundary crosswalk, exposure window, and field-date timing need audit.",
            "No questionnaire wording issue, but spatial metadata issue is equivalent for traceability.",
            "Document mean-then-max exposure construction and lag convention before estimation.",
        ],
        [
            "Generated mechanism indices",
            "PODES/SUSENAS/IFLS",
            "Panel-comparable only if all components are comparable",
            "Index components may vary across years, creating changing constructs.",
            "Component wording/value labels may differ or be missing.",
            "Keep component-level variables and classify index as preliminary until all components are verified.",
        ],
    ]
    return pd.DataFrame(
        rows,
        columns=["Variable/section", "Dataset", "Panel claim", "Risk", "Wording/change issue", "Recommended correction"],
    )


def build_data_gap_priority() -> pd.DataFrame:
    gaps = read_csv("stage7_table14_data_gaps_missing_documents.csv")
    if gaps.empty:
        gaps = read_csv("stage6_data_gaps_for_promoter.csv")
    if gaps.empty:
        return pd.DataFrame()
    rows = []
    for _, r in gaps.iterrows():
        item = r.get("Data/variable needed", r.get("Missing data/document", ""))
        priority = r.get("Priority", "High").lower()
        dataset = "PODES" if "PODES" in item else "SUSENAS" if "SUSENAS" in item else "IFLS" if "IFLS" in item else "Spatial/KRB" if any(k in item for k in ["Spatial", "CRS", "KRB", "boundary"]) else "Multiple"
        rows.append(
            [
                item,
                dataset,
                r.get("Why needed", r.get("Why important", "")),
                "high" if "high" in priority else "medium" if "medium" in priority else "low",
                "yes" if "PODES conflict" in item or "SUSENAS raw" in item or "Spatial CRS" in item or "Administrative boundary" in item else "no",
                "yes",
                r.get("Recommended action", ""),
            ]
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Missing data/document",
            "Dataset",
            "Why important",
            "Priority",
            "Needed before promoter meeting?",
            "Needed before estimation?",
            "Recommended action",
        ],
    )


def build_promoter_stress_test() -> pd.DataFrame:
    rows = [
        [
            "Apakah outcome konflik dari PODES benar-benar comparable lintas 2003-2024?",
            "Outcome utama bergantung pada definisi konflik yang stabil.",
            "Report says PODES is primary candidate but requires wording/value-label audit.",
            "mostly yes",
            "Bring a one-page audit plan listing exact PODES waves and conflict questions to verify.",
        ],
        [
            "Mengapa MMI lebih tepat daripada PGA sebagai exposure utama?",
            "Promoter may ask about exposure metric validity.",
            "Report positions MMI as main and PGA/PGA-implied MMI as robustness.",
            "yes, but needs literature note",
            "Add a short note that MMI captures experienced shaking intensity, while PGA is useful robustness.",
        ],
        [
            "Apakah SUSENAS benar-benar punya ID desa dan cukup sampel per desa?",
            "Mechanism feasibility depends on geographic linkage and aggregation.",
            "Report says user reports ID desa, but raw data and survey design not verified.",
            "yes",
            "Before meeting, prepare file list or screenshot/metadata proving ID desa and weights exist.",
        ],
        [
            "Apakah IFLS perlu masuk Paper 1?",
            "IFLS could complicate the design.",
            "Report says IFLS is supplementary.",
            "yes",
            "Recommend keeping IFLS as validation/appendix unless promoter asks for a separate mechanism design.",
        ],
        [
            "Apa mekanisme utama yang paling feasible, bukan hanya menarik secara teori?",
            "Promoter may want focus.",
            "Report lists many mechanisms and recommends PODES first, SUSENAS second.",
            "partly",
            "Propose top-three mechanism priorities: public service/infrastructure, state capacity/security, welfare/opportunity cost.",
        ],
        [
            "Apakah mekanisme akan dimasukkan sebagai controls?",
            "Bad controls are a serious causal inference risk.",
            "Report warns mechanisms are outcomes, not controls.",
            "yes",
            "Repeat this verbally in promoter meeting.",
        ],
        [
            "Apa unit analisis final: desa, kecamatan, atau kabupaten?",
            "Geographic crosswalk risk may force aggregation.",
            "Report leaves this open and recommends village/district fallback.",
            "yes",
            "Ask promoter to approve fallback hierarchy: desa if crosswalk good, otherwise kecamatan/kabupaten robustness.",
        ],
        [
            "Apa yang harus selesai sebelum estimasi?",
            "Promoter may want a concrete workplan.",
            "Report includes next steps and data gaps.",
            "yes",
            "Use Stage 8 checklist as the concrete pre-estimation workplan.",
        ],
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "Potential promoter question",
            "Why they may ask it",
            "Current answer in report",
            "Is current answer sufficient?",
            "Recommended improvement",
        ],
    )


def revised_executive_summary() -> str:
    return f"""# Stage 8 Revised Executive Summary

Tanggal: {TODAY}

Dokumen Stage 7 sudah cukup kuat untuk menjadi bahan diskusi promotor, tetapi harus dibaca sebagai **data suitability review**, bukan sebagai hasil empiris. Belum ada estimasi, belum ada preliminary result, dan belum ada kesimpulan empiris tentang apakah gempa menaikkan atau menurunkan konflik.

Theory of Change yang direkomendasikan bersifat seimbang. Paparan gempa bumi dapat secara teoritis meningkatkan konflik melalui tekanan ekonomi, kompetisi sumber daya, gangguan layanan publik, displacement, pelemahan kapasitas negara lokal, atau ketidakadilan bantuan. Namun paparan gempa juga dapat menurunkan atau menetralkan konflik melalui gotong royong, solidaritas, common threat, peningkatan kehadiran negara, bantuan dan rekonstruksi, atau berkurangnya kesempatan mobilisasi konflik. Karena itu, arah efek harus dipresentasikan sebagai **positif, negatif, null, atau heterogen**, bukan sebagai klaim satu arah.

Strategi data paling defensible untuk dibawa ke promotor adalah bertahap. **PODES** berpotensi menjadi sumber utama outcome konflik dan variabel konteks desa, tetapi penggunaannya masih memerlukan audit wording, value labels, recall period, raw variable names, dan perubahan kode wilayah. **Data spasial gempa** berpotensi menjadi sumber utama exposure/treatment melalui MMI dan MMI >= VI, dengan PGA/PGA-implied MMI sebagai robustness, tetapi masih memerlukan audit CRS, overlay, exposure window, aggregation rule, lag convention, dan crosswalk wilayah. **SUSENAS** berpotensi kuat untuk mechanism dan heterogeneity terkait welfare, konsumsi, pekerjaan, bantuan sosial, perumahan, dan demografi, tetapi belum siap estimasi sebelum raw microdata dengan ID desa, weights, PSU/strata, dan comparability modul diverifikasi. **IFLS** sebaiknya diposisikan sebagai supplementary source atau validation karena coverage, attrition, geocode, dan panel identifiers belum diverifikasi.

Prioritas diskusi promotor sebaiknya bukan hasil, melainkan keputusan desain: apakah PODES disetujui sebagai sumber outcome utama; apakah MMI menjadi exposure utama; apakah mechanism evidence difokuskan dulu pada PODES atau langsung melibatkan SUSENAS; apakah IFLS cukup sebagai appendix/validation; dan apakah unit analisis utama tetap desa atau perlu fallback ke kecamatan/kabupaten jika crosswalk desa bermasalah.

Kesimpulan QA: **ready with minor revisions**. Revisi wajib sebelum meeting adalah menaruh executive summary ini di depan report, menegaskan kembali status belum estimasi, dan membawa daftar data gap prioritas: PODES conflict wording/value labels, SUSENAS raw data + survey design, IFLS geocode/panel IDs, dan spatial CRS/crosswalk.
"""


def make_revised_report(stage7: str, revised_summary: str) -> str:
    if "File not found" in stage7:
        return revised_summary + "\n\n# Stage 7 report not found\n\n" + stage7
    replacement = revised_summary.replace("# Stage 8 Revised Executive Summary", "# 1. Executive Summary")
    pattern = r"# 1\. Executive Summary\n.*?(?=\n# 2\. Current Research Status)"
    if re.search(pattern, stage7, flags=re.S):
        body = re.sub(pattern, replacement.strip() + "\n", stage7, flags=re.S)
    else:
        body = replacement + "\n\n" + stage7
    note = (
        "<!-- Stage 8 revised copy. Original Stage 7 file was not overwritten. "
        "This version only strengthens cautionary wording and executive framing. -->\n\n"
    )
    return note + body


def write_pdf(md_path: Path, pdf_path: Path) -> None:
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


def qa_report(
    critical: pd.DataFrame,
    overclaim: pd.DataFrame,
    traceability: pd.DataFrame,
    panel_risk: pd.DataFrame,
    gap_priority: pd.DataFrame,
    stress: pd.DataFrame,
    revised_summary: str,
) -> str:
    high = int((critical["Severity"] == "high").sum())
    medium = int((critical["Severity"] == "medium").sum())
    low = int((critical["Severity"] == "low").sum())

    return f"""# Stage 8 Final QA Review Report

Tanggal: {TODAY}

Status: final adversarial review sebelum dokumen ditunjukkan ke tim promotor. Review ini tidak melakukan estimasi, tidak membuat preliminary result, dan tidak menyimpulkan arah efek empiris.

## 1. Executive Summary of Review

Dokumen Stage 7 sudah cukup kuat sebagai bahan diskusi promotor karena struktur Theory of Change, peran dataset, peta variabel, panel feasibility, dan data gaps sudah dijelaskan secara eksplisit. Namun dokumen perlu satu lapis kehati-hatian tambahan pada bagian executive summary agar tidak terbaca seolah data sudah siap estimasi. Stage 8 karena itu menghasilkan revised executive summary dan revised promoter report tanpa menimpa Stage 7 original.

## 2. Overall Readiness Assessment

**Assessment: ready with minor revisions.**

Alasannya: tidak ditemukan klaim hasil empiris atau preliminary result; data gaps ditampilkan; PODES/SUSENAS/IFLS/spatial data diposisikan secara berbeda; dan bad-control risk sudah disebut. Revisi kecil tetap diperlukan untuk memperkuat front-page caveat, memperjelas bahwa variable traceability belum final, dan mengarahkan promotor pada keputusan desain utama.

Severity summary:

- High severity issues: **{high}**
- Medium severity issues: **{medium}**
- Low severity issues: **{low}**

## 3. Key Strengths of the Report

1. Theory of Change seimbang: efek dapat positif, negatif, null, atau heterogen.
2. Dataset role jelas: PODES untuk outcome/context, spatial data untuk exposure, SUSENAS untuk mechanism/heterogeneity, IFLS untuk supplementary validation.
3. Data gaps dan verification status tidak disembunyikan.

## 4. Critical Issues That Must Be Fixed

{md_table(critical, max_rows=20)}

## 5. Overclaim and Unsupported Claims

{md_table(overclaim, max_rows=20)}

## 6. Theory of Change Review

Theory of Change sudah logis dan cukup seimbang. Jalur konflik meningkat dan konflik menurun/null sama-sama dibahas. Kelemahan utama bukan pada logika, melainkan pada banyaknya mechanism yang dapat membuat fokus paper melebar. Promotor perlu diminta memilih mekanisme prioritas.

## 7. Direction of Effect Review

Dokumen tidak menyimpulkan arah efek empiris. Ini sudah tepat. Stage 8 merekomendasikan agar semua pembahasan tanda efek tetap memakai bahasa "secara teoritis", "berpotensi", dan "perlu diuji".

## 8. Dataset Suitability Review

PODES dan spatial earthquake data adalah kombinasi paling kuat untuk diskusi desain inti. SUSENAS sangat bernilai untuk mechanism, tetapi belum boleh dipresentasikan sebagai siap estimasi. IFLS harus tetap supplementary sampai geocode dan coverage verified.

## 9. Variable Mapping and Traceability Review

Traceability adalah risiko terbesar. Banyak kandidat variabel belum memiliki question number, original wording, value labels, raw variable, missing-value rule, dan metadata lengkap. Ini tidak fatal untuk diskusi promotor, tetapi fatal untuk estimasi jika belum diselesaikan.

{md_table(traceability, max_rows=20)}

## 10. Mechanism Variable Review

Mechanism variables sudah konsisten dengan Theory of Change. Namun beberapa mechanisms masih konseptual dan belum jelas ketersediaannya. Mekanisme paling feasible untuk diprioritaskan: public service/infrastructure disruption dari PODES, state capacity/security dari PODES, dan welfare/opportunity-cost dari SUSENAS setelah raw data verified.

## 11. Heterogeneity Variable Review

Heterogeneity variables relevan, tetapi harus baseline/pre-treatment. Jangan menggunakan post-treatment aid, employment, migration, social cohesion, atau security response sebagai moderator/control tanpa timing yang jelas.

## 12. Panel Feasibility Review

{md_table(panel_risk, max_rows=20)}

## 13. Wording Change and Harmonization Review

Wording, response categories, recall period, universe/respondent, skip pattern, raw variable name, and module changes are first-order issues. The report should keep the rule: harmonize only when the construct remains the same; otherwise classify as partial or not comparable.

## 14. Geographic Linkage Review

Geographic linkage is a must-fix before estimation. PODES village codes, spatial exposure, KRB, ACLED, SUSENAS ID desa, and IFLS geocode must be harmonized to a chosen base geography. If village-level matching is weak, district or subdistrict fallback should be discussed with promoters.

## 15. Data Gaps Review

{md_table(gap_priority, max_rows=20)}

## 16. Promoter Discussion Questions Review

{md_table(stress, max_rows=20)}

## 17. Writing and Structure Review

The report is systematic and defensible. Its main readability risk is density. Stage 8 recommends using the revised executive summary as a front-page memo before the full report. Tables should remain available as CSV appendices.

## 18. Recommended Revisions by Priority

Must fix:

- Put the revised executive summary at the front of the report.
- Repeat that no estimation or preliminary result is included.
- Make PODES conflict wording/value-label audit a prerequisite before estimation.
- Make SUSENAS raw data + survey design verification a prerequisite before mechanism estimation.
- Make spatial CRS/crosswalk audit a prerequisite before exposure assignment.

Should fix:

- Prepare one-page promoter decision list: outcome, exposure, mechanisms, unit of analysis, and fallback geography.
- Reduce mechanism list verbally during meeting to top-three feasible channels.
- Keep IFLS as supplementary unless promoter wants otherwise.

Optional improvement:

- Add a small literature note explaining why MMI can be the main exposure and PGA/PGA-implied MMI a robustness check.

## 19. Revised Executive Summary

{revised_summary.replace("# Stage 8 Revised Executive Summary", "").strip()}

## 20. Final Recommendation Before Promoter Meeting

**Final recommendation: ready with minor revisions.** The revised report can be shown to promoters as a transparent data-readiness and Theory of Change document. It should not be presented as empirical evidence. The meeting should focus on design choices, data priorities, and verification tasks before estimation.
"""


def main() -> None:
    DRAFT_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    stage7 = read_text(STAGE7_MD)

    critical = build_critical_issues(stage7)
    overclaim = build_overclaim_table(stage7)
    traceability = build_traceability_table()
    panel_risk = build_panel_risk_table()
    gap_priority = build_data_gap_priority()
    stress = build_promoter_stress_test()
    revised_summary = revised_executive_summary()
    revised_report = make_revised_report(stage7, revised_summary)

    outputs = {
        "stage8_critical_issues_table.csv": critical,
        "stage8_overclaim_unsupported_claims.csv": overclaim,
        "stage8_variable_traceability_issues.csv": traceability,
        "stage8_panel_feasibility_risks.csv": panel_risk,
        "stage8_data_gap_priority_table.csv": gap_priority,
        "stage8_promoter_question_stress_test.csv": stress,
    }
    for name, df in outputs.items():
        write_csv(df, name)

    summary_path = DRAFT_DIR / "stage8_revised_executive_summary.md"
    summary_path.write_text(revised_summary, encoding="utf-8")

    revised_path = DRAFT_DIR / "stage8_revised_promoter_report.md"
    revised_path.write_text(revised_report, encoding="utf-8")

    qa_md = qa_report(critical, overclaim, traceability, panel_risk, gap_priority, stress, revised_summary)
    qa_path = DRAFT_DIR / "stage8_final_qa_review_report.md"
    qa_path.write_text(qa_md, encoding="utf-8")

    qa_pdf = DRAFT_DIR / "stage8_final_qa_review_report.pdf"
    revised_pdf = DRAFT_DIR / "stage8_revised_promoter_report.pdf"
    write_pdf(qa_path, qa_pdf)
    write_pdf(revised_path, revised_pdf)

    checklist = f"""# Stage 8 Revision Checklist

Tanggal: {TODAY}

## Must Fix

- [x] Add revised executive summary with stronger caveats.
- [x] State no estimation and no preliminary result.
- [x] Flag PODES conflict wording/value-label audit as required.
- [x] Flag SUSENAS raw data, ID desa, weights, PSU/strata as required.
- [x] Flag IFLS geocode/panel IDs as unresolved.
- [x] Flag spatial CRS/crosswalk/exposure-window audit as required.

## Should Fix

- [ ] Prepare one-page visual/slide for promoter meeting.
- [ ] Prepare exact PODES conflict-question audit table.
- [ ] Prepare SUSENAS raw-file proof of ID desa and survey design variables.
- [ ] Prepare geographic crosswalk workplan.

## Optional Improvement

- [ ] Add short literature note on MMI versus PGA/PGA-implied MMI.
- [ ] Add appendix prioritizing top-three mechanisms only.

## Ready for Promoter Meeting?

**Ready with minor revisions.** Use `stage8_revised_promoter_report.md/pdf` rather than the original Stage 7 PDF for the meeting packet.
"""
    checklist_path = DRAFT_DIR / "stage8_revision_checklist.md"
    checklist_path.write_text(checklist, encoding="utf-8")

    high = int((critical["Severity"] == "high").sum())
    medium = int((critical["Severity"] == "medium").sum())
    low = int((critical["Severity"] == "low").sum())
    log = LOG_DIR / "stage8_final_qa_review_log.txt"
    log.write_text(
        "\n".join(
            [
                f"Stage 8 completed: {TODAY}",
                "Overall readiness: ready with minor revisions",
                f"High severity issues: {high}",
                f"Medium severity issues: {medium}",
                f"Low severity issues: {low}",
                f"QA report: {qa_path}",
                f"QA PDF: {qa_pdf}",
                f"Revised report: {revised_path}",
                f"Revised PDF: {revised_pdf}",
                f"Revised executive summary: {summary_path}",
                f"Revision checklist: {checklist_path}",
                "No estimation was performed.",
                "No preliminary result was produced.",
                "Stage 7 original was not overwritten.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    print(log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
