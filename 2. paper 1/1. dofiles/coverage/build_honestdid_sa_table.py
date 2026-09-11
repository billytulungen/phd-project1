"""Tabel HonestDiD atas event study Sun-Abraham, DIBACA dari log.

Versi sebelumnya mengunci sepuluh selang dan dua nilai t0 dari log 8 Agustus 2026
dan tidak pernah ikut berubah ketika panel dibangun ulang. Selisihnya nyata:
selang komposit pada M=0 tertulis -0,029 sampai -0,010 padahal log yang berlaku
memberi -0,032 sampai -0,012, dan t0 warga tertulis -0,0075 padahal log memberi
-0,0096. Salinan lama disimpan sebagai .bak_hardcoded.
"""
import re, pathlib

R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = R / "2. log" / "08_honestdid_sa_nb2005.log"
OUT = R / "6. paper" / "tables" / "tab_honestdid_sa_nb2005.tex"
KEEP = ["0.0000", "0.5000", "1.0000", "1.5000", "2.0000"]
LABEL = {"0.0000": "0.0 (original)", "0.5000": "0.5", "1.0000": "1.0",
         "1.5000": "1.5", "2.0000": "2.0"}

txt = LOG.read_text(encoding="utf-8", errors="ignore")
# Batas per luaran dari banner yang dicetak do-file, bukan dari tebakan urutan.
marks = [(m.start(), m.group(1))
         for m in re.finditer(r"HonestDiD . outcome = (conflict_\w+)", txt)]
marks = [(p, n) for p, n in marks if "foreach" not in txt[max(0, p - 90):p]]
if len(marks) < 2:
    raise SystemExit("blok per-luaran tidak terbaca dari log")
secs = {}
for i, (pos, name) in enumerate(marks):
    end = marks[i + 1][0] if i + 1 < len(marks) else len(txt)
    secs[name] = txt[pos:end]

def grab(sec):
    """Blok RM pertama pada grid 0(0.5)2, plus estimat SA Tp0-nya."""
    i = sec.index("RM restriction")
    blk = sec[i:]
    rows = {}
    for m in re.finditer(r"^\|\s*([\d.]+)\s*\|\s*(-?[\d.]+)\s*\|\s*(-?[\d.]+)\s*\|",
                         blk, re.M):
        rows.setdefault(m.group(1), (float(m.group(2)), float(m.group(3))))
    t0 = re.search(r"SA Tp0 \(target\)\s*=\s*(-?[\d.]+)", sec)
    miss = [k for k in KEEP if k not in rows]
    if miss or not t0:
        raise SystemExit(f"baris HonestDiD/t0 tidak terbaca: {miss}")
    return rows, float(t0.group(1))

comp, comp_t0 = grab(secs["conflict_any"])
warg, warg_t0 = grab(secs["conflict_warga"])

f = lambda x: f"${x:.3f}$".replace("$-0.000$", "$0.000$")
L = [r"% DIBANGKITKAN OTOMATIS oleh 1. dofiles/coverage/build_honestdid_sa_table.py",
     r"% Sumber: 2. log/08_honestdid_sa_nb2005.log. JANGAN DIEDIT TANGAN.",
     r"\begin{tabular}{lcccc}", r"\toprule",
     rf" & \multicolumn{{2}}{{c}}{{Composite ($t_0 = {comp_t0:.4f}$)}} & "
     rf"\multicolumn{{2}}{{c}}{{\emph{{Warga}} ($t_0 = {warg_t0:.4f}$)}} \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}",
     r"$\bar{M}$ & lower & upper & lower & upper \\", r"\midrule"]
for k in KEEP:
    cl, cu = comp[k]
    wl, wu = warg[k]
    L.append(f"{LABEL[k]:15s} & {f(cl)} & {f(cu)} & {f(wl)} & {f(wu)} \\\\")
# titik saat kedua luaran sudah memuat nol
adm = next((LABEL[k] for k in KEEP if comp[k][1] >= 0 and warg[k][1] >= 0), None)
L += [r"\bottomrule",
      r"\multicolumn{5}{p{0.86\textwidth}}{\footnotesize\textit{Notes:} 95 percent",
      r"robust identified sets under $\Delta^{RM}(\bar{M})$ (C-LF method,",
      r"$\alpha = 0.05$), computed on the window-aligned Sun--Abraham event study",
      r"(2 pre-periods, 4 post-periods) for the wave-of-exposure effect $t_0$, under wave",
      rf"fixed effects. Both outcomes admit zero at $\bar{{M}} = {adm}$. The corresponding"
      if adm else r"fixed effects. The corresponding",
      r"analysis on the preferred province-by-wave specification, where the",
      r"pre-treatment leads are smaller and the breakdown point correspondingly",
      r"higher, is reported in Supplementary Material Section~S7.}\\",
      r"\end{tabular}"]
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"t0 komposit {comp_t0:+.4f}, t0 warga {warg_t0:+.4f}, keduanya memuat nol di M={adm}")
for k in KEEP:
    print(f"   M={k}  komposit [{comp[k][0]:+.3f},{comp[k][1]:+.3f}]  "
          f"warga [{warg[k][0]:+.3f},{warg[k][1]:+.3f}]")
