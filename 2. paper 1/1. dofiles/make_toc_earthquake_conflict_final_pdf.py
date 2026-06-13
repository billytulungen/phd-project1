#!/usr/bin/env python3
"""
Generate the final Theory of Change PDF for Paper 1.

This file synthesizes the prior chat history, the literature audit, and the
PODES/SUSENAS questionnaire-layout audit into a polished TOC document.
"""

from __future__ import annotations

import csv
import subprocess
import textwrap
from pathlib import Path


ROOT = Path("/Users/billytulungen/PhD Project")
PAPER = ROOT / "2. paper 1"
TABLES = PAPER / "5. output/tables"
DRAFTS = PAPER / "5. output/drafts"
CSV_IN = TABLES / "toc_mechanism_variables_audit_status.csv"
TEX_OUT = DRAFTS / "toc_earthquake_conflict_final.tex"
PDF_OUT = DRAFTS / "toc_earthquake_conflict_final.pdf"


def id_text(s: object) -> str:
    txt = "" if s is None else str(s)
    replacements = {
        "event-year, aggregated to PODES/SUSENAS years": "event-year, diagregasi ke tahun/wave PODES/SUSENAS",
        "Primary treatment; geophysical, not self-reported.": "Treatment utama; berbasis geofisika, bukan laporan subjektif responden.",
        "Strongly feasible if SUSENAS village id and weights are available.": "Sangat feasible jika ID desa confidential dan bobot SUSENAS tersedia.",
        "Strongly feasible in SUSENAS; PODES R403A is only majority livelihood context, not a worker share.": "Sangat feasible di SUSENAS; PODES R403A hanya konteks sumber penghidupan mayoritas, bukan share pekerja.",
        "Feasible and strongly traceable.": "Feasible dan sangat traceable ke kuesioner/layout.",
        "Not feasible as primary mechanism with current PODES/SUSENAS evidence.": "Tidak feasible sebagai mekanisme utama dengan bukti PODES/SUSENAS saat ini.",
        "Panel feasible as harmonized ordinal/binary index; exact comparability weaker than conflict outcome.": "Panel feasible sebagai indeks ordinal/biner harmonized; comparability persisnya lebih lemah daripada outcome konflik.",
        "Treatment / intervention shock": "Treatment / shock intervensi alamiah",
        "Final outcome": "Outcome akhir",
        "Validation outcome": "Outcome validasi",
        "Mechanism outcome": "Outcome mekanisme",
        "Literature-backed mechanism / limitation": "Mekanisme berbasis literatur / keterbatasan data",
        "Do not call this social capital alone. Label as informal social control/local guardianship.": "Jangan sebut ini social capital murni. Label yang lebih tepat adalah informal social control/local guardianship.",
        "Use food_share for long mechanism panel; use food insecurity as recent robustness/descriptive evidence.": "Gunakan food_share untuk panel mekanisme panjang; gunakan food insecurity sebagai robustness/descriptive evidence untuk periode terbaru.",
        "Do not generate for main panel unless raw questions are verified.": "Jangan generate untuk panel utama kecuali pertanyaan raw sudah terverifikasi.",
        "Mention explicitly as untested mechanism rather than overclaim with weak proxies.": "Sebutkan eksplisit sebagai mekanisme yang belum diuji, bukan overclaim memakai proksi lemah.",
        "Ambiguous": "Ambigu",
        "depends on construct": "tergantung konstruk",
    }
    for old, new in replacements.items():
        txt = txt.replace(old, new)
    return txt


def esc(s: object) -> str:
    txt = id_text(s)
    tokens = {
        r"\(\rightarrow\)": "__MATH_ARROW__",
        r"$\geq$": "__MATH_GEQ__",
        r"$\leq$": "__MATH_LEQ__",
    }
    txt = txt.replace(">=", r"$\geq$")
    txt = txt.replace("<=", r"$\leq$")
    txt = txt.replace("->", r"\(\rightarrow\)")
    for latex, token in tokens.items():
        txt = txt.replace(latex, token)
    repl = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_\allowbreak{}",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
        "/": r"/\allowbreak{}",
    }
    escaped = "".join(repl.get(ch, ch) for ch in txt)
    return (
        escaped.replace("__MATH_ARROW__", r"\(\rightarrow\)")
        .replace("__MATH_GEQ__", r"$\geq$")
        .replace("__MATH_LEQ__", r"$\leq$")
    )


