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
        "Treatment": "Treatment",
        "Outcome": "Outcome",
        "Physical disruption": "Disrupsi fisik",
        "Opportunity cost: welfare": "Opportunity cost: kesejahteraan",
        "Opportunity cost: labor": "Opportunity cost: tenaga kerja",
        "Social capital": "Social capital",
        "Social order": "Social order",
        "Aid and redistribution": "Bantuan dan redistribusi",
        "Infrastructure/access": "Infrastruktur/akses",
        "Basic services": "Layanan dasar",
        "Food security": "Ketahanan pangan",
        "Institutions/state capacity": "Institusi/kapasitas negara",
        "Not directly feasible": "Tidak feasible langsung",
        "USGS ShakeMap / ground-motion raster": "USGS ShakeMap / raster ground motion",
        "SUSENAS KP/KOR with confidential village id": "SUSENAS KP/KOR dengan ID desa confidential",
        "SUSENAS KOR; PODES as village-context supplement": "SUSENAS KOR; PODES sebagai pelengkap konteks desa",
        "PODES; IFLS as external/individual support": "PODES; IFLS sebagai dukungan eksternal/individual",
        "SUSENAS; PODES disaster aid in selected waves": "SUSENAS; bantuan bencana PODES pada wave tertentu",
        "Mostly not directly in PODES/SUSENAS; IFLS may have some trust/social participation items": "Sebagian besar tidak tersedia langsung di PODES/SUSENAS; IFLS mungkin memiliki item trust/social participation",
        "event-year, aggregated to PODES/SUSENAS years": "event-year, diagregasi ke tahun/wave PODES/SUSENAS",
        "Bukan kuesioner. Exposure dibangun dari raster ground motion": "Bukan kuesioner. Paparan dibangun dari raster ground motion",
        "per event, mean within desa, then annual max": "per event, rata-rata dalam desa, lalu maksimum tahunan",
        "Verified examples": "Contoh terverifikasi",
        "Examples": "Contoh",
        "Lagged exposure": "Paparan lagged",
        "optional": "opsional",
        "Primary treatment; geophysical, not self-reported.": "Treatment utama; berbasis geofisika, bukan laporan subjektif responden.",
        "This is a core mechanism outcome. Do not add as post-treatment control in the main total-effect regression.": "Ini adalah outcome mekanisme inti. Jangan masukkan sebagai post-treatment control dalam regresi total effect utama.",
        "This directly addresses the user's point: opportunity cost can reduce conflict when reconstruction absorbs labor.": "Ini langsung menjawab poin penelitian: opportunity cost dapat menurunkan konflik ketika rekonstruksi menyerap tenaga kerja.",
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
        "PODES feasible as village organization stock; IFLS feasible for supporting evidence/subsample, not full village panel.": "PODES feasible sebagai stok organisasi desa; IFLS feasible sebagai evidence pendukung/subsample, bukan panel desa penuh.",
        "PODES partial panel; IFLS not full national village panel.": "PODES panel parsial; IFLS bukan panel desa nasional penuh.",
        "Mostly 2018, 2021, 2024 verified; earlier waves require careful mapping": "Terutama 2018, 2021, 2024 terverifikasi; wave lebih awal perlu mapping hati-hati",
        "Depends on IFLS waves; not full PODES/SUSENAS panel": "Tergantung wave IFLS; bukan panel penuh PODES/SUSENAS",
        "No fully verified PODES/SUSENAS long-panel question": "Belum ada pertanyaan long-panel PODES/SUSENAS yang terverifikasi penuh",
        "for fairness of aid, generalized trust, perceived grievance, or mental health in the current audit.": "untuk fairness bantuan, generalized trust, perceived grievance, atau mental health dalam audit saat ini.",
        "PODES organization/facility items; IFLS raw variables require separate questionnaire mapping.": "Item organisasi/fasilitas PODES; raw variable IFLS perlu mapping kuesioner terpisah.",
        "IFLS social capital index": "indeks social capital IFLS",
        "Use IFLS to validate construct, not as the main mechanism panel unless sample and geocoding are explicitly modeled.": "Gunakan IFLS untuk memvalidasi konstruk, bukan sebagai panel mekanisme utama kecuali sample dan geocoding dimodelkan eksplisit.",
        "if modules are available": "jika modul tersedia",
        "supporting evidence/subsample": "evidence pendukung/subsample",
        "not full village panel": "bukan panel desa penuh",
        "food_share broadly available from consumption modules; food insecurity items verified strongly in 2021-2023 metadata": "food_share tersedia luas dari modul konsumsi; item food insecurity terverifikasi kuat pada metadata 2021-2023",
        "food_share feasible long panel; food insecurity direct but only recent.": "food_share feasible untuk panel panjang; food insecurity lebih langsung tetapi hanya periode terbaru.",
        "food_share yes; food_insecurity no for full 2003/2005 base.": "food_share ya; food_insecurity tidak untuk base penuh 2003/2005.",
        "Partial only.": "Hanya parsial.",
        "Yes as harmonized coarse indicators; exact road question changes location/reference point over time.": "Ya sebagai indikator kasar yang diharmonisasi; pertanyaan jalan berubah titik acuan/lokasi antar waktu.",
        "Feasible with harmonized components; component set changes over time.": "Feasible dengan komponen harmonized; set komponen berubah antar waktu.",
        "Feasible, but interpret as informal security capacity, not pure trust.": "Feasible, tetapi interpretasikan sebagai kapasitas keamanan informal, bukan trust murni.",
        "Feasible, but wording changes require wave-specific harmonization. Treat as index, not exact identical item.": "Feasible, tetapi perubahan wording memerlukan harmonisasi per wave. Perlakukan sebagai indeks, bukan item identik sempurna.",
        "Feasible but program names change; use broad family or separate program indicators.": "Feasible tetapi nama program berubah; gunakan keluarga program luas atau indikator program terpisah.",
        "Feasible, but keep PODES village service and SUSENAS household service as separate indexes.": "Feasible, tetapi pisahkan indeks layanan desa PODES dan layanan rumah tangga SUSENAS.",
        "Feasible for recent waves; weak for full panel.": "Feasible untuk wave terbaru; lemah untuk panel penuh.",
        "direct reduced-form": "reduced form langsung",
        "channel pacifying": "channel pacifying",
        "supports relation between MMI and ground-motion parameters": "mendukung relasi antara MMI dan parameter ground motion",
        "use seismic intensity/PGA style exposure": "menggunakan exposure bergaya seismic intensity/PGA",
        "applied disaster papers treat earthquake intensity as plausibly exogenous conditional on geography and fixed effects": "literatur applied disaster memperlakukan intensitas gempa sebagai plausibly exogenous setelah conditioning pada geografi dan fixed effects",
        "shows earthquake can reduce social conflict": "menunjukkan gempa dapat menurunkan social conflict",
        "emphasizes opposing crime/conflict channels after earthquakes": "menekankan adanya channel crime/conflict yang berlawanan setelah gempa",
        "motivate opportunity-cost logic": "memotivasi logika opportunity cost",
        "document welfare effects of Indonesian earthquakes": "mendokumentasikan dampak welfare gempa di Indonesia",
        "shows the Yogyakarta earthquake shifted labor toward construction and affected wages": "menunjukkan gempa Yogyakarta menggeser tenaga kerja ke konstruksi dan memengaruhi upah",
        "supports a conflict-reducing opportunity-cost pathway": "mendukung pathway opportunity cost yang menurunkan konflik",
        "measure social capital with community meeting, volunteering, arisan, political participation, and organization density": "mengukur social capital melalui community meeting, volunteering, arisan, political participation, dan kepadatan organisasi",
        "argues shared disaster can raise local cooperation": "berargumen bahwa bencana bersama dapat meningkatkan kerja sama lokal",
        "discusses guardianship/cooperation channels after earthquakes": "membahas channel guardianship/cooperation setelah gempa",
        "links local organization to collective response": "mengaitkan organisasi lokal dengan respons kolektif",
        "finds aid distribution weakened the pacifying effect of earthquake exposure in Nepal": "menemukan distribusi bantuan melemahkan efek pacifying paparan gempa di Nepal",
        "emphasize aid/institution quality": "menekankan kualitas bantuan/institusi",
        "stress institutional quality and aid delivery": "menekankan kualitas institusi dan penyaluran bantuan",
        "resource stress": "tekanan sumber daya",
        "requires separate health module evidence": "memerlukan bukti dari modul kesehatan terpisah",
        "descriptive evidence": "descriptive evidence",
        "style items vary by year": "berubah antar tahun",
        "with confidential village id": "dengan ID desa confidential",
        "Layout 2003 has b7r26-b7r28; 2022/2023 KP metadata has detailed expenditure items.": "Layout 2003 memuat b7r26-b7r28; metadata KP 2022/2023 memuat item pengeluaran yang lebih rinci.",
        "SUSENAS labor block asks whether working, temporarily not working, main industry, work status, and hours.": "Blok ketenagakerjaan SUSENAS menanyakan apakah bekerja, sementara tidak bekerja, lapangan usaha utama, status pekerjaan, dan jam kerja.",
        "PODES R403A asks main source of livelihood of most residents by industry including construction in recent waves.": "PODES R403A menanyakan sumber penghidupan utama sebagian besar penduduk menurut lapangan usaha, termasuk konstruksi pada wave terbaru.",
        "PODES 2003 lists arisan, gotong royong, ZIS;": "PODES 2003 mencantumkan arisan, gotong royong, ZIS;",
        "asks strong tradition of gotong royong for public facilities": "menanyakan kuat/tidaknya tradisi gotong royong untuk fasilitas umum",
        "asks gotong royong for public interest and helping residents hit by misfortune": "menanyakan gotong royong untuk kepentingan umum dan membantu warga yang terkena musibah",
        "PODES asks upaya warga menjaga keamanan:": "PODES menanyakan upaya warga menjaga keamanan:",
        "checking/reporting outsiders/overnight guests in several waves.": "pemeriksaan/pelaporan pendatang atau tamu menginap pada beberapa wave.",
        "PODES community organization items include farmer groups, religious/community organizations, youth/women groups in some waves.": "Item organisasi komunitas PODES mencakup kelompok tani, organisasi keagamaan/kemasyarakatan, serta kelompok pemuda/perempuan pada beberapa wave.",
        "IFLS can support meeting, volunteering, arisan, and civic participation": "IFLS dapat mendukung pengukuran meeting, volunteering, arisan, dan civic participation",
        "SUSENAS includes Raskin/Rastra/PKH/social assistance questions in several waves.": "SUSENAS memuat pertanyaan Raskin/Rastra/PKH/bantuan sosial pada beberapa wave.",
        "asks source/type of disaster assistance after disaster": "menanyakan sumber/jenis bantuan bencana setelah bencana",
        "recent KOR asks PKH and assistance use.": "KOR terbaru menanyakan PKH dan penggunaan bantuan.",
        "PODES road/transport blocks ask road surface, passability by four-wheel vehicle all year, transport to subdistrict/city, and in recent waves transport from production center to main village road.": "Blok jalan/transportasi PODES menanyakan permukaan jalan, dapat dilalui kendaraan roda empat sepanjang tahun, transportasi ke kecamatan/kota, dan pada wave terbaru transportasi dari sentra produksi ke jalan utama desa.",
        "PODES asks number/share of families using electricity and public lighting.": "PODES menanyakan jumlah/share keluarga pengguna listrik dan penerangan jalan umum.",
        "SUSENAS KOR asks household electricity, water, sanitation, and housing facilities.": "SUSENAS KOR menanyakan listrik rumah tangga, air, sanitasi, dan fasilitas perumahan.",
        "Consumption module separates food/non-food expenditure.": "Modul konsumsi memisahkan pengeluaran makanan dan non-makanan.",
        "Recent KOR metadata includes": "Metadata KOR terbaru memuat",
        "food insecurity questions: worried about food, unable to eat healthy food, skipped meals, ran out of food, hungry but did not eat, etc.": "pertanyaan food insecurity: khawatir tidak punya makanan, tidak mampu makan sehat, melewatkan makan, kehabisan makanan, lapar tetapi tidak makan, dan seterusnya.",
        "PODES recent waves include BPD/LMK and village meeting/musyawarah counts; earlier governance questions differ.": "Wave PODES terbaru memuat BPD/LMK dan jumlah rapat/musyawarah desa; pertanyaan governance pada wave lebih awal berbeda.",
        "No fully verified": "Belum ada",
        "in the current audit": "dalam audit saat ini",
        "Ambiguous": "Ambigu",
        "depends on construct": "tergantung konstruk",
    }
    for old, new in replacements.items():
        txt = txt.replace(old, new)
    return txt


