#!/usr/bin/env python3
"""
Create a professional LaTeX/PDF Theory of Change report with variable mapping.

Inputs are Stage 1-8 outputs. This script does not estimate anything and does
not modify raw data. It creates a new standalone report in 5. output/drafts.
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


def read_csv(name: str) -> pd.DataFrame:
    path = TABLE_DIR / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def tex_escape(value: object, limit: int | None = None) -> str:
    text = "" if value is None else str(value)
    text = text.replace("\n", " ").replace("\r", " ")
    text = re.sub(r"\s+", " ", text).strip()
    if limit and len(text) > limit:
        text = text[: limit - 3].rstrip() + "..."
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(ch, ch) for ch in text)


def compact_status(text: str) -> str:
    text = text or ""
    if "not found" in text.lower() or "manual" in text.lower() or "BELUM" in text:
        return "Perlu verifikasi sumber"
    if "Verified from raw data and codebook" in text:
        return "Raw+codebook verified; wording perlu cek"
    if "Verified from raw data" in text:
        return "Raw metadata verified"
    return text


def panelizable_flag(text: str) -> str:
    status = (text or "").lower()
    if "panel-comparable" in status or "panel comparable" in status:
        if "harmonization" in status:
            return "Yes - after harmonization"
        return "Yes"
    if "repeated cross-section" in status or "repeated cross section" in status:
        return "Repeated CS"
    if "not" in status and ("panel" in status or "comparable" in status):
        return "No / not comparable"
    if "manual" in status or "review" in status or "verify" in status:
        return "Needs review"
    if not status.strip():
        return "Needs review"
    return "Needs review"


def longtable(caption: str, label: str, columns: list[tuple[str, str]], rows: list[list[str]], fontsize: str = r"\scriptsize") -> str:
    colspec = "@{}" + "".join(spec for _, spec in columns) + "@{}"
    header = " & ".join(tex_escape(name) for name, _ in columns) + r" \\"
    body_lines = []
    for row in rows:
        body_lines.append(" & ".join(row) + r" \\")
    return rf"""
{fontsize}
\begin{{longtable}}{{{colspec}}}
\caption{{{tex_escape(caption)}}}\label{{{label}}}\\
\toprule
{header}
\midrule
\endfirsthead
\caption[]{{{tex_escape(caption)} (continued)}}\\
\toprule
{header}
\midrule
\endhead
\midrule
\multicolumn{{{len(columns)}}}{{r}}{{Continued on next page}}\\
\endfoot
\bottomrule
\endlastfoot
{chr(10).join(body_lines)}
\end{{longtable}}
\normalsize
"""


def table_rows(df: pd.DataFrame, cols: list[tuple[str, int | None]], max_rows: int | None = None) -> list[list[str]]:
    if df.empty:
        return [[tex_escape("File not found / no rows"), tex_escape(""), tex_escape("")]]
    sub = df.head(max_rows).copy() if max_rows else df.copy()
    rows = []
    for _, r in sub.iterrows():
        rows.append([tex_escape(r.get(col, ""), limit) for col, limit in cols])
    return rows


def make_full_catalog() -> pd.DataFrame:
    stage6 = read_csv("stage6_variable_suitability_master.csv")
    stage4 = read_csv("stage4_verified_master_variable_catalog.csv")
    if stage6.empty:
        return pd.DataFrame()
    keep = [
        "Variable ID",
        "Dataset",
        "Year/wave",
        "Analysis variable name",
        "Conceptual construct",
        "Position in Theory of Change",
        "Candidate use",
        "Source question/codebook/raw data status",
        "Panel feasibility status",
        "Suitability classification",
        "Recommended next step",
    ]
    out = stage6[[c for c in keep if c in stage6.columns]].copy()

    if not stage4.empty and "Variable ID" in stage4.columns:
        add = stage4[
            [
                c
                for c in [
                    "Variable ID",
                    "Questionnaire module/block",
                    "Question number",
                    "Original question text",
                    "Original answer categories",
                    "Raw variable name",
                    "Generated variable name",
                    "Generation rule",
                    "Verification status",
                    "Remaining issue",
                ]
                if c in stage4.columns
            ]
        ].drop_duplicates("Variable ID")
        out = out.merge(add, on="Variable ID", how="left")

    for col in [
        "Questionnaire module/block",
        "Question number",
        "Original question text",
        "Original answer categories",
        "Raw variable name",
        "Generated variable name",
        "Generation rule",
        "Verification status",
        "Remaining issue",
    ]:
        if col not in out.columns:
            out[col] = "BELUM TERVERIFIKASI - perlu cek kuesioner/codebook/raw data"
        out[col] = out[col].replace("", "BELUM TERVERIFIKASI - perlu cek kuesioner/codebook/raw data")
    return out


def write_summary_csv(full: pd.DataFrame) -> Path:
    path = TABLE_DIR / "toc_latex_variable_catalog_from_stage1_8.csv"
    full.to_csv(path, index=False, quoting=csv.QUOTE_MINIMAL)
    return path


def build_tex() -> str:
    exposure = read_csv("stage7_table6_earthquake_exposure_candidates.csv")
    conflict = read_csv("stage7_table5_conflict_outcome_candidates.csv")
    mechanism = read_csv("stage7_table3_mechanism_candidate_variables.csv")
    hetero = read_csv("stage7_table4_heterogeneity_candidate_variables.csv")
    dataset = read_csv("stage7_table1_dataset_suitability_matrix.csv")
    gaps = read_csv("stage8_data_gap_priority_table.csv")
    q_audit_summary = read_csv("questionnaire_content_audit_summary_podes_susenas.csv")
    q_refined = read_csv("questionnaire_refined_candidate_examples_podes_susenas.csv")
    full = make_full_catalog()
    if not full.empty:
        full["Panelizable?"] = full["Panel feasibility status"].map(panelizable_flag)
    write_summary_csv(full)

    exposure_rows = table_rows(
        exposure,
        [
            ("Exposure candidate", 32),
            ("Spatial data source", 32),
            ("Time dimension", 80),
            ("Strength", 45),
            ("Required processing", 95),
        ],
    )
    conflict_rows = table_rows(
        conflict,
        [
            ("Conflict outcome candidate", 38),
            ("Dataset", 20),
            ("Year/wave", 70),
            ("Panel feasibility", 50),
            ("Source question status", 95),
            ("Recommendation", 80),
        ],
    )
    mechanism_rows = table_rows(
        mechanism,
        [
            ("Mechanism pathway", 50),
            ("Candidate variables", 120),
            ("Dataset", 65),
            ("Panel/repeated cross-section feasibility", 80),
            ("Number of candidate rows", 10),
        ],
    )
    hetero_rows = table_rows(
        hetero,
        [
            ("Heterogeneity dimension", 55),
            ("Candidate variables", 115),
            ("Dataset", 70),
            ("Panel/repeated cross-section feasibility", 80),
            ("Number of candidate rows", 10),
        ],
    )
    dataset_rows = table_rows(
        dataset,
        [
            ("Dataset", 25),
            ("Potential role in research", 100),
            ("Main strengths", 85),
            ("Main limitations", 95),
            ("Recommendation for promoter discussion", 95),
        ],
    )
    gaps_rows = table_rows(
        gaps,
        [
            ("Missing data/document", 70),
            ("Dataset", 35),
            ("Priority", 12),
            ("Needed before estimation?", 12),
            ("Recommended action", 100),
        ],
    )
    q_audit_rows = table_rows(
        q_audit_summary,
        [
            ("dataset", 12),
            ("year", 8),
            ("domain", 36),
            ("n_hits", 8),
            ("n_sources", 8),
        ],
        max_rows=120,
    )
    q_refined_rows = table_rows(
        q_refined,
        [
            ("candidate_domain", 30),
            ("dataset", 12),
            ("year", 8),
            ("source_file", 65),
            ("page_or_sheet", 22),
            ("question_number_guess", 24),
            ("snippet", 110),
            ("status", 60),
        ],
        max_rows=80,
    )
    if full.empty:
        panel_summary_rows = [[tex_escape("File not found / no rows"), tex_escape(""), tex_escape("")]]
    else:
        panel_summary = (
            full.groupby(["Dataset", "Panelizable?"], dropna=False)
            .size()
            .reset_index(name="N")
            .sort_values(["Dataset", "Panelizable?"])
        )
        panel_summary_rows = [
            [
                tex_escape(r.get("Dataset", ""), 35),
                tex_escape(r.get("Panelizable?", ""), 30),
                tex_escape(r.get("N", "")),
            ]
            for _, r in panel_summary.iterrows()
        ]

    full_trace_rows = []
    full_code_rows = []
    # Full catalog. Keep source traceability but truncate long strings so the PDF remains usable.
    for _, r in full.iterrows():
        qtext = r.get("Original question text", "")
        if "NOT FOUND" in str(qtext) or "BELUM" in str(qtext) or not str(qtext).strip():
            qtext = "BELUM TERVERIFIKASI - perlu cek kuesioner/codebook/raw data"
        full_trace_rows.append(
            [
                tex_escape(r.get("Variable ID", ""), 18),
                tex_escape(r.get("Dataset", ""), 22),
                tex_escape(r.get("Year/wave", ""), 45),
                tex_escape(r.get("Analysis variable name", ""), 34),
                tex_escape(r.get("Position in Theory of Change", ""), 28),
                tex_escape(r.get("Questionnaire module/block", ""), 35),
                tex_escape(r.get("Question number", ""), 26),
                tex_escape(qtext, 70),
                tex_escape(r.get("Panelizable?", ""), 28),
                tex_escape(r.get("Panel feasibility status", ""), 38),
            ]
        )
        full_code_rows.append(
            [
                tex_escape(r.get("Variable ID", ""), 18),
                tex_escape(r.get("Analysis variable name", ""), 34),
                tex_escape(r.get("Original answer categories", ""), 55),
                tex_escape(r.get("Raw variable name", ""), 55),
                tex_escape(r.get("Generated variable name", ""), 40),
                tex_escape(r.get("Generation rule", ""), 80),
                tex_escape(r.get("Missing value codes", ""), 45),
            ]
        )

    full_count = len(full_trace_rows)

    tex = rf"""\documentclass[10pt]{{article}}
