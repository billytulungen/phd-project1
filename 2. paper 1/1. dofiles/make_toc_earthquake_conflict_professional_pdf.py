#!/usr/bin/env python3
"""
Generate a professional Indonesian Theory of Change PDF for Paper 1.

Inputs:
  - 5. output/tables/toc_mechanism_variables_podes_susenas_id.csv

Outputs:
  - 5. output/drafts/toc_earthquake_conflict_professional.tex
  - 5. output/drafts/toc_earthquake_conflict_professional.pdf
"""

from __future__ import annotations

import csv
import subprocess
from pathlib import Path


ROOT = Path("/Users/billytulungen/PhD Project")
PAPER = ROOT / "2. paper 1"
TABLES = PAPER / "5. output" / "tables"
DRAFTS = PAPER / "5. output" / "drafts"
CSV_IN = TABLES / "toc_mechanism_variables_podes_susenas_id.csv"
TEX_OUT = DRAFTS / "toc_earthquake_conflict_professional.tex"
PDF_OUT = DRAFTS / "toc_earthquake_conflict_professional.pdf"


def tex_escape(x: object) -> str:
    s = "" if x is None else str(x)
    repl = {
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
    return "".join(repl.get(ch, ch) for ch in s)


def read_rows() -> list[dict[str, str]]:
    with CSV_IN.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def plusminus(x: str) -> str:
    x = (x or "").strip()
    if x == "+":
        return r"$+$"
    if x == "-":
        return r"$-$"
    if x in {"+/-", "-/+"}:
        return r"$\pm$"
    return tex_escape(x)


def short_feasibility(text: str) -> str:
    low = (text or "").lower()
    if "sangat feasible" in low:
        return "Utama"
    if "paling cocok" in low:
        return "Utama"
    if "feasible" in low and "parsial" not in low:
        return "Feasible"
    if "parsial" in low:
        return "Parsial"
    if "tidak" in low or "bukan" in low:
        return "Terbatas"
    return "Perlu cek"


def compact_years(years: str) -> str:
    return tex_escape(years).replace("; ", r";\newline ")


def write_tex(rows: list[dict[str, str]]) -> None:
    DRAFTS.mkdir(parents=True, exist_ok=True)
    selected_main = [
        ("Exposure", "MMI/PGA/PGV", "USGS ShakeMap + GIS desa", "Event-level mean across pixels, then annual/window maximum; lagged by actual PODES field timing.", "2002/2005/2008/2011/2014/2018/2021/2024 windows"),
        ("Outcome", "conflict_any / conflict_intergroup", "PODES", "Binary indicator for mass fighting/intergroup conflict, harmonized by wave from PODES questionnaire/layout.", "PODES 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024"),
        ("Sample", "in_sample", "KRB + village boundary", "Villages in medium/high seismic hazard zones; village-year panel harmonized to base boundaries.", "All PODES waves after crosswalk"),
        ("Robustness outcome", "conflict_acled", "ACLED", "Any geocoded communal event matched to village; robustness only.", "2018, 2021, 2024 overlap"),
    ]

    mechanism_overview = []
    for row in rows:
        mechanism_overview.append(
            [
                row.get("variable", ""),
                row.get("cluster", ""),
                row.get("dataset", ""),
                row.get("years", ""),
                short_feasibility(row.get("feasibility", "")),
                row.get("expected_mmi_to_mechanism", ""),
                row.get("expected_mechanism_to_conflict", ""),
            ]
        )

    lines: list[str] = []
    lines.append(r"""\documentclass[11pt]{article}
\usepackage[a4paper,margin=0.8in]{geometry}
\usepackage{pdflscape}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{tabularx}
\usepackage{ragged2e}
\usepackage{xcolor}
\usepackage{hyperref}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,fit,calc,shapes.geometric}
\usepackage{enumitem}
\usepackage{caption}
\usepackage{titlesec}
\definecolor{navy}{HTML}{1F3A5F}
\definecolor{teal}{HTML}{0F766E}
\definecolor{amber}{HTML}{B7791F}
\definecolor{redsoft}{HTML}{B91C1C}
\definecolor{graybg}{HTML}{F7F7F7}
\definecolor{linegray}{HTML}{9CA3AF}
\hypersetup{colorlinks=true,linkcolor=navy,urlcolor=teal,citecolor=navy}
\titleformat{\section}{\Large\bfseries\color{navy}}{\thesection}{0.6em}{}
\titleformat{\subsection}{\large\bfseries\color{teal}}{\thesubsection}{0.6em}{}
\newcolumntype{Y}{>{\RaggedRight\arraybackslash}X}
\newcolumntype{P}[1]{>{\RaggedRight\arraybackslash}p{#1}}
\setlist[itemize]{leftmargin=1.2em,itemsep=0.2em,topsep=0.2em}
\setlength{\parskip}{0.45em}
\setlength{\parindent}{0pt}

\title{\textbf{Theory of Change: Efek Gempa Bumi terhadap Konflik Komunal}\\
\large Paper 1 - Earthquake Exposure, Mechanisms, and Mass Fighting in Indonesia}
\author{Draft riset - untuk diskusi variabel dan mekanisme}
\date{\today}

\begin{document}
\maketitle

\begin{abstract}
Dokumen ini menyusun Theory of Change efek paparan gempa bumi terhadap konflik komunal dengan treatment utama berbasis intensitas guncangan geofisika (MMI, serta PGA/PGV sebagai robustness), outcome utama perkelahian massal/konflik dari PODES, dan kandidat mechanism outcomes dari PODES serta SUSENAS. Dokumen ini belum melaporkan hasil estimasi baru. Tujuannya adalah mengunci logika kausal, daftar proksi, periode data, arah ekspektasi, dan kelayakan panel sebelum estimasi mekanisme dijalankan.
\end{abstract}

\section{Pertanyaan Riset dan Estimand}

Pertanyaan utama paper:
\[
\text{Apakah paparan gempa kuat mempengaruhi konflik komunal di desa Indonesia, dan melalui mekanisme apa?}
\]

Estimand utama adalah intent-to-treat effect dari guncangan fisik pada probabilitas konflik:
\[
y_{v,t} = \beta \, \mathrm{MMI}_{v,t-1} + \gamma'X_{v,t-1} + \mu_v + \lambda_t + \varepsilon_{v,t},
\]
dengan \(y_{v,t}\) sebagai indikator konflik desa \(v\) pada wave \(t\), \(\mathrm{MMI}_{v,t-1}\) sebagai paparan gempa yang dilag sesuai waktu pencacahan aktual, \(\mu_v\) fixed effects desa, dan \(\lambda_t\) fixed effects wave/tahun.

Mekanisme diuji sebagai outcome antara:
\[
m_{v,t} = \theta \, \mathrm{MMI}_{v,t-1} + \eta'X_{v,t-1} + \mu_v + \lambda_t + u_{v,t}.
\]
Interpretasi mekanisme bersifat \emph{evidence consistent with channels}; bukan klaim mediasi penuh kecuali timing, exclusion, dan measurement assumptions cukup kuat.

\begin{landscape}
\section{Diagram Theory of Change}

\begin{center}
\resizebox{0.82\linewidth}{!}{%
\begin{tikzpicture}[
  font=\scriptsize,
  box/.style={draw=navy, rounded corners=2pt, thick, align=center, fill=white, text width=3.8cm, minimum height=0.95cm},
  data/.style={draw=teal, rounded corners=2pt, thick, align=center, fill=teal!8, text width=3.8cm, minimum height=0.78cm},
  mechpos/.style={draw=redsoft, rounded corners=2pt, thick, align=left, fill=redsoft!5, text width=4.3cm, minimum height=0.95cm},
  mechneg/.style={draw=teal, rounded corners=2pt, thick, align=left, fill=teal!6, text width=4.3cm, minimum height=0.95cm},
  neutral/.style={draw=amber, rounded corners=2pt, thick, align=left, fill=amber!8, text width=4.3cm, minimum height=0.95cm},
  arr/.style={-{Latex[length=3mm]}, thick, draw=navy},
  darr/.style={-{Latex[length=3mm]}, thick, dashed, draw=linegray}
]

\node[data] (exdata) at (0,1.25) {Data exposure\\USGS ShakeMap + GIS desa};
\node[box] (exposure) at (0,0) {Paparan gempa\\$\mathrm{MMI}_{v,t-1}$, $D(\mathrm{MMI}\geq VI)$\\PGA/PGV robustness};

\node[mechpos] (stress) at (6.1,4.1) {\textbf{Resource stress / opportunity cost}\\$\downarrow$ konsumsi, $\uparrow$ food share, $\downarrow$ kerja\\Ekspektasi ke konflik: $+$};
\node[mechneg] (contact) at (6.1,1.35) {\textbf{Contact opportunity falls}\\$\downarrow$ mobilitas, akses pasar/jalan/sinyal\\Ekspektasi ke konflik: $-$ jika peluang bertemu turun};
\node[mechneg] (coord) at (6.1,-1.35) {\textbf{Coordination / social order}\\$\uparrow$ gotong royong, monitoring, respons negara\\Ekspektasi ke konflik: $-$};
\node[neutral] (aid) at (6.1,-4.1) {\textbf{Aid and reconstruction}\\$\uparrow$ bantuan dan pemulihan\\Ekspektasi: $-$ jika meredam tekanan; $+$ jika distribusi memicu grievance};

\node[box, text width=4.9cm] (conflict) at (12.7,0) {Outcome konflik\\PODES perkelahian massal / konflik antarkelompok\\$y_{v,t}$};
\node[data, text width=4.9cm] (outdata) at (12.7,-1.25) {PODES 2003--2024\\ACLED 2018--2024 robustness};

\draw[arr] (exposure.east) -- (stress.west) node[pos=0.45, above, sloped] {$\theta_s$};
\draw[arr] (exposure.east) -- (contact.west) node[pos=0.45, above, sloped] {$\theta_c$};
\draw[arr] (exposure.east) -- (coord.west) node[pos=0.45, below, sloped] {$\theta_g$};
\draw[arr] (exposure.east) -- (aid.west) node[pos=0.45, below, sloped] {$\theta_a$};

\draw[arr] (stress.east) -- (conflict.west) node[pos=0.62, above, sloped] {$+$};
\draw[arr] (contact.east) -- (conflict.west) node[pos=0.62, above, sloped] {$-$};
\draw[arr] (coord.east) -- (conflict.west) node[pos=0.62, below, sloped] {$-$};
\draw[arr] (aid.east) -- (conflict.west) node[pos=0.62, below, sloped] {$\pm$};

\draw[darr] (exposure.east) .. controls (3.8,5.55) and (9.6,5.55) ..
  node[midway, above, fill=white, inner sep=1.5pt] {reduced form $\beta$}
  (conflict.north west);

\node[draw=linegray, rounded corners=2pt, align=left, fill=graybg, text width=12.6cm] at (6.1,-5.65) {\textbf{Interpretasi tanda:} Efek total $\beta$ dapat negatif jika channel contact disruption dan koordinasi/monitoring lebih kuat daripada resource stress. Karena itu mekanisme harus diuji sebagai outcome antara, bukan diasumsikan dari tanda reduced-form saja.};

\end{tikzpicture}}
\captionof{figure}{Theory of Change efek gempa terhadap konflik komunal.}
\end{center}
\end{landscape}
\clearpage

\section{Data Utama dan Periode}
""")

    lines.append(r"\small")
    lines.append(r"\setlength{\tabcolsep}{3pt}")
    lines.append(r"\begin{longtable}{P{0.13\textwidth}P{0.18\textwidth}P{0.20\textwidth}P{0.25\textwidth}P{0.13\textwidth}}")
    lines.append(r"\toprule")
    lines.append(r"\textbf{Posisi TOC} & \textbf{Variabel/proksi} & \textbf{Data} & \textbf{Cara konstruksi} & \textbf{Periode}\\")
    lines.append(r"\midrule\endfirsthead")
    lines.append(r"\toprule \textbf{Posisi TOC} & \textbf{Variabel/proksi} & \textbf{Data} & \textbf{Cara konstruksi} & \textbf{Periode}\\ \midrule\endhead")
    for pos, var, data, construction, period in selected_main:
        lines.append(
            f"{tex_escape(pos)} & {tex_escape(var)} & {tex_escape(data)} & {tex_escape(construction)} & {tex_escape(period)}\\\\"
        )
    lines.append(r"\bottomrule\end{longtable}")

    lines.append(r"""
\section{Kandidat Variabel Mekanisme yang Dapat Diuji}

Tabel berikut merangkum proksi yang paling relevan untuk uji mekanisme. Kolom \(E[M \rightarrow m]\) menunjukkan arah ekspektasi paparan gempa terhadap mechanism outcome. Kolom \(E[m \rightarrow y]\) menunjukkan arah konseptual mechanism terhadap konflik. Tanda \(\pm\) berarti teori membolehkan dua arah dan harus diputuskan secara empiris.

\begin{landscape}
\scriptsize
\setlength{\tabcolsep}{3pt}
\begin{longtable}{P{0.15\linewidth}P{0.18\linewidth}P{0.14\linewidth}P{0.24\linewidth}P{0.075\linewidth}P{0.055\linewidth}P{0.055\linewidth}}
\toprule
\textbf{Variabel} & \textbf{Cluster mekanisme} & \textbf{Dataset} & \textbf{Periode tersedia} & \textbf{Feas.} & \(\boldsymbol{E[M\to m]}\) & \(\boldsymbol{E[m\to y]}\)\\
\midrule
\endfirsthead
\toprule
\textbf{Variabel} & \textbf{Cluster mekanisme} & \textbf{Dataset} & \textbf{Periode tersedia} & \textbf{Feas.} & \(\boldsymbol{E[M\to m]}\) & \(\boldsymbol{E[m\to y]}\)\\
\midrule
\endhead
""")
    for variable, cluster, dataset, years, feas, mmi_to_m, m_to_y in mechanism_overview:
        row = (
            f"{tex_escape(variable)} & {tex_escape(cluster)} & {tex_escape(dataset)} & "
            f"{compact_years(years)} & {tex_escape(feas)} & {plusminus(mmi_to_m)} & {plusminus(m_to_y)}\\\\"
        )
        lines.append(row)
    lines.append(r"\bottomrule\end{longtable}\end{landscape}")

    lines.append(r"""
\section{Detail Konstruksi dan Interpretasi Proksi}

Bagian ini menjabarkan setiap kandidat mekanisme: pertanyaan atau blok sumber yang sudah teridentifikasi, aturan generate variabel, dan alasan penempatan dalam Theory of Change. Jika wording/nomor pertanyaan belum dikunci untuk semua wave, variabel harus tetap diberi status perlu verifikasi sebelum masuk tabel utama paper.
""")

    for i, row in enumerate(rows, start=1):
        lines.append(f"\\subsection{{{i}. {tex_escape(row.get('variable',''))}}}")
        lines.append(r"\begin{tabularx}{\textwidth}{P{0.22\textwidth}Y}")
        lines.append(r"\toprule")
        details = [
            ("Cluster", row.get("cluster", "")),
            ("Dataset", row.get("dataset", "")),
            ("Periode/tahun", row.get("years", "")),
            ("Pertanyaan/blok sumber", row.get("question", "")),
            ("Generate variabel", row.get("generated", "")),
            ("Ekspektasi MMI ke mekanisme", row.get("expected_mmi_to_mechanism", "")),
            ("Ekspektasi mekanisme ke konflik", row.get("expected_mechanism_to_conflict", "")),
            ("Interpretasi", row.get("interpretation", "")),
            ("Feasibility", row.get("feasibility", "")),
            ("Panel", row.get("panel", "")),
            ("Penempatan kausal", row.get("causal_placement", "")),
            ("Rekomendasi", row.get("recommendation", "")),
            ("Argumentasi/citation logic", row.get("argument_citation", "")),
            ("Construction guidance", row.get("construction_guidance", "")),
        ]
        for key, val in details:
            lines.append(f"\\textbf{{{tex_escape(key)}}} & {tex_escape(val)}\\\\")
        lines.append(r"\bottomrule\end{tabularx}")

    lines.append(r"""
\section{Klasifikasi Kelayakan untuk Estimasi}

\subsection{Kandidat Utama}
Kandidat utama adalah variabel yang paling dekat dengan jalur teoritis, relatif time-varying, dan memiliki peluang harmonisasi antar wave:
\begin{itemize}
  \item PODES: \texttt{sc\_gotong\_any}, \texttt{contact\_opportunity\_index}, \texttt{connectivity\_stress\_index}, \texttt{state\_capacity\_index}, \texttt{disaster\_earthquake\_reported}.
  \item SUSENAS dengan ID desa: \texttt{ln\_pc\_exp}, \texttt{food\_share}, \texttt{working\_share}, \texttt{housing\_quality\_index}, \texttt{basic\_services\_index}, \texttt{aid\_any}.
\end{itemize}

\subsection{Kandidat Appendix atau Validasi}
Variabel dengan coverage terbatas, wording berubah, atau raw source belum lengkap sebaiknya masuk appendix/validation terlebih dahulu: \texttt{sc\_security\_collective}, komponen mitigasi rinci, bantuan bencana rinci, dan komponen digital connectivity pada wave awal.

\subsection{Variabel yang Tidak Boleh Dipaksakan}
Konsep yang tidak punya pertanyaan konsisten, raw variable belum ditemukan, atau hanya muncul satu wave tidak boleh dipaksakan sebagai panel mechanism utama. Status yang benar adalah \textit{BELUM TERVERIFIKASI}, appendix, validation, atau literature-only.

\section{Implikasi Empiris}

Urutan uji yang disarankan:
\begin{enumerate}
  \item Estimasi reduced form \(y_{v,t}\) pada \(\mathrm{MMI}_{v,t-1}\).
  \item Estimasi mechanism outcome \(m_{v,t}\) pada \(\mathrm{MMI}_{v,t-1}\) untuk setiap cluster.
  \item Bandingkan tanda \(\theta\) dengan tanda teoritis \(E[m\to y]\).
  \item Jangan memasukkan post-treatment mechanism sebagai kontrol dalam persamaan total effect utama.
  \item Gunakan mechanism table untuk menjelaskan apakah efek negatif gempa terhadap konflik lebih konsisten dengan contact disruption, koordinasi sosial/negara, atau offset terhadap resource stress.
\end{enumerate}

\section{Caveats}

\begin{itemize}
  \item Dokumen ini adalah kerangka TOC dan variable map, bukan hasil estimasi.
  \item PODES 2003 harus diperlakukan sebagai field year 2002 dalam assignment exposure.
  \item SUSENAS dengan ID desa adalah confidential; pengolahan raw microdata harus memakai workflow restricted.
  \item Semua klaim pertanyaan kuesioner yang belum dikunci per wave harus tetap ditandai sebagai perlu verifikasi sebelum masuk paper final.
\end{itemize}

\end{document}
""")
    TEX_OUT.write_text("\n".join(lines), encoding="utf-8")


def compile_pdf() -> None:
    for _ in range(2):
        subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", TEX_OUT.name],
            cwd=DRAFTS,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )


def main() -> None:
    rows = read_rows()
    write_tex(rows)
    compile_pdf()
    print(TEX_OUT)
    print(PDF_OUT)


if __name__ == "__main__":
    main()
