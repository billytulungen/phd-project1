"""Tabel HonestDiD untuk luaran headline (mass-brawl gate), DIBACA dari log.

Luaran yang desain ini maksudkan adalah gate, dan naskah mengutip batasnya di
badan teks, tetapi sampai 2026-09-23 batas itu tidak pernah ditabulasi di mana
pun. Skrip ini membangunnya dari log, mengikuti pola build_honestpref_table.py:
tidak ada nilai yang di-hardcode, sehingga tabel ikut berubah kalau panel
dibangun ulang.

Dua panel dibaca: (A) target = efek pasca-paparan pertama, dan (B) target = ATT
teragregasi dengan bobot seragam.
"""
import re, pathlib

R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = R / "2. log" / "22_honestdid_gate_nb2005.log"
OUT = R / "6. paper" / "tables" / "tab_honestdid_gate_nb2005.tex"
KEEP = ["Original", "0.0000", "0.2500", "0.5000", "0.7500", "1.0000"]

txt = LOG.read_text(encoding="utf-8", errors="ignore")

def block(tag, nxt=None):
    i = txt.index(tag)
    j = txt.index(nxt, i) if nxt else len(txt)
    rows = {}
    for m in re.finditer(r"^\|\s*(\.|[\d.]+)\s*\|\s*(-?[\d.]+)\s*\|\s*(-?[\d.]+)\s*\|",
                         txt[i:j], re.M):
        k = "Original" if m.group(1) == "." else m.group(1)
        rows.setdefault(k, (float(m.group(2)), float(m.group(3))))
    miss = [k for k in KEEP if k not in rows]
    if miss:
        raise SystemExit(f"{tag}: baris tidak terbaca dari log: {miss}")
    return rows

A = block("(A) HonestDiD RM", "(B) HonestDiD RM")
B = block("(B) HonestDiD RM")

L = [r"% DIBANGKITKAN OTOMATIS oleh 1. dofiles/coverage/build_honestgate_table.py",
     r"% Sumber: 2. log/22_honestdid_gate_nb2005.log, blok (A) dan (B). JANGAN DIEDIT TANGAN.",
     r"\begin{tabular}{lcccccc}", r"\toprule",
     r" & \multicolumn{3}{c}{First post-exposure effect}"
     r" & \multicolumn{3}{c}{Aggregated ATT} \\",
     r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
     r"$\bar{M}$ & Lower & Upper & Excl.\ 0 & Lower & Upper & Excl.\ 0 \\",
     r"\midrule"]
for k in KEEP:
    al, au = A[k]; bl, bu = B[k]
    lab = k if k == "Original" else f"${float(k):.2f}$"
    L.append(f"{lab} & ${al:.3f}$ & ${au:.3f}$ & {'Yes' if au < 0 else 'No'}"
             f" & ${bl:.3f}$ & ${bu:.3f}$ & {'Yes' if bu < 0 else 'No'} \\\\")
L += [r"\bottomrule",
      r"\multicolumn{7}{p{0.92\textwidth}}{\footnotesize Relative-magnitudes identified",
      r"sets \citep{rambachan_roth2023} for the mass-brawl gate, the definition-stable",
      r"outcome the design intends, on the preferred village and province-by-wave",
      r"specification. $\bar{M}$ is the permitted post-treatment violation as a multiple",
      r"of the largest deviation between consecutive pre-treatment leads. The left block",
      r"targets the first post-exposure effect; the right block targets the ATT",
      r"aggregated over the five post-exposure periods with uniform weights. Read with",
      r"Table~\ref{tab:honestpref}, which reports the same exercise for the subtype",
      r"composite.}\\",
      r"\end{tabular}"]
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"wrote {OUT}")
print(f"  (A) breakdown between M where upper crosses 0: "
      f"{[k for k in KEEP[1:] if A[k][1] < 0][-1]} -> "
      f"{[k for k in KEEP[1:] if A[k][1] >= 0][0]}")
