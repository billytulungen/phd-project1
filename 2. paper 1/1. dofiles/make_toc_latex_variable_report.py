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
    full = make_full_catalog()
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

    full_rows = []
    # Full catalog. Keep source traceability but truncate long strings so the PDF remains usable.
    for _, r in full.iterrows():
        source = r.get("Source question/codebook/raw data status", "")
        qtext = r.get("Original question text", "")
        if "NOT FOUND" in str(qtext) or "BELUM" in str(qtext) or not str(qtext).strip():
            qtext = "BELUM TERVERIFIKASI - perlu cek kuesioner/codebook/raw data"
        full_rows.append(
            [
                tex_escape(r.get("Variable ID", ""), 18),
                tex_escape(r.get("Dataset", ""), 22),
                tex_escape(r.get("Year/wave", ""), 45),
                tex_escape(r.get("Analysis variable name", ""), 34),
                tex_escape(r.get("Position in Theory of Change", ""), 28),
                tex_escape(r.get("Questionnaire module/block", ""), 35),
                tex_escape(r.get("Question number", ""), 26),
                tex_escape(qtext, 70),
                tex_escape(r.get("Raw variable name", ""), 45),
                tex_escape(r.get("Generation rule", ""), 55),
                tex_escape(compact_status(source), 55),
                tex_escape(r.get("Panel feasibility status", ""), 38),
            ]
        )

    full_count = len(full_rows)

    tex = rf"""\documentclass[10pt]{{article}}
\usepackage[a4paper,margin=0.7in]{{geometry}}
\usepackage{{fontspec}}
\setmainfont{{Helvetica}}
\usepackage{{amsmath,amssymb,mathtools}}
\usepackage{{booktabs,longtable,array,ragged2e,pdflscape}}
\usepackage{{graphicx}}
\usepackage{{tikz}}
\usetikzlibrary{{arrows.meta,positioning,shapes.geometric,fit,calc}}
\usepackage{{xcolor}}
\usepackage{{hyperref}}
\hypersetup{{colorlinks=true,linkcolor=blue!50!black,urlcolor=blue!50!black}}
\usepackage{{enumitem}}
\setlist{{nosep}}
\usepackage{{titlesec}}
\titleformat{{\section}}{{\Large\bfseries}}{{\thesection}}{{0.7em}}{{}}
\titleformat{{\subsection}}{{\large\bfseries}}{{\thesubsection}}{{0.7em}}{{}}
\newcolumntype{{P}}[1]{{>{{\RaggedRight\arraybackslash}}p{{#1}}}}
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
\resizebox{{\textwidth}}{{!}}{{%
\begin{{tikzpicture}}[
  node distance=1.25cm and 1.4cm,
  box/.style={{rectangle, rounded corners, draw=black!60, fill=blue!8, very thick, align=center, minimum width=3.0cm, minimum height=1.0cm}},
  mech/.style={{rectangle, rounded corners, draw=black!60, fill=orange!12, thick, align=center, minimum width=3.2cm, minimum height=0.85cm}},
  outcome/.style={{rectangle, rounded corners, draw=black!70, fill=red!10, very thick, align=center, minimum width=3.2cm, minimum height=1.0cm}},
  mod/.style={{rectangle, rounded corners, draw=black!60, fill=green!10, thick, align=center, minimum width=3.1cm, minimum height=0.85cm}},
  arrow/.style={{-{{Latex[length=3mm]}}, very thick}}
]
\node[box] (shock) {{Gempa bumi\\event, magnitude, depth}};
\node[box, right=of shock] (exposure) {{Exposure\\MMI, PGA, KRB, distance}};
\node[box, right=of exposure] (impact) {{Immediate impact\\kerusakan, disrupsi, mobilitas}};
\node[mech, above right=0.4cm and 1.2cm of impact] (positive) {{Conflict-increasing\\grievance, competition, disruption}};
\node[mech, below right=0.4cm and 1.2cm of impact] (negative) {{Conflict-dampening\\solidarity, aid, state response}};
\node[outcome, right=4.2cm of impact] (conflict) {{Outcome konflik\\PODES conflict, ACLED robustness}};
\node[mod, below=1.5cm of impact] (hetero) {{Heterogeneity\\poverty, social capital, state capacity, KRB}};
\draw[arrow] (shock) -- (exposure);
\draw[arrow] (exposure) -- (impact);
\draw[arrow] (impact) -- (positive);
\draw[arrow] (impact) -- (negative);
\draw[arrow] (positive) -- node[above, sloped] {{+ / ambiguous}} (conflict);
\draw[arrow] (negative) -- node[below, sloped] {{- / null}} (conflict);
\draw[arrow] (hetero) -- (positive);
\draw[arrow] (hetero) -- (negative);
\draw[arrow] (hetero.east) -- ++(2.6,0) |- (conflict.south);
\end{{tikzpicture}}
}}
\caption{{Theory of Change efek gempa terhadap konflik. Diagram ini bersifat konseptual dan belum menunjukkan hasil empiris.}}
\end{{figure}}

\section{{Competing Mechanisms dan Ekspektasi Arah}}

\begin{{figure}}[htbp]
\centering
\resizebox{{0.92\textwidth}}{{!}}{{%
\begin{{tikzpicture}}[
  node distance=0.85cm and 1.15cm,
  box/.style={{rectangle, rounded corners, draw=black!55, fill=gray!7, align=center, minimum width=3.1cm, minimum height=0.75cm}},
  posbox/.style={{rectangle, rounded corners, draw=red!60!black, fill=red!8, align=center, minimum width=3.5cm, minimum height=0.75cm}},
  negbox/.style={{rectangle, rounded corners, draw=teal!70!black, fill=teal!8, align=center, minimum width=3.5cm, minimum height=0.75cm}},
  arrow/.style={{-{{Latex[length=2.5mm]}}, thick}}
]
\node[box] (e) {{Earthquake exposure}};
\node[posbox, below left=of e] (p1) {{Economic grievance}};
\node[posbox, below=of p1] (p2) {{Resource competition}};
\node[posbox, below=of p2] (p3) {{Service/security disruption}};
\node[negbox, below right=of e] (n1) {{Social solidarity/gotong royong}};
\node[negbox, below=of n1] (n2) {{Aid and reconstruction}};
\node[negbox, below=of n2] (n3) {{Reduced mobility/opportunity}};
\node[box, below right=1.2cm and 1.0cm of p3] (y) {{Conflict outcome\\positive, negative, null, or heterogeneous}};
\draw[arrow] (e) -- (p1);
\draw[arrow] (e) -- (n1);
\draw[arrow] (p1) -- (y);
\draw[arrow] (p2) -- (y);
\draw[arrow] (p3) -- (y);
\draw[arrow] (n1) -- (y);
\draw[arrow] (n2) -- (y);
\draw[arrow] (n3) -- (y);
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
        "Full variable catalog with source and questionnaire traceability status",
        "tab:fullcatalog",
        [
            ("ID", "P{0.05\\linewidth}"),
            ("Dataset", "P{0.07\\linewidth}"),
            ("Years", "P{0.11\\linewidth}"),
            ("Variable", "P{0.10\\linewidth}"),
            ("TOC", "P{0.08\\linewidth}"),
            ("Module", "P{0.08\\linewidth}"),
            ("Question no.", "P{0.07\\linewidth}"),
            ("Question text/status", "P{0.16\\linewidth}"),
            ("Raw variable", "P{0.10\\linewidth}"),
            ("Generate rule", "P{0.12\\linewidth}"),
            ("Source status", "P{0.12\\linewidth}"),
            ("Panel status", "P{0.09\\linewidth}"),
        ],
        full_rows,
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
