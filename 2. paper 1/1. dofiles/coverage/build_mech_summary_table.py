#!/usr/bin/env python3
"""Bangun tab_mech_summary_nb2005.tex: SELURUH proksi mekanisme dalam satu tabel.

[2026-09-14] Sampai hari ini keempat belas proksi mekanisme tersebar di tujuh tabel
di dua dokumen, sehingga pembaca tidak bisa melihat berapa banyak yang diuji dan
berapa yang lolos uji pra-trennya sendiri tanpa menyusunnya sendiri. Itu merugikan
paper dua kali: ia menyembunyikan luasnya batalion yang dijalankan, dan ia membuat
kesimpulan paper sendiri, bahwa mekanismenya tidak teridentifikasi, terbaca seperti
pengakuan yang enggan alih-alih temuan yang dikerjakan.

Tabel ini mendaftar semuanya dengan tiga kolom yang menentukan: efeknya, apakah
efek itu terbedakan dari nol, dan apakah luaran itu lolos uji pra-trennya sendiri.
Hanya baris yang memenuhi KEDUANYA yang boleh dibaca sebagai bukti.

Sumber: log CS(2021) dari 09_mech_direct, 09_mech_mobilization, dan
09_mech_socialcapital. Tidak ada angka yang diketik tangan.
"""
import re, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
LOG  = ROOT / "2. log"
OUT  = ROOT / "5. output" / "tables" / "tab_mech_summary_nb2005.tex"

GROUPS = [
    ("Collective-action capacity", "09_mech_direct_nb2005.log", [
        ("gotong_high",   r"\emph{Gotong royong}, public purpose, high involvement"),
        ("gotong_any",    r"\emph{Gotong royong}, any involvement"),
        ("ihs_linmas",    r"Village security personnel (asinh count)"),
        ("siskam_build",  r"Community security post (\emph{poskamling})"),
        ("ln_worship",    r"Worship venues (log count)"),
    ]),
    ("Social capital", "09_mech_socialcapital_nb2005.log", [
        ("sport_any",     r"Sports-activity group, any"),
        ("n_sport",       r"Sports groups (count)"),
        ("karang_taruna", r"\emph{Karang taruna}, any"),
        ("ihs_lembaga",   r"Village institutions (asinh count)"),
    ]),
    ("Communication and access", "09_mech_mobilization_nb2005.log", [
        ("signal_strong", r"Strong mobile signal"),
        ("signal_none",   r"No mobile reception at all"),
        ("light_street",  r"Any street lighting"),
        ("rd_pass_any",   r"Road passable, four-wheel"),
        ("rd_pass_allyr", r"Road passable year-round"),
    ]),
]

def parse(fn):
    t = re.sub(r"\n> ", "", (LOG / fn).read_text(errors="ignore"))
    att = {m.group(1): (float(m.group(2)), float(m.group(3)), float(m.group(4)))
           for m in re.finditer(
               r"RESULT csdid (\w+) ATT: b=\s*(-?[\d.]+)\s+SE=\s*([\d.]+)\s+p=\s*([\d.]+)", t)}
    pre = {m.group(1): (float(m.group(2)), float(m.group(3)))
           for m in re.finditer(
               r"RESULT (\w+) Pre_avg b=\s*(-?[\d.]+) p=\s*([\d.]+)", t)}
    return att, pre

def star(p):
    return "^{***}" if p < .01 else "^{**}" if p < .05 else "^{*}" if p < .1 else ""

L = ["% DIBANGKITKAN OTOMATIS oleh coverage/build_mech_summary_table.py",
     "% Sumber: log CS(2021) 09_mech_direct / _socialcapital / _mobilization.",
     "% JANGAN DIEDIT TANGAN.",
     r"\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}",
     r"\begin{tabular}{lcccc}", r"\toprule",
     r"Capacity proxy & ATT & (SE) & Own pre-trend & Reads as \\",
     r" & & & \(p\) & evidence? \\", r"\midrule"]

n_tot = n_ok = 0
for title, fn, rows in GROUPS:
    att, pre = parse(fn)
    L.append(r"\multicolumn{5}{l}{\textit{%s}} \\" % title)
    for key, lab in rows:
        if key not in att or key not in pre:
            raise SystemExit(f"{fn}: {key} tidak terbaca")
        b, se, p = att[key]
        pb, pp = pre[key]
        n_tot += 1
        moves = p < 0.05
        clean = pp >= 0.05
        verdict = "yes" if (moves and clean) else "no"
        if verdict == "yes":
            n_ok += 1
        L.append(rf"\quad {lab} & \({b:+.4f}\)\sym{{{star(p).strip('^{}')}}} "
                 rf"& (\({se:.4f}\)) & {pp:.3f} & {verdict} \\")
    L.append(r"\addlinespace")

L += [r"\bottomrule",
      r"\multicolumn{5}{p{0.94\textwidth}}{\footnotesize \textit{Notes:} Every capacity "
      r"proxy the village census makes available, estimated as an outcome on the same "
      r"Callaway--Sant'Anna specification as the level result, not-yet-treated controls, "
      r"no covariates. The fourth column is the $p$-value of the outcome's \emph{own} "
      r"aggregate pre-treatment test. The last column marks a row as evidence only if the "
      r"effect clears 5 percent \emph{and} the series passes its own pre-trend test: "
      f"{n_ok} of {n_tot} rows do. We report the whole battery rather than the rows that "
      r"move, because the share that survives both filters is the fact that decides how "
      r"much weight the mechanism discussion can bear. "
      r"\sym{*} p\(<\)0.1, \sym{**} p\(<\)0.05, \sym{***} p\(<\)0.01.}\\",
      r"\end{tabular}"]

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"[mech_summary] {n_tot} proksi, {n_ok} lolos kedua saringan -> {OUT.name}")