def esc(s: object) -> str:
    txt = id_text(s)
    tokens = {
        r"\(\rightarrow\)": "@@ARROW@@",
        r"$\geq$": "@@GEQ@@",
        r"$\leq$": "@@LEQ@@",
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
        escaped.replace("@@ARROW@@", r"\(\rightarrow\)")
        .replace("@@GEQ@@", r"$\geq$")
        .replace("@@LEQ@@", r"$\leq$")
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
\renewcommand{\figurename}{Gambar}
\captionsetup[figure]{name=Gambar}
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
\author{Paper 1: Paparan Gempa, Mekanisme, dan Perkelahian Massal}
\date{13 Juni 2026}

\begin{document}
\maketitle

\section*{Abstrak}
Dokumen ini meregenerasi Theory of Change Paper 1 berdasarkan diskusi sebelumnya, audit literatur dengan MarkItDown, serta audit kuesioner/layout PODES dan SUSENAS. Treatment utama adalah paparan guncangan gempa berbasis MMI, dengan PGA/PGV sebagai robustness. Outcome utama adalah perkelahian massal/konflik komunal dari PODES. Mekanisme diperlakukan sebagai \emph{mechanism outcomes}, bukan sebagai kontrol pasca-treatment dalam estimasi total effect. Dokumen ini juga membedakan mekanisme yang feasible diuji empiris, parsial, dan hanya dapat dibahas melalui literatur.

\section{Narasi Utama}

Pertanyaan penelitian Paper 1 adalah apakah paparan gempa bumi mengubah probabilitas konflik komunal di desa Indonesia, dan melalui channel apa efek tersebut muncul. Secara teori, gempa tidak harus menaikkan konflik. Gempa dapat menaikkan konflik jika merusak aset, menurunkan konsumsi, mengganggu pekerjaan, memperlemah layanan publik, atau memicu kontestasi bantuan. Namun gempa juga dapat menurunkan konflik jika konsumsi/layanan pulih melalui bantuan dan rekonstruksi, ancaman bersama meningkatkan gotong royong, informal social control menguat, atau permintaan tenaga kerja rekonstruksi menaikkan opportunity cost untuk terlibat dalam kekerasan.

Karena hasil riset sebelumnya menunjukkan efek MMI terhadap konflik bertanda negatif, TOC final harus eksplisit menampilkan channel yang menekan konflik: \emph{welfare recovery}, \emph{reconstruction labor}, \emph{social capital/order}, \emph{effective aid/recovery}, dan kemungkinan turunnya \emph{contact opportunity}. Channel distress tetap dipertahankan sebagai competing mechanisms, bukan dihapus.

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

\node[band, text width=4.8cm] at (0,5.75) {Treatment};
\node[band, text width=5.5cm] at (6.0,5.75) {Mekanisme transmisi};
\node[band, text width=5.0cm] at (12.2,5.75) {Outcome};

\node[source] (sourced) at (0,4.20) {USGS ShakeMap\\MMI utama; PGA/PGV robustness\\rata-rata piksel dalam desa, maksimum per tahun/window};
\node[shock] (D) at (0,2.75) {\textbf{Paparan gempa}\\\(\mathrm{MMI}_{v,t-1}\), \(D(\mathrm{MMI}\ge VI)\)\\lagged sesuai waktu pencacahan};
\node[note, text width=4.25cm] (field) at (0,1.15) {Timing PODES: wave 2003 adalah field 2002; wave lain memakai bulan survei aktual.};

\node[amb] (stress) at (6.0,4.35) {\textbf{A. Welfare/resource response}\\\(\Delta\) konsumsi/pendapatan; \(\Delta\) food share;\\disrupsi atau pemulihan layanan\\Ekspektasi \(M\to Y: \pm\)};
\node[minus] (labor) at (6.0,2.85) {\textbf{B. Tenaga kerja rekonstruksi}\\\(\uparrow\) kerja konstruksi, jam kerja, upah, pemulihan ekonomi\\Ekspektasi \(M\to Y: -\)};
\node[minus] (soc) at (6.0,1.35) {\textbf{C. Social capital dan social order}\\\(\uparrow\) gotong royong, organisasi, siskamling/linmas\\Ekspektasi \(M\to Y: -\)};
\node[amb] (aid) at (6.0,-0.15) {\textbf{D. Bantuan dan respons publik}\\bantuan efektif/pemulihan \((-)\); alokasi timpang/grievance \((+)\)};
\node[amb] (access) at (6.0,-1.65) {\textbf{E. Akses dan kontak}\\kontak lebih rendah dapat menekan perkelahian \((-)\); market/state reach lemah dapat menaikkan tensi \((+)\)};

\node[outbox] (Y) at (12.2,2.15) {\textbf{Outcome konflik PODES}\\perkelahian massal / konflik komunal\\2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024};
\node[source, text width=4.7cm] (robust) at (12.2,0.65) {ACLED robustness: hanya overlap 2018, 2021, 2024};
\node[note, text width=4.7cm] (read) at (12.2,-0.95) {Jika \(\hat\beta<0\), channel pemulihan/pacifying mendominasi channel distress dalam reduced form.};

\draw[arr] (D.east) -- ++(0.8,0) |- (stress.west);
\draw[arr] (D.east) -- ++(0.8,0) |- (labor.west);
\draw[arr] (D.east) -- ++(0.8,0) |- (soc.west);
\draw[arr] (D.east) -- ++(0.8,0) |- (aid.west);
\draw[arr] (D.east) -- ++(0.8,0) |- (access.west);

\coordinate (hub) at (9.35,2.15);
\draw[ambarr] (stress.east) -- ++(0.55,0) |- (hub) node[pos=0.18, above] {\(\pm\)};
\draw[negarr] (labor.east) -- ++(0.55,0) |- (hub) node[pos=0.18, above] {\(-\)};
\draw[negarr] (soc.east) -- ++(0.55,0) |- (hub) node[pos=0.18, below] {\(-\)};
\draw[ambarr] (aid.east) -- ++(0.55,0) |- (hub) node[pos=0.18, below] {\(\pm\)};
\draw[ambarr] (access.east) -- ++(0.55,0) |- (hub) node[pos=0.18, below] {\(\pm\)};
\draw[arr] (hub) -- (Y.west);

\node[draw=linegray, fill=light, rounded corners=2pt, align=left, text width=15.2cm] at (6.2,-3.25) {\textbf{Disiplin empiris:} variabel mekanisme adalah outcome \(M^k_{v,t}\). Variabel ini tidak dimasukkan sebagai post-treatment control dalam regresi total effect utama. Channel yang tidak traceable ke kuesioner/raw metadata hanya ditulis sebagai literature-backed mechanisms.};

\end{tikzpicture}}
\captionof{figure}{Theory of Change final: paparan gempa, mekanisme transmisi yang saling berlawanan, dan konflik komunal.}
\end{center}
\end{landscape}

