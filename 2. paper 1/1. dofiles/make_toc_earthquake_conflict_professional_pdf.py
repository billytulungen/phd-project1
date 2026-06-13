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
        ("Exposure", "MMI/PGA/PGV", "USGS ShakeMap + GIS desa", "Event-level mean across pixels, then annual/window maximum; lagged by actual PODES field timing.", "Field windows: 2002, 2005, 2008, 2011, 2014, 2018, 2021, 2024"),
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
\resizebox{0.76\linewidth}{!}{%
\begin{tikzpicture}[
  font=\scriptsize,
  stage/.style={font=\bfseries\small, text=navy, align=center},
  box/.style={draw=navy, rounded corners=2pt, thick, align=center, fill=white, text width=3.7cm, minimum height=1.05cm},
  data/.style={draw=teal, rounded corners=2pt, thick, align=center, fill=teal!8, text width=3.7cm, minimum height=0.78cm},
  mechpos/.style={draw=redsoft, rounded corners=2pt, thick, align=left, fill=redsoft!5, text width=4.55cm, minimum height=1.02cm},
  mechneg/.style={draw=teal, rounded corners=2pt, thick, align=left, fill=teal!6, text width=4.55cm, minimum height=1.02cm},
  neutral/.style={draw=amber, rounded corners=2pt, thick, align=left, fill=amber!8, text width=4.55cm, minimum height=1.02cm},
  note/.style={draw=linegray, rounded corners=2pt, align=center, fill=graybg, text width=4.2cm},
  arr/.style={-{Latex[length=2.7mm]}, thick, draw=navy},
  bus/.style={thick, draw=navy},
  faint/.style={thick, draw=linegray}
]

\node[stage] at (0,5.0) {Exposure};
\node[stage] at (5.4,5.0) {Mechanism outcomes \(m_{v,t}\)};
\node[stage] at (10.8,5.0) {Conflict outcome};

\node[data] (exdata) at (0,3.85) {Data exposure\\USGS ShakeMap + GIS desa};
\node[box] (exposure) at (0,2.45) {Paparan gempa\\$\mathrm{MMI}_{v,t-1}$, $D(\mathrm{MMI}\geq VI)$\\PGA/PGV robustness};

\node[mechpos] (stress) at (5.4,3.85) {\textbf{1. Opportunity cost falls}\\resource stress: $\downarrow$ konsumsi, $\uparrow$ food share, $\downarrow$ kerja reguler\\\(E[m\to y]:+\)};
\node[mechneg] (contact) at (5.4,1.45) {\textbf{2. Contact opportunity falls}\\$\downarrow$ mobilitas, akses pasar/jalan/sinyal\\\(E[m\to y]:-\)};
\node[mechneg] (coord) at (5.4,-0.95) {\textbf{3. Coordination / social order}\\$\uparrow$ gotong royong, monitoring, respons negara\\\(E[m\to y]:-\)};
\node[neutral] (aid) at (5.4,-3.35) {\textbf{4. Opportunity cost rises}\\reconstruction labor: $\uparrow$ konstruksi, kerja, upah\\\(E[m\to y]:-\); aid grievance: \(+\)};

\node[box, text width=4.65cm, minimum height=1.25cm] (conflict) at (10.8,0.25) {Outcome konflik\\PODES perkelahian massal / konflik antarkelompok\\$y_{v,t}$};
\node[data, text width=4.65cm] (outdata) at (10.8,-1.25) {PODES 2003--2024\\ACLED 2018--2024 robustness};
\node[note] (rf) at (10.8,2.35) {Reduced form \(\beta\)\\total effect of exposure on conflict};

\coordinate (leftbus) at (2.15,2.45);
\coordinate (rightbus) at (8.45,0.25);

\draw[bus] (exposure.east) -- (leftbus);
\draw[arr] (leftbus) |- (stress.west) node[pos=0.27, above] {$\theta_s$};
\draw[arr] (leftbus) |- (contact.west) node[pos=0.29, above] {$\theta_c$};
\draw[arr] (leftbus) |- (coord.west) node[pos=0.32, below] {$\theta_g$};
\draw[arr] (leftbus) |- (aid.west) node[pos=0.35, below] {$\theta_a$};

\draw[arr] (rightbus) -- (conflict.west);
\draw[bus] (stress.east) -| (rightbus) node[pos=0.25, above] {$+$};
\draw[bus] (contact.east) -| (rightbus) node[pos=0.25, above] {$-$};
\draw[bus] (coord.east) -| (rightbus) node[pos=0.25, below] {$-$};
\draw[bus] (aid.east) -| (rightbus) node[pos=0.25, below] {$\pm$};
\draw[faint] (rf.south) -- (conflict.north);

\node[draw=linegray, rounded corners=2pt, align=left, fill=graybg, text width=12.1cm] at (5.4,-5.0) {\textbf{Interpretasi tanda:} Opportunity cost dapat bekerja dua arah. Konflik naik jika opportunity cost turun akibat resource stress; konflik turun jika opportunity cost naik lewat kerja/upah/rekonstruksi. Efek total \(\beta\) negatif bila channel penurun konflik lebih kuat.};

\end{tikzpicture}}
\captionof{figure}{Theory of Change efek gempa terhadap konflik komunal.}
\end{center}
\end{landscape}
\clearpage

