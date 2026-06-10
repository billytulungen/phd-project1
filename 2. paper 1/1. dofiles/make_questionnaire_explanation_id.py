#!/usr/bin/env python3
"""
Create an Indonesian explanation note for PODES/SUSENAS questionnaire-backed
variables, including question wording, year coverage, and panelability.
"""

from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "2. paper 1"
TABLES = PAPER / "5. output" / "tables"
DRAFTS = PAPER / "5. output" / "drafts"


def esc(s: object) -> str:
    text = "" if s is None else str(s)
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
    return "".join(repl.get(ch, ch) for ch in text)


def short(s: object, n: int = 420) -> str:
    text = " ".join(str(s or "").split())
    return text if len(text) <= n else text[: n - 3].rstrip() + "..."


def longtable(caption: str, label: str, cols: list[tuple[str, str]], rows: list[list[str]], fontsize: str = r"\scriptsize") -> str:
    header = " & ".join(esc(c) for c, _ in cols) + r" \\"
    body = "\n".join(" & ".join(row) + r" \\" for row in rows)
    spec = "@{}" + "".join(c for _, c in cols) + "@{}"
    return rf"""
{fontsize}
\begin{{longtable}}{{{spec}}}
\caption{{{esc(caption)}}}\label{{{label}}}\\
\toprule
{header}
\midrule
\endfirsthead
\caption[]{{{esc(caption)} (lanjutan)}}\\
\toprule
{header}
\midrule
\endhead
\midrule
\multicolumn{{{len(cols)}}}{{r}}{{Bersambung ke halaman berikutnya}}\\
\endfoot
\bottomrule
\endlastfoot
{body}
\end{{longtable}}
\normalsize
"""