\section{Logika Tanda Mekanisme}

Tanda mekanisme harus dibaca dalam dua langkah: pertama, apakah MMI menggerakkan variabel mekanisme \(M^k_{v,t}\); kedua, apakah perubahan \(M^k_{v,t}\) secara teoritis menaikkan atau menurunkan konflik. Karena beberapa mekanisme bergerak dalam dua arah, tanda reduced form \(\beta\) adalah hasil agregat dari channel yang saling bersaing.

\begin{landscape}
\scriptsize
\begin{longtable}{P{3.5cm}P{4.6cm}P{4.6cm}P{4.7cm}P{4.7cm}}
\toprule
\textbf{Channel} & \textbf{Arah \(MMI \rightarrow M\)} & \textbf{Arah \(M \rightarrow Y\)} & \textbf{Kapan konflik naik/turun} & \textbf{Literatur dan implikasi}\\
\midrule
\endfirsthead
\toprule
\textbf{Channel} & \textbf{Arah \(MMI \rightarrow M\)} & \textbf{Arah \(M \rightarrow Y\)} & \textbf{Kapan konflik naik/turun} & \textbf{Literatur dan implikasi}\\
\midrule
\endhead
Welfare/resource response &
\(\pm\). MMI dapat menurunkan konsumsi bila kerusakan aset dan kehilangan pekerjaan dominan; tetapi dapat menaikkan konsumsi bila bantuan, remittances, atau pendapatan rekonstruksi dominan. &
Konsumsi/pendapatan naik \(\rightarrow\) konflik turun; food share/food insecurity naik \(\rightarrow\) konflik naik. &
Konflik naik bila resource stress dominan: konsumsi turun, food share naik, layanan rusak. Konflik turun bila recovery dominan: konsumsi naik, food share turun, layanan pulih. &
Becker (1968), Dube and Vargas (2013), dan Gignoux and Menendez (2016). Implikasi: jangan menulis channel ini sebagai otomatis positif; gunakan tanda \(\pm\).\\
\addlinespace
Labor/reconstruction opportunity cost &
Biasanya \(+\) untuk pekerjaan konstruksi/jam kerja/upah bila rekonstruksi menciptakan demand tenaga kerja; bisa nol/negatif jika ekonomi lokal lumpuh dan recovery lambat. &
Pekerjaan, jam kerja, atau upah naik \(\rightarrow\) opportunity cost kekerasan naik \(\rightarrow\) konflik turun. &
Konflik turun bila rekonstruksi menyerap tenaga kerja lokal. Konflik naik bila shock menghancurkan pekerjaan tanpa kompensasi recovery. &
Kirchberger (2017) memberi bukti kuat dari gempa Yogyakarta bahwa rekonstruksi menggeser tenaga kerja ke konstruksi dan memengaruhi wages. Ini channel utama yang konsisten dengan reduced form negatif.\\
\addlinespace
Social capital dan gotong royong &
Dapat \(+\) bila ancaman bersama meningkatkan gotong royong, meeting, volunteering, organisasi, atau keamanan kolektif; dapat \(-\) bila shock merusak kapasitas organisasi lokal. &
Social capital/order naik \(\rightarrow\) konflik turun melalui koordinasi, mediasi, monitoring, dan informal guardianship. &
Konflik turun bila gotong royong dan collective security naik. Konflik dapat naik bila organisasi menjadi arena kompetisi bantuan atau cleavage. &
Bai and Li (2021) memberi logika indeks social capital multi-komponen; De Juan et al. (2020) dan Murillo et al. (2024) mendukung channel cooperation/guardianship pascabencana.\\
\addlinespace
Aid/public response &
MMI cenderung menaikkan bantuan bila exposure memicu respons pemerintah/komunitas. &
Bantuan efektif \(\rightarrow\) konflik turun melalui insurance dan recovery. Distribusi timpang \(\rightarrow\) konflik naik melalui grievance dan kompetisi. &
Konflik turun bila bantuan cepat, cukup, dan dianggap adil. Konflik naik bila distribusi bantuan menciptakan ketidakpuasan atau kontestasi. &
De Juan et al. (2020) menunjukkan aid distribution dapat melemahkan efek damai gempa; Barone and Mocetti (2014) menekankan kualitas institusi/recovery response.\\
\addlinespace
Infrastructure/access &
\(\pm\). MMI dapat merusak jalan/listrik/transport; tetapi rekonstruksi dapat memperbaiki akses dalam medium run. &
Akses membaik dapat menurunkan konflik melalui state reach, pasar, dan layanan; tetapi akses/kontak yang lebih tinggi juga dapat menaikkan peluang pertemuan antarkelompok. &
Konflik turun bila akses memperkuat layanan dan monitoring, atau bila kerusakan akses menurunkan contact opportunity. Konflik naik bila isolasi memperlemah negara/pasar atau akses baru meningkatkan mobilisasi konflik. &
Bergholt and Lujala (2012) dan De Juan et al. (2020) membantu membaca ambiguitas akses. Implikasi: tulis sebagai channel \(\pm\), bukan kontrol biasa jika post-treatment.\\
\bottomrule
\end{longtable}
\end{landscape}