\usepackage[a4paper,margin=0.7in]{{geometry}}
\usepackage{{fontspec}}
\setmainfont{{Helvetica}}
\usepackage{{amsmath,amssymb,mathtools}}
\usepackage{{booktabs,longtable,array,ragged2e,pdflscape}}
\usepackage{{graphicx}}
\usepackage{{tikz}}
\usetikzlibrary{{arrows.meta,positioning,shapes.geometric,fit,calc,backgrounds}}
\usepackage{{xcolor}}
\usepackage{{hyperref}}
\hypersetup{{colorlinks=true,linkcolor=blue!50!black,urlcolor=blue!50!black}}
\usepackage{{enumitem}}
\setlist{{nosep}}
\usepackage{{titlesec}}
\titleformat{{\section}}{{\Large\bfseries}}{{\thesection}}{{0.7em}}{{}}
\titleformat{{\subsection}}{{\large\bfseries}}{{\thesubsection}}{{0.7em}}{{}}
\newcolumntype{{P}}[1]{{>{{\RaggedRight\arraybackslash}}p{{#1}}}}
\setlength{{\tabcolsep}}{{2.5pt}}
\renewcommand{{\arraystretch}}{{1.05}}
\newcommand{{\statusnote}}{{\textit{{BELUM TERVERIFIKASI - perlu cek kuesioner/codebook/raw data jika field sumber belum tersedia.}}}}

\title{{Theory of Change dan Katalog Variabel\\Efek Gempa Bumi terhadap Konflik}}
\author{{Prepared from Stage 1--8 Outputs}}
\date{{{tex_escape(TODAY)}}}

\begin{{document}}
\maketitle
\begin{{center}}
\fbox{{\begin{{minipage}}{{0.92\textwidth}}
Dokumen ini adalah sintesis Theory of Change dan katalog variabel berbasis output Stage 1--8. Dokumen ini \textbf{{tidak memuat estimasi}}, \textbf{{bukan preliminary result}}, dan \textbf{{tidak menyimpulkan arah efek empiris}}. Nomor pertanyaan, wording kuesioner, raw variable, dan kode jawaban hanya dianggap final bila sudah terverifikasi di output Stage 4--8; jika belum, statusnya ditulis sebagai belum terverifikasi.
\end{{minipage}}}}
\end{{center}}
\tableofcontents
\newpage

\section{{Pertanyaan Riset dan Prinsip Identifikasi}}

Pertanyaan utama adalah apakah paparan gempa bumi berpotensi memengaruhi konflik komunal atau perkelahian massal. Arah efek tidak diasumsikan satu arah. Secara konseptual, shock gempa dapat meningkatkan konflik melalui tekanan ekonomi dan disrupsi sosial, tetapi juga dapat menurunkan konflik melalui solidaritas, gotong royong, peningkatan respons negara, atau penurunan kesempatan mobilisasi konflik.

Estimand konseptual untuk total effect dapat ditulis sebagai:
\begin{{equation}}
Y_{{v,t}} = \beta E_{{v,t-\ell}} + \mu_v + \lambda_t + X_{{v,t-\ell}}'\gamma + \varepsilon_{{v,t}},
\end{{equation}}
di mana $Y_{{v,t}}$ adalah outcome konflik di wilayah $v$ pada tahun/wave $t$, $E_{{v,t-\ell}}$ adalah exposure gempa yang dilag, $\mu_v$ adalah fixed effect wilayah, dan $\lambda_t$ adalah fixed effect waktu. Persamaan ini hanya kerangka konseptual; dokumen ini tidak melakukan estimasi.

Untuk mekanisme, variabel mekanisme diperlakukan sebagai \emph{{mechanism outcome}}, bukan control otomatis:
\begin{{equation}}
M^k_{{v,t}} = \theta_k E_{{v,t-\ell}} + \mu_v + \lambda_t + X_{{v,t-\ell}}'\delta_k + u^k_{{v,t}},
\end{{equation}}
dengan $M^k_{{v,t}}$ sebagai mekanisme $k$, misalnya welfare, layanan publik, state capacity, bantuan, atau social cohesion. Jika $M^k_{{v,t}}$ berada setelah gempa, memasukkannya sebagai control dalam model total effect dapat menciptakan \emph{{bad-control problem}}.

Heterogeneity dapat dikonseptualisasikan sebagai:
\begin{{equation}}
Y_{{v,t}} = \beta E_{{v,t-\ell}} + \phi \left(E_{{v,t-\ell}}\times H_{{v,0}}\right) + \mu_v + \lambda_t + X_{{v,t-\ell}}'\gamma + \varepsilon_{{v,t}},
\end{{equation}}
di mana $H_{{v,0}}$ sebaiknya baseline atau pre-treatment heterogeneity, bukan variabel pascagempa.

\section{{Theory of Change: Diagram Utama}}

\begin{{figure}}[htbp]
\centering
\resizebox{{0.98\textwidth}}{{!}}{{%
\begin{{tikzpicture}}[
  node distance=1cm and 1cm,
  shock/.style={{rectangle, rounded corners=2pt, draw=black!70, fill=black!4, line width=0.8pt, align=center, text width=2.25cm, minimum height=0.95cm, font=\small}},
  exposure/.style={{rectangle, rounded corners=2pt, draw=blue!65!black, fill=blue!7, line width=0.9pt, align=center, text width=2.50cm, minimum height=0.95cm, font=\small}},
  impact/.style={{rectangle, rounded corners=2pt, draw=violet!65!black, fill=violet!7, line width=0.9pt, align=center, text width=2.65cm, minimum height=0.95cm, font=\small}},
  pospath/.style={{rectangle, rounded corners=2pt, draw=red!65!black, fill=red!7, line width=0.85pt, align=center, text width=4.0cm, minimum height=1.25cm, font=\small}},
  negpath/.style={{rectangle, rounded corners=2pt, draw=teal!65!black, fill=teal!8, line width=0.85pt, align=center, text width=4.0cm, minimum height=1.25cm, font=\small}},
  outcome/.style={{rectangle, rounded corners=2pt, draw=black!75, fill=gray!8, line width=1pt, align=center, text width=3.00cm, minimum height=1.15cm, font=\small}},
  mod/.style={{rectangle, rounded corners=2pt, draw=green!45!black, fill=green!8, line width=0.8pt, align=center, text width=6.1cm, minimum height=0.85cm, font=\small}},
  datanote/.style={{font=\scriptsize, align=center, text=black!65}},
  junction/.style={{circle, fill=black!65, inner sep=1.3pt}},
  arrow/.style={{-{{Latex[length=2.8mm,width=2mm]}}, line width=0.8pt, draw=black!75, shorten >=1.8pt, shorten <=1.8pt}},
  laneup/.style={{-{{Latex[length=2.8mm,width=2mm]}}, line width=0.9pt, draw=red!65!black, shorten >=2.2pt, shorten <=2.2pt}},
  lanedown/.style={{-{{Latex[length=2.8mm,width=2mm]}}, line width=0.9pt, draw=teal!65!black, shorten >=2.2pt, shorten <=2.2pt}},
  dasharrow/.style={{-{{Latex[length=2.3mm,width=1.6mm]}}, line width=0.65pt, draw=black!48, dashed, shorten >=2pt, shorten <=2pt}}
]
\node[shock] (shock) at (0,0) {{Gempa bumi\\event parameters}};
\node[exposure] (exposure) at (3.15,0) {{Exposure\\MMI, PGA/PGV, distance}};
\node[impact] (impact) at (6.55,0) {{Immediate impact\\damage and disruption}};
\node[junction] (split) at (8.45,0) {{}};
\node[pospath] (positive) at (11.35,1.65) {{\textbf{{Conflict-increasing pressure}}\\grievance, competition,\\service/security disruption}};
\node[negpath] (negative) at (11.35,-1.75) {{\textbf{{Conflict-dampening pressure}}\\gotong royong, aid response,\\reduced mobility/opportunity}};
\node[junction] (merge) at (14.25,0) {{}};
\node[outcome] (conflict) at (16.3,0) {{Conflict outcomes\\PODES; ACLED robustness}};
\node[mod] (hetero) at (9.3,-3.55) {{Baseline moderators: poverty, social capital, state capacity, infrastructure, KRB risk}};
\node[datanote] at (3.15,-0.86) {{USGS ShakeMap/GIS}};
\node[datanote] at (16.3,-0.86) {{PODES; ACLED}};

\begin{{scope}}[on background layer]
\draw[arrow] (shock.east) -- (exposure.west);
\draw[arrow] (exposure.east) -- (impact.west);
\draw[arrow] (impact.east) -- (split.west);
\draw[laneup] (split) |- (positive.west);
\draw[lanedown] (split) |- (negative.west);
\draw[laneup] (positive.east) -| (merge);
\draw[lanedown] (negative.east) -| (merge);
\draw[arrow] (merge.east) -- (conflict.west);
\draw[dasharrow] (hetero.north) -- (split.south);
\end{{scope}}
\end{{tikzpicture}}
}}
\caption{{Theory of Change efek gempa terhadap konflik. Diagram ini bersifat konseptual dan belum menunjukkan hasil empiris.}}
\end{{figure}}

\section{{Competing Mechanisms dan Ekspektasi Arah}}

\begin{{figure}}[htbp]
\centering
\resizebox{{0.92\textwidth}}{{!}}{{%
\begin{{tikzpicture}}[
  node distance=0.8cm and 1cm,
  root/.style={{rectangle, rounded corners=2pt, draw=black!70, fill=black!4, line width=0.9pt, align=center, text width=3.0cm, minimum height=0.9cm, font=\small}},
  posbox/.style={{rectangle, rounded corners=2pt, draw=red!65!black, fill=red!7, line width=0.85pt, align=left, text width=4.65cm, minimum height=1.55cm, inner sep=6pt, font=\small}},
  negbox/.style={{rectangle, rounded corners=2pt, draw=teal!65!black, fill=teal!8, line width=0.85pt, align=left, text width=4.65cm, minimum height=1.55cm, inner sep=6pt, font=\small}},
  endbox/.style={{rectangle, rounded corners=2pt, draw=black!70, fill=gray!8, line width=0.9pt, align=center, text width=3.8cm, minimum height=1.1cm, font=\small}},
  arrow/.style={{-{{Latex[length=2.5mm,width=1.8mm]}}, line width=0.78pt, draw=black!70, shorten >=2pt, shorten <=2pt}},
  posarrow/.style={{-{{Latex[length=2.5mm,width=1.8mm]}}, line width=0.9pt, draw=red!65!black, shorten >=2pt, shorten <=2pt}},
  negarrow/.style={{-{{Latex[length=2.5mm,width=1.8mm]}}, line width=0.9pt, draw=teal!65!black, shorten >=2pt, shorten <=2pt}}
]
\node[root] (e) at (0,0) {{Earthquake exposure}};
\node[posbox] (pos) at (4.5,1.25) {{\centering\textbf{{Conflict-increasing mechanisms}}\\[-1pt]
Economic grievance\\
Resource competition\\
Service/security disruption}};
\node[negbox] (neg) at (4.5,-1.25) {{\centering\textbf{{Conflict-dampening mechanisms}}\\[-1pt]
Social solidarity/gotong royong\\
Aid and reconstruction\\
Reduced mobility/opportunity}};
\node[endbox] (y) at (9.6,0) {{Conflict outcome\\positive, negative, null, or heterogeneous}};
\begin{{scope}}[on background layer]
\draw[arrow] (e.east) -- ++(0.7,0) |- (pos.west);
\draw[arrow] (e.east) -- ++(0.7,0) |- (neg.west);
\draw[posarrow] (pos.east) -- ++(0.75,0) |- (y.north west);
\draw[negarrow] (neg.east) -- ++(0.75,0) |- (y.south west);
\end{{scope}}
\end{{tikzpicture}}
}}
\caption{{Competing mechanisms. Tanda total effect bergantung pada mekanisme mana yang dominan dan pada heterogeneity lokal.}}
\end{{figure}}

\section{{Peran Dataset}}

PODES berpotensi menjadi sumber utama outcome konflik dan variabel konteks desa. Data spasial gempa berpotensi menjadi sumber utama exposure/treatment. SUSENAS berpotensi menyediakan mekanisme welfare, konsumsi, pekerjaan, bantuan sosial, perumahan, dan demografi setelah raw microdata dengan ID desa dan survey design diverifikasi. IFLS berpotensi menjadi supplementary source untuk panel rumah tangga/individu, social capital, migrasi, dan validasi jika geocode dan panel identifiers tersedia.

{longtable(
        "Dataset suitability matrix dari Stage 7/8",
        "tab:dataset",
        [
            ("Dataset", "P{0.13\\linewidth}"),
            ("Potential role", "P{0.24\\linewidth}"),
            ("Strengths", "P{0.20\\linewidth}"),
            ("Limitations", "P{0.22\\linewidth}"),
            ("Recommendation", "P{0.21\\linewidth}"),
        ],
        dataset_rows,
        r"\footnotesize",
    )}

{longtable(
        "Panelability summary by dataset from Stage 6/8",
        "tab:panelability",
        [
            ("Dataset", "P{0.45\\linewidth}"),
            ("Panelizable?", "P{0.35\\linewidth}"),
            ("N variables", "P{0.15\\linewidth}"),
        ],
        panel_summary_rows,
        r"\footnotesize",
    )}

\section{{Audit Ulang Kuesioner PODES dan SUSENAS}}

Audit ulang membaca langsung kuesioner PDF dan layout/metadata Excel lokal untuk PODES dan SUSENAS. Audit ini memperkuat traceability, tetapi tetap bukan final variable dictionary: sebuah variabel baru boleh dianggap siap hanya jika raw variable name, nomor/teks pertanyaan, kode jawaban, missing value, dan comparability lintas tahun sudah cocok.

Implikasi awal dari audit:
\begin{{itemize}}
\item PODES adalah sumber paling kuat untuk outcome konflik, social cohesion/gotong royong, state/security capacity, bencana, dan infrastruktur/layanan desa.
\item SUSENAS lebih tepat untuk mekanisme welfare/konsumsi, pekerjaan/pendapatan, bantuan sosial, perumahan, dan layanan dasar rumah tangga, terutama jika ID desa, bobot, strata/PSU, dan desain survei tersedia di raw data.
\item IFLS tetap berguna sebagai validasi/supplement untuk social capital dan mekanisme rumah tangga, tetapi tidak menggantikan PODES/SUSENAS untuk panel utama desa-tahun.
\end{{itemize}}

\begin{{landscape}}
{longtable(
        "Questionnaire content audit coverage by dataset-year-domain",
        "tab:q_audit_summary",
        [
            ("Dataset", "P{0.09\\linewidth}"),
            ("Year", "P{0.06\\linewidth}"),
            ("Domain", "P{0.35\\linewidth}"),
            ("Hits", "P{0.07\\linewidth}"),
            ("Sources", "P{0.07\\linewidth}"),
        ],
        q_audit_rows,
        r"\scriptsize",
    )}
\end{{landscape}}

\begin{{landscape}}
{longtable(
        "Refined questionnaire-backed candidate examples",
        "tab:q_refined_examples",
        [
            ("Domain", "P{0.13\\linewidth}"),
            ("Dataset", "P{0.06\\linewidth}"),
            ("Year", "P{0.05\\linewidth}"),
            ("Source file", "P{0.20\\linewidth}"),
            ("Page/sheet", "P{0.09\\linewidth}"),
            ("Question guess", "P{0.08\\linewidth}"),
            ("Extracted snippet", "P{0.27\\linewidth}"),
            ("Status", "P{0.12\\linewidth}"),
        ],
        q_refined_rows,
        r"\tiny",
    )}
\end{{landscape}}

\section{{Variabel Exposure Gempa}}

Exposure utama yang direkomendasikan untuk diskusi adalah MMI kontinu dan indikator MMI $\geq$ VI, dengan PGA/PGA-implied MMI sebagai robustness. Semua exposure memerlukan audit CRS, overlay rule, exposure window, lag convention, dan crosswalk wilayah sebelum estimasi.

\begin{{landscape}}
{longtable(
        "Candidate earthquake exposure variables",
        "tab:exposure",
        [
            ("Variable", "P{0.11\\linewidth}"),
            ("Source", "P{0.13\\linewidth}"),
            ("Time dimension", "P{0.27\\linewidth}"),
            ("Strength", "P{0.18\\linewidth}"),
            ("Required processing", "P{0.31\\linewidth}"),
        ],
        exposure_rows,
        r"\scriptsize",
    )}
\end{{landscape}}

\section{{Variabel Outcome Konflik}}

Outcome utama yang paling layak diprioritaskan adalah \texttt{{conflict\_any}} dari PODES, dengan type-specific conflict sebagai robustness. Namun exact question wording, value labels, recall period, dan raw variable names tetap perlu diverifikasi lintas wave sebelum estimasi.

\begin{{landscape}}
{longtable(
        "Candidate conflict outcome variables",
        "tab:conflict",
        [
            ("Variable", "P{0.12\\linewidth}"),
            ("Dataset", "P{0.08\\linewidth}"),
            ("Years/waves", "P{0.17\\linewidth}"),
            ("Panel status", "P{0.15\\linewidth}"),
            ("Question/source status", "P{0.25\\linewidth}"),
            ("Recommendation", "P{0.23\\linewidth}"),
        ],
        conflict_rows,
        r"\scriptsize",
    )}
\end{{landscape}}

\section{{Mechanism Variables}}

Mechanism variables diperlakukan sebagai outcome mekanisme. Untuk tahap awal, mekanisme PODES seperti public service disruption, infrastructure/basic services, state capacity/security, dan social cohesion/gotong royong lebih dekat dengan unit desa. Mekanisme SUSENAS seperti welfare, consumption, employment, assistance, dan housing sangat penting tetapi belum siap estimasi sebelum raw data dan survey design verified.

\begin{{landscape}}
{longtable(
        "Mechanism pathways and candidate variables",
        "tab:mechanism",
        [
            ("Mechanism", "P{0.17\\linewidth}"),
            ("Candidate variables", "P{0.35\\linewidth}"),
            ("Datasets", "P{0.18\\linewidth}"),
            ("Feasibility", "P{0.22\\linewidth}"),
            ("Rows", "P{0.05\\linewidth}"),
        ],
        mechanism_rows,
        r"\scriptsize",
    )}
\end{{landscape}}

\section{{Heterogeneity Variables}}

Heterogeneity variables sebaiknya baseline atau pre-treatment. Dimensi yang paling relevan adalah baseline poverty/welfare, baseline conflict, state capacity, social cohesion, infrastructure/service access, settlement structure, dan earthquake hazard/intensity.

\begin{{landscape}}
{longtable(
        "Heterogeneity dimensions and candidate variables",
        "tab:heterogeneity",
        [
            ("Dimension", "P{0.18\\linewidth}"),
            ("Candidate variables", "P{0.34\\linewidth}"),
            ("Datasets", "P{0.18\\linewidth}"),
            ("Feasibility", "P{0.22\\linewidth}"),
            ("Rows", "P{0.05\\linewidth}"),
        ],
        hetero_rows,
        r"\scriptsize",
    )}
\end{{landscape}}

\section{{Data Gaps Prioritas}}

{longtable(
        "Priority data gaps before estimation",
        "tab:gaps",
        [
            ("Missing document/data", "P{0.28\\linewidth}"),
            ("Dataset", "P{0.12\\linewidth}"),
            ("Priority", "P{0.08\\linewidth}"),
            ("Before estimation?", "P{0.10\\linewidth}"),
            ("Recommended action", "P{0.42\\linewidth}"),
        ],
        gaps_rows,
        r"\footnotesize",
    )}

\section{{Appendix: Full Variable Catalog from Stage 1--8}}

Appendix ini memuat {full_count} kandidat variabel dari output Stage 1--8. Kolom pertanyaan kuesioner dan raw variable mengikuti hasil Stage 4/6. Jika kolom berisi \statusnote, artinya informasi tersebut belum berhasil diverifikasi secara langsung dan tidak boleh dikutip sebagai nomor pertanyaan atau wording final.

\begin{{landscape}}
{longtable(
        "Full variable catalog: questionnaire traceability and panelability",
        "tab:fullcatalog_trace",
        [
            ("ID", "P{0.047\\linewidth}"),
            ("Dataset", "P{0.065\\linewidth}"),
            ("Years", "P{0.095\\linewidth}"),
            ("Analysis variable", "P{0.105\\linewidth}"),
            ("TOC", "P{0.065\\linewidth}"),
            ("Module/block", "P{0.080\\linewidth}"),
            ("Question no.", "P{0.055\\linewidth}"),
            ("Question text/status", "P{0.185\\linewidth}"),
            ("Panelizable?", "P{0.075\\linewidth}"),
            ("Panel status", "P{0.075\\linewidth}"),
        ],
        full_trace_rows,
        r"\tiny",
    )}
\end{{landscape}}

\begin{{landscape}}
{longtable(
        "Full variable catalog: raw variables, answer codes, and generation rules",
        "tab:fullcatalog_code",
        [
            ("ID", "P{0.055\\linewidth}"),
            ("Analysis variable", "P{0.125\\linewidth}"),
            ("Answer codes", "P{0.160\\linewidth}"),
            ("Raw variable", "P{0.160\\linewidth}"),
            ("Generated variable", "P{0.115\\linewidth}"),
            ("Generate rule", "P{0.210\\linewidth}"),
            ("Missing value rule", "P{0.075\\linewidth}"),
        ],
        full_code_rows,
        r"\tiny",
    )}
\end{{landscape}}

\end{{document}}
"""
    return tex


def main() -> None:
    DRAFT_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    tex = build_tex()
    tex_path = DRAFT_DIR / "toc_latex_professional_variable_mapping_stage1_8.tex"
    pdf_path = DRAFT_DIR / "toc_latex_professional_variable_mapping_stage1_8.pdf"
    tex_path.write_text(tex, encoding="utf-8")

    # Compile twice for TOC and longtable references.
    for _ in range(2):
        subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
            cwd=str(DRAFT_DIR),
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

    log = LOG_DIR / "toc_latex_professional_variable_mapping_stage1_8_log.txt"
    log.write_text(
        "\n".join(
            [
                f"Created: {TODAY}",
                f"TeX: {tex_path}",
                f"PDF: {pdf_path}",
                f"Variable catalog CSV: {TABLE_DIR / 'toc_latex_variable_catalog_from_stage1_8.csv'}",
                "No estimation was performed.",
                "Question text/number fields are marked unverified when not found in Stage 4/6.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    print(log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