def curated_rows() -> list[dict[str, str]]:
    rows = [
        {
            "domain": "Outcome konflik: konflik/perkelahian massal",
            "dataset": "PODES",
            "years": "2003",
            "question": "R1703: Apakah pernah terjadi konflik di desa/kelurahan ini selama setahun terakhir. R1704a: Bila Ya, jenis konflik yang sering terjadi selama setahun terakhir, termasuk perkelahian antar kelompok warga dan perkelahian antar suku/etnis.",
            "raw": "v1703, v1704a",
            "generated": "conflict_intergroup = 1(v1703==1); conflict_warga = 1(v1703==1 & v1704a==1); conflict_suku = 1(v1703==1 & v1704a==4).",
            "comparability": "Bisa dipakai untuk base 2003, tetapi tidak sepenuhnya identik dengan 2006+ karena wording gate adalah konflik umum, bukan hanya perkelahian massal. Gunakan sebagai harmonisasi luas 'konflik komunal' dan beri robustness tanpa 2003.",
        },
        {
            "domain": "Outcome konflik: perkelahian massal",
            "dataset": "PODES",
            "years": "2005/SE 2005 (folder 2006)",
            "question": "R1202a: Apakah pernah terjadi perkelahian massal selama setahun terakhir. R1203a: Jenis perkelahian massal paling sering terjadi setahun terakhir.",
            "raw": "r1202a, r1203a",
            "generated": "conflict_intergroup = 1(r1202a==1); conflict_warga = 1(r1202a==1 & r1203a==1); conflict_suku = 1(r1202a==1 & r1203a==4).",
            "comparability": "Bisa dipakai untuk base 2005. Namun conflict_desa belum tersedia sebagai kategori tersendiri, sehingga type-specific antar desa tidak comparable untuk 2005.",
        },
        {
            "domain": "Outcome konflik: perkelahian massal",
            "dataset": "PODES",
            "years": "2008",
            "question": "Blok XII Keamanan, R1201a: Apakah pernah terjadi perkelahian massal setahun terakhir. Pedoman menyebut perkelahian massal antar warga, pelajar, suku, atau lainnya.",
            "raw": "r1201a, r1201ba_, r1201bb_, r1201bf_",
            "generated": "conflict_warga = 1(r1201a==1 & r1201ba_>0); conflict_desa = 1(r1201a==1 & r1201bb_>0); conflict_suku = 1(r1201a==1 & r1201bf_>0); conflict_intergroup=max(warga,desa,suku).",
            "comparability": "Sangat cocok untuk panel 2008+ karena gate dan subtype berbasis perkelahian massal. Gunakan sebagai anchor definisi harmonisasi.",
        },
        {
            "domain": "Outcome konflik: perkelahian massal",
            "dataset": "PODES",
            "years": "2011, 2014, 2018, 2021, 2024",
            "question": "R1301a: Kejadian perkelahian massal di desa/kelurahan selama setahun terakhir. Subtype mencakup antar kelompok masyarakat/warga, antar desa/kelurahan, dan antar suku/etnik.",
            "raw": "2011: r1301a, r1301b1k2, r1301b2k2, r1301b6k2; 2014: r1301a, r1301b1_, r1301b2_, r1301b6_; 2018/2021/2024: r1301a, r1301b1k2, r1301b2k2, r1301b6k2.",
            "generated": "conflict_intergroup=max(conflict_warga, conflict_desa, conflict_suku), dengan subtype=1 jika jumlah kejadian subtype >0 dan gate R1301a==1.",
            "comparability": "Paling kuat untuk panel. Wording inti konsisten sebagai kejadian perkelahian massal; raw name berubah tetapi konsep dan subtype dapat diharmonisasi.",
        },
        {
            "domain": "Social capital: gotong royong",
            "dataset": "PODES",
            "years": "2003",
            "question": "Kegiatan Kemasyarakatan: Arisan; Gotong royong; Pengumpulan zakat/infak/sedekah, dengan kode Ada/Tidak.",
            "raw": "Perlu crosswalk layout/raw PODES 2003 untuk nama variabel final.",
            "generated": "sc_gotong_any = 1 jika item gotong royong berkode Ada.",
            "comparability": "Bisa menjadi proxy social capital baseline 2003. Dibanding 2018+ lebih sederhana karena hanya keberadaan, bukan intensitas/keterlibatan warga.",
        },
        {
            "domain": "Social capital: tradisi/kebiasaan gotong royong",
            "dataset": "PODES",
            "years": "2005/SE 2005",
            "question": "R707: Penduduk desa mempunyai tradisi gotong royong kuat, kode Ada/Tidak.",
            "raw": "R707",
            "generated": "sc_gotong_any = 1(R707==Ada).",
            "comparability": "Comparable secara kasar dengan 2003 dan 2014+ sebagai indikator keberadaan gotong royong. Wording 'tradisi kuat' lebih ketat daripada sekadar kegiatan ada.",
        },
        {
            "domain": "Social capital: kerja bakti/gotong royong",
            "dataset": "PODES",
            "years": "2011",
            "question": "Layout menunjukkan item kegiatan kerja bakti.",
            "raw": "Perlu finalisasi raw variable dari layout 2011.",
            "generated": "sc_gotong_any = 1 jika kegiatan kerja bakti/gotong royong ada.",
            "comparability": "Partial. Dapat dipakai sebagai proxy social capital, tetapi wording kerja bakti lebih sempit daripada gotong royong umum.",
        },
        {
            "domain": "Social capital: gotong royong",
            "dataset": "PODES",
            "years": "2014",
            "question": "R807a: Kebiasaan gotong royong warga di desa/kelurahan: Ada/Tidak. R807b: Kegiatan gotong royong warga sejak Januari 2014: Ada/Tidak.",
            "raw": "R807a/R807b; raw name perlu dikunci dari layout.",
            "generated": "sc_gotong_any = 1(R807a==Ada atau R807b==Ada). sc_gotong_activity = 1(R807b==Ada).",
            "comparability": "Baik untuk binary gotong royong. Lebih kaya dari 2003/2005 karena membedakan kebiasaan dan aktivitas aktual.",
        },
        {
            "domain": "Social capital: keterlibatan gotong royong",
            "dataset": "PODES",
            "years": "2018, 2021, 2024",
            "question": "R809/R808a: Kebiasaan dan keterlibatan warga dalam kegiatan gotong royong untuk kepentingan umum/komunitas seperti kerja bakti, siskamling, pesta rakyat, selama satu tahun/setahun terakhir. Kategori: ada sebagian besar warga terlibat; ada sebagian kecil warga terlibat; tidak ada kebiasaan.",
            "raw": "R809/R808a; raw name perlu dikunci dari layout tiap wave.",
            "generated": "sc_gotong_any = 1(kategori 1 atau 2); sc_gotong_high = 1(kategori 1); sc_gotong_none = 1(kategori 3).",
            "comparability": "Sangat baik untuk 2018-2024. Untuk panel panjang, recode ke binary any agar comparable dengan 2003/2005/2014; untuk intensitas gunakan hanya 2018+.",
        },
        {
            "domain": "State/security capacity: keamanan swadaya",
            "dataset": "PODES",
            "years": "2003, 2005, 2008",
            "question": "Upaya warga menjaga keamanan selama setahun terakhir, termasuk membangun pos keamanan lingkungan dan membentuk regu penjaga keamanan lingkungan.",
            "raw": "2003 R1707; 2005 R1206; 2008 R1206; raw subtype perlu dikunci.",
            "generated": "sc_security_collective = max(pos_keamanan, regu_keamanan).",
            "comparability": "Cukup baik untuk 2003-2008 sebagai collective security/social order. Tidak identik dengan BPD/LMK atau jumlah linmas pada wave lain.",
        },
        {
            "domain": "Bencana/kerusakan: kejadian bencana alam",
            "dataset": "PODES",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024",
            "question": "Item bencana alam menanyakan kejadian bencana/keberadaan bencana alam dalam periode referensi, termasuk gempa bumi pada beberapa wave, serta korban/kerugian/mitigasi pada wave tertentu.",
            "raw": "Raw variable berbeda per wave; perlu crosswalk per jenis bencana.",
            "generated": "disaster_any, disaster_earthquake_reported, disaster_damage_index, mitigation_any jika komponen tersedia.",
            "comparability": "Tidak disarankan sebagai treatment utama karena berpotensi endogen/self-reported. Lebih cocok sebagai mechanism/context/descriptive atau robustness terhadap MMI.",
        },
        {
            "domain": "Welfare/konsumsi",
            "dataset": "SUSENAS KP/KOR",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2022, 2023",
            "question": "Modul konsumsi/pengeluaran dan pendapatan rumah tangga; contoh metadata 2022/2023: B41K5 Banyaknya konsumsi seminggu satu rumah tangga yang berasal dari pembelian makanan; 2014: B42K6 pengeluaran total selama 3 bulan.",
            "raw": "B41*, B42*, KOR/KP year-specific variables.",
            "generated": "ln_pc_exp, ln_pc_food_exp, ln_pc_nonfood_exp, food_share, poverty_proxy.",
            "comparability": "Feasible sebagai repeated cross-section/pseudo panel jika ID desa, weights, strata/PSU tersedia. Item konsumsi berubah struktur antar tahun, tetapi konsep pengeluaran per kapita dapat diharmonisasi mengikuti metadata SUSENAS.",
        },
        {
            "domain": "Labor/pendapatan",
            "dataset": "SUSENAS KOR/KP",
            "years": "2005, 2008, 2011, 2014, 2018, 2021, 2022, 2023",
            "question": "KOR/KP memuat pekerjaan/bekerja, pendapatan/upah/gaji, pekerjaan utama/tambahan, dan/atau pendapatan usaha rumah tangga. Contoh 2014 layout: B2R5 banyaknya ART umur 10 tahun ke atas yang bekerja 3 bulan terakhir.",
            "raw": "Year-specific KOR/KP employment/income variables.",
            "generated": "employment_rate, working_share, wage_income_pc, business_income_pc, sectoral_labor_share.",
            "comparability": "Feasible tetapi perlu harmonisasi umur referensi, recall period, dan definisi bekerja. Untuk mekanisme opportunity cost, gunakan agregasi desa-tahun berbobot.",
        },
        {
            "domain": "Bantuan sosial",
            "dataset": "SUSENAS KOR",
            "years": "2011, 2014, 2018, 2021, 2022, 2023",
            "question": "Item bantuan sosial seperti Raskin/Rastra/Bantuan Pangan/PKH/KKS/KIP/KIS muncul pada beberapa tahun. Contoh 2014 layout: B7R1A apakah rumah tangga pernah menerima/membeli beras miskin (raskin).",
            "raw": "B7R1A dan variabel bantuan sosial lain yang berubah antar tahun.",
            "generated": "aid_any, food_aid_any, pkh_any, health_aid_any, education_aid_any, aid_share_village.",
            "comparability": "Tidak sepenuhnya panel panjang karena program berubah nama/desain. Gunakan kategori luas bantuan sosial dan jelaskan perubahan program. Kuat sebagai mekanisme response/relief pascagempa.",
        },
        {
            "domain": "Perumahan dan layanan dasar rumah tangga",
            "dataset": "SUSENAS KOR",
            "years": "2003, 2005, 2008, 2011, 2014, 2018, 2021, 2022, 2023",
            "question": "Blok perumahan/fasilitas rumah tangga mencakup status rumah, material atap/dinding/lantai, listrik, air minum, sanitasi/jamban.",
            "raw": "R231-R260 pada format lama; B6/B42 dan metadata tahun baru.",
            "generated": "housing_quality_index, electricity_access, safe_water_access, sanitation_access, damaged_or_low_quality_housing_proxy.",
            "comparability": "Feasible untuk indeks layanan dasar jika kategori disederhanakan. Detail material/kode kategori perlu recode per tahun.",
        },
    ]
    return rows


