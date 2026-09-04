#!/usr/bin/env python3
"""
build_shakemap_coverage_table.py
Menyusun tabel cakupan ShakeMap dari dua log audit:
  2. log/AUDIT_03_missing_shakemap.log   -> berapa gempa tidak punya ShakeMap dan
                                            berapa desa yang mungkin salah kode
  2. log/AUDIT_05_reestimate_nb2005.log  -> estimasi ulang setelah desa itu
                                            dibuang atau dikodekan terpapar
Keluaran: 6. paper/tables/tab_shakemap_coverage_nb2005.tex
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
    """AUDIT A_att_conflict_any_ctrl =  -0.01483  ( 0.00397)  N = 227045"""
    m = re.search(r"AUDIT\s+" + re.escape(key) + r"\s*=\s*(-?[\d.]+)\s*\(\s*(-?[\d.]+)\)(?:\s*N\s*=\s*(\d+))?", txt)
    if not m:
        sys.exit(f"GAGAL: koefisien '{key}' tidak ada di log")
    return float(m.group(1)), float(m.group(2)), (int(m.group(3)) if m.group(3) else None)

# ── panel A: cakupan katalog ─────────────────────────────────────────────────
n_missing = int(grab(A3, "missing_total"))
n_pred6   = int(grab(A3, "missing_pred_ge6"))
n_p95     = int(grab(A3, "missing_p95_ge6"))
max_pred  = grab(A3, "missing_max_pred")
n_newly   = int(grab(A3, "newly_misclassified_villages"))
sh_newly  = grab(A3, "newly_share_of_sample")
m_ipe = re.search(r"MMI_max\s*=\s*([-+][\d.]+)\s*([-+][\d.]+)\*M\s*([-+][\d.]+)\*ln", A3)
b0, b1, b2 = (float(x) for x in m_ipe.groups())
m_fit = re.search(r"n = ([\d,]+)\s+sisaan s\.d\. = ([\d.]+)\s+R2 = ([\d.]+)", A3)
n_fit, sd_fit, r2_fit = m_fit.group(1), float(m_fit.group(2)), float(m_fit.group(3))

# ── panel B: estimasi ulang ──────────────────────────────────────────────────
rows = []
for lab, ka, kw in [
    ("Baseline, preferred specification", "A_att_conflict_any_ctrl",  "A_att_conflict_warga_ctrl"),
    ("Dropping the flagged villages",     "C1_drop_conflict_any",     "C1_drop_conflict_warga"),
    ("Recoding them as exposed throughout","C2_recode_conflict_any",  "C2_recode_conflict_warga"),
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
L.append(r"\setlength{\tabcolsep}{4pt}\footnotesize")
L.append(r"\begin{tabular}{@{}p{0.40\textwidth}cccc@{}}")
L.append(r"\toprule")
L.append(r" & \multicolumn{2}{c}{Any communal} & \multicolumn{2}{c}{\emph{Warga}} \\")
L.append(r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}")
L.append(r" & Estimate & (SE) & Estimate & (SE) \\")
L.append(r"\midrule")
L.append(r"\multicolumn{5}{l}{\textit{Panel A. How much exposure the catalogue can be missing}} \\")
L.append(rf"\quad Catalogue events at $M \geq 5$ with no ShakeMap & \multicolumn{{4}}{{l}}{{{n_missing:,}}} \\")
L.append(rf"\quad Events used to fit the intensity equation & \multicolumn{{4}}{{l}}{{{n_fit} ($R^{{2}} = {r2_fit:.2f}$, residual s.d. ${sd_fit:.2f}$)}} \\")
L.append(rf"\quad Missing events with predicted MMI $\geq$ VI & \multicolumn{{4}}{{l}}{{{n_pred6} (highest prediction {max_pred:.2f})}} \\")
L.append(rf"\quad Missing events whose 95\% upper bound reaches VI & \multicolumn{{4}}{{l}}{{{n_p95}}} \\")
L.append(rf"\quad In-sample villages they could have exposed & \multicolumn{{4}}{{l}}{{{n_newly} ({sh_newly:.2f} percent of the sample)}} \\")
L.append(r"\addlinespace")
L.append(r"\midrule")
L.append(r"\multicolumn{5}{l}{\textit{Panel B. The estimate under the worst case}} \\")
for lab, ba, sa, bw, sw, na in rows:
    L.append(rf"\quad {lab} & {fmt(ba,sa)} & {fmt(bw,sw)} \\")
L.append(rf"\quad Observations & \multicolumn{{4}}{{l}}{{{rows[0][5]:,} (baseline), {rows[1][5]:,} (dropped)}} \\")
L.append(r"\bottomrule")
L.append(r"\multicolumn{5}{p{0.95\textwidth}}{\footnotesize " + (
    "Panel A asks whether earthquakes absent from ShakeMap could have produced strong shaking that the "
    "exposure measure never records. The intensity equation is fitted on the events that do have "
    f"ShakeMap coverage, regressing each event's highest village MMI on magnitude and the log "
    f"hypocentral distance to the nearest village: $\\mathrm{{MMI}}_{{\\max}} = {b0:+.3f} {b1:+.3f}\\,M "
    f"{b2:+.3f}\\ln R$. It is then applied to the missing events. No missing event has a point "
    "prediction at or above MMI VI. For the events whose 95 percent upper bound does reach VI we take "
    "the radius at which that bound crosses VI, count the in-sample villages inside it, and keep only "
    "those not already exposed by an event that is in the catalogue, which is the most generous count "
    "of villages that could be misclassified as unexposed. Panel B re-estimates the preferred "
    "specification with those villages dropped and, separately, with them coded as exposed in every "
    "wave, which is the most adverse recoding available. Standard errors are clustered at the village "
    "level. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.") + r"}\\")
L.append(r"\end{tabular}")

dst = ROOT / "6. paper/tables/tab_shakemap_coverage_nb2005.tex"
dst.write_text("% Auto-generated oleh build_shakemap_coverage_table.py dari log AUDIT_03 dan AUDIT_05.\n"
               "% Jangan diedit tangan.\n" + "\n".join(L) + "\n")
print(f"  ditulis: {dst}")
for lab, ba, sa, bw, sw, na in rows:
    print(f"    {lab:<38} {ba:+.4f} ({sa:.4f})   {bw:+.4f} ({sw:.4f})   N={na:,}")