def read_rows() -> list[dict[str, str]]:
    with CSV_IN.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sign_tex(s: str) -> str:
    val = (s or "").strip()
    if "+" in val and "-" in val:
        return r"$\pm$"
    if "positive" in val.lower() or "positif" in val.lower() or val == "+":
        return r"$+$"
    if "negative" in val.lower() or "negatif" in val.lower() or val == "-":
        return r"$-$"
    if val:
        return esc(val)
    return r"$\pm$"


def status_group(row: dict[str, str]) -> str:
    status = (row.get("empirical_status", "") + " " + row.get("panel_feasible", "")).lower()
    var = row.get("variable", "")
    if "not feasible" in status or "literature-backed" in status or var.startswith("aid_fairness"):
        return "Tidak utama"
    if "primary" in status or "treatment" in row.get("toc_position", "").lower():
        return "Utama"
    if "partial" in status or "recent" in status or "weaker" in status:
        return "Parsial"
    if "strong" in status or "feasible" in status or "yes" in status:
        return "Feasible"
    return "Perlu cek"


def tex_table(rows: list[dict[str, str]]) -> str:
    body = []
    for r in rows:
        body.append(
            " & ".join(
                [
                    esc(r["cluster"]),
                    esc(r["variable"]),
                    esc(r["dataset"]),
                    esc(r["years"]),
                    esc(r["toc_position"]),
                    esc(status_group(r)),
                ]
            )
            + r" \\"
        )
    return "\n".join(body)


def detail_sections(rows: list[dict[str, str]]) -> str:
    chunks: list[str] = []
    for i, r in enumerate(rows, 1):
        chunks.append(
            textwrap.dedent(
                rf"""
                \subsection{{{i}. {esc(r["variable"])}}}
                \begin{{tabularx}}{{\textwidth}}{{P{{0.22\textwidth}}Y}}
                \toprule
                \textbf{{Posisi TOC}} & {esc(r["toc_position"])}\\
                \textbf{{Dataset dan periode}} & {esc(r["dataset"])}; {esc(r["years"])}\\
                \textbf{{Pertanyaan/source}} & {esc(r["question_or_source"])}\\
                \textbf{{Raw variable terverifikasi}} & {esc(r["raw_variables"])}\\
                \textbf{{Generate variabel}} & {esc(r["generated_variable"])}\\
                \textbf{{Kelayakan panel}} & {esc(r["panel_feasible"])}\\
                \textbf{{Ekspektasi tanda}} & {esc(r["sign"])}\\
                \textbf{{Argumen literatur}} & {esc(r["literature"])}\\
                \textbf{{Catatan audit}} & {esc(r["audit_note"])}\\
                \bottomrule
                \end{{tabularx}}
                """
            )
        )
    return "\n".join(chunks)


