"""Tabel HonestDiD spesifikasi preferensi, DIBACA dari log, bukan di-hardcode.

Versi sebelumnya menyalin enam baris hasil ke dalam skrip dan tidak pernah ikut
berubah ketika panel dibangun ulang. Nilai ter-hardcode-nya (Original
-0,024/-0,004) tidak cocok dengan satu pun dari tiga blok honestdid di log yang
berlaku, dan konsekuensinya bukan kosmetik: titik breakdown yang dilaporkan
"antara 0,25 dan 0,50" sebenarnya jatuh antara 0,50 dan 0,75 pada blok (A),
yaitu kendala yang naskah sebut paling mengikat ternyata lebih longgar daripada
yang diklaim. Salinan lama disimpan sebagai .bak_hardcoded.

Blok yang dipakai adalah (A), target = periode pasca pertama, karena itulah efek
yang dibela oleh yardstick yang dikutip catatan tabel.
"""
import re, pathlib

R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = R / "2. log" / "36_honestdid_preferred_nb2005.log"
OUT = R / "6. paper" / "tables" / "tab_honestdid_preferred.tex"
KEEP = ["Original", "0.0000", "0.2500", "0.5000", "0.7500", "1.0000"]

txt = LOG.read_text(encoding="utf-8", errors="ignore")
i = txt.index("(A) HonestDiD RM")
j = txt.index("(B) HonestDiD RM", i)
blk = txt[i:j]
rows = {}
for m in re.finditer(r"^\|\s*(\.|[\d.]+)\s*\|\s*(-?[\d.]+)\s*\|\s*(-?[\d.]+)\s*\|(.*)$",
                     blk, re.M):
    key = "Original" if m.group(1) == "." else m.group(1)
    rows.setdefault(key, (float(m.group(2)), float(m.group(3))))
missing = [k for k in KEEP if k not in rows]
if missing:
    raise SystemExit(f"baris HonestDiD tidak terbaca dari log: {missing}")

# titik breakdown: M terkecil yang batas atasnya sudah memuat nol
grid = [k for k in KEEP if k != "Original"]
brk_lo, brk_hi = None, None
for a, b in zip(grid, grid[1:]):
    if rows[a][1] < 0 <= rows[b][1]:
        brk_lo, brk_hi = a, b
        break

# [2026-09-23] Yardstick dan rasionya DIBACA dari log. Sebelumnya dua angka ini
# ter-hardcode di catatan tabel, sehingga setiap perubahan spesifikasi membuat
# catatan bertentangan dengan angka di atasnya tanpa satu pun langkah gagal.
my = re.search(r"MAX deviasi \(yardstick M=1\)\s*:\s*([\d.]+)", txt)
mr = re.search(r"rasio yardstick/efek \(lag0\)\s*:\s*([\d.]+)", txt)
if not (my and mr):
    raise SystemExit("yardstick/rasio tidak terbaca dari log")
YARD = float(my.group(1)); RATIO = float(mr.group(1))

L = [r"% DIBANGKITKAN OTOMATIS oleh 1. dofiles/coverage/build_honestpref_table.py",
     r"% Sumber: 2. log/36_honestdid_preferred_nb2005.log, blok (A). JANGAN DIEDIT TANGAN.",
     r"\begin{tabular}{lccc}", r"\toprule",
     r"$\bar{M}$ & Lower & Upper & Excludes zero \\", r"\midrule"]
for k in KEEP:
    lo, hi = rows[k]
    lab = k if k == "Original" else f"${float(k):.2f}$"
    L.append(f"{lab} & ${lo:.3f}$ & ${hi:.3f}$ & {'Yes' if hi < 0 else 'No'} \\\\")
note_brk = (f"through $\\bar{{M}} = {float(brk_lo):.2f}$ and admits zero at "
            f"$\\bar{{M}} = {float(brk_hi):.2f}$") if brk_lo else \
           "across the whole reported grid"
L += [r"\bottomrule",
      r"\multicolumn{4}{p{0.82\textwidth}}{\footnotesize Relative-magnitudes identified",
      r"sets \citep{rambachan_roth2023} for the preferred specification of",
      r"Section~\ref{subsec:preferred}. $\bar{M}$ is the permitted post-treatment",
      r"violation as a multiple of the largest deviation between consecutive",
      rf"pre-treatment leads. In this specification that yardstick is ${YARD:.4f}$, which is",
      rf"${RATIO:.2f}$ times the effect being defended.",
      # [2026-09-24] Klausa "under the wave-fixed-effects specification it was
      # $0.037$, or $2.2$ times the effect" DIBUANG. Angka itu ter-hardcode dan
      # tidak dapat direproduksi: 36b_honestdid_targets memberi yardstick
      # FE-gelombang 0,0150 (0,67 x efek), hampir sama dengan spesifikasi ini.
      rf"The identified set excludes zero {note_brk}.}}\\",
      r"\end{tabular}"]
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"breakdown: lolos sampai {brk_lo}, memuat nol di {brk_hi}")
for k in KEEP:
    print(f"   {k:>9}  [{rows[k][0]:+.3f}, {rows[k][1]:+.3f}]")
