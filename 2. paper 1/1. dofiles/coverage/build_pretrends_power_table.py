#!/usr/bin/env python3
"""Tabel daya pre-test (Roth 2022), DIBACA dari keluaran produser R.

Mengapa ada. `38_pretrends_power_nb2005.R` menulis tabel DAN figurnya sendiri,
tetapi master ini menjalankan R secara manual (lihat komentar di 00_master baris
403 dan 674), sehingga tabelnya muncul di deposit sebagai "NO PRODUCER FOUND".
Builder ini membaca CSV yang ditulis skrip R itu dan membangun ulang tabelnya
dari sana, sehingga tabel punya produser TERDAFTAR lewat Z.1c (run_all_builders),
dan hanya figurnya yang tetap bergantung pada langkah R manual.

Masukan : 3. temp/pretrends_power.csv  (dari 38_pretrends_power_nb2005.R)
Keluaran: 6. paper/tables/tab_pretrends_power_nb2005.tex
"""
import csv, pathlib, sys

R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
SRC = R / "3. temp" / "pretrends_power.csv"
OUT = R / "6. paper" / "tables" / "tab_pretrends_power_nb2005.tex"
MIRROR = R / "5. output" / "tables" / "tab_pretrends_power_nb2005.tex"
LBL = {"conflict_any": "Subtype composite", "conflict_gate": "Mass-brawl gate",
       "conflict_warga": r"\emph{Warga} subtype"}

if not SRC.exists():
    sys.exit(f"masukan hilang: {SRC}\njalankan dulu: Rscript '1. dofiles/38_pretrends_power_nb2005.R'")

rows = list(csv.DictReader(SRC.open()))
need = {"slope50", "slope80", "lag0", "waves_to_match", "LR", "quad_LR"}
missing = need - set(rows[0])
if missing:
    sys.exit(f"kolom hilang di {SRC.name}: {sorted(missing)} -- jalankan ulang skrip R")

def pp(x): return f"{100*float(x):.2f}"
body = [f"{LBL[r['outcome']]} & {pp(r['slope50'])} & {pp(r['slope80'])} & "
        f"{pp(abs(float(r['lag0'])))} & {float(r['waves_to_match']):.1f} & "
        f"{float(r['LR']):.2f} & {float(r['quad_LR']):.2f} \\\\" for r in rows]

L = ["% tab_pretrends_power_nb2005.tex",
     "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/coverage/build_pretrends_power_table.py",
     "% Sumber: 3. temp/pretrends_power.csv (38_pretrends_power_nb2005.R). JANGAN DIEDIT TANGAN.",
     r"\begin{tabular}{lcccccc}", r"\toprule",
     r" & \multicolumn{2}{c}{Trend detected} & & & \multicolumn{2}{c}{Likelihood ratio} \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){6-7}",
     r"Outcome & half & 80\% & Effect & Waves to & linear & quadratic \\",
     r" & \multicolumn{2}{c}{(points per wave)} & (points) & match it & & \\",
     r"\midrule"] + body + [r"\bottomrule",
     r"\multicolumn{7}{p{0.95\textwidth}}{\footnotesize \textit{Notes:} Power of the pre-trend test "
     r"under the preferred specification, computed with the \texttt{pretrends} package of "
     r"\citet{roth2022} on the three interior pre-exposure leads. Columns two and three give the "
     r"linear differential trend, in percentage points per wave, that the test would reject with "
     r"probability $0.5$ and $0.8$. The fifth column divides the exposure-wave effect by the trend "
     r"detected half the time: it is the number of waves such a trend would need in order to "
     r"accumulate to the estimated effect, so a small number means passing the pre-test carries "
     r"little information. The likelihood ratio is the likelihood of the observed coefficients under "
     r"the hypothesised trend relative to under parallel trends, so a value below one favours "
     r"parallel trends and a value above one favours the trend. The quadratic column repeats the "
     r"exercise for a convex violation calibrated to the same power, because mean reversion, the "
     r"competing account this appendix names, is not linear. The Bayes factor the package also "
     r"returns is omitted: at a fixed target power it is constant across outcomes by construction "
     r"and carries no information here. The binned endpoint is excluded because it occupies no "
     r"single position in event time.}\\", r"\end{tabular}"]
txt = "\n".join(L) + "\n"
OUT.write_text(txt, encoding="utf-8"); MIRROR.write_text(txt, encoding="utf-8")
print(f"OK  {OUT.name}  ({len(rows)} baris)")