\noindent
Dengan hasil utama \(\hat\beta<0\), interpretasi yang paling konsisten adalah bahwa channel penurun konflik lebih kuat daripada channel distress. Tetapi dokumen ini tetap mempertahankan semua channel sebagai hipotesis empiris: mekanisme baru boleh diklaim bekerja hanya jika \(MMI\) terbukti menggerakkan variabel mekanisme pada arah yang sesuai dengan teori dan periode data.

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
\textbf{Klaster} & \textbf{Variabel} & \textbf{Dataset} & \textbf{Periode} & \textbf{Posisi TOC} & \textbf{Status}\\
\midrule
\endfirsthead
\toprule
\textbf{Klaster} & \textbf{Variabel} & \textbf{Dataset} & \textbf{Periode} & \textbf{Posisi TOC} & \textbf{Status}\\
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
\item \textbf{Social capital/order:} \texttt{gotong\_royong\_index}, \texttt{collective\_security\_index}, dan \texttt{community\_org\_index} dari PODES.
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

\subsection{Mengapa efek gempa terhadap konflik dapat positif atau negatif}
Literatur tidak memberi satu prediksi tanda yang mekanis. Gempa dapat menaikkan konflik bila shock fisik menurunkan konsumsi, menghancurkan aset, mengganggu pekerjaan, melemahkan layanan dasar, atau menciptakan kompetisi atas bantuan. Namun gempa juga dapat menurunkan konflik bila bantuan, transfer, remittances, dan rekonstruksi menaikkan konsumsi atau memulihkan layanan; bila ancaman bersama meningkatkan koordinasi warga; bila informal social control menguat; atau bila permintaan tenaga kerja rekonstruksi menaikkan opportunity cost untuk terlibat dalam kekerasan. Karena itu TOC paper ini dibangun sebagai \emph{competing mechanisms}, bukan rantai kausal satu arah.

