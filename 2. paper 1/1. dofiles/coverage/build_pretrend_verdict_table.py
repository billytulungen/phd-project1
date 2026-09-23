#!/usr/bin/env python3
"""Tabel verdict pra-tren CS(2021), DIBACA dari log produser, bukan di-hardcode.

Masalah yang ditangkap. Naskah melaporkan chi2(15)=42,9 komposit berpasangan
dengan chi2(15)=29,4 warga. Angka kedua TIDAK ADA di satu pun dari 664 log di
proyek ini, vintage apa pun (lihat sesi 2026-09-23). Angka pertama berasal dari
63_csdid_province, yang do-file-nya `foreach y in conflict_any` dan karena itu
tidak pernah menjalankan warga, jadi pasangan itu juga mencampur produser.

Tabel ini menggantikan pasangan tunggal dengan seluruh permukaan kovariat, yang
memang perlu dilihat: verdict CS bergantung pada set kovariat, dari p<0,001
sampai p=0,054.

⚠️ chi2 TIDAK dibandingkan lintas baris: baris dummy-provinsi ber-df 10, sisanya
15. Kolom yang dibandingkan adalah p, dan df dicetak eksplisit.
"""
import re, pathlib

R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = R / "2. log"
OUT = R / "5. output" / "tables" / "tab_pretrend_verdict_nb2005.tex"
COPY = R / "6. paper" / "tables" / "tab_pretrend_verdict_nb2005.tex"

# (label, berkas log, indeks blok utk conflict_any, indeks utk conflict_warga)
SPECS = [
    ("No covariates",                    "37_pretrend_decomp_nb2005", 0, 1),
    ("Baseline characteristics",         "63_csdid_province_nb2005",  0, None),
    ("\\quad $+$ province dummies",      "63_csdid_province_nb2005",  1, None),
    ("\\quad $+$ region effects",        "64_csdid_region_nb2005",    0, 1),
    ("\\quad $+$ province and region",   "65_csdid_provreg_nb2005",   0, 1),
]
BLK = re.compile(r"chi2\((\d+)\)\s*=\s*([\d.]+)\s*\n\s*p-value\s*=\s*([\d.]+)")

def blocks(stem):
    p = LOG / f"{stem}.log"
    if not p.exists():
        raise SystemExit(f"log hilang: {p}")
    return BLK.findall(p.read_text(encoding="utf-8", errors="ignore"))

def cell(b, i):
    if i is None:
        return "---", "---", None
    if i >= len(b):
        raise SystemExit(f"blok ke-{i} tidak ada")
    df, chi2, pv = b[i]
    return f"${float(chi2):.1f}$", (f"$<0.001$" if float(pv) < 0.001 else f"${float(pv):.3f}$"), df

rows, dfs = [], set()
for lab, stem, ia, iw in SPECS:
    b = blocks(stem)
    ca, pa, dfa = cell(b, ia)
    cw, pw, dfw = cell(b, iw)
    for d in (dfa, dfw):
        if d: dfs.add(d)
    rows.append(f"{lab} & {dfa or '---'} & {ca} & {pa} & {cw} & {pw} \\\\")

L = ["% tab_pretrend_verdict_nb2005.tex",
     "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/coverage/build_pretrend_verdict_table.py",
     "% Sumber: 2. log/{37_pretrend_decomp,63_csdid_province,64_csdid_region,65_csdid_provreg}_nb2005.log",
     "% JANGAN DIEDIT TANGAN.",
     r"\begin{tabular}{lccccc}", r"\toprule",
     r" & & \multicolumn{2}{c}{Subtype composite} & \multicolumn{2}{c}{\emph{Warga} subtype} \\",
     r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}",
     r"Covariates in the CS(2021) estimator & df & $\chi^{2}$ & $p$ & $\chi^{2}$ & $p$ \\",
     r"\midrule"] + rows + [r"\bottomrule",
     r"\multicolumn{6}{p{0.95\textwidth}}{\footnotesize \textit{Notes:} Joint Wald test that all "
     r"pre-treatment group-time coefficients are zero, under the \citet{callaway_santanna2021} "
     r"estimator on the wave-fixed-effects panel, for each set of covariates the project estimates. "
     r"Baseline characteristics are the seven PODES 2003 items. The $\chi^{2}$ statistics are "
     r"\emph{not} comparable across rows because the province-dummy row rests on ten degrees of "
     r"freedom rather than fifteen; the comparable column is $p$. The composite is estimated without "
     r"a \emph{warga} companion in the two province-dummy specifications, and those cells are left "
     r"empty rather than filled from another specification. The verdict is specification-dependent: "
     r"the rejection is decisive without regional controls and marginal once province and region "
     r"effects enter, which is the pattern the specification argument of "
     r"Section~\ref{subsec:specrule} predicts.}\\", r"\end{tabular}"]
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
COPY.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"df yang muncul: {sorted(dfs)}")
for r_ in rows: print("  ", r_)
print(f"\nDitulis: {OUT}")
