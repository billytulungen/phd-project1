#!/usr/bin/env python3
"""
build_shakemap_coverage_table.py
Menyusun tabel cakupan ShakeMap dari dua log audit:
  2. log/AUDIT_03_missing_shakemap.log   -> berapa gempa tidak punya ShakeMap,
                                            harapan jumlah yang benar-benar
                                            melampaui MMI VI, dan berapa desa
                                            BELUM PERNAH terpapar yang terkena
  2. log/AUDIT_05_reestimate_nb2005.log  -> estimasi ulang setelah desa itu
                                            dibuang atau diberi kohort paparan
Keluaran: 6. paper/tables/tab_shakemap_coverage_nb2005.tex

CATATAN REVISI 2026-09-05. Versi pertama tabel ini salah dalam dua hal.
(1) Daftar desa disaring memakai bendera paparan lag kalender, bukan paparan
    pertama berjendela yang jadi perlakuan desain, sehingga ratusan desa yang
    sudah terpapar ikut terhitung sebagai "belum pernah terpapar".
(2) Baris "kodekan terpapar di semua gelombang" tidak punya variasi dalam-desa,
    jadi diserap FE desa dan identik dengan baris "buang". Sekarang diganti
    dengan pemberian kohort paparan pertama pada gelombang yang tersirat.
Jangan sunting tabelnya dengan tangan; jalankan ulang skrip ini.
"""
import os, re, sys
from pathlib import Path

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
A3 = (ROOT / "2. log/AUDIT_03_missing_shakemap.log").read_text()
A5 = (ROOT / "2. log/AUDIT_05_reestimate_nb2005.log").read_text()

def grab(txt, key, cast=float):
    m = re.search(r"AUDIT\s+" + re.escape(key) + r"\s*=\s*(-?[\d.]+)", txt)
    if not m:
        sys.exit(f"GAGAL: kunci '{key}' tidak ada di log")
    return cast(m.group(1))

def coef(txt, key):
    m = re.search(r"AUDIT\s+" + re.escape(key) + r"\s*=\s*(-?[\d.]+)\s*\(\s*(-?[\d.]+)\)(?:\s*N\s*=\s*(\d+))?", txt)
    if not m:
        sys.exit(f"GAGAL: koefisien '{key}' tidak ada di log")
    return float(m.group(1)), float(m.group(2)), (int(m.group(3)) if m.group(3) else None)

n_missing = int(grab(A3, "missing_total"))
n_p95     = int(grab(A3, "missing_p95_ge6"))
max_pred  = grab(A3, "missing_max_pred")
exp_ev    = grab(A3, "expected_events_ge6")
n_never   = int(grab(A3, "flag_never_exposed"))
n_always  = int(grab(A3, "flag_always_treated"))
n_ident   = int(grab(A3, "flag_identified_cohort"))
sh_never  = grab(A3, "flag_share_of_sample")
m_ipe = re.search(r"MMI_max\s*=\s*([-+][\d.]+)\s*([-+][\d.]+)\*M\s*([-+][\d.]+)\*ln", A3)
b0, b1, b2 = (float(x) for x in m_ipe.groups())
m_fit = re.search(r"n = ([\d,]+)\s+sisaan s\.d\. = ([\d.]+)\s+R2 = ([\d.]+)", A3)
n_fit, sd_fit, r2_fit = m_fit.group(1), float(m_fit.group(2)), float(m_fit.group(3))

rows = []
for lab, ka, kw in [
    ("Baseline, preferred specification",      "A_att_conflict_any_ctrl", "A_att_conflict_warga_ctrl"),
    ("Dropping the flagged villages",          "C1_drop_conflict_any",    "C1_drop_conflict_warga"),
    ("Assigning them the implied cohort",      "C2_recode_conflict_any",  "C2_recode_conflict_warga"),
]:
    ba, sa, na = coef(A5, ka)
    bw, sw, _  = coef(A5, kw)
    rows.append((lab, ba, sa, bw, sw, na))

def stars(b, s):
    t = abs(b / s)
    return "^{***}" if t > 2.576 else "^{**}" if t > 1.96 else "^{*}" if t > 1.645 else ""

def fmt(b, s):
    return f"${b:+.4f}{stars(b,s)}$ & $({s:.4f})$"