\subsection{Opportunity cost dan pasar tenaga kerja}
Becker (1968) memberi dasar bahwa keputusan terlibat dalam aktivitas ilegal/kekerasan bergantung pada payoff relatif: ketika return pekerjaan legal turun, opportunity cost kekerasan turun; ketika return pekerjaan legal naik, opportunity cost kekerasan naik. Dube and Vargas (2013) menerapkan intuisi ini pada konflik: shock ekonomi dapat mengubah insentif partisipasi dalam kekerasan melalui perubahan pendapatan dan kesempatan kerja. Untuk gempa, prediksinya dua arah. Jika MMI menurunkan konsumsi dan pekerjaan, konflik dapat naik. Tetapi jika bantuan dan rekonstruksi menaikkan konsumsi atau menciptakan pekerjaan, konflik dapat turun. Kirchberger (2017) menunjukkan pada gempa Yogyakarta bahwa rekonstruksi dapat menggeser tenaga kerja ke konstruksi dan memengaruhi upah; ini memberi dasar kuat bagi channel penurun konflik melalui labor absorption. Maka variabel SUSENAS seperti \(\ln\) pengeluaran per kapita, working share, hours worked, construction labor share, dan wage/income bila tersedia adalah mechanism outcomes inti.

\subsection{Welfare, resource stress, dan basic services}
Gignoux and Menendez (2016) menunjukkan bahwa gempa di Indonesia memiliki konsekuensi welfare dan aset rumah tangga. Ini membenarkan penggunaan pengeluaran per kapita, food share, housing/service indicators, listrik, air, sanitasi, dan akses layanan sebagai proksi disrupsi/pemulihan. Food share dan food insecurity menangkap resource stress: jika porsi makanan naik atau rumah tangga mengalami kekurangan pangan, tekanan kebutuhan dasar meningkat dan konflik dapat naik melalui scarcity/grievance. Sebaliknya, jika konsumsi naik, food share turun, atau layanan dasar pulih setelah gempa, itu konsisten dengan bantuan, insurance informal, remittances, atau pendapatan rekonstruksi yang menurunkan stress dan konflik. Karena itu channel welfare/resource response harus diberi tanda \(\pm\), bukan otomatis \(+\).

