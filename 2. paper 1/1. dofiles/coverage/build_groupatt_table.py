"""Tabel ATT per kohort, DIBACA dari 2. log/08_analysis_csdid_nb2005.log.

Versi sebelumnya meng-hardcode kedua panel dari log 17 Agustus 2026 dan tidak
pernah ikut berubah ketika panel dibangun ulang. Selisihnya nyata: ATT sederhana
komposit tertulis -0,0150 padahal log sekarang memberi -0,0177, G3 komposit
tertulis -0,0086 padahal sekarang -0,0151, dan ATT warga tertulis p = 0,075
padahal sekarang p = 0,042, yaitu berpindah sisi dari ambang 5 persen. Salinan
lama disimpan sebagai .bak_hardcoded.
"""
import re, sys, pathlib

R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = R / "2. log" / "08_analysis_csdid_nb2005.log"
OUT = R / "6. paper" / "tables" / "tab_group_att_nb2005.tex"
WAVE = {"G3": "Wave 3 (2008)", "G4": "Wave 4 (2011)", "G5": "Wave 5 (2014)",
        "G6": "Wave 6 (2018)", "G7": "Wave 7 (2021)", "G8": "Wave 8 (2024)"}

def sections(txt):
    """Potong log per luaran. Penanda dicetak do-file, bukan ditebak."""
    marks = [(m.start(), m.group(1))
             for m in re.finditer(r"csdid . outcome = (conflict_\w+)", txt)
             if not txt[max(0, m.start() - 40):m.start()].rstrip().endswith('`y\'"')]
    out = {}
    for i, (pos, name) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(txt)
        out[name] = txt[pos:end]
    return out

ROW = re.compile(r"^\s*(G\d)\s*\|\s*(-?[\d.]+)\s+([\d.]+)\s+(-?[\d.]+)\s+([\d.]+)", re.M)
SIMPLE = re.compile(r"ATT\s*\|\s*(-?[\d.]+)\s+([\d.]+)\s+(-?[\d.]+)\s+([\d.]+)")

def parse(sec):
    i = sec.index("ATT by group")
    groups = ROW.findall(sec[i:])
    m = SIMPLE.search(sec)
    if not groups or not m:
        raise SystemExit("ATT per kohort atau ATT sederhana tidak terbaca dari log")
    return groups, m.groups()

txt = LOG.read_text(encoding="utf-8", errors="ignore")
sec = sections(txt)
for need in ("conflict_any", "conflict_warga"):
    if need not in sec:
        raise SystemExit(f"blok {need} tidak ada di {LOG.name}")
comp, comp_s = parse(sec["conflict_any"])
warg, warg_s = parse(sec["conflict_warga"])

def panel(rows, simple, title):
    L = [rf"\multicolumn{{6}}{{l}}{{\textit{{{title}}}}} \\"]
    for g, b, se, z, p in rows:
        L.append(f"{g} & {WAVE.get(g, g)} & ${float(b):+.4f}$ & {float(se):.4f} & "
                 f"${float(z):+.2f}$ & {float(p):.3f} \\\\")
    b, se, z, p = simple
    L.append(f"Simple ATT & (all cohorts) & ${float(b):+.4f}$ & {float(se):.4f} & "
             f"${float(z):+.2f}$ & {float(p):.3f} \\\\")
    return L

L = [r"% DIBANGKITKAN OTOMATIS oleh 1. dofiles/coverage/build_groupatt_table.py",
     r"% Sumber: 2. log/08_analysis_csdid_nb2005.log. JANGAN DIEDIT TANGAN.",
     r"\begin{tabular}{lccccc}", r"\toprule",
     r"Cohort & First treated wave & ATT & SE & $z$ & $p$ \\", r"\midrule"]
L += panel(comp, comp_s, "Panel A: Composite (any communal conflict)")
L += [r"\midrule"]
L += panel(warg, warg_s, r"Panel B: \emph{Warga} (definition-consistent)")
L += [r"\bottomrule",
      r"\multicolumn{6}{p{0.9\textwidth}}{\footnotesize Group-time ATTs from",
      r"Callaway--Sant'Anna with baseline PODES 2003 covariates, doubly-robust",
      r"weighting and not-yet-treated controls. G6, the Aceh Pidie Jaya cohort, is the",
      r"only positive-ATT group; Appendix Table~\ref{tab:dropaceh_g6} shows that dropping",
      r"it leaves the pooled estimate essentially unchanged. G5 contains 37 treated",
      r"villages and its estimate is correspondingly imprecise.}\\",
      r"\end{tabular}"]
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"ditulis {OUT.name}: komposit ATT {comp_s[0]} (p {comp_s[3]}), "
      f"warga ATT {warg_s[0]} (p {warg_s[3]})")