def build_tex(rows: list[dict[str, str]]) -> str:
    template = r"""
\documentclass[11pt]{article}
\usepackage[a4paper,margin=0.78in]{geometry}
\usepackage{booktabs,longtable,array,tabularx,ragged2e}
\usepackage{pdflscape}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{hyperref}
\usepackage{enumitem}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,calc,fit,shapes.geometric}
\usepackage{caption}
\usepackage{titlesec}
\definecolor{navy}{HTML}{183A59}
\definecolor{teal}{HTML}{087E8B}
\definecolor{green}{HTML}{2F7D32}
\definecolor{gold}{HTML}{B7791F}
\definecolor{red}{HTML}{B23A48}
\definecolor{light}{HTML}{F6F8FA}
\definecolor{linegray}{HTML}{9CA3AF}
\hypersetup{colorlinks=true,linkcolor=navy,urlcolor=teal}
\titleformat{\section}{\Large\bfseries\color{navy}}{\thesection}{0.6em}{}
\titleformat{\subsection}{\large\bfseries\color{teal}}{\thesubsection}{0.6em}{}
\newcolumntype{Y}{>{\RaggedRight\arraybackslash}X}
\newcolumntype{P}[1]{>{\RaggedRight\arraybackslash}p{#1}}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.42em}
\setlist[itemize]{leftmargin=1.2em,itemsep=0.15em,topsep=0.2em}
\setlist[enumerate]{leftmargin=1.4em,itemsep=0.2em,topsep=0.2em}

\title{\textbf{Theory of Change Final}\\Efek Gempa Bumi terhadap Konflik Komunal di Indonesia}
\author{Paper 1: Earthquake Exposure, Mechanisms, and Mass Fighting}
\date{\today}

\begin{document}
\maketitle

\begin{abstract}
Dokumen ini meregenerasi Theory of Change Paper 1 berdasarkan diskusi sebelumnya, audit literatur dengan MarkItDown, serta audit kuesioner/layout PODES dan SUSENAS. Treatment utama adalah paparan guncangan gempa berbasis MMI, dengan PGA/PGV sebagai robustness. Outcome utama adalah perkelahian massal/konflik komunal dari PODES. Mekanisme diperlakukan sebagai \emph{mechanism outcomes}, bukan sebagai kontrol pasca-treatment dalam estimasi total effect. Dokumen ini juga membedakan mekanisme yang feasible diuji empiris, parsial, dan hanya dapat dibahas melalui literatur.
\end{abstract}

\section{Narasi Utama}

Pertanyaan penelitian Paper 1 adalah apakah paparan gempa bumi mengubah probabilitas konflik komunal di desa Indonesia, dan melalui channel apa efek tersebut muncul. Secara teori, gempa tidak harus menaikkan konflik. Gempa dapat menaikkan konflik jika merusak aset, menurunkan konsumsi, mengganggu pekerjaan, memperlemah layanan publik, atau memicu kontestasi bantuan. Namun gempa juga dapat menurunkan konflik jika ancaman bersama meningkatkan gotong royong, informal social control, bantuan efektif, atau permintaan tenaga kerja rekonstruksi yang menaikkan opportunity cost untuk terlibat dalam kekerasan.

Karena hasil riset sebelumnya menunjukkan efek MMI terhadap konflik bertanda negatif, TOC final harus eksplisit menampilkan channel yang menekan konflik: \emph{reconstruction labor}, \emph{social capital/order}, \emph{effective aid/recovery}, dan kemungkinan turunnya \emph{contact opportunity}. Channel positif tetap dipertahankan sebagai competing mechanisms, bukan dihapus.

\section{Persamaan Kausal}

Estimasi utama:
\[
Y_{v,t}=\beta\,\mathrm{MMI}_{v,t-1}+\gamma'X_{v,t-1}+\mu_v+\lambda_t+\varepsilon_{v,t},
\]
di mana \(Y_{v,t}\) adalah indikator perkelahian massal/konflik komunal di desa \(v\), \(\mathrm{MMI}_{v,t-1}\) adalah paparan gempa yang dilag sesuai timing pencacahan aktual, \(\mu_v\) adalah fixed effects desa, dan \(\lambda_t\) adalah fixed effects wave.

Mekanisme diuji dengan mengganti outcome menjadi \(M^k_{v,t}\):
\[
M^k_{v,t}=\theta_k\,\mathrm{MMI}_{v,t-1}+\delta_k'X_{v,t-1}+\mu_v+\lambda_t+u^k_{v,t}.
\]
Interpretasinya: bila \(\theta_k\) bergerak ke arah yang konsisten dengan teori dan tanda \(\beta\), maka channel tersebut memberi \emph{suggestive mechanism evidence}. Ini bukan mediasi kausal penuh kecuali desain tambahan dapat mengidentifikasi \(D\rightarrow M\rightarrow Y\).

\section{Diagram TOC}

\begin{landscape}
\begin{center}
\resizebox{0.94\linewidth}{!}{%
\begin{tikzpicture}[
  font=\scriptsize,
  band/.style={fill=navy, text=white, rounded corners=2pt, minimum height=0.56cm, align=center, font=\bfseries},
  source/.style={draw=teal, fill=teal!8, rounded corners=2pt, thick, align=center, text width=4.3cm, minimum height=0.78cm},
  shock/.style={draw=navy, fill=navy!5, rounded corners=2pt, very thick, align=center, text width=4.25cm, minimum height=1.18cm},
  plus/.style={draw=red, fill=red!5, rounded corners=2pt, thick, align=left, text width=5.0cm, minimum height=1.05cm},
  minus/.style={draw=green, fill=green!6, rounded corners=2pt, thick, align=left, text width=5.0cm, minimum height=1.05cm},
  amb/.style={draw=gold, fill=gold!8, rounded corners=2pt, thick, align=left, text width=5.0cm, minimum height=1.05cm},
  outbox/.style={draw=navy, fill=white, rounded corners=2pt, very thick, align=center, text width=4.7cm, minimum height=1.2cm},
  note/.style={draw=linegray, fill=light, rounded corners=2pt, align=left, text width=5.1cm},
  arr/.style={-{Latex[length=2.8mm,width=1.8mm]}, very thick, draw=navy},
  posarr/.style={-{Latex[length=2.5mm,width=1.7mm]}, thick, draw=red},
  negarr/.style={-{Latex[length=2.5mm,width=1.7mm]}, thick, draw=green},
  ambarr/.style={-{Latex[length=2.5mm,width=1.7mm]}, thick, draw=gold, dashed}
]

\node[band, text width=4.8cm] at (0,5.35) {Treatment};
\node[band, text width=5.5cm] at (6.0,5.35) {Mekanisme transmisi};
\node[band, text width=5.0cm] at (12.2,5.35) {Outcome};

\node[source] (sourced) at (0,4.20) {USGS ShakeMap\\MMI utama; PGA/PGV robustness\\rata-rata piksel dalam desa, maksimum per tahun/window};
\node[shock] (D) at (0,2.75) {\textbf{Paparan gempa}\\\(\mathrm{MMI}_{v,t-1}\), \(D(\mathrm{MMI}\ge VI)\)\\lagged sesuai waktu pencacahan};
\node[note, text width=4.25cm] (field) at (0,1.15) {Timing PODES: wave 2003 adalah field 2002; wave lain memakai bulan survei aktual.};

\node[plus] (stress) at (6.0,4.35) {\textbf{A. Tekanan sumber daya}\\\(\downarrow\) konsumsi/pendapatan; \(\uparrow\) food share; \(\downarrow\) layanan\\Ekspektasi \(M\to Y: +\)};
\node[minus] (labor) at (6.0,2.85) {\textbf{B. Tenaga kerja rekonstruksi}\\\(\uparrow\) kerja konstruksi, jam kerja, upah, pemulihan ekonomi\\Ekspektasi \(M\to Y: -\)};
\node[minus] (soc) at (6.0,1.35) {\textbf{C. Social capital dan social order}\\\(\uparrow\) gotong royong, organisasi, siskamling/linmas\\Ekspektasi \(M\to Y: -\)};
\node[amb] (aid) at (6.0,-0.15) {\textbf{D. Bantuan dan respons publik}\\bantuan efektif/pemulihan \((-)\); alokasi timpang/grievance \((+)\)};
\node[amb] (access) at (6.0,-1.65) {\textbf{E. Akses dan kontak}\\kontak lebih rendah dapat menekan perkelahian \((-)\); market/state reach lemah dapat menaikkan tensi \((+)\)};

\node[outbox] (Y) at (12.2,2.15) {\textbf{Outcome konflik PODES}\\perkelahian massal / konflik komunal\\2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024};
\node[source, text width=4.7cm] (robust) at (12.2,0.65) {ACLED robustness: hanya overlap 2018, 2021, 2024};
\node[note, text width=4.7cm] (read) at (12.2,-0.95) {Jika \(\hat\beta<0\), channel penurun konflik mendominasi channel tekanan sumber daya dalam reduced form.};

\draw[arr] (D.east) -- ++(0.8,0) |- (stress.west);
\draw[arr] (D.east) -- ++(0.8,0) |- (labor.west);
\draw[arr] (D.east) -- ++(0.8,0) |- (soc.west);
\draw[arr] (D.east) -- ++(0.8,0) |- (aid.west);
\draw[arr] (D.east) -- ++(0.8,0) |- (access.west);

\coordinate (hub) at (9.35,2.15);
\draw[posarr] (stress.east) -- ++(0.55,0) |- (hub) node[pos=0.18, above] {\(+\)};
\draw[negarr] (labor.east) -- ++(0.55,0) |- (hub) node[pos=0.18, above] {\(-\)};
\draw[negarr] (soc.east) -- ++(0.55,0) |- (hub) node[pos=0.18, below] {\(-\)};
\draw[ambarr] (aid.east) -- ++(0.55,0) |- (hub) node[pos=0.18, below] {\(\pm\)};
\draw[ambarr] (access.east) -- ++(0.55,0) |- (hub) node[pos=0.18, below] {\(\pm\)};
\draw[arr] (hub) -- (Y.west);

\node[draw=linegray, fill=light, rounded corners=2pt, align=left, text width=15.2cm] at (6.2,-3.25) {\textbf{Disiplin empiris:} variabel mekanisme adalah outcome \(M^k_{v,t}\). Variabel ini tidak dimasukkan sebagai post-treatment control dalam regresi total effect utama. Channel yang tidak traceable ke kuesioner/raw metadata hanya ditulis sebagai literature-backed mechanisms.};

\end{tikzpicture}}
\captionof{figure}{Theory of Change final: earthquake exposure, competing transmission mechanisms, and communal conflict.}
\end{center}
\end{landscape}

\section{Data dan Timing}

\begin{longtable}{P{0.19\textwidth}P{0.23\textwidth}P{0.29\textwidth}P{0.19\textwidth}}
\toprule
\textbf{Komponen} & \textbf{Dataset} & \textbf{Konstruksi} & \textbf{Periode}\\
\midrule
\endfirsthead
\toprule
\textbf{Komponen} & \textbf{Dataset} & \textbf{Konstruksi} & \textbf{Periode}\\
\midrule
\endhead
Treatment & USGS ShakeMap & MMI/PGA/PGV level event, rata-rata piksel yang beririsan dengan desa, maksimum antar event dalam tahun/window, lalu dibuat lag. & Event-year dicocokkan ke timing PODES/SUSENAS\\
Outcome konflik & PODES & Indikator harmonized untuk konflik/perkelahian massal. Wave 2003 lebih luas (konflik); 2005+ lebih langsung pada perkelahian massal. & 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024\\
Mekanisme ekonomi & SUSENAS KOR/KP dengan ID desa confidential & Variabel rumah tangga/individu diagregasi ke desa-year menggunakan bobot pada desa yang tersampel. & Dicocokkan ke wave PODES; tidak semua desa terobservasi setiap tahun\\
Mekanisme sosial/infrastruktur & PODES & Pertanyaan level desa tentang gotong royong, keamanan, organisasi, jalan, listrik, bencana, bantuan/mitigasi. & Wave PODES di atas\\
Dukungan konstruk eksternal & IFLS & Proksi social capital dan welfare dengan koordinat; berguna sebagai supporting evidence/subsample, bukan panel desa nasional penuh. & Wave IFLS sesuai ketersediaan\\
\bottomrule
\end{longtable}

\section{Kandidat Mechanism Outcomes}

\begin{landscape}
\scriptsize
\begin{longtable}{P{2.6cm}P{3.4cm}P{3.1cm}P{4.8cm}P{3.3cm}P{2.1cm}}
\toprule
\textbf{Cluster} & \textbf{Variabel} & \textbf{Dataset} & \textbf{Periode} & \textbf{Posisi TOC} & \textbf{Status}\\
\midrule
\endfirsthead
\toprule
\textbf{Cluster} & \textbf{Variabel} & \textbf{Dataset} & \textbf{Periode} & \textbf{Posisi TOC} & \textbf{Status}\\
\midrule
\endhead
__SUMMARY_ROWS__
\bottomrule
\end{longtable}
\end{landscape}

\section{Detail Proksi dan Cara Generate}

__DETAIL_SECTIONS__

\section{Prioritas Estimasi}

\subsection{Paling layak untuk uji mekanisme utama}
\begin{itemize}
\item \textbf{Opportunity cost - welfare:} \(\ln\) pengeluaran per kapita, food share, dan basic consumption/service indicators dari SUSENAS.
\item \textbf{Opportunity cost - labor/reconstruction:} working share, hours worked, construction labor share, dan wage/income bila raw variable tersedia.
\item \textbf{Social capital/order:} gotong royong index, collective security index, dan community organization index dari PODES.
\item \textbf{Infrastructure/access:} road access/passability, electricity/service access, dan transport/market reach dari PODES.
\end{itemize}

\subsection{Feasible tetapi hati-hati}
\begin{itemize}
\item Aid/social assistance: program berubah nama antar tahun; gunakan family broad atau pisahkan program.
\item Disaster-reported variables: berguna sebagai validation outcome, bukan treatment.
\item State capacity/BPD/musyawarah: lebih cocok sebagai moderator/contextual variable kecuali timing jelas post-shock.
\end{itemize}

\subsection{Tidak dipaksakan sebagai mekanisme utama}
Trust, perceived aid fairness, grievance, dan mental stress tidak boleh diklaim diuji dengan PODES/SUSENAS long panel bila raw question belum terverifikasi. Gunakan sebagai literature-backed mechanisms atau uji IFLS terpisah bila module dan koordinat memungkinkan.

\section{Literatur yang Menopang TOC}
\begin{itemize}
\item Becker (1968) dan Dube and Vargas (2013): opportunity cost dan konflik.
\item Kirchberger (2017): gempa Yogyakarta, reconstruction, labor shifts, dan wages.
\item Gignoux and Menendez (2016): dampak kesejahteraan gempa di Indonesia.
\item De Juan et al. (2020): gempa dapat menurunkan konflik sosial, tetapi aid distribution dapat melemahkan efek damai.
\item Bai and Li (2021): social capital akibat seismic disasters; konstruk social capital mencakup meeting, volunteering, arisan, participation, dan organization density.
\item Murillo et al. (2024): crime/conflict setelah gempa punya channel positif dan negatif.
\item Barone and Mocetti (2014): disaster outcomes tergantung institusi dan kualitas recovery/aid.
\end{itemize}

\section{Aturan Penulisan Paper}

Bagian mekanisme harus mengikuti standar applied micro: jelaskan channel dalam theoretical framework sebelum hasil utama; setelah main results, laporkan apakah MMI menggerakkan mechanism outcomes. Jika mekanisme hanya proxy parsial, gunakan bahasa ``consistent with'' atau ``suggestive evidence'', bukan ``proves''. Jika tidak ada proxy yang traceable, tulis sebagai limitation yang eksplisit.

\end{document}
"""
    return (
        textwrap.dedent(template)
        .replace("__SUMMARY_ROWS__", tex_table(rows))
        .replace("__DETAIL_SECTIONS__", detail_sections(rows))
    )


def main() -> None:
    DRAFTS.mkdir(parents=True, exist_ok=True)
    rows = read_rows()
    TEX_OUT.write_text(build_tex(rows), encoding="utf-8")
    for _ in range(2):
        subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", TEX_OUT.name],
            cwd=DRAFTS,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
    print(TEX_OUT)
    print(PDF_OUT)


if __name__ == "__main__":
    main()