L = []
L.append(r"\setlength{\tabcolsep}{3pt}\footnotesize")
L.append(r"\begin{tabular}{@{}p{0.46\textwidth}cccc@{}}")
L.append(r"\toprule")
L.append(r" & \multicolumn{2}{c}{Any communal} & \multicolumn{2}{c}{\emph{Warga}} \\")
L.append(r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}")
L.append(r" & Estimate & (SE) & Estimate & (SE) \\")
L.append(r"\midrule")
L.append(r"\multicolumn{5}{l}{\textit{Panel A. How much exposure the archive can be missing}} \\")
L.append(rf"\quad Events at $M \geq 5$ with no ShakeMap & \multicolumn{{4}}{{l}}{{{n_missing:,}}} \\")
L.append(rf"\quad Events fitting the intensity equation & \multicolumn{{4}}{{l}}{{{n_fit} ($R^{{2}} = {r2_fit:.3f}$, residual s.d. {sd_fit:.3f})}} \\")
L.append(rf"\quad Highest point prediction among them & \multicolumn{{4}}{{l}}{{MMI {max_pred:.2f}}} \\")
L.append(rf"\quad Expected number truly reaching MMI VI & \multicolumn{{4}}{{l}}{{{exp_ev:.1f}}} \\")
L.append(rf"\quad Events whose 95\% bound reaches VI & \multicolumn{{4}}{{l}}{{{n_p95}}} \\")
L.append(rf"\quad \quad villages in radius, never exposed & \multicolumn{{4}}{{l}}{{{n_never} ({sh_never:.2f} percent of the sample)}} \\")
L.append(rf"\quad \quad villages in radius, already exposed & \multicolumn{{4}}{{l}}{{{n_always + n_ident} ({n_always} always-treated, {n_ident} identified cohorts)}} \\")
L.append(r"\addlinespace")
L.append(r"\midrule")
L.append(r"\multicolumn{5}{l}{\textit{Panel B. The estimate under the worst case}} \\")
for lab, ba, sa, bw, sw, na in rows:
    L.append(rf"\quad {lab} & {fmt(ba,sa)} & {fmt(bw,sw)} \\")
L.append(rf"\quad Observations & \multicolumn{{4}}{{l}}{{{rows[0][5]:,} (baseline and recode), {rows[1][5]:,} (dropped)}} \\")
L.append(r"\bottomrule")
L.append(r"\multicolumn{5}{p{0.95\textwidth}}{\footnotesize " + (
    "Panel A asks whether earthquakes absent from ShakeMap could have produced strong shaking the "
    "exposure measure never records. The intensity equation is fitted on the events that do have "
    "coverage, regressing each event's highest village MMI on magnitude and log hypocentral distance "
    f"to the nearest village: $\\mathrm{{MMI}}_{{\\max}} = {b0:+.3f} {b1:+.3f}\\,M {b2:+.3f}\\ln R$. "
    "A point prediction below VI does not mean no event crosses VI, so the expected count applies the "
    "empirical residual distribution to every missing event rather than reading the point predictions "
    "alone. For the events whose 95 percent bound does cross VI we take the radius at which it "
    "crosses and split the villages inside by whether the design already treats them, using windowed "
    "first exposure. Only the never-exposed villages can be misclassified; the rest are already "
    "exposed by events the archive does contain. Panel B re-estimates the preferred specification "
    "with the never-exposed flagged villages dropped and, separately, with each assigned a first "
    "exposure at the PODES wave the missed event implies, which puts them into the treated cohorts "
    "and is the adverse direction. Standard errors are clustered at the village level. "
    "$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.") + r"}\\")
L.append(r"\end{tabular}")

dst = ROOT / "6. paper/tables/tab_shakemap_coverage_nb2005.tex"
dst.write_text("% Auto-generated oleh build_shakemap_coverage_table.py dari log AUDIT_03 dan AUDIT_05.\n"
               "% Jangan diedit tangan.\n" + "\n".join(L) + "\n")
print(f"  ditulis: {dst}")
print(f"    hilang={n_missing:,}  fit={n_fit}  R2={r2_fit}  duga_maks={max_pred}  harapan_lampaui={exp_ev}")
print(f"    p95_events={n_p95}  belum_pernah={n_never} ({sh_never:.2f}%)  sudah={n_always+n_ident}")
for lab, ba, sa, bw, sw, na in rows:
    print(f"    {lab:<38} {ba:+.4f} ({sa:.4f})   {bw:+.4f} ({sw:.4f})   N={na:,}")
