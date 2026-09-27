"""Tabel triangulasi untuk naskah World Development, DIBACA dari log kanonis.

Menjajarkan estimasi efek paparan pertama pada gate dan komposit di bawah
berbagai konstruksi pembanding. Setiap angka dibaca dari log Stata; tidak ada
angka yang diketik. Baris simulasi Markov ditambahkan bila log 110 dan file
hasilnya sudah ada.

Sumber:
  2. log/103_reversion_table_figure_nb2005.log   desain standar; seluruh riwayat
  2. log/108a_timing_district_nb2005.log          FE kabupaten x gelombang
  2. log/108b_local_withinquake_nb2005.log        dalam satu gempa (FE gempa x gelombang)
  2. log/106_sdid_part_B_nb2005.log               synthetic DiD (estimasi titik)
  2. log/107c_placebo1000_summary_nb2005.log      plasebo 1.000 undian
Output: 6. paper/wd/tables/tab_wd_triangulation.tex (+ salinan di 5. output/tables)
"""
import re, pathlib, sys

R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = R / "2. log"


def text(name):
    t = (LOG / name).read_text(encoding="utf-8", errors="ignore")
    return t.replace("\n> ", "")  # sambung baris log Stata yang terpotong


def grab(pattern, t, name):
    m = re.search(pattern, t)
    if not m:
        sys.exit(f"tidak terbaca dari {name}: {pattern}")
    return [float(x) for x in m.groups()]


t103 = text("103_reversion_table_figure_nb2005.log")
t108a = text("108a_timing_district_nb2005.log")
t108b = text("108b_local_withinquake_nb2005.log")
t106 = text("106_sdid_part_B_nb2005.log")
t107 = text("107c_placebo1000_summary_nb2005.log")

rows = []
cols = {"conflict_gate": {}, "conflict_any": {}}
for y, c_none, c_full in [("conflict_gate", 1, 3), ("conflict_any", 4, 6)]:
    b, sk = grab(rf"RESULT col{c_none} {y} hist=none: b=\s*(-?[\d.]+) se_v=\s*[\d.]+ se_k=\s*([\d.]+)", t103, "103")
    cols[y]["standard"] = (b, sk)
    b, sk = grab(rf"RESULT col{c_full} {y} hist=S: b=\s*(-?[\d.]+) se_v=\s*[\d.]+ se_k=\s*([\d.]+)", t103, "103")
    cols[y]["history"] = (b, sk)
    b, s = grab(rf"RESULT district {y} hist=none =\s*(-?[\d.]+) \(\s*([\d.]+)\)", t108a, "108a")
    cols[y]["district"] = (b, s)
    b, s = grab(rf"RESULT local {y} fe=sw hist=none =\s*(-?[\d.]+) \(\s*([\d.]+)\)", t108b, "108b")
    cols[y]["local"] = (b, s)
    b, s = grab(rf"RESULT local {y} fe=sw hist=S =\s*(-?[\d.]+) \(\s*([\d.]+)\)", t108b, "108b")
    cols[y]["local_hist"] = (b, s)
    (b,) = grab(rf"RESULT sdid {y} =\s*(-?[\d.]+)", t106, "106")
    cols[y]["sdid"] = (b, None)
    short = "b_gate" if y == "conflict_gate" else "b_any"
    m, sd = grab(rf"RESULT p1000 {short}: mean\s*(-?[\d.]+)\s+sd\s*([\d.]+)", t107, "107c")
    cols[y]["placebo"] = (m, sd)

# baris simulasi Markov (opsional)
mk = R / "2. log" / "110b_markov_summary_nb2005.log"
if mk.exists():
    t110 = text("110b_markov_summary_nb2005.log")
    for y, short in [("conflict_gate", "b_gate"), ("conflict_any", "b_any")]:
        for v in ["a", "b"]:
            m = re.search(rf"RESULT markov {v} {short}: mean\s*(-?[\d.]+)\s+sd\s*([\d.]+)", t110)
            if m:
                cols[y][f"markov_{v}"] = (float(m.group(1)), float(m.group(2)))

LAB = [
    ("standard", "Standard stacked design (province-by-wave effects)", "a"),
    ("district", "District-by-wave effects", "a"),
    ("local", "Same-earthquake footprint, MMI VI or above against MMI IV to VI", "a"),
    ("history", "Full pre-exposure history held fixed", "a"),
    ("local_hist", "Same-earthquake footprint, full history held fixed", "a"),
    ("sdid", "Synthetic difference-in-differences", "n"),
    ("placebo", "Placebo earthquakes, mean of 1,000 draws", "d"),
    ("markov_a", "Simulated reversion, no earthquake effect", "d"),
]
# Varian (b) simulasi Markov (probabilitas transisi per kelompok) tidak masuk
# tabel: probabilitas pra-paparan desa terpapar menyiratkan tingkat stasioner
# di atas rerata pra-paparan yang teramati, jadi varian itu membangun kenaikan
# ke dalam kontrafaktualnya. Dilaporkan di teks (Online Appendix).


def num(x: float) -> str:
    """Tiga desimal, minus matematika, tanpa -0.000 (konvensi jurnal)."""
    r = round(x, 3)
    if abs(r) < 0.0005:
        r = 0.0
    return f"${r:.3f}$" if r < 0 else f"{r:.3f}"


def cell(v, kind):
    b, s = v
    if kind == "n" or s is None:
        return num(b), ""
    if kind == "d":
        return num(b), f"[{s:.3f}]"
    return num(b), f"({s:.3f})"


L = [r"% DIBANGKITKAN OTOMATIS oleh 1. dofiles/coverage/build_triangulation_table.py dari log kanonis. JANGAN DIEDIT TANGAN.",
     r"\begin{tabular}{lcc}", r"\toprule",
     r"Comparison & Mass-brawl gate & Subtype composite \\", r"\midrule",
     r"\multicolumn{3}{l}{\textit{Estimated effect of first exposure}} \\"]
for key, lab, kind in LAB:
    if key not in cols["conflict_gate"]:
        continue
    if key == "placebo":
        L += [r"\addlinespace", r"\multicolumn{3}{l}{\textit{Estimates without any earthquake}} \\"]
    g1, g2 = cell(cols["conflict_gate"][key], kind)
    a1, a2 = cell(cols["conflict_any"][key], kind)
    L.append(f"{lab} & {g1} & {a1} \\\\")
    if g2 or a2:
        L.append(f" & {g2} & {a2} \\\\")
L += [r"\bottomrule",
      r"\multicolumn{3}{p{0.9\textwidth}}{\footnotesize Estimated effect of first exposure to MMI VI or above on the probability of reported conflict. Standard errors clustered by district in parentheses. Synthetic difference-in-differences is estimated on the balanced village panel; placebo standard errors could not be computed at reasonable cost. The last rows report estimates for samples in which no earthquake occurred: the mean and, in brackets, the standard deviation across draws of placebo earthquakes assigned to never-exposed villages with the same pre-exposure conflict history (drawn within province, cohort and history), and of simulations that keep each village's actual history and draw later conflict, for exposed and unexposed villages alike, from the probability of a brawl given the two preceding waves among never-exposed villages, with no effect of earthquakes (200 draws).} \\\\",
      r"\end{tabular}"]
out = "\n".join(L) + "\n"
for p in [R / "6. paper/wd/tables/tab_wd_triangulation.tex", R / "5. output/tables/tab_wd_triangulation.tex"]:
    p.write_text(out, encoding="utf-8")
for y in cols:
    print(y, {k: tuple(round(x, 4) if x is not None else None for x in v) for k, v in cols[y].items()})