def main() -> None:
    DRAFTS.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)
    rows = curated_rows()
    pd.DataFrame(rows).to_csv(TABLES / "questionnaire_indonesian_explanation_variable_panelability.csv", index=False)

    table_rows = [
        [
            esc(r["domain"]),
            esc(r["dataset"]),
            esc(r["years"]),
            esc(short(r["question"], 500)),
            esc(short(r["raw"], 300)),
            esc(short(r["generated"], 420)),
            esc(short(r["comparability"], 520)),
        ]
        for r in rows
    ]

    today = datetime.now().strftime("%Y-%m-%d %H:%M")
    tex = rf"""\documentclass[10pt]{{article}}
\usepackage[a4paper,margin=0.7in]{{geometry}}
\usepackage{{fontspec}}
\setmainfont{{Helvetica}}
\usepackage{{amsmath,amssymb,mathtools}}
\usepackage{{booktabs,longtable,array,ragged2e,pdflscape,xcolor,hyperref}}
\hypersetup{{colorlinks=true,linkcolor=blue!50!black,urlcolor=blue!50!black}}
\newcolumntype{{P}}[1]{{>{{\RaggedRight\arraybackslash}}p{{#1}}}}
\setlength{{\tabcolsep}}{{2.4pt}}
\renewcommand{{\arraystretch}}{{1.08}}
\title{{Penjelasan Kuesioner dan Panelability Variabel\\PODES dan SUSENAS untuk Paper 1}}
\author{{Audit kuesioner/layout lokal}}
\date{{{esc(today)}}}
\begin{{document}}
\maketitle

\section*{{Tujuan}}
Dokumen ini menjelaskan dalam bahasa Indonesia pertanyaan kuesioner yang menjadi dasar variabel Paper 1: outcome konflik, mekanisme social capital, opportunity cost, state/security capacity, bantuan, dan layanan dasar. Dokumen ini tidak mengestimasi model dan tidak mengganti raw-data crosswalk. Nomor pertanyaan/wording dianggap final hanya untuk bagian yang jelas terbaca dari kuesioner/layout; raw variable dan value label tetap perlu dicocokkan sebelum estimasi.

\section*{{Prinsip Harmonisasi}}
\begin{{enumerate}}
\item Jika wording sama atau sangat dekat, variabel bisa dipanelkan setelah raw name dan kode jawaban dicocokkan.
\item Jika wording berubah tetapi konsep inti sama, gunakan generated variable yang lebih kasar, misalnya indikator \texttt{{any}} daripada intensitas.
\item Jika item hanya tersedia di sebagian wave, gunakan sebagai mechanism outcome untuk periode tersebut atau robustness, bukan dipaksakan ke balanced panel.
\item Jika variabel berada setelah gempa, perlakukan sebagai \emph{{mechanism outcome}}:
\[
M^k_{{v,t}} = \theta_k E_{{v,t-\ell}} + \mu_v + \lambda_t + X'_{{v,t-\ell}}\delta_k + u^k_{{v,t}}.
\]
Jangan otomatis memasukkannya sebagai control dalam model total effect karena dapat menjadi bad control.
\end{{enumerate}}

\section*{{Kesimpulan Cepat}}
\begin{{itemize}}
\item Outcome konflik paling kuat untuk panel adalah PODES 2008--2024 berbasis perkelahian massal dan subtype antar warga/desa/suku.
\item Base 2005--2024 dapat dipakai untuk konflik umum/perkelahian massal, tetapi 2005 tidak memiliki subtype antar desa.
\item Base 2003--2024 dapat dipakai dengan catatan: 2003 memakai gate konflik umum, sedangkan 2005+ memakai perkelahian massal. Gunakan robustness drop-2003.
\item Social capital gotong royong bisa dibuat sebagai indikator kasar lintas tahun, tetapi intensitas/keterlibatan paling comparable untuk 2018, 2021, dan 2024.
\item SUSENAS feasible untuk mechanism outcome welfare, labor, aid, housing/basic services sebagai repeated cross-section/pseudo panel di level desa, sepanjang ID desa, weights, strata/PSU, dan raw metadata tersedia.
\end{{itemize}}

\begin{{landscape}}
{longtable(
        "Ringkasan pertanyaan kuesioner, generated variable, dan keputusan panelability",
        "tab:question_panelability_id",
        [
            ("Domain", "P{0.13\\linewidth}"),
            ("Data", "P{0.06\\linewidth}"),
            ("Tahun", "P{0.08\\linewidth}"),
            ("Pertanyaan kuesioner", "P{0.25\\linewidth}"),
            ("Raw variable", "P{0.13\\linewidth}"),
            ("Generate variable", "P{0.18\\linewidth}"),
            ("Apakah bisa digunakan/panel?", "P{0.17\\linewidth}"),
        ],
        table_rows,
        r"\scriptsize",
    )}
\end{{landscape}}

\section*{{Implikasi untuk Paper 1}}
Untuk outcome utama, definisi paling defensible adalah \texttt{{conflict\_intergroup}} sebagai indikator ada/tidaknya perkelahian/konflik komunal, dibangun dari subtype antar kelompok warga, antar desa, dan antar suku ketika tersedia. Untuk mekanisme, gunakan dua keluarga utama. Pertama, \emph{{conflict-dampening mechanisms}}: gotong royong, keterlibatan warga, keamanan swadaya, bantuan sosial, dan rekonstruksi. Kedua, \emph{{conflict-increasing mechanisms}}: tekanan ekonomi, kerusakan layanan dasar, penurunan pendapatan/konsumsi, dan gangguan pekerjaan. Perbedaan wording antar tahun harus ditangani dengan recode konservatif dan dilaporkan eksplisit dalam appendix.

\end{{document}}
"""

    tex_path = DRAFTS / "questionnaire_explanation_id_podes_susenas.tex"
    pdf_path = DRAFTS / "questionnaire_explanation_id_podes_susenas.pdf"
    tex_path.write_text(tex, encoding="utf-8")
    for _ in range(2):
        subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
            cwd=DRAFTS,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
    print(f"PDF: {pdf_path}")
    print(f"TeX: {tex_path}")
    print(f"CSV: {TABLES / 'questionnaire_indonesian_explanation_variable_panelability.csv'}")


if __name__ == "__main__":
    main()