\subsection{Social capital, gotong royong, dan informal guardianship}
Bai and Li (2021) relevan bukan hanya karena topiknya seismic disasters, tetapi karena cara konstruksi social capital-nya: mereka memakai beberapa indikator partisipasi dan organisasi, seperti community meeting, volunteering, arisan, political participation, dan organization density. Prinsip yang dapat diadopsi adalah membangun indeks dari beberapa komponen yang arahnya disejajarkan, distandardisasi per wave, dan hanya memakai item yang traceable. Untuk PODES, item gotong royong, organisasi komunitas, pos keamanan, regu keamanan, hansip/linmas, dan pelaporan pendatang menangkap collective action dan informal social control. De Juan et al. (2020) memberi dasar teoritis bahwa shared disaster dapat memperkuat cooperation; Murillo et al. (2024) menekankan guardianship/cooperation sebagai channel yang dapat menurunkan crime/conflict setelah gempa. Karena itu \texttt{gotong\_royong\_index} dan \texttt{collective\_security\_index} adalah proksi yang kuat, tetapi harus diberi label tepat: collective action/local guardianship, bukan trust psikologis murni.

\subsection{Aid, institutions, dan alasan tidak overclaim}
De Juan et al. (2020) menunjukkan bahwa bantuan pascabencana dapat melemahkan efek damai gempa bila distribusinya memicu ketidakpuasan atau cleavage. Barone and Mocetti (2014) menekankan bahwa konsekuensi bencana tergantung kualitas institusi dan recovery response. Maka social assistance, disaster aid, BPD/musyawarah, dan governance variables perlu diperlakukan hati-hati. Mereka dapat menjadi mechanism outcomes atau moderators, tetapi tidak boleh langsung ditafsirkan sebagai bukti fairness bantuan kecuali data mengukur fairness secara eksplisit. Jika PODES/SUSENAS tidak memiliki item trust, grievance, perceived fairness, atau mental stress yang traceable, channel tersebut ditulis sebagai \emph{literature-backed mechanisms} dan limitation, bukan sebagai hasil mekanisme empiris.

\subsection{Implikasi untuk penulisan empirical mechanisms}
Mengikuti prinsip mekanisme dalam applied micro, bagian mekanisme sebaiknya muncul setelah main results dan tidak mengklaim mediasi kausal penuh kecuali ada desain khusus untuk \(D \rightarrow M \rightarrow Y\). Estimasi yang paling defensible adalah mengganti outcome konflik dengan mechanism outcome:
\[
M^k_{v,t}=\theta_k MMI_{v,t-1}+\delta_k'X_{v,t-1}+\mu_v+\lambda_t+u^k_{v,t}.
\]
Bila \(\theta_k\) bergerak sesuai prediksi dan konsisten dengan tanda reduced form \(\beta\), hasil tersebut disebut \emph{suggestive mechanism evidence}. Jika proksi hanya parsial atau tidak comparable antar tahun, gunakan bahasa ``consistent with'', bukan ``proves''.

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