\section{Data Utama dan Periode}
""")

    lines.append(r"\small")
    lines.append(r"\setlength{\tabcolsep}{3pt}")
    lines.append(r"\begin{longtable}{P{0.13\textwidth}P{0.18\textwidth}P{0.19\textwidth}P{0.22\textwidth}P{0.17\textwidth}}")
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
\section{Standar Interpretasi Mekanisme}

Mengikuti semangat \emph{Credibility Revolution} dalam applied microeconomics (Angrist dan Pischke, 2010), bagian mekanisme tidak boleh berubah menjadi latihan ``determinants of'' yang hanya membaca korelasi sebagai kausalitas. Pertanyaan utama paper tetap:
\[
  \text{apakah } D_{v,t-1} \text{ menyebabkan perubahan } y_{v,t},
\]
dengan \(D_{v,t-1}\) sebagai paparan gempa dan \(y_{v,t}\) sebagai konflik. Mekanisme menjawab pertanyaan lanjutan:
\[
  \text{melalui channel apa efek tersebut mungkin terjadi?}
\]

Dalam kasus ideal, mekanisme diuji melalui mediasi kausal yang mengidentifikasi jalur
\[
  D_{v,t-1} \rightarrow m_{v,t} \rightarrow y_{v,t}.
\]
Namun untuk paper ini, banyak kandidat \(m_{v,t}\) berasal dari PODES dan SUSENAS dengan keterbatasan periode, perubahan wording, dan kemungkinan measurement error. Karena itu dokumen ini membedakan tiga tingkat bukti:

\begin{enumerate}
  \item \textbf{Mechanism outcome yang feasible}: variabel \(m_{v,t}\) dapat diregresikan pada \(\mathrm{MMI}_{v,t-1}\) dengan fixed effects yang sama seperti persamaan utama. Ini memberi bukti apakah gempa menggerakkan channel yang diprediksi teori.
  \item \textbf{Proxy parsial}: variabel tersedia tetapi wording, periode, atau unit observasinya tidak sepenuhnya konsisten. Hasilnya lebih cocok untuk appendix atau robustness, bukan klaim mekanisme utama.
  \item \textbf{Literature-only mechanism}: channel secara teoritis relevan tetapi tidak punya proxy yang traceable atau comparable dalam data. Channel ini boleh dibahas sebagai interpretasi literatur, tetapi tidak boleh diklaim telah diuji empiris.
\end{enumerate}

Konsekuensi empirisnya penting. Jika efek reduced form \(\beta\) negatif, kita tidak langsung menyimpulkan bahwa semua mekanisme menurunkan konflik. Efek total dapat negatif karena beberapa channel menekan konflik, sementara channel lain justru menaikkan konflik. Karena itu setiap \(m_{v,t}\) harus diuji sebagai outcome antara:
\[
  m_{v,t} = \theta \, \mathrm{MMI}_{v,t-1} + \eta'X_{v,t-1} + \mu_v + \lambda_t + u_{v,t}.
\]
Kita kemudian membaca tanda \(\theta\) bersama teori tentang \(E[m \rightarrow y]\). Mekanisme tidak dimasukkan sebagai kontrol dalam spesifikasi utama karena sebagian besar \(m_{v,t}\) bersifat post-treatment dan dapat mengubah estimand total effect.

Secara khusus, \textbf{opportunity cost channel tidak memiliki satu tanda tunggal}. Jika gempa menurunkan konsumsi, pekerjaan, atau upah, maka opportunity cost untuk ikut kekerasan turun dan konflik diprediksi naik. Tetapi jika gempa memicu permintaan tenaga kerja rekonstruksi, program kerja, atau pemulihan pendapatan, maka opportunity cost naik dan konflik diprediksi turun. Literatur konflik ekonomi menekankan ambiguitas ini: income shock yang labor-intensive dapat menurunkan konflik melalui upah/pekerjaan, sedangkan rent atau aid yang dapat diperebutkan dapat menaikkan konflik melalui rapacity, sabotage, atau grievance distribusi.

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
  \item SUSENAS dengan ID desa: \texttt{ln\_pc\_exp}, \texttt{food\_share}, \texttt{working\_share}, \texttt{construction\_labor\_share}, \texttt{housing\_quality\_index}, \texttt{basic\_services\_index}, \texttt{aid\_any}.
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
  \item Gunakan mechanism table untuk menjelaskan apakah efek negatif gempa terhadap konflik lebih konsisten dengan contact disruption, koordinasi sosial/negara, atau reconstruction-labor channel yang menaikkan opportunity cost dan menyerap tenaga kerja.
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
