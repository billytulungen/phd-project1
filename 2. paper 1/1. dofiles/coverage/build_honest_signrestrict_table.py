#!/usr/bin/env python3
"""Tabel HonestDiD dengan restriksi tanda/monotonisitas, DIBACA dari keluaran R.

Mengapa ada. Paket Stata `honestdid` hanya menyediakan delta(rm) dan delta(sd)
(`honestdid.ado:53`); restriksi tanda hanya ada di paket R. Skrip R-nya
dijalankan manual, jadi tabelnya semula muncul di deposit sebagai
"NO PRODUCER FOUND". Builder ini membangunnya kembali dari CSV yang ditulis
skrip-skrip itu, sehingga tabel punya produser TERDAFTAR lewat Z.1c.

Masukan : 3. temp/hd37_results.csv, hd37n_results.csv (+ *_refined.csv bila ada)
          dari 37b/37c/37e/37f_honestdid_*.R
Keluaran: 6. paper/tables/tab_honest_signrestrict_nb2005.tex
"""
import csv, pathlib, sys

R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
T = R / "3. temp"
OUT = R / "6. paper" / "tables" / "tab_honest_signrestrict_nb2005.tex"
MIRROR = R / "5. output" / "tables" / "tab_honest_signrestrict_nb2005.tex"

def load(p):
    return {(r["outcome"], r["spec"]): r for r in csv.DictReader(p.open())} if p.exists() else {}
def loadref(p):
    return {(r["outcome"], r["spec"]): r["label"] for r in csv.DictReader(p.open())} if p.exists() else {}

A, B = load(T/"hd37_results.csv"), load(T/"hd37n_results.csv")
if not A or not B:
    sys.exit("masukan hilang: 3. temp/hd37_results.csv atau hd37n_results.csv\n"
             "jalankan dulu: Rscript '1. dofiles/37b_honestdid_signrestrict.R' dan 37e")
rA, rB = loadref(T/"hd37_refined.csv"), loadref(T/"hd37n_refined.csv")

SPECS = ["RM (unrestricted)", "RM + bias >= 0", "RM + bias <= 0",
         "RM + delta increasing", "RM + delta decreasing"]
LAB = {"RM (unrestricted)": r"$\Delta^{RM}$, unrestricted",
       "RM + bias >= 0": r"\quad + bias restricted, $\delta\geq 0$",
       "RM + bias <= 0": r"\quad + bias restricted, $\delta\leq 0$",
       "RM + delta increasing": r"\quad + $\delta$ increasing",
       "RM + delta decreasing": r"\quad + $\delta$ decreasing"}
ONM = {"conflict_any": "Subtype composite", "conflict_gate": "Mass-brawl gate",
       "conflict_warga": r"\emph{Warga} subtype"}

def cell(d, ref, k):
    if k not in d: return "---"
    v = d[k]["breakdown"]
    if v in ("NA", ""): return "none"
    x = float(v)
    if x >= 2 - 1e-9:
        lab = ref.get(k)
        return r"$\geq 64$" if (lab and "64" in lab) else r"$\geq 2$"
    return "$0$" if x <= 1e-9 else f"{x:.2f}"

body = []
for o in ("conflict_any", "conflict_gate", "conflict_warga"):
    body.append(r"\addlinespace" + "\n" + r"\multicolumn{3}{l}{\textit{" + ONM[o] + r"}}\\")
    for s in SPECS:
        body.append(f"{LAB[s]} & {cell(A,rA,(o,s))} & {cell(B,rB,(o,s))} \\\\")

L = ["% tab_honest_signrestrict_nb2005.tex",
     "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/coverage/build_honest_signrestrict_table.py",
     "% Sumber: 3. temp/hd37{,n}_results.csv dari 37b/37c/37e/37f. JANGAN DIEDIT TANGAN.",
     r"\begin{tabular}{lcc}", r"\toprule",
     r" & \multicolumn{2}{c}{Breakdown $\bar{M}$} \\", r"\cmidrule(lr){2-3}",
     r"Restriction on the differential trend & With controls & No controls \\",
     r"\midrule"] + body + [r"\bottomrule",
     r"\multicolumn{3}{p{0.93\textwidth}}{\footnotesize \textit{Notes:} Breakdown $\bar{M}$ is the "
     r"largest relative-magnitudes bound at which the $95$ percent identified set for the first "
     r"post-exposure effect still excludes zero, located by bisection to a tolerance of $0.02$ after "
     r"doubling the search ceiling from $2$ up to $64$. Event studies use the preferred specification "
     r"(village and province~$\times$~wave fixed effects, always-treated cohort excluded); the two "
     r"columns differ only in whether the baseline~$\times$~wave controls enter, and the no-controls "
     r"column reproduces the published gate bound exactly. Sign and monotonicity restrictions follow "
     r"\citet{rambachan_roth2023}; they are not available in the Stata implementation and are "
     r"computed in R. An entry of $\geq 64$ does not mean the estimate is robust to a violation "
     r"sixty-four times the largest pre-period deviation. It means the restriction alone fixes the "
     r"sign, for the reason given in the text, so the breakdown statistic is uninformative in those "
     r"rows.}\\", r"\end{tabular}"]
txt = "\n".join(L) + "\n"
OUT.write_text(txt, encoding="utf-8"); MIRROR.write_text(txt, encoding="utf-8")
print(f"OK  {OUT.name}  ({len(body)} baris)")
